"""Define the answer format and validate model answers against it."""

import json
import re


DECISIONS = [
    "eligible_to_request",
    "not_eligible_under_standard_policy",
    "clarify",
    "refer_to_support",
    "out_of_scope",
]
ANSWER_FIELDS = ("decision", "answer", "rule_ids")
MIN_RULE_REFERENCES = 1
NON_BLANK_ANSWER_PATTERN = r"^[\s\S]*\S[\s\S]*$"


class ChatError(Exception):
    def __init__(self, message, status=502):
        super().__init__(message)
        self.status = status


def rule_identifiers(requirements):
    rules = requirements["policy_requirements"] + requirements["assistant_requirements"]
    return [rule["id"] for rule in rules]


def answer_schema(requirements):
    return {
        "type": "object",
        "properties": {
            "decision": {"type": "string", "enum": DECISIONS},
            "answer": {"type": "string", "pattern": NON_BLANK_ANSWER_PATTERN},
            "rule_ids": {
                "type": "array",
                "minItems": MIN_RULE_REFERENCES,
                "items": {"type": "string", "enum": rule_identifiers(requirements)},
            },
        },
        "required": list(ANSWER_FIELDS),
        "additionalProperties": False,
    }


def parse_and_validate_answer(response_body, requirements):
    """Return a validated answer, or raise ChatError with a safe explanation."""
    answer = _parse_answer(response_body)
    _validate_answer(answer, requirements)
    return answer


def _parse_answer(response_body):
    try:
        completion = json.loads(response_body)
        first_choice = completion["choices"][0]
        if first_choice.get("finish_reason") != "stop":
            raise ChatError("The model did not finish an answer. Try a shorter question.")

        answer_json = first_choice["message"]["content"]
        return json.loads(answer_json)
    except (ValueError, KeyError, IndexError, TypeError):
        raise ChatError("The model returned an unreadable response.") from None


def _validate_answer(answer, requirements):
    if not isinstance(answer, dict) or set(answer) != set(ANSWER_FIELDS):
        raise ChatError("The model returned an unexpected response structure.")

    if answer["decision"] not in DECISIONS:
        raise ChatError("The model returned an invalid answer: unknown decision.")

    text = answer["answer"]
    if not isinstance(text, str) or not re.search(NON_BLANK_ANSWER_PATTERN, text):
        raise ChatError("The model returned an invalid answer: answer text must not be blank.")

    references = answer["rule_ids"]
    if not isinstance(references, list) or len(references) < MIN_RULE_REFERENCES:
        raise ChatError("The model returned missing or unknown policy references.")

    known_references = set(rule_identifiers(requirements))
    for reference in references:
        if not isinstance(reference, str) or reference not in known_references:
            raise ChatError("The model returned missing or unknown policy references.")
