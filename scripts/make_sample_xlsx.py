from openpyxl import Workbook

workbook = Workbook()
sheet = workbook.active
sheet.append(["product_id", "name", "price", "stock"])
sheet.append(["SAMPLE-001", "Brown Rice 5kg", 129.5, 42])
sheet.append(["SAMPLE-002", "Green Tea 100g", 58, 18])
sheet.append(["SAMPLE-003", "Row with missing stock", 19.95, None])
workbook.save("sample_products.xlsx")
print("Created sample_products.xlsx")
