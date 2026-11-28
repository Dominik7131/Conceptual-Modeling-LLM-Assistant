from dataclasses import dataclass

from pytest_cases import parametrize_with_cases

from utils.original_text_merger import OriginalTextMerger


@dataclass(frozen=True)
class MergeCase:
    original_text_indexes: list[tuple[int, int, str]]
    expected_merged_indexes: list[tuple[int, int, str]]


class MergeCases:
    def case_no_overlap(self) -> MergeCase:
        return MergeCase(
            original_text_indexes=[(0, 2, "l1"), (4, 8, "l2"), (9, 10, "l3")],
            expected_merged_indexes=[(0, 2, "l1"), (4, 8, "l2"), (9, 10, "l3")],
        )

    def case_no_overlap_unsorted(self) -> MergeCase:
        return MergeCase(
            original_text_indexes=[(9, 10, "l3"), (0, 2, "l1"), (4, 8, "l2")],
            expected_merged_indexes=[(0, 2, "l1"), (4, 8, "l2"), (9, 10, "l3")],
        )

    def case_duplicate_ranges(self) -> MergeCase:
        return MergeCase(
            original_text_indexes=[(2, 4, "l1"), (2, 4, "l2"), (2, 4, "l3")],
            expected_merged_indexes=[(2, 4, "l1, l2, l3")],
        )

    def case_common_first_index(self) -> MergeCase:
        return MergeCase(
            original_text_indexes=[(2, 4, "l1"), (2, 6, "l2"), (2, 8, "l3")],
            expected_merged_indexes=[(2, 4, "l1, l2, l3"), (5, 6, "l2, l3"), (7, 8, "l3")],
        )

    def case_continuous_sequence(self) -> MergeCase:
        return MergeCase(
            original_text_indexes=[(0, 2, "l1"), (2, 4, "l2"), (4, 6, "l3")],
            expected_merged_indexes=[(0, 6, "l1, l2, l3")],
        )

    def case_one_range_inside_another(self) -> MergeCase:
        return MergeCase(
            original_text_indexes=[(0, 10, "l1"), (2, 6, "l2")],
            expected_merged_indexes=[(0, 1, "l1"), (2, 6, "l1, l2"), (7, 10, "l1")],
        )

    def case_many_ranges_inside_another(self) -> MergeCase:
        return MergeCase(
            original_text_indexes=[(0, 10, "l1"), (2, 6, "l2"), (3, 7, "l3"), (3, 10, "l4")],
            expected_merged_indexes=[
                (0, 1, "l1"),
                (2, 2, "l1, l2"),
                (3, 6, "l1, l2, l3, l4"),
                (7, 7, "l3, l4, l1"),
                (8, 10, "l1, l4"),
            ],
        )

    def case_two_partly_overlapping_ranges(self) -> MergeCase:
        return MergeCase(
            original_text_indexes=[(0, 10, "l1"), (5, 15, "l2")],
            expected_merged_indexes=[(0, 4, "l1"), (5, 10, "l1, l2"), (11, 15, "l2")],
        )

    def case_three_partly_overlapping_ranges(self) -> MergeCase:
        return MergeCase(
            original_text_indexes=[(0, 10, "l1"), (5, 15, "l2"), (5, 20, "l3")],
            expected_merged_indexes=[(0, 4, "l1"), (5, 10, "l1, l2, l3"), (11, 15, "l2, l3"), (16, 20, "l3")],
        )

    def case_last_range_contains_the_others(self) -> MergeCase:
        return MergeCase(
            original_text_indexes=[(2, 9, "l1"), (37, 44, "l1"), (0, 130, "l2")],
            expected_merged_indexes=[
                (0, 1, "l2"),
                (2, 9, "l2, l1"),
                (10, 36, "l2"),
                (37, 44, "l2, l1"),
                (45, 130, "l2"),
            ],
        )


@parametrize_with_cases("case", cases=MergeCases)
def test_merge(case: MergeCase) -> None:
    assert OriginalTextMerger.merge(case.original_text_indexes) == case.expected_merged_indexes
