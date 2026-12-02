# Code Understanding Guide (Roman Urdu)

> Yeh document poore framework ko Roman Urdu mein samjhata hai: kaunsi file kya karti hai, Gherkin
> line se le kar browser tak function kahan call hota hai, POM kaise bana hai, assertions kahan hain,
> aur teacher ke possible sawalon ke jawab. Viva / presentation se pehle isay poora parh lein.

---

## Hissa 0: Teacher poochein to kya kholna hai (quick map)

| Teacher ka sawal | Kya kholein / dikhayein |
|---|---|
| "Feature file / Gherkin kahan hai?" | `tests/features/login.feature` (baqi 5 bhi isi folder mein) |
| "Feature file pytest se kaise judi hai?" | `tests/test_login.py`: `scenarios("login.feature")` |
| "Is line ka function kahan hai?" | `tests/step_defs/login_steps.py` → `@when(... 'I login with username ...')` → `login_with()` |
| "Saari step files load kahan hoti hain?" | root `conftest.py` → `pytest_plugins = [...]` |
| "pytest kahan hai / settings?" | `pytest.ini` (features folder, tags/markers, allure folder) + `requirements.txt` (pytest, pytest-bdd) |
| "Browser kahan khulta hai?" | `conftest.py` → `browser_factory` fixture → `framework/driver/browser_factory.py` |
| "POM kahan hai?" | `framework/pages/` → `base_page.py` (parent) + 7 page classes + `components/header_component.py` |
| "Object kahan banta hai?" | `framework/context/test_context.py` → `_get()` → `page_class(self.page)` |
| "Assertion dikhao" | `framework/pages/login_page.py` → `enter_username()` (`expect(...).to_have_value`), `assert_loaded()`, `assert_error_contains()` |
| "Excel / Database / Redis?" | `framework/data/` + `test_data/testdata.xlsx`, `test_data/seed.sql` |
| "Report?" | `docs/report/index.html` browser mein kholein |
| "CI / GitHub workflow?" | `.github/workflows/ci.yml` |

**VS Code shortcut:** `Ctrl+P` dabayein aur file ka naam likhein (jaise `login_steps`) to file foran khul jati hai.
Step ke andar `context.login_page.login` par **Ctrl+Click** karein: VS Code seedha `LoginPage.login()` par le jayega. Yahi "flow" dikhane ka sab se aasan tareeqa hai.

---

## Hissa 1: Project ek nazar mein

**Kya bana hai?** Ek **Web UI Test Automation Framework** jo website **SauceDemo** (https://www.saucedemo.com,
ek demo online shop) ko automatically test karta hai.

**Kis cheez se bana hai?**

| Cheez | Kya kaam karti hai |
|---|---|
| **Python** | programming language |
| **Playwright** | browser ko control karta hai (click, type, page kholna) |
| **pytest** | test runner: tests dhoondta hai, chalata hai, pass/fail batata hai |
| **pytest-bdd** | BDD tool: Gherkin (`.feature` files) ko Python functions se jodta hai (Cucumber jaisa) |
| **Allure** | khoobsurat HTML report (steps, screenshots, logs) |
| **openpyxl / csv / sqlite3 / redis** | Excel, CSV, Database aur Redis se test data parhna |
| **GitHub Actions** | har push / merge par tests khud chalana (CI) |

**Kitne tests?** 6 feature files, 31 scenarios → **59 UI test cases** (Scenario Outline ki har row alag
test hai) + **41 self-tests** (bina browser ke framework ko check karte hain) = **100 tests**.

---

## Hissa 2: Folder structure (kaunsi file kya hai)

