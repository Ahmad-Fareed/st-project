# SauceDemo Web UI Test Automation Framework (Python)

[![CI](https://github.com/Ahmad-Fareed/st-project/actions/workflows/ci.yml/badge.svg)](https://github.com/Ahmad-Fareed/st-project/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-blue) ![Playwright](https://img.shields.io/badge/Playwright-1.65-green) ![pytest-bdd](https://img.shields.io/badge/pytest--bdd-9-brightgreen) ![Allure](https://img.shields.io/badge/report-Allure-orange)

A Behaviour-Driven test automation framework for the web UI of [SauceDemo](https://www.saucedemo.com),
written in **Python** with **Playwright**, **pytest-bdd (Gherkin)** and **Allure**.
Test data is read at runtime from **Excel, CSV, a database (SQLite) and Redis**. Every merge to
`main` runs the full suite on **Chromium, Firefox and WebKit** in GitHub Actions.

> Software Testing, Project Phase 2: Web UI Test Automation Framework. Group: **23F3008, 23F3029**

---

## Contents
1. [What the framework does](#what-the-framework-does)
2. [Tech stack](#tech-stack)
3. [Quick start](#quick-start)
4. [Running tests](#running-tests)
5. [How a test flows through the code](#how-a-test-flows-through-the-code)
6. [Reports](#reports)
7. [Project structure](#project-structure)
8. [Documentation](#documentation)
9. [Team and workflow](#team-and-workflow)

## What the framework does

| Requirement (assignment PDF) | How it is met |
|---|---|
| 1. Web UI automation, different browsers and platforms | Playwright: `chromium`, `firefox`, `webkit`, `chrome`, `msedge`; Windows / macOS / Linux; headless or headed |
| 1. Modular and scalable | Layers: config → driver → pages → data → context → steps → features. Parallel runs with `-n 4` |
| 2. Gherkin + BDD tool | pytest-bdd: 6 `.feature` files with Background, Scenario, Scenario Outline, Examples, data tables, tags |
| 2. Scenario Outline / data-driven | 10 Scenario Outlines (+21 plain Scenarios); inline Examples **and** data read from Excel/CSV/DB/Redis |
| 3. Reporting (Allure) | allure-pytest-bdd: every Gherkin step, pass/fail, screenshots, traces, logs, environment, categories |
| 4. Data sources: Excel, Database, Redis | `ExcelDataSource`, `CsvDataSource`, `DatabaseDataSource`, `RedisDataSource` behind one `TestDataSource` interface |
| 5. Page Object Model | 7 page classes + 1 component, all extend `BasePage`; locators, actions and assertions live in the page classes |
| 6. Example test cases | Login, search/sort, cart, checkout, form validation, UI checks, data sources: **31 scenarios = 59 test cases per browser** + 41 self-tests |
| 7. GitHub + workflows | CI on every push / PR / merge, browser matrix, Allure report on Pages, auto-merge, templates, Dependabot |
| 8. Documentation | This README + `docs/` (architecture, run guide, writing tests, data, CI, GitHub guide, Roman Urdu guide) |

**Assertions everywhere:** every step ends with an assertion. Most assertions are inside Page Object
methods (`assert_loaded()`, `assert_error_contains()`...). Action methods also check their own effect:
`enter_username()` checks the field value, and `add_to_cart()` checks that the button changed to *Remove*.

The full mapping is in [docs/REQUIREMENTS_TRACEABILITY.md](docs/REQUIREMENTS_TRACEABILITY.md).

## Tech stack

| Concern | Tool |
|---|---|
| Language | Python 3.12 |
| Browser automation | Playwright for Python (sync API) |
| BDD / Gherkin | pytest-bdd 9 |
| Test runner | pytest 9 (+ pytest-xdist for parallel runs, pytest-rerunfailures) |
| Assertions | Playwright `expect()` (auto-waiting) + Python `assert` |
| Reporting | Allure (allure-pytest-bdd) |
| Test data | openpyxl (Excel), csv, sqlite3 (database), redis-py (+ fakeredis fallback) |
| CI/CD | GitHub Actions, GitHub Pages |

## Quick start

Prerequisites: **Python 3.10+** and Git. Optional: Docker (real Redis), Node.js + Java 17 (Allure HTML report).

```bash
git clone https://github.com/Ahmad-Fareed/st-project.git
cd st-project

python -m venv .venv
# Windows:  .venv\Scripts\activate        macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium firefox webkit

pytest                      # run everything
```

Step-by-step instructions with screenshots of what to expect are in **[docs/RUN_GUIDE.md](docs/RUN_GUIDE.md)**.

## Running tests

| Goal | Command |
|---|---|
| Everything | `pytest` |
| Faster (4 parallel workers) | `pytest -n 4` |
| Smoke tests only | `pytest -m Smoke` |
| One feature | `pytest -m Checkout` or `pytest tests/test_checkout.py` |
| Tag expression | `pytest -m "Login and not Negative"` |
| Another browser | `pytest --browser firefox` (`chromium`, `firefox`, `webkit`, `chrome`, `msedge`) |
| Watch the browser | `pytest --headed --slow-mo 500 -m Smoke` |
| Framework self-tests (no browser) | `pytest -m selftest` |
| Re-run only last failures | `pytest --lf` |
| Retry flaky tests | `pytest --reruns 1` |
| Default data source | `pytest --data-source database` |

Every key in `config/config.ini` can also be set as an environment variable (`BROWSER=webkit`, `HEADLESS=false`...).

## How a test flows through the code

```
tests/features/login.feature           Scenario: Standard user logs in successfully
        │  (Gherkin line)                 When I login with username "standard_user" and password "secret_sauce"
        ▼
tests/test_login.py                     scenarios("login.feature")   → one pytest test per scenario
        ▼
tests/step_defs/login_steps.py          @when(parsers.re(r'I login with username "(?P<username>...)" ...'))
        │  (step function)              def login_with(context, username, password):
        │                                   context.login_page.login(username, password)
        ▼
framework/context/test_context.py       context.login_page → creates LoginPage(page) once per scenario
        ▼
framework/pages/login_page.py           LoginPage.login() → enter_username() → fill + expect(...).to_have_value()
        ▼
Playwright                              drives the real browser
```

`conftest.py` holds the fixtures and hooks (like Cucumber hooks). It starts the browser and gives every
scenario a fresh `context`. When a step fails, it attaches a screenshot and a trace to Allure.

## Reports

```bash
npx allure-commandline serve allure-results     # build + open the report (needs Node.js and Java)
# or, with the Allure CLI installed:  allure serve allure-results
```

Every scenario shows its Gherkin steps, tags, severity, the `browser` parameter and a **Scenario log**.
A failed scenario also has a **screenshot**, the **URL** and a **Playwright trace** (open it at
<https://trace.playwright.dev>). An example report is committed in [docs/report/](docs/report/).
CI publishes the merged report of all browsers on GitHub Pages after every merge to `main`.

## Project structure

```
.
├── .github/
│   ├── workflows/ci.yml            CI: lint + self-tests → browser matrix → Allure report → Pages
│   ├── workflows/auto-merge.yml    merges PRs labelled "automerge" when CI is green
│   ├── ISSUE_TEMPLATE/, PULL_REQUEST_TEMPLATE.md, CODEOWNERS, dependabot.yml
├── config/config.ini               all settings (browser, URL, timeouts, data sources)
├── framework/
│   ├── config/config_reader.py     ConfigReader (Singleton): CLI > env var > config.ini
│   ├── driver/browser_factory.py   BrowserFactory (Factory) + BrowserName enum
│   ├── driver/network_optimizer.py caches static JS/CSS, blocks telemetry
│   ├── pages/                      Page Objects: BasePage, LoginPage, ProductsPage, ...
│   │   └── components/             HeaderComponent (shared by every logged-in page)
│   ├── data/                       Dataset enum, TestDataSource + Excel/CSV/Database/Redis, DataSourceFactory
│   ├── context/test_context.py     TestContext: one per scenario, hands out page objects
│   └── utils/                      ScenarioLogger, AllureHelper, PriceParser
├── tests/
│   ├── features/*.feature          Gherkin scenarios
│   ├── step_defs/*_steps.py        step definitions (Given / When / Then)
│   ├── test_*.py                   bind each feature file to pytest: scenarios("x.feature")
│   └── unit/                       framework self-tests (no browser)
├── test_data/                      testdata.xlsx, *.csv, seed.sql, allure_categories.json
├── docs/                           documentation, presentation, example report
├── conftest.py                     fixtures + hooks (browser, context, screenshots, Allure)
├── pytest.ini                      pytest settings + registered tags
├── requirements.txt
├── docker-compose.yml              optional local Redis
└── run_tests.bat / run_tests.sh    one-command setup + run
```

## Documentation

| Document | What it covers |
|---|---|
| [docs/BEGINNER_GUIDE.md](docs/BEGINNER_GUIDE.md) | **Start here if you are new**: understand and test the whole project from zero, with exercises |
| [docs/RUN_GUIDE.md](docs/RUN_GUIDE.md) | Install and run the project step by step, troubleshooting |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Layers, execution flow, and **why** each design decision was made |
| [docs/WRITING_TESTS.md](docs/WRITING_TESTS.md) | Adding a test: feature → steps → page object, tags, data-driven tests |
| [docs/TEST_DATA.md](docs/TEST_DATA.md) | Excel, CSV, database and Redis sources; adding a new source |
| [docs/CI_CD.md](docs/CI_CD.md) | What the workflows run and when; GitHub Pages and auto-merge setup |
| [docs/GITHUB_GUIDE.md](docs/GITHUB_GUIDE.md) | Branching, commits, pull requests, reviews, issues, project board |
| [docs/REQUIREMENTS_TRACEABILITY.md](docs/REQUIREMENTS_TRACEABILITY.md) | Each assignment requirement → where it is implemented |
| [docs/CODE_GUIDE_ROMAN_URDU.md](docs/CODE_GUIDE_ROMAN_URDU.md) | Poora code Roman Urdu mein samjhaya gaya hai (viva preparation) |
| [docs/presentation/](docs/presentation/) | Presentation slides (link + how to download as .pptx / PDF) |
| [docs/report/](docs/report/) | Example Allure report from a real run (open `index.html`) |

## Team and workflow

| Member | Roll no. | Main areas |
|---|---|---|
| Chaudhry Daniyal Haider ([@daniyal3029](https://github.com/daniyal3029)) | 23F3008 | driver + config, login/form/UI features, CI |
| _Partner name_ | 23F3029 | page objects, data layer, product/checkout features, reporting |

Work is tracked in GitHub Issues and a Project board. Every change goes through a feature branch and a
reviewed pull request to the protected `main` branch. See [docs/GITHUB_GUIDE.md](docs/GITHUB_GUIDE.md).
