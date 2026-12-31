import json, sys
import mlflow
from mlflow.entities import Feedback
from mlflow.genai.scorers import scorer
versions = json.load(open(sys.argv[1]))
@scorer
def score(outputs):
    return [Feedback(name="score", value=s) for s in outputs]
runs = {}
for name, questions in versions.items():
    data = [{"inputs": {"question": q}, "outputs": s} for q, s in questions.items()]
    runs[name] = mlflow.genai.evaluate(data=data, scorers=[score]).run_id
for name in list(versions)[1:]:
    c = mlflow.genai.compare_evaluations(candidate_run_id=runs[name], baseline_run_id=runs["original"]).scorers["score"]
    print(name, "same" if c.p_value >= 0.05 else "better" if c.diff > 0 else "worse", c.p_value)
