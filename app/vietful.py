import httpx

from app.schemas import ProductPayload


def fetch_products(
    base_url: str, transport: httpx.BaseTransport | None = None
) -> list[dict]:
    with httpx.Client(base_url=base_url, timeout=10, transport=transport) as client:
        response = client.get("/products")
        response.raise_for_status()
        return response.json()


def to_payload(raw: dict) -> ProductPayload:
    # For a real source with other field names, translate them here.
    return ProductPayload.model_validate(raw)
