"""Score several versions of a prompt with DeepEval, every version several times.

python example.py           replays the 1,500 saved answers: no model and no key needed
python example.py --live    asks local models through Ollama instead: llama3.2:1b answers, qwen3:8b judges

Each version gets its own folder in results/. Then ask which changes really helped:

tune-verdict changes results/original results/same-again results/short results/vague results/larger-model --metric Facts
"""
import argparse
import json
import os
import pathlib
import shutil
import sys

os.environ.setdefault("DEEPEVAL_TELEMETRY_OPT_OUT", "1")
# DeepEval prints symbols that are not in the encoding Windows uses when output goes to a file or a pipe.
for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / folder) for folder in ("data", "step1", "step2")]

from deepeval import evaluate
from deepeval.evaluate import AsyncConfig, DisplayConfig
from deepeval.metrics import BaseMetric
from deepeval.test_case import LLMTestCase

from facts import fact_check

# The folder a version's results go to, and its name in the study's files.
VERSIONS = {
    "original": "original",
    "same-again": "original#2",  # the same prompt, other random seeds: nothing changed
    "short": "short",
    "vague": "vague",
    "larger-model": "original@qwen3:8b",  # the same prompt, answered by a larger model
}


class Score(BaseMetric):
    """A DeepEval metric made from a function that scores one test case."""

    def __init__(self, name, score):
        self.name, self.function = name, score
        self.threshold, self.async_mode = 0.5, False

    def measure(self, test_case, *args, **kwargs):
        self.score = float(self.function(test_case))
        self.success = self.score >= self.threshold
        return self.score

    async def a_measure(self, test_case, *args, **kwargs):
        return self.measure(test_case)

    def is_successful(self):
        return self.success

    @property
    def __name__(self):
        return self.name


def read(path):
    with open(ROOT / path, encoding="utf-8") as lines:
        return [json.loads(line) for line in lines]


def saved():
    """The study's answers and the scores the AI judge gave them."""
    answers = {(r["prompt"], r["repeat"], r["id"]): r["answer"] for r in read("step2/heldback.jsonl")}
    judged = {(r["id"], r["answer"]): r["geval"] for r in read("step2/heldback-scores.jsonl")}
    return lambda version, repeat, q: answers[version, repeat, q["id"]], lambda q, text: judged[q["id"], text]


def live():
    """New answers and new scores from local models."""
    import ollama
    from prompts import PROMPTS
    from run import judge
    policy = (ROOT / "data/policy.md").read_text(encoding="utf-8")

    def answer(version, repeat, q):
        prompt, _, model = version.replace("#2", "").partition("@")
        seed = 1000 * repeat + int(q["id"][1:]) + 100_000 * list(VERSIONS.values()).index(version)
        reply = ollama.chat(model=model or "llama3.2:1b", think=False if model else None,
                            messages=[{"role": "user", "content": PROMPTS[prompt].format(
                                policy=policy, question=q["question"])}],
                            options={"seed": seed, "num_predict": 160, "num_ctx": 4096})
        return reply.message.content.strip()
    return answer, lambda q, text: judge("qwen3:8b", q, text)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--live", action="store_true", help="new answers from local models")
    parser.add_argument("--repeats", type=int, default=6, help="runs of every version (saved answers: up to 6)")
    parser.add_argument("--questions", type=int, default=50, help="how many of the 50 questions")
    parser.add_argument("--out", default="results", help="a new folder for the results")
    args = parser.parse_args()
    out = pathlib.Path(args.out)
    if out.exists():
        sys.exit(f"{out} exists. Old and new runs must not mix: delete it or give another --out.")
    answer, judge_score = live() if args.live else saved()
    questions = {q["question"]: q for q in read("data/heldback.jsonl")[:args.questions]}
    facts = Score("Facts", lambda c: fact_check(
        c.actual_output, questions[c.input]["must"], questions[c.input]["must_not"]))
    judge = Score("Judge", lambda c: judge_score(questions[c.input], c.actual_output))
    for folder, version in VERSIONS.items():
        for repeat in range(1, args.repeats + 1):
            cases = [LLMTestCase(input=text, expected_output=q["expected"], actual_output=answer(version, repeat, q))
                     for text, q in questions.items()]
            evaluate(cases, metrics=[facts, judge], async_config=AsyncConfig(run_async=False),
                     display_config=DisplayConfig(results_folder=str(out / folder), show_indicator=False,
                                                  print_results=False, inspect_after_run=False))
    print(f"\nNow run:\ntune-verdict changes {' '.join(str(out / folder) for folder in VERSIONS)} --metric Facts")


if __name__ == "__main__":
    main()
