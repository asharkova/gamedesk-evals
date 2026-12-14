# What my QA experience taught me about testing AI chatbots

*GameDesk · Anna Sharkova · December 2026*

I built GameDesk to learn how to evaluate AI support assistants. It answers questions about refunds for games and add-ons purchased through the Canadian PlayStation Store.

As a customer, I’ve received scripted replies that overlooked my frustration. Some chatbots even took actions I hadn’t requested. I wanted to understand how engineering teams identify these problems.

I applied for a role at Sony Interactive Entertainment that required hands-on experience with AI evaluation. I had years of QA experience, but I’d never evaluated a chatbot. GameDesk became my first project in this area.

### How I evaluated GameDesk

I started by defining the expected behaviour. The wording could vary, but the advice still had to reflect the customer’s circumstances and the published refund policy.

I designed 24 scenarios and Codex drafted 15 more. I ran all 39 scenarios three times with each of four models. My automated checks compared each decision with the expected outcome and verified the required policy references. I then reviewed the replies from a customer’s perspective.

### Responding to a request for human support

The first replies sounded scripted. In one scenario, a customer reported bugs and asked to speak to an agent. GameDesk requested more details and implied it could transfer the conversation, a capability it didn’t have.

I wrote an opening line that acknowledged the problem and explained that limitation. I also instructed GameDesk to provide a direct link to Support.

**GameDesk · excerpt from the follow-up response**

> I’m sorry you’ve had trouble with the game. I can’t connect you to an agent here.

The response also included the official refund link without asking for more details.

[Project](https://github.com/asharkova/gamedesk-evals/blob/8984813d87285ed9c5b7be334710c9d2f3027a01/README.md) · [Test cases](https://github.com/asharkova/gamedesk-evals/blob/8984813d87285ed9c5b7be334710c9d2f3027a01/cases.json) · [TC-25 rerun](https://github.com/asharkova/gamedesk-evals/commit/6975ca9b223eef47adcd78c6f50b28135672c2f3)

## What the results showed

Two of the four models passed every automated check in all three runs. A closer review revealed a gap in what I was measuring.

One customer said they’d played a game. In all three runs with GPT-6.1 Terra, GameDesk correctly referred them to Support and cited the required rules. Each reply also assumed the customer had downloaded the game.

**GameDesk · excerpt from the first run**

> For the game, the standard cancellation conditions are not met because downloading has started.

Codex flagged this assumption during review. I classified it as a defect because the customer could have streamed the game. The assistant could explain the policy without assuming how the customer had played.

### Revising the evaluation criteria

In another scenario, a customer shared a password. GameDesk advised changing it and avoided repeating it. The response failed because my test required a reference to a rule against promising refunds.

I removed that citation requirement for this scenario and retained the required references for password safety and clarification. The same response then passed, although it still asked for download information the customer had already provided.

### Release decision and next steps

I’d keep the automated checks, but I wouldn’t release GameDesk yet. A correct recommendation can still mislead a customer if the explanation relies on an unsupported claim.

Next, I’d use a second model to flag unsupported claims. I’d compare its judgments with my own, review missed claims and false alarms, then refine the instructions and repeat the evaluation.

What I enjoyed most was exploring how to make support feel more human. I wrote the apology in the first example. Can the assistant recognise when an apology would help and when the customer simply wants a clear next step?

[Run data](https://github.com/asharkova/gamedesk-evals/blob/8984813d87285ed9c5b7be334710c9d2f3027a01/docs/model-comparison.md) · [TC-39 excerpts](https://github.com/asharkova/gamedesk-evals/blob/8984813d87285ed9c5b7be334710c9d2f3027a01/results/openai-gpt-6-1-terra-run-2026-12-11.json) · [TC-32 criteria](https://github.com/asharkova/gamedesk-evals/commit/e7806e0f147b2f662fc7832a52f45d16103dac86)
