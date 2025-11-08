"""LLM client abstractions used by the competitive programming agent."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

import httpx

from .config import AgentSettings


class LLMClient(ABC):
    """Abstract base class for language model clients."""

    @abstractmethod
    def complete(self, *, prompt: str, settings: AgentSettings, **kwargs: Any) -> str:
        """Return the raw text from the model given the prompt."""


class OpenAIClient(LLMClient):
    """Client that speaks to OpenAI compatible APIs."""

    def __init__(self, *, timeout: float = 60.0) -> None:
        self._timeout = timeout

    def complete(
        self,
        *,
        prompt: str,
        settings: AgentSettings,
        model: Optional[str] = None,
        temperature: float = 0.2,
        response_format: Optional[Dict[str, Any]] = None,
    ) -> str:
        if not settings.api_key:
            raise ValueError("An API key is required to contact the OpenAI API.")

        headers = {
            "Authorization": f"Bearer {settings.api_key}",
            "Content-Type": "application/json",
        }
        if settings.organization:
            headers["OpenAI-Organization"] = settings.organization
        if settings.extra_headers:
            headers.update(settings.extra_headers)

        # Use OpenAI Chat Completions API format
        payload: Dict[str, Any] = {
            "model": model or settings.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
        }
        if response_format:
            payload["response_format"] = response_format

        url = settings.api_base.rstrip("/") + "/chat/completions"
        with httpx.Client(timeout=self._timeout) as client:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()

        # Handle standard OpenAI Chat Completions response
        if "choices" in data and len(data["choices"]) > 0:
            return data["choices"][0]["message"]["content"]

        # Fallback: try Responses API format (for custom/compatible APIs)
        if "output" in data:
            chunks = data["output"]
            return "".join(part.get("content", "") for part in chunks)

        raise RuntimeError("Unexpected response payload from the OpenAI API")


class MockClient(LLMClient):
    """Client used for local development and tests."""

    def __init__(self, *, canned_response: str) -> None:
        self._response = canned_response

    def complete(self, *, prompt: str, settings: AgentSettings, **_: Any) -> str:
        return self._response

    @classmethod
    def from_json_file(cls, path: str) -> "MockClient":
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        return cls(canned_response=json.dumps(data))
