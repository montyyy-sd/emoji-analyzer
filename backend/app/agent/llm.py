"""Shared async OpenAI chat completion helper with retry and timeout."""

from openai import AsyncOpenAI, APIError, APITimeoutError, RateLimitError

from app.core.config import get_settings
from app.observability.logger import logger

_settings = get_settings()
_client = AsyncOpenAI(api_key=_settings.OPENAI_API_KEY)

_RETRYABLE = (APITimeoutError, RateLimitError)
_MAX_LLM_RETRIES = 2


async def chat(system: str, user: str) -> str:
    """Single-turn completion with automatic retry on transient failures."""
    last_exc: Exception | None = None

    for attempt in range(_MAX_LLM_RETRIES + 1):
        try:
            response = await _client.chat.completions.create(
                model=_settings.OPENAI_MODEL,
                temperature=_settings.OPENAI_TEMPERATURE,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            )
            content = response.choices[0].message.content
            return (content or "").strip()
        except _RETRYABLE as exc:
            last_exc = exc
            logger.warning("LLM transient error (attempt %d/%d): %s", attempt + 1, _MAX_LLM_RETRIES + 1, exc)
        except APIError as exc:
            logger.error("LLM non-retryable error: %s", exc)
            raise

    raise last_exc  # type: ignore[misc]
