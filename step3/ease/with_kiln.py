import json, sys, urllib.request
from statistics import mean
versions = json.load(open(sys.argv[1]))
average = {name: [mean(questions[q]) for q in versions["original"]] for name, questions in versions.items()}
for name in list(versions)[1:]:
    body = {"operation": "compare_paired", "values_a": average["original"], "values_b": average[name]}
    request = urllib.request.Request("http://localhost:8757/api/statistics", json.dumps(body).encode(), {"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(request))
    print(name, "same" if not r["significant"] else "better" if r["mean_delta"] > 0 else "worse", r["wilcoxon_p"])
