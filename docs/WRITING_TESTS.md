# Writing tests

Example: we add **"A user can remove an item from the cart page"**.

## Step 1: write the scenario in Gherkin

`tests/features/product.feature` (or a new `.feature` file):

```gherkin
  @Positive
  Scenario: Remove an item from the cart page
    Given I add product "Sauce Labs Backpack" to cart
    And I open the cart
    When I remove "Sauce Labs Backpack" from the cart page
    Then the cart should list 0 items
```

Reuse existing steps first. Find them with: `pytest --collect-only` (undefined steps are reported), or
search `tests/step_defs/`.

A **new feature file** also needs a binding module, e.g. `tests/test_wishlist.py`:

```python
from pytest_bdd import scenarios
scenarios("wishlist.feature")
```

## Step 2: add the page-object method (locators + action + assertion)

`framework/pages/cart_page.py`:

```python
    def remove_item(self, product_name: str) -> None:
        item = self.cart_items.filter(has=self.page.get_by_text(product_name, exact=True))
        item.get_by_role("button", name="Remove").click()
        expect(item, f"'{product_name}' should be gone from the cart").to_have_count(0)
```

Rules:
* locators only in page objects
* every action asserts its own result
* checks go in `assert_*` methods and use `expect()` (it auto-waits)

## Step 3: add the step definition (glue only)

`tests/step_defs/cart_checkout_steps.py`:

```python
@when(parsers.re(r'I remove "(?P<name>[^"]*)" from the cart page'))
def remove_from_cart_page(context: TestContext, name: str):
    context.cart_page.remove_item(name)
```

* use `parsers.re` with named groups; `[^"]*` also matches empty strings from Examples
* use `converters={"count": int}` for numbers
* a step used with both `Given` and `When` gets both decorators

## Step 4: run it

```bash
pytest -m Product --headed --slow-mo 300
```

## Data-driven tests

**Inline data**: Scenario Outline + Examples (one test per row):

```gherkin
  Scenario Outline: Login is rejected - <case>
    When I enter username "<username>" and password "<password>"
    ...
    Examples:
      | case           | username      | password       |
      | wrong password | standard_user | wrong_password |
```

**External data**: name the source in the step; the step reads it through `context.data_source(name)`:

```gherkin
    @Excel
    Examples: Excel
      | source |
      | excel  |
```

**Data table** (a list in one step): the step function receives the `datatable` argument:

```gherkin
    When I add the following products to cart:
      | Sauce Labs Backpack   |
      | Sauce Labs Bike Light |
```

## Tags

Tags become pytest markers. Register new tags in `pytest.ini` (`--strict-markers` rejects unknown tags).

| Tag | Meaning |
|---|---|
| `@Regression` | full suite (on every feature) |
| `@Smoke` | the most important quick checks |
| `@Positive` / `@Negative` | happy path / error handling |
| `@DataDriven` | runs once per data row |
| `@Login` `@Form` `@Product` `@Checkout` `@UIValidation` `@DataSources` | feature |
| `@Excel` `@CSV` `@Database` `@Redis` | data source used |
| `@blocker` `@critical` | Allure severity |
