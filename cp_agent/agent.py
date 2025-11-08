"""High level interface for turning draft statements into full problem packages."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, Iterable, Optional

from .config import AgentSettings
from .llm import LLMClient
from .prompt import build_system_prompt, build_user_prompt


@dataclass(slots=True)
class AgentResult:
    """Structured representation of the generated problem package."""

    refined_statement: str
    input_format: str
    output_format: str
    generator: str
    validator: str


class GenerationError(RuntimeError):
    """Raised when the language model response cannot be parsed."""


class CompetitiveProgrammingAgent:
    """Wraps the prompt building and parsing logic."""

    def __init__(self, *, llm_client: LLMClient, settings: Optional[AgentSettings] = None) -> None:
        self._llm_client = llm_client
        self._settings = settings or AgentSettings.from_env()

    @property
    def settings(self) -> AgentSettings:
        return self._settings

    def generate_package(
        self,
        draft_statement: str,
        *,
        tags: Optional[Iterable[str]] = None,
        difficulty: Optional[str] = None,
        additional_notes: Optional[str] = None,
        tone: str = "professional",
        model: Optional[str] = None,
        temperature: float = 0.2,
    ) -> AgentResult:
        """Generate a complete problem package from a draft statement."""

        system_prompt = build_system_prompt(tone=tone)
        user_prompt = build_user_prompt(
            draft_statement,
            tags=tags,
            difficulty=difficulty,
            additional_notes=additional_notes,
        )

        combined_prompt = (
            "[SYSTEM]\n"
            + system_prompt
            + "\n[/SYSTEM]\n[USER]\n"
            + user_prompt
            + "\n[/USER]"
        )

        raw_response = self._llm_client.complete(
            prompt=combined_prompt,
            settings=self._settings,
            model=model,
            temperature=temperature,
            response_format={"type": "json_object"},
        )

        try:
            payload = json.loads(raw_response)
        except json.JSONDecodeError as exc:  # pragma: no cover - requires faulty model
            raise GenerationError("The language model returned invalid JSON") from exc

        required_keys = {
            "refined_statement",
            "input_format",
            "output_format",
            "generator",
            "validator",
        }
        missing = required_keys - payload.keys()
        if missing:
            raise GenerationError(
                "The language model response is missing keys: " + ", ".join(sorted(missing))
            )

        return AgentResult(
            refined_statement=payload["refined_statement"],
            input_format=payload["input_format"],
            output_format=payload["output_format"],
            generator=payload["generator"],
            validator=payload["validator"],
        )

    def as_markdown(self, result: AgentResult) -> str:
        """Convert the result into a nicely formatted Markdown document."""

        sections = {
            "Problem Statement": result.refined_statement,
            "Input": result.input_format,
            "Output": result.output_format,
            "Generator": result.generator,
            "Validator": result.validator,
        }

        return "\n\n".join(f"## {title}\n\n{body}" for title, body in sections.items())
