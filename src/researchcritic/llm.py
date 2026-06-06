"""OpenAI-compatible model helpers."""

from __future__ import annotations

import os
import json
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


@dataclass(slots=True)
class ChatResult:
    content: str
    raw_model: str


def get_deepseek_api_key() -> str | None:
    return os.environ.get("DEEPSEEK_API_KEY")


def run_openai_compatible_chat(
    *,
    messages: list[dict[str, str]],
    api_key: str,
    base_url: str,
    model: str,
    reasoning_effort: str | None = None,
    extra_body: dict[str, Any] | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
) -> ChatResult:
    try:
        from openai import OpenAI
    except ImportError:
        return _run_chat_with_stdlib_http(
            messages=messages,
            api_key=api_key,
            base_url=base_url,
            model=model,
            reasoning_effort=reasoning_effort,
            extra_body=extra_body,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    client = OpenAI(api_key=api_key, base_url=base_url)
    kwargs: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "stream": False,
    }
    if reasoning_effort:
        kwargs["reasoning_effort"] = reasoning_effort
    if extra_body:
        kwargs["extra_body"] = extra_body
    if temperature is not None:
        kwargs["temperature"] = temperature
    if max_tokens is not None:
        kwargs["max_tokens"] = max_tokens
    response = client.chat.completions.create(**kwargs)
    content = response.choices[0].message.content or ""
    return ChatResult(content=content, raw_model=model)


def _run_chat_with_stdlib_http(
    *,
    messages: list[dict[str, str]],
    api_key: str,
    base_url: str,
    model: str,
    reasoning_effort: str | None = None,
    extra_body: dict[str, Any] | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
) -> ChatResult:
    body: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "stream": False,
    }
    if reasoning_effort:
        body["reasoning_effort"] = reasoning_effort
    if temperature is not None:
        body["temperature"] = temperature
    if max_tokens is not None:
        body["max_tokens"] = max_tokens
    if extra_body:
        body.update(extra_body)

    endpoint = base_url.rstrip("/") + "/chat/completions"
    request = Request(
        endpoint,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "ResearchCritic/0.1",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=180) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"model provider returned HTTP {exc.code}: {detail[:500]}") from exc
    except URLError as exc:
        raise RuntimeError(f"model provider request failed: {exc}") from exc

    try:
        content = payload["choices"][0]["message"].get("content") or ""
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError(f"unexpected chat response shape: {payload}") from exc
    return ChatResult(content=content, raw_model=model)


def read_api_key_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read().strip()
