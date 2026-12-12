from io import BytesIO
from zipfile import BadZipFile

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

REQUIRED = ("product_id", "name", "price", "stock")


class ExcelError(ValueError):
    """The whole file is unusable."""


def read_rows(content: bytes) -> list[tuple[int, dict]]:
    """Return (excel_row_number, raw_values) for every non-empty row."""
    try:
        workbook = load_workbook(BytesIO(content), read_only=True, data_only=True)
    except (BadZipFile, InvalidFileException, KeyError, OSError, ValueError) as exc:
        raise ExcelError("Not a readable .xlsx file") from exc

    try:
        rows = workbook.active.iter_rows(values_only=True)
        header = [str(cell or "").strip().lower() for cell in next(rows, ())]
        missing = [name for name in REQUIRED if name not in header]
        if missing:
            raise ExcelError(f"Missing columns: {', '.join(missing)}")

        result = []
        for number, values in enumerate(rows, start=2):
            if all(value is None or str(value).strip() == "" for value in values):
                continue
            row = dict(zip(header, values))
            raw = {name: row.get(name) for name in REQUIRED}
            # Excel stores IDs like 1001 as numbers, so turn them into text.
            product_id = raw["product_id"]
            if isinstance(product_id, float) and product_id.is_integer():
                product_id = int(product_id)
            if product_id is not None:
                raw["product_id"] = str(product_id)
            result.append((number, raw))
        return result
    finally:
        workbook.close()
