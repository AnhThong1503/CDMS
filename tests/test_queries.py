PRODUCT = {"product_id": "sku-1", "name": "Green Tea", "price": 10, "stock": 5}


def test_read_product_and_history(client):
    client.post("/api/v1/webhook", json=PRODUCT)
    client.post("/api/v1/webhook", json={**PRODUCT, "stock": 4})

    product = client.get("/api/v1/products/sku-1").json()
    changes = client.get("/api/v1/changes?product_id=sku-1").json()

    assert product["stock"] == 4
    assert [c["change_type"] for c in changes] == ["UPDATED", "NEW"]


def test_unknown_product_returns_404(client):
    assert client.get("/api/v1/products/NOPE").status_code == 404
