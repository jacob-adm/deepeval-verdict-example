"""Apply the rule in PLAN.md to scores.jsonl. Refuses an incomplete or doubled file."""
import json, sys
from collections import Counter

def report(rows, pairs=5, questions=50):
    seen = Counter((r["pair"], r["version"], r["id"]) for r in rows)
    want = {(p, v, f"q{i:02d}") for p in range(1, pairs + 1) for v in "AB" for i in range(1, questions + 1)}
    if set(seen) != want or max(seen.values()) > 1:
        raise SystemExit(f"need each of {len(want)} scores once, have {len(rows)} rows, {len(want - set(seen))} missing")
    score = {(r["pair"], r["version"], r["id"]): r["score"] for r in rows}
    gaps, lines = [], ["| Pair | A average | B average | Gap | Questions that changed score |", "|--:|--:|--:|--:|--:|"]
    for p in range(1, pairs + 1):
        a, b = ([score[p, v, f"q{i:02d}"] for i in range(1, questions + 1)] for v in "AB")
        gap = abs(sum(b) - sum(a)) / questions; gaps.append(gap)
        lines.append(f"| {p} | {sum(a)/questions:.3f} | {sum(b)/questions:.3f} | {gap:.3f} | {sum(x != y for x, y in zip(a, b))} of {questions} |")
    over = {t: sum(g > t + 1e-9 for g in gaps) for t in (0.01, 0.02, 0.05)}
    lines += ["", f"Largest gap {max(gaps):.3f}. Above 0.01: {over[0.01]} of {pairs}. Above 0.02: {over[0.02]}. Above 0.05: {over[0.05]}.",
              "", "Rule: " + ("GO ON" if over[0.01] >= 1 else "STOP")]
    return "\n".join(lines)

if __name__ == "__main__": print(report([json.loads(l) for l in open(sys.argv[1])]))
