# Step 4 result

Rules: `PLAN.md`, committed before each run. The numbers below are the **second run**
(`step4/final/`, seeds 20,001 to 21,000), made after a review found a fault in the first version of
the command. The first run's files stay beside it. 1,000 rounds in each of 12 cases, with 6 and with
3 repeats. `python3 step3/contest.py step4/final/*-6.jsonl` (or `-3`) prints every table.

**In short: `tune-verdict changes` is the only setup here that both kept false wins at 5% in every
case and still finds gains with 3 repeats. It finds fewer small gains than MLflow's and Kiln's
averages.** Of the two aims, the first was met. The second, no loss to the 0.7.0 setup, was not:
with 6 repeats it lost two of six cases narrowly.

## False wins, nothing changed

| Setup, 6 repeats | 1 | 5 | 20 | 1, drift | 5, drift | 20, drift |
|:--|--:|--:|--:|--:|--:|--:|
| **`tune-verdict changes`** | 1.0% | 0.2% | 0.6% | 1.3% | 1.3% | 1.6% |
| MLflow, averages | 1.7% | 9.0% | 19.5% | 9.1% | 26.3% | 49.7% |
| Kiln, averages | 1.7% | 8.8% | 19.7% | 9.1% | 26.3% | 49.5% |
| MLflow, level divided by hand | 1.7% | 2.2% | 1.8% | 9.1% | 12.2% | 16.9% |
| Kiln, level divided by hand | 1.7% | 1.6% | 1.1% | 9.1% | 10.6% | 12.9% |

With 3 repeats: 1.6%, 0.6%, 0.6%, and with drift 1.7%, 3.1%, 4.3%. Drift is a stress test: step 2's
real scores showed no clear sign of it.

## Real gains found, no drift

| Setup | 1 change: +5 | +10 | +20 | 5 changes: +5 | +10 | +20 |
|:--|--:|--:|--:|--:|--:|--:|
| **`tune-verdict changes`**, 6 repeats | 26.7% | 78.8% | 99.1% | 10.0% | 47.8% | 95.5% |
| MLflow, level divided by hand, 6 | 34.8% | 84.7% | 99.3% | 15.6% | 58.8% | 96.2% |
| tune-verdict 0.7.0, whole repeats, 6 | 25.4% | 80.6% | 99.2% | 6.3% | 46.7% | 96.5% |
| **`tune-verdict changes`**, 3 repeats | 11.2% | 42.6% | 94.0% | 4.2% | 17.9% | 76.3% |
| MLflow, level divided by hand, 3 | 18.8% | 57.0% | 98.7% | 6.8% | 31.3% | 92.4% |
| tune-verdict 0.7.0, whole repeats, 3 | 0% | 0% | 0% | 0% | 0% | 0% |

- **Losses to MLflow and Kiln:** 5 and 10 point gains with 6 repeats, and every gain with 3. With 3
  repeats and five changes, one run of each finds as many or more. Those setups break the 5% limit
  under drift; allowing for drift is what costs the gains.
- **Against 0.7.0's setup, 6 repeats:** one win, three ties, two losses (78.8% to 80.6%, 95.5% to
  96.5%). With 3 repeats: six wins.
- With uneven repeats, 3 against 12 or 20, and drift, false claims reach 6 to 8% in a separate
  simulation. The command says so.

## Real scores from step 2 (not a fresh test)

Fact check: the four expected answers. G-Eval: `original#2`, the unchanged prompt, is called
**better (p 0.019), a false win**, as with every other tool's averages.

## Ease

One command and no script, from the files DeepEval saves:
`tune-verdict changes results/original results/short`. Step 3 needed 18 lines. The files must be
saved in one folder per version. MLflow and Kiln were not given a new route.
