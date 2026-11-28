import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import uvicorn
from fastapi import FastAPI

from api.app import create_api
from api.dependencies import ApiDependencies
from api.llm_assistant_service import LLMAssistantService
from utils.llm_assistant import LLMAssistant
from utils.prompt_manager import PromptManager
from utils.sleeper import Sleeper
from utils.suggestion_storage import SuggestionStorage

STORAGE_DIRECTORY = Path("storage")
DEFAULT_PORT = 5000


def build_api_dependencies() -> ApiDependencies:
    """Load the text filtering models and the LLM client before the server takes requests."""
    # One worker thread: the assistant must not run two calls at once, see LLMAssistantService.
    llm_assistant_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="llm-assistant")
    return ApiDependencies(
        llm_assistant_executor=llm_assistant_executor,
        llm_assistant_service=LLMAssistantService(LLMAssistant(), llm_assistant_executor, Sleeper()),
        prompt_manager=PromptManager(),
        suggestion_storage=SuggestionStorage(STORAGE_DIRECTORY),
    )


def create_app() -> FastAPI:
    api_dependencies = build_api_dependencies()
    return create_api(api_dependencies)


def main() -> None:
    parser = argparse.ArgumentParser(description="Start LLM assistant server")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Port to run the server on")
    args = parser.parse_args()

    app = create_app()

    # Listen on every interface so the frontend can reach the server from another machine.
    uvicorn.run(app, host="0.0.0.0", port=args.port)  # noqa: S104


if __name__ == "__main__":
    main()
