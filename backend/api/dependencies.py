from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from fastapi import FastAPI, Request

from api.llm_assistant_service import LLMAssistantService
from utils.prompt_manager import PromptManager
from utils.suggestion_storage import SuggestionStorage


@dataclass
class ApiDependencies:
    llm_assistant_executor: ThreadPoolExecutor
    llm_assistant_service: LLMAssistantService
    prompt_manager: PromptManager
    suggestion_storage: SuggestionStorage


def set_api_dependencies(app: FastAPI, api_dependencies: ApiDependencies) -> None:
    """Set API dependencies to the app's state."""
    app.state.api_dependencies = api_dependencies


def get_api_dependencies(request: Request) -> ApiDependencies:
    """Get API dependencies from the request."""
    api_dependencies = request.app.state.api_dependencies
    if not isinstance(api_dependencies, ApiDependencies):
        raise TypeError(f"Unexpected API dependencies: {type(api_dependencies)}")
    return api_dependencies
