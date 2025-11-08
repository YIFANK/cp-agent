"""Core package for the competitive programming agent."""

from .agent import CompetitiveProgrammingAgent, GenerationError
from .config import AgentSettings

__all__ = [
    "AgentSettings",
    "CompetitiveProgrammingAgent",
    "GenerationError",
]
