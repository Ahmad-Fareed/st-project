"""CsvDataSource: one CSV file per dataset (users.csv, products.csv, checkout.csv)."""
from __future__ import annotations

import csv
from pathlib import Path

from framework.data.dataset import Dataset
from framework.data.test_data_source import Record, TestDataSource


class CsvDataSource(TestDataSource):
    name = "csv"

    def __init__(self, directory: Path) -> None:
        assert Path(directory).is_dir(), f"CSV directory not found: {directory}"
        self.directory = Path(directory)

    def get_all(self, dataset: Dataset) -> list[Record]:
        path = self.directory / dataset.csv_file
        assert path.exists(), f"CSV file not found: {path}"
        with path.open(newline="", encoding="utf-8") as handle:
            return [self.normalise(row) for row in csv.DictReader(handle)]
