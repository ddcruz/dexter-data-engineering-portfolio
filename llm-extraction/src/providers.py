import json
import time
from typing import Any, Dict

import requests

from .config import (
    LLM_API_KEY,
    LLM_MAX_RETRIES,
    LLM_PROVIDER,
    LLM_TIMEOUT_SECONDS,
    MODEL_NAME,
)


class LLMProviderError(RuntimeError):
    pass


def _post_with_retries(
    url: str,
    headers: Dict[str, str],
    payload: Dict[str, Any],
) -> requests.Response:
    last_error: Exception | None = None

    for attempt in range(LLM_MAX_RETRIES + 1):
        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=LLM_TIMEOUT_SECONDS,
            )

            if response.status_code == 429 or response.status_code >= 500:
                if attempt < LLM_MAX_RETRIES:
                    time.sleep(2**attempt)
                    continue

            response.raise_for_status()
            return response

        except (requests.HTTPError, requests.ConnectionError, requests.Timeout) as exc:
            last_error = exc
            if attempt < LLM_MAX_RETRIES:
                time.sleep(2**attempt)
                continue
            break

    raise LLMProviderError(
        f"LLM request failed after retries for provider '{LLM_PROVIDER}'"
    ) from last_error


def _openai_completion(prompt: str) -> str:
    if not LLM_API_KEY:
        raise LLMProviderError("LLM_API_KEY is required for OpenAI provider")

    response = _post_with_retries(
        url="https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {LLM_API_KEY}",
            "Content-Type": "application/json",
        },
        payload={
            "model": MODEL_NAME,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": "Return strict JSON only."},
                {"role": "user", "content": prompt},
            ],
        },
    )

    data = response.json()
    return data["choices"][0]["message"]["content"]


def _anthropic_completion(prompt: str) -> str:
    if not LLM_API_KEY:
        raise LLMProviderError("LLM_API_KEY is required for Anthropic provider")

    response = _post_with_retries(
        url="https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": LLM_API_KEY,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        },
        payload={
            "model": MODEL_NAME,
            "max_tokens": 2000,
            "temperature": 0,
            "system": "Return strict JSON only.",
            "messages": [{"role": "user", "content": prompt}],
        },
    )

    data = response.json()
    content = data.get("content", [])
    if not content:
        raise LLMProviderError("Anthropic response did not include content")

    return content[0].get("text", "")


def _gemini_completion(prompt: str) -> str:
    if not LLM_API_KEY:
        raise LLMProviderError("LLM_API_KEY is required for Gemini provider")

    model = MODEL_NAME if MODEL_NAME else "gemini-1.5-flash"
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:"
        f"generateContent?key={LLM_API_KEY}"
    )

    response = _post_with_retries(
        url=url,
        headers={"Content-Type": "application/json"},
        payload={
            "generationConfig": {
                "temperature": 0,
                "responseMimeType": "application/json",
            },
            "contents": [{"parts": [{"text": prompt}]}],
        },
    )

    data = response.json()
    candidates = data.get("candidates", [])
    if not candidates:
        raise LLMProviderError("Gemini response did not include candidates")

    parts = candidates[0].get("content", {}).get("parts", [])
    if not parts:
        raise LLMProviderError("Gemini response did not include parts")

    return parts[0].get("text", "")


def run_llm_json_completion(prompt: str) -> str:
    provider = LLM_PROVIDER.lower().strip()

    if provider == "openai":
        return _openai_completion(prompt)
    if provider == "anthropic":
        return _anthropic_completion(prompt)
    if provider == "gemini":
        return _gemini_completion(prompt)

    raise LLMProviderError(
        f"Unsupported provider '{LLM_PROVIDER}'. Use openai, anthropic, or gemini."
    )
