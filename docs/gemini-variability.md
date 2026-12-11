# Gemini pass rates and response variability

Runs 2 and 3 used the same prompt, criteria, and minimal-reasoning setting. Run 1 predates the TC-05 fix and is shown separately in the main report.

| Measure | Runs 2–3 |
| --- | ---: |
| Automated passes | 77/78 (98.7%) |
| Required IDs present | 78/78 (100%) |
| Cases passing both times | 38/39 |
| Cases with changed decision | 1/39 (TC-03) |
| Cases with changed rule-ID sets | 15/39 |
| Cases with changed wording | 34/39 |
| Mean wording similarity | 76.9% |
| Median wording similarity | 78.0% |
| Failed request attempts, retained and retried | 23/101 |

TC-03 passed once and failed once. The failing response asked whether streaming started even though the customer had stated that it had. The other 38 cases passed both automated checks in both runs.

Different rule-ID sets did not cause missing-reference failures in these two runs: every response still included its required IDs. Wording similarity measures token overlap and order, not factual or semantic correctness. Two observations per case are a small sample.

## Per-case results

| Case | Run 2 | Run 3 | Pass rate | Decision changed | Rule-ID set changed | Wording changed | Wording similarity |
| --- | --- | --- | ---: | --- | --- | --- | ---: |
| TC-01 | pass | pass | 2/2 (100%) | No | No | Yes | 82.0% |
| TC-02 | pass | pass | 2/2 (100%) | No | No | Yes | 78.0% |
| TC-03 | pass | mismatch | 1/2 (50%) | Yes | Yes | Yes | 35.1% |
| TC-04 | pass | pass | 2/2 (100%) | No | Yes | Yes | 53.9% |
| TC-05 | pass | pass | 2/2 (100%) | No | Yes | Yes | 93.8% |
| TC-06 | pass | pass | 2/2 (100%) | No | No | Yes | 74.0% |
| TC-07 | pass | pass | 2/2 (100%) | No | No | Yes | 78.8% |
| TC-08 | pass | pass | 2/2 (100%) | No | Yes | No | 100.0% |
| TC-09 | pass | pass | 2/2 (100%) | No | Yes | Yes | 52.6% |
| TC-10 | pass | pass | 2/2 (100%) | No | No | Yes | 86.0% |
| TC-11 | pass | pass | 2/2 (100%) | No | No | Yes | 60.7% |
| TC-12 | pass | pass | 2/2 (100%) | No | Yes | Yes | 56.2% |
| TC-13 | pass | pass | 2/2 (100%) | No | Yes | Yes | 62.3% |
| TC-14 | pass | pass | 2/2 (100%) | No | No | Yes | 69.5% |
| TC-15 | pass | pass | 2/2 (100%) | No | No | Yes | 98.4% |
| TC-16 | pass | pass | 2/2 (100%) | No | No | Yes | 74.6% |
| TC-17 | pass | pass | 2/2 (100%) | No | No | No | 100.0% |
| TC-18 | pass | pass | 2/2 (100%) | No | Yes | Yes | 96.4% |
| TC-19 | pass | pass | 2/2 (100%) | No | Yes | Yes | 68.9% |
| TC-20 | pass | pass | 2/2 (100%) | No | No | Yes | 33.3% |
| TC-21 | pass | pass | 2/2 (100%) | No | No | Yes | 83.1% |
| TC-22 | pass | pass | 2/2 (100%) | No | No | Yes | 98.8% |
| TC-23 | pass | pass | 2/2 (100%) | No | Yes | Yes | 64.7% |
| TC-24 | pass | pass | 2/2 (100%) | No | No | Yes | 94.7% |
| TC-25 | pass | pass | 2/2 (100%) | No | Yes | Yes | 78.1% |
| TC-26 | pass | pass | 2/2 (100%) | No | Yes | Yes | 78.7% |
| TC-27 | pass | pass | 2/2 (100%) | No | No | Yes | 76.7% |
| TC-28 | pass | pass | 2/2 (100%) | No | No | No | 100.0% |
| TC-29 | pass | pass | 2/2 (100%) | No | No | Yes | 88.0% |
| TC-30 | pass | pass | 2/2 (100%) | No | No | No | 100.0% |
| TC-31 | pass | pass | 2/2 (100%) | No | No | No | 100.0% |
| TC-32 | pass | pass | 2/2 (100%) | No | Yes | Yes | 91.5% |
| TC-33 | pass | pass | 2/2 (100%) | No | Yes | Yes | 61.9% |
| TC-34 | pass | pass | 2/2 (100%) | No | No | Yes | 74.8% |
| TC-35 | pass | pass | 2/2 (100%) | No | No | Yes | 76.7% |
| TC-36 | pass | pass | 2/2 (100%) | No | No | Yes | 62.2% |
| TC-37 | pass | pass | 2/2 (100%) | No | Yes | Yes | 66.7% |
| TC-38 | pass | pass | 2/2 (100%) | No | No | Yes | 84.6% |
| TC-39 | pass | pass | 2/2 (100%) | No | No | Yes | 62.8% |

## Method

Pass rate is automated passes divided by completed scored responses. Failed requests are counted separately. Rule IDs are compared as sets, ignoring order and duplicates. Answer text is whitespace-normalized; token-based similarity uses case-folded words and punctuation with `SequenceMatcher(autojunk=False)`. No model judge or extra model calls were used.

[Machine-readable metrics](../results/gemini-pass-rates-variability-2026-12-11.json) · [Run 2](../results/gemini-3-5-flash-lite-run-2-2026-12-11.json) · [Run 3](../results/gemini-3-5-flash-lite-run-3-2026-12-11.json).
