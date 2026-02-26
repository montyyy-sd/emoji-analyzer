from typing import Any

from app.agent.base import BaseAgent
from app.agent.prompts import CLASSIFIER_SYSTEM

VALID_EMOTIONS = frozenset(
    ["joy", "sadness", "anger", "fear", "surprise", "disgust", "trust", "anticipation", "love", "neutral"]
)


class ClassifierAgent(BaseAgent):
    name = "classifier"

    async def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        raw = await self._chat(CLASSIFIER_SYSTEM, state["summarized_text"])
        emotion = raw.lower().strip().rstrip(".")

        if emotion not in VALID_EMOTIONS:
            emotion = "neutral"

        return {"emotion": emotion}
