import argparse
import json
import os
from typing import TYPE_CHECKING, Any

from definitions.domain_modelling import (
    DOMAIN_DESCRIPTIONS_COUNT,
    DOMAIN_MODELING_DIRECTORY_PATH,
    DOMAIN_MODELS,
    DOMAIN_TEXTS_COUNT,
)
from definitions.utility import TextFilteringVariation, UserChoice
from text_filtering.syntactic_text_filterer import SyntacticTextFilterer
from utils.text_splitter import split_into_sentences

if TYPE_CHECKING:
    from text_filtering.semantic_text_filterer import SemanticTextFilterer

CSV_SEPARATOR = ","
CSV_HEADER = (
    f"Domain description{CSV_SEPARATOR}Recall classes{CSV_SEPARATOR}"
    f"Recall attributes{CSV_SEPARATOR}Recall associations{CSV_SEPARATOR}Precision"
)

# Indexes correspond to texts in domain models and last index corresponds to all texts together
recall_classes = [0] * (DOMAIN_TEXTS_COUNT + 1)
recall_attributes = [0] * (DOMAIN_TEXTS_COUNT + 1)
recall_associations = [0] * (DOMAIN_TEXTS_COUNT + 1)

recall_classes_max = [0] * (DOMAIN_TEXTS_COUNT + 1)
recall_attributes_max = [0] * (DOMAIN_TEXTS_COUNT + 1)
recall_associations_max = [0] * (DOMAIN_TEXTS_COUNT + 1)

precision = [0] * (DOMAIN_TEXTS_COUNT + 1)
precision_max = [0] * (DOMAIN_TEXTS_COUNT + 1)


def compare_texts(
    expected_relevant_texts: list[str],
    actual_relevant_texts: list[str],
    domain_description_path: str,
    user_choice: str,
    name: str,
    source_class: str = "",
    target_class: str = "",
    is_print_failed_tests: bool = False,
) -> tuple[int, int]:

    total_tests = 0
    successful_tests = 0

    for expected_text in expected_relevant_texts:
        total_tests += 1
        is_relevant_text_found = False
        for actual_relevant_text in actual_relevant_texts:
            if expected_text in actual_relevant_text:
                is_relevant_text_found = True
                break

        if not is_relevant_text_found:
            if is_print_failed_tests:
                print("Test failed:")
                print(f"- file: {domain_description_path}")

                # Name in uppercase represents the class used for filtering
                if user_choice == UserChoice.CLASSES:
                    print(f"- CLASS: {name}")

                elif user_choice == UserChoice.ATTRIBUTES:
                    print(f"- SOURCE CLASS: {source_class}")
                    print(f"- attribute name: {name}")

                elif user_choice == UserChoice.ASSOCIATIONS_ONE_KNOWN_CLASS:
                    if source_class != "":
                        print(f"- SOURCE CLASS: {source_class}")
                    else:
                        print(f"- TARGET CLASS: {target_class}")

                    print(f"- association name: {name}")

                elif user_choice == UserChoice.ASSOCIATIONS_TWO_KNOWN_CLASSES:
                    print(f"- SOURCE CLASS: {source_class}")
                    print(f"- TARGET CLASS: {target_class}")
                    print(f"- association name: {name}")

                print(f"- relevant text not found: {expected_text}\n")
        else:
            successful_tests += 1

    return total_tests, successful_tests


def get_actual_relevant_texts(
    domain_description: str, source_class: str, text_finder: SyntacticTextFilterer | SemanticTextFilterer | None
) -> list[str]:

    if text_finder is None:
        return split_into_sentences(domain_description)

    return text_finder.get(source_class, domain_description)


