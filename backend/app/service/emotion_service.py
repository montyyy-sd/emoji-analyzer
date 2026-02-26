"""Service layer — bridges the API route to the LangGraph pipeline."""

from app.agent.graph import emotion_graph
from app.core.models import AnalyseResponse
from app.core.exceptions import LLMError
from app.observability.logger import logger


async def analyse_emotion(text: str) -> AnalyseResponse:
    """Run the full emotion-analysis graph and return a validated response."""

    initial_state = {
        "user_input": text,
        "summarized_text": None,
        "emotion": None,
        "emoji": None,
        "reason": None,
        "accuracy_score": None,
        "retry_count": 0,
    }

    logger.info("Starting emotion graph (input length=%d)", len(text))

    try:
        result = await emotion_graph.ainvoke(initial_state)
    except Exception as exc:
        logger.exception("Graph execution failed")
        raise LLMError(detail=str(exc)) from exc

    logger.info(
        "Graph complete — emotion=%s accuracy=%.1f retries=%d",
        result.get("emotion"),
        result.get("accuracy_score", 0),
        result.get("retry_count", 0),
    )

    return AnalyseResponse(
        user_input=result["user_input"],
        summarized_text=result["summarized_text"],
        emotion=result["emotion"],
        emoji=result["emoji"],
        reason=result["reason"],
        accuracy_score=result["accuracy_score"],
    )
