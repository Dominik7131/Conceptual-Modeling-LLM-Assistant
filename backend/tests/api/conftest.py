from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor

import pytest

from api.llm_assistant_service import LLMAssistantService
from tests.api.llm_assistant_stub import LLMAssistantStub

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
