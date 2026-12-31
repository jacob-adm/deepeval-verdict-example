# Step 2: did the change help?

Written before any held-back question was answered. The practice questions chose the prompts.

**Practice, facts right of 50.** Original 40, 45, 42. Vague 45, 41, 44. Question twice 41, 43, 42.
Example 43, 40, 41. Quote first 38, 37, 30. All facts 20, 22, 13. Short, question twice 26. Playful
24. Short 11. After one run vague led by 5; after three it led by 1.

**Four changes, each compared with the original on the 50 questions in `data/heldback.jsonl`:**

| Name | Change | Expected |
|:--|:--|:--|
| `original#2` | none, only other random seeds | can't tell |
| `short` | asks for one short sentence, Yes or No if it fits | worse |
| `vague` | the best attempt at a better prompt found in practice | unknown |
| `original@qwen3:8b` | the same prompt on a larger model | better |

The larger model was added because no prompt was clearly better in practice. Without a change that
should help, a "can't tell" would not show whether a real gain can be found.

- **Answers:** `llama3.2:1b` at Ollama's default settings unless the change says otherwise, at most
  160 tokens, 6 repeats of every version: 1,500 answers.
- **Main score:** the fact check in `data/facts.py`. Its rules are frozen with this commit. Mistakes
  found later are reported, not repaired.
- **Second scores:** DeepEval 4.3.7 G-Eval, set up as in step 1, and the 2024 MiniLM similarity. The
  judge is `qwen3:8b`, so for `original@qwen3:8b` it grades its own model; read that score with care.
- **Verdict:** tune-verdict 0.7.0, each change against the original over its 6 repeats, alpha 0.0125
  (0.05 over 4 changes). It says better, worse or can't tell.
- **Beside it:** what someone would conclude from one run of each version, for all 36 ways to pair a
  run of the original with a run of the change, using DeepEval's 0.01 margin on the average.

Everything runs once. An interrupted run is continued. All results are reported, expected or not.
