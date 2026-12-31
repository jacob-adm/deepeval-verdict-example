"""usage: bench.py ENVIRONMENT FIRST_SEED TIMES OUT.jsonl [REPEATS]   (ENVIRONMENT: a key of BY_ENVIRONMENT)
Counts, for each tool and case, how often it names a change better that is not (false win) and how
often it names the one that is (found). Seeds are kept, so tools can be compared on the same scores."""
import json, multiprocessing, os, sys
from made_up import scores
from tools import BY_ENVIRONMENT

CASES = [dict(versions=v, gain=0.0, drift=d) for d in (0.0, 0.10) for v in (1, 5, 20)] + \
        [dict(versions=v, gain=g, drift=0.0) for v in (1, 5) for g in (0.05, 0.10, 0.20)]

def one(job):
    env, seed, case, repeats = job; data, better = scores(seed, repeats=repeats, **case), {1} if case["gain"] else set(); out = []
    for tool in BY_ENVIRONMENT[env]:
        named = set(tool(data)); out.append((tool.__name__, bool(named - better), bool(named & better)))
    return seed, out

def main():
    env, start, times, path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    repeats = int(sys.argv[5]) if len(sys.argv) > 5 else 6
    workers = int(os.environ.get("WORKERS", "4"))
    with multiprocessing.Pool(workers) as pool, open(path, "w") as f:
        for case in CASES:
            total = {}
            for seed, result in pool.imap_unordered(one, [(env, s, case, repeats) for s in range(start, start + times)], chunksize=5):
                for name, false, found in result:
                    t = total.setdefault(name, ([], [])); t[0].extend([seed] * false); t[1].extend([seed] * found)
            for name, (false, found) in total.items():
                f.write(json.dumps({"tool": name, **case, "times": times, "false_win": len(false), "found": len(found), "false_seeds": sorted(false), "found_seeds": sorted(found)}) + "\n"); f.flush()

if __name__ == "__main__": main()
