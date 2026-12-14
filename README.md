# GameDesk Evals

I built a support chatbot to learn how to evaluate AI responses. GameDesk answers questions about refunds for games and add-ons from the Canadian PlayStation Store.

**[What my QA experience taught me about testing AI chatbots](docs/gamedesk-case-study.md)** · [Two-page PDF](docs/gamedesk-case-study.pdf)

![GameDesk architecture showing how chat and test cases share a model pipeline, then branch into user replies and evaluation with human review.](docs/assets/gamedesk-architecture.svg)

## What I found

**All 117 replies from GPT-6.1 Terra passed my Python checks** for the expected decision and required policy references.

Yet one mistake appeared in all three runs. A customer said they had played a game. The bot assumed they had downloaded it, even though they could have streamed it.

## What I did

- Designed 24 of the [39 scenarios](cases.json). Codex drafted the other 15.
- Tested four models across 39 scenarios, three times each. I compared decisions, citations and wording.
- Revised the prompt when the bot offered a transfer it couldn’t perform. A follow-up reply explained the limitation and linked to Support.

[Case reviews](docs/evaluation-report.md) · [Model results](docs/model-comparison.md) · [Python evaluator](evaluate.py)

<details>
<summary><strong>Analyse saved runs without an API key</strong></summary>

From the repository root, compare two Gemini runs with matching settings.

```sh
python3 analyze_runs.py results/gemini-3-5-flash-lite-run-[23]-*.json \
  --output results/private/gemini-repeat-check.json
```

[Gemini results and method](docs/gemini-variability.md)

</details>

<details>
<summary><strong>Run GameDesk with Groq, Gemini, OpenAI or DeepSeek</strong></summary>

Set `provider` to a name from the table, save its API key once, then run the evaluation. Live calls may incur charges.

```sh
provider=groq
python3 server.py --provider "$provider" --setup-key
python3 evaluate.py --provider "$provider"
```

Results go to `results/private/`. Keep `.env` private. To chat with the selected model, run `python3 server.py --provider "$provider"`.

| Provider | Default model |
| --- | --- |
| `groq` (default) | `openai/gpt-oss-20b` |
| [`gemini`](https://aistudio.google.com/apikey) | `gemini-3.5-flash-lite` |
| [`openai`](https://developers.openai.com/api/docs/models/gpt-6.1-terra) | `gpt-6.1-terra` |
| [`deepseek`](https://platform.deepseek.com/api_keys) | `deepseek-flash` |

For a controlled comparison, keep the scenarios, prompt and criteria fixed. Historical runs used different versions, so the scores can’t establish a model ranking.

</details>

## Policy sources

[Canadian cancellation policy](https://www.playstation.com/en-ca/legal/playstation-store-cancellation-policy/) · [Refund guide](https://www.playstation.com/en-ca/support/store/ps-store-refund-request/) · Reviewed November 11, 2026

GameDesk is an independent project. It has no access to PlayStation accounts and cannot issue refunds.
