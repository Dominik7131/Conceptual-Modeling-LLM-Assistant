"""The FastAPI app of the LLM assistant server."""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from functools import partial

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.dependencies import ApiDependencies, set_api_dependencies
from api.errors import handle_llm_assistant_timeout_error
from api.llm_assistant_service import LLMAssistantTimeoutError
from api.routers.merge import merge_router
from api.routers.root import root_router
from api.routers.save import save_router
from api.routers.suggest import suggest_router

logger = logging.getLogger(__name__)


@asynccontextmanager
async def _api_lifespan(_: FastAPI, api_dependencies: ApiDependencies) -> AsyncGenerator[None]:
    logger.info("API lifespan: initialize")
    yield
    logger.info("API lifespan: shutdown")
    # A queued call has no client left to answer, so it is dropped rather than run.
    api_dependencies.llm_assistant_executor.shutdown(wait=False, cancel_futures=True)


def create_api(api_dependencies: ApiDependencies) -> FastAPI:
    """Build the FastAPI app around already built dependencies, so tests inject their own."""
    app = FastAPI(
        title="LLM assistant server",
        openapi_url="/docs/openapi.json",
        docs_url="/docs/swagger",
        redoc_url="/docs/redoc",
        lifespan=partial(_api_lifespan, api_dependencies=api_dependencies),
    )
    set_api_dependencies(app, api_dependencies)

    # The frontend is served from another origin, so every origin may call the API.
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

    app.add_exception_handler(LLMAssistantTimeoutError, handle_llm_assistant_timeout_error)

    app.include_router(root_router)
    app.include_router(suggest_router)
    app.include_router(save_router)
    app.include_router(merge_router)
    return app
