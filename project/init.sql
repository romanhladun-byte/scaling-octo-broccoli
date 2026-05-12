CREATE TABLE IF NOT EXISTS cars (
    id SERIAL PRIMARY KEY,
    brand VARCHAR(50) NOT NULL,
    model VARCHAR(50) NOT NULL,
    body_type VARCHAR(20) NOT NULL CHECK (body_type IN ('sedan', 'suv', 'hatchback', 'coupe', 'minivan')),
    fuel_type VARCHAR(20) NOT NULL CHECK (fuel_type IN ('petrol', 'diesel', 'electric', 'hybrid')),
    daily_price DECIMAL(10, 2) NOT NULL CHECK (daily_price > 0),
    mileage_km INTEGER NOT NULL CHECK (mileage_km >= 0),
    rating DECIMAL(3, 2) NOT NULL DEFAULT 0.0 CHECK (rating >= 0.0 AND rating <= 5.0),
    is_available BOOLEAN NOT NULL DEFAULT TRUE
);