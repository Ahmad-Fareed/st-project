"""RedisDataSource: each record is a Redis hash, each dataset has an index set.

    testdata:users:index              -> {standard_user, locked_out_user, ...}
    testdata:users:standard_user      -> {username: ..., password: ..., expected: ...}
"""
from __future__ import annotations

import logging

import redis
from redis.backoff import NoBackoff
from redis.retry import Retry

from framework.data.dataset import Dataset
from framework.data.test_data_source import DataSourceUnavailableError, Record, TestDataSource

log = logging.getLogger(__name__)


class RedisDataSource(TestDataSource):
    name = "redis"
    PREFIX = "testdata"

    def __init__(self, host: str, port: int, password: str | None, timeout: float,
                 fallback: str = "fakeredis", seed_from: TestDataSource | None = None) -> None:
        self.mode = "server"
        self.client = redis.Redis(host=host, port=port, password=password or None,
                                  socket_connect_timeout=timeout, socket_timeout=timeout,
                                  retry=Retry(NoBackoff(), 0),  # fail fast when no server runs
                                  decode_responses=True)
        try:
            assert self.client.ping(), "Redis did not answer PING"
        except (redis.exceptions.RedisError, OSError, AssertionError) as error:
            if fallback != "fakeredis":
                raise DataSourceUnavailableError(
                    f"Redis is not available in this environment ({host}:{port}): {error}") from error
            import fakeredis  # only needed when no real server is running
            log.warning("No Redis server at %s:%s, using in-memory fakeredis instead", host, port)
            self.client = fakeredis.FakeRedis(decode_responses=True)
            self.mode = "fakeredis (in-memory)"

        if seed_from is not None:
            self.seed(seed_from)

    def _index_key(self, dataset: Dataset) -> str:
        return f"{self.PREFIX}:{dataset.redis_name}:index"

    def _record_key(self, dataset: Dataset, key: str) -> str:
        return f"{self.PREFIX}:{dataset.redis_name}:{key}"

    def seed(self, source: TestDataSource) -> None:
        """Copy every dataset from another source (Excel by default) into Redis."""
        for dataset in Dataset:
            records = source.get_all(dataset)
            pipe = self.client.pipeline()
            pipe.delete(self._index_key(dataset))
            for record in records:
                key = record[dataset.key_field]
                pipe.delete(self._record_key(dataset, key))
                pipe.hset(self._record_key(dataset, key), mapping=record)
                pipe.rpush(self._index_key(dataset), key)
            pipe.execute()
            stored = self.client.llen(self._index_key(dataset))
            assert stored == len(records), f"Redis seeded {stored} {dataset.name} records, expected {len(records)}"

    def get_all(self, dataset: Dataset) -> list[Record]:
        keys = self.client.lrange(self._index_key(dataset), 0, -1)
        return [self.get(dataset, key) for key in keys]

    def get(self, dataset: Dataset, key: str) -> Record:
        record = self.client.hgetall(self._record_key(dataset, key))
        if not record:
            raise LookupError(f"No {dataset.name} record '{key}' in Redis")
        return self.normalise(record)
