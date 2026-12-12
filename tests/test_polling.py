import httpx

from app.polling import poll_once
from app.vietful import fetch_products

ROW = {"product_id": "VTF-1", "name": "Rice", "price": "25.00", "stock": 30}


def test_polling_twice_and_skipping_bad_rows(engine):
    def fake_fetch(base_url):
        return [ROW, {"product_id": "BROKEN"}]

    first = poll_once(engine, fetch=fake_fetch)
    second = poll_once(engine, fetch=fake_fetch)

    assert first == {"NEW": 1, "UPDATED": 0, "UNCHANGED": 0, "FAILED": 1}
    assert second == {"NEW": 0, "UPDATED": 0, "UNCHANGED": 1, "FAILED": 1}


def test_adapter_calls_the_products_url():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/emulator/products"
        return httpx.Response(200, json=[ROW])

    transport = httpx.MockTransport(handler)

    assert fetch_products("http://source/emulator", transport) == [ROW]
