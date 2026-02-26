"""Centralised graph state definition — single source of truth for all agents."""

from typing import Annotated, Optional, TypedDict

from operator import add


def _replace(existing: object, new: object) -> object:
    """Reducer: always keep the latest value."""
    return new


def _increment(existing: int, new: int) -> int:
    """Reducer: accumulate retry count."""
    return existing + new


class EmotionGraphState(TypedDict, total=False):
    user_input: Annotated[str, _replace]
    summarized_text: Annotated[Optional[str], _replace]
    emotion: Annotated[Optional[str], _replace]
    emoji: Annotated[Optional[str], _replace]
    reason: Annotated[Optional[str], _replace]
    accuracy_score: Annotated[Optional[float], _replace]
    retry_count: Annotated[int, _increment]