```
st-project/
├── config/config.ini              ← saari settings (browser, URL, timeouts, data source)
├── conftest.py                    ← pytest ke fixtures + hooks (browser kholna, screenshot lena)
├── pytest.ini                     ← pytest ki settings + tags (markers) ki list
├── requirements.txt               ← kaunsi libraries install karni hain
│
├── framework/                     ← ASAL FRAMEWORK (reusable code)
│   ├── config/config_reader.py    ← ConfigReader class: settings parhti hai
│   ├── driver/browser_factory.py  ← BrowserFactory class: browser start karti hai
│   ├── driver/network_optimizer.py← NetworkOptimizer: JS/CSS cache, telemetry block
│   ├── pages/                     ← PAGE OBJECT MODEL (har page ki class)
│   │   ├── base_page.py           ← BasePage: sab pages ki parent class
│   │   ├── login_page.py          ← LoginPage
│   │   ├── products_page.py       ← ProductsPage
│   │   ├── product_details_page.py← ProductDetailsPage
│   │   ├── cart_page.py           ← CartPage
│   │   ├── checkout_information_page.py ← CheckoutInformationPage
│   │   ├── checkout_overview_page.py    ← CheckoutOverviewPage
│   │   ├── checkout_complete_page.py    ← CheckoutCompletePage
│   │   └── components/header_component.py ← HeaderComponent (upar wali bar)
│   ├── data/                      ← TEST DATA LAYER
│   │   ├── dataset.py             ← Dataset enum: USERS, PRODUCTS, CHECKOUT
│   │   ├── test_data_source.py    ← TestDataSource: interface (abstract class)
│   │   ├── excel_data_source.py   ← Excel se data
│   │   ├── csv_data_source.py     ← CSV se data
│   │   ├── database_data_source.py← Database (SQL) se data
│   │   ├── redis_data_source.py   ← Redis se data
│   │   └── data_source_factory.py ← naam ("excel") se sahi class ka object banata hai
│   ├── context/test_context.py    ← TestContext: har scenario ka ek object, page objects deta hai
│   └── utils/                     ← ScenarioLogger, AllureHelper, PriceParser
│
├── tests/                         ← TESTS
│   ├── features/*.feature         ← Gherkin scenarios (English jaisi language)
│   ├── step_defs/*_steps.py       ← har Gherkin line ka Python function
│   ├── test_*.py                  ← feature file ko pytest se jodta hai: scenarios("x.feature")
│   └── unit/test_framework_selftest.py ← framework ke self-tests
│
├── test_data/                     ← testdata.xlsx, users.csv, products.csv, checkout.csv, seed.sql
├── .github/workflows/ci.yml       ← CI pipeline
└── docs/                          ← documentation
```

**Yaad rakhne ka tareeqa:** `features` = *kya* test karna hai, `step_defs` = *glue*, `pages` = *kaise*
karna hai (locators + actions + assertions), `data` = *kis data* se.

---

## Hissa 3: Sab se important: ek test shuru se akhir tak kaise chalta hai (FLOW)

Teacher sab se zyada yahi poochenge: *"Gherkin kahan hai, function kahan call hua, kahan ja raha hai?"*
Neeche ek scenario ko line by line follow karte hain.

### Scenario (`tests/features/login.feature`)

```gherkin
@Login @Regression
Feature: User login

  Background:
    Given I am on the SauceDemo login page

  @Smoke @Positive @blocker
  Scenario: Standard user logs in successfully
    When I login with username "standard_user" and password "secret_sauce"
    Then I should be redirected to the products page
    And I should see the page heading "Products"
```

### Qadam 1: `pytest` command

Hum terminal mein `pytest -m Smoke` likhte hain. pytest `pytest.ini` parhta hai:
* `testpaths = tests` → tests `tests/` folder mein hain
* `bdd_features_base_dir = tests/features` → feature files yahan hain
* `--alluredir=allure-results` → report ka data yahan likho

### Qadam 2: `conftest.py` load hota hai

```python
pytest_plugins = [
    "tests.step_defs.common_steps",
    "tests.step_defs.login_steps",
    ...
]
```
Iska matlab: **saari step files har feature ke liye available hain**. Is liye "I am logged in as ..."
ek dafa likha hai aur 5 features use karte hain.

`pytest_configure()` command line options (`--browser`, `--headed`) ko `ConfigReader` mein daal deta hai.

