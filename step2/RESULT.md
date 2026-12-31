# Step 2 result: did the change help?

Run once on 2026-12-30 by the rules in PLAN.md (commit a1cd10f): 1,500 answers to 50 held-back
questions, 6 runs of each version.

| Change | Original, facts right | Change, facts right | tune-verdict | p | Expected |
|:--|--:|--:|:--|--:|:--|
| none (`original#2`) | 70.7% | 74.3% | can't tell | 0.327 | can't tell |
| `short` | 70.7% | 22.7% | worse | 0.002 | worse |
| `vague` | 70.7% | 72.7% | can't tell | 0.678 | unknown |
| `original@qwen3:8b` | 70.7% | 96.3% | better | 0.002 | better |

G-Eval gives the same four verdicts. The 2024 similarity score calls `vague` worse; the other two
scores cannot tell.

**One run each instead.** All 36 ways to pair one run of the original with one run of the change,
calling a gap above 0.01 a difference:

| Change | Fact check | G-Eval |
|:--|:--|:--|
| none | 22 better, 11 worse, 3 same | 27 better, 5 worse, 4 same |
| `short` | 36 worse | 36 worse |
| `vague` | 18 better, 16 worse, 2 same | 20 better, 9 worse, 7 same |
| `original@qwen3:8b` | 36 better | 36 better |

So with nothing changed, one run each would have reported a difference 33 times of 36 by the fact
check and 32 of 36 by G-Eval. The 36 pairs share 12 runs, so they are not 36 separate tests.

**How far the scores can be trusted**

- The fact check and G-Eval (0.5 or more counts as right) agree on 85% of the original's answers,
  88% of its repeat, 99% of `short`, 77% of `vague` and 100% of `original@qwen3:8b`.
- Reading the disagreements showed fact check mistakes both ways. It is too generous with long,
  muddled answers that hold the right words, most often from `vague`. It was not changed.
- `qwen3:8b` judged its own answers in the last row. The fact check does not depend on it.
- The similarity score put a wrong answer above a right one to the same question in 767 of 2,863
  pairs (27%), with right and wrong taken from the fact check.

**Limits:** one short made-up document, one small model, one judge, 50 questions. "Can't tell" does
not mean "no difference": `vague` may be a little better or worse than this test can see.

## Output

```

fact
  original             mean 0.707  runs 0.66 0.78 0.72 0.72 0.60 0.76
  original#2           mean 0.743  runs 0.76 0.70 0.78 0.70 0.74 0.78  one run says {'better': 22, 'worse': 11, 'same': 3} of 36
  short                mean 0.227  runs 0.24 0.22 0.20 0.22 0.22 0.26  one run says {'worse': 36} of 36
  vague                mean 0.727  runs 0.74 0.72 0.70 0.82 0.70 0.68  one run says {'better': 18, 'worse': 16, 'same': 2} of 36
  original@qwen3:8b    mean 0.963  runs 0.96 0.96 0.96 0.98 0.96 0.96  one run says {'better': 36} of 36

geval
  original             mean 0.524  runs 0.50 0.58 0.50 0.53 0.46 0.57
  original#2           mean 0.568  runs 0.57 0.55 0.55 0.56 0.59 0.60  one run says {'better': 27, 'same': 4, 'worse': 5} of 36
  short                mean 0.188  runs 0.19 0.19 0.16 0.19 0.18 0.22  one run says {'worse': 36} of 36
  vague                mean 0.544  runs 0.57 0.57 0.50 0.58 0.52 0.52  one run says {'better': 20, 'same': 7, 'worse': 9} of 36
  original@qwen3:8b    mean 0.828  runs 0.83 0.83 0.82 0.83 0.83 0.83  one run says {'better': 36} of 36

similarity
  original             mean 0.375  runs 0.36 0.39 0.36 0.39 0.36 0.39
  original#2           mean 0.384  runs 0.39 0.39 0.38 0.38 0.38 0.38  one run says {'better': 18, 'same': 13, 'worse': 5} of 36
  short                mean 0.221  runs 0.22 0.23 0.21 0.23 0.22 0.23  one run says {'worse': 36} of 36
  vague                mean 0.326  runs 0.32 0.32 0.32 0.35 0.32 0.32  one run says {'worse': 36} of 36
  original@qwen3:8b    mean 0.453  runs 0.45 0.45 0.45 0.45 0.45 0.46  one run says {'better': 36} of 36
original#2   fact       original 0.707  change 0.743  -> can't tell  (p 0.3268)
short        fact       original 0.707  change 0.227  -> worse  (p 0.0022)
vague        fact       original 0.707  change 0.727  -> can't tell  (p 0.6784)
original@qwen3:8b fact       original 0.707  change 0.963  -> better  (p 0.0022)
original#2   geval      original 0.524  change 0.568  -> can't tell  (p 0.0563)
short        geval      original 0.524  change 0.188  -> worse  (p 0.0022)
vague        geval      original 0.524  change 0.544  -> can't tell  (p 0.5394)
original@qwen3:8b geval      original 0.524  change 0.828  -> better  (p 0.0022)
original#2   similarity original 0.375  change 0.384  -> can't tell  (p 0.2078)
short        similarity original 0.375  change 0.221  -> worse  (p 0.0022)
vague        similarity original 0.375  change 0.326  -> worse  (p 0.0022)
original@qwen3:8b similarity original 0.375  change 0.453  -> better  (p 0.0022)
```
