# Test data

## Datasets

All sources hold the same three datasets with the same field names (`framework/data/dataset.py`):

| Dataset | Key | Fields | Used for |
|---|---|---|---|
| `USERS` | `username` | username, password, user_type, expected | login; `expected` = success / locked / failure |
| `PRODUCTS` | `product_name` | product_name, price, description | price checks against the live site |
| `CHECKOUT` | `id` | id, first_name, last_name, zip_code | checkout form |

## Sources

| Name in feature files | Class | Where the data is |
|---|---|---|
| `excel` | `ExcelDataSource` | `test_data/testdata.xlsx`: sheets `Users`, `Products`, `Checkout` (row 1 = headers) |
| `csv` | `CsvDataSource` | `test_data/users.csv`, `products.csv`, `checkout.csv` |
| `database` | `DatabaseDataSource` | SQLite, created from `test_data/seed.sql` at start-up (tables `users`, `products`, `checkout_info`) |
| `redis` | `RedisDataSource` | Redis hashes `testdata:<dataset>:<key>` + list `testdata:<dataset>:index`, seeded from Excel |

Settings are in `config/config.ini` (`excel_file`, `csv_directory`, `db_path`, `db_seed_script`, `redis_*`).

### Redis

* With a Redis server (`docker compose up -d redis`, or the CI service): data is written to it at start-up.
* Without one, `redis_fallback = fakeredis` uses an in-memory Redis, so the suite still runs.
  Set `redis_fallback = skip` (CI does this with `REDIS_FALLBACK=skip`) to skip Redis scenarios instead.

## How a step gets data

```python
user = context.data_source("database").get(Dataset.USERS, "standard_user")
context.login_page.login(user["username"], user["password"])
```

`context.data_source(name)` → `DataSourceFactory.get(name)` → cached instance of the right class.
Without a name the default source is used (`default_data_source`, or `pytest --data-source csv`).

## Adding data

* **A row**: add it to Excel and CSV (or run `python scripts/create_test_data.py` to rebuild Excel from
  CSV) and to `seed.sql`. The self-test `test_all_sources_hold_the_same_data_as_excel` fails if the
  sources disagree.
* **A source** (e.g. JSON):

```python
class JsonDataSource(TestDataSource):
    name = "json"
    def __init__(self, path): self.data = json.loads(Path(path).read_text())
    def get_all(self, dataset): return [self.normalise(r) for r in self.data[dataset.file_name]]

DataSourceFactory.register("json", lambda c: JsonDataSource(c.get_path("json_file")))
```

Then add `json` to the `SOURCE` regex in `tests/step_defs/data_source_steps.py` and use it in Examples.
