def test_emulator_lists_and_updates(client):
    products = client.get("/emulator/products").json()
    assert len(products) == 10

    original = products[0]
    changed = {**original, "stock": original["stock"] + 1}
    url = f"/emulator/products/{original['product_id']}"
    try:
        assert client.put(url, json=changed).json()["stock"] == changed["stock"]
    finally:
        client.put(url, json=original)  # put it back for other tests
