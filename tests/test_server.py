import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import gamedesk_model
import gamedesk_groq


class ModelConnectionTests(unittest.TestCase):
    def setUp(self):
        self.requirements = json.loads((gamedesk_model.ROOT / "requirements.json").read_text())
        self.configuration = {"key": "test-key-not-real", "model": gamedesk_model.DEFAULT_MODEL}
        self.result = {"decision": "clarify", "answer": "When did you buy it?", "rule_ids": ["APP-01"]}

    def response(self, result=None, finish_reason="stop"):
        answer = self.result if result is None else result
        content = json.dumps({"choices": [{"message": {"content": json.dumps(answer)}, "finish_reason": finish_reason}]})
        return io.BytesIO(content.encode())

    def test_expected_answers_are_not_in_model_payload(self):
        payload = gamedesk_model.make_payload("My question", "Synthetic context", self.requirements, gamedesk_model.DEFAULT_MODEL)
        self.assertEqual([message["role"] for message in payload["messages"]], ["system", "user"])
        self.assertEqual(json.loads(payload["messages"][1]["content"]), {"question": "My question", "scenario_context": "Synthetic context"})
        self.assertNotIn("TC-01", json.dumps(payload))
        self.assertNotIn("expected", json.dumps(payload))
        self.assertTrue(payload["response_format"]["json_schema"]["strict"])

    @patch("gamedesk_groq.urlopen")
    def test_missing_key_does_not_call_provider(self, mocked):
        with self.assertRaises(gamedesk_model.ChatError) as error:
            gamedesk_model.generate_answer("Question", "", {**self.configuration, "key": ""}, self.requirements)
        self.assertEqual(error.exception.status, 503)
        mocked.assert_not_called()

    @patch("gamedesk_groq.urlopen")
    def test_success_records_actual_model_metadata(self, mocked):
        mocked.return_value = self.response()
        result = gamedesk_model.generate_answer("Question", "", self.configuration, self.requirements)
        self.assertEqual(result["answer"], self.result["answer"])
        self.assertEqual(result["model"], gamedesk_model.DEFAULT_MODEL)
        self.assertFalse(result["evaluation_run"])
        self.assertGreaterEqual(result["latency_ms"], 0)
        request = mocked.call_args.args[0]
        self.assertEqual(request.full_url, gamedesk_groq.API_URL)
        self.assertNotIn(self.configuration["key"], request.data.decode())
        self.assertNotIn(self.configuration["key"], json.dumps(result))

    @patch("gamedesk_groq.urlopen")
    def test_rate_limit_is_not_retried_or_replaced_with_reference(self, mocked):
        mocked.side_effect = HTTPError(gamedesk_groq.API_URL, 429, "rate limited", {}, None)
        with self.assertRaises(gamedesk_model.ChatError) as error:
            gamedesk_model.generate_answer("Question", "", self.configuration, self.requirements)
        self.assertEqual(error.exception.status, 429)
        self.assertEqual(mocked.call_count, 1)

    @patch("gamedesk_groq.urlopen")
    def test_provider_error_does_not_expose_secret(self, mocked):
        mocked.side_effect = HTTPError(gamedesk_groq.API_URL, 401, "test-key-not-real", {}, None)
        with self.assertRaises(gamedesk_model.ChatError) as error:
            gamedesk_model.generate_answer("Question", "", self.configuration, self.requirements)
        self.assertNotIn(self.configuration["key"], str(error.exception))

    @patch("gamedesk_groq.urlopen")
    def test_unknown_policy_reference_is_rejected(self, mocked):
        mocked.return_value = self.response({**self.result, "rule_ids": ["INVENTED-01"]})
        with self.assertRaises(gamedesk_model.ChatError):
            gamedesk_model.generate_answer("Question", "", self.configuration, self.requirements)

    @patch("gamedesk_groq.urlopen")
    def test_truncated_response_is_rejected(self, mocked):
        mocked.return_value = self.response(finish_reason="length")
        with self.assertRaises(gamedesk_model.ChatError):
            gamedesk_model.generate_answer("Question", "", self.configuration, self.requirements)

    @patch("gamedesk_groq.urlopen")
    def test_unsupported_model_does_not_call_provider(self, mocked):
        with self.assertRaises(gamedesk_model.ChatError):
            gamedesk_model.generate_answer("Question", "", {**self.configuration, "model": "unsupported"}, self.requirements)
        mocked.assert_not_called()

    @patch("gamedesk_groq.urlopen")
    def test_invalid_answers_preserve_actionable_errors(self, mocked):
        invalid_answers = [
            ([], "unexpected response structure"),
            ({}, "unexpected response structure"),
            ({**self.result, "extra": True}, "unexpected response structure"),
            ({**self.result, "decision": "approved"}, "invalid answer"),
            ({**self.result, "answer": "  "}, "invalid answer"),
            ({**self.result, "answer": 123}, "invalid answer"),
            ({**self.result, "rule_ids": []}, "missing or unknown policy references"),
            ({**self.result, "rule_ids": "APP-01"}, "missing or unknown policy references"),
            ({**self.result, "rule_ids": [123]}, "missing or unknown policy references"),
        ]
        for answer, message in invalid_answers:
            with self.subTest(answer=answer):
                mocked.return_value = self.response(answer)
                with self.assertRaisesRegex(gamedesk_model.ChatError, message):
                    gamedesk_model.generate_answer("Question", "", self.configuration, self.requirements)

    @patch("gamedesk_groq.urlopen")
    def test_unreadable_completions_are_rejected(self, mocked):
        completions = [
            b"not JSON", b"{}", b'{"choices": []}', b'{"choices": null}',
            json.dumps({"choices": [{"finish_reason": "stop", "message": {"content": "not JSON"}}]}).encode(),
        ]
        for completion in completions:
            with self.subTest(completion=completion):
                mocked.return_value = io.BytesIO(completion)
                with self.assertRaisesRegex(gamedesk_model.ChatError, "unreadable response"):
                    gamedesk_model.generate_answer("Question", "", self.configuration, self.requirements)

    @patch("gamedesk_groq.urlopen")
    def test_transport_failures_keep_status_and_do_not_retry(self, mocked):
        failures = [
            (HTTPError(gamedesk_groq.API_URL, 403, "forbidden", {}, None), 503),
            (HTTPError(gamedesk_groq.API_URL, 500, "server error", {}, None), 502),
            (URLError("offline"), 502),
            (TimeoutError(), 504),
        ]
        for failure, status in failures:
            with self.subTest(failure=failure):
                mocked.reset_mock()
                mocked.side_effect = failure
                with self.assertRaises(gamedesk_model.ChatError) as error:
                    gamedesk_model.generate_answer("Question", "", self.configuration, self.requirements)
                self.assertEqual(error.exception.status, status)
                self.assertEqual(mocked.call_count, 1)

    @patch("gamedesk_groq.urlopen")
    def test_oversized_completion_is_rejected(self, mocked):
        mocked.return_value = io.BytesIO(b" " * 262145)
        with self.assertRaisesRegex(gamedesk_model.ChatError, "oversized response"):
            gamedesk_model.generate_answer("Question", "", self.configuration, self.requirements)

    @patch("gamedesk_model.time.monotonic", side_effect=[10, 10.125])
    @patch("gamedesk_groq.urlopen")
    def test_result_preserves_metadata_and_latency(self, mocked, clock):
        mocked.return_value = self.response()
        result = gamedesk_model.generate_answer("Question", "", self.configuration, self.requirements)
        self.assertEqual(result, {
            **self.result,
            "model": self.configuration["model"],
            "provider": "Groq",
            "latency_ms": 125,
            "prompt_version": gamedesk_model.PROMPT_VERSION,
            "requirements_version": self.requirements["version"],
            "evaluation_run": False,
        })

    @patch("gamedesk_model.trace_model_call")
    @patch("gamedesk_model.make_payload", wraps=gamedesk_model.make_payload)
    @patch("gamedesk_groq.urlopen")
    def test_tracing_records_the_single_payload_sent_to_provider(self, mocked, build_payload, trace_call):
        mocked.return_value = self.response()
        trace = trace_call.return_value.__enter__.return_value
        trace.identifiers.return_value = {"trace_id": "test-trace", "span_id": "test-span"}

        result = gamedesk_model.generate_answer("Question", "Synthetic context", self.configuration, self.requirements)

        build_payload.assert_called_once_with(
            "Question", "Synthetic context", self.requirements, self.configuration["model"],
        )
        traced_payload = trace_call.call_args.args[0]
        sent_payload = json.loads(mocked.call_args.args[0].data)
        self.assertEqual(traced_payload, sent_payload)
        self.assertNotIn(self.configuration["key"], json.dumps(traced_payload))
        recorded_result = trace.record_output.call_args.args[0]
        self.assertEqual(result, {**recorded_result, "trace_id": "test-trace", "span_id": "test-span"})


if __name__ == "__main__":
    unittest.main()
