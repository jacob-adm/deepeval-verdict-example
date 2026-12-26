import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "step1"))
from report import report

def rows(b_first):
    return [{"pair": p, "version": v, "id": f"q{i:02d}", "score": b_first if (p, v, i) == (1, "B", 1) else 0.5}
            for p in range(1, 6) for v in "AB" for i in range(1, 51)]

class Report(unittest.TestCase):
    def test_no_gap_stops(self): self.assertIn("Rule: STOP", report(rows(0.5)))
    def test_gap_of_exactly_the_margin_stops(self): self.assertIn("Rule: STOP", report(rows(1.0)))
    def test_gap_above_the_margin_goes_on(self): self.assertIn("Rule: GO ON", report(rows(1.1)))
    def test_missing_score_is_refused(self):
        with self.assertRaises(SystemExit): report(rows(0.5)[1:])
    def test_doubled_score_is_refused(self):
        with self.assertRaises(SystemExit): report(rows(0.5) + rows(0.5)[:1])

if __name__ == "__main__": unittest.main()
