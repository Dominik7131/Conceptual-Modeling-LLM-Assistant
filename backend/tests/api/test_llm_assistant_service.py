import asyncio

import pytest

from api.llm_assistant_service import LLMAssistantService, LLMAssistantTimeoutError
from definitions.utility import TextFilteringVariation, UserChoice
from tests.api.conftest import SHORT_TIMEOUT_SECONDS
from tests.api.llm_assistant_stub import LLMAssistantStub

_DOMAIN_DESCRIPTION = "Students study at a school."


async def _suggest_single_field(llm_assistant_service: LLMAssistantService) -> str:
    return await llm_assistant_service.suggest_single_field(
        user_choice=UserChoice.CLASSES,
        name="student",
        description="",
        original_text="",
        source_class="student",
        target_class="",
        domain_description=_DOMAIN_DESCRIPTION,
        field_name="description",
        text_filtering_variation=TextFilteringVariation.NONE,
    )


async def test_suggest_items_yields_the_items_in_order(
    llm_assistant_service: LLMAssistantService, llm_assistant: LLMAssistantStub
) -> None:
    llm_assistant.suggested_items = ['{"name": "student"}', '{"name": "school"}']

    items = [
        item
        async for item in llm_assistant_service.suggest_items(
            user_choice=UserChoice.CLASSES,
            domain_description=_DOMAIN_DESCRIPTION,
            text_filtering_variation=TextFilteringVariation.NONE,
            conceptual_model={},
            source_class="",
            target_class="",
        )
    ]

    assert items == ['{"name": "student"}\n', '{"name": "school"}\n']


async def test_suggest_single_field_answers_the_field(
    llm_assistant_service: LLMAssistantService, llm_assistant: LLMAssistantStub
) -> None:
    llm_assistant.single_field = '{"description": "A person who studies."}'

    single_field = await _suggest_single_field(llm_assistant_service)

    assert single_field == '{"description": "A person who studies."}'


@pytest.mark.parametrize("single_field_timeout_seconds", [SHORT_TIMEOUT_SECONDS], indirect=True)
async def test_suggest_single_field_past_the_timeout_raises(
    llm_assistant_service: LLMAssistantService, llm_assistant: LLMAssistantStub
) -> None:
    llm_assistant.single_field_released.clear()
    try:
        with pytest.raises(LLMAssistantTimeoutError, match="did not answer within"):
            await _suggest_single_field(llm_assistant_service)
    finally:
        llm_assistant.single_field_released.set()


async def test_calls_run_one_at_a_time(
    llm_assistant_service: LLMAssistantService, llm_assistant: LLMAssistantStub
) -> None:
    llm_assistant.single_field = '{"description": "A person who studies."}'
    llm_assistant.summary_plain_text = '{"summary": "Students study at a school."}'
    llm_assistant.single_field_released.clear()
    # The tasks start in this order, so the held single field takes the worker first.
    single_field_task = asyncio.create_task(_suggest_single_field(llm_assistant_service))
    summary_task = asyncio.create_task(
        llm_assistant_service.suggest_summary_plain_text({}, _DOMAIN_DESCRIPTION, "formal")
    )

    done, _ = await asyncio.wait({single_field_task, summary_task}, timeout=SHORT_TIMEOUT_SECONDS)
    assert done == set(), "the summary must wait behind the held single field"

    llm_assistant.single_field_released.set()
    assert await single_field_task == '{"description": "A person who studies."}'
    assert await summary_task == '{"summary": "Students study at a school."}'


@pytest.mark.parametrize("single_field_timeout_seconds", [SHORT_TIMEOUT_SECONDS], indirect=True)
async def test_a_timed_out_call_frees_the_worker(
    llm_assistant_service: LLMAssistantService, llm_assistant: LLMAssistantStub
) -> None:
    llm_assistant.summary_plain_text = '{"summary": "Students study at a school."}'
    llm_assistant.single_field_released.clear()
    try:
        with pytest.raises(LLMAssistantTimeoutError):
            await _suggest_single_field(llm_assistant_service)

        # The held single field is never released, so only its cancel event lets the summary run.
        summary = await llm_assistant_service.suggest_summary_plain_text({}, _DOMAIN_DESCRIPTION, "formal")
    finally:
        llm_assistant.single_field_released.set()

    assert summary == '{"summary": "Students study at a school."}'
