from dataclasses import dataclass

from pytest_cases import parametrize_with_cases

from utils.text_utility import is_bullet_point


@dataclass(frozen=True)
class IsBulletPointCase:
    text: str
    expected_is_bullet_point: bool


class IsBulletPointCases:
    def case_dash(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="- text", expected_is_bullet_point=True)

    def case_asterisk(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="* text", expected_is_bullet_point=True)

    def case_bullet(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="• text", expected_is_bullet_point=True)

    def case_letter_in_parentheses(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="(a) text", expected_is_bullet_point=True)

    def case_roman_numeral_in_parentheses(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="(iv) text", expected_is_bullet_point=True)

    def case_roman_numeral_with_parenthesis(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="I) text", expected_is_bullet_point=True)

    def case_letter_with_period(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="a. text", expected_is_bullet_point=True)

    def case_number_with_parenthesis(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="15) text", expected_is_bullet_point=True)

    def case_number_with_period(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="3. text", expected_is_bullet_point=True)

    def case_roman_numeral_with_period(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="IV. text", expected_is_bullet_point=True)

    def case_double_letter_with_parenthesis(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="aa) text", expected_is_bullet_point=True)

    def case_empty_text(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="", expected_is_bullet_point=False)

    def case_word(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="Text", expected_is_bullet_point=False)

    def case_single_letter(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="A", expected_is_bullet_point=False)

    def case_marker_without_text(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="-", expected_is_bullet_point=False)

    def case_numbered_marker_without_text(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="1.", expected_is_bullet_point=False)

    def case_short_sentence(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="Hi.", expected_is_bullet_point=False)

    def case_title_abbreviation(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="Mr. Smith runs the library.", expected_is_bullet_point=False)

    def case_number_abbreviation(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="No. 5 is the main branch.", expected_is_bullet_point=False)

    def case_sentence_in_parentheses(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="(The library is public.)", expected_is_bullet_point=False)

    def case_negative_number(self) -> IsBulletPointCase:
        return IsBulletPointCase(text="-5 degrees is cold.", expected_is_bullet_point=False)


@parametrize_with_cases("case", cases=IsBulletPointCases)
def test_is_bullet_point(case: IsBulletPointCase) -> None:
    assert is_bullet_point(case.text) == case.expected_is_bullet_point
