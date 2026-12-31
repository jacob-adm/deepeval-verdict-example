"""Score saved answers three ways: the fact check, DeepEval's G-Eval and the 2024 similarity score.

usage: score.py ANSWERS OUT --questions FILE [--no-judge]
The judge runs at temperature 0, so each distinct answer to a question is judged once.
"""
import argparse, json, os, pathlib, sys
os.environ["DEEPEVAL_TELEMETRY_OPT_OUT"] = "1"; os.environ["HF_HUB_OFFLINE"] = "1"
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "data"), str(ROOT / "step1")]
from facts import fact_check

def main():
    a = argparse.ArgumentParser(); a.add_argument("answers"); a.add_argument("out"); a.add_argument("--questions", required=True)
    a.add_argument("--prompts"); a.add_argument("--no-judge", action="store_true"); a.add_argument("--judge", default="qwen3:8b"); a = a.parse_args()
    qs = {q["id"]: q for q in map(json.loads, open(a.questions))}; rows = [json.loads(l) for l in open(a.answers)]
    if a.prompts: rows = [r for r in rows if r["prompt"] in a.prompts.split(",")]
    out = pathlib.Path(a.out)
    have = {(r["id"], r["answer"]) for r in map(json.loads, open(out))} if out.exists() else set()
    todo = [k for k in dict.fromkeys((r["id"], r["answer"]) for r in rows) if k not in have]
    if not todo: return
    from sentence_transformers import SentenceTransformer, util
    mini = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
    if not a.no_judge: from run import judge
    with open(out, "a") as f:
        for n, (i, text) in enumerate(todo, 1):
            q = qs[i]; x, y = mini.encode([text, q["expected"]], show_progress_bar=False)
            r = {"id": i, "answer": text, "fact": fact_check(text, q["must"], q["must_not"]), "similarity": round(float(util.cos_sim(x, y)), 4)}
            if not a.no_judge: r["geval"], r["reason"] = judge(a.judge, q, text)
            f.write(json.dumps(r) + "\n"); f.flush()
            if n % 100 == 0: print(n, "of", len(todo), flush=True)

if __name__ == "__main__": main()
