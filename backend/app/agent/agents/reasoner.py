import json
from typing import Any

from app.agent.base import BaseAgent
from app.agent.prompts import REASONER_SYSTEM
from app.observability.logger import logger


class ReasonerAgent(BaseAgent):
    name = "reasoner"

    async def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        prompt = (
            f"Summary:\n{state['summarized_text']}\n\n"
            f"Emotion: {state['emotion']}\n"
            f"Emoji: {state['emoji']}"
        )
        raw = await self._chat(REASONER_SYSTEM, prompt)

        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            logger.warning("Reasoner returned non-JSON, attempting extraction: %s", raw[:200])
            parsed = self._extract_fallback(raw)

        return {
            "reason": str(parsed.get("reason", "Unable to determine reason.")),
            "accuracy_score": self._clamp_score(parsed.get("accuracy_score", 50)),
        }

    @staticmethod
    def _clamp_score(value: Any) -> float:
        try:
            score = float(value)
        except (TypeError, ValueError):
            return 50.0
        return max(0.0, min(100.0, score))

    @staticmethod
    def _extract_fallback(text: str) -> dict[str, Any]:
        """Best-effort extraction when the LLM wraps JSON in markdown fences."""
        import re

        match = re.search(r"\{[^}]+\}", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        return {"reason": text.strip(), "accuracy_score": 50}
