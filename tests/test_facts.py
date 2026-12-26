import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "data"))
from facts import fact_check, parse

class Facts(unittest.TestCase):
    def test_number_words_and_percent_signs(self):
        self.assertEqual(fact_check("Four levels.", parse(r"\b4\b")), 1)
        self.assertEqual(fact_check("At least 98 percent.", parse(r"\b98%")), 1)
    def test_wrong_number_fails(self): self.assertEqual(fact_check("Within 90 days.", parse(r"\b30 days")), 0)
    def test_no_question(self):
        self.assertEqual(fact_check("No, it is blocked.", parse("NEG"), parse("^yes")), 1)
        self.assertEqual(fact_check("Yes, that is not a problem.", parse("NEG"), parse("^yes")), 0)
    def test_not_answering_is_not_a_no(self):
        self.assertEqual(fact_check("The policy does not state that.", parse("NEG"), parse("^yes")), 0)
    def test_all_facts_are_needed(self): self.assertEqual(fact_check("On Thursday.", parse("5 pm && thursday")), 0)

if __name__ == "__main__": unittest.main()