### Qadam 3: `tests/test_login.py`: feature file ko pytest se jodna

```python
from pytest_bdd import scenarios
scenarios("login.feature")
```
`scenarios()` feature file parhta hai aur **har Scenario ke liye ek pytest test function** banata hai.
Scenario Outline ki **har Examples row ka alag test** banta hai. Tags (`@Smoke`) pytest **markers** ban
jate hain, is liye `pytest -m Smoke` sirf smoke tests chalata hai.

### Qadam 4: Fixtures: browser aur context tayyar hote hain (`conftest.py`)

```python
@pytest.fixture(scope="session")
def browser_factory(config):
    factory = BrowserFactory(config)
    factory.start()          # Playwright + browser poore session mein SIRF EK DAFA start
    yield factory
    factory.stop()

@pytest.fixture
def context(request, browser_factory, config):
    browser_context = browser_factory.new_context()   # har scenario ka naya, alag profile
    page = browser_context.new_page()                 # naya tab
    test_context = TestContext(page, browser_context, config, log)
    yield test_context                                # ← yeh object har step ko milta hai
    # teardown: trace / log Allure mein attach, context band
```

* `scope="session"` = poore run mein ek dafa (tez).
* `context` fixture har scenario ke liye naya banta hai = **isolation** (cookies / cart doosre test mein nahi jate).

### Qadam 5: Background step: `Given I am on the SauceDemo login page`

pytest-bdd yeh line `tests/step_defs/common_steps.py` mein dhoondta hai:

```python
@given("I am on the SauceDemo login page")
def open_login_page(context: TestContext):
    context.login_page.open()
```

* `context` woh object hai jo fixture ne banaya.
* `context.login_page` → `TestContext` ki **property** hai:

```python
# framework/context/test_context.py
@property
def login_page(self) -> LoginPage:
    return self._get(LoginPage)       # pehli dafa LoginPage(page) banata hai, phir wahi reuse
```

* `.open()` → `BasePage.open()` (LoginPage ne BasePage se **inherit** kiya hai):

```python
# framework/pages/base_page.py
def open(self):
    response = self.page.goto(self.config.base_url + self.URL_PATH, wait_until="domcontentloaded")
    assert response is None or response.ok          # ← ASSERTION 1: HTTP response OK
    self.assert_loaded()                            # ← ASSERTION 2: sahi page khula
    return self
```

* `assert_loaded()` LoginPage ne apna likha hai:

```python
# framework/pages/login_page.py
def assert_loaded(self):
    expect(self.page).to_have_url(re.compile(r"^https://www\.saucedemo\.com/?$"))
    expect(self.login_button).to_be_visible()
```

### Qadam 6: `When I login with username "standard_user" and password "secret_sauce"`

```python
# tests/step_defs/login_steps.py
@when(parsers.re(r'I login with username "(?P<username>[^"]*)" and password "(?P<password>[^"]*)"'))
def login_with(context: TestContext, username: str, password: str):
    context.login_page.login(username, password)
```

* `parsers.re` regular expression hai. `(?P<username>...)` quotes ke andar wali value nikal kar
  `username` parameter mein daal deta hai. Yani `username = "standard_user"`.
* Phir Page Object ka method call hota hai:

```python
# framework/pages/login_page.py
def login(self, username, password):
    self.enter_username(username)
    self.enter_password(password)
    self.click_login()

def enter_username(self, username):
    self.username_field.fill(username)                       # Playwright browser mein type karta hai
    expect(self.username_field).to_have_value(username)      # ← ASSERTION: sahi value type hui

def click_login(self):
    expect(self.login_button).to_be_enabled()                # ← ASSERTION: button enabled hai
    self.login_button.click()
```

`self.username_field` kya hai? **Locator**, jo `__init__` mein ek dafa define hua:

```python
def __init__(self, page):
    super().__init__(page)
    self.username_field = page.locator("#user-name")
    self.password_field = page.locator("#password")
    self.login_button  = page.locator("#login-button")
```

### Qadam 7: `Then I should be redirected to the products page`

