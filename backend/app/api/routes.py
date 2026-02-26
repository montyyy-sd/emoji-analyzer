"""API route definitions for the Emotion Analyser."""

from fastapi import APIRouter

from app.core.models import AnalyseRequest, AnalyseResponse
from app.service.emotion_service import analyse_emotion

router = APIRouter(prefix="/v1", tags=["Emotion Analyser"])


@router.post(
    "/emotionAnalyser",
    response_model=AnalyseResponse,
    summary="Analyse emotion from text",
    description="Accepts free-form text and returns a 4-line summary, emotion label, emoji, reasoning, and accuracy score.",
)
async def emotion_analyser(payload: AnalyseRequest) -> AnalyseResponse:
    return await analyse_emotion(payload.text)
