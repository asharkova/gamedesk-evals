import copy
import json
from pathlib import Path
import tempfile
import unittest

from analyze_runs import analyze


class RunAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.counter = 0
        self.case = {"case_id": "T", "status": "pass", "checks": {"decision_matches": True, "required_references_present": True},
                     "actual": {"decision": "clarify", "answer": "When did you buy it?", "rule_ids": ["APP-01", "APP-02"]}}

    def save(self, case=None, prompt="v1", failure=False):
        self.counter += 1
        case = copy.deepcopy(self.case if case is None else case)
        attempts = [{"cases": [case]}]
        if failure:
            attempts.insert(0, {"cases": [{"case_id": "T", "status": "error"}]})
        data = {"model": "gemini-test", "provider": "Gemini", "prompt_version": prompt,
                "case_definitions": [{"id": "T"}], "attempts": attempts}
        path = Path(self.temp.name) / f"{self.counter}.json"
        path.write_text(json.dumps(data))
        return path

    def test_errors_are_excluded_from_pass_rate_and_counted_separately(self):
        result = analyze([self.save(failure=True)])
        self.assertEqual(result["runs"][0]["pass_rate"]["rate"], 1)
        self.assertEqual(result["runs"][0]["failed_request_attempts"], 1)

    def test_changed_prompt_is_not_pooled(self):
        result = analyze([self.save(), self.save(prompt="v2")])
        self.assertEqual(len(result["comparison_groups"]), 2)
        self.assertTrue(all(g["repeated_cases"] == 0 for g in result["comparison_groups"]))

    def test_pass_flip_and_wording_change_are_measured(self):
        other = copy.deepcopy(self.case)
        other.update(status="mismatch", checks={"decision_matches": False, "required_references_present": True})
        other["actual"].update(decision="out_of_scope", answer="Please contact Support.")
        group = analyze([self.save(), self.save(other)])["comparison_groups"][0]
        self.assertEqual(group["pass_rate"]["rate"], .5)
        self.assertEqual(group["cases_with_changed_decision"], ["T"])
        self.assertEqual(group["cases_with_changed_wording"], ["T"])
        self.assertEqual(group["cases"][0]["pass_rate"]["numerator"], 1)

    def test_whitespace_and_rule_order_do_not_create_variation(self):
        other = copy.deepcopy(self.case)
        other["actual"].update(answer="When  did you buy it?", rule_ids=["APP-02", "APP-01"])
        group = analyze([self.save(), self.save(other)])["comparison_groups"][0]
        self.assertEqual(group["cases_with_changed_wording"], [])
        self.assertEqual(group["cases_with_changed_rule_id_set"], [])
        self.assertEqual(group["pairwise_wording_similarity_mean"], 1)

    def test_duplicate_completed_response_is_rejected(self):
        path = self.save()
        data = json.loads(path.read_text())
        data["attempts"].append(copy.deepcopy(data["attempts"][0]))
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "Duplicate completed"):
            analyze([path])

    def test_no_response_is_not_scored_as_a_mismatch(self):
        failed = {"case_id": "T", "status": "error"}
        group = analyze([self.save(failed)])["comparison_groups"][0]
        self.assertIsNone(group["pass_rate"]["rate"])
        self.assertEqual(group["completed_responses"], 0)


if __name__ == "__main__":
    unittest.main()