```python
# common_steps.py
@then("I should be redirected to the products page")
def on_products_page(context):
    context.products_page.assert_loaded()

# products_page.py
def assert_loaded(self):
    expect(self.page).to_have_url(re.compile(r".*/inventory\.html$"))   # URL check
    self.assert_heading("Products")                                     # heading check
    expect(self.items.first).to_be_visible()                            # products dikh rahe hain
```

### Qadam 8: `And I should see the page heading "Products"`

```python
@then(parsers.re(r'I should see the page heading "(?P<heading>[^"]*)"'))
def page_heading(context, heading):
    context.current_page.assert_heading(heading)
```
`context.current_page` browser ke URL se khud pehchanta hai ke kaunsa page khula hai
(`/inventory.html` → `ProductsPage`) aur us ka object deta hai.

### Qadam 9: Test khatam / fail

* Har step pass hone par hook `pytest_bdd_after_step` log likhta hai.
* Koi step fail ho to hook `pytest_bdd_step_error` **screenshot + URL** Allure mein attach karta hai.
* Teardown mein fail test ki **Playwright trace** aur har test ka **Scenario log** attach hota hai.

### Poora flow ek diagram mein

```
pytest -m Smoke
   │
   ├─ pytest.ini           (features kahan hain, markers, alluredir)
   ├─ conftest.py          (step files load, options → ConfigReader)
   ├─ tests/test_login.py  scenarios("login.feature") → test functions
   │
   ├─ fixture browser_factory → BrowserFactory.start()         [session mein 1 dafa]
   ├─ fixture context         → new_context + page + TestContext [har scenario]
   │
   ├─ Gherkin line  ──match──►  step function (step_defs/*.py)
   │                               │ context.login_page.login(u, p)
   │                               ▼
   │                         TestContext.login_page  → LoginPage object
   │                               ▼
   │                         LoginPage.login() → fill / click + expect() ASSERTIONS
   │                               ▼
   │                         Playwright → Browser (SauceDemo)
   │
   └─ hooks: screenshot on failure, trace, log → allure-results/ → Allure report
```

---

## Hissa 4: Page Object Model (POM): detail mein

**POM kya hai?** Har web page ke liye **ek class**. Us class mein:
1. **Locators** (elements kahan hain): `__init__` mein, sirf ek dafa
2. **Actions** (click, fill, select): methods
3. **Assertions** (check karna): `assert_*` methods

**Faida:** Agar website par login button ka id badal jaye to sirf `LoginPage.__init__` mein ek line
badlegi, saare tests khud theek ho jayenge. Step definitions mein koi locator nahi hai.

### Inheritance (OOP)

```
BasePage  (abstract class: ABC)
 │  page, config, heading, header (HeaderComponent)
 │  open(), assert_heading(), assert_url_contains(), assert_title()
 │  @abstractmethod assert_loaded()   ← har child ko likhna LAZMI hai
 │
 ├── LoginPage                URL_PATH = "/"
 ├── ProductsPage             URL_PATH = "/inventory.html"
 ├── ProductDetailsPage       URL_PATH = "/inventory-item.html"
 ├── CartPage                 URL_PATH = "/cart.html"
 ├── CheckoutInformationPage  URL_PATH = "/checkout-step-one.html"
 ├── CheckoutOverviewPage     URL_PATH = "/checkout-step-two.html"
 └── CheckoutCompletePage     URL_PATH = "/checkout-complete.html"
```

* **Abstract class**: `BasePage` ka direct object nahi ban sakta; `assert_loaded()` abstract hai, is liye
  Python har child class ko majboor karta hai ke woh batayein page kaise pehchana jaye.
* **Composition**: `HeaderComponent` (logo, cart icon, menu) har logged-in page par hai, is liye har
  page mein `self.header = HeaderComponent(page)` hai. Har class mein copy nahi kiya.

### Har class mein kya hai (short)

