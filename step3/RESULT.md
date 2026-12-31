# Step 3 result

Rules: `PLAN.md`, committed before this run. 1,000 rounds in each of 12 cases, on one Mac.
`python3 step3/contest.py step3/result-*.jsonl` prints every table.

**In short: tune-verdict wins on many changes at once, ties on one change, and needs far less
installed. By the committed rule this is not an overall win,** because it takes as many commands as
MLflow, not fewer.

## Test 1, false wins: nothing changed, yet a change is called better

| Setup | 1 change | 5 changes | 20 changes |
|:--|--:|--:|--:|
| DeepEval's average, 0.01 margin | 39.8% | 72.7% | 90.2% |
| MLflow, one run | 0.9% | 5.0% | 13.0% |
| Kiln, one run | 0.9% | 5.0% | 13.0% |
| MLflow, averages | 2.0% | 9.5% | 20.8% |
| Kiln, averages | 1.8% | 9.3% | 20.4% |
| MLflow, averages, level divided by hand | 2.0% | 1.5% | 1.1% |
| Kiln, averages, level divided by hand | 1.8% | 1.3% | 0.6% |
| **tune-verdict, averages** | 1.6% | 1.1% | 1.4% |
| tune-verdict, whole repeats | 0.7% | 0.4% | 0.0% |

tune-verdict corrects for the number of changes by itself. A careful user gets the same from MLflow
or Kiln by dividing the level by hand.

## Test 1b, drift: a whole run judged more or less strictly

A stress test; step 2's real scores showed no clear sign of drift. With 1, 5 and 20 changes,
tune-verdict's averages fail too: 7.6%, 11.5%, 18.2%. MLflow's averages give 8.2%, 27.2%, 51.0%.
Only tune-verdict's whole repeats hold in all three: 1.7%, 0.9%, 1.1%.

## Test 2, real gains found, by tune-verdict's averages

- **One change:** 35.2%, 84.2% and 99.5% of gains of 5, 10 and 20 points. MLflow's averages 37.4%,
  83.4%, 99.2%, Kiln's 37.3%, 83.4%, 99.2%: **ties**.
- **Five changes:** 14.3%, 61.3%, 97.7%. MLflow divided by hand 15.1%, 60.2%, 97.5%: **ties**. Kiln
  divided by hand 13.8%, 58.1%, 96.5%: a tie, then two narrow wins.
- MLflow's and Kiln's undivided averages find more with five changes (about 37%, 83%, 99.8%), but
  are out of that contest because they break the 5% limit.
- Against one run of each: wins everywhere, but that is six runs against one.
- No losses. Whole repeats, the setup that survives drift, finds fewer small gains: 27.7% against
  35.2% with one change, 6.9% against 14.3% with five.

## Real scores from step 2, through each tool's public interface

| Change | Fact check, all three | G-Eval, all three |
|:--|:--|:--|
| none (`original#2`) | can't tell | **better: a false win** |
| `short` | worse | worse |
| `vague` | can't tell | can't tell |
| `original@qwen3:8b` | better | better |

On the G-Eval scores **every tool's averages, tune-verdict's included, called the unchanged prompt
better** (p 0.020, MLflow 0.029, Kiln 0.026). Whole repeats and the setups divided by hand did not.
tune-verdict's correction (Holm) is less strict on the third of four changes once two are clear.

## Test 3, ease

| | tune-verdict 0.7.0 | MLflow 3.19.0 | Kiln 1.3.1 |
|:--|--:|--:|--:|
| Lines of code | 18 | 21 | 28 |
| Commands | 2 | 2 | 4 |
| Must be running | nothing | nothing | its server |
| Packages installed | 1 | 86 | 181 |
| Size of the environment | 1 MB | 545 MB | 1,019 MB |

MLflow and Kiln do far more than this comparison; size is a cost only if this is all you need.
Kiln also has a desktop app, which was not measured.

## Notes on setup

- MLflow with its default workers and local database lost rows here (`QueuePool limit`), alone and
  beside other work. `MLFLOW_GENAI_EVAL_MAX_WORKERS=2` and `MLFLOW_ENABLE_ASYNC_TRACE_LOGGING=false`
  gave no warnings; the table uses that run.
- `pip install kiln-server` did not start with the newest dependencies. Kiln's own lock file did.
- In the made-up runs the tools' test functions are called directly. On the real scores they named
  the same changes as the public interfaces.
- One size (50 questions, 6 repeats), one shape of made-up scores, right or wrong only. Run on a Mac;
  nothing in it needs one, but Linux and Windows have not been tried.
