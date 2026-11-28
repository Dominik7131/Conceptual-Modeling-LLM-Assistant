from utils.prompt_manager import PromptManager


class PromptManagerStub(PromptManager):
    """Returns one scripted prompt instead of reading the prompt files."""

    def __init__(self) -> None:
        self.prompt = "scripted prompt"

    def get_prompt(
        self,
        user_choice: str,
        field_name: str = "",
        is_domain_description: bool = True,
        summary_plain_text_style: str = "",
    ) -> str:
        return self.prompt