| Class | Locators | Actions | Assertions |
|---|---|---|---|
| `LoginPage` | logo, username, password, login button, error | `enter_username`, `enter_password`, `click_login`, `login`, `clear_*`, `dismiss_error` | `assert_loaded`, `assert_error_contains`, `assert_error_visible/hidden`, `assert_*_visible` |
| `ProductsPage` | items, names, prices, images, sort dropdown | `add_to_cart`, `remove_from_cart`, `open_product`, `sort_by` | `assert_loaded`, `assert_sorted`, `assert_product_count`, `assert_every_card_complete`, `assert_button_label` |
| `ProductDetailsPage` | name, description, price, image, back, add/remove | `add_to_cart`, `back_to_products` | `assert_name`, `assert_price_visible`, `assert_image_visible`... |
| `CartPage` | cart items, continue shopping, checkout | `checkout`, `continue_shopping` | `assert_item_count`, `assert_contains_exactly` |
| `CheckoutInformationPage` | first/last name, postal code, continue, cancel, error | `fill`, `enter_*`, `click_continue`, `cancel` | `assert_error_contains` |
| `CheckoutOverviewPage` | items, subtotal, tax, total, finish | `finish` | `assert_item_total_is_sum_of_prices`, `assert_total_is_subtotal_plus_tax` |
| `CheckoutCompletePage` | header, text, back home | n/a | `assert_message_contains` |
| `HeaderComponent` | logo, cart link, badge, menu, logout | `open_cart`, `open_menu`, `logout` | `assert_visible`, `assert_cart_count`, `assert_cart_badge_hidden` |

### Objects kahan bante hain? ("object se call ho")

Step mein hum **kabhi** `LoginPage(page)` khud nahi likhte. `TestContext` banata hai:

```python
def _get(self, page_class):
    if page_class not in self._pages:
        self._pages[page_class] = page_class(self.page)   # ← OBJECT yahan banta hai
    return self._pages[page_class]
```
Ek scenario mein `LoginPage` ka **ek hi object** banta hai aur har step wahi use karta hai.
Steps sirf yeh likhte hain: `context.login_page.login(...)`, `context.cart_page.assert_item_count(1)`.

---

## Hissa 5: Assertions: har jagah

Rule: **har step koi na koi assertion karta hai**, ya khud ya Page Object method ke andar.

### Do qisam ki assertions

| Qisam | Kab | Misaal |
|---|---|---|
| Playwright `expect()` | UI ki cheez check karni ho (visible, text, URL, value) | `expect(self.error_message).to_contain_text("locked out")` |
| Python `assert` | calculate ki hui value check karni ho | `assert actual == expected, "Products not sorted"` |

**`expect()` kyun?** Yeh **auto-wait** karta hai: element aane tak (timeout tak) baar baar check karta
hai. Is liye `time.sleep()` ki zaroorat nahi aur test flaky nahi hota.

### Actions bhi apna result check karti hain

| Action | Andar wali assertion |
|---|---|
| `enter_username("x")` | field ki value `"x"` hai |
| `click_login()` | button enabled hai (click se pehle) |
| `add_to_cart(name)` | button "Remove" mein badal gaya |
| `remove_from_cart(name)` | button wapis "Add to cart" ho gaya |
| `sort_by(label)` | dropdown par selected option wahi hai |
| `open_menu()` | Logout link nazar aa raha hai |
| `open()` (har page) | HTTP OK + `assert_loaded()` |
| `fill(first, last, zip)` | teeno fields ki values sahi hain |

### Kuch zabardast assertions (teacher ko dikhane wali)

```python
# Sorting sahi hai?  (products_page.py)
actual = self.product_prices()
expected = sorted(actual, reverse=(direction == "descending"))
assert actual == expected, f"Products not sorted by {field} {direction}"

# Total = item total + tax?  (checkout_overview_page.py)
expected = round(self.subtotal() + self.tax(), 2)
assert self.total() == expected

# Site ki price Excel/DB/Redis wali price ke barabar?  (data_source_steps.py)
assert actual == expected, f"Price mismatch for {name}"
```

