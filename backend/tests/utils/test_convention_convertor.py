from dataclasses import dataclass

from pytest_cases import parametrize_with_cases

from utils.convention_convertor import ConventionConvertor


@dataclass(frozen=True)
class StandardConventionCase:
    name: str
    expected_name: str


class StandardConventionCases:
    def case_snake_case(self) -> StandardConventionCase:
        return StandardConventionCase(name="snake_case", expected_name="snake case")

    def case_long_snake_case(self) -> StandardConventionCase:
        return StandardConventionCase(name="snake_case_name_long", expected_name="snake case name long")

    def case_single_capitalized_word(self) -> StandardConventionCase:
        return StandardConventionCase(name="Camel", expected_name="camel")

    def case_pascal_case(self) -> StandardConventionCase:
        return StandardConventionCase(name="CamelCase", expected_name="camel case")

    def case_long_pascal_case(self) -> StandardConventionCase:
        return StandardConventionCase(name="CamelCaseLong", expected_name="camel case long")

    def case_camel_case(self) -> StandardConventionCase:
        return StandardConventionCase(
            name="camelCaseWithLowerCasedFirstLetter", expected_name="camel case with lower cased first letter"
        )

    def case_standard_convention(self) -> StandardConventionCase:
        return StandardConventionCase(name="standard case", expected_name="standard case")

    def case_capitalized_words(self) -> StandardConventionCase:
        return StandardConventionCase(name="Capitalized Name", expected_name="capitalized name")

    def case_uppercase_suffix(self) -> StandardConventionCase:
        return StandardConventionCase(name="animalID", expected_name="animal id")

    def case_uppercase_word(self) -> StandardConventionCase:
        return StandardConventionCase(name="CAPSLOCK", expected_name="capslock")

    def case_uppercase_snake_case(self) -> StandardConventionCase:
        return StandardConventionCase(name="CONSISTS_OF", expected_name="consists of")

    def case_digit_inside_name(self) -> StandardConventionCase:
        return StandardConventionCase(name="Point3D", expected_name="point 3d")


@parametrize_with_cases("case", cases=StandardConventionCases)
def test_convert_string_to_standard_convention(case: StandardConventionCase) -> None:
    assert ConventionConvertor.convert_string_to_standard_convention(case.name) == case.expected_name
