# GameDesk Evals

I’m building a small gaming-support assistant to learn how to test AI answers: catch made-up claims, handle missing information, and check whether prompt changes actually help.

The first version focuses on game and DLC refund questions using public PlayStation Store policies for Canada.

**[What my QA experience taught me about testing AI chatbots](docs/gamedesk-case-study.md)** · [PDF, 2 pages](docs/gamedesk-case-study.pdf)

How I tested four models across 39 support scenarios, what the automated checks missed, and what I’d change before release.

## Test cases

Find the evaluation scenarios in [cases.json](cases.json). Each case includes a question, an expected decision, relevant rule references, and creator attribution; some also include clarification requirements or claims the answer must avoid.

## Policy sources

Reviewed November 11, 2026:

- [PlayStation Store cancellation policy](https://www.playstation.com/en-ca/legal/playstation-store-cancellation-policy/)
- [Refund-request guide](https://www.playstation.com/en-ca/support/store/ps-store-refund-request/)

This is an independent learning project, not official PlayStation support. It cannot access accounts or issue refunds.

## Evaluation report

Read the [Evaluation Report](docs/evaluation-report.md) for the baseline results and a case study on reviewing an automated mismatch. See the [Model Comparison](docs/model-comparison.md) for the pass-rate chart and Gemini response variability.

## Compare Groq, Gemini, OpenAI, and DeepSeek

Run the same cases with each provider. Keep the prompt and scoring criteria fixed. Historical runs used different versions, so their scores don’t establish a ranking.

| Provider | Default model |
| --- | --- |
| `groq` (default) | `openai/gpt-oss-20b` |
| [`gemini`](https://aistudio.google.com/apikey) | `gemini-3.5-flash-lite` |
| [`openai`](https://developers.openai.com/api/docs/models/gpt-6.1-terra) | `gpt-6.1-terra` |
| [`deepseek`](https://platform.deepseek.com/api_keys) | `deepseek-flash` |

Set `provider` to a name from the table. Save its API key once, then run the evaluation.

```sh
provider=groq
python3 server.py --provider "$provider" --setup-key
python3 evaluate.py --provider "$provider"
```

Each run makes live API calls and saves a timestamped JSON file in `results/private/`. Keep `.env` private.

To try the chatbot, run `python3 server.py --provider "$provider"`. Restart the server to switch providers.

DeepSeek uses [JSON mode](https://api-docs.deepseek.com/guides/json_mode/). The other providers use structured output. All four share the same scoring checks.

## Measure saved runs

Calculate empirical pass rates and response variability without making API calls:

```sh
python3 analyze_runs.py results/gemini-3-5-flash-lite-run-2026-12-11.json results/gemini-3-5-flash-lite-run-2-2026-12-11.json results/gemini-3-5-flash-lite-run-3-2026-12-11.json --output results/gemini-pass-rates-variability-2026-12-11.json
```

The analyzer groups runs with matching saved prompts, criteria, model, and settings, reports request errors separately, and measures per-case pass rates, decision changes, rule-ID set changes, and wording similarity. See [Gemini variability results](docs/gemini-variability.md) for the observed results and definitions.