---

## Hissa 6: Gherkin / BDD: detail mein

**BDD** = Behaviour-Driven Development. Test aisi language (Gherkin) mein likhe jate hain jo
non-technical log bhi samajh saken.

| Keyword | Matlab | Hamari misaal |
|---|---|---|
| `Feature` | kis cheez ka test | `Feature: User login` |
| `Background` | har scenario se pehle chalne wale steps | `Given I am on the SauceDemo login page` |
| `Scenario` | ek test case | `Scenario: Standard user logs in successfully` |
| `Scenario Outline` + `Examples` | ek test, kai data rows (**data-driven**) | login rejected: 6 rows |
| `Given` | shuru ki halat | `Given I am logged in as "standard_user"` |
| `When` | action | `When I sort products by "Price (low to high)"` |
| `Then` | expected result (assertion) | `Then the products should be sorted by price in ascending order` |
| `And` | pichle keyword ka hi continuation | |
| `@Tag` | grouping / filter | `@Smoke`, `@Negative`, `@Excel` |
| Data table | ek step mein list | `When I add the following products to cart:` |

### Scenario Outline kaise kaam karta hai

```gherkin
Scenario Outline: Login is rejected - <case>
  When I enter username "<username>" and password "<password>"
  ...
  Examples:
    | case           | username      | password       | message                            |
    | wrong password | standard_user | wrong_password | Username and password do not match |
    | empty username |               | secret_sauce   | Username is required               |
```
pytest-bdd har row ke liye `<username>` ki jagah value rakh kar **alag test** banata hai.
Empty value `""` ban jati hai, is liye regex mein `[^"]*` (zero ya zyada characters) use kiya hai.

### Data source wali Examples (multiple Examples blocks + tags)

```gherkin
Scenario Outline: Standard user logs in with credentials from <source>
  When I log in as "standard_user" using credentials from the "<source>" data source
  @Excel
  Examples: Excel
    | source |
    | excel  |
  @Redis
  Examples: Redis
    | source |
    | redis  |
```
`pytest -m Redis` sirf Redis wali row chalayega.

---

## Hissa 7: Test data layer (Excel, CSV, Database, Redis)

### Design: Strategy pattern + Factory pattern

```
TestDataSource (abstract)        get_all(dataset), get(dataset, key)
 ├── ExcelDataSource     openpyxl se testdata.xlsx ki sheet parhta hai
 ├── CsvDataSource       csv.DictReader se users.csv waghera
 ├── DatabaseDataSource  sqlite3: seed.sql se tables banata hai, SQL SELECT chalata hai
 └── RedisDataSource     redis-py: hash + list; Excel se seed hota hai

DataSourceFactory.get("redis")  → RedisDataSource ka object (cache hota hai, dobara nahi banta)
```

### Step mein use

```python
@when(parsers.re(r'I log in as "(?P<username>[^"]*)" using credentials from the "(?P<source>...)" data source'))
def login_from_source(context, username, source):
    user = context.data_source(source).get(Dataset.USERS, username)
    #        │                     │         │
    #        │                     │         └─ Dataset enum: kaunsi sheet / table / file
    #        │                     └─ TestDataSource ka method (har class mein same naam)
    #        └─ DataSourceFactory.get(source) → sahi class ka object
    context.login_page.login(user["username"], user["password"])
```

Step ko **farq nahi parta** data Excel se aaya ya Redis se. Yahi **Strategy pattern** hai.

### Expected result bhi data mein

`users` mein `expected` column hai: `success` / `locked` / `failure`. Step
`every user in the "excel" data source should get their expected login outcome` har user se login
karta hai aur `expected` ke mutabiq check karta hai. **Excel mein nayi row = naya test case, code
change nahi.**

### Redis ki khaas baat

* Redis server ho (Docker / CI) → us mein data likha jata hai.
* Na ho → `fakeredis` (in-memory Redis) automatic. CI mein `REDIS_FALLBACK=skip` set hai aur asli Redis
  service chalti hai.

---

