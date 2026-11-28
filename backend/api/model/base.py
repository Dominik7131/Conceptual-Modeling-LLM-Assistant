"""Base API models."""

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class _ApiModel(BaseModel):
    """Base API model. The wire format uses camelCase keys, the Python side snake_case attributes."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class ReqModel(_ApiModel):
    """Base request model. Keys the schema does not define are ignored."""


class RespModel(_ApiModel):
    """Base response model."""
