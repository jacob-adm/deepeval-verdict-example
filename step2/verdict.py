"""Turn scored answers into tune-verdict run files and ask whether each change beat the original.

usage: verdict.py ANSWERS SCORES RUNS_DIR --changes a,b [--metric fact|geval|similarity] [--alpha A]
Each change is compared with "original" on its own, over all repeats. ALPHA is already split.
"""
import argparse, json, pathlib, shutil, subprocess, sys, sysconfig

def runs(answers, scores, name, metric):
    """One run file per repeat of the prompt: {question id: score}."""
    out = {}
    for r in answers:
        if r["prompt"] == name: out.setdefault(r["repeat"], {})[r["id"]] = scores[r["id"], r["answer"]][metric]
    return [{"format": "tune-verdict-run/1", "run": f"{name}-{n}", "knobs": {"version": name, "seed": n}, "scores": s}
            for n, s in sorted(out.items())]

def answer(result, change):
    """better, worse or can't tell, from the settings part of a verdict of two versions."""
    settings = result["settings"]; rows = {r["knobs"]["version"]: r for r in settings["rows"]}
    if settings["winner"] is None: return "can't tell", rows
    return ("better" if rows[change]["setting"] == settings["winner"] else "worse"), rows

def safe(name):
    """A file name every system accepts: Windows refuses a colon."""
    return name.replace("#", "-").replace(":", "-")

def main():
    a = argparse.ArgumentParser(); a.add_argument("answers"); a.add_argument("scores"); a.add_argument("runs"); a.add_argument("--changes", required=True)
    a.add_argument("--metric", default="fact"); a.add_argument("--alpha", default="0.0125"); a.add_argument("--raw", action="store_true"); a = a.parse_args()
    answers = [json.loads(l) for l in open(a.answers)]
    scores = {(r["id"], r["answer"]): r for r in map(json.loads, open(a.scores))}
    for change in a.changes.split(","):
        d = pathlib.Path(a.runs) / safe(f"{change}-{a.metric}"); d.mkdir(parents=True, exist_ok=True); files = []
        for r in runs(answers, scores, "original", a.metric) + runs(answers, scores, change, a.metric):
            f = d / (safe(r["run"]) + ".json"); f.write_text(json.dumps(r)); files.append(str(f))
        exe = shutil.which("tune-verdict", path=sysconfig.get_path("scripts")) or sys.exit("tune-verdict is not installed for this Python")
        p = subprocess.run([exe, "verdict", *files, "--alpha", a.alpha, "--json"], capture_output=True, text=True)
        if p.returncode not in (0, 1): sys.exit(p.stderr)
        result = json.loads(p.stdout); (d / "verdict.out").write_text(p.stdout)
        if a.raw: print(json.dumps(result["settings"], indent=1)); continue
        word, rows = answer(result, change)
        print(f"{change:12} {a.metric:10} original {rows['original']['score']:.3f}  change {rows[change]['score']:.3f}  -> {word}  (p {next(r['vs_best']['p'] for r in rows.values() if 'vs_best' in r):.4f})")

if __name__ == "__main__": main()
