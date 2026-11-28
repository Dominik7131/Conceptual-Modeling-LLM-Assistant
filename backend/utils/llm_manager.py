import logging
from collections.abc import Iterator
from typing import Any

import openai
from openai.types.chat import ChatCompletionMessageParam
from pydantic import ValidationError

from definitions.logging import LOGGER_NAME, LOGGING_LEVEL
from definitions.utility import Field, UserChoice
from utils.suggested_item import (
    SuggestedAssociation,
    SuggestedAttribute,
    SuggestedItem,
    SuggestedObject,
    SuggestedSingleField,
    SuggestedSummaryPlainText,
)

PORT = 8080
LLM_BACKEND_URL = f"http://localhost:{PORT}/v1"

TEMPERATURE = 0
MODEL_ID = ""

# A user choice that is missing here suggests items with a name only.
ITEM_MODELS: dict[str, type[SuggestedObject]] = {
    UserChoice.ATTRIBUTES: SuggestedAttribute,
    UserChoice.ASSOCIATIONS_ONE_KNOWN_CLASS: SuggestedAssociation,
    UserChoice.SUMMARY_PLAIN_TEXT: SuggestedSummaryPlainText,
    UserChoice.SUMMARY_DESCRIPTIONS: SuggestedObject,
}


class LLMManager:
    def __init__(self) -> None:

        self.client = openai.OpenAI(base_url=LLM_BACKEND_URL, api_key="sk-no-key-required")
        self.logger = logging.getLogger(LOGGER_NAME)
        self.logger.setLevel(LOGGING_LEVEL)

        self.item = ""
        self.new_lines_in_a_row = 0
        self.last_char = ""
        self.opened_curly_brackets_count = 0
        self.parsed_message = ""
        self.is_disable_json_nesting = True

        self.user_choice = ""
        self.messages: list[ChatCompletionMessageParam] = []
        self.source_class = ""
        self.target_class = ""
        self.field_name = ""
        self.conceptual_model: dict[str, Any] = {}

    def _reset(
        self,
        messages: list[ChatCompletionMessageParam],
        user_choice: str = "",
        source_class: str = "",
        target_class: str = "",
        field_name: str = "",
        conceptual_model: dict[str, Any] | None = None,
    ) -> None:

        self.user_choice = user_choice
        self.source_class = source_class.lower()
        self.messages = messages
        self.target_class = target_class.lower()
        self.field_name = field_name

        if conceptual_model is None:
            conceptual_model = {}

        self.conceptual_model = conceptual_model

        self.item = ""
        self.new_lines_in_a_row = 0
        self.last_char = ""
        self.opened_curly_brackets_count = 0
        self.parsed_message = ""

    def _log_full_message(self) -> None:

        self.logger.info(f"\nFull message: {self.parsed_message}")

    def _log_remove_item(self, completed_item: dict[str, Any]) -> None:

        self.logger.info(f"Removing: {completed_item}")

    def process_character(self, char: str) -> bool:

        if char == "{":
            if self.opened_curly_brackets_count == 1 and self.is_disable_json_nesting:
                self.item = ""
            else:
                self.opened_curly_brackets_count += 1

        if char == "\n" and self.last_char == "\n":
            self.new_lines_in_a_row += 1
        else:
            self.new_lines_in_a_row = 0

        # Return when LLM gets stuck in printing only new lines
        if self.new_lines_in_a_row > 3:
            self.logger.warning("Too many new lines")
            self._log_full_message()
            return True

        if self.opened_curly_brackets_count > 0:
            self.item += char

        if char == "}":
            self.opened_curly_brackets_count -= 1

        return False

    def generate_stream(
        self,
        messages: list[ChatCompletionMessageParam],
        user_choice: str,
        source_class: str,
        target_class: str = "",
        field_name: str = "",
        conceptual_model: dict[str, Any] | None = None,
    ) -> Iterator[dict[str, Any]]:
        """Sends given messages to LLM and returns generator object containing all successfully parsed objects.

        :param messages: messages to send to the LLM.
        :param user_choice: what type of items should LLM generate.
        :param source_class: name of the source class.
        :param target_class: name of the target class.
        :param field_name: name of the field to generate.
        :param conceptual_model: user's conceptual model.
        """
        self._reset(messages, user_choice, source_class, target_class, field_name, conceptual_model)

        output = self.client.chat.completions.create(
            messages=self.messages, model=MODEL_ID, stream=True, temperature=TEMPERATURE
        )

        # E.g.: "classNames": {[{ "name": "customer"}, {...}]}
        # To parse only the inner item {"name": "customer"}, we need to reset parsing when we encounter the "{" symbol
        self.is_disable_json_nesting = self.user_choice != UserChoice.SUMMARY_DESCRIPTIONS

        for text in output:
            if text.choices[0].delta.content is None:
                continue

            text = text.choices[0].delta.content
            self.parsed_message += text

            for char in text:
                is_return = self.process_character(char)

                if is_return:
                    return

                is_item_detected = self.opened_curly_brackets_count == 0 and self.item != ""
                if is_item_detected:
                    parsed_item_iterator = self._parse_item_streamed_output()

                    for completed_item, is_item_ok in parsed_item_iterator:
                        if is_item_ok:
                            yield completed_item
                        else:
                            self._log_remove_item(completed_item)

                    self.item = ""

                self.last_char = char

        # If the JSON object is not properly finished then insert the needed amount of closed curly brackets
        if self.opened_curly_brackets_count > 0:
            self.logger.info(f"JSON object is not properly finished: {self.item}")
            self.item += "}" * self.opened_curly_brackets_count

            parsed_item_iterator = self._parse_item_streamed_output()

            for completed_item, is_item_ok in parsed_item_iterator:
                if is_item_ok:
                    yield completed_item
                else:
                    self._log_remove_item(completed_item)

        self._log_full_message()
        return

    def _parse_classes(self, item: dict[str, Any]) -> tuple[dict[str, Any], bool]:

        if self._does_class_already_exist(item):
            return item, False

        return item, True

    def _parse_attribute(self, item: dict[str, Any]) -> tuple[dict[str, Any], bool]:

        if self._does_attribute_already_exist(item):
            return item, False

        return item, True

    def _parse_associations1(self, completed_item: dict[str, Any]) -> tuple[dict[str, Any], bool]:

        # Replace "s" for "z" to solve differences between British and American English
        # E.g.:
        # - input: motoriSed vehicle with S
        # - LLM output: motoriZed vehicle with Z
        source_class_generated = completed_item[Field.SOURCE_CLASS].lower().replace("s", "z")
        target_class_generated = completed_item[Field.TARGET_CLASS].lower().replace("s", "z")

        source_class_replaced = self.source_class.replace("s", "z")
        target_class_replaced = self.source_class.replace("s", "z")

        is_source_or_target_included = (
            source_class_replaced == source_class_generated or target_class_replaced == target_class_generated
        )
        is_none = (source_class_generated == "none") or (target_class_generated == "none")

        if not is_source_or_target_included or is_none:
            if not is_source_or_target_included:
                self.logger.info(
                    f"{self.source_class} != {source_class_generated}"
                    f" and {self.target_class} != {target_class_generated}"
                )

            self.logger.info(f"Inputed class is not source or target class: {completed_item}")
            return completed_item, False

        if self._does_association_already_exist(completed_item):
            return completed_item, False

        return completed_item, True

    def _parse_associations2(self, completed_item: dict[str, Any]) -> tuple[dict[str, Any], bool]:

        if self._does_association_already_exist(completed_item):
            return completed_item, False

        is_item_ok = True

        if Field.SOURCE_CLASS in completed_item and Field.TARGET_CLASS in completed_item:
            source_class_generated = completed_item["source"].lower().replace("s", "z")
            target_class_generated = completed_item["target"].lower().replace("s", "z")

            source_class = self.source_class.lower().replace("s", "z")
            target_class = self.target_class.lower().replace("s", "z")

            is_match = (source_class == source_class_generated and target_class == target_class_generated) or (
                target_class == source_class_generated and source_class == target_class_generated
            )
            is_none = (source_class_generated == "none") or (target_class_generated == "none")

            if not is_match:
                self.logger.info(
                    f"Not matched:\n"
                    f"- given classes: {source_class}, {target_class}\n"
                    f"- generated classes: {source_class_generated}, {target_class_generated}\n"
                )

            if not is_match or is_none:
                completed_item[Field.NAME] = (
                    f"Deleted: Inputed classes are not contained in source and target classes: {completed_item['name']}"
                )
                is_item_ok = False

        return completed_item, is_item_ok

    def _does_class_already_exist(self, completed_item: dict[str, Any]) -> bool:

        if UserChoice.CLASSES not in self.conceptual_model:
            return False

        classes = self.conceptual_model[UserChoice.CLASSES]

        for clss in classes:
            is_class_present = completed_item[Field.NAME] == clss["title"].lower()
            if is_class_present:
                self.logger.info(f"Class is already present: {completed_item}")
                return True

        return False

    def _does_attribute_already_exist(self, completed_item: dict[str, Any]) -> bool:

        if UserChoice.ATTRIBUTES not in self.conceptual_model:
            return False

        attributes = self.conceptual_model[UserChoice.ATTRIBUTES]

        for attribute in attributes:
            is_name_same = completed_item[Field.NAME] == attribute["iri"].replace("-", " ")
            is_source_class_same = self.source_class == attribute["domain"].replace("-", " ")

            is_attribute_present = is_name_same and is_source_class_same
            if is_attribute_present:
                self.logger.info(f"Attribute is already present: {completed_item}")
                return True

        return False

    def _does_association_already_exist(self, completed_item: dict[str, Any]) -> bool:

        associations_string = "relationships"
        if associations_string not in self.conceptual_model:
            return False

        associations = self.conceptual_model[associations_string]

        for association in associations:
            is_name_same = completed_item[Field.NAME] == association[Field.IRI].replace("-", " ")
            domain_association = association[Field.DOMAIN].replace("-", " ")
            range_association = association[Field.RANGE].replace("-", " ")

            is_source_class_same = self.source_class == domain_association
            is_target_class_same = self.target_class == range_association

            is_target_class_not_specified = self.target_class == ""
            if is_target_class_not_specified:
                is_source_class_same = is_source_class_same or self.source_class == range_association
                is_target_class_same = True

            is_association_present = is_name_same and is_source_class_same and is_target_class_same
            if is_association_present:
                self.logger.info(f"Association is already present: {completed_item}")
                return True

        return False

    def _log_debug_info(self, completed_item: dict[str, Any]) -> None:

        self.logger.debug(f"Completed item: {completed_item['name']}")

        for key in completed_item:
            if key == Field.NAME:
                continue

            self.logger.debug(f"- {key}: {completed_item[key]}")

        self.logger.debug("\n")

    def _parse_item_streamed_output(self) -> Iterator[tuple[dict[str, Any], bool]]:
        """Yields a tuple containing parsed item and True if parsing of this item was successful otherwise False."""
        # Replace invalid JSON characters
        self.item = self.item.replace("\\_", " ")
        self.item = self.item.replace("\n", " ")

        is_single_field_item = self.field_name != ""
        if is_single_field_item:
            item_model = SuggestedSingleField
        else:
            item_model = ITEM_MODELS.get(self.user_choice, SuggestedItem)

        try:
            completed_item: dict[str, Any] = item_model.model_validate_json(self.item).to_item()

        except ValidationError as error:
            self.logger.error(f"Invalid item: {self.item}\n{error}\n")
            completed_item = {Field.NAME: f"Error: {self.item}"}
            yield completed_item, False
            return

        if is_single_field_item:
            is_item_ok = self.field_name in completed_item
            if not is_item_ok:
                self.logger.error(f"No {self.field_name} in the item")

            yield completed_item, is_item_ok
            return

        if self.user_choice in (UserChoice.SUMMARY_PLAIN_TEXT, UserChoice.SUMMARY_DESCRIPTIONS):
            yield completed_item, True
            return

        is_item_ok = True

        if self.user_choice == UserChoice.CLASSES:
            completed_item, is_item_ok = self._parse_classes(completed_item)

        if self.user_choice == UserChoice.ATTRIBUTES:
            completed_item, is_item_ok = self._parse_attribute(completed_item)

        elif self.user_choice == UserChoice.ASSOCIATIONS_ONE_KNOWN_CLASS:
            completed_item, is_item_ok = self._parse_associations1(completed_item)

        elif self.user_choice == UserChoice.ASSOCIATIONS_TWO_KNOWN_CLASSES:
            completed_item, is_item_ok = self._parse_associations2(completed_item)

        self._log_debug_info(completed_item)

        yield completed_item, is_item_ok