def process_test_casses_attributes(
    test_case: dict[str, Any],
    actual_relevant_texts: list[str],
    all_expected_relevant_texts: list[str],
    domain_description_path: str,
    text_index: int,
    clss: str,
    is_print_failed_tests: bool,
) -> None:

    test_name = UserChoice.ATTRIBUTES

    if test_name not in test_case:
        raise ValueError(f"Unknown test name: {test_name}")

    attributes_tests = test_case[UserChoice.ATTRIBUTES]

    for attributes_test in attributes_tests:
        name = attributes_test["name"]

        expected_relevant_texts = attributes_test["relevant_texts"]

        for text in expected_relevant_texts:
            if text not in all_expected_relevant_texts:
                all_expected_relevant_texts.append(text)

        current_total, current_successfull_tests = compare_texts(
            expected_relevant_texts,
            actual_relevant_texts,
            domain_description_path,
            name=name,
            user_choice=UserChoice.ATTRIBUTES,
            source_class=clss,
            is_print_failed_tests=is_print_failed_tests,
        )

        recall_attributes[text_index] += current_successfull_tests
        recall_attributes[-1] += current_successfull_tests
        recall_attributes_max[text_index] += current_total
        recall_attributes_max[-1] += current_total


def process_test_casses_associations(
    test_case: dict[str, Any],
    actual_relevant_texts: list[str],
    all_expected_relevant_texts: list[str],
    domain_description_path: str,
    text_index: int,
    clss: str,
    is_print_failed_tests: bool,
) -> None:

    test_name = "associations"

    if test_name not in test_case:
        raise ValueError(f"Unknown test name: {test_name}")

    associations_tests = test_case[test_name]

    for test in associations_tests:
        name = test["name"]

        expected_relevant_texts = test["relevant_texts"]
        for text in expected_relevant_texts:
            if text not in all_expected_relevant_texts:
                all_expected_relevant_texts.append(text)

        source_class = ""
        target_class = ""

        if test["is_source"]:
            source_class = clss
        else:
            target_class = clss

        current_total, current_successfull_tests = compare_texts(
            expected_relevant_texts,
            actual_relevant_texts,
            domain_description_path,
            name=name,
            user_choice=UserChoice.ASSOCIATIONS_ONE_KNOWN_CLASS,
            source_class=source_class,
            target_class=target_class,
            is_print_failed_tests=is_print_failed_tests,
        )

        recall_associations[text_index] += current_successfull_tests
        recall_associations[-1] += current_successfull_tests
        recall_associations_max[text_index] += current_total
        recall_associations_max[-1] += current_total


def calculate_precision(text_index: int, expected_relevant_texts: list[str], actual_relevant_texts: list[str]) -> None:

    for expected_text in expected_relevant_texts:
        for actual_text in actual_relevant_texts:
            if expected_text in actual_text:
                precision[text_index] += 1
                precision[-1] += 1
                break

    precision_max[text_index] += len(actual_relevant_texts)
    precision_max[-1] += len(actual_relevant_texts)


def process_test_cases(
    test_cases: list[dict[str, Any]],
    text_index: int,
    text_finder: SyntacticTextFilterer | SemanticTextFilterer | None,
    domain_description: str,
    domain_description_path: str,
    is_print_failed_tests: bool,
) -> None:

    for test_case in test_cases:
        clss = test_case["class"]
        expected_relevant_texts = test_case["relevant_texts"]

        actual_relevant_texts = get_actual_relevant_texts(domain_description, clss, text_finder)

        current_total, current_successfull_tests = compare_texts(
            expected_relevant_texts,
            actual_relevant_texts,
            domain_description_path,
            name=clss,
            user_choice=UserChoice.CLASSES,
            is_print_failed_tests=is_print_failed_tests,
        )

        recall_classes[text_index] += current_successfull_tests
        recall_classes[-1] += current_successfull_tests
        recall_classes_max[text_index] += current_total
        recall_classes_max[-1] += current_total

        process_test_casses_attributes(
            test_case,
            actual_relevant_texts,
            expected_relevant_texts,
            domain_description_path,
            text_index,
            clss,
            is_print_failed_tests,
        )
        process_test_casses_associations(
            test_case,
            actual_relevant_texts,
            expected_relevant_texts,
            domain_description_path,
            text_index,
            clss,
            is_print_failed_tests,
        )
        calculate_precision(text_index, expected_relevant_texts, actual_relevant_texts)


