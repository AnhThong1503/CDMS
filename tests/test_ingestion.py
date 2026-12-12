from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import event
from sqlmodel import Session, select

from app.ingestion import ingest_product
from app.models import Product, ProductChange
from app.schemas import ProductPayload

TEA = ProductPayload(product_id="SKU-1", name="Green Tea", price=10, stock=5)


def all_rows(engine, model):
    with Session(engine) as session:
        return session.exec(select(model)).all()


def test_new_then_unchanged_then_updated(engine):
    assert ingest_product(engine, TEA, "webhook").status == "NEW"
    assert ingest_product(engine, TEA, "webhook").status == "UNCHANGED"

    dearer = TEA.model_copy(update={"price": 12})
    assert ingest_product(engine, dearer, "webhook").status == "UPDATED"

    changes = all_rows(engine, ProductChange)
    assert [c.change_type for c in changes] == ["NEW", "UPDATED"]
    assert changes[1].old_data["price"] == "10.00"
    assert changes[1].new_data["price"] == "12.00"


def test_failed_history_insert_rolls_back_the_product(engine):
    def explode(mapper, connection, target):
        raise RuntimeError("history failed")

    event.listen(ProductChange, "before_insert", explode)
    try:
        with pytest.raises(RuntimeError):
            ingest_product(engine, TEA, "webhook")
    finally:
        event.remove(ProductChange, "before_insert", explode)

    assert all_rows(engine, Product) == []


def test_same_new_product_at_the_same_time(engine):
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(
            pool.map(lambda _: ingest_product(engine, TEA, "webhook"), range(5))
        )

    assert sorted(r.status for r in results) == ["NEW"] + ["UNCHANGED"] * 4
    assert len(all_rows(engine, ProductChange)) == 1
