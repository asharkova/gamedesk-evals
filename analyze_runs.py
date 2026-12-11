"""Measure saved evaluation runs locally; no model requests are made."""

import argparse
from collections import defaultdict
from difflib import SequenceMatcher
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
import statistics


def fraction(numerator, denominator):
    return {"numerator": numerator, "denominator": denominator,
            "rate": numerator / denominator if denominator else None}


def normalize(text):
    return " ".join(text.split())


def similarity(left, right):
    tokenize = lambda text: re.findall(r"\w+|[^\w\s]", text.casefold())
    return SequenceMatcher(None, tokenize(left), tokenize(right), autojunk=False).ratio()


def read_run(path):
    data = json.loads(Path(path).read_text())
    attempts = data.get("attempts", data.get("runs", [data]))
    completed = {}
    failed = 0
    attempted_ids = set()
    for attempt in attempts:
        for case in attempt["cases"]:
            attempted_ids.add(case["case_id"])
            if case.get("actual"):
                key = case["case_id"]
                if key in completed:
                    raise ValueError(f"Duplicate completed response for {key} in {path}")
                if case["status"] not in {"pass", "mismatch"}:
                    raise ValueError(f"Completed response without a scored status in {path}")
                completed[key] = case
            elif case["status"] == "error":
                failed += 1
    planned_ids = {case["id"] for case in data.get("case_definitions", [])} or attempted_ids
    if not set(completed) <= planned_ids:
        raise ValueError(f"Unexpected completed case IDs in {path}")
    signature_keys = ("provider", "model", "prompt_version", "dataset_version", "requirements_version",
                      "source_hashes", "generation_settings", "requirements_snapshot",
                      "case_definitions", "sample_request_payload")
    signature = hashlib.sha256(json.dumps({key: data.get(key) for key in signature_keys}, sort_keys=True).encode()).hexdigest()
    summary = {
        "source": str(path), "model": data["model"], "prompt_version": data.get("prompt_version"),
        "dataset_version": data.get("dataset_version"), "comparison_group": signature,
        "planned_cases": len(planned_ids), "completed_responses": len(completed),
        "cases_without_response": len(planned_ids - completed.keys()), "failed_request_attempts": failed,
        "pass_rate": fraction(sum(c["status"] == "pass" for c in completed.values()), len(completed)),
        "decision_match_rate": fraction(sum(c["checks"]["decision_matches"] for c in completed.values()), len(completed)),
        "required_reference_rate": fraction(sum(c["checks"]["required_references_present"] for c in completed.values()), len(completed)),
    }
    return summary, completed, planned_ids


def analyze(paths):
    runs = [read_run(path) for path in paths]
    grouped = defaultdict(list)
    for run in runs:
        grouped[run[0]["comparison_group"]].append(run)
    groups = []
    for signature, members in grouped.items():
        case_ids = sorted(set().union(*(planned for _, _, planned in members)))
        case_results = []
        pair_scores = []
        for key in case_ids:
            observations = [cases[key] for _, cases, _ in members if key in cases]
            answers = [normalize(c["actual"]["answer"]) for c in observations]
            pairs = [similarity(a, b) for a, b in combinations(answers, 2)]
            pair_scores.extend(pairs)
            case_results.append({
                "case_id": key, "observations": len(observations),
                "passes": sum(c["status"] == "pass" for c in observations),
                "pass_rate": fraction(sum(c["status"] == "pass" for c in observations), len(observations)),
                "results": [cases[key]["status"] if key in cases else "no_response" for _, cases, _ in members],
                "distinct_decisions": len({c["actual"]["decision"] for c in observations}),
                "distinct_rule_id_sets": len({tuple(sorted(set(c["actual"]["rule_ids"]))) for c in observations}),
                "distinct_normalized_answers": len(set(answers)),
                "pairwise_wording_similarity_mean": statistics.mean(pairs) if pairs else None,
                "pairwise_wording_similarity_min": min(pairs) if pairs else None,
            })
        total = sum(s["completed_responses"] for s, _, _ in members)
        repeated = [c for c in case_results if c["observations"] >= 2]
        groups.append({
            "comparison_group": signature, "sources": [s["source"] for s, _, _ in members],
            "run_count": len(members), "completed_responses": total,
            "pass_rate": fraction(sum(s["pass_rate"]["numerator"] for s, _, _ in members), total),
            "decision_match_rate": fraction(sum(s["decision_match_rate"]["numerator"] for s, _, _ in members), total),
            "required_reference_rate": fraction(sum(s["required_reference_rate"]["numerator"] for s, _, _ in members), total),
            "failed_request_attempts": sum(s["failed_request_attempts"] for s, _, _ in members),
            "repeated_cases": len(repeated),
            "cases_with_changed_pass_status": [c["case_id"] for c in repeated if len(set(c["results"]) - {"no_response"}) > 1],
            "cases_with_changed_decision": [c["case_id"] for c in repeated if c["distinct_decisions"] > 1],
            "cases_with_changed_rule_id_set": [c["case_id"] for c in repeated if c["distinct_rule_id_sets"] > 1],
            "cases_with_changed_wording": [c["case_id"] for c in repeated if c["distinct_normalized_answers"] > 1],
            "pairwise_wording_similarity_mean": statistics.mean(pair_scores) if pair_scores else None,
            "pairwise_wording_similarity_median": statistics.median(pair_scores) if pair_scores else None,
            "cases": case_results,
        })
    return {"method": {
        "pass_rate": "Empirical automated passes / completed scored responses. Request errors are reported separately.",
        "grouping": "Only runs with identical saved model, provider, prompt, dataset, requirements, source hashes, generation settings and request snapshots are pooled.",
        "wording": "Collapse whitespace for distinct-answer counts. Pairwise similarity uses case-folded word and punctuation tokens with difflib.SequenceMatcher (autojunk=False).",
        "rule_ids": "Sets of IDs; order and duplicate IDs do not count as variation.",
        "limitations": "Wording similarity is not semantic correctness. A few repeats do not establish production reliability. No model judge was used."},
        "runs": [summary for summary, _, _ in runs], "comparison_groups": groups}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = analyze(args.runs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(f"Analyzed {len(result['runs'])} runs in {len(result['comparison_groups'])} comparable groups: {args.output}")


if __name__ == "__main__":
    main()
