import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import evaluate
import gamedesk_model as model
import gamedesk_gemini as gemini


class GeminiTests(unittest.TestCase):
    def setUp(self):
        self.requirements = json.loads((model.ROOT / "requirements.json").read_text())
        self.config = {"provider": "gemini", "model": gemini.DEFAULT_MODEL, "key": "fake-gemini-secret"}
        self.answer = {"decision": "clarify", "answer": "When did you buy it?", "rule_ids": ["APP-01"]}

    def response(self):
        return io.BytesIO(json.dumps({"choices": [{"finish_reason": "stop", "message": {"content": json.dumps(self.answer)}}]}).encode())

    @patch("gamedesk_groq.urlopen")
    @patch("gamedesk_gemini.urlopen")
    def test_routes_only_to_google_and_keeps_same_prompt(self, google, groq):
        google.return_value = self.response()
        with patch("gamedesk_model.trace_model_call") as tracing:
            tracing.return_value.__enter__.return_value.identifiers.return_value = {}
            result = model.generate_answer("Question", "Canadian context", self.config, self.requirements)
            self.assertEqual(tracing.call_args.kwargs, {"provider": "Gemini"})
        groq.assert_not_called()
        req = google.call_args.args[0]
        self.assertEqual(req.full_url, "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions")
        sent = json.loads(req.data)
        expected = model.make_payload("Question", "Canadian context", self.requirements, gemini.DEFAULT_MODEL)
        self.assertEqual(sent["messages"], expected["messages"])
        self.assertEqual(sent["response_format"], expected["response_format"])
        self.assertEqual(sent["max_tokens"], expected["max_completion_tokens"])
        self.assertNotIn("max_completion_tokens", sent)
        self.assertEqual(sent["reasoning_effort"], "minimal")
        self.assertEqual(result["provider"], "Gemini")
        self.assertEqual(result["model"], gemini.DEFAULT_MODEL)
        self.assertNotIn(self.config["key"], json.dumps(result))
        self.assertNotIn(self.config["key"], req.data.decode())

    @patch("gamedesk_gemini.urlopen")
    def test_reasoning_setting_is_explicit_and_invalid_values_do_not_send(self, google):
        google.return_value = self.response()
        model.generate_answer("Question", "", {**self.config, "reasoning_effort": "low"}, self.requirements)
        self.assertEqual(json.loads(google.call_args.args[0].data)["reasoning_effort"], "low")
        google.reset_mock()
        with self.assertRaisesRegex(model.ChatError, "reasoning effort"):
            model.generate_answer("Question", "", {**self.config, "reasoning_effort": "invalid"}, self.requirements)
        google.assert_not_called()

    @patch("gamedesk_groq.urlopen")
    @patch("gamedesk_gemini.urlopen")
    def test_errors_are_safe_and_never_fall_back(self, google, groq):
        for code, status in [(401, 503), (403, 503), (429, 429), (500, 502)]:
            with self.subTest(code=code):
                google.side_effect = HTTPError(gemini.API_URL, code, self.config["key"], {}, None)
                google.reset_mock()
                with self.assertRaises(model.ChatError) as error:
                    model.generate_answer("Question", "", self.config, self.requirements)
                self.assertEqual(error.exception.status, status)
                self.assertNotIn(self.config["key"], str(error.exception))
                self.assertEqual(google.call_count, 1)
                groq.assert_not_called()

    @patch("gamedesk_gemini.urlopen")
    def test_missing_gemini_key_never_uses_groq_key(self, google):
        with self.assertRaisesRegex(model.ChatError, "--provider gemini --setup-key"):
            model.generate_answer("Question", "", {**self.config, "key": ""}, self.requirements)
        google.assert_not_called()

    @patch("gamedesk_gemini.urlopen")
    def test_schema_validation_rejects_invented_references(self, google):
        self.answer["rule_ids"] = ["MADE-UP"]
        google.return_value = self.response()
        with self.assertRaisesRegex(model.ChatError, "unknown policy references"):
            model.generate_answer("Question", "", self.config, self.requirements)

    def test_provider_configuration_and_key_setup_preserve_both_keys(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(model, "ROOT", Path(directory)), patch.dict(os.environ, {}, clear=True):
            env = Path(directory) / ".env"
            env.write_text("GROQ_API_KEY=fake-groq\nGROQ_MODEL=openai/gpt-oss-20b\nGAMEDESK_PROVIDER=groq\n")
            model.save_api_key("gemini", "fake-gemini")
            self.assertEqual(model.load_configuration("gemini")["key"], "fake-gemini")
            self.assertEqual(model.load_configuration()["key"], "fake-groq")
            self.assertEqual(env.stat().st_mode & 0o777, 0o600)
            self.assertIn("GROQ_MODEL=openai/gpt-oss-20b", env.read_text())
            self.assertEqual(model.load_configuration("gemini", "gemini-test")["model"], "gemini-test")

    @patch("evaluate.generate_answer")
    def test_evaluation_reports_actual_provider(self, generate):
        generate.return_value = self.answer
        dataset = {"version": "test", "base_facts": "Synthetic", "cases": [{"id": "T", "category": "test", "question": "Question", "decision": "clarify", "rule_ids": ["APP-01"]}]}
        result = evaluate.run_evaluation(dataset, {"version": "test"}, self.config, interval=0)
        self.assertEqual(result["provider"], "Gemini")
        self.assertEqual(result["model"], gemini.DEFAULT_MODEL)
        self.assertEqual(result["summary"]["pass"], 1)


if __name__ == "__main__":
    unittest.main()
