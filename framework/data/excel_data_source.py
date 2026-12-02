"""ExcelDataSource: one sheet per dataset in testdata.xlsx, first row = field names."""
from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

from framework.data.dataset import Dataset
from framework.data.test_data_source import Record, TestDataSource


class ExcelDataSource(TestDataSource):
    name = "excel"

    def __init__(self, file_path: Path) -> None:
        assert Path(file_path).exists(), f"Excel file not found: {file_path}"
        self.file_path = Path(file_path)
        self._cache: dict[Dataset, list[Record]] = {}

    def get_all(self, dataset: Dataset) -> list[Record]:
        if dataset not in self._cache:
            workbook = load_workbook(self.file_path, read_only=True, data_only=True)
            try:
                assert dataset.excel_sheet in workbook.sheetnames, \
                    f"Sheet '{dataset.excel_sheet}' not found in {self.file_path.name}"
                rows = list(workbook[dataset.excel_sheet].iter_rows(values_only=True))
            finally:
                workbook.close()
            assert rows, f"Sheet '{dataset.excel_sheet}' is empty"
            headers = [str(h).strip() for h in rows[0] if h is not None]
            records = [
                self.normalise(dict(zip(headers, row)))
                for row in rows[1:]
                if row and any(cell not in (None, "") for cell in row)
            ]
            self._cache[dataset] = records
        return self._cache[dataset]
