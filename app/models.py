from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import JSON, Column, DateTime
from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Product(SQLModel, table=True):
    __tablename__ = "products"

    id: int | None = Field(default=None, primary_key=True)
    product_id: str = Field(max_length=64, unique=True)
    name: str = Field(max_length=200)
    price: Decimal = Field(max_digits=12, decimal_places=2)
    stock: int
    content_hash: str = Field(max_length=64)
    updated_at: datetime = Field(
        default_factory=utc_now, sa_type=DateTime(timezone=True)
    )


class ProductChange(SQLModel, table=True):
    __tablename__ = "product_changes"

    id: int | None = Field(default=None, primary_key=True)
    product_id: str = Field(
        max_length=64, foreign_key="products.product_id", index=True
    )
    change_type: str = Field(max_length=10)
    old_data: dict | None = Field(
        default=None, sa_column=Column(JSON(none_as_null=True))
    )
    new_data: dict = Field(sa_column=Column(JSON, nullable=False))
    source: str = Field(max_length=10)
    created_at: datetime = Field(
        default_factory=utc_now, sa_type=DateTime(timezone=True)
    )
