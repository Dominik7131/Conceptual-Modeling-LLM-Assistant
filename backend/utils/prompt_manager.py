import json
import os

from definitions.prompt_symbols import PromptSymbols
from definitions.prompt_techniques import SELECTED_PROMPT_TECHNIQUES
from utils.replacer import replace

PROMPT_DIRECTORY = os.path.join("..", "prompts")
SYSTEM_PROMPT_DIRECTORY = os.path.join(PROMPT_DIRECTORY, "system")


class PromptManager:
    def __init__(self) -> None:
        pass

    def create_system_prompt(self, user_choice: str, is_domain_description: bool) -> str:

        prompt_file_name = f"{user_choice}"

        if is_domain_description:
            prompt_file_name += "-dd"
        prompt_file_name += ".txt"

        prompt_file_path = os.path.join(SYSTEM_PROMPT_DIRECTORY, prompt_file_name)

        with open(prompt_file_path, encoding="utf-8") as file:
            system_prompt = file.read()

        return system_prompt

    def create_prompt(
        self,
        user_choice: str,
        source_class: str = "",
        target_class: str = "",
        relevant_texts: str = "",
        is_domain_description: bool = True,
        items_count_to_suggest: int = 5,
        conceptual_model: dict[str, object] | None = None,
        field_name: str = "",
        attribute_name: str = "",
        association_name: str = "",
        description: str = "",
        original_text: str = "",
        summary_plain_text_style: str = "",
    ) -> str:

        original_prompt = self.get_prompt(
            user_choice=user_choice,
            field_name=field_name,
            is_domain_description=is_domain_description,
            summary_plain_text_style=summary_plain_text_style,
        )

        if conceptual_model is None:
            conceptual_model = {}

        replacements: dict[str, str] = {
            PromptSymbols.SOURCE_CLASS: source_class,
            PromptSymbols.TARGET_CLASS: target_class,
            PromptSymbols.DOMAIN_DESCRIPTION: relevant_texts,
            PromptSymbols.ITEMS_COUNT_TO_SUGGEST: str(items_count_to_suggest),
            PromptSymbols.CONCEPTUAL_MODEL: json.dumps(conceptual_model),
            PromptSymbols.ATTRIBUTE_NAME: attribute_name,
            PromptSymbols.ASSOCIATION_NAME: association_name,
            PromptSymbols.DESCRIPTION: description,
            PromptSymbols.ORIGINAL_TEXT: original_text,
            PromptSymbols.SUMMARY_STYLE: summary_plain_text_style,
        }

        # Substitute all the special symbols in the given prompt
        prompt = replace(original_prompt, replacements)

        return prompt

    def get_prompt(
        self,
        user_choice: str,
        field_name: str = "",
        is_domain_description: bool = True,
        summary_plain_text_style: str = "",
    ) -> str:

        is_generate_domain_elements = field_name == "" and user_choice in SELECTED_PROMPT_TECHNIQUES
        if is_generate_domain_elements and is_domain_description:
            prompt_file_name = SELECTED_PROMPT_TECHNIQUES[user_choice]
        else:
            prompt_file_name = "baseline"

        if field_name != "":
            prompt_file_name += f"-{field_name}"

        if is_domain_description:
            prompt_file_name += "-dd"

        if summary_plain_text_style != "":
            prompt_file_name += "-style"

        prompt_file_name += ".txt"

        if prompt_file_name[0] == "-":
            prompt_file_name = prompt_file_name[1:]

        prompt_file_path = os.path.join(PROMPT_DIRECTORY, user_choice, prompt_file_name)

        with open(prompt_file_path, encoding="utf-8") as file:
            prompt = file.read()

        return prompt

    def remove_last_n_lines_from_prompt(self, prompt: str, lines_to_remove: int) -> str:

        for i in range(lines_to_remove):
            last_new_line_index = prompt.rfind("\n")

            if last_new_line_index == -1:
                return prompt

            if i + 1 == lines_to_remove:
                return prompt[:last_new_line_index]

            prompt = prompt[:last_new_line_index]

        return prompt