def run_test(filtering_variation: str, is_print_failed_tests: bool) -> None:

    if filtering_variation == TextFilteringVariation.SYNTACTIC:
        text_finder = SyntacticTextFilterer()

    elif filtering_variation == TextFilteringVariation.SEMANTIC:
        # Imported here because the semantic filterer loads PyTorch, which the other variations do not need.
        from text_filtering.semantic_text_filterer import SemanticTextFilterer  # noqa: PLC0415

        text_finder = SemanticTextFilterer()

    else:
        text_finder = None

    text_index = 0
    for index, domain_model in enumerate(DOMAIN_MODELS):
        for i in range(DOMAIN_DESCRIPTIONS_COUNT[index]):
            domain_description_file_name = f"domain-description-0{i + 1}.txt"
            test_file_name = f"relevant-texts-one-known_class-0{i + 1}.json"

            domain_description_path = os.path.join(
                DOMAIN_MODELING_DIRECTORY_PATH, domain_model, domain_description_file_name
            )
            test_file_path = os.path.join(DOMAIN_MODELING_DIRECTORY_PATH, domain_model, test_file_name)

            if not os.path.isfile(domain_description_path):
                raise ValueError(f"Domain description not found: {domain_description_path}")

            if not os.path.isfile(test_file_path):
                raise ValueError(f"Test file not found: {test_file_path}")

            with open(test_file_path, encoding="utf-8") as file:
                test_cases = json.load(file)["test_cases"]

            with open(domain_description_path, encoding="utf-8") as file:
                domain_description = file.read()

            process_test_cases(
                test_cases,
                text_index,
                text_finder,
                domain_description,
                domain_description_path,
                is_print_failed_tests,
            )

            text_index += 1

    print_evaluation()


def print_recall(index: int) -> None:

    recall_classes_total = recall_classes[index] / recall_classes_max[index]
    recall_attributes_total = recall_attributes[index] / recall_attributes_max[index]
    recall_associations_total = recall_associations[index] / recall_associations_max[index]

    print(
        f"{recall_classes_total:0.2f}{CSV_SEPARATOR}{recall_attributes_total:0.2f}{CSV_SEPARATOR}{recall_associations_total:0.2f}{CSV_SEPARATOR}",
        end="",
    )


def print_precision(index: int) -> None:

    precision_total = precision[index] / precision_max[index]
    print(f"{precision_total:0.2f}")


def print_evaluation() -> None:

    print(CSV_HEADER)

    text_index = 0
    for index, domain_model in enumerate(DOMAIN_MODELS):
        for i in range(DOMAIN_DESCRIPTIONS_COUNT[index]):
            print(f"{domain_model}-0{i + 1}{CSV_SEPARATOR}", end="")
            print_recall(text_index)
            print_precision(text_index)
            text_index += 1

    print(f"all{CSV_SEPARATOR}", end="")
    print_recall(text_index)
    print_precision(text_index)


def main() -> None:

    parser = argparse.ArgumentParser(description="Relevant texts tester")
    parser.add_argument(
        "--filtering",
        choices=[
            TextFilteringVariation.NONE,
            TextFilteringVariation.SYNTACTIC,
            TextFilteringVariation.SEMANTIC,
        ],
        type=str,
        default=TextFilteringVariation.SYNTACTIC,
        help="Choose variation for domain description filtering",
    )
    parser.add_argument("--print_failed_tests", action="store_true", default=False, help="")

    args = parser.parse_args()
    is_print_failed_tests = args.print_failed_tests

    run_test(args.filtering, is_print_failed_tests)


if __name__ == "__main__":
    main()
