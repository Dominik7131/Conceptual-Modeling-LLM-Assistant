"""The endpoints that store the user's liked and disliked suggestions for a later evaluation."""

from fastapi import APIRouter, Depends
from pydantic import ConfigDict, Field

from api.dependencies import ApiDependencies, get_api_dependencies
from api.model.base import ReqModel
from api.model.generic import OkResponse
from definitions.utility import Field as ItemField
from definitions.utility import TextFilteringVariation, UserChoice

save_router = APIRouter(prefix="/save", tags=["save"])


class ItemSchema(ReqModel):
    """A suggested item. The fields the saved suggestion reads are typed, the rest is stored as received."""

    model_config = ConfigDict(extra="allow")

    source: str = ""
    description: str = ""
    original_text: str = ""


class SaveSuggestedItemReq(ReqModel):
    item: ItemSchema
    user_choice: UserChoice
    domain_description: str
    text_filtering_variation: TextFilteringVariation
    is_positive: bool


@save_router.post("/suggested_item")
async def save_suggested_item(
    req: SaveSuggestedItemReq, api_dependencies: ApiDependencies = Depends(get_api_dependencies)
) -> OkResponse:
    """Store the item with the user's reaction, the prompt and the filtered domain description it came from."""
    suggestion: dict[str, object] = {
        "domain_description": req.domain_description,
        "item": req.item.model_dump(by_alias=True, exclude_unset=True),
        "is_positive": req.is_positive,
    }

    is_domain_description = req.domain_description != ""
    suggestion["prompt"] = api_dependencies.prompt_manager.get_prompt(
        user_choice=req.user_choice.value, is_domain_description=is_domain_description
    )

    # The domain description is not filtered for classes.
    if req.user_choice != UserChoice.CLASSES:
        relevant_texts = await api_dependencies.llm_assistant_service.get_relevant_texts(
            source_class=req.item.source,
            domain_description=req.domain_description,
            text_filtering_variation=req.text_filtering_variation,
        )
        suggestion["filtered_domain_description"] = relevant_texts

    api_dependencies.suggestion_storage.save(suggestion)
    return OkResponse()


class SaveSuggestedSingleFieldReq(ReqModel):
    user_choice: UserChoice
    field_name: str
    field_text: str
    domain_description: str
    text_filtering_variation: TextFilteringVariation
    is_positive: bool
    source_class: str = ""
    item: ItemSchema = Field(default_factory=ItemSchema)
    """The item the field was generated for. Only a name suggestion reads it."""


@save_router.post("/suggested_single_field")
async def save_suggested_single_field(
    req: SaveSuggestedSingleFieldReq, api_dependencies: ApiDependencies = Depends(get_api_dependencies)
) -> OkResponse:
    """Store the field with the user's reaction, the prompt and the filtered domain description it came from."""
    suggestion: dict[str, object] = {
        "domain_description": req.domain_description,
        "field_name": req.field_name,
        "field_text": req.field_text,
        "is_positive": req.is_positive,
    }

    # A name is generated from the item's description and original text, so they are stored with it.
    if req.field_name == ItemField.NAME.value:
        suggestion[ItemField.DESCRIPTION.value] = req.item.description
        suggestion[ItemField.ORIGINAL_TEXT.value] = req.item.original_text

    is_domain_description = req.domain_description != ""
    suggestion["prompt"] = api_dependencies.prompt_manager.get_prompt(
        user_choice=req.user_choice.value, field_name=req.field_name, is_domain_description=is_domain_description
    )

    relevant_texts = await api_dependencies.llm_assistant_service.get_relevant_texts(
        source_class=req.source_class,
        domain_description=req.domain_description,
        text_filtering_variation=req.text_filtering_variation,
    )
    suggestion["filtered_domain_description"] = relevant_texts

    api_dependencies.suggestion_storage.save(suggestion)
    return OkResponse()


class SaveSuggestedSummaryReq(ReqModel):
    summary_type: UserChoice
    summary: object
    """The summary as the LLM produced it: a JSON object, or a plain text."""
    domain_description: str
    conceptual_model: dict[str, object]
    is_positive: bool
    style: str = ""


@save_router.post("/suggested_summary")
def save_suggested_summary(
    req: SaveSuggestedSummaryReq, api_dependencies: ApiDependencies = Depends(get_api_dependencies)
) -> OkResponse:
    """Store the summary with the user's reaction and the prompt it came from."""
    suggestion: dict[str, object] = {
        "domain_description": req.domain_description,
        "summary": req.summary,
        "style": req.style,
        "is_positive": req.is_positive,
        "conceptual_model": req.conceptual_model,
    }

    is_domain_description = req.domain_description != ""
    suggestion["prompt"] = api_dependencies.prompt_manager.get_prompt(
        user_choice=req.summary_type.value,
        is_domain_description=is_domain_description,
        summary_plain_text_style=req.style,
    )

    api_dependencies.suggestion_storage.save(suggestion)
    return OkResponse()
