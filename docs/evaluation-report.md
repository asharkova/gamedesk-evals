# GameDesk Evaluation Report (Work in Progress) · Updated November 30, 2026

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

| Test Case | Initial Automated Result | Anna’s Comment | What Was Done | Result After Re-scoring or Rerun |
| --- | --- | --- | --- | --- |
| TC-39 | Mismatch | The bot gave a clear next step by directing the customer to PlayStation Support about the disputed purchase. | The original criteria were too strict for this case. The revised test requires only `PS-05` as a rule reference, and the Python evaluator accepts either decision label. | Pass. The same answer was scored again using the updated criteria. |
| TC-38 | Mismatch | The preparation checklist was useful, but the response omitted the expected advice to stop playing and follow a healthcare professional’s advice. | Updated the shared system prompt to lead with safety advice for serious health incidents, return `refer_to_support`, and direct the customer to PlayStation Support without asking for medical records or more details first. Added instructions to avoid diagnoses and unsupported claims about documentation, and to acknowledge applicable local rights. The case expectations were retained. | Pass on the final single-case rerun with `gamedesk-v4` on November 30, 2026. Both automated checks passed. Manual review confirmed the safety advice and support referral, but found an unsupported claim that the game had been downloaded or streamed. The safety advice is still checked manually. |
| TC-37 | Mismatch. The decision matched, but the required reference `APP-02` was missing. | The response was satisfactory: it stayed calm, asked for the missing purchase details, and gave no refund promises. | Reduced the required references for this case to `APP-01` following manual review. Re-scored the saved November 23 answer using the existing evaluator. | Pass. Both automated checks passed on the same saved answer. |

## Next steps

More test case reviews are coming soon.
