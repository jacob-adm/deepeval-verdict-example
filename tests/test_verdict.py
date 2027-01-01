import json, pathlib, random, subprocess, sys, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parent.parent

def verdict(change_rate, base_rate=0.6, repeats=6):
    """Run verdict.py on made-up fact scores: each question is right at the given rate."""
    rng = random.Random(3)
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); answers, scores = [], {}
        for name, rate in (("original", base_rate), ("new", change_rate)):
            for n in range(1, repeats + 1):
                for i in range(1, 51):
                    fact = int(rng.random() < rate); key = f"h{i:02d}"
                    answers.append({"prompt": name, "repeat": n, "id": key, "answer": str(fact)})
                    scores[key, str(fact)] = {"id": key, "answer": str(fact), "fact": fact}
        (d / "a").write_text("\n".join(map(json.dumps, answers))); (d / "s").write_text("\n".join(map(json.dumps, scores.values())))
        p = subprocess.run([sys.executable, ROOT / "step2/verdict.py", d / "a", d / "s", d / "runs", "--changes", "new"], capture_output=True, text=True)
        assert p.returncode == 0, p.stderr
        return p.stdout

class Verdict(unittest.TestCase):
    def test_a_real_gain_is_better(self): self.assertIn("-> better", verdict(0.9))
    def test_a_real_loss_is_worse(self): self.assertIn("-> worse", verdict(0.3))
    def test_file_names_work_on_windows(self):
        sys.path.insert(0, str(ROOT / "step2")); from verdict import safe
        self.assertEqual(safe("original@qwen3:8b-fact#2"), "original@qwen3-8b-fact-2")
    def test_no_change_cannot_be_told(self): self.assertIn("-> can't tell", verdict(0.6))

if __name__ == "__main__": unittest.main()
