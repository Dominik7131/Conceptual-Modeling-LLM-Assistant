import json
import logging
import os
from collections.abc import Iterator
from typing import Any

import openai
from openai.types.chat import ChatCompletionMessageParam

from definitions.logging import LOG_DIRECTORY, LOG_FILE_PATH, LOGGER_NAME, LogLevel
from definitions.utility import CLASSES_BLACK_LIST, Field, TextFilteringVariation, UserChoice
from text_filtering.semantic_text_filterer import SemanticTextFilterer
from text_filtering.syntactic_text_filterer import SyntacticTextFilterer
from utils.json_log_formatter import JsonLogFormatter
from utils.llm_manager import LLMManager
from utils.original_text_finder import find_in_domain_description
from utils.prompt_manager import PromptManager
from utils.text_utility import prettify_messages

ITEMS_COUNT = 5
IS_SYSTEM_MSG = True


class LLMAssistant:
    def __init__(self, llm_backend_url: str, log_level: LogLevel) -> None:

        self._setup_logging(log_level)

        self.syntactic_text_filterer = SyntacticTextFilterer()
        self.semantic_text_filterer = SemanticTextFilterer()

        self.prompt_manager = PromptManager()
        self.output_generator = LLMManager(openai.OpenAI(base_url=llm_backend_url, api_key="sk-no-key-required"))

        self.messages: list[ChatCompletionMessageParam] = []
        self.suggested_classes: list[str] = []
        self.is_some_item_generated = False

    def _setup_logging(self, log_level: LogLevel) -> None:

        if not os.path.exists(LOG_DIRECTORY):
            os.makedirs(LOG_DIRECTORY)

        file_handler = logging.FileHandler(LOG_FILE_PATH, mode="w", encoding="utf-8")
        file_handler.setFormatter(JsonLogFormatter())
        logging.basicConfig(level=log_level, handlers=[file_handler])
        self.logger = logging.getLogger(LOGGER_NAME)

    def _append_default_messages(self, user_choice: str, is_domain_description: bool = False) -> None:

        if IS_SYSTEM_MSG:
            system_prompt = self.prompt_manager.create_system_prompt(user_choice, is_domain_description)
        else:
            system_prompt = ""

        self.messages.append({"role": "system", "content": system_prompt})

    def _get_text_filterer(self, text_filtering_variation: str) -> SyntacticTextFilterer | SemanticTextFilterer:

        if text_filtering_variation == TextFilteringVariation.SYNTACTIC:
            return self.syntactic_text_filterer

        if text_filtering_variation == TextFilteringVariation.SEMANTIC:
            return self.semantic_text_filterer

        raise ValueError(f"Received unexpected text filtering variation: {text_filtering_variation}")

    def get_relevant_texts(self, source_class: str, domain_description: str, filtering_variation: str) -> str:

        if filtering_variation == TextFilteringVariation.NONE or domain_description == "":
            return domain_description

        text_filterer = self._get_text_filterer(filtering_variation)
        relevant_texts = text_filterer.get(source_class, domain_description)

        result = ""
        for text in relevant_texts:
            result += f"{text}\n"

        relevant_texts = result.rstrip()  # Remove trailing new line

        return relevant_texts

    def _log_sending_prompt_message(self, messages: str) -> None:

        self.logger.info(f"Sending this prompt to llm:\n{messages}")

    def _empty_generator(self) -> Iterator[str]:

        yield from ()

    def _get_original_text_indexes(self, item: dict[str, Any], user_choice: str, domain_description: str) -> list[int]:

        original_text_indexes = []

        if Field.ORIGINAL_TEXT in item:
            original_text = item[Field.ORIGINAL_TEXT]
            original_text_indexes, _, _ = find_in_domain_description(
                original_text=original_text, user_choice=user_choice, domain_description=domain_description
            )

        else:
            self.logger.warn(f"Original text not in item: {item}")

        return original_text_indexes

    def process_item(
        self, item: dict[str, Any], user_choice: str, domain_description: str
    ) -> tuple[dict[str, Any] | str, bool]:

        suggestion_dictionary = json.loads(json.dumps(item))

        if user_choice == UserChoice.CLASSES:
            if suggestion_dictionary["name"] in self.suggested_classes:
                self.logger.info(f"Skipping duplicate class: {suggestion_dictionary['name']}")
                return item, True

            if suggestion_dictionary["name"] in CLASSES_BLACK_LIST:
                self.logger.info(f"Skipping black-listed class: {suggestion_dictionary['name']}")
                return item, True

            self.suggested_classes.append(suggestion_dictionary["name"])

            if Field.ORIGINAL_TEXT not in suggestion_dictionary:
                # Find occurencies of the class name in the domain description
                item[Field.ORIGINAL_TEXT] = suggestion_dictionary["name"]

        original_text_indexes = self._get_original_text_indexes(
            item=item, user_choice=user_choice, domain_description=domain_description
        )
        suggestion_dictionary[Field.ORIGINAL_TEXT_INDEXES] = original_text_indexes

        json_item = json.dumps(suggestion_dictionary)
        return json_item, False

    def _get_output(
        self,
        user_choice: str,
        source_class: str,
        target_class: str,
        is_domain_description: bool,
        domain_description: str,
        relevant_texts: str,
        items_count_to_suggest: int,
        conceptual_model: dict[str, object],
    ) -> Iterator[str]:

        max_attempts_count = 2

        # Some LLMs sometimes stop too early
        # When this happens try to generate the output again with a little bit different prompt
        # to force different output
        for attempt_number in range(max_attempts_count):
            prompt = self.prompt_manager.create_prompt(
                user_choice=user_choice,
                source_class=source_class,
                target_class=target_class,
                is_domain_description=is_domain_description,
                items_count_to_suggest=items_count_to_suggest,
                relevant_texts=relevant_texts,
            )

            if attempt_number > 0:
                self.logger.info(f"Attempt: {attempt_number}")
                prompt = self.prompt_manager.remove_last_n_lines_from_prompt(prompt, attempt_number)

            new_messages = self.messages.copy()
            new_messages.append({"role": "user", "content": prompt})

            messages_prettified = prettify_messages(new_messages)
            self._log_sending_prompt_message(messages_prettified)

            items_iterator = self.output_generator.generate_stream(
                messages=new_messages,
                user_choice=user_choice,
                source_class=source_class,
                target_class=target_class,
                conceptual_model=conceptual_model,
            )

            if user_choice == UserChoice.CLASSES:
                self.suggested_classes = []

            for item in items_iterator:
                self.is_some_item_generated = True
                json_item, is_continue = self.process_item(
                    item=item, user_choice=user_choice, domain_description=domain_description
                )

                if is_continue:
                    continue

                yield f"{json_item}\n"

            if self.is_some_item_generated:
                break

        self.logger.info("Returning empty generator")
        return self._empty_generator()

    def suggest_items(
        self,
        source_class: str,
        target_class: str,
        user_choice: str,
        domain_description: str,
        conceptual_model: dict[str, object] | None = None,
        text_filtering_variation: str = TextFilteringVariation.SYNTACTIC,
        items_count_to_suggest: int = 5,
    ) -> Iterator[str]:

        source_class = source_class.strip()
        target_class = target_class.strip()

        if conceptual_model is None:
            conceptual_model = {}

        is_domain_description = domain_description != ""

        self.messages = []
        self._append_default_messages(user_choice=user_choice, is_domain_description=is_domain_description)

        if user_choice != UserChoice.CLASSES:
            relevant_texts = self.get_relevant_texts(
                source_class=source_class,
                domain_description=domain_description,
                filtering_variation=text_filtering_variation,
            )
        else:
            relevant_texts = domain_description

        is_no_relevant_text = is_domain_description and not relevant_texts
        if is_no_relevant_text:
            self.logger.warn("No relevant texts found.")
            return self._empty_generator()

        self.is_some_item_generated = False

        return self._get_output(
            user_choice,
            source_class,
            target_class,
            is_domain_description,
            domain_description,
            relevant_texts,
            items_count_to_suggest,
            conceptual_model,
        )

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
        text_filtering_variation: str = TextFilteringVariation.SYNTACTIC,
    ) -> str:

        source_class = source_class.strip()
        target_class = target_class.strip()

        relevant_texts = self.get_relevant_texts(
            source_class=source_class,
            domain_description=domain_description,
            filtering_variation=text_filtering_variation,
        )

        is_domain_description = domain_description != ""

        prompt = self.prompt_manager.create_prompt(
            user_choice=user_choice,
            source_class=source_class,
            target_class=target_class,
            attribute_name=name,
            association_name=name,
            description=description,
            original_text=original_text,
            relevant_texts=relevant_texts,
            field_name=field_name,
            is_domain_description=is_domain_description,
        )

        self.messages = []
        new_messages = self.messages.copy()
        new_messages.append({"role": "user", "content": prompt})
        messages_prettified = prettify_messages(new_messages)

        self._log_sending_prompt_message(messages_prettified)

        items_iterator = self.output_generator.generate_stream(
            messages=new_messages, user_choice=user_choice, source_class=source_class, field_name=field_name
        )

        for item in items_iterator:
            # Convert `item` of type string into JSON and then into python dictionary
            item_object = json.loads(json.dumps(item))

            original_text_indexes = self._get_original_text_indexes(
                item=item, user_choice=user_choice, domain_description=domain_description
            )
            item_object[Field.ORIGINAL_TEXT_INDEXES] = original_text_indexes

            json_item = json.dumps(item_object)
            return json_item

        return ""

    def suggest_summary_plain_text(
        self, conceptual_model: dict[str, object], domain_description: str, style: str
    ) -> str:

        user_choice = UserChoice.SUMMARY_PLAIN_TEXT

        is_domain_description = domain_description != ""
        prompt = self.prompt_manager.create_prompt(
            user_choice=user_choice,
            conceptual_model=conceptual_model,
            relevant_texts=domain_description,
            is_domain_description=is_domain_description,
            summary_plain_text_style=style,
        )

        self.messages = []
        new_messages = self.messages.copy()
        new_messages.append({"role": "user", "content": prompt})
        messages_prettified = prettify_messages(new_messages)

        self._log_sending_prompt_message(messages_prettified)

        items_iterator = self.output_generator.generate_stream(
            messages=new_messages, user_choice=user_choice, source_class=""
        )

        for item in items_iterator:
            json_item = json.dumps(item)
            return json_item

        return ""

    def suggest_summary_descriptions(self, conceptual_model: dict[str, object], domain_description: str) -> str:

        user_choice = UserChoice.SUMMARY_DESCRIPTIONS

        is_domain_description = domain_description != ""
        prompt = self.prompt_manager.create_prompt(
            user_choice=user_choice,
            conceptual_model=conceptual_model,
            relevant_texts=domain_description,
            is_domain_description=is_domain_description,
        )

        self.messages = []
        new_messages = self.messages.copy()
        new_messages.append({"role": "user", "content": prompt})
        messages_prettified = prettify_messages(new_messages)

        self._log_sending_prompt_message(messages_prettified)

        items_iterator = self.output_generator.generate_stream(
            messages=new_messages, user_choice=user_choice, source_class=""
        )

        for item in items_iterator:
            json_item = json.dumps(item)
            return json_item

        return ""
