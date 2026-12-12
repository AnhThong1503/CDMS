PRODUCT = {"product_id": "sku-1", "name": "Green Tea", "price": 10, "stock": 5}


def test_sending_twice_does_not_duplicate(client):
    first = client.post("/api/v1/webhook", json=PRODUCT)
    second = client.post("/api/v1/webhook", json=PRODUCT)

    assert first.json()["status"] == "NEW"
    assert second.json()["status"] == "UNCHANGED"


def test_bad_request_returns_422(client):
    response = client.post("/api/v1/webhook", json={**PRODUCT, "stock": -1})

    assert response.status_code == 422
