"""Custom error handling."""

from fastapi import Request, status
from fastapi.responses import JSONResponse


def handle_llm_assistant_timeout_error(_: Request, error: Exception) -> JSONResponse:
    """Translate a timed out LLM assistant call into a 504 response.

    This is registered as a callback and will be called by FastAPI when an API handler
    raises an LLM assistant timeout error.
    """
    return JSONResponse(content={"detail": str(error)}, status_code=status.HTTP_504_GATEWAY_TIMEOUT)
