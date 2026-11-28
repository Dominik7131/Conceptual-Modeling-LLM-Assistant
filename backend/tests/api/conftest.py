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
from utils.suggestion_storage import SuggestionStorage

# No test waits this long: a held call is released by the test, never by the clock.
LONG_TIMEOUT_SECONDS = 5.0
# The timeout test shortens the single field timeout to this. The only thing that has to happen
# inside it is the timer firing.
SHORT_TIMEOUT_SECONDS = 0.05


@pytest.fixture
def llm_assistant() -> LLMAssistantStub:
    return LLMAssistantStub()


@pytest.fixture
def llm_assistant_executor() -> Iterator[ThreadPoolExecutor]:
    executor = ThreadPoolExecutor(max_workers=1)
    yield executor
    executor.shutdown(wait=False, cancel_futures=True)


@pytest.fixture
def single_field_timeout_seconds(request: pytest.FixtureRequest) -> float:
    """How long a single field suggestion may run. A test overrides it with `parametrize(..., indirect=True)`."""
    return getattr(request, "param", LONG_TIMEOUT_SECONDS)


@pytest.fixture
def llm_assistant_service(
    llm_assistant: LLMAssistantStub,
    llm_assistant_executor: ThreadPoolExecutor,
    single_field_timeout_seconds: float,
) -> LLMAssistantService:
    return LLMAssistantService(
        llm_assistant,
        llm_assistant_executor,
        single_field_timeout_seconds=single_field_timeout_seconds,
        summary_timeout_seconds=LONG_TIMEOUT_SECONDS,
    )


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
