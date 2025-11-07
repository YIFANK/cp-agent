"""Command line entry point for the competitive programming agent."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable, Optional

from .agent import CompetitiveProgrammingAgent
from .config import AgentSettings
from .llm import MockClient, OpenAIClient


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "draft",
        nargs="?",
        help="Path to a file containing the draft statement (defaults to stdin).",
    )
    parser.add_argument("--output", "-o", help="Write the generated package to this file.")
    parser.add_argument("--model", help="Override the target model.")
    parser.add_argument("--api-key", help="Provide the API key explicitly.")
    parser.add_argument("--api-base", help="Override the API base URL.")
    parser.add_argument("--tags", nargs="*", help="Optional tags to steer the model.")
    parser.add_argument("--difficulty", help="Target difficulty level.")
    parser.add_argument("--notes", help="Additional instructions for the agent.")
    parser.add_argument(
        "--tone",
        default="professional",
        choices=("professional", "friendly"),
        help="Tone of the refined statement.",
    )
    parser.add_argument(
        "--mock-response",
        help="Use a canned JSON response from a file instead of contacting an API.",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.2,
        help="Sampling temperature passed to the model.",
    )
    return parser.parse_args(list(argv) if argv is not None else None)


def read_draft(path: Optional[str]) -> str:
    if path:
        return Path(path).read_text(encoding="utf-8")
    return sys.stdin.read()


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)

    draft_statement = read_draft(args.draft)
    settings = AgentSettings.from_env().with_overrides(
        api_key=args.api_key,
        model=args.model,
        api_base=args.api_base,
    )

    if args.mock_response:
        client = MockClient.from_json_file(args.mock_response)
    else:
        client = OpenAIClient()

    agent = CompetitiveProgrammingAgent(llm_client=client, settings=settings)
    result = agent.generate_package(
        draft_statement,
        tags=args.tags,
        difficulty=args.difficulty,
        additional_notes=args.notes,
        tone=args.tone,
        model=args.model,
        temperature=args.temperature,
    )

    markdown = agent.as_markdown(result)

    if args.output:
        Path(args.output).write_text(markdown, encoding="utf-8")
    else:
        print(markdown)

    # Optionally also dump the JSON to accompany the Markdown.
    json_payload = {
        "refined_statement": result.refined_statement,
        "input_format": result.input_format,
        "output_format": result.output_format,
        "constraints": result.constraints,
        "scoring_notes": result.scoring_notes,
        "sample_tests": result.sample_tests,
        "generator": result.generator,
        "validator": result.validator,
        "reference_solution": result.reference_solution,
        "explanation": result.explanation,
        "tags": list(result.tags),
        "difficulty": result.difficulty,
    }

    if args.output:
        json_path = Path(args.output).with_suffix(".json")
        json_path.write_text(json.dumps(json_payload, indent=2), encoding="utf-8")
    else:
        print("\nJSON payload:\n")
        print(json.dumps(json_payload, indent=2))

    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
