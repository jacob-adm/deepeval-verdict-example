# Step 4 result

Rules: `PLAN.md`, committed before this run. New seeds, 1,000 rounds in each of 12 cases, with 6 and
with 3 repeats. `python3 step3/contest.py step4/*-6.jsonl` (or `-3`) prints every table.

**In short: `tune-verdict changes` is the only setup here that both kept false wins at 5% in every
case and still finds gains with 3 repeats. When judges do not drift it finds fewer small gains than
MLflow's and Kiln's averages.** Both aims in the plan were met; the losses were expected there.

## False wins, nothing changed

| Setup, 6 repeats | 1 | 5 | 20 | 1, drift | 5, drift | 20, drift |
|:--|--:|--:|--:|--:|--:|--:|
| **`tune-verdict changes`** | 1.5% | 0.9% | 0.5% | 2.3% | 2.0% | 2.0% |
| MLflow, averages | 3.0% | 8.4% | 19.0% | 9.6% | 28.2% | 48.6% |
| Kiln, averages | 2.8% | 8.1% | 19.3% | 9.6% | 28.4% | 48.4% |
| MLflow, level divided by hand | 3.0% | 2.4% | 1.4% | 9.6% | 14.4% | 15.8% |
| Kiln, level divided by hand | 2.8% | 2.2% | 0.9% | 9.6% | 13.0% | 13.2% |

With 3 repeats: 0.6%, 0.7%, 0.4%, and with drift 2.1%, 1.9%, 3.8%. It held 5% in all 24 cells.
Drift is a stress test: step 2's real scores showed no clear sign of it.

## Real gains found, no drift

| Setup | 1 change: +5 | +10 | +20 | 5 changes: +5 | +10 | +20 |
|:--|--:|--:|--:|--:|--:|--:|
| **`tune-verdict changes`**, 6 repeats | 31.3% | 78.5% | 99.9% | 10.0% | 50.5% | 96.8% |
| MLflow, level divided by hand, 6 | 41.2% | 84.1% | 99.6% | 15.9% | 61.0% | 96.6% |
| tune-verdict 0.7.0, whole repeats, 6 | 27.8% | 79.1% | 99.9% | 8.0% | 48.7% | 97.5% |
| **`tune-verdict changes`**, 3 repeats | 12.7% | 44.7% | 95.4% | 2.7% | 19.6% | 80.8% |
| MLflow, level divided by hand, 3 | 18.4% | 56.9% | 98.4% | 5.7% | 31.8% | 92.4% |
| tune-verdict 0.7.0, whole repeats, 3 | 0% | 0% | 0% | 0% | 0% | 0% |

- **Losses:** to MLflow and Kiln on 5 and 10 point gains with 6 repeats, and on nearly every gain
  with 3. With 3 repeats and five changes it even found fewer 5 point gains than one run of each.
  Those setups cannot see drift; allowing for it is what costs the gains.
- Against the 0.7.0 setup: two wins and four ties with 6 repeats, six wins with 3.

## Real scores from step 2 (not a fresh test)

Fact check: the four expected answers. G-Eval: `original#2`, the unchanged prompt, is called
**better (p 0.019), a false win**, as with every other tool's averages.

## Ease

One command and no script, from the files DeepEval saves:
`tune-verdict changes results/original results/short`. Step 3 needed 18 lines. The result files must
be saved with one folder per version. MLflow and Kiln were not given a new route.
