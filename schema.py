from pydantic import BaseModel, ValidationError
from error import HttpError


class BaseAd(BaseModel):
    title: str
    description: str
    owner_id: int


class CreateAd(BaseAd):
    pass


class UpdateAd(BaseAd):
    title: str | None = None
    description: str | None = None
    owner_id: int | None = None


def validate(schema_cls: type[CreateAd | UpdateAd], data: dict) -> dict:
    try:
        schema = schema_cls(**data)
        return schema.model_dump(exclude_unset=True)
    except ValidationError as error:
        raise HttpError(400, "Bad request")