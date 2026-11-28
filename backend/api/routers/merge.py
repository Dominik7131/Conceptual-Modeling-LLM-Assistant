"""The endpoint that merges the original text ranges of the modeled items for highlighting."""

from fastapi import APIRouter

from api.model.base import ReqModel
from utils.original_text_merger import merge

merge_router = APIRouter(tags=["merge"])


class OriginalTextIndexesSchema(ReqModel):
    indexes: tuple[int, int]
    """The start and the end index of the item's original text in the domain description."""
    label: str


class MergeOriginalTextsReq(ReqModel):
    original_text_indexes_object: list[OriginalTextIndexesSchema]


@merge_router.post("/merge_original_texts")
def merge_original_texts(req: MergeOriginalTextsReq) -> list[tuple[int, int, str]]:
    """Merge the overlapping ranges. Each returned item holds the start index, the end index and the joined labels."""
    ranges = [(item.indexes[0], item.indexes[1], item.label) for item in req.original_text_indexes_object]
    return merge(ranges)
