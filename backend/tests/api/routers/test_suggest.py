import pytest
from httpx import AsyncClient

from tests.api.conftest import SHORT_TIMEOUT_SECONDS
from tests.api.llm_assistant_stub import LLMAssistantStub

_DOMAIN_DESCRIPTION = "Students study at a school."


def _items_body(**overrides: object) -> dict[str, object]:
    body: dict[str, object] = {
        "userChoice": "classes",
        "domainDescription": _DOMAIN_DESCRIPTION,
        "textFilteringVariation": "none",
    }
    return body | overrides


def _single_field_body() -> dict[str, object]:
    return {
        "name": "student",
        "field": "description",
        "userChoice": "classes",
        "domainDescription": _DOMAIN_DESCRIPTION,
        "textFilteringVariation": "none",
    }


def _summary_body(summary_type: str) -> dict[str, object]:
    return {
        "summaryType": summary_type,
        "domainDescription": _DOMAIN_DESCRIPTION,
        "conceptualModel": {"classes": [{"name": "student"}]},
        "style": "formal",
    }


async def test_suggest_items_streams_one_json_line_per_item(api: AsyncClient, llm_assistant: LLMAssistantStub) -> None:
    llm_assistant.suggested_items = ['{"name": "student"}', '{"name": "school"}']

    response = await api.post("/suggest/items", json=_items_body(sourceClass="student", conceptualModel={}))

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/x-ndjson"
    assert response.text == '{"name": "student"}\n{"name": "school"}\n'


async def test_suggest_items_without_items_streams_an_empty_body(api: AsyncClient) -> None:
    response = await api.post("/suggest/items", json=_items_body())

    assert response.status_code == 200
    assert response.text == ""


async def test_suggest_items_with_unknown_text_filtering_variation_answers_422(api: AsyncClient) -> None:
    response = await api.post("/suggest/items", json=_items_body(textFilteringVariation="fuzzy"))

    assert response.status_code == 422


async def test_suggest_single_field_answers_the_field(api: AsyncClient, llm_assistant: LLMAssistantStub) -> None:
    llm_assistant.single_field = '{"description": "A person who studies."}'

    response = await api.post("/suggest/single_field", json=_single_field_body())

    assert response.status_code == 200
    assert response.json() == {"description": "A person who studies."}


async def test_suggest_single_field_without_field_answers_an_empty_body(api: AsyncClient) -> None:
    response = await api.post("/suggest/single_field", json=_single_field_body())

    assert response.status_code == 200
    assert response.text == ""


@pytest.mark.parametrize("single_field_timeout_seconds", [SHORT_TIMEOUT_SECONDS], indirect=True)
async def test_suggest_single_field_past_the_timeout_answers_504(
    api: AsyncClient, llm_assistant: LLMAssistantStub
) -> None:
    llm_assistant.single_field_released.clear()
    try:
        response = await api.post("/suggest/single_field", json=_single_field_body())
    finally:
        llm_assistant.single_field_released.set()

    assert response.status_code == 504


async def test_suggest_summary_plain_text_answers_the_summary(
    api: AsyncClient, llm_assistant: LLMAssistantStub
) -> None:
    llm_assistant.summary_plain_text = '{"summary": "Students study at a school."}'

    response = await api.post("/suggest/summary", json=_summary_body("summaryPlainText"))

    assert response.status_code == 200
    assert response.json() == {"summary": "Students study at a school."}


async def test_suggest_summary_descriptions_answers_the_summary(
    api: AsyncClient, llm_assistant: LLMAssistantStub
) -> None:
    llm_assistant.summary_descriptions = '{"classes": [{"name": "student", "description": "A person who studies."}]}'

    response = await api.post("/suggest/summary", json=_summary_body("summaryDescriptions"))

    assert response.status_code == 200
    assert response.json() == {"classes": [{"name": "student", "description": "A person who studies."}]}


async def test_suggest_summary_with_an_item_type_answers_400(api: AsyncClient) -> None:
    response = await api.post("/suggest/summary", json=_summary_body("classes"))

    assert response.status_code == 400
