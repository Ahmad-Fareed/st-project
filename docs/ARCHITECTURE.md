# Architecture and design decisions

## 1. Layers

```
┌──────────────────────────────────────────────────────────────────────────┐
│ tests/features/*.feature      Gherkin: WHAT is tested (business language)  │
├──────────────────────────────────────────────────────────────────────────┤
│ tests/test_*.py               scenarios("x.feature") → pytest tests        │
│ tests/step_defs/*_steps.py    Given/When/Then functions: glue only          │
├──────────────────────────────────────────────────────────────────────────┤
│ framework/context             TestContext: one per scenario, page objects  │
├───────────────────────────────┬──────────────────────────────────────────┤
│ framework/pages               │ framework/data                            │
│ BasePage + 7 Page Objects     │ TestDataSource + Excel/CSV/DB/Redis       │
│ + HeaderComponent             │ + DataSourceFactory + Dataset             │
├───────────────────────────────┴──────────────────────────────────────────┤
│ framework/driver              BrowserFactory, BrowserName, NetworkOptimizer│
│ framework/config              ConfigReader (CLI > env > config.ini)        │
│ framework/utils               ScenarioLogger, AllureHelper, PriceParser    │
├──────────────────────────────────────────────────────────────────────────┤
│ conftest.py                   fixtures + hooks (browser, context, Allure)  │
└──────────────────────────────────────────────────────────────────────────┘
```

Rule: a layer only uses the layers **below** it. Feature files contain no code. Step definitions contain
no locators. Page objects know nothing about Gherkin.

## 2. Execution flow of one scenario

| # | What happens | Where |
|---|---|---|
| 1 | `pytest` starts, reads `pytest.ini` (features dir, markers, `--alluredir`) | `pytest.ini` |
| 2 | Root `conftest.py` loads every step module through `pytest_plugins`; `pytest_configure` passes `--browser`, `--headed`... to `ConfigReader` | `conftest.py` |
| 3 | `tests/test_login.py` calls `scenarios("login.feature")`. pytest-bdd parses the feature and creates one test per Scenario / Examples row; tags become pytest markers | `tests/test_*.py` |
| 4 | Session fixture `browser_factory` launches Playwright and the browser **once** | `conftest.py` → `BrowserFactory.start()` |
| 5 | Function fixture `context` creates a fresh `BrowserContext` + `Page`, starts tracing, wraps everything in a `TestContext` object | `conftest.py` → `TestContext` |
| 6 | For each Gherkin line, pytest-bdd finds the step function whose pattern matches, extracts the parameters and calls it with `context` | `tests/step_defs/*.py` |
| 7 | The step calls a Page Object method (`context.login_page.login(...)`); the method uses Playwright and asserts with `expect()` | `framework/pages/*.py` |
| 8 | If a step fails, the hook `pytest_bdd_step_error` attaches a screenshot and the URL to that step in Allure | `conftest.py` |
| 9 | Teardown: a failed test gets its trace (and video) attached; every test gets its scenario log; the context is closed | `conftest.py` |
| 10 | `pytest_sessionfinish` writes `environment.properties`, `categories.json` and `executor.json` for Allure | `conftest.py` |

## 3. Design decisions (and why)

