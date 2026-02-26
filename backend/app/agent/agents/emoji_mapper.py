from typing import Any

from app.agent.base import BaseAgent
from app.agent.prompts import EMOJI_MAPPER_SYSTEM

FALLBACK_EMOJI: dict[str, str] = {
    "joy": "\U0001f604",
    "sadness": "\U0001f622",
    "anger": "\U0001f621",
    "fear": "\U0001f628",
    "surprise": "\U0001f632",
    "disgust": "\U0001f922",
    "trust": "\U0001f91d",
    "anticipation": "\U0001f929",
    "love": "\u2764\ufe0f",
    "neutral": "\U0001f610",
}


class EmojiMapperAgent(BaseAgent):
    name = "emoji_mapper"

    async def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        emoji = await self._chat(EMOJI_MAPPER_SYSTEM, state["emotion"])
        emoji = emoji.strip()

        if not emoji or len(emoji) > 4:
            emoji = FALLBACK_EMOJI.get(state["emotion"], "\U0001f610")

        return {"emoji": emoji}
