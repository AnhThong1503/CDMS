from io import BytesIO

from openpyxl import Workbook


def make_xlsx(*rows) -> bytes:
    workbook = Workbook()
    for row in rows:
        workbook.active.append(list(row))
    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def upload(client, content, name="products.xlsx"):
    return client.post("/api/v1/upload", files={"file": (name, content)})


def test_good_rows_are_saved_and_bad_rows_reported(client):
    content = make_xlsx(
        ("product_id", "name", "price", "stock"),
        ("A-1", "Rice", 5, 10),
        ("A-2", "Tea", 3, None),
        (1001, "Numeric id", 1, 1),
    )

    body = upload(client, content).json()

    assert body["counts"] == {"NEW": 2, "UPDATED": 0, "UNCHANGED": 0}
    assert [error["row"] for error in body["row_errors"]] == [3]


def test_broken_files_return_400(client):
    assert upload(client, b"not excel").status_code == 400
    assert upload(client, b"x", name="a.csv").status_code == 400
    assert upload(client, make_xlsx(("name",))).status_code == 400
