"""Run one unchanged prompt twice per pair and score every answer with DeepEval's G-Eval.

usage: run.py OUT --answerer M --judge M --pairs N [--only q01,q02] [--workers N]
Each line of OUT is one scored answer. Finished lines are kept, so a stopped run can go on.
"""
import argparse, json, os, pathlib, time
from concurrent.futures import ThreadPoolExecutor
os.environ["DEEPEVAL_TELEMETRY_OPT_OUT"] = "1"
import ollama
from deepeval.metrics import GEval
from deepeval.models import OllamaModel
from deepeval.test_case import LLMTestCase, SingleTurnParams as P

ROOT = pathlib.Path(__file__).resolve().parent.parent
POLICY = (ROOT / "data/policy.md").read_text()
PROMPT = "Answer the question in one or two sentences, using only this policy.\n\n{policy}\n\nQuestion: {question}"
STEPS = ["Check whether the facts in the actual output contradict any fact in the expected output.",
         "Heavily penalize a wrong or missing number, date, person or yes/no answer.",
         "Different wording and extra correct detail are fine."]

class Judge(OllamaModel):
    """DeepEval's Ollama judge with the model's thinking turned off: DeepEval 4.3.7 has no setting for it."""
    def generate(self, prompt, schema=None, audio=None):
        r = ollama.chat(model=self.name, messages=[{"role": "user", "content": prompt}], think=False,
                        format=schema.model_json_schema() if schema else None,
                        options={"temperature": 0, "seed": 0, "num_ctx": 4096, "num_predict": 400})
        return (schema.model_validate_json(r.message.content) if schema else r.message.content), 0

def answer(model, question, seed):
    r = ollama.chat(model=model, messages=[{"role": "user", "content": PROMPT.format(policy=POLICY, question=question)}],
                    options={"seed": seed, "num_predict": 160, "num_ctx": 4096})
    return r.message.content.strip()

def judge(model, q, text):
    m = GEval(name="Correctness", evaluation_steps=STEPS, async_mode=False,
              evaluation_params=[P.INPUT, P.ACTUAL_OUTPUT, P.EXPECTED_OUTPUT], model=Judge(model=model))
    m.measure(LLMTestCase(input=q["question"], actual_output=text, expected_output=q["expected"]), _show_indicator=False)
    return m.score, m.reason

def main():
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("--answerer", required=True)
    a.add_argument("--judge", required=True); a.add_argument("--pairs", type=int, required=True)
    a.add_argument("--only"); a.add_argument("--workers", type=int, default=2); a = a.parse_args()
    qs = [json.loads(l) for l in open(ROOT / "data/questions.jsonl")]
    if a.only: qs = [q for q in qs if q["id"] in a.only.split(",")]
    out = pathlib.Path(a.out); done = set()
    if out.exists(): done = {(r["pair"], r["version"], r["id"]) for r in map(json.loads, open(out))}
    todo = [(p, v, q) for p in range(1, a.pairs + 1) for v in "AB" for q in qs if (p, v, q["id"]) not in done]
    def one(job):
        p, v, q = job; t = time.time()
        text = answer(a.answerer, q["question"], 1000 * p + (0 if v == "A" else 500) + int(q["id"][1:]))
        t2 = time.time(); s, why = judge(a.judge, q, text)
        return {"pair": p, "version": v, "id": q["id"], "answer": text, "score": s, "reason": why,
                "answer_s": round(t2 - t, 2), "judge_s": round(time.time() - t2, 2)}
    with ThreadPoolExecutor(a.workers) as ex, open(out, "a") as f:
        for n, r in enumerate(ex.map(one, todo), 1):
            f.write(json.dumps(r) + "\n"); f.flush()
            if n % 50 == 0: print(n, "of", len(todo), flush=True)

if __name__ == "__main__": main()
