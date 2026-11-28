import json
from pathlib import Path

from httpx import AsyncClient

from tests.api.prompt_manager_stub import PromptManagerStub

_DOMAIN_DESCRIPTION = "Students study at a school."


def _read_saved_suggestion(suggestion_storage_directory: Path) -> dict[str, object]:
    paths = list(suggestion_storage_directory.glob("*.json"))
    assert len(paths) == 1
    return json.loads(paths[0].read_text(encoding="utf-8"))


async def test_save_suggested_item_stores_the_item_with_the_prompt_and_the_filtered_text(
    api: AsyncClient, suggestion_storage_directory: Path, prompt_manager: PromptManagerStub
) -> None:
    item = {"name": "course", "source": "student", "originalTextIndexes": [0, 5]}
    body = {
        "item": item,
        "userChoice": "attributes",
        "domainDescription": _DOMAIN_DESCRIPTION,
        "textFilteringVariation": "syntactic",
        "isPositive": True,
    }

    response = await api.post("/save/suggested_item", json=body)

    assert response.status_code == 200
    assert _read_saved_suggestion(suggestion_storage_directory) == {
        "domain_description": _DOMAIN_DESCRIPTION,
        "item": item,
        "is_positive": True,
        "prompt": prompt_manager.prompt,
        "filtered_domain_description": _DOMAIN_DESCRIPTION,
    }


async def test_save_suggested_item_of_a_class_skips_the_filtered_text(
    api: AsyncClient, suggestion_storage_directory: Path
) -> None:
    body = {
        "item": {"name": "student"},
        "userChoice": "classes",
        "domainDescription": _DOMAIN_DESCRIPTION,
        "textFilteringVariation": "syntactic",
        "isPositive": False,
    }

    response = await api.post("/save/suggested_item", json=body)

    assert response.status_code == 200
    assert "filtered_domain_description" not in _read_saved_suggestion(suggestion_storage_directory)


async def test_save_suggested_single_field_of_a_name_stores_the_description_and_the_original_text(
    api: AsyncClient, suggestion_storage_directory: Path, prompt_manager: PromptManagerStub
) -> None:
    body = {
        "fieldName": "name",
        "fieldText": "student",
        "userChoice": "classes",
        "domainDescription": "",
        "textFilteringVariation": "none",
        "isPositive": True,
        "sourceClass": "student",
        "item": {"name": "pupil", "description": "A person who studies.", "originalText": "Students"},
    }

    response = await api.post("/save/suggested_single_field", json=body)

    assert response.status_code == 200
    assert _read_saved_suggestion(suggestion_storage_directory) == {
        "domain_description": "",
        "field_name": "name",
        "field_text": "student",
        "is_positive": True,
        "description": "A person who studies.",
        "originalText": "Students",
        "prompt": prompt_manager.prompt,
        "filtered_domain_description": "",
    }


async def test_save_suggested_single_field_without_item_stores_the_field(
    api: AsyncClient, suggestion_storage_directory: Path
) -> None:
    body = {
        "fieldName": "description",
        "fieldText": "A person who studies.",
        "userChoice": "classes",
        "domainDescription": _DOMAIN_DESCRIPTION,
        "textFilteringVariation": "none",
        "isPositive": False,
    }

    response = await api.post("/save/suggested_single_field", json=body)

    assert response.status_code == 200
    saved_suggestion = _read_saved_suggestion(suggestion_storage_directory)
    assert saved_suggestion["field_text"] == "A person who studies."
    assert "description" not in saved_suggestion


async def test_save_suggested_summary_stores_the_summary(
    api: AsyncClient, suggestion_storage_directory: Path, prompt_manager: PromptManagerStub
) -> None:
    conceptual_model = {"classes": [{"name": "student"}]}
    body = {
        "summaryType": "summaryPlainText",
        "summary": {"summary": "Students study at a school."},
        "domainDescription": _DOMAIN_DESCRIPTION,
        "conceptualModel": conceptual_model,
        "isPositive": True,
        "style": "formal",
    }

    response = await api.post("/save/suggested_summary", json=body)

    assert response.status_code == 200
    assert _read_saved_suggestion(suggestion_storage_directory) == {
        "domain_description": _DOMAIN_DESCRIPTION,
        "summary": {"summary": "Students study at a school."},
        "style": "formal",
        "is_positive": True,
        "conceptual_model": conceptual_model,
        "prompt": prompt_manager.prompt,
    }
