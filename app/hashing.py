import hashlib
import json


def snapshot(product) -> dict:
    """Works for a ProductPayload and for a Product database row."""
    return {
        "product_id": product.product_id,
        "name": product.name,
        "price": f"{product.price:.2f}",
        "stock": product.stock,
    }


def content_hash(data: dict) -> str:
    text = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