## Hissa 8: Baaki classes

| Class | File | Kaam | Pattern |
|---|---|---|---|
| `ConfigReader` | `framework/config/config_reader.py` | settings: CLI option > environment variable > `config.ini` | **Singleton** (poore program mein ek hi object) |
| `BrowserFactory` | `framework/driver/browser_factory.py` | chromium / firefox / webkit / chrome / msedge launch; har scenario ka naya context | **Factory** |
| `BrowserName` | same | allowed browsers ka Enum | Enum |
| `NetworkOptimizer` | `framework/driver/network_optimizer.py` | JS/CSS memory mein cache, backtrace telemetry block (slow internet par tests stable) | |
| `TestContext` | `framework/context/test_context.py` | har scenario ka object: page, page objects, logger, data | Context object |
| `ScenarioLogger` | `framework/utils/scenario_logger.py` | console log + Allure "Scenario log" | |
| `AllureHelper` | `framework/utils/allure_helper.py` | screenshot / text / file attach | |
| `PriceParser` | `framework/utils/price_parser.py` | "$29.99" → 29.99 | |

---

## Hissa 9: conftest.py ke hooks (Cucumber "Hooks" jaisa)

| Hook / fixture | Kab chalta hai | Kya karta hai |
|---|---|---|
| `pytest_addoption` | start | `--browser`, `--headed`, `--slow-mo`, `--data-source` options |
| `pytest_configure` | start | options → `ConfigReader` |
| `pytest_collection_modifyitems` | tests collect hone ke baad | `@blocker/@critical` → Allure severity, epic label |
| `browser_factory` fixture | session mein 1 dafa | browser start / stop |
| `context` fixture | har scenario | naya BrowserContext + page + TestContext; teardown mein trace/log attach |
| `pytest_bdd_before_scenario` | scenario shuru | Allure parameter `browser` |
| `pytest_bdd_after_step` | har step ke baad | log; `every_step` mode mein screenshot |
| `pytest_bdd_step_error` | step fail | screenshot + URL Allure mein |
| `pytest_runtest_makereport` | har phase | result save karta hai taa ke fixture ko pata chale test fail hua |
| `pytest_sessionfinish` | end | Allure environment, categories, executor files |

---

## Hissa 10: Reporting (Allure)

* Run ke baad `allure-results/` mein JSON files banti hain.
* `npx allure-commandline serve allure-results` → HTML report.
* Report mein: Overview (pass %), **Behaviors** (Feature → Scenario → Gherkin steps), **Categories**
  (assertion fail / timeout / data problem), Environment (browser, URL), har test ka **Scenario log**,
  fail par **screenshot**, **URL**, **Playwright trace**.

---

## Hissa 11: GitHub aur CI

* `ci.yml`: har **push**, har **pull request**, aur **main par merge** par chalta hai.
  1. `selftest` job: flake8 + `pytest -m selftest`
  2. `ui-tests`: **chromium, firefox, webkit** teeno parallel; asli Redis service
  3. `allure-report`: teeno browsers ke results merge → HTML report → artifact
  4. `deploy`: sirf `main` par: report **GitHub Pages** par
* `auto-merge.yml`: PR par `automerge` label lagao → CI green + approve hone par khud merge.
* PR template, issue templates (bug / new test / task), CODEOWNERS (review lazmi), Dependabot.
* Branches: `feature/...`, `fix/...`, `docs/...`; `main` protected.

---

## Hissa 12: Teacher ke possible sawal aur jawab

**Q1. Gherkin kahan hai?**
`tests/features/` mein 6 `.feature` files: login, form, product, checkout, ui-validation, data-sources.

**Q2. Gherkin ki line ka function kahan hai aur kaise milta hai?**
`tests/step_defs/` mein. pytest-bdd har line ko `@given/@when/@then` ke text ya regex se match karta hai.
Misaal: `When I login with username "x" and password "y"` → `login_steps.py` → `login_with()`.

