"""What one run of each version would have said, for every pairing, beside the counts per run.

usage: onerun.py ANSWERS SCORES
"""
import json, sys
from collections import Counter, defaultdict
METRICS = ("fact", "geval", "similarity")

def main():
    answers = [json.loads(l) for l in open(sys.argv[1])]
    scores = {(r["id"], r["answer"]): r for r in map(json.loads, open(sys.argv[2]))}
    count = Counter((r["prompt"], r["repeat"], r["id"]) for r in answers)
    names = list(dict.fromkeys(r["prompt"] for r in answers))
    if len(count) != 1500 or max(count.values()) > 1 or len(names) != 5: sys.exit(f"incomplete: {len(count)} of 1500")
    for m in METRICS:
        total = defaultdict(lambda: defaultdict(float))
        for r in answers: total[r["prompt"]][r["repeat"]] += scores[r["id"], r["answer"]][m] / 50
        print(f"\n{m}")
        for n in names:
            v = [total[n][k] for k in sorted(total[n])]
            said = Counter("better" if y - x > .01 + 1e-9 else "worse" if x - y > .01 + 1e-9 else "same" for x in total["original"].values() for y in v)
            print(f"  {n:20} mean {sum(v)/6:.3f}  runs {' '.join(f'{x:.2f}' for x in v)}" + ("" if n == "original" else f"  one run says {dict(said)} of 36"))

if __name__ == "__main__": main()
