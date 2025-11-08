"""Prompt builders for the competitive programming agent."""

from __future__ import annotations

from textwrap import dedent
from typing import Iterable, Optional


def build_system_prompt(*, tone: str = "professional") -> str:
    """Return the system prompt steering the model."""

    instructions = {
        "professional": "You are a meticulous competitive programming problem setter.",
        "friendly": "You are a friendly but precise programming contest coach.",
    }
    return instructions.get(tone, instructions["professional"])


def build_user_prompt(
    draft_statement: str,
    *,
    tags: Optional[Iterable[str]] = None,
    difficulty: Optional[str] = None,
    additional_notes: Optional[str] = None,
) -> str:
    """Compose the user prompt given the draft details."""

    sections = [
        "You will receive a draft competitive programming problem statement.",
        "Rewrite it as a complete problem statement ready for a programming contest. Write the generator and validator in c++ using testlib.h library.",
        "Write the statement, input_format, output_format, constraints in latex format.",
        "For the problem statement, flavor it with a story about Busy Beaver, which is our contest Mascot. Make the story engaging and interesting."
        "Produce a JSON object with the following keys:",
        (
            "refined_statement, input_format, output_format, constraints"
            " generator, validator."
        ),
    ]

    # if tags:
    #     sections.append(
    #         "Focus on the following topical tags: "
    #         + ", ".join(sorted(tags))
    #         + "."
    #     )
    # if difficulty:
    #     sections.append(f"Target overall difficulty: {difficulty}.")
    # if additional_notes:
    #     sections.append("Additional setter notes: \n" + additional_notes.strip())

    sections.append("Draft statement: \n" + dedent(draft_statement).strip())
    sections.append(
        "When writing code blocks, use triple backticks with language hints."
        " Provide at least two sample tests with explanations."
        " The generator and validator should be executable Python scripts that follow"
        " the `if __name__ == \"__main__\"` convention."
    )

    return "\n\n".join(section.strip() for section in sections if section)
