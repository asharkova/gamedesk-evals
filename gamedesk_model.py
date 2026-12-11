"""Coordinate answer generation and load local model configuration."""

import os
import re
import time
from pathlib import Path

import gamedesk_gemini
import gamedesk_openai
import gamedesk_deepseek

from gamedesk_answers import ChatError, parse_and_validate_answer
from gamedesk_groq import DEFAULT_MODEL, MODELS, request_completion
from gamedesk_prompt import PROMPT_VERSION, make_payload
from gamedesk_tracing import trace_model_call


ROOT = Path(__file__).resolve().parent


def generate_answer(question, scenario_context, configuration, requirements):
    """Request an answer, validate it, and record its model and trace metadata."""
    payload = make_payload(question, scenario_context, requirements, configuration["model"])

    _validate_configuration(configuration)
    provider = configuration.get("provider", "groq")
    trace_options = {"provider": provider_name(configuration)} if provider != "groq" else {}
    if provider == "gemini":
        payload["max_tokens"] = payload.pop("max_completion_tokens")
        payload["reasoning_effort"] = configuration.get("reasoning_effort", "minimal")
    if provider == "deepseek":
        payload = gamedesk_deepseek.prepare_payload(payload)
    if provider == "openai":
        payload["reasoning_effort"] = "none"
    with trace_model_call(payload, PROMPT_VERSION, requirements["version"], **trace_options) as trace:
        started_at = time.monotonic()

        send = {"gemini": gamedesk_gemini.request_completion, "openai": gamedesk_openai.request_completion, "deepseek": gamedesk_deepseek.request_completion}.get(provider, request_completion)
        response_body = send(payload, configuration["key"])
        answer = parse_and_validate_answer(response_body, requirements)
        result = _add_metadata(answer, configuration, requirements, started_at)

        trace.record_output(result)
        return {**result, **trace.identifiers()}


def _add_metadata(answer, configuration, requirements, started_at):
    return {
        **answer,
        "model": configuration["model"],
        "provider": provider_name(configuration),
        "latency_ms": round((time.monotonic() - started_at) * 1000),
        "prompt_version": PROMPT_VERSION,
        "requirements_version": requirements["version"],
        "evaluation_run": False,
    }


PROVIDERS = ("groq", "gemini", "openai", "deepseek")


def provider_name(configuration):
    return {"groq": "Groq", "gemini": "Gemini", "openai": "OpenAI", "deepseek": "DeepSeek"}.get(configuration.get("provider", "groq"), "Unknown")


def supported_model(configuration):
    provider = configuration.get("provider", "groq")
    model = configuration["model"]
    if provider == "groq":
        return model in MODELS
    if provider == "deepseek":
        return model == gamedesk_deepseek.DEFAULT_MODEL
    if provider == "openai":
        return model == gamedesk_openai.DEFAULT_MODEL
    return provider == "gemini" and bool(re.fullmatch(r"gemini-[a-z0-9][a-z0-9.-]*", model))


def load_configuration(provider=None, model=None, reasoning_effort=None):
    path = ROOT / ".env"
    allowed = {"DEEPSEEK_API_KEY", "DEEPSEEK_MODEL", "OPENAI_API_KEY", "OPENAI_MODEL", "GROQ_API_KEY", "GROQ_MODEL", "GEMINI_API_KEY", "GEMINI_MODEL", "GEMINI_REASONING_EFFORT", "GAMEDESK_PROVIDER"}
    if path.exists():
        for line in path.read_text().splitlines():
            name, separator, value = line.partition("=")
            name = name.strip()
            if separator and name in allowed:
                os.environ.setdefault(name, value.strip().strip("\"'"))
    provider = (provider or os.environ.get("GAMEDESK_PROVIDER", "groq")).lower()
    if provider not in PROVIDERS:
        raise ChatError("Choose provider groq, gemini, openai, or deepseek.", 503)
    prefix = provider.upper()
    default = {"groq": DEFAULT_MODEL, "gemini": gamedesk_gemini.DEFAULT_MODEL, "openai": gamedesk_openai.DEFAULT_MODEL, "deepseek": gamedesk_deepseek.DEFAULT_MODEL}[provider]
    configuration = {"provider": provider, "key": os.environ.get(prefix + "_API_KEY", "").strip(),
                     "model": model or os.environ.get(prefix + "_MODEL", default).strip()}
    if provider == "gemini":
        configuration["reasoning_effort"] = reasoning_effort or os.environ.get("GEMINI_REASONING_EFFORT", "minimal").strip()
    elif reasoning_effort is not None:
        raise ChatError("Reasoning effort selection is supported only for Gemini.", 503)
    return configuration


def save_api_key(provider, key):
    if provider not in PROVIDERS or not key or any(c.isspace() for c in key):
        raise ValueError("The key must be non-empty and contain no whitespace.")
    path = ROOT / ".env"
    setting = provider.upper() + "_API_KEY"
    lines = path.read_text().splitlines() if path.exists() else []
    lines = [line for line in lines if line.partition("=")[0].strip() != setting]
    lines.append(setting + "=" + key)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.fchmod(descriptor, 0o600)
    with os.fdopen(descriptor, "w") as handle:
        handle.write("\n".join(lines) + "\n")


def _validate_configuration(configuration):
    provider = configuration.get("provider", "groq")
    if provider not in PROVIDERS:
        raise ChatError("Choose provider groq, gemini, openai, or deepseek.", 503)
    if not configuration["key"]:
        raise ChatError(f"Add your {provider_name(configuration)} key locally with: python3 server.py --provider {provider} --setup-key", 503)
    if provider == "gemini" and configuration.get("reasoning_effort", "minimal") not in {"minimal", "low", "medium", "high"}:
        raise ChatError("Choose Gemini reasoning effort minimal, low, medium, or high.", 503)
    if not supported_model(configuration):
        raise ChatError("Choose a supported model for the selected provider.", 503)
