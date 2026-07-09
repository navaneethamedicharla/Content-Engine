"""
utils.py – Shared utilities: LLM caller with fallback models + retry, JSON parser.
"""

import json
import re
import time
from typing import Any

import requests
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, LLM_MODELS_FREE

MAX_RETRIES = 2
RETRY_DELAY = 2


def _strip_thinking(text: str) -> str:
    """
    Remove <think>...</think> blocks that some models (e.g. Nemotron) emit
    before their actual response.
    """
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()


def call_llm(system: str, user: str) -> str:
    """
    Call OpenRouter chat completion with model fallback + retry on transient errors.
    Tries each model in LLM_MODELS_FREE in order until one succeeds.
    """
    if not OPENROUTER_API_KEY:
        raise EnvironmentError("OPENROUTER_API_KEY is not set in .env")

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    last_error: Exception | None = None

    for model in LLM_MODELS_FREE:
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                resp = requests.post(
                    f"{OPENROUTER_BASE_URL}/chat/completions",
                    headers=headers,
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": system},
                            {"role": "user", "content": user},
                        ],
                        "temperature": 0.7,
                    },
                    timeout=45,
                )
                if resp.status_code == 401:
                    raise PermissionError("Invalid OPENROUTER_API_KEY (401 Unauthorized)")
                if resp.status_code == 402:
                    raise PermissionError(
                        "OpenRouter account out of credits (402 Payment Required). "
                        "Free models should not require credits — check your account at openrouter.ai."
                    )
                if resp.status_code == 429:
                    # Rate limited on this model — try next model
                    last_error = Exception(f"{model} rate limited (429)")
                    break  # break retry loop, try next model
                resp.raise_for_status()

                data = resp.json()

                # OpenRouter sometimes returns 200 with an error payload
                if "error" in data:
                    err_code = data["error"].get("code", 0)
                    err_msg  = data["error"].get("message", "unknown error")
                    if err_code == 429:
                        last_error = Exception(f"{model} rate limited: {err_msg}")
                        break  # try next model
                    raise ValueError(f"{model} API error: {err_msg}")

                content = data["choices"][0]["message"]["content"]
                if content is None:
                    raise ValueError(f"{model} returned null content")
                content = _strip_thinking(content)
                if not content:
                    raise ValueError(f"{model} returned empty content after stripping")
                return content

            except PermissionError:
                raise  # Always re-raise auth/payment errors immediately
            except (requests.Timeout, requests.ConnectionError, ValueError) as e:
                last_error = e
                time.sleep(RETRY_DELAY * attempt)

    raise RuntimeError(
        f"All models failed. Last error: {last_error}\n"
        f"Tried: {', '.join(LLM_MODELS_FREE)}"
    )


def parse_json(text: str) -> dict[str, Any]:
    """Strip markdown fences and parse JSON."""
    cleaned = re.sub(r"```(?:json)?\s*|\s*```", "", text).strip()
    return json.loads(cleaned)
