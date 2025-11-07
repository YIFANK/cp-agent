"""Minimal Flask application exposing the competitive programming agent."""

from __future__ import annotations

import json
from typing import Any, Dict

from flask import Flask, jsonify, render_template, request

from cp_agent import AgentSettings, CompetitiveProgrammingAgent, GenerationError
from cp_agent.llm import MockClient, OpenAIClient

app = Flask(__name__)


def _build_agent(payload: Dict[str, Any]) -> CompetitiveProgrammingAgent:
    settings = AgentSettings.from_env().with_overrides(
        api_key=payload.get("apiKey"),
        model=payload.get("model"),
        api_base=payload.get("apiBase"),
    )

    if payload.get("useMock"):
        mock_source = payload.get("mockPath", "samples/mock_response.json")
        client = MockClient.from_json_file(mock_source)
    else:
        client = OpenAIClient()

    return CompetitiveProgrammingAgent(llm_client=client, settings=settings)


@app.get("/")
def index() -> str:
    return render_template("index.html")


@app.post("/api/generate")
def generate() -> Any:
    data = request.get_json(force=True)
    agent = _build_agent(data)

    try:
        result = agent.generate_package(
            data.get("draft", ""),
            tags=data.get("tags"),
            difficulty=data.get("difficulty"),
            additional_notes=data.get("notes"),
            tone=data.get("tone", "professional"),
            model=data.get("model"),
            temperature=float(data.get("temperature", 0.2)),
        )
    except GenerationError as exc:
        return jsonify({"error": str(exc)}), 400
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    markdown = agent.as_markdown(result)
    return jsonify(
        {
            "markdown": markdown,
            "json": {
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
            },
        }
    )


if __name__ == "__main__":  # pragma: no cover
    app.run(debug=True)
