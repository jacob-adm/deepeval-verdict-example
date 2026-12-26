# Step 1: how far does a DeepEval average move when nothing changed?

Written before the run. Timing trials of 4 questions (q03, q16, q31, q42) were seen first; their
scores are not used.

- **Versions:** A and B are the same prompt, the same model and the same settings. Only the random
  seed of each answer differs.
- **Questions:** the 50 in `data/questions.jsonl`, about `data/policy.md`.
- **Answers:** `llama3.2:1b` through Ollama at its default temperature, at most 160 tokens.
- **Score:** DeepEval 4.3.7 G-Eval, 0 to 1, with the three steps in `step1/run.py`. The judge is
  `qwen3:8b` at temperature 0 with thinking off, because thinking was too slow on this machine.
- **Runs:** 5 pairs, so 10 averages of 50 scores each.

**Rule:** go on if the gap between the A and B averages is above 0.01 in at least 1 of 5 pairs.
Otherwise stop. 0.01 is the default margin in DeepEval's own prompt optimizer.

This bar is low, so the result also lists every gap, the largest gap, how many are above 0.02 and
0.05, and how many questions changed score inside each pair. All 500 scores must be present; a
stopped run is continued, never restarted, and nothing is left out.

**Limits:** one small model, one judge, one short document. A larger answering model may move less.
