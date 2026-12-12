from typing import Literal

from pydantic import BaseModel
from sqlalchemy import Engine
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.hashing import content_hash, snapshot
from app.models import Product, ProductChange, utc_now
from app.schemas import ProductPayload


class IngestResult(BaseModel):
    status: Literal["NEW", "UPDATED", "UNCHANGED"]
    product: dict
    change_id: int | None = None


def ingest_product(
    engine: Engine, payload: ProductPayload, source: str
) -> IngestResult:
    try:
        return _ingest_once(engine, payload, source)
    except IntegrityError:
        # Two requests inserted the same new product at the same moment.
        # The loser tries again and now finds the winner's row.
        return _ingest_once(engine, payload, source)


def _ingest_once(
    engine: Engine, payload: ProductPayload, source: str
) -> IngestResult:
    data = snapshot(payload)
    new_hash = content_hash(data)

    # One transaction: commit when the block ends, roll back on any error.
    with Session(engine) as session, session.begin():
        product = session.exec(
            select(Product)
            .where(Product.product_id == payload.product_id)
            .with_for_update()  # lock the row until we commit
        ).first()

        if product and product.content_hash == new_hash:
            return IngestResult(status="UNCHANGED", product=data)

        if product is None:
            status, old_data = "NEW", None
            product = Product(**payload.model_dump(), content_hash=new_hash)
        else:
            status, old_data = "UPDATED", snapshot(product)
            product.name = payload.name
            product.price = payload.price
            product.stock = payload.stock
            product.content_hash = new_hash
            product.updated_at = utc_now()

        session.add(product)
        session.flush()  # the product must exist before its history row

        change = ProductChange(
            product_id=payload.product_id,
            change_type=status,
            old_data=old_data,
            new_data=data,
            source=source,
        )
        session.add(change)
        session.flush()  # the database assigns change.id here
        result = IngestResult(status=status, product=data, change_id=change.id)

    return result
