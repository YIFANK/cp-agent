"""Configuration helpers for the competitive programming agent."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


@dataclass(slots=True)
class AgentSettings:
    """Settings required to talk to an LLM backend."""

    api_key: Optional[str] = None
    model: str = "gpt-4o-mini"
    api_base: str = "https://api.openai.com/v1"
    extra_headers: Optional[dict[str, str]] = None
    organization: Optional[str] = None

    @classmethod
    def from_env(cls) -> "AgentSettings":
        """Build settings from the current environment variables."""

        from os import getenv

        return cls(
            api_key=getenv("OPENAI_API_KEY"),
            model=getenv("CP_AGENT_MODEL", "gpt-4o-mini"),
            api_base=getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            organization=getenv("OPENAI_ORG"),
        )

    def with_overrides(
        self,
        *,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        api_base: Optional[str] = None,
        organization: Optional[str] = None,
    ) -> "AgentSettings":
        """Return a copy with overrides applied."""

        return AgentSettings(
            api_key=api_key or self.api_key,
            model=model or self.model,
            api_base=api_base or self.api_base,
            extra_headers=self.extra_headers,
            organization=organization or self.organization,
        )
