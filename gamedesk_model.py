"""Coordinate answer generation and load local model configuration."""

import os
import time
from pathlib import Path

from gamedesk_answers import ChatError, parse_and_validate_answer
from gamedesk_groq import DEFAULT_MODEL, MODELS, request_completion
from gamedesk_prompt import PROMPT_VERSION, make_payload
from gamedesk_tracing import trace_model_call


ROOT = Path(__file__).resolve().parent


def generate_answer(question, scenario_context, configuration, requirements):
    """Request an answer, validate it, and record its model and trace metadata."""
    payload = make_payload(question, scenario_context, requirements, configuration["model"])

    with trace_model_call(payload, PROMPT_VERSION, requirements["version"]) as trace:
        _validate_configuration(configuration)
        started_at = time.monotonic()

        response_body = request_completion(payload, configuration["key"])
        answer = parse_and_validate_answer(response_body, requirements)
        result = _add_metadata(answer, configuration, requirements, started_at)

        trace.record_output(result)
        return {**result, **trace.identifiers()}


def _add_metadata(answer, configuration, requirements, started_at):
    return {
        **answer,
        "model": configuration["model"],
        "provider": "Groq",
        "latency_ms": round((time.monotonic() - started_at) * 1000),
        "prompt_version": PROMPT_VERSION,
        "requirements_version": requirements["version"],
        "evaluation_run": False,
    }


def load_configuration():
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text().splitlines():
            name, separator, value = line.partition("=")
            name = name.strip()
            if not separator or name not in {"GROQ_API_KEY", "GROQ_MODEL"}:
                continue
            value = value.strip().strip("\"'")
            os.environ.setdefault(name, value)
    return {
        "key": os.environ.get("GROQ_API_KEY", "").strip(),
        "model": os.environ.get("GROQ_MODEL", DEFAULT_MODEL).strip(),
    }


def _validate_configuration(configuration):
    if not configuration["key"]:
        raise ChatError("Add your Groq key locally with: python3 server.py --setup-key", 503)
    if configuration["model"] not in MODELS:
        raise ChatError("Choose a supported GPT-OSS model in your local configuration.", 503)
