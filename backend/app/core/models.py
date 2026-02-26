"""Pydantic models for API request / response validation."""

from pydantic import BaseModel, Field


class AnalyseRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="User input text to analyse",
        examples=["I had a wonderful day at the park with my family."],
    )


class AnalyseResponse(BaseModel):
    user_input: str
    summarized_text: str
    emotion: str
    emoji: str
    reason: str
    accuracy_score: float = Field(..., ge=0, le=100)
