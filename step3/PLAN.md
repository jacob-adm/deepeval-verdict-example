# Step 3: tune-verdict beside MLflow, Kiln and DeepEval's average

Written before the final run. A trial of 200 rounds on other seeds (`trial.jsonl`) chose the setups.

**The question every tool gets:** an original and 1, 5 or 20 changes, each run 6 times on the same
50 questions, scored right or wrong. Which changes are better than the original?

**Setups**

| Name | What it does |
|:--|:--|
| `deepeval_average` | DeepEval 4.3.7: plain averages, 0.01 margin, the default of its prompt optimizer |
| `mlflow_one` | MLflow 3.19.0 `compare_evaluations` and `assert_improved`, one run of each, as documented |
| `mlflow_average` | the same with each question averaged over its repeats, which MLflow does for several scores of one name on a question |
| `kiln_one` | Kiln 1.3.1 statistics, `mcnemar_paired` on one run of each, as documented |
| `kiln_average` | Kiln 1.3.1 `compare_paired` on each question's average |
| `mlflow_strict`, `kiln_strict` | the averages again, with 0.05 divided by the number of changes by hand. MLflow's guide advises a stricter level for several scorers; neither project documents this for several versions |
| `verdict_average` | tune-verdict 0.7.0, each question averaged over its repeats, every change against `--base`. Its documentation says to do this when answers vary |
| `verdict_repeats` | tune-verdict 0.7.0 judging whole repeats, as in step 2, 0.05 divided by hand |

`verdict_average` is our entry in tests 1 and 2. `verdict_repeats` is our entry in test 1b.

**Made-up scores** (`made_up.py`): 1,000 rounds per case, seeds 1 to 1,000, 12 cases.

- **Test 1, false wins.** Nothing changed; a tool that names any change better has a false win. A
  tool holds 5% unless its count is too high for a true 5% (one-sided, 0.01).
- **Test 1b, drift.** The same, but every uncertain question of one repeat moves together, by 10
  points on average deviation, as when a judge is stricter for a whole run. **Step 2's real scores
  showed no clear sign of this**, so it is a stress test, not a picture of that data.
- **Test 2, real gains.** One change is better by 5, 10 or 20 points. Compared only with rivals that
  hold 5% for that number of changes, on the same made-up scores: win or loss if an exact paired
  test gives p < 0.01, otherwise a tie.

**Real scores** (`real.py`): step 2's four changes through each tool's public interface: MLflow
`evaluate` and `compare_evaluations`, Kiln's `POST /api/statistics`, the `tune-verdict` command.
This also checks that `tools.py` gives the same answers as those interfaces.

**Test 3, ease** (`ease/`): the shortest correct program for each, from DeepEval scores to an answer
for four changes, formatted by the same formatter. Counted: lines of code, commands, programs that
must be running, packages and megabytes installed in a new environment.

**We win overall** if tune-verdict holds 5% in test 1, has no loss in test 2, and takes fewer steps.
Ties are called ties. The `strict` rows count in test 2 like any other rival.

**Known before the run, from the trial:** with one change the averaged setups looked equal, and the
`strict` setups looked equal to ours for several changes. One run against six is not a fair contest
of tests, only of what each tool documents. The statistics are standard ones and none is ours.
