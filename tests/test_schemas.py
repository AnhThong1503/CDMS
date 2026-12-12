import pytest
from pydantic import ValidationError

from app.hashing import content_hash, snapshot
from app.schemas import ProductPayload

GOOD = {"product_id": "sku-1", "name": " Green   Tea ", "price": 10, "stock": 5}


def test_input_is_normalized():
    product = ProductPayload.model_validate(GOOD)

    assert snapshot(product) == {
        "product_id": "SKU-1",
        "name": "Green Tea",
        "price": "10.00",
        "stock": 5,
    }


def test_same_content_gives_same_hash():
    first = ProductPayload.model_validate(GOOD)
    second = ProductPayload.model_validate(
        {"stock": "5", "price": "10.00", "name": "Green Tea", "product_id": "SKU-1"}
    )

    assert content_hash(snapshot(first)) == content_hash(snapshot(second))


@pytest.mark.parametrize(
    "bad_change",
    [
        {"stock": -1},
        {"price": -5},
        {"price": "abc"},
        {"price": "NaN"},
        {"product_id": "SKU 1"},
        {"name": "   "},
        {"color": "red"},
    ],
)
def test_bad_input_is_rejected(bad_change):
    with pytest.raises(ValidationError):
        ProductPayload.model_validate({**GOOD, **bad_change})
