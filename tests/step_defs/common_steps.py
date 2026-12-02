"""Steps shared by several features: opening the site, logging in, generic page checks.

Flow of every step:  Gherkin line  ->  function below  ->  Page Object method  ->  Playwright
Every step ends with an assertion (directly, or inside the Page Object method it calls).
"""
from pytest_bdd import given, parsers, then, when

from framework.context import TestContext
from framework.data import Dataset


# ---- Given ----------------------------------------------------------------------------
@given("I am on the SauceDemo login page")
def open_login_page(context: TestContext):
    context.login_page.open()                      # open() asserts the login page loaded
    context.log.info("Opened the login page")


@given(parsers.re(r'I am logged in as "(?P<username>[^"]*)"'))
def logged_in_as(context: TestContext, username: str):
    user = context.data_source().get(Dataset.USERS, username)   # credentials come from test data
    assert user["expected"] == "success", f"'{username}' cannot log in (expected={user['expected']})"
    context.login_page.open()
    context.login_page.login(user["username"], user["password"])
    context.products_page.assert_loaded()
    context.log.info(f"Logged in as {username}")


# ---- When -----------------------------------------------------------------------------
@given("I open the cart")
@when("I open the cart")
def open_cart(context: TestContext):
    context.current_page.header.open_cart()
    context.cart_page.assert_loaded()


@when("I log out using the side menu")
def log_out(context: TestContext):
    context.products_page.header.logout()
    context.login_page.assert_loaded()


# ---- Then -----------------------------------------------------------------------------
@then("I should be redirected to the products page")
def on_products_page(context: TestContext):
    context.products_page.assert_loaded()


@then("I should be redirected to the login page")
def on_login_page(context: TestContext):
    context.login_page.assert_loaded()


@then(parsers.re(r'I should see the page heading "(?P<heading>[^"]*)"'))
def page_heading(context: TestContext, heading: str):
    context.current_page.assert_heading(heading)


@then(parsers.re(r'the page URL should contain "(?P<fragment>[^"]*)"'))
def url_contains(context: TestContext, fragment: str):
    context.current_page.assert_url_contains(fragment)


@then(parsers.re(r'the browser title should be "(?P<title>[^"]*)"'))
def browser_title(context: TestContext, title: str):
    context.current_page.assert_title(title)


@then("the header should show the app logo, cart icon and menu button")
def header_visible(context: TestContext):
    context.current_page.header.assert_visible()
