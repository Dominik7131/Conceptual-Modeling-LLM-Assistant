from collections.abc import AsyncIterator, Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from api.app import create_api
from api.dependencies import ApiDependencies
from api.llm_assistant_service import LLMAssistantService
from tests.api.llm_assistant_stub import LLMAssistantStub
from tests.api.prompt_manager_stub import PromptManagerStub
from utils.sleeper import Sleeper
from utils.suggestion_storage import SuggestionStorage


@pytest.fixture
def llm_assistant() -> LLMAssistantStub:
    return LLMAssistantStub()


@pytest.fixture
def llm_assistant_executor() -> Iterator[ThreadPoolExecutor]:
    executor = ThreadPoolExecutor(max_workers=1)
    yield executor
    executor.shutdown(wait=False, cancel_futures=True)


@pytest.fixture
def sleeper(request: pytest.FixtureRequest) -> Sleeper:
    """The sleeper that times the LLM assistant calls.

    A timeout test overrides it with `parametrize("sleeper", [NoopSleeper()], indirect=True)`, so the timeout
    fires at once. The other tests keep the real sleeper, so a call that answers never times out.
    """
    return getattr(request, "param", Sleeper())


@pytest.fixture
def llm_assistant_service(
    llm_assistant: LLMAssistantStub,
    llm_assistant_executor: ThreadPoolExecutor,
    sleeper: Sleeper,
) -> LLMAssistantService:
    return LLMAssistantService(llm_assistant, llm_assistant_executor, sleeper)


@pytest.fixture
def prompt_manager() -> PromptManagerStub:
    return PromptManagerStub()


@pytest.fixture
def suggestion_storage_directory(tmp_path: Path) -> Path:
    return tmp_path / "storage"


@pytest.fixture
def suggestion_storage(suggestion_storage_directory: Path) -> SuggestionStorage:
    return SuggestionStorage(suggestion_storage_directory)


@pytest.fixture
def api_dependencies(
    llm_assistant_executor: ThreadPoolExecutor,
    llm_assistant_service: LLMAssistantService,
    prompt_manager: PromptManagerStub,
    suggestion_storage: SuggestionStorage,
) -> ApiDependencies:
    return ApiDependencies(
        llm_assistant_executor=llm_assistant_executor,
        llm_assistant_service=llm_assistant_service,
        prompt_manager=prompt_manager,
        suggestion_storage=suggestion_storage,
    )


@pytest.fixture
async def api(api_dependencies: ApiDependencies) -> AsyncIterator[AsyncClient]:
    """A client bound to an app that runs its lifespan."""
    app = create_api(api_dependencies)
    async with LifespanManager(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://llm-assistant-tests") as client:
            yield client
