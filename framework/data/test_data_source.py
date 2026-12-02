"""TestDataSource: the interface (abstract base class) every data source implements."""
from __future__ import annotations

from abc import ABC, abstractmethod

from framework.data.dataset import Dataset

Record = dict[str, str]


class DataSourceUnavailableError(RuntimeError):
    """The source exists but cannot be reached here (e.g. no Redis server). Tests skip."""


class TestDataSource(ABC):
    """Strategy pattern: steps ask for data through this interface and do not care whether
    it comes from Excel, CSV, a database or Redis. A new source = a new subclass."""

    __test__ = False  # tell pytest this is not a test class

    name: str = "abstract"

    @abstractmethod
    def get_all(self, dataset: Dataset) -> list[Record]:
        """Every record of a dataset, as dicts of strings."""

    def get(self, dataset: Dataset, key: str) -> Record:
        """One record by its key field (username / product_name / id)."""
        for record in self.get_all(dataset):
            if record.get(dataset.key_field) == key:
                return record
        raise LookupError(f"No {dataset.name} record '{key}' in the {self.name} data source")

    @staticmethod
    def normalise(record: dict) -> Record:
        """All sources return strings: None -> "", 29.99 -> "29.99", 12345.0 -> "12345"."""
        clean: Record = {}
        for field, value in record.items():
            if value is None:
                clean[str(field)] = ""
            elif isinstance(value, float) and value.is_integer() and str(field) != "price":
                clean[str(field)] = str(int(value))
            else:
                clean[str(field)] = str(value).strip()
        return clean
