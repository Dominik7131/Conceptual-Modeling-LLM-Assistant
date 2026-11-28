import threading
from collections.abc import Generator

from definitions.utility import TextFilteringVariation
from utils.llm_assistant import LLMAssistant


class LLMAssistantStub(LLMAssistant):
    """Answers scripted suggestions without loading the text filtering models or calling an LLM.

    A test sets the scripted answers after construction. It clears `single_field_released` to hold
    `suggest_single_field` on the worker thread, and sets it again to let the call finish. A held call
    also finishes, with an empty answer, when its cancel event is set.
    """

    def __init__(self) -> None:
        # The real constructor loads the models, so it is skipped on purpose.
        self.suggested_items: list[str] = []
        self.single_field = ""
        self.summary_plain_text = ""
        self.summary_descriptions = ""
        self.single_field_released = threading.Event()
        self.single_field_released.set()
        self.cancel_event = threading.Event()

    def set_cancel_event(self, cancel_event: threading.Event) -> None:
        self.cancel_event = cancel_event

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
        while not self.single_field_released.wait(timeout=0.01):
            if self.cancel_event.is_set():
                return ""
        return self.single_field

    def suggest_summary_plain_text(
        self, conceptual_model: dict[str, object], domain_description: str, style: str
    ) -> str:
        return self.summary_plain_text

    def suggest_summary_descriptions(self, conceptual_model: dict[str, object], domain_description: str) -> str:
        return self.summary_descriptions
