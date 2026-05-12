import enum

from sqlalchemy import String, Enum, Float, Integer, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from project.database import Base


class BodyType(enum.StrEnum):
    sedan = "sedan"
    suv = "suv"
    hatchback = "hatchback"
    coupe = "coupe"
    minivan = "minivan"


class FuelType(enum.StrEnum):
    petrol = "petrol"
    diesel = "diesel"
    electric = "electric"
    hybrid = "hybrid"


class Car(Base):
    __tablename__ = "cars"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    brand: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    model: Mapped[str] = mapped_column(String(50), nullable=False)
    body_type: Mapped[BodyType] = mapped_column(Enum(BodyType), nullable=False, index=True)
    fuel_type: Mapped[FuelType] = mapped_column(Enum(FuelType), nullable=False, index=True)
    daily_price: Mapped[float] = mapped_column(Float, nullable=False)
    mileage_km: Mapped[int] = mapped_column(Integer, nullable=False)
    rating: Mapped[float] = mapped_column(Float, default=0)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
