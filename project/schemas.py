import enum

from pydantic import BaseModel, BeforeValidator, Field
from typing import Annotated, Literal


class BaseCarSchema(BaseModel):
    brand: str = Field(min_length=2, max_length=50)
    model: str = Field(min_length=1, max_length=50)
    body_type: Annotated[
        Literal["sedan", "suv", "hatchback", "coupe", "minivan"],
        BeforeValidator(lambda v: v.name if isinstance(v, enum.Enum) else v),
    ]
    fuel_type: Annotated[
        Literal["petrol", "diesel", "electric", "hybrid"],
        BeforeValidator(lambda v: v.name if isinstance(v, enum.Enum) else v),
    ]
    daily_price: float = Field(gt=0)
    mileage_km: int = Field(ge=0)
    rating: float = Field(ge=0, le=5, default=0)
    is_available: bool = Field(default=True)


class CarCreateSchema(BaseCarSchema):
    pass


class CarUpdateSchema(BaseCarSchema):
    pass


class CarSchema(BaseCarSchema):
    id: int

    model_config = {"from_attributes": True}


class UpdateCarRatingSchema(BaseModel):
    rating: float = Field(ge=0, le=5, default=0)


class BodyTypeStatistic(BaseModel):
    body_type: str
    count: int
    avg_daily_price: float
    avg_rating: float
    available: int

    model_config = {"from_attributes": True}


class FuelTypeStatistic(BaseModel):
    fuel_type: str
    count: int
    avg_daily_price: float
    available: int

    model_config = {"from_attributes": True}
