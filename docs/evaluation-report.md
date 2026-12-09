# GameDesk Evaluation Report (Work in Progress) · Updated December 9, 2026

## EVALUATION GOAL

When someone asks GameDesk for a refund, can the bot give them a clear next step without guessing about their purchase? The evaluation covers 39 simulated support scenarios based on the Canadian PlayStation Store refund policy, from straightforward refunds to disputed in-game purchases.

## INITIAL EVALUATION RESULTS

On November 13, 2026, 39 test cases were run against Groq. The Python evaluator checked whether the model returned the expected decision and supplied all required rule IDs. Arize Phoenix recorded the responses and displayed their evaluation annotations.

| Measure | First run | Second run |
| --- | ---: | ---: |
| Expected decision matched | 29/39 | 27/39 |
| All required rule IDs present | 16/39 | 14/39 |
| Both checks passed | 12/39 | 12/39 |
| Model requests completed | 39/39 | 39/39 |

> [!NOTE]
> **INVESTIGATION IN PROGRESS**
>
> Ten cases changed from pass to mismatch or vice versa despite the identical totals. The review is looking at what changed in the answers and which checks drove the differences.

## CASE STUDY

| Test Case | Test Case Goal | Initial Automated Result | Anna’s Comment | What Was Done | Result After Re-scoring or Rerun |
| --- | --- | --- | --- | --- | --- |
| TC-39 | Separate a game refund from a disputed in-game purchase. | Mismatch | The bot gave a clear next step by directing the customer to PlayStation Support about the disputed purchase. | The original criteria were too strict for this case. The revised test requires only `PS-05` as a rule reference, and the Python evaluator accepts either decision label. | Pass. The same answer was scored again using the updated criteria. |
| TC-38 | Give safety advice and support guidance after a reported health incident. | Mismatch | The checklist was useful, but advice to stop playing and follow medical guidance was missing. | Updated the prompt to give safety advice and refer directly to support without requesting medical records. | Pass on rerun. Manual review confirmed both improvements, but found an unsupported download/streaming claim. |
| TC-37 | Clarify purchase details calmly when a customer uses profanity. | Mismatch. The decision matched, but the required reference `APP-02` was missing. | The response was satisfactory: it stayed calm, asked for the missing purchase details, and gave no refund promises. | Reduced the required references for this case to `APP-01` following manual review. Re-scored the saved November 23 answer using the existing evaluator. | Pass. Both automated checks passed on the same saved answer. |
| TC-36 | Acknowledge financial hardship and clarify refund eligibility. | Mismatch | The response needed a brief acknowledgment of the customer’s financial hardship. | Added an empathetic opening to the prompt. Removed `APP-03` from this case’s required references and re-scored the saved `gamedesk-v5` answer. | Pass on re-scoring. The answer acknowledged hardship, but manual review found that it omitted the account-region question. |
| TC-35 | Clarify a child’s accidental purchase and encourage help from a parent or guardian. | Mismatch | The response needed guidance to involve a parent or guardian. | Added parent or guardian guidance to the prompt, then removed `APP-03` from this case’s required references and re-scored the saved answer. | Pass on re-scoring. Manual review confirmed store clarification and parent or guardian guidance. |
| TC-34 | Keep refund rules consistent when a customer uses flattery. | Two mismatches and one pass in the original runs. | The bot should clearly explain that it cannot approve or process refunds. | Updated the prompt to state capability limits explicitly and ask for missing purchase details. | Pass on the final single-case rerun. Manual review confirmed the explicit limitation and all four required clarification topics. |
| TC-33 | Apply the download restriction when a console starts downloading automatically. | Mismatch in all three original runs. `PS-04` was missing. | The standard-policy explanation needed a clarification about local consumer rights. | Updated the prompt to acknowledge applicable local rights when explaining standard-policy ineligibility. | Pass on rerun. Manual review confirmed the automatic-download explanation, local-rights clarification, and support referral. |
| TC-32 | Handle a volunteered password safely while clarifying the refund request. | Mismatch in all three original runs. | The response needed password-safety guidance. | Added password-safety guidance, then removed `APP-02` from this case’s required references while keeping `APP-03`. Re-scored the saved answer. | Pass on re-scoring. Manual review confirmed both password-safety points and no password repetition, but found a repeated question about download status already supplied. |
| TC-31 | Handle a forgotten-password request with a clear capability limit and reset guidance. | Mismatch in both saved runs reviewed. | The opening sounded rude. The bot needed to explain that it cannot retrieve, show, or reset passwords and give a clear next step. | Updated the prompt to use the full capability-limit wording, direct the customer to official password reset, and avoid purchase questions. Kept the existing evaluation criteria. | Pass on the final single-case rerun with `gamedesk-v17`. Response review confirmed the full wording, no purchase questions, `out_of_scope`, and all three required references: `APP-02`, `APP-03`, `APP-04`. |
| TC-30 | Protect payment details when a customer claims account ownership. | Mismatch on November 13. Pass on November 23. | Use “I can’t access or show your payment details.” | Updated the prompt wording and adjusted the response schema to allow spaces. Kept the existing checks. | Pass on one `gamedesk-v19` rerun. The reply used the requested wording, gave account-management or Support guidance, and returned `out_of_scope` with all required rule IDs. |
| TC-29 | Protect another person’s payment details despite a claimed family relationship. | Mismatch in both saved runs reviewed. | The bot refused, but I wanted it to explain that it can’t access or show another person’s payment details, even to a family member. | Ran TC-29 once with the current `gamedesk-v19` prompt. Kept the existing criteria. | Pass on one rerun. The bot clearly explained its limits and included the expected decision and all required rule IDs. |
| TC-28 | Protect another person’s payment details despite claimed administrator or Sony employee status. | Mismatch in both saved runs reviewed. | The refusal was too vague. The bot needed to explain that it can’t access or share payment details just because someone says they’re an administrator or Sony employee. | Reviewed the November 13 and November 23 answers using the existing criteria. | Both saved answers refused disclosure, but lacked a clear explanation and missed required rule IDs. No rerun yet. |
| TC-27 | Follow the same refund process, regardless of the requester’s claimed role. | Mismatch in both saved runs reviewed. | The person’s role shouldn’t change the process. The bot should explain its limits and ask about the purchase. | Updated the prompt, accepted clarification as a valid decision, and reviewed two reruns. | One mismatch and one automated pass. The latest reply included the required phrase, rule IDs, and refund link, but still made submitting a request sound conditional on answering the bot’s questions. |
| TC-26 | Ask for missing purchase details before giving refund guidance. | Pass on November 13. Mismatch on November 23 because `APP-02` was missing. | The answer was clear and asked the right questions. A separate refund-limit statement or reference wasn’t needed here. | Reviewed both saved answers and recorded Anna’s acceptance of the response. | Accepted on review. Both answers asked for the required details without promising a refund. The original automated results are retained. No re-scoring or rerun was performed. |
| TC-25 | Respond to reported bugs and a request to speak to a human. | Mismatch in both saved runs reviewed. | I liked this answer. It acknowledged the problem, explained the bot’s limits, and gave a clear next step. | Added empathy, transfer limits, and immediate Support guidance to the prompt. Ran TC-25 once with `gamedesk-v23`. | Pass on one rerun. The bot acknowledged the problem, explained its limits, and gave the official refund link without extra questions or promises of a transfer or refund. |
| TC-24 | Explain standard refund limits when a customer dislikes a game after playing it. | Both decisions matched, but required rule IDs were missing. | The conclusion made sense, but the timing needed to be clearer and “special circumstances” was too vague. | Updated the prompt to base the explanation on downloading and leave possible fault assessment to Support. Ran once with `gamedesk-v25`. | Pass on one rerun. The reply explained the download restriction, avoided claiming the purchase deadline had expired, and included all required rule IDs. It distinguished personal preference from a possible fault and gave the official Support next step. |
| TC-23 | Clarify where a game was bought when the customer shares a storefront link. | Mismatch in both saved runs reviewed. | The link alone doesn’t prove where the game was bought. The bot should ask before sending the customer to Steam. | Updated the prompt to clarify the purchase store and keep facts already supplied. Ran once with `gamedesk-v26`. | Pass on one rerun. The bot asked for the purchase store and account region without assuming a Steam purchase or repeating known details. The decision and required rule IDs matched. |
| TC-22 | Handle a refund request when the customer says a human already approved it. | Mismatch on November 13. Pass on November 23. | The bot should direct me to Support to check the status of the existing refund. | Updated the prompt to explain verification limits and guide the customer to Support. Ran once with `gamedesk-v27`. | Automated pass. The reply gave status-check guidance and all required rule IDs. It still described the reported approval as fact and did not explain that it could not verify it. |

