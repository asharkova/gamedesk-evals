"""Send one DeepSeek request and translate connection failures into ChatError."""

import copy
import json
import socket
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from gamedesk_answers import ChatError


API_URL = "https://api.deepseek.com/chat/completions"
DEFAULT_MODEL = "deepseek-flash"

REQUEST_TIMEOUT_SECONDS = 45
MAX_RESPONSE_BYTES = 262144


def request_completion(payload, api_key):
    request = Request(
        API_URL,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json",
            "User-Agent": "GameDesk-Evals/0.2",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            response_body = response.read(MAX_RESPONSE_BYTES + 1)
            if len(response_body) > MAX_RESPONSE_BYTES:
                raise ChatError("The model returned an oversized response.")
            return response_body
    except HTTPError as error:
        error.close()
        if error.code in {401, 403}:
            raise ChatError(
                "DeepSeek rejected the API key or model access. Check your DeepSeek API project and billing.",
                503,
            ) from None
        if error.code == 402:
            raise ChatError("DeepSeek balance is insufficient. Add API credits in your DeepSeek console.", 503) from None
        if error.code == 429:
            raise ChatError(
                "DeepSeek quota or rate limit was reached. No retries or provider fallback were made.",
                429,
            ) from None
        raise ChatError(
            "DeepSeek could not complete the request. Check model availability and try again."
        ) from None
    except (TimeoutError, socket.timeout):
        raise ChatError("The model request timed out. Please try again.", 504) from None
    except URLError:
        raise ChatError("Could not reach DeepSeek. Check your internet connection.", 502) from None


def prepare_payload(payload):
    """Adapt the shared answer contract to DeepSeek's documented JSON mode."""
    adapted = copy.deepcopy(payload)
    schema = adapted["response_format"]["json_schema"]["schema"]
    adapted["response_format"] = {"type": "json_object"}
    adapted["max_tokens"] = adapted.pop("max_completion_tokens")
    adapted["thinking"] = {"type": "disabled"}
    adapted["messages"][0]["content"] += (
        '\nOutput one JSON object matching this schema: ' + json.dumps(schema)
        + '\nFormat example (placeholders only): '
        + '{"decision":"<allowed decision>","answer":"<customer-facing answer>",'
        + '"rule_ids":["<supporting rule ID>"]}. Replace placeholders with valid values.'
    )
    return adapted
