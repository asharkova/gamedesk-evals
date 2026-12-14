# GameDesk Evals

I’m building a small gaming-support assistant to learn how to test AI answers: catch made-up claims, handle missing information, and check whether prompt changes actually help.

The first version focuses on game and DLC refund questions using public PlayStation Store policies for Canada.

**[Why I built GameDesk](docs/gamedesk-case-study.md)** · [PDF, 2 pages](docs/gamedesk-case-study.pdf)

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

All four providers use the same policy prompt, scenario context, answer contract, and evaluation checks. DeepSeek uses JSON mode with the answer schema appended as formatting guidance; the other providers receive the schema through their structured-output parameter. Provider and model names are stored in results and Phoenix traces. There is no automatic provider fallback.

Groq remains the default. Add a Gemini key locally with hidden input; this preserves the existing Groq key:

```sh
python3 server.py --provider gemini --setup-key
```

Get the key from [Google AI Studio](https://aistudio.google.com/apikey). Do not paste keys into chat or commit `.env`.

Run the same evaluation with any provider and save separate results:

```sh
python3 evaluate.py --provider deepseek --output results/private/deepseek-comparison.json
python3 evaluate.py --provider openai --output results/private/openai-comparison.json
python3 evaluate.py --provider groq --output results/private/groq-comparison.json
python3 evaluate.py --provider gemini --model gemini-3.5-flash-lite --reasoning-effort minimal --output results/private/gemini-comparison.json
```

Add an OpenAI API key with `python3 server.py --provider openai --setup-key`. This preserves the other keys. OpenAI defaults to `gpt-6.1-terra` with reasoning disabled (`none`) and uses the same structured answer schema. Start it with `python3 server.py --provider openai`. API access and billing or eligible API credits must be available for the key’s project; a paid ChatGPT subscription alone does not verify API access.

Get a key from [DeepSeek API Keys](https://platform.deepseek.com/api_keys), then save it locally with hidden input:

```sh
python3 server.py --provider deepseek --setup-key
```

This preserves the existing keys. DeepSeek uses `deepseek-flash` with thinking disabled and a 1,800-token output limit. Start the interface with `python3 server.py --provider deepseek`. API usage needs an available DeepSeek balance. Local tests do not verify account access or produce evaluation scores.

Start the interface with `python3 server.py --provider gemini` or `--provider groq`. The interface displays the selected provider. Each server instance uses one provider; restart it to switch. `GAMEDESK_PROVIDER` can set the local default. Gemini defaults to the tested `gemini-3.5-flash-lite` with `minimal` reasoning (`GEMINI_REASONING_EFFORT` or `--reasoning-effort`); override it with `GEMINI_MODEL` or `--model` using a model available to your account. Groq uses `GROQ_MODEL` as before. Provider quotas and access depend on the configured account.

For a model comparison, freeze the prompt and criteria, use identical cases, and retain both raw result files. Current rules and prompt differ from the historical third run, so a new Gemini score alone is not a controlled comparison with that run. Live Gemini results require a configured key and are not implied by passing local tests.

OpenAI reference: [GPT-6.1 Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra).

DeepSeek references: [API setup](https://api-docs.deepseek.com/), [JSON mode](https://api-docs.deepseek.com/guides/json_mode/), [thinking settings](https://api-docs.deepseek.com/guides/thinking_mode/).

Integration references: [Gemini OpenAI compatibility and structured output](https://aistudio.google.com/docs/openai), [Gemini model catalogue](https://aistudio.google.com/docs/models).

## Measure saved runs

Calculate empirical pass rates and response variability without making API calls:

```sh
python3 analyze_runs.py results/gemini-3-5-flash-lite-run-2026-12-11.json results/gemini-3-5-flash-lite-run-2-2026-12-11.json results/gemini-3-5-flash-lite-run-3-2026-12-11.json --output results/gemini-pass-rates-variability-2026-12-11.json
```

The analyzer groups runs with matching saved prompts, criteria, model, and settings, reports request errors separately, and measures per-case pass rates, decision changes, rule-ID set changes, and wording similarity. See [Gemini variability results](docs/gemini-variability.md) for the observed results and definitions.
