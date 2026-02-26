"""Abstract base class that every agent node inherits from.

Provides a uniform execute → _run contract with built-in tracing and error
handling so individual agent files stay focused on prompt logic only.
"""

from abc import ABC, abstractmethod
from typing import Any

from app.agent.llm import chat
from app.observability.logger import trace_agent, logger


class BaseAgent(ABC):
    """Thin wrapper executed as a LangGraph node function."""

    name: str = "base"

    async def execute(self, state: dict[str, Any]) -> dict[str, Any]:
        """Entry point called by the graph — wraps _run with tracing."""
        with trace_agent(self.name):
            try:
                return await self._run(state)
            except Exception as exc:
                logger.error("Agent [%s] unhandled error: %s", self.name, exc)
                raise

    @abstractmethod
    async def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        """Subclasses implement their LLM call + parsing logic here."""
        ...

    async def _chat(self, system: str, user: str) -> str:
        """Convenience proxy to the shared LLM helper."""
        return await chat(system, user)
