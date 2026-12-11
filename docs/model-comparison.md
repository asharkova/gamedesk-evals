# Model comparison

Updated December 11, 2026 · 39 test cases per run

![Automated pass rates across three runs: GPT-OSS 20B via Groq scored 30.8%, 30.8%, and 82.1%; Gemini 3.5 Flash-Lite scored 97.4%, 100%, and 97.4%.](assets/model-pass-rates.png)

## Pass rates

A pass requires the expected decision and all required rule IDs.

| Model | Run 1 | Run 2 | Run 3 |
| --- | ---: | ---: | ---: |
| GPT-OSS 20B via Groq | 12/39 (30.8%) | 12/39 (30.8%) | 32/39 (82.1%) |
| Gemini 3.5 Flash-Lite | 38/39 (97.4%) | 39/39 (100%) | 38/39 (97.4%) |
| DeepSeek Flash | 39/39 (100%) | — | — |

Prompts and criteria changed across the historical runs. Only Gemini runs 2–3 used the same prompt and criteria. The chart shows each model’s run sequence, not simultaneous trials; the gap cannot be attributed to model choice alone.

DeepSeek has one run, so its response variability is not measured and it is not included in the three-run chart. It used the same policy prompt and criteria as Gemini runs 2–3, with JSON-mode formatting guidance and thinking disabled. Despite 39 automated passes, content review found issues in TC-18, TC-19, TC-26, and TC-39. Four correction checks passed with the requested changes. A further TC-26 check removed the early Canadian link and passed both automated checks and content review. These checks do not change the original 39/39 full-run score.

## Gemini response variability

Measured across runs 2–3 with minimal reasoning:

| Measure | Result |
| --- | ---: |
| Automated passes | 77/78 (98.7%) |
| Cases passing both times | 38/39 |
| Cases with changed decisions | 1/39 |
| Cases with changed rule-ID sets | 15/39 |
| Cases with changed wording | 34/39 |
| Mean wording similarity | 76.9% |

**TC-03 passed once and failed once.** In the failing answer, the bot asked whether streaming had started even though the customer had already confirmed it. TC-05 passed in both new runs after its clarification fix.

Wording variation does not establish a factual error. The automated checks do not assess factual correctness, and two same-prompt runs are a small sample. Comparable Groq repeatability has not been measured here.

## Evidence

- [Evaluation report](evaluation-report.md) — Groq, Gemini, and DeepSeek results.
- [Latest TC-26 check](../results/tc26-deepseek-region-check-2026-12-11.json) — clarification without an early regional link.
- [DeepSeek correction checks](../results/deepseek-four-corrections-2026-12-11.json) — one new response each for TC-18, TC-19, TC-26, and TC-39.
- [DeepSeek run 1](../results/deepseek-flash-run-2026-12-11.json) — all 39 answers, agent review notes, and verified Phoenix trace IDs.
- Gemini responses and traces: [run 1](../results/gemini-3-5-flash-lite-run-2026-12-11.json), [run 2](../results/gemini-3-5-flash-lite-run-2-2026-12-11.json), [run 3](../results/gemini-3-5-flash-lite-run-3-2026-12-11.json).
- [Per-case pass rates, variability, and method](gemini-variability.md).
- [Chart data](assets/model-pass-rates.json).
