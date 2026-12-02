"""DatabaseDataSource: reads the tables users / products / checkout_info with SQL.

SQLite (built into Python) is used so the suite needs no database server; it is created
from ``test_data/seed.sql`` when the suite starts. The same SQL works on MySQL/PostgreSQL:
only ``_connect`` would change.
"""
from __future__ import annotations

import sqlite3
import threading
from pathlib import Path

from framework.data.dataset import Dataset
from framework.data.test_data_source import Record, TestDataSource


class DatabaseDataSource(TestDataSource):
    name = "database"

    def __init__(self, db_path: str, seed_script: Path) -> None:
        assert Path(seed_script).exists(), f"Seed script not found: {seed_script}"
        self._lock = threading.Lock()
        self._connection = self._connect(db_path)
        self._connection.executescript(Path(seed_script).read_text(encoding="utf-8"))
        self._connection.commit()

    @staticmethod
    def _connect(db_path: str) -> sqlite3.Connection:
        connection = sqlite3.connect(db_path, check_same_thread=False)
        connection.row_factory = sqlite3.Row
        return connection

    def query(self, sql: str, params: tuple = ()) -> list[Record]:
        with self._lock:
            rows = self._connection.execute(sql, params).fetchall()
        return [self.normalise(dict(row)) for row in rows]

    def get_all(self, dataset: Dataset) -> list[Record]:
        # Table name comes from the Dataset enum (never from user input), so it is safe here.
        return self.query(f"SELECT * FROM {dataset.table} ORDER BY rowid")

    def get(self, dataset: Dataset, key: str) -> Record:
        rows = self.query(f"SELECT * FROM {dataset.table} WHERE {dataset.key_field} = ?", (key,))
        if not rows:
            raise LookupError(f"No {dataset.name} record '{key}' in the database data source")
        return rows[0]
