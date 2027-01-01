# Did the change help? DeepEval and tune-verdict together

You change a prompt and the score goes up. Was it the change, or luck?

[DeepEval](https://github.com/confident-ai/deepeval) scores the answers.
[tune-verdict](https://github.com/jacob-adm/tune-verdict) says whether the difference is larger than
the noise. This example runs both on a small question answering app with known right answers.

## What it shows

A small model answers 50 questions about a one-page policy. Every version ran 6 times.

| Version | What changed | Facts right | tune-verdict |
|:--|:--|--:|:--|
| `original` | | 71% | |
| `same-again` | nothing, only other random seeds | 74% | can't tell |
| `short` | asks for one short sentence | 23% | worse |
| `vague` | the best prompt found in practice | 73% | can't tell |
| `larger-model` | same prompt, larger model | 96% | better |

Comparing one run of `original` with one run of `same-again` would have shown a difference in 33 of
the 36 ways to pair them, though nothing had changed.

**The AI judge was fooled.** Scored by DeepEval's G-Eval instead of the fact check, `same-again` is
called better, with p = 0.02. That is wrong. A verdict removes most false wins, not all of them.
MLflow and Kiln, given each question's average, made the same mistake. With their level divided by
hand, as described below, they did not.

## Run it

Python 3.11 or later, on macOS, Linux or Windows. No model, key or account: it replays 1,500 saved
answers through DeepEval, in about a minute.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python example.py
tune-verdict changes results/original results/same-again results/short results/vague results/larger-model --metric Facts
```

On Windows the second line is `.venv\Scripts\activate`.

Use `--metric Judge` for the AI judge's scores.

To make new answers on your own machine, install [Ollama](https://ollama.com), then:

```sh
ollama pull llama3.2:1b
ollama pull qwen3:8b
python -m pip install -r requirements-live.txt
python example.py --live --out live
```

Every answer is new, so the numbers will differ. The full run makes 1,500 answers and has the judge
score each one; try `--questions 10 --repeats 3` first.

## Use it on your own prompt

1. Save each version's DeepEval results in its own folder:
   `evaluate(cases, metrics=[metric], display_config=DisplayConfig(results_folder="results/short"))`
2. Do that at least 3 times for every version, with new answers each time. 6 is much better: in
   simulations it found a 10 point gain in 79% of rounds, against 43% with 3.
3. Run `tune-verdict changes results/original results/short`.

## Beside MLflow and Kiln

[MLflow](https://mlflow.org) and [Kiln](https://github.com/Kiln-AI/Kiln) also compare runs question by
question. I gave all three tools the same made-up scores, where the true answer is known: 50
questions, 6 runs of each version, 1,000 rounds per case. MLflow 3.19.0 and Kiln 1.3.1 got each
question's average over the runs.

| | tune-verdict | MLflow | Kiln |
|:--|--:|--:|--:|
| False win, 1 version with no change | 1.0% | 1.7% | 1.7% |
| False win, 20 versions with no change | 0.6% | 19.5% | 19.7% |
| The same, when a judge is stricter in some runs | 1.6% | 49.7% | 49.5% |
| Finds a real gain of 10 points, 1 change | 78.8% | 84.7% | 84.5% |
| Finds a real gain of 5 points, 1 change | 26.7% | 34.8% | 34.8% |

- **tune-verdict is harder to fool.** It corrects for the number of versions and allows for runs that
  are high or low as a whole.
- **MLflow and Kiln find more small gains.** That is the price of the caution.
- Dividing the significance level by the number of versions by hand brings MLflow and Kiln to 1.8%
  and 1.1% on 20 versions. It does not help when the judge changes between runs.
- I saw no clear sign of such a judge in the real scores here.
- I wrote tune-verdict. The rules were written down before each run and every result is in this
  repository, including the cases it lost.

## Limits

- One made-up document, one small model, one judge, 50 questions.
- "Can't tell" does not mean two versions are equally good.
- The fact check is a set of patterns. It is sometimes too kind to long, muddled answers.
- The larger model also served as the AI judge, so it graded its own answers.

## Files

| | |
|:--|:--|
| `example.py` | The example |
| `data/` | The policy, the questions and the fact check |
| `step1/` | How far scores move when nothing changes |
| `step2/` | The prompts, the 1,500 answers and their scores |
| `step3/` | MLflow, Kiln and DeepEval's average beside tune-verdict 0.7.0 |
| `step4/` | The same with `tune-verdict changes`, released in 0.9.0. The numbers above are in `step4/final/` |

Each step has a `PLAN.md`, written before its results, and a `RESULT.md`.

## License

Apache License 2.0; see [LICENSE](LICENSE).
