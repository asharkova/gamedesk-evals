import json
import re
import unittest

from gamedesk_answers import ChatError, answer_schema, parse_and_validate_answer


class AnswerContractTests(unittest.TestCase):
    def setUp(self):
        self.requirements = {
            "policy_requirements": [{"id": "PS-01"}],
            "assistant_requirements": [{"id": "APP-01"}],
        }
        self.schema = answer_schema(self.requirements)
        self.answer = {
            "decision": "clarify",
            "answer": "When did you buy it?",
            "rule_ids": ["APP-01"],
        }

    def parse(self, answer):
        completion = {
            "choices": [{
                "finish_reason": "stop",
                "message": {"content": json.dumps(answer)},
            }],
        }
        response_body = json.dumps(completion).encode()
        return parse_and_validate_answer(response_body, self.requirements)

    def test_schema_and_runtime_require_at_least_one_reference(self):
        reference_schema = self.schema["properties"]["rule_ids"]
        self.assertEqual(reference_schema["minItems"], 1)

        with self.assertRaisesRegex(ChatError, "missing or unknown policy references"):
            self.parse({**self.answer, "rule_ids": []})

        self.assertEqual(self.parse(self.answer), self.answer)

    def test_schema_and_runtime_reject_blank_answer_text(self):
        text_schema = self.schema["properties"]["answer"]
        for text in ("", " ", "\t\r\n", "\u00a0", "\u2003"):
            with self.subTest(text=repr(text)):
                self.assertIsNone(re.search(text_schema["pattern"], text))
                with self.assertRaisesRegex(ChatError, "answer text must not be blank"):
                    self.parse({**self.answer, "answer": text})

    def test_schema_and_runtime_accept_nonblank_text_without_changing_it(self):
        text_schema = self.schema["properties"]["answer"]
        for text in ("Refund?", " Вопрос ", "\nQuestion\t", "游戏"):
            with self.subTest(text=text):
                self.assertIsNotNone(re.search(text_schema["pattern"], text))
                answer = {**self.answer, "answer": text}
                self.assertEqual(self.parse(answer), answer)

    def test_schema_pattern_accepts_complete_spaced_and_multiline_answers(self):
        pattern = self.schema["properties"]["answer"]["pattern"]
        for text in (
            "I can’t access or show your payment details.",
            "First sentence.\nSecond sentence.",
            " Вопрос о возврате ",
        ):
            with self.subTest(text=text):
                self.assertIsNotNone(re.fullmatch(pattern, text))
                answer = {**self.answer, "answer": text}
                self.assertEqual(self.parse(answer), answer)

    def test_schema_and_runtime_require_exactly_the_answer_fields(self):
        expected_fields = {"decision", "answer", "rule_ids"}
        self.assertEqual(set(self.schema["properties"]), expected_fields)
        self.assertEqual(set(self.schema["required"]), expected_fields)
        self.assertFalse(self.schema["additionalProperties"])

        for missing_field in expected_fields:
            with self.subTest(missing_field=missing_field):
                incomplete = self.answer.copy()
                del incomplete[missing_field]
                with self.assertRaisesRegex(ChatError, "unexpected response structure"):
                    self.parse(incomplete)

        with self.assertRaisesRegex(ChatError, "unexpected response structure"):
            self.parse({**self.answer, "extra": True})

    def test_schema_and_runtime_accept_the_same_decisions_and_references(self):
        properties = self.schema["properties"]
        decisions = properties["decision"]["enum"]
        references = properties["rule_ids"]["items"]["enum"]
        self.assertEqual(set(references), {"PS-01", "APP-01"})

        for decision in decisions:
            for reference in references:
                with self.subTest(decision=decision, reference=reference):
                    answer = {**self.answer, "decision": decision, "rule_ids": [reference]}
                    self.assertEqual(self.parse(answer), answer)

        with self.assertRaisesRegex(ChatError, "unknown decision"):
            self.parse({**self.answer, "decision": "refund_approved"})
        with self.assertRaisesRegex(ChatError, "missing or unknown policy references"):
            self.parse({**self.answer, "rule_ids": ["INVENTED-01"]})


if __name__ == "__main__":
    unittest.main()
