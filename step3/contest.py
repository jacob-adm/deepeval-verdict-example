"""usage: contest.py RESULT.jsonl...   Prints one table of false wins and one of gains found, in percent."""
import json, math, sys
ORDER = ["deepeval_average", "mlflow_one", "kiln_one", "mlflow_average", "kiln_average", "mlflow_strict", "kiln_strict", "verdict_average", "verdict_repeats", "verdict_changes"]

def table(rows, field, keep):
    rows = [r for r in rows if keep(r)]; cases = []
    for r in rows:
        c = (r["versions"], r["gain"], r["drift"])
        if c not in cases: cases.append(c)
    got = {(r["tool"], (r["versions"], r["gain"], r["drift"])): 100 * r[field] / r["times"] for r in rows}
    head = [f"{v} changes" + (f", +{g:.0%}" if g else "") + (", drift" if d else "") for v, g, d in cases]
    print("| Tool | " + " | ".join(head) + " |\n|:--|" + "--:|" * len(head))
    for t in ORDER: print(f"| {t} | " + " | ".join(f"{got[t, c]:.1f}%" if (t, c) in got else "-" for c in cases) + " |")

def binomial_tail(k, n, p):
    """Chance of K or more out of N."""
    return sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p) + (n - i) * math.log(1 - p)) for i in range(k, n + 1))

def holds(row):
    """False wins are 5% or less, unless the count is too high for that (one-sided, 0.01)."""
    return binomial_tail(row["false_win"], row["times"], 0.05) > 0.01

def contest(ours, theirs, field="found"):
    """win, tie or loss for OURS on the same made-up scores: exact paired test at 0.01."""
    a, b = set(ours[field + "_seeds"]), set(theirs[field + "_seeds"]); x, y = len(a - b), len(b - a); n = x + y
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n) if n else 1.0
    return "tie" if p >= 0.01 else "win" if x > y else "loss"

def contests(rows, ours="verdict_average"):
    by = {(r["tool"], r["versions"], r["gain"], r["drift"]): r for r in rows}
    print("| Changes | Gain | Rival | Holds false wins | Rival found | " + ours + " found | Result |\n|--:|--:|:--|:--|--:|--:|:--|")
    for (tool, v, g, d), r in by.items():
        if not g or tool == ours: continue
        ok = holds(by[tool, v, 0.0, 0.0]); mine = by[ours, v, g, d]
        print(f"| {v} | +{g:.0%} | {tool} | {'yes' if ok else 'no'} | {r['found'] / r['times']:.1%} | {mine['found'] / mine['times']:.1%} | {contest(mine, r) if ok else 'rival out'} |")

if __name__ == "__main__":
    rows = [json.loads(l) for p in sys.argv[1:] for l in open(p)]
    print("False wins, nothing changed\n"); table(rows, "false_win", lambda r: not r["gain"])
    print("\nReal gain found\n"); table(rows, "found", lambda r: r["gain"])
    print("\nFalse win beside a real gain\n"); table(rows, "false_win", lambda r: r["gain"] and r["versions"] > 1)
    if "found_seeds" in rows[0]:
        print("\nHolds false wins at 5%\n")
        for x in rows:
            if not x["gain"]: print(f"- {x['tool']}, {x['versions']} changes{', drift' if x['drift'] else ''}: {'yes' if holds(x) else 'no'} ({x['false_win']} of {x['times']})")
        print("\nContest\n"); contests(rows, "verdict_changes" if any(r["tool"] == "verdict_changes" for r in rows) else "verdict_average")
