import json
from typing import Any

from app.agent.base import BaseAgent
from app.agent.prompts import EVALUATOR_SYSTEM
from app.observability.logger import logger


class EvaluatorAgent(BaseAgent):
    name = "evaluator"

    async def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        prompt = (
            f"Summary:\n{state['summarized_text']}\n"
            f"Emotion: {state['emotion']}\n"
            f"Emoji: {state['emoji']}\n"
            f"Reason: {state['reason']}\n"
            f"Accuracy: {state['accuracy_score']}"
        )
        raw = await self._chat(EVALUATOR_SYSTEM, prompt)

        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            logger.warning("Evaluator returned non-JSON, defaulting to pass: %s", raw[:200])
            parsed = {"pass": True}

        if parsed.get("pass"):
            logger.info("Evaluator: PASS (score=%.1f)", state.get("accuracy_score", 0))
            return {}

        logger.info(
            "Evaluator: FAIL — feedback=%s",
            parsed.get("feedback", "none"),
        )
        return {"retry_count": 1}
