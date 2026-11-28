from enum import StrEnum

from definitions.utility import UserChoice


class PromptTechniques(StrEnum):
    BASELINE = "baseline"
    COT = "cot"
    N_SHOT = "n-shot"
    N_SHOT_COT = "n-shot-cot"


# The undefined cases use the baseline variation by default
SELECTED_PROMPT_TECHNIQUES: dict[str, PromptTechniques] = {
    UserChoice.CLASSES: PromptTechniques.N_SHOT,
    UserChoice.ATTRIBUTES: PromptTechniques.N_SHOT_COT,
    UserChoice.ASSOCIATIONS_ONE_KNOWN_CLASS: PromptTechniques.N_SHOT_COT,
    UserChoice.ASSOCIATIONS_TWO_KNOWN_CLASSES: PromptTechniques.N_SHOT_COT,
}
