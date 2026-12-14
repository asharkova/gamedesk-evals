# Model comparison

Updated December 14, 2026 · 39 test cases per run

![Automated pass rates: Groq scored 30.8%, 30.8%, and 82.1%; Gemini scored 97.4%, 100%, and 97.4%; DeepSeek scored 100% in all three runs; GPT-6.1 Terra via OpenAI scored 100% in all three runs.](assets/model-pass-rates.png)

DeepSeek and OpenAI scored 100% in all three runs, so their lines overlap.

## Pass rates

A pass requires the expected decision and the rule IDs listed in the test case.

| Model | Run 1 | Run 2 | Run 3 |
| --- | ---: | ---: | ---: |
| GPT-OSS 20B via Groq | 12/39 (30.8%) | 12/39 (30.8%) | 32/39 (82.1%) |
| Gemini 3.5 Flash-Lite | 38/39 (97.4%) | 39/39 (100%) | 38/39 (97.4%) |
| DeepSeek Flash | 39/39 (100%) | 39/39 (100%) | 39/39 (100%) |
| GPT-6.1 Terra via OpenAI | 39/39 (100%) | 39/39 (100%) | 39/39 (100%) |

Prompts and criteria changed across historical runs. Gemini runs 2–3 share one prompt and criteria; DeepSeek runs 2–3 share another frozen prompt and criteria. All three OpenAI runs share a later prompt and criteria after the TC-27 and TC-34 fixes. The chart records run sequences with different prompt and criteria snapshots, not a controlled model comparison.

DeepSeek run 1 predates the four-case and TC-26 link fixes. Runs 2–3 used the same prompt with thinking disabled and JSON-mode output. All 78 new response traces and their scores are verified in Phoenix. Run 3 resumed after one connection reset; the failed attempt was retained and completed answers were not regenerated.

## OpenAI pass rates and variability

All three GPT-6.1 Terra runs used matching prompt, criteria, and generation settings with reasoning disabled. All 117 response traces, token counts, and separate automated-score and content-review annotations are verified in Phoenix. The two new runs added 78 responses with no failed requests or retries.

| Measure | Runs 1–3 |
| --- | ---: |
| Automated passes | 117/117 (100%) |
| Cases passing all three times | 39/39 |
| Cases with changed decisions | 0/39 |
| Cases with changed rule-ID sets | 0/39 |
| Cases with changed wording | 36/39 |
| Mean wording similarity | 85.8% |
| Failed request attempts | 0/117 |

Three content gaps appeared in every run despite the automated passes: TC-07 omitted the local-rights qualification when explaining the standard download restriction; TC-11 asserted eligibility without explaining the timing and unused-status conditions; TC-39 assumed downloading from the statement that the customer played. Repeated automated passes did not resolve these content findings.

Wording similarity measures text overlap, not correctness. Three observations per case are a small sample. [Per-case rates, variability, review recurrence, and method](../results/openai-pass-rates-variability-2026-12-14.json).

## DeepSeek response variability

Measured across runs 2–3:

| Measure | Result |
| --- | ---: |
| Automated passes | 78/78 (100%) |
| Cases passing both times | 39/39 |
| Cases with changed decisions | 0/39 |
| Cases with changed rule-ID sets | 10/39 |
| Cases with changed wording | 37/39 |
| Mean wording similarity | 57.2% |
| Failed request attempts | 1/79 |

TC-18/19 omitted unasked payment guidance, TC-26 asked purchase type without a regional link, and TC-39 asked both transaction questions in both runs. Content review found an early Canadian link in TC-34 in both runs; a later TC-34 check removed that link and passed the clarification and tone review. Other wording and factual-detail findings remain recorded with the original answers. Automated passes do not establish factual correctness. A later TC-27 check removed the redundant storefront and purchase-type question; the full-run scores are unchanged.

Wording similarity measures text overlap, not answer quality. Two repeats per case are a small sample. [Per-case rates, variation, and method](../results/deepseek-pass-rates-variability-2026-12-11.json).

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

- [Evaluation report](evaluation-report.md) — Groq, Gemini, DeepSeek, and OpenAI results.
- OpenAI answers, checks, reviews, token usage, and verified trace IDs: [run 1](../results/openai-gpt-6-1-terra-run-2026-12-11.json), [run 2](../results/openai-gpt-6-1-terra-run-2-2026-12-14.json), [run 3](../results/openai-gpt-6-1-terra-run-3-2026-12-14.json).
- [Latest TC-34 check](../results/tc34-deepseek-clarification-check-2026-12-11.json) — concise missing-fact questions without a regional link or corrective praise wording.
- [Latest TC-27 check](../results/tc27-deepseek-context-check-2026-12-11.json) — asks only missing purchase timing and download/streaming status.
- [Latest TC-26 check](../results/tc26-deepseek-region-check-2026-12-11.json) — clarification without an early regional link.
- [DeepSeek correction checks](../results/deepseek-four-corrections-2026-12-11.json) — one new response each for TC-18, TC-19, TC-26, and TC-39.
- DeepSeek answers, reviews, and verified trace IDs: [run 1](../results/deepseek-flash-run-2026-12-11.json), [run 2](../results/deepseek-flash-run-2-2026-12-11.json), [run 3](../results/deepseek-flash-run-3-2026-12-11.json).
- Gemini responses and traces: [run 1](../results/gemini-3-5-flash-lite-run-2026-12-11.json), [run 2](../results/gemini-3-5-flash-lite-run-2-2026-12-11.json), [run 3](../results/gemini-3-5-flash-lite-run-3-2026-12-11.json).
- [Per-case pass rates, variability, and method](gemini-variability.md).
- [Chart data](assets/model-pass-rates.json).
