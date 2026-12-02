"""Steps for login.feature and the login part of form.feature / ui-validation.feature."""
import re

from playwright.sync_api import expect
from pytest_bdd import parsers, then, when

from framework.context import TestContext


# ---- When -----------------------------------------------------------------------------
@when(parsers.re(r'I login with username "(?P<username>[^"]*)" and password "(?P<password>[^"]*)"'))
def login_with(context: TestContext, username: str, password: str):
    context.login_page.login(username, password)


@when(parsers.re(r'I enter username "(?P<username>[^"]*)" and password "(?P<password>[^"]*)"'))
def enter_credentials(context: TestContext, username: str, password: str):
    context.login_page.enter_username(username)
    context.login_page.enter_password(password)


@when(parsers.re(r'I enter username "(?P<username>[^"]*)"'))
def enter_username(context: TestContext, username: str):
    context.login_page.enter_username(username)


@when(parsers.re(r'I enter password "(?P<password>[^"]*)"'))
def enter_password(context: TestContext, password: str):
    context.login_page.enter_password(password)


@when("I leave the username field empty")
def leave_username_empty(context: TestContext):
    context.login_page.clear_username()


@when("I leave the password field empty")
def leave_password_empty(context: TestContext):
    context.login_page.clear_password()


@when("I click the login button")
def click_login(context: TestContext):
    context.login_page.click_login()


@when("I clear the username and password fields")
def clear_fields(context: TestContext):
    context.login_page.clear_username()
    context.login_page.clear_password()


@when("I dismiss the error message")
def dismiss_error(context: TestContext):
    context.login_page.dismiss_error()


# ---- Then -----------------------------------------------------------------------------
@then("I should see an error message")
def error_visible(context: TestContext):
    context.login_page.assert_error_visible()


@then(parsers.re(r'the error message should contain "(?P<message>[^"]*)"'))
def error_contains(context: TestContext, message: str):
    context.login_page.assert_error_contains(message)


@then("I should remain on the login page")
def remain_on_login(context: TestContext):
    context.login_page.assert_loaded()
    expect(context.page, "Login must not reach the products page").not_to_have_url(re.compile(r".*inventory\.html"))


@then("the error message should still be displayed")
def error_still_displayed(context: TestContext):
    context.login_page.assert_error_visible()


@then("the error message should not be displayed")
def error_not_displayed(context: TestContext):
    context.login_page.assert_error_hidden()


@then("I should see the login logo")
def login_logo(context: TestContext):
    context.login_page.assert_logo_visible()


@then("I should see the username field")
def username_field(context: TestContext):
    context.login_page.assert_username_field_visible()


@then("I should see the password field")
def password_field(context: TestContext):
    context.login_page.assert_password_field_visible()


@then("I should see the login button")
def login_button(context: TestContext):
    context.login_page.assert_login_button_visible()
