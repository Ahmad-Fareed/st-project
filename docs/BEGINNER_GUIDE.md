# Beginner's Guide: understand and test this project from zero

This guide assumes you know **nothing** about testing, Python or this project. Read it from top to
bottom and do every "**Try it**" box. After about two hours you will be able to run every test,
explain every folder, find any piece of code the teacher asks about, and change a test yourself.

Contents

1. [What is this project, in one paragraph](#1-what-is-this-project-in-one-paragraph)
2. [Words you need (a tiny dictionary)](#2-words-you-need-a-tiny-dictionary)
3. [Install everything (step by step, Windows)](#3-install-everything-step-by-step-windows)
4. [Your first test run](#4-your-first-test-run)
5. [A tour of the folders](#5-a-tour-of-the-folders)
6. [Follow ONE test from start to end](#6-follow-one-test-from-start-to-end)
7. [The Page Object Model, explained simply](#7-the-page-object-model-explained-simply)
8. [Assertions: how a test decides pass or fail](#8-assertions-how-a-test-decides-pass-or-fail)
9. [Test data: Excel, CSV, database, Redis](#9-test-data-excel-csv-database-redis)
10. [The report (Allure)](#10-the-report-allure)
11. [Hands-on exercises (learn by changing things)](#11-hands-on-exercises-learn-by-changing-things)
12. [Check every requirement of the PDF yourself](#12-check-every-requirement-of-the-pdf-yourself)
13. [GitHub: push the project and watch CI run](#13-github-push-the-project-and-watch-ci-run)
14. [When something goes wrong](#14-when-something-goes-wrong)
15. [One-page cheat sheet](#15-one-page-cheat-sheet)

---

## 1. What is this project, in one paragraph

There is a small fake online shop at **https://www.saucedemo.com** (made for practising testing).
A human tester would open it, log in, add a backpack to the cart, check out, and check that
everything looks right. **Our project is a robot that does this automatically.** It opens a real
browser (Chrome, Firefox or Safari's engine), clicks and types like a person, and after each action
**checks** that the website did the right thing. At the end it writes a nice **report** that says
which checks passed and which failed, with screenshots.

The tests are written in almost-plain English, like this:

```gherkin
Scenario: Standard user logs in successfully
  When I login with username "standard_user" and password "secret_sauce"
  Then I should be redirected to the products page
```

Python code behind the scenes turns each of these lines into real clicks and checks.

---

## 2. Words you need (a tiny dictionary)

| Word | What it means here |
|---|---|
| **Test** | A small program that does something and checks the result. Result: *passed* or *failed*. |
| **Test automation** | Letting a computer run tests instead of a human clicking by hand. |
| **Python** | The programming language this project is written in. |
| **Playwright** | A Python library that can control a browser (open pages, click, type). |
| **pytest** | The program that *finds* our tests, *runs* them and prints pass/fail. |
| **Gherkin** | The almost-English language our scenarios are written in (`Given / When / Then`). |
| **Feature file** | A `.feature` file that holds Gherkin scenarios. One file per area (login, checkout...). |
| **Scenario** | One test case written in Gherkin. |
| **Scenario Outline** | A scenario with a table (`Examples:`); it runs once for **each row** of the table. |
| **Step** | One Gherkin line (`When I click the login button`). |
| **Step definition** | The Python function that runs for a step. |
| **BDD** (Behaviour-Driven Development) | Writing tests as Gherkin behaviour first, then code. |
| **pytest-bdd** | The plugin that connects Gherkin lines to Python step definitions. |
| **POM** (Page Object Model) | One Python **class** per web page, holding that page's buttons, actions and checks. |
| **Locator** | How the robot finds an element on the page, e.g. `#login-button`. |
| **Assertion** | A check. If it is false, the test fails. Example: "the heading must be *Products*". |
| **Fixture** | A pytest helper that prepares something before a test (e.g. opens a browser) and cleans up after. |
| **Hook** | A function pytest calls automatically at certain moments (e.g. when a step fails). |
| **Tag / marker** | A label like `@Smoke` on a scenario, used to run only some tests. |
| **Allure** | The tool that builds the HTML test report. |
| **Headless** | Browser runs without a window (faster). **Headed** = you can see it. |
| **Virtual environment (venv)** | A private Python installation just for this project (the `.venv` folder). |
| **CI** (Continuous Integration) | GitHub automatically runs all tests every time code is pushed. |

---

## 3. Install everything (step by step, Windows)

You only do this once per computer.

### 3.1 Check Python

1. Press the **Windows key**, type `cmd`, press Enter. A black window (terminal) opens.
2. Type `python --version` and press Enter.
   * You see `Python 3.10` or higher (e.g. `Python 3.12.10`)? Good, go to 3.2.
   * You see an error or the Microsoft Store opens? Install Python from https://www.python.org/downloads/.
     **Tick "Add python.exe to PATH"** on the first installer screen. Close and reopen `cmd`, try again.

### 3.2 Open the project in VS Code

1. Install **Visual Studio Code** (https://code.visualstudio.com) if you don't have it.
2. VS Code → **File → Open Folder…** → choose the project folder (the one that contains `README.md`,
   `pytest.ini`, `framework`, `tests`).
3. Open the terminal inside VS Code: menu **Terminal → New Terminal**. A panel opens at the bottom.
   All commands in this guide are typed **there**.

> If VS Code asks "Do you trust the authors?", click **Yes**. If it offers to install the Python
> extension, click **Install**.

### 3.3 Create the project's private Python (venv)

Skip this if a `.venv` folder already exists in the project.

```powershell
python -m venv .venv
```

### 3.4 Switch on the venv

```powershell
.venv\Scripts\activate
```

The start of the terminal line now shows **`(.venv)`**. Do this every time you open a new terminal.

> **Error "running scripts is disabled on this system"?** Run this once, then try again:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (answer `Y`).

Also tell VS Code to use it: press `Ctrl+Shift+P`, type **Python: Select Interpreter**, choose the
one with `.venv`. (This removes the yellow "package not installed" hints.)

### 3.5 Install the libraries and browsers

```powershell
pip install -r requirements.txt
python -m playwright install
```

* The first command reads `requirements.txt` (the shopping list of libraries) and installs them.
* The second downloads the three browsers (Chromium, Firefox, WebKit), about 300 MB. Wait for it.

**Done.** Everything is installed.

---

## 4. Your first test run

### 4.1 The quick check (no browser, about 3 seconds)

```powershell
pytest -m selftest
```

You should see a line of green dots and at the end:

```
41 passed, 59 deselected in 2.4s
```

* **41 passed**: the framework's own self-checks are OK (test data files are correct, page classes follow the rules).
* **59 deselected**: the 59 browser tests were skipped this time because we asked only for `selftest`.

### 4.2 Watch the robot work (about 1-2 minutes)

```powershell
pytest -m Smoke --headed --slow-mo 500
```

* `-m Smoke` = run only scenarios tagged `@Smoke` (the 5 most important ones).
* `--headed` = show the browser window.
* `--slow-mo 500` = wait half a second between actions so you can follow.

**Try it:** Watch the browser open SauceDemo, log in, add the backpack, and check out. Then read the
terminal: each test ends with `PASSED`, and the summary says `5 passed`.

### 4.3 Run everything

```powershell
pytest -n 4 --reruns 2
```

* `-n 4` = run 4 tests at the same time (faster).
* `--reruns 2` = if a test fails (e.g. the internet was slow), try it up to 2 more times.
* Expect about 5 minutes and `100 passed` (59 browser tests + 41 self-tests).

> SauceDemo is on the internet. If your connection is slow, some tests can fail with
> `Timeout 60000ms exceeded` on `Page.goto`. That is the network, not the code. Run again, or use
> `-n 2`.

---

## 5. A tour of the folders

Open the **Explorer** panel in VS Code (top-left icon). You will see this:

```
project/
├── tests/                  ← THE TESTS
│   ├── features/           ← scenarios in Gherkin (plain English)
│   ├── step_defs/          ← Python functions for each Gherkin line
│   ├── test_*.py           ← tiny files that connect each feature file to pytest
│   └── unit/               ← self-tests (no browser)
│
├── framework/              ← THE ENGINE (reusable code)
│   ├── pages/              ← Page Object Model: one class per web page
│   ├── context/            ← TestContext: hands page objects to the steps
│   ├── data/               ← reads Excel, CSV, database, Redis
│   ├── driver/             ← starts the browser
│   ├── config/             ← reads settings
│   └── utils/              ← small helpers (logging, report attachments, prices)
│
├── test_data/              ← testdata.xlsx, users.csv, products.csv, checkout.csv, seed.sql
├── config/config.ini       ← settings: which browser, website URL, timeouts...
├── conftest.py             ← pytest setup: opens the browser, screenshots on failure
├── pytest.ini              ← pytest settings: where tests are, list of tags
├── requirements.txt        ← list of libraries to install
├── .github/workflows/      ← GitHub runs the tests automatically (CI)
└── docs/                   ← documentation (you are reading one)
```

**The easiest way to remember it:**

| Question | Folder |
|---|---|
| *What* do we test? | `tests/features/` |
| *How* does each sentence turn into code? | `tests/step_defs/` |
| *How* do we click / check things on a page? | `framework/pages/` |
| *With what data*? | `test_data/` and `framework/data/` |
| *Who* starts the browser? | `conftest.py` and `framework/driver/` |

**Try it:** press `Ctrl+P` in VS Code and type `login.feature`, press Enter. That is how you open
any file quickly. Now open `login_page.py` the same way.

---

## 6. Follow ONE test from start to end

This is the most important section. Teachers ask exactly this: *"Where is the Gherkin, where is the
function called, where does it go?"* Open each file as you read.

We follow this scenario from `tests/features/login.feature`:

```gherkin
Background:
  Given I am on the SauceDemo login page

@Smoke @Positive @blocker
Scenario: Standard user logs in successfully
  When I login with username "standard_user" and password "secret_sauce"
  Then I should be redirected to the products page
  And I should see the page heading "Products"
```

### Step A: you type `pytest`

pytest reads **`pytest.ini`**:

```ini
testpaths = tests                      # look for tests in the tests folder
bdd_features_base_dir = tests/features # feature files are here
```

### Step B: the feature file is connected to pytest

Open **`tests/test_login.py`**. It has one real line:

```python
scenarios("login.feature")
```

This line reads the feature file and creates **one pytest test per scenario** (and one per row of
each `Examples` table). That is why 6 feature files become 59 tests.

### Step C: all step files are loaded

Open **`conftest.py`** (in the project root) and find:

```python
pytest_plugins = [
    "tests.step_defs.common_steps",
    "tests.step_defs.login_steps",
    ...
]
```

This loads every step-definition file, so any feature can use any step.

### Step D: the browser opens (fixtures)

Still in `conftest.py`:

```python
@pytest.fixture(scope="session")
def browser_factory(config):
    factory = BrowserFactory(config)
    factory.start()            # the browser starts ONCE for the whole run
    ...

@pytest.fixture
def context(request, browser_factory, config):
    browser_context = browser_factory.new_context()   # a fresh, clean browser profile per scenario
    page = browser_context.new_page()                 # a new tab
    test_context = TestContext(page, browser_context, config, log)
    yield test_context                                # ← every step receives this object
```

### Step E: the Background line runs

`Given I am on the SauceDemo login page` → pytest-bdd searches the step files for a matching
sentence. It finds it in **`tests/step_defs/common_steps.py`**:

```python
@given("I am on the SauceDemo login page")
def open_login_page(context: TestContext):
    context.login_page.open()
```

* `context` is the object from Step D.
* `context.login_page` gives us the **LoginPage object** (see Step G).
* `.open()` goes to the website and **checks** that the login page appeared.

### Step F: the When line runs

`When I login with username "standard_user" and password "secret_sauce"` matches this function in
**`tests/step_defs/login_steps.py`**:

```python
@when(parsers.re(r'I login with username "(?P<username>[^"]*)" and password "(?P<password>[^"]*)"'))
def login_with(context: TestContext, username: str, password: str):
    context.login_page.login(username, password)
```

The strange text `(?P<username>[^"]*)` is a **pattern**: "take whatever is between the quotes and
call it `username`". So `username = "standard_user"` and `password = "secret_sauce"`.

### Step G: where does the LoginPage object come from?

Hold **Ctrl** and click `login_page` in the step. VS Code jumps to
**`framework/context/test_context.py`**:

```python
@property
def login_page(self) -> LoginPage:
    return self._get(LoginPage)

def _get(self, page_class):
    if page_class not in self._pages:
        self._pages[page_class] = page_class(self.page)   # ← the OBJECT is created here, once
    return self._pages[page_class]
```

### Step H: the page object does the work

Ctrl+Click `login` → **`framework/pages/login_page.py`**:

```python
def login(self, username, password):
    self.enter_username(username)
    self.enter_password(password)
    self.click_login()

def enter_username(self, username):
    self.username_field.fill(username)                      # types into the box
    expect(self.username_field).to_have_value(username)     # CHECK: the box really contains it

def click_login(self):
    expect(self.login_button).to_be_enabled()               # CHECK: the button can be clicked
    self.login_button.click()                               # clicks
```

And where is `username_field`? At the top of the same class:

```python
def __init__(self, page):
    ...
    self.username_field = page.locator("#user-name")
    self.login_button = page.locator("#login-button")
```

`#user-name` is the id of the username box on the real website (right-click the box in Chrome →
*Inspect* to see `id="user-name"`).

### Step I: the Then lines check the result

`Then I should be redirected to the products page` → `common_steps.py`:

```python
@then("I should be redirected to the products page")
def on_products_page(context):
    context.products_page.assert_loaded()
```

→ `framework/pages/products_page.py`:

```python
def assert_loaded(self):
    expect(self.page).to_have_url(re.compile(r".*/inventory\.html$"))  # URL must end in inventory.html
    self.assert_heading("Products")                                    # heading must say Products
    expect(self.items.first).to_be_visible()                           # products must be visible
```

If any of these checks is false, the test **fails** right here and the report shows a screenshot.

### The whole journey in one picture

```
login.feature (Gherkin line)
     │  pytest-bdd matches the sentence
     ▼
login_steps.py  → login_with(context, username, password)
     │  context.login_page
     ▼
test_context.py → creates/returns the LoginPage object
     │  .login(username, password)
     ▼
login_page.py   → fill + click + expect(...) checks
     │
     ▼
Playwright → the real browser → saucedemo.com
```

**Try it:** do the same journey yourself for `And I should see the page heading "Products"`.
Search for `page heading` in `tests/step_defs/` (`Ctrl+Shift+F`), then Ctrl+Click your way down to
`assert_heading` in `framework/pages/base_page.py`.

---

## 7. The Page Object Model, explained simply

Imagine every web page is a **remote control**. Each button on the remote is a method:
`login()`, `add_to_cart()`, `checkout()`. The test just presses buttons; it never needs to know the
wiring inside.

* **One class per page** in `framework/pages/`:

| Web page (URL) | Class | File |
|---|---|---|
| Login (`/`) | `LoginPage` | `login_page.py` |
| Product list (`/inventory.html`) | `ProductsPage` | `products_page.py` |
| One product (`/inventory-item.html`) | `ProductDetailsPage` | `product_details_page.py` |
| Cart (`/cart.html`) | `CartPage` | `cart_page.py` |
| Checkout step 1 (your name and zip) | `CheckoutInformationPage` | `checkout_information_page.py` |
| Checkout step 2 (totals) | `CheckoutOverviewPage` | `checkout_overview_page.py` |
| Order complete | `CheckoutCompletePage` | `checkout_complete_page.py` |
| Top bar on every page (logo, cart, menu) | `HeaderComponent` | `components/header_component.py` |

* **All pages inherit from `BasePage`** (`base_page.py`). It holds what every page shares:
  opening the page, checking the heading, the URL and the title, and the header bar.
  `BasePage` is *abstract*: it forces every page to write its own `assert_loaded()` (how to recognise
  that page).
* **Every page class has three parts:**
  1. **Locators** in `__init__` (where the buttons are)
  2. **Actions** (`login`, `add_to_cart`, `sort_by`...)
  3. **Assertions** (`assert_loaded`, `assert_error_contains`...)

**Why bother?** If the website renames the login button's id, we change **one line** in
`LoginPage.__init__` and every test works again. Steps never contain locators.

**Try it:** open `products_page.py` and find the three parts. Then run `pytest -m selftest -k pom`.
That self-test checks that every page class follows these rules.

---

## 8. Assertions: how a test decides pass or fail

An assertion is a sentence like "this **must** be true". Two kinds are used:

| Kind | Looks like | Used for |
|---|---|---|
| Playwright `expect` | `expect(self.error_message).to_contain_text("locked out")` | Things on the screen: visible, text, URL, typed value. It **waits** up to 20 s for the condition, so tests don't need `sleep`. |
| Python `assert` | `assert actual == expected, "Products not sorted"` | Numbers we calculate: sorting, totals. |

Rule of this project: **every step checks something.**
* "Then" steps are checks by definition.
* Even actions check their own result: `enter_username` checks the field value, `add_to_cart`
  checks the button changed to "Remove", `open()` checks the page loaded.

Some nice examples to show:

* Sorting: `ProductsPage.assert_sorted()` sorts the prices itself and compares with what the site shows.
* Money: `CheckoutOverviewPage.assert_total_is_subtotal_plus_tax()` checks total = item total + tax.

---

## 9. Test data: Excel, CSV, database, Redis

The PDF asks for test data from **Excel, a database and Redis**. We also added CSV.

| Source | File(s) | Read by |
|---|---|---|
| Excel | `test_data/testdata.xlsx` (sheets `Users`, `Products`, `Checkout`) | `framework/data/excel_data_source.py` |
| CSV | `test_data/users.csv`, `products.csv`, `checkout.csv` | `framework/data/csv_data_source.py` |
| Database | `test_data/seed.sql` (builds a SQLite database at start) | `framework/data/database_data_source.py` |
| Redis | copied from Excel into Redis at start | `framework/data/redis_data_source.py` |

All four hold the **same data**. All four classes have the same two methods (`get_all`, `get`),
so a step can switch source just by name:

```python
user = context.data_source("database").get(Dataset.USERS, "standard_user")
```

**What about Redis on my laptop?** Redis is a separate server program. If it is not running, the
project automatically uses **fakeredis** (a Redis that lives in memory), so tests still work. To use
a real Redis: install Docker Desktop, then `docker compose up -d redis`. On GitHub, CI starts a real
Redis automatically.

**Expected results are data too.** Open `test_data/users.csv`:

```
username,password,user_type,expected
standard_user,secret_sauce,standard,success
locked_out_user,secret_sauce,locked,locked
invalid_user,wrong_password,invalid,failure
```

The test "Every user in excel gets the login outcome stored with them" logs in with **each row** and
checks the `expected` column. A new row means a new test case, with no code change.

**Try it:**

```powershell
pytest -m DataSources --headed
```

---

## 10. The report (Allure)

Every run saves raw results in the `allure-results` folder. To see the report you need **Node.js**
(https://nodejs.org, LTS version) and **Java** (https://adoptium.net, version 17). Install them once,
then:

```powershell
npx allure-commandline serve allure-results
```

(The first time it asks to install something: type `y`.) A browser tab opens with the report.

What to click:

1. **Overview**: total tests, pass percentage, environment (browser, website, data sources).
2. **Behaviors** (left menu): Feature → Scenario → click a scenario → you see every Gherkin step with
   a green tick or red cross, and how long it took.
3. Inside a scenario, open **Scenario log** to read what happened step by step.
4. In a failed scenario: **Screenshot on failure**, **URL at failure** and **Playwright trace**.
   Download the trace and drop it on https://trace.playwright.dev to replay the test like a video.
5. **Categories**: failures are grouped into *Product defects* (an assertion failed: a real bug) and
   *timeouts / infrastructure* (the site didn't load).

No Node/Java? Just double-click `docs/report/index.html`. It is a ready-made report from a real run.

---

## 11. Hands-on exercises (learn by changing things)

Do these in order. After each one, **undo your change** (`Ctrl+Z` and save) unless it says keep it.

### Exercise 1: run one area only

```powershell
pytest -m Login
pytest -m "Login and not Negative"
pytest tests/test_checkout.py
```

Expected: `15 passed` for Login. Tags are the `@Words` above scenarios in the feature files; the
full list is in `pytest.ini`.

| Tag | Number of tests |
|---|---|
| `Smoke` | 5 |
| `Login` | 15 |
| `Form` | 4 |
| `Product` | 10 |
| `Checkout` | 12 |
| `UIValidation` | 7 |
| `DataSources` | 11 |
| `Negative` | 13 |
| `selftest` | 41 |

### Exercise 2: make a test fail on purpose (and read the failure)

1. Open `tests/features/login.feature`.
2. Change `And I should see the page heading "Products"` to `And I should see the page heading "Productz"`. Save.
3. Run `pytest -m Smoke -k standard_user_logs_in`.
4. Read the red output: `Page heading should be 'Productz'` ... `Expected: "Productz"`, `Received: "Products"`.
   That message comes from `assert_heading()` in `base_page.py`.
5. Open the report (section 10) and find the screenshot of the failure.
6. **Undo** the change and run again: it passes.

You just proved that assertions really check something.

### Exercise 3: add a row to a Scenario Outline (a new test with zero code)

In `login.feature`, find `Scenario Outline: Login is rejected - <case>` and add a row at the end of its
`Examples` table (keep the `|` lined up roughly, spaces don't matter):

```gherkin
      | random user     | hello           | world          | Username and password do not match   |
```

Run:

```powershell
pytest -k random --headed
```

One new test runs and passes. You can keep this row.

### Exercise 4: write a brand-new scenario using existing steps

At the end of `tests/features/product.feature` add:

```gherkin
  @Positive
  Scenario: Add two products and check the badge
    When I add product "Sauce Labs Onesie" to cart
    And I add product "Sauce Labs Bike Light" to cart
    Then the cart badge should show 2 items
```

Run `pytest -k two_products --headed`. It passes without writing any Python, because every line
already has a step definition. (The file's `Background` logs you in first.)

### Exercise 5: write a sentence that has no step (see the "glue")

Add this line under the scenario from Exercise 4: `And I dance on the page`. Run it again. You get
`StepDefinitionNotFoundError`: pytest-bdd found no Python function for that sentence. This shows
that every Gherkin line needs a function in `tests/step_defs/`. Remove the line.

### Exercise 6: add a user to the test data (and see why sources must agree)

1. Add this line at the end of `test_data/users.csv`: `visual_user,secret_sauce,visual,success`
2. Run `pytest -m selftest`. Some self-tests **fail**: *"csv keys differ from Excel"*. The self-tests
   noticed that CSV and Excel no longer hold the same data.
3. Rebuild Excel from the CSV files: `python scripts/create_test_data.py`
4. Add the same user to the database: in `test_data/seed.sql`, under the other `INSERT INTO users` lines, add
   `INSERT INTO users VALUES ('visual_user', 'secret_sauce', 'visual', 'success');`
5. Run `pytest -m selftest` again: all pass. (Redis copies Excel automatically.)
6. Run `pytest -k "every_user" --headed`: the new user is now logged in and checked too.

### Exercise 7: another browser

```powershell
pytest -m Smoke --browser firefox --headed
pytest -m Smoke --browser webkit --headed
```

WebKit is the engine of Safari. Same tests, different browser, no code change.

### Exercise 8: screenshots after every step

Open `config/config.ini`, change `screenshot_mode = on_failure` to `screenshot_mode = every_step`,
run `pytest -m Smoke`, open the report: every step now has a screenshot. Change it back.

### Exercise 9: add your own check to a page object

Open `framework/pages/cart_page.py`, add this method at the end of the class:

```python
    def assert_cart_is_empty(self) -> None:
        expect(self.cart_items, "Cart should be empty").to_have_count(0)
```

Then add the step in `tests/step_defs/cart_checkout_steps.py`:

```python
@then("the cart should be empty")
def cart_empty(context: TestContext):
    context.cart_page.assert_cart_is_empty()
```

And a scenario in `tests/features/product.feature`:

```gherkin
  @Positive
  Scenario: A new user has an empty cart
    When I open the cart
    Then the cart should be empty
```

Run `pytest -k empty_cart`. You have now written all three layers: **Gherkin → step → page object**.

---

## 12. Check every requirement of the PDF yourself

| PDF requirement | How to check it yourself | Expected |
|---|---|---|
| Playwright, many browsers | `pytest -m Smoke --browser firefox` | 5 passed in Firefox |
| Modular, scalable | Look at the folders in section 5; `pytest -n 4` | Tests run 4 at a time |
| Gherkin + BDD tool | Open any file in `tests/features/` | `Feature`, `Scenario`, `Given/When/Then` |
| Scenario Outline, data-driven | `login.feature` → `Scenario Outline` + `Examples` | One test per row |
| Allure report with logs and screenshots | Section 10, or open `docs/report/index.html` | Steps, logs, screenshots |
| Excel, Database, Redis data | `pytest -m DataSources` and `pytest -m selftest` | All pass |
| Page Object Model | `framework/pages/`, plus `pytest -m selftest -k pom` | 7 page classes, rules checked |
| Example tests (login, search, form...) | `pytest -m Login`, `-m Product`, `-m Form`, `-m Checkout` | All pass |
| GitHub workflows, run on merge | `.github/workflows/ci.yml` (`on: push`), section 13 | Actions tab shows green |
| Documentation | `README.md` and `docs/` | Setup, usage, design, GitHub guide |

Full mapping with file names: `docs/REQUIREMENTS_TRACEABILITY.md`.

---

## 13. GitHub: push the project and watch CI run

1. Create an empty repository on https://github.com (**New**, private, no README).
2. In the VS Code terminal (in the project folder):

```powershell
git init
git add .
git commit -m "SauceDemo test automation framework (Python)"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

3. On GitHub open the **Actions** tab. The **CI** workflow starts by itself:
   * **Lint + framework self-tests**: quick checks
   * **UI tests (chromium / firefox / webkit)**: the 59 browser tests on 3 browsers at the same time
   * **Build Allure report**: the report, downloadable as an artifact
   * **Deploy**: puts the report online (after you enable Pages, see below)
4. Repository **Settings** (once):
   * **Pages** → Source: **GitHub Actions** (report website)
   * **General** → tick **Allow auto-merge**
   * **Collaborators** → add your partner
   * **Branches** → add a rule for `main`: require a pull request and require the CI checks
5. Daily work: make a branch, change something, push, open a **Pull Request**, wait for green CI,
   get your partner's approval, merge. The merge runs the whole suite again on `main`.
   Details: `docs/GITHUB_GUIDE.md`.

The project's repository is https://github.com/Ahmad-Fareed/st-project. Code owners (who must
review pull requests) are listed in `.github/CODEOWNERS`.

---

## 14. When something goes wrong

| You see | Meaning | Fix |
|---|---|---|
| `'pytest' is not recognized` | venv not switched on | `.venv\Scripts\activate` |
| `running scripts is disabled` | PowerShell security | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `No module named ...` | libraries not installed | `pip install -r requirements.txt` |
| `Executable doesn't exist ... playwright install` | browsers missing | `python -m playwright install` |
| `Page.goto: Timeout 60000ms exceeded` or `ERR_TIMED_OUT` | internet slow / site down | run again, add `--reruns 2`, use `-n 2` |
| `StepDefinitionNotFoundError` | a Gherkin line has no Python step | check spelling and quotes, or write the step |
| `'X' not found in markers` | you used a new `@Tag` | add it under `markers` in `pytest.ini` |
| `ModuleNotFoundError: framework` | ran pytest from the wrong folder | `cd` into the project folder (where `pytest.ini` is) |
| `unrecognized arguments: --headed --slow-mo` and `inifile: None` | you are in the folder **above** the project, so pytest can't see `pytest.ini` / `conftest.py` | `cd "23F3008_23F3029_ST_Presentation"` (the inner folder), or open that inner folder in VS Code |
| `npx` or `java` not found | Node.js or Java not installed | install them (section 10), or open `docs/report/index.html` |
| Yellow "not installed" hints in VS Code | VS Code uses the wrong Python | `Ctrl+Shift+P` → *Python: Select Interpreter* → `.venv` |

---

## 15. One-page cheat sheet

```powershell
# every new terminal
.venv\Scripts\activate

# run
pytest -m selftest                          # 41 quick checks, no browser
pytest -m Smoke --headed --slow-mo 500      # watch the 5 key tests (best for demos)
pytest                                      # everything
pytest -n 4 --reruns 2                      # everything, faster and robust
pytest -m Login                             # one area (Login, Form, Product, Checkout, UIValidation, DataSources)
pytest -k "standard_user"                   # tests whose name contains the words
pytest --browser firefox                    # chromium | firefox | webkit | chrome | msedge
pytest --lf                                 # only the tests that failed last time

# report
npx allure-commandline serve allure-results
```

| Teacher asks | Open |
|---|---|
| Where is Gherkin / the feature file? | `tests/features/login.feature` |
| How is it connected to pytest? | `tests/test_login.py` → `scenarios("login.feature")` |
| Where is the function for this line? | `tests/step_defs/login_steps.py` → `login_with()` |
| Where are pytest settings? | `pytest.ini`, `conftest.py` |
| Where does the browser start? | `conftest.py` → `browser_factory` → `framework/driver/browser_factory.py` |
| Where is the POM? | `framework/pages/` (`base_page.py` + 7 pages + header component) |
| Where is the object created? | `framework/context/test_context.py` → `_get()` |
| Show an assertion | `login_page.py` → `enter_username()`, `assert_loaded()` |
| Where is Excel / DB / Redis? | `framework/data/` + `test_data/` |
| Where is CI? | `.github/workflows/ci.yml` |

VS Code tricks: **Ctrl+P** = open a file by name · **Ctrl+Click** = jump to a function's code ·
**Ctrl+Shift+F** = search the whole project.

For a deeper explanation in Roman Urdu (with likely viva questions and answers), read
`docs/CODE_GUIDE_ROMAN_URDU.md`.
