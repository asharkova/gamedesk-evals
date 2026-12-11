"""Send one Gemini request and translate connection failures into ChatError."""

import json
import socket
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from gamedesk_answers import ChatError


API_URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
DEFAULT_MODEL = "gemini-3.5-flash-lite"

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
                "Gemini rejected the API key or model access. Check your Gemini console.",
                503,
            ) from None
        if error.code == 429:
            raise ChatError(
                "Gemini quota or rate limit was reached. No retries or provider fallback were made.",
                429,
            ) from None
        raise ChatError(
            "Gemini could not complete the request. Check model availability and try again."
        ) from None
    except (TimeoutError, socket.timeout):
        raise ChatError("The model request timed out. Please try again.", 504) from None
    except URLError:
        raise ChatError("Could not reach Gemini. Check your internet connection.", 502) from None
