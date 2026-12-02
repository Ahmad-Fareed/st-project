# Requirements traceability

Each requirement of *Project Phase 2: Building a UI Test Automation Solution* → where it is implemented.

## Before starting

| Requirement | Evidence |
|---|---|
| Group of two | 23F3008, 23F3029 (README, team table) |
| Private GitHub repo with both members | `Ahmad-Fareed/st-project`, partner added as collaborator ([CI_CD.md](CI_CD.md) step 4) |
| Use Playwright | `playwright` (Python) in `requirements.txt`; `framework/driver/browser_factory.py` |
| Break down into tasks, assign each | Issues + milestone (`scripts/setup_github.sh`), task split in [GITHUB_GUIDE.md](GITHUB_GUIDE.md) |

## 1. Test automation framework

| Requirement | Evidence |
|---|---|
| Different browsers | `BrowserName` enum: chromium, firefox, webkit, chrome, msedge; `pytest --browser firefox`; CI matrix of 3 browsers |
| Different platforms | Pure Python + Playwright: Windows, macOS, Linux; `run_tests.bat` and `run_tests.sh`; CI on Ubuntu, developed on Windows |
| Modular | Packages `config`, `driver`, `pages`, `data`, `context`, `utils`; steps split by feature |
| Scalable / flexible | Parallel `-n N`; tags to select subsets; new page/source/browser = one class ([ARCHITECTURE.md §5](ARCHITECTURE.md)) |

## 2. Gherkin and BDD

| Requirement | Evidence |
|---|---|
| Gherkin test cases | `tests/features/*.feature` (6 files, 31 scenarios) |
| BDD tool integration | pytest-bdd 9: `scenarios()` in `tests/test_*.py`, `@given/@when/@then` in `tests/step_defs/` |
| Scenario Outline | 10 outlines, e.g. `login.feature` "Login is rejected - <case>" (6 rows) |
| Data-driven tests | Examples tables; multiple named Examples blocks with tags (`data-sources.feature`); data tables (`product.feature`); expected results read from data sources |

## 3. Reporting

| Requirement | Evidence |
|---|---|
| Allure integration | `allure-pytest-bdd`, `--alluredir=allure-results` in `pytest.ini` |
| Outcomes, pass/fail | Allure overview, suites, graphs; categories in `test_data/allure_categories.json` |
| Logs | "Scenario log" attachment on every test (`ScenarioLogger`) |
| Screenshots | on failure (`pytest_bdd_step_error`), or after every step (`screenshot_mode = every_step`) |
| Extra | Playwright trace on failure, optional video, environment + executor widgets, severity from `@blocker`/`@critical`, `browser` parameter |
| Example report | `docs/report/` |

## 4. Data source integration

| Requirement | Evidence |
|---|---|
| Excel | `framework/data/excel_data_source.py` (openpyxl), `test_data/testdata.xlsx` |
| Database | `framework/data/database_data_source.py` (SQL via sqlite3), `test_data/seed.sql` |
| Redis | `framework/data/redis_data_source.py` (redis-py), seeded from Excel; Docker / CI service |
| (Bonus) CSV | `framework/data/csv_data_source.py` |
| Mechanism to manage / access data | `TestDataSource` interface, `Dataset` enum, `DataSourceFactory`, `context.data_source(name)`; self-tests check all sources agree |

## 5. Design pattern

| Requirement | Evidence |
|---|---|
| Page Object Model | `framework/pages/`: `BasePage` (abstract) + 7 pages + `HeaderComponent`; enforced by self-test `test_every_page_object_follows_the_pom_rules` |
| Also used | Factory, Strategy, Singleton, Component object, context object ([ARCHITECTURE.md §3](ARCHITECTURE.md)) |

## 6. Example test cases

| Area | Feature file | Scenarios |
|---|---|---|
| Login | `login.feature` | valid login, 3 valid users, 6 rejected cases, Excel-driven outcomes, logout |
| Form submission / validation | `form.feature`, `checkout.feature` | required fields, step-by-step form errors, error dismissal, checkout form |
| Search / sort / browse | `product.feature` | 4 sort orders, product details vs database, add/remove, data table |
| Checkout (e-commerce flow) | `checkout.feature` | complete order (inline + 4 data sources), totals, cancel |
| UI checks | `ui-validation.feature` | every page's elements, headings, URLs, header consistency |
| Data sources | `data-sources.feature` | login, outcomes, prices from Excel/CSV/DB/Redis |

## 7. GitHub

| Requirement | Evidence |
|---|---|
| Hosted on GitHub | repository + README badges |
| Workflows for testing | `.github/workflows/ci.yml` (lint, self-tests, 3-browser matrix) |
| Workflows for merging | `.github/workflows/auto-merge.yml` + branch protection ([CI_CD.md](CI_CD.md)) |
| Workflows for deploying | `deploy` job → Allure report on GitHub Pages |
| Run tests when a branch is merged | `on: push` to `main` runs the full suite |
| Task tracking | issue templates, labels, milestone, project board, PR template, CODEOWNERS |

## 8. Documentation

| Requirement | Evidence |
|---|---|
| Setup and usage | [README.md](../README.md), [RUN_GUIDE.md](RUN_GUIDE.md) |
| Writing and executing tests | [WRITING_TESTS.md](WRITING_TESTS.md) |
| Design decisions | [ARCHITECTURE.md](ARCHITECTURE.md) |
| GitHub guidelines (PRs, issues) | [GITHUB_GUIDE.md](GITHUB_GUIDE.md), [CI_CD.md](CI_CD.md) |
| Code walkthrough (Roman Urdu) | [CODE_GUIDE_ROMAN_URDU.md](CODE_GUIDE_ROMAN_URDU.md) |
