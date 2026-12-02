"""DataSourceFactory: turns a name from a feature file ("excel", "redis"...) into a data source."""
from __future__ import annotations

import threading
from typing import Callable

from framework.config import ConfigReader
from framework.data.csv_data_source import CsvDataSource
from framework.data.database_data_source import DatabaseDataSource
from framework.data.excel_data_source import ExcelDataSource
from framework.data.redis_data_source import RedisDataSource
from framework.data.test_data_source import TestDataSource


class DataSourceFactory:
    """Factory + registry. Each source is created once and reused (they are read-only).

    Add a new source (e.g. JSON or an API) without touching any step:
        DataSourceFactory.register("json", lambda config: JsonDataSource(...))
    """

    _builders: dict[str, Callable[[ConfigReader], TestDataSource]] = {}
    _instances: dict[str, TestDataSource] = {}
    _lock = threading.RLock()  # re-entrant: the Redis builder asks the factory for Excel

    @classmethod
    def register(cls, name: str, builder: Callable[[ConfigReader], TestDataSource]) -> None:
        cls._builders[name.lower()] = builder

    @classmethod
    def get(cls, name: str | None = None) -> TestDataSource:
        config = ConfigReader()
        key = (name or config.default_data_source).strip().lower()
        if key not in cls._builders:
            raise ValueError(f"Unknown data source '{key}'. Known: {', '.join(sorted(cls._builders))}")
        with cls._lock:
            if key not in cls._instances:
                cls._instances[key] = cls._builders[key](config)
            source = cls._instances[key]
        assert source.name == key, f"Factory returned '{source.name}' for '{key}'"
        return source

    @classmethod
    def available(cls) -> list[str]:
        return sorted(cls._builders)

    @classmethod
    def reset(cls) -> None:
        cls._instances.clear()


DataSourceFactory.register("excel", lambda c: ExcelDataSource(c.get_path("excel_file")))
DataSourceFactory.register("csv", lambda c: CsvDataSource(c.get_path("csv_directory")))
DataSourceFactory.register("database", lambda c: DatabaseDataSource(c.get("db_path", ":memory:"),
                                                                     c.get_path("db_seed_script")))
DataSourceFactory.register("redis", lambda c: RedisDataSource(
    host=c.get("redis_host", "localhost"),
    port=c.get_int("redis_port", 6379),
    password=c.get("redis_password"),
    timeout=float(c.get("redis_timeout_seconds", "2")),
    fallback=c.get("redis_fallback", "fakeredis"),
    seed_from=DataSourceFactory.get("excel") if c.get_bool("redis_seed_from_excel", True) else None,
))
