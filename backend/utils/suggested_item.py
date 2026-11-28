"""The shapes of the JSON objects the LLM suggests."""

from typing import Annotated

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, StringConstraints
from pydantic import Field as ModelField

from definitions.utility import DEFINED_DATA_TYPES, DataType, Field
from utils.convention_convertor import convert_string_to_standard_convention


def _reject_none_name(name: str) -> str:
    # The prompts tell the LLM to answer "none" when it finds no item.
    if name == "none":
        raise ValueError('The name "none" stands for no item')
    return name


def _replace_unknown_data_type(data_type: object) -> object:
    return data_type if data_type in DEFINED_DATA_TYPES else DataType.STRING


StandardName = Annotated[str, AfterValidator(convert_string_to_standard_convention)]
RequiredStandardName = Annotated[StandardName, StringConstraints(min_length=1)]
ItemName = Annotated[
    str,
    StringConstraints(min_length=1),
    AfterValidator(_reject_none_name),
    AfterValidator(convert_string_to_standard_convention),
]
KnownDataType = Annotated[DataType, BeforeValidator(_replace_unknown_data_type)]


class SuggestedObject(BaseModel):
    """Any JSON object. A subclass types the fields the backend reads, the rest is kept as the LLM wrote it."""

    model_config = ConfigDict(extra="allow")

    def to_item(self) -> dict[str, object]:
        """Return the fields the LLM wrote, under their JSON names."""
        return self.model_dump(by_alias=True, exclude_unset=True)


class SuggestedItem(SuggestedObject):
    name: ItemName
    source: StandardName = ""
    target: StandardName = ""


class SuggestedAttribute(SuggestedItem):
    data_type: KnownDataType = ModelField(default=DataType.STRING, alias=Field.DATA_TYPE)


class SuggestedAssociation(SuggestedItem):
    source: RequiredStandardName
    target: RequiredStandardName


class SuggestedSingleField(SuggestedObject):
    name: StandardName = ""
    data_type: KnownDataType = ModelField(default=DataType.STRING, alias=Field.DATA_TYPE)


class SuggestedSummaryPlainText(SuggestedObject):
    summary: object
