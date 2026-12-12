from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProductPayload(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    product_id: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    stock: int = Field(ge=0, le=2_147_483_647)

    @field_validator("product_id")
    @classmethod
    def clean_product_id(cls, value: str) -> str:
        if any(char.isspace() for char in value):
            raise ValueError("product_id cannot contain spaces")
        return value.upper()

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        return " ".join(value.split())

    @field_validator("price", mode="before")
    @classmethod
    def round_price(cls, value: object) -> Decimal:
        try:
            return Decimal(str(value)).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
        except InvalidOperation as exc:
            raise ValueError("price must be a number") from exc
