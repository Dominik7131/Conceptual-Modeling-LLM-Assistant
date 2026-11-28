from dataclasses import dataclass
from types import SimpleNamespace

import pytest
from pytest_cases import parametrize_with_cases

from definitions.utility import UserChoice
from utils.llm_manager import LLMManager


@dataclass(frozen=True)
class GenerateStreamCase:
    user_choice: UserChoice
    llm_output: str
    expected_items: list[dict[str, object]]
    source_class: str = ""
    field_name: str = ""


class GenerateStreamCases:
    def case_class_name_is_converted_and_other_fields_are_kept(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.CLASSES,
            llm_output='{"name": "CourseEnrollment", "originalText": "enrolls in a course"}',
            expected_items=[{"name": "course enrollment", "originalText": "enrolls in a course"}],
        )

    def case_text_around_the_items_is_skipped(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.CLASSES,
            llm_output='Classes:\n{"name": "student"}\n{"name": "course"}\nDone.',
            expected_items=[{"name": "student"}, {"name": "course"}],
        )

    def case_item_without_name_is_removed(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.CLASSES,
            llm_output='{"originalText": "a student"} {"name": "course"}',
            expected_items=[{"name": "course"}],
        )

    def case_item_with_empty_name_is_removed(self) -> GenerateStreamCase:
        return GenerateStreamCase(user_choice=UserChoice.CLASSES, llm_output='{"name": ""}', expected_items=[])

    def case_item_named_none_is_removed(self) -> GenerateStreamCase:
        return GenerateStreamCase(user_choice=UserChoice.CLASSES, llm_output='{"name": "none"}', expected_items=[])

    def case_item_with_non_text_name_is_removed(self) -> GenerateStreamCase:
        return GenerateStreamCase(user_choice=UserChoice.CLASSES, llm_output='{"name": 5}', expected_items=[])

    def case_invalid_json_is_removed(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.CLASSES,
            llm_output='{"name": } {"name": "course"}',
            expected_items=[{"name": "course"}],
        )

    def case_attribute_keeps_a_known_data_type(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.ATTRIBUTES,
            source_class="student",
            llm_output='{"name": "age", "dataType": "number"}',
            expected_items=[{"name": "age", "dataType": "number"}],
        )

    def case_attribute_with_unknown_data_type_gets_string(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.ATTRIBUTES,
            source_class="student",
            llm_output='{"name": "age", "dataType": "integer"}',
            expected_items=[{"name": "age", "dataType": "string"}],
        )

    def case_attribute_without_data_type_stays_without_it(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.ATTRIBUTES,
            source_class="student",
            llm_output='{"name": "age"}',
            expected_items=[{"name": "age"}],
        )

    def case_association_class_names_are_converted(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.ASSOCIATIONS_ONE_KNOWN_CLASS,
            source_class="exchange student",
            llm_output='{"name": "enrollsIn", "source": "ExchangeStudent", "target": "Course"}',
            expected_items=[{"name": "enrolls in", "source": "exchange student", "target": "course"}],
        )

    def case_association_without_target_is_removed(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.ASSOCIATIONS_ONE_KNOWN_CLASS,
            source_class="student",
            llm_output='{"name": "enrolls in", "source": "student"}',
            expected_items=[],
        )

    def case_association_with_empty_source_is_removed(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.ASSOCIATIONS_ONE_KNOWN_CLASS,
            source_class="student",
            llm_output='{"name": "enrolls in", "source": "", "target": "course"}',
            expected_items=[],
        )

    def case_single_field_name_is_converted(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.CLASSES,
            field_name="name",
            llm_output='{"name": "CourseEnrollment"}',
            expected_items=[{"name": "course enrollment"}],
        )

    def case_single_field_with_unknown_data_type_gets_string(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.ATTRIBUTES,
            field_name="dataType",
            llm_output='{"dataType": "integer"}',
            expected_items=[{"dataType": "string"}],
        )

    def case_single_field_without_the_field_is_removed(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.CLASSES,
            field_name="description",
            llm_output='{"name": "student"}',
            expected_items=[],
        )

    def case_summary_plain_text(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.SUMMARY_PLAIN_TEXT,
            llm_output='{"summary": "Students study at a school."}',
            expected_items=[{"summary": "Students study at a school."}],
        )

    def case_summary_plain_text_without_summary_is_removed(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.SUMMARY_PLAIN_TEXT,
            llm_output='{"text": "Students study at a school."}',
            expected_items=[],
        )

    def case_summary_descriptions_keep_the_nested_objects(self) -> GenerateStreamCase:
        return GenerateStreamCase(
            user_choice=UserChoice.SUMMARY_DESCRIPTIONS,
            llm_output='{"classes": [{"name": "student", "description": "A person who studies."}]}',
            expected_items=[{"classes": [{"name": "student", "description": "A person who studies."}]}],
        )


def _stream(llm_output: str) -> list[SimpleNamespace]:
    """Split the LLM output into chunks the way the streaming chat completion delivers it."""
    chunk_length = 7
    texts = [llm_output[start : start + chunk_length] for start in range(0, len(llm_output), chunk_length)]
    return [SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=text))]) for text in texts]


@parametrize_with_cases("case", cases=GenerateStreamCases)
def test_generate_stream(case: GenerateStreamCase, monkeypatch: pytest.MonkeyPatch) -> None:
    llm_manager = LLMManager("http://localhost:8080/v1")
    completions = SimpleNamespace(create=lambda **_: _stream(case.llm_output))
    monkeypatch.setattr(llm_manager, "client", SimpleNamespace(chat=SimpleNamespace(completions=completions)))

    items = llm_manager.generate_stream(
        messages=[], user_choice=case.user_choice, source_class=case.source_class, field_name=case.field_name
    )

    assert list(items) == case.expected_items
