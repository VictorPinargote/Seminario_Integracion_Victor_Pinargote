# app/presentation/api/schemas/products.py
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.presentation.api.schemas.categories import CategoryOut


class ProductSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    price: Decimal
    stock: int
    is_active: bool
    image_url: str | None = None


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    price: Decimal
    price_with_tax: float
    stock: int
    in_stock: bool
    is_active: bool
    category: CategoryOut
    image_url: str | None = None
    created_at: datetime
    updated_at: datetime


class ProductCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "name": "Teclado mecánico",
                    "description": "Teclado con distribución en español",
                    "price": "49.99",
                    "stock": 20,
                    "is_active": True,
                    "category_id": 1,
                }
            ]
        }
    )

    name: str = Field(max_length=200)
    description: str = ""
    price: Decimal = Field(max_digits=10, decimal_places=2)
    stock: int = 0
    is_active: bool = True
    category_id: int


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=200)
    description: str | None = None
    price: Decimal | None = Field(default=None, max_digits=10, decimal_places=2)
    stock: int | None = None
    is_active: bool | None = None
    category_id: int | None = None


class ProductPut(BaseModel):
    name: str = Field(max_length=200)
    description: str
    price: Decimal = Field(max_digits=10, decimal_places=2)
    stock: int
    is_active: bool
    category_id: int


class ProductStatsOut(BaseModel):
    total_active: int
    total_inactive: int
    out_of_stock: int
    avg_price: float | None
    max_price: Decimal | None
    min_price: Decimal | None
    total_stock: int