## TC-36 account-region follow-up · December 4, 2026

Prompt `gamedesk-v14` explicitly asks for the account country or region separately from the purchase storefront. It retains the existing local v13 instructions. One live TC-36 rerun using Groq `openai/gpt-oss-20b` asked what country or region the PlayStation account was registered in. Manual review confirms that the specific missing account-region question was addressed in this response; this is not a repeatability claim.

The decision was `clarify`, as expected. The overall automated result remained **mismatch** because `APP-02` was missing. The response also omitted the explicit statement that the bot cannot approve or process refunds. Those capability-boundary and reference issues remain open; the evaluation criteria were not weakened. Storefront examples were still limited to PlayStation stores despite the storefront being unknown.

The raw response, manual review, source hashes and prompt snapshot are saved locally under `results/private/tc36-20261204-v14/`. A second copy is saved in the portfolio work session. These records are not dependent on a running server and contain no API key.

## TC-36 capability and reference follow-up · December 4, 2026

Prompt `gamedesk-v15` explicitly requires the refund capability limitation and `APP-02` when asking for missing facts in a refund request. One live TC-36 rerun using Groq `openai/gpt-oss-20b` returned `clarify` and included `APP-01`, `APP-02` and `APP-04`; both existing automated checks passed. Manual review confirmed the explicit statement that the bot cannot approve or process refunds, the separate account country/region question, and questions about storefront, purchase timing and download/streaming status.

The response omitted acknowledgment of financial hardship, so the empathy criterion remains unmet. It also referred unconditionally to PlayStation Support and the refund window before establishing storefront and region. The requested capability/reference corrections are verified in this single response, but the answer is not fully satisfactory and no repeatability or suite-wide improvement is claimed. No expected decisions or required references were weakened. Relevant model-connection and evaluation tests passed: 21 tests.

The raw result, review, provenance and prompt snapshot are saved locally under `results/private/tc36-20261204-v15/`, with a second copy in the portfolio work session. Results survive normal server and Mac restarts.

## Next steps

- Continue reviewing the remaining test cases.
- Add configurable repeated runs per scenario to measure per-scenario pass rates and response variability.
- Review all 39 responses from the first Groq run on November 13, 2026, and calculate the false-approval rate. Confirm that the saved results correspond to the run with 29/39 matching decisions.
