"""The whole example as a reader runs it: replay the saved answers, then ask tune-verdict."""
import json, os, pathlib, shutil, subprocess, sys, sysconfig, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parent.parent
FOLDERS = ["original", "same-again", "short", "vague", "larger-model"]

class Example(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory(); cls.out = pathlib.Path(cls.dir.name) / "results"
        cls.replay = subprocess.run([sys.executable, str(ROOT / "example.py"), "--out", str(cls.out)], cwd=cls.dir.name,
                                    capture_output=True, env={**os.environ, "PYTHONIOENCODING": "cp1252"})  # as on Windows
        if cls.replay.returncode: raise AssertionError(cls.replay.stderr.decode("utf-8", "replace")[-2000:])

    @classmethod
    def tearDownClass(cls): cls.dir.cleanup()

    def verdicts(self, metric):
        tool = shutil.which("tune-verdict", path=sysconfig.get_path("scripts"))
        p = subprocess.run([tool, "changes", *[str(self.out / f) for f in FOLDERS], "--metric", metric, "--json"], capture_output=True)
        self.assertEqual((p.returncode, p.stderr), (0, b""))
        return {r["name"]: (r["result"], round(r["score"], 3)) for r in json.loads(p.stdout)["changes"]}

    def test_facts_gives_the_verdicts_in_the_readme(self):
        self.assertEqual(self.verdicts("Facts"), {"same-again": ("can't tell", 0.743), "short": ("worse", 0.227),
                                                  "vague": ("can't tell", 0.727), "larger-model": ("better", 0.963)})

    def test_the_judge_is_fooled_by_the_unchanged_prompt_as_the_readme_says(self):
        self.assertEqual({k: v[0] for k, v in self.verdicts("Judge").items()},
                         {"same-again": "better", "short": "worse", "vague": "can't tell", "larger-model": "better"})

    def test_old_results_are_not_mixed_with_new_ones(self):
        p = subprocess.run([sys.executable, str(ROOT / "example.py"), "--out", str(self.out)], capture_output=True)
        self.assertEqual(p.returncode, 1); self.assertIn(b"must not mix", p.stderr)

if __name__ == "__main__": unittest.main()
