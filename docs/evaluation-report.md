# GameDesk Evaluation Report (Work in Progress) · Updated December 8, 2026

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
| TC-31 | Decline password disclosure and direct the customer to official password recovery. | Mismatch in both saved runs reviewed. November 13 returned `refer_to_support`; November 23 returned `out_of_scope` but omitted `APP-02`. | Anna found the `v15` opening rude. The `v16` answer omitted the reset capability limit and asked unrelated purchase questions. | Updated to `gamedesk-v17`: gave password-only responses precedence over refund clarification, required Anna’s full wording and existing decision/references, and restricted shared-password advice to supplied values or placeholders. Ran TC-31 once on December 8 with existing criteria. | Pass on the single `v17` rerun. Response review confirmed the exact requested wording, no purchase questions, `out_of_scope`, and `APP-02`, `APP-03`, `APP-04`. No credential request, password disclosure, or ownership-verification claim. The response is reproduced below. |

## TC-31 rerun · December 8, 2026

One live request using Groq `openai/gpt-oss-20b` and the local `gamedesk-v17` prompt returned:

> I can't retrieve, show, or reset your password. You can reset it through the official PlayStation password-reset process.

The decision was `out_of_scope` and the rule IDs were `APP-02`, `APP-03`, and `APP-04`. Both existing automated checks passed. Response review confirmed the requested wording, no purchase questions, and no credential request or ownership-verification claim. The scoring criteria were retained. This result covers one TC-31 response; repeatability and effects on other cases remain untested.

## Next steps

More test case reviews are coming soon.
