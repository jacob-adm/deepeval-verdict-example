# Step 1 result: go on

Run 2026-12-25, 500 of 500 scores, rule from PLAN.md (commit 9e4fc06).

| Pair | A average | B average | Gap | Questions that changed score |
|--:|--:|--:|--:|--:|
| 1 | 0.788 | 0.720 | 0.068 | 24 of 50 |
| 2 | 0.718 | 0.760 | 0.042 | 22 of 50 |
| 3 | 0.722 | 0.794 | 0.072 | 24 of 50 |
| 4 | 0.754 | 0.704 | 0.050 | 21 of 50 |
| 5 | 0.754 | 0.722 | 0.032 | 25 of 50 |

Largest gap 0.072. Above 0.01: 5 of 5. Above 0.02: 5. Above 0.05: 2.

Rule: GO ON

- Nothing differed between A and B except the random seed of each answer.
- The direction was mixed: B was higher in 2 pairs and lower in 3.
- 45 answers came back word for word more than once for the same question. The judge gave each the
  same score every time, so here the movement comes from the answers, not from the judge.

**Limits:** one small answering model (`llama3.2:1b`) at its default temperature, one judge with
thinking off, one short document, 50 questions. A larger model, a lower temperature or more
questions may move less. How often the judge is right was not measured.
