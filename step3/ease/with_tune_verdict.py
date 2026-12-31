import json, subprocess, sys
from statistics import mean
versions = json.load(open(sys.argv[1]))
for i, (name, questions) in enumerate(versions.items()):
    run = {"format": "tune-verdict-run/1", "run": name, "scores": {q: mean(s) for q, s in questions.items()}}
    json.dump(run, open(f"run{i}.json", "w"))
files = [f"run{i}.json" for i in range(1, len(versions))]
result = subprocess.run(["tune-verdict", "verdict", "--json", "--base", "run0.json", *files], capture_output=True, text=True)
for row in json.loads(result.stdout)["runs"]:
    print(row["run"], row["vs_base"]["result"], row["vs_base"]["p"])
