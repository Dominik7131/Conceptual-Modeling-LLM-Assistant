"""The suggestion endpoints: items, a single field of an item and a summary of a conceptual model."""

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import StreamingResponse
from pydantic import Field

from api.dependencies import ApiDependencies, get_api_dependencies
from api.model.base import ReqModel
from definitions.utility import TextFilteringVariation, UserChoice

suggest_router = APIRouter(prefix="/suggest", tags=["suggest"])

JSON_MEDIA_TYPE = "application/json"
JSON_LINES_MEDIA_TYPE = "application/x-ndjson"


class SuggestItemsReq(ReqModel):
    user_choice: UserChoice
    domain_description: str
    text_filtering_variation: TextFilteringVariation
    conceptual_model: dict[str, object] = Field(default_factory=dict)
    source_class: str = ""
    target_class: str = ""


@suggest_router.post("/items")
async def suggest_items(
    req: SuggestItemsReq, api_dependencies: ApiDependencies = Depends(get_api_dependencies)
) -> StreamingResponse:
    """Stream the suggested items as JSON lines, one object per line."""
    items = api_dependencies.llm_assistant_service.suggest_items(
        user_choice=req.user_choice,
        domain_description=req.domain_description,
        text_filtering_variation=req.text_filtering_variation,
        conceptual_model=req.conceptual_model,
        source_class=req.source_class,
        target_class=req.target_class,
    )
    return StreamingResponse(items, media_type=JSON_LINES_MEDIA_TYPE)


class SuggestSingleFieldReq(ReqModel):
    name: str
    field: str
    user_choice: UserChoice
    domain_description: str
    text_filtering_variation: TextFilteringVariation
    source_class: str = ""
    target_class: str = ""
    description: str = ""
    original_text: str = ""


@suggest_router.post("/single_field")
async def suggest_single_field(
    req: SuggestSingleFieldReq, api_dependencies: ApiDependencies = Depends(get_api_dependencies)
) -> Response:
    """Answer the suggested field as a JSON object. The body is empty when the LLM produced no field."""
    single_field = await api_dependencies.llm_assistant_service.suggest_single_field(
        user_choice=req.user_choice,
        name=req.name,
        description=req.description,
        original_text=req.original_text,
        source_class=req.source_class,
        target_class=req.target_class,
        domain_description=req.domain_description,
        field_name=req.field,
        text_filtering_variation=req.text_filtering_variation,
    )
    return Response(content=single_field, media_type=JSON_MEDIA_TYPE)


class SuggestSummaryReq(ReqModel):
    summary_type: UserChoice
    domain_description: str
    conceptual_model: dict[str, object]
    style: str = ""


@suggest_router.post("/summary")
async def suggest_summary(
    req: SuggestSummaryReq, api_dependencies: ApiDependencies = Depends(get_api_dependencies)
) -> Response:
    """Answer the summary as a JSON object. The body is empty when the LLM produced no summary."""
    llm_assistant_service = api_dependencies.llm_assistant_service
    if req.summary_type == UserChoice.SUMMARY_PLAIN_TEXT:
        summary = await llm_assistant_service.suggest_summary_plain_text(
            req.conceptual_model, req.domain_description, req.style
        )
    elif req.summary_type == UserChoice.SUMMARY_DESCRIPTIONS:
        summary = await llm_assistant_service.suggest_summary_descriptions(req.conceptual_model, req.domain_description)
    else:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Unexpected summary type: {req.summary_type.value}")
    return Response(content=summary, media_type=JSON_MEDIA_TYPE)
