import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "step3"))
import contest, made_up, tools

class MadeUp(unittest.TestCase):
    def test_same_seed_same_scores(self):
        self.assertEqual(made_up.scores(1, 2, 0.1), made_up.scores(1, 2, 0.1))
        self.assertNotEqual(made_up.scores(1, 2, 0.1), made_up.scores(2, 2, 0.1))

    def test_gain_and_level_are_as_stated(self):
        mean = lambda runs: sum(map(sum, runs)) / sum(map(len, runs))
        for gain in (0.0, 0.05, 0.10, 0.20):
            sets = [made_up.scores(s, 2, gain, n=200) for s in range(150)]
            level = [sum(mean(x[v]) for x in sets) / len(sets) for v in range(3)]
            self.assertAlmostEqual(level[0], 0.689, delta=0.012)
            self.assertAlmostEqual(level[1] - level[0], gain, delta=0.006)
            self.assertAlmostEqual(level[2] - level[0], 0, delta=0.006)

class Verdicts(unittest.TestCase):
    def test_clear_gain_is_named_and_a_copy_is_not(self):
        low = [[int(q < 20) for q in range(50)] for _ in range(6)]; high = [[1] * 50 for _ in range(6)]
        for tool in (tools.verdict_average, tools.verdict_repeats, tools.deepeval_average):
            self.assertEqual(tool([low, low, high]), [2], tool.__name__)

class Contest(unittest.TestCase):
    row = staticmethod(lambda seeds: {"found_seeds": list(seeds)})
    def test_win_tie_loss(self):
        self.assertEqual(contest.contest(self.row(range(30)), self.row([])), "win")
        self.assertEqual(contest.contest(self.row([]), self.row(range(30))), "loss")
        self.assertEqual(contest.contest(self.row(range(30)), self.row(range(2, 32))), "tie")

    def test_holds(self):
        self.assertTrue(contest.holds({"false_win": 50, "times": 1000})); self.assertFalse(contest.holds({"false_win": 85, "times": 1000}))

if __name__ == "__main__": unittest.main()