| Decision | Why |
|---|---|
| **Page Object Model**: one class per screen, locators defined once in `__init__` | When the UI changes, we fix one line in one class and every test is fixed. Tests read like the business flow, not like CSS selectors. |
| **Assertions inside page objects** (`assert_loaded`, `assert_error_contains`...) and **every action checks its own result** | Each check is written once and reused. A step can't silently "pass" without verifying anything. Failures point at the exact page and element. |
| **`BasePage` abstract class** with abstract `assert_loaded()` | Shared behaviour (open, heading, URL, title, header) is inherited. Python enforces that every page says how to recognise itself. |
| **`HeaderComponent`** (component object) | The header appears on every logged-in page; composition avoids copying its locators into 6 classes. |
| **`TestContext`** object passed to every step | Steps get page objects through one object (`context.cart_page`). Pages are created lazily, once per scenario, and scenario state (e.g. products added) is shared safely between steps. |
| **Playwright `expect()`** for UI assertions | Auto-waits and retries until the condition holds or the timeout ends, so no `sleep()` and no flaky timing. Plain `assert` is used for computed values (sorting, totals). |
| **pytest-bdd** as the BDD tool | Real Gherkin (Feature, Background, Scenario Outline, Examples, tags, data tables) on top of pytest, so we keep pytest fixtures, markers, xdist and plugins. |
| **Steps shared across features** (`pytest_plugins` in root conftest) | "I am logged in as ..." is written once and used by 5 features. |
| **Strategy pattern for data** (`TestDataSource` + 4 implementations) | Steps don't care where data comes from. The feature file names the source; adding JSON/API = one new class + one `register()` line. |
| **Factory pattern** (`BrowserFactory`, `DataSourceFactory`) | Creation logic lives in one place; callers just say "firefox" or "redis". |
| **Singleton `ConfigReader`** with priority CLI > env > file | One consistent configuration everywhere; CI changes settings with env vars, people with CLI flags, no file edits. |
| **Expected results stored in the data** (`expected` column) | Adding a user row to Excel adds a test case with zero code changes: true data-driven testing. |
| **Redis seeded from Excel** | One source of truth; Redis tests don't need a separate seed file. |
| **fakeredis fallback** | The suite runs on any laptop without Docker; CI uses a real Redis service (`REDIS_FALLBACK=skip`). |
| **SQLite** for the database source | Built into Python, no server needed; `seed.sql` is standard SQL that also runs on MySQL/PostgreSQL. |
| **New `BrowserContext` per scenario, one browser per session** | Full isolation (cookies, cart) with fast start-up. Tests can run in parallel (`-n 4`). |
| **`NetworkOptimizer`** caches static assets, blocks telemetry | On slow networks every new context re-downloaded the same JS bundle; caching immutable files made runs stable. Isolation is kept. |
| **Allure via allure-pytest-bdd** | Shows Gherkin steps, tags, parameters, and our attachments: screenshots, traces, logs. |
| **Tags → markers** (`@Smoke`, `@Login`, `@Excel`...) registered with `--strict-markers` | Select any subset (`-m "Smoke and not Negative"`); typos in tags fail fast. |

## 4. Class diagram (simplified)

```
BasePage (ABC)  ── has-a ──> HeaderComponent
  ├── LoginPage
  ├── ProductsPage
  ├── ProductDetailsPage
  ├── CartPage
  ├── CheckoutInformationPage
  ├── CheckoutOverviewPage
  └── CheckoutCompletePage

TestDataSource (ABC)                DataSourceFactory ──creates──> TestDataSource
  ├── ExcelDataSource               Dataset (Enum): USERS, PRODUCTS, CHECKOUT
  ├── CsvDataSource
  ├── DatabaseDataSource
  └── RedisDataSource ──seeded from──> ExcelDataSource

TestContext ── has ──> Page, BrowserContext, ConfigReader, ScenarioLogger, page objects
BrowserFactory ── uses ──> BrowserName (Enum), NetworkOptimizer, ConfigReader
```

## 5. Extending the framework

| To add... | Do this |
|---|---|
| a scenario | write Gherkin in a `.feature` file; reuse existing steps |
| a step | add a function in `tests/step_defs/` that calls page-object methods |
| a page | subclass `BasePage`, set `URL_PATH`, define locators + `assert_loaded()`, add a property in `TestContext` |
| a browser | add a value to `BrowserName` (and a branch in `BrowserFactory.start()` if it needs special launch options) |
| a data source | subclass `TestDataSource`, implement `get_all()`, call `DataSourceFactory.register("name", builder)` |
| a test data row | add a row to Excel/CSV/`seed.sql`; scenarios that loop over a source pick it up automatically |
