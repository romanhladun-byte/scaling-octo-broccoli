from typing import Literal
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import case, func, select

from project.models import Car, BodyType, FuelType
from project.schemas import (
    BodyTypeStatistic,
    CarCreateSchema,
    CarUpdateSchema,
    FuelTypeStatistic,
    UpdateCarRatingSchema,
)


def get_cars(
    brand: str | None,
    body_type: Literal["sedan", "suv", "hatchback", "coupe", "minivan"] | None,
    fuel_type: Literal["petrol", "diesel", "electric", "hybrid"] | None,
    is_available: bool | None,
    min_price: float | None,
    max_price: float | None,
    min_rating: float | None,
    search: str | None,
    sort_by: Literal["price_asc", "price_desc", "rating_desc", "mileage_asc"] | None,
    db: Session,
) -> list[Car]:
    stmt = select(Car)
    if brand is not None:
        stmt = stmt.where(Car.brand == brand)
    if body_type is not None:
        stmt = stmt.where(Car.body_type == body_type)
    if fuel_type is not None:
        stmt = stmt.where(Car.fuel_type == fuel_type)
    if is_available is not None:
        stmt = stmt.where(Car.is_available == is_available)
    if min_price is not None and max_price is not None:
        if min_price <= max_price:
            stmt = stmt.where(
                Car.daily_price >= min_price, Car.daily_price <= max_price
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Min price ({min_price}) cannot be greater than max price ({max_price})"
            )
    if min_price is not None:
        stmt = stmt.where(Car.daily_price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Car.daily_price <= max_price)
    if min_rating is not None:
        stmt = stmt.where(Car.rating >= min_rating)
    if search is not None:
        stmt = stmt.where(Car.model.ilike(f"%{search}%"))

    match sort_by:
        case "price_asc":
            stmt = stmt.order_by(Car.daily_price.asc)
        case "price_desc":
            stmt = stmt.order_by(Car.daily_price.desc)
        case "mileage_asc":
            stmt = stmt.order_by(Car.mileage_km.asc)
        case "rating_desc":
            stmt = stmt.order_by(Car.rating.desc)

    return db.execute(stmt).scalars().all()


def get_car(car_id: int, db: Session) -> Car | None:
    stmt = select(Car).where(Car.id == car_id)
    return db.execute(stmt).scalars().first()


def create_car(car: CarCreateSchema, db: Session) -> Car:
    db_car = Car(
        brand=car.brand,
        model=car.model,
        body_type=BodyType[car.body_type],
        fuel_type=FuelType[car.fuel_type],
        daily_price=car.daily_price,
        mileage_km=car.mileage_km,
        rating=car.rating,
        is_available=car.is_available,
    )
    db.add(db_car)
    db.commit()
    db.refresh(db_car)
    return db_car


def update_car(db_car: Car, car: CarUpdateSchema, db: Session) -> Car | None:
    for key, value in car.model_dump(exclude_unset=True).items():
        setattr(db_car, key, value)
    db.commit()
    db.refresh(db_car)
    return db_car


def delete_car(car: Car, db: Session) -> Car | None:
    db.delete(car)
    db.commit()
    return car


def toggle_is_available_service(car: Car, db: Session) -> Car | None:
    car.is_available = not car.is_available
    db.commit()
    db.refresh(car)
    return car


def update_rating_service(
    car: Car, data: UpdateCarRatingSchema, db: Session
) -> Car | None:
    car.rating = data.rating
    db.commit()
    db.refresh(car)
    return car


def get_body_type_statistic(db: Session) -> list[BodyTypeStatistic]:
    stmt = select(
        Car.body_type,
        func.count(Car.id).label("count"),
        func.avg(Car.daily_price).label("avg_daily_price"),
        func.avg(Car.rating).label("avg_rating"),
        func.sum(case((Car.is_available == True, 1), else_=0)).label("available"),
    ).group_by(Car.body_type)
    result = db.execute(stmt).all()

    return [
        BodyTypeStatistic(
            body_type=row.body_type.name,
            count=int(row.count),
            avg_daily_price=float(row.avg_daily_price),
            avg_rating=float(row.avg_rating),
            available=int(row.available),
        )
        for row in result
    ]


def get_fuel_type_statistic(db: Session) -> list[FuelTypeStatistic]:
    stmt = select(
        Car.fuel_type,
        func.count(Car.id).label("count"),
        func.avg(Car.daily_price).label("avg_daily_price"),
        func.sum(case((Car.is_available == True, 1), else_=0)).label("available"),
    ).group_by(Car.fuel_type)
    result = db.execute(stmt).all()

    return [
        FuelTypeStatistic(
            fuel_type=row.fuel_type.name,
            count=int(row.count),
            avg_daily_price=float(row.avg_daily_price),
            available=int(row.available),
        )
        for row in result
    ]
