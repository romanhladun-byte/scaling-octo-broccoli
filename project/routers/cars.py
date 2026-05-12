from typing import Annotated, Literal
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from project.database import get_db
from project.models import Car
from project.schemas import (
    BodyTypeStatistic,
    CarSchema,
    CarCreateSchema,
    CarUpdateSchema,
    FuelTypeStatistic,
    UpdateCarRatingSchema,
)
from project.service import (
    get_body_type_statistic,
    get_cars,
    get_car,
    create_car,
    get_fuel_type_statistic,
    update_car,
    delete_car,
    toggle_is_available_service,
    update_rating_service,
)

router = APIRouter()


def get_car_dep(car_id: int, db: Session = Depends(get_db)) -> Car:
    car = get_car(car_id=car_id, db=db)
    if car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Car not found"
        )
    return car


car_dep = Annotated[Car, Depends(get_car_dep)]
db_dep = Annotated[Session, Depends(get_db)]


@router.get("/", response_model=list[CarSchema])
def read_cars(
    db: db_dep,
    brand: str | None = Query(min_length=2, max_length=50, default=None),
    body_type: Literal["sedan", "suv", "hatchback", "coupe", "minivan"] | None = Query(
        default=None
    ),
    fuel_type: Literal["petrol", "diesel", "electric", "hybrid"] | None = Query(
        default=None
    ),
    is_available: bool | None = Query(default=None),
    min_price: float | None = Query(gt=0, default=None),
    max_price: float | None = Query(gt=0, default=None),
    min_rating: float | None = Query(ge=0, le=5, default=None),
    search: str | None = Query(default=None),
    sort_by: (
        Literal["price_asc", "price_desc", "rating_desc", "mileage_asc"] | None
    ) = Query(default=None),
):
    return get_cars(
        brand=brand,
        body_type=body_type,
        fuel_type=fuel_type,
        is_available=is_available,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        search=search,
        sort_by=sort_by,
        db=db,
    )


@router.post("/", response_model=CarSchema, status_code=status.HTTP_201_CREATED)
def create_new_car(car: CarCreateSchema, db: db_dep):
    return create_car(car=car, db=db)


@router.get(
    "/body_type_statistic",
    response_model=list[BodyTypeStatistic],
    status_code=status.HTTP_200_OK,
)
def read_body_type_statistic(db: db_dep):
    return get_body_type_statistic(db=db)


@router.get(
    "/fuel_type_statistic",
    response_model=list[FuelTypeStatistic],
    status_code=status.HTTP_200_OK,
)
def read_fuel_type_statistic(db: db_dep):
    return get_fuel_type_statistic(db=db)


@router.get("/{car_id}", response_model=CarSchema, status_code=status.HTTP_200_OK)
def read_car(car: car_dep):
    return car


@router.put("/{car_id}", response_model=CarSchema, status_code=status.HTTP_200_OK)
def update_existing_car(db_car: car_dep, car: CarUpdateSchema, db: db_dep):
    return update_car(db_car=db_car, car=car, db=db)


@router.delete("/{car_id}", response_model=CarSchema, status_code=status.HTTP_200_OK)
def delete_existing_car(car: car_dep, db: db_dep):
    return delete_car(car=car, db=db)


@router.patch(
    "/{car_id}/toggle_is_available",
    response_model=CarSchema,
    status_code=status.HTTP_200_OK,
)
def toggle_is_available(car: car_dep, db: db_dep):
    return toggle_is_available_service(car=car, db=db)


@router.patch(
    "/{car_id}/rating", response_model=CarSchema, status_code=status.HTTP_200_OK
)
def update_rating(car: car_dep, data: UpdateCarRatingSchema, db: db_dep):
    return update_rating_service(car=car, data=data, db=db)
