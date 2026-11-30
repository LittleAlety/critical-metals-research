import csv
import sys
try:
    import openpyxl
    from openpyxl import Workbook
except ImportError:
    print("ERROR: openpyxl not available")
    sys.exit(1)

# Read the CSV
csv_path = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\p01\LITERATURE_MATRIX.csv"
xlsx_path = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\p01\LITERATURE_MATRIX.xlsx"

wb = Workbook()
ws = wb.active
ws.title = "Literature Matrix"

with open(csv_path, 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    for row_idx, row in enumerate(reader, 1):
        for col_idx, value in enumerate(row, 1):
            ws.cell(row=row_idx, column=col_idx, value=value)

wb.save(xlsx_path)
print(f"Created {xlsx_path} with {row_idx} rows")
