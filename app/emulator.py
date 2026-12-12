import random

from faker import Faker
from fastapi import APIRouter, HTTPException

from app.schemas import ProductPayload

router = APIRouter(prefix="/emulator", tags=["Emulator (fake source)"])

# Fixed seeds: you get the same fake products after every restart.
fake = Faker()
fake.seed_instance(42)
rng = random.Random(42)


def make_product(number: int) -> ProductPayload:
    return ProductPayload(
        product_id=f"VTF-{number:05d}",
        name=fake.catch_phrase(),
        price=round(rng.uniform(1, 500), 2),
        stock=rng.randint(0, 500),
    )


# Kept in memory only. Edits are lost when the server restarts.
products = {p.product_id: p for p in map(make_product, range(1, 11))}


@router.get("/products", response_model=list[ProductPayload])
def list_fake_products():
    return list(products.values())


@router.put("/products/{product_id}", response_model=ProductPayload)
def replace_fake_product(product_id: str, payload: ProductPayload):
    key = product_id.upper()
    if key not in products:
        raise HTTPException(status_code=404, detail="Not in the emulator")
    products[key] = payload.model_copy(update={"product_id": key})
    return products[key]
