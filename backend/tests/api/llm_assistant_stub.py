import threading
from collections.abc import Generator

from definitions.utility import TextFilteringVariation
from utils.llm_assistant import LLMAssistant


class LLMAssistantStub(LLMAssistant):
    """Answers scripted suggestions without loading the text filtering models or calling an LLM.

    A test sets the scripted answers after construction. It clears `single_field_released` to hold
    `suggest_single_field` on the worker thread, and sets it again to let the call finish.
    `single_field_started` is set once the call is on the worker thread, and `finished_calls` lists
    the single field and summary calls in the order they finished.
    """

    def __init__(self) -> None:
        # The real constructor loads the models, so it is skipped on purpose.
        self.suggested_items: list[str] = []
        self.single_field = ""
        self.summary_plain_text = ""
        self.summary_descriptions = ""
        self.single_field_released = threading.Event()
        self.single_field_released.set()
        self.single_field_started = threading.Event()
        self.finished_calls: list[str] = []

    def get_relevant_texts(self, source_class: str, domain_description: str, filtering_variation: str) -> str:
        return domain_description

    def suggest_items(
        self,
        source_class: str,
        target_class: str,
        user_choice: str,
        domain_description: str,
        conceptual_model: dict[str, object] | None = None,
        text_filtering_variation: str = TextFilteringVariation.SYNTACTIC.value,
        items_count_to_suggest: int = 5,
    ) -> Generator[str]:
        for item in self.suggested_items:
            yield f"{item}\n"

    def suggest_single_field(
        self,
        user_choice: str,
        name: str,
        description: str,
        original_text: str,
        source_class: str,
        target_class: str,
        domain_description: str,
        field_name: str,
        text_filtering_variation: str = TextFilteringVariation.SYNTACTIC.value,
    ) -> str:
        self.single_field_started.set()
        self.single_field_released.wait()
        self.finished_calls.append("suggest_single_field")
        return self.single_field

    def suggest_summary_plain_text(
        self, conceptual_model: dict[str, object], domain_description: str, style: str
    ) -> str:
        self.finished_calls.append("suggest_summary_plain_text")
        return self.summary_plain_text

    def suggest_summary_descriptions(self, conceptual_model: dict[str, object], domain_description: str) -> str:
        self.finished_calls.append("suggest_summary_descriptions")
        return self.summary_descriptions
