"""Rebuild test_data/testdata.xlsx from the CSV files (keeps Excel and CSV identical).

    python scripts/create_test_data.py
"""
import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

ROOT = Path(__file__).resolve().parents[1] / "test_data"
SHEETS = {"Users": "users.csv", "Products": "products.csv", "Checkout": "checkout.csv"}

workbook = Workbook()
readme = workbook.active
readme.title = "README"
readme.append(["SauceDemo test data workbook"])
readme.append(["Each sheet is one dataset. Row 1 = field names. First column = record key."])
readme.append(["Add a row to add a test record; do not rename sheets or headers."])

for sheet_name, csv_name in SHEETS.items():
    sheet = workbook.create_sheet(sheet_name)
    with (ROOT / csv_name).open(newline="", encoding="utf-8") as handle:
        for row in csv.reader(handle):
            sheet.append(row)
    for cell in sheet[1]:
        cell.font = Font(bold=True)

workbook.save(ROOT / "testdata.xlsx")
print(f"Wrote {ROOT / 'testdata.xlsx'}")
