"""Answer every question with each prompt, several times. A stopped run goes on where it left off.

usage: answers.py OUT --questions FILE --prompts a,b --repeats N [--model M] [--first-seed S]
"""
import argparse, json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
import ollama
from prompts import PROMPTS
ROOT = pathlib.Path(__file__).resolve().parent.parent
POLICY = (ROOT / "data/policy.md").read_text()

def main():
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("--questions", required=True)
    a.add_argument("--prompts", required=True); a.add_argument("--repeats", type=int, required=True)
    a.add_argument("--model", default="llama3.2:1b"); a.add_argument("--first-seed", type=int, default=10_000)
    a.add_argument("--workers", type=int, default=1); a = a.parse_args()
    qs = [json.loads(l) for l in open(a.questions)]; out = pathlib.Path(a.out)
    done = {(r["prompt"], r["repeat"], r["id"]) for r in map(json.loads, open(out))} if out.exists() else set()
    names = a.prompts.split(",")
    def one(job):
        v, n, q = job; prompt = PROMPTS[v.split("#")[0].split("@")[0]]
        # "original#2" is the original prompt again with other seeds; "original@m" is that prompt on model m
        seed = a.first_seed + 100_000 * names.index(v) + 1000 * n + int(q["id"][1:])
        model = v.split("@")[1] if "@" in v else a.model
        r = ollama.chat(model=model, think=False if model.startswith("qwen3") else None, messages=[{"role": "user", "content": prompt.format(policy=POLICY, question=q["question"])}],
                        options={"seed": seed, "num_predict": 160, "num_ctx": 4096})
        return {"prompt": v, "repeat": n, "id": q["id"], "seed": seed, "answer": r.message.content.strip()}
    todo = [(v, n, q) for n in range(1, a.repeats + 1) for v in names for q in qs if (v, n, q["id"]) not in done]
    with ThreadPoolExecutor(a.workers) as ex, open(out, "a") as f:
        for r in ex.map(one, todo): f.write(json.dumps(r) + "\n"); f.flush()

if __name__ == "__main__": main()
