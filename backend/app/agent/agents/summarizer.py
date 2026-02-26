from typing import Any

from app.agent.base import BaseAgent
from app.agent.prompts import SUMMARIZER_SYSTEM


class SummarizerAgent(BaseAgent):
    name = "summarizer"

    async def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        summary = await self._chat(SUMMARIZER_SYSTEM, state["user_input"])
        return {"summarized_text": summary}
