from dataclasses import dataclass

from pytest_cases import parametrize_with_cases

from definitions.utility import UserChoice
from utils.original_text_finder import OriginalTextFinder

TWO_SENTENCES = "This is the first sentence. This is the second sentence."
SENTENCE_WITH_START = "This is the start of the first sentence and the second sentence."


@dataclass(frozen=True)
class FindInDomainDescriptionCase:
    domain_description: str
    original_text: str
    expected_original_text_indexes: list[int]


class FindInDomainDescriptionCases:
    def case_exact_match_at_the_start(self) -> FindInDomainDescriptionCase:
        return FindInDomainDescriptionCase(
            domain_description=TWO_SENTENCES,
            original_text="the first sentence",
            expected_original_text_indexes=[8, 26],
        )

    def case_exact_match_at_the_end(self) -> FindInDomainDescriptionCase:
        return FindInDomainDescriptionCase(
            domain_description=TWO_SENTENCES,
            original_text="the second sentence",
            expected_original_text_indexes=[36, 55],
        )

    def case_different_letter_case(self) -> FindInDomainDescriptionCase:
        return FindInDomainDescriptionCase(
            domain_description=TWO_SENTENCES,
            original_text="THE first SENTENCE",
            expected_original_text_indexes=[8, 26],
        )

    def case_multiple_occurrences(self) -> FindInDomainDescriptionCase:
        return FindInDomainDescriptionCase(
            domain_description=TWO_SENTENCES,
            original_text="sentence",
            expected_original_text_indexes=[18, 26, 47, 55],
        )

    def case_one_typo(self) -> FindInDomainDescriptionCase:
        return FindInDomainDescriptionCase(
            domain_description=SENTENCE_WITH_START,
            original_text="This is the start of the first Zentence",
            expected_original_text_indexes=[0, 30, 32, 39],
        )

    def case_longest_substring_at_the_start(self) -> FindInDomainDescriptionCase:
        return FindInDomainDescriptionCase(
            domain_description=SENTENCE_WITH_START,
            original_text="This is the start of the second sentence",
            expected_original_text_indexes=[0, 24, 48, 63],
        )

    def case_longest_substring_at_the_end(self) -> FindInDomainDescriptionCase:
        return FindInDomainDescriptionCase(
            domain_description="This is the first sentence and the second sentence.",
            original_text="This is the second sentence.",
            expected_original_text_indexes=[0, 7, 31, 51],
        )

    # The finder does not recover when the longest substring sits in the middle of the original text.
    # Example: "This is sentence and the sentence" in "This is the first sentence and the third sentence."
    # should give [0, 7, 18, 34, 41, 49].


@parametrize_with_cases("case", cases=FindInDomainDescriptionCases)
def test_find_in_domain_description(case: FindInDomainDescriptionCase) -> None:
    original_text_indexes, _, _ = OriginalTextFinder.find_in_domain_description(
        case.original_text, case.domain_description, user_choice=UserChoice.ATTRIBUTES.value
    )

    assert original_text_indexes == case.expected_original_text_indexes
