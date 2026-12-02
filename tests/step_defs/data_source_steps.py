"""Data-driven steps: the input AND the expected result come from an external data source
named in the feature file ("excel", "csv", "database" or "redis")."""
import re

from playwright.sync_api import expect
from pytest_bdd import parsers, then, when

from framework.context import TestContext
from framework.data import Dataset

SOURCE = r'"(?P<source>excel|csv|database|redis)"'


def assert_login_outcome(context: TestContext, username: str, expected: str) -> None:
    """success -> products page, locked -> locked-out error, failure -> wrong credentials error."""
    if expected == "success":
        context.products_page.assert_loaded()
    elif expected == "locked":
        context.login_page.assert_error_contains("Sorry, this user has been locked out")
    elif expected == "failure":
        context.login_page.assert_error_contains("Username and password do not match")
    else:
        raise AssertionError(f"Unknown expected outcome '{expected}' for {username}")
    context.log.info(f"Login outcome for {username} = {expected} (as expected)")


@when(parsers.re(rf'I log in as "(?P<username>[^"]*)" using credentials from the {SOURCE} data source'))
def login_from_source(context: TestContext, username: str, source: str):
    user = context.data_source(source).get(Dataset.USERS, username)
    assert user["username"] == username, f"{source} returned the wrong user: {user}"
    context.login_page.login(user["username"], user["password"])


@then(parsers.re(rf'the login outcome should match the expected result for "(?P<username>[^"]*)" in the {SOURCE} data source'))
def login_outcome_matches(context: TestContext, username: str, source: str):
    expected = context.data_source(source).get(Dataset.USERS, username)["expected"]
    assert_login_outcome(context, username, expected)


@then(parsers.re(rf"every user in the {SOURCE} data source should get their expected login outcome"))
def every_user_outcome(context: TestContext, source: str):
    users = context.data_source(source).get_all(Dataset.USERS)
    assert users, f"No users found in the {source} data source"
    for user in users:
        context.browser_context.clear_cookies()          # start every login logged out
        context.login_page.open()
        context.login_page.login(user["username"], user["password"])
        assert_login_outcome(context, user["username"], user["expected"])
    context.log.info(f"Verified {len(users)} users from {source}")


@then(parsers.re(rf"every product price on the page should match the {SOURCE} data source"))
def prices_match(context: TestContext, source: str):
    products = context.data_source(source).get_all(Dataset.PRODUCTS)
    assert products, f"No products found in the {source} data source"
    for product in products:
        expected = float(product["price"])
        actual = context.products_page.price_of(product["product_name"])
        context.log.info(f"{product['product_name']}: site ${actual} / {source} ${expected}")
        assert actual == expected, f"Price mismatch for {product['product_name']}: site {actual}, {source} {expected}"


@then(parsers.re(rf'the product details should match the {SOURCE} record for "(?P<name>[^"]*)"'))
def details_match(context: TestContext, source: str, name: str):
    product = context.data_source(source).get(Dataset.PRODUCTS, name)
    context.product_details_page.assert_name(product["product_name"])
    actual = context.product_details_page.price_value()
    assert actual == float(product["price"]), f"Details price {actual} != {source} price {product['price']}"
    expect(context.product_details_page.description).to_contain_text(re.compile(re.escape(product["description"][:20])))


@when(parsers.re(rf'I fill checkout information for customer "(?P<customer>[^"]*)" from the {SOURCE} data source'))
def checkout_from_source(context: TestContext, customer: str, source: str):
    data = context.data_source(source).get(Dataset.CHECKOUT, customer)
    context.log.info(f"Checkout data from {source}: {data}")
    context.checkout_information_page.fill(data["first_name"], data["last_name"], data["zip_code"])
