"""Custom HTTP exceptions surfaced by the API layer."""

from fastapi import HTTPException, status


class LLMError(HTTPException):
    def __init__(self, detail: str = "Upstream LLM call failed"):
        super().__init__(status_code=status.HTTP_502_BAD_GATEWAY, detail=detail)


class RetryExhaustedError(HTTPException):
    def __init__(self, detail: str = "Max retries exhausted — accuracy still below threshold"):
        super().__init__(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail)