**Q3. Feature file pytest tak kaise pohanchti hai?**
`tests/test_login.py` mein `scenarios("login.feature")`. Yeh har scenario ka pytest test bana deta hai.

**Q4. Step function aage kahan jata hai?**
`context.login_page` (TestContext property, LoginPage object) → `LoginPage.login()` → `enter_username()`
→ Playwright `fill()` + `expect()` assertion → browser.

**Q5. Object kahan banta hai?**
`TestContext._get()` mein, `page_class(self.page)`. Har scenario mein har page ka ek object.
`TestContext` khud `conftest.py` ke `context` fixture mein banta hai.

**Q6. POM kyun use kiya?**
Locators ek jagah, reuse, maintainability, readable tests. UI badle to sirf page class badlegi.

**Q7. Assertions kahan hain?**
Har `Then` step mein, page objects ke `assert_*` methods mein, aur har action method ke andar (value
filled, button changed). Playwright `expect()` (auto-wait) + Python `assert` (calculations).

**Q8. Scenario Outline aur Scenario mein farq?**
Outline ek template hai jo `Examples` ki har row ke liye chalta hai. 10 outlines hain, misaal login
rejected (6 rows), checkout required fields (4 rows), sorting (4 rows).

**Q9. Excel / DB / Redis se data kaise aata hai?**
`context.data_source("excel")` → `DataSourceFactory` → `ExcelDataSource.get(Dataset.USERS, "standard_user")`.
Sab sources ek interface `TestDataSource` follow karte hain.

**Q10. Naya browser kaise chalayein?** `pytest --browser firefox`. CI teeno par chalata hai.

**Q11. Naya data source kaise add hoga?** `TestDataSource` ki subclass + `DataSourceFactory.register()`.
Step change nahi hota.

**Q12. Screenshot kab aata hai?** Step fail hone par (`pytest_bdd_step_error` hook). `screenshot_mode = every_step`
karein to har step ke baad.

**Q13. Tests parallel kaise?** `pytest -n 4` (pytest-xdist). Har scenario ka alag BrowserContext, is liye
koi mix-up nahi.

**Q14. Branch merge hone par tests kaise chalte hain?** Merge = `main` par push → `ci.yml` ka
`on: push` trigger → poora suite teeno browsers par.

**Q15. Flaky tests se kaise bachte hain?** `expect()` auto-wait, `sleep()` kahin nahi, isolated contexts,
`--reruns 1` CI mein, static assets cache.

**Q16. Kaunse design patterns?** Page Object Model, Factory (Browser/DataSource), Strategy (data
sources), Singleton (ConfigReader), Component object (Header), Context object (TestContext), Template
method (`BasePage.open()` → child ka `assert_loaded()`).

---

## Hissa 13: Demo script (presentation mein kya chalana hai)

1. `pytest -m selftest`: 41 pass (data sources + POM rules), 10 second
2. `pytest -m Smoke --headed --slow-mo 500`: browser khulta hai, login, cart, checkout chalte dikhenge
3. `pytest -m Negative`: galat login / khali form ke cases
4. `pytest -m DataSources -n 4`: Excel, CSV, DB, Redis se data
5. `npx allure-commandline serve allure-results`: report dikhayein: Behaviors → ek scenario → steps → log
6. GitHub: Actions tab (3 browsers), PR template, issues, Pages report

---

## Hissa 14: Zaroori terms (quick revision)

| Term | Matlab |
|---|---|
| Locator | element dhoondne ka tareeqa (`#user-name`, `.title`, role) |
| Fixture | pytest ka setup/teardown function, test ko cheezein deta hai |
| Hook | pytest/pytest-bdd ka event function (step fail hua, scenario shuru hua) |
| Marker | tag jis se tests filter hote hain (`-m Smoke`) |
| BrowserContext | browser ke andar alag incognito profile |
| Headless | browser bina window ke chalta hai |
| Trace | Playwright ki recording: har action, DOM snapshot, network |
| CI | Continuous Integration: har change par tests khud chalna |
| Artifact | CI run ki file (report) jo download ho sakti hai |
