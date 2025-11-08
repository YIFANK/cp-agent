"""Configuration helpers for the competitive programming agent."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Try to find .env file in multiple locations:
# 1. Current working directory (where user runs the command)
# 2. Source project root (for development)
# 3. Search upward from current directory (default dotenv behavior)
import os

# First, try current working directory
_cwd_env = Path(os.getcwd()) / ".env"
if _cwd_env.exists():
    load_dotenv(_cwd_env)
else:
    # Try source project root (when running from source)
    try:
        _source_root = Path(__file__).parent.parent  # Go from config.py -> cp_agent -> project root
        _source_env = _source_root / ".env"
        if _source_env.exists():
            load_dotenv(_source_env)
        else:
            # Fallback: search upward from current directory (default dotenv behavior)
            load_dotenv()
    except Exception:
        # If anything fails, just use default behavior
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
        # Ensure .env is loaded (in case it wasn't loaded at import time)
        # Try current working directory first
        from os import getenv, getcwd
        
        _cwd_env = Path(getcwd()) / ".env"
        if _cwd_env.exists():
            load_dotenv(_cwd_env, override=False)  # override=False to not overwrite existing env vars
        else:
            # Try source project root
            try:
                _source_root = Path(__file__).parent.parent
                _source_env = _source_root / ".env"
                if _source_env.exists():
                    load_dotenv(_source_env, override=False)
                else:
                    # Fallback: search upward from current directory
                    load_dotenv(override=False)
            except Exception:
                load_dotenv(override=False)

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
