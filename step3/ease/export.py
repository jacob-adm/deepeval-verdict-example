"""usage: export.py METRIC > scores.json   Step 2's DeepEval scores as {version: {question: [score per repeat]}}."""
import json, pathlib, sys
step2 = pathlib.Path(__file__).parents[2] / "step2"; out = {}
scores = {(r["id"], r["answer"]): r for r in map(json.loads, open(step2 / "heldback-scores.jsonl"))}
for r in map(json.loads, open(step2 / "heldback.jsonl")):
    out.setdefault(r["prompt"], {}).setdefault(r["id"], []).append(scores[r["id"], r["answer"]][sys.argv[1]])
print(json.dumps(out))
