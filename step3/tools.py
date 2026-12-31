"""Ask each tool which changes beat the original. Every function takes [original, change 1, ...] as
made_up.scores returns them, and gives back the numbers of the changes the tool calls better.
Each tool is imported only when asked for, because each lives in its own environment."""
from made_up import average

ALPHA = 0.05

def deepeval_average(versions, margin=0.01):
    """DeepEval's plain average, with the 0.01 margin of its prompt optimizer."""
    mean = lambda runs: sum(average(runs)) / len(runs[0])
    return [i for i, v in enumerate(versions) if i and mean(v) - mean(versions[0]) >= margin]

def _mlflow(versions, pick, alpha):
    import numpy as np
    from mlflow.genai.evaluation.comparison import significance_tests as t
    a, out = np.array(pick(versions[0]), dtype=float), []
    for i, v in enumerate(versions[1:], 1):
        b = np.array(pick(v), dtype=float); d = b - a; d[np.isclose(b, a, rtol=1e-9, atol=0.0)] = 0.0
        test = t._mcnemar if np.isin(np.concatenate([a, b]), (0.0, 1.0)).all() else t._wilcoxon
        if d.mean() > 0 and test(d)[1] < alpha: out.append(i)  # the rule of assert_improved()
    return out

def _kiln(versions, pick, alpha):
    from kiln_server import statistics_lib as t
    a, out = pick(versions[0]), []
    for i, v in enumerate(versions[1:], 1):
        b = pick(v)
        if all(x in (0, 1) for x in a + b):  # operation mcnemar_paired
            lost, won = sum(x > y for x, y in zip(a, b)), sum(y > x for x, y in zip(a, b))
            significant = t.mcnemar_exact_p(lost, won) < alpha
        else:  # operation compare_paired
            p = t.wilcoxon_signed_rank_p([y - x for x, y in zip(a, b)])
            if p is None:
                _, low, high = t.paired_bootstrap_diff_ci(a, b, confidence=1 - alpha)
                significant = low > 0 or high < 0
            else: significant = p < alpha
        if significant and sum(b) > sum(a): out.append(i)
    return out

first = lambda runs: runs[0]
def mlflow_one(v): return _mlflow(v, first, ALPHA)
def mlflow_average(v): return _mlflow(v, average, ALPHA)
def mlflow_strict(v): return _mlflow(v, average, ALPHA / (len(v) - 1))
def kiln_one(v): return _kiln(v, first, ALPHA)
def kiln_average(v): return _kiln(v, average, ALPHA)
def kiln_strict(v): return _kiln(v, average, ALPHA / (len(v) - 1))

def _run(name, scores, **knobs):
    return {"run": name, "scores": {f"{i:04}": s for i, s in enumerate(scores)}, "cost": None, "knobs": knobs}

def verdict_average(versions):
    """tune-verdict, each question averaged over its repeats, every change against --base."""
    from tune_verdict.verdict import decide
    runs = [_run(f"{i:03}", average(v)) for i, v in enumerate(versions)]
    table = decide(runs[1:], base=runs[0], alpha=ALPHA)["runs"]
    return sorted(int(r["run"]) for r in table if r["vs_base"]["result"] == "better")

def verdict_repeats(versions):
    """tune-verdict as in step 2: the settings part, one change at a time, 0.05 split by hand."""
    from tune_verdict.verdict import decide
    out = []
    for i, v in enumerate(versions[1:], 1):
        runs = [_run(f"{n}-{r}", s, version=n, seed=r) for n, w in (("original", versions[0]), ("change", v)) for r, s in enumerate(w)]
        if decide(runs, alpha=ALPHA / (len(versions) - 1))["settings"]["winner"] == "version=change": out.append(i)
    return out

def verdict_changes(versions):
    """tune-verdict changes: every change against the original, over the repeats of each."""
    from tune_verdict.changes import judge
    data = [{"name": f"{i:03}", "metric": None, "runs": [dict(enumerate(r)) for r in v]} for i, v in enumerate(versions)]
    return sorted(int(name) for name in judge(data, ALPHA)["better"])

BY_ENVIRONMENT = {"changes": [verdict_changes], "repeats": [verdict_repeats], "mlflow": [mlflow_one, mlflow_average, mlflow_strict], "kiln": [kiln_one, kiln_average, kiln_strict],
                  "verdict": [deepeval_average, verdict_average, verdict_repeats]}
