"""Steps for checkout.feature and the cart/checkout parts of form.feature / ui-validation.feature."""
from pytest_bdd import given, parsers, then, when

from framework.context import TestContext


# ---- Given / When -------------------------------------------------------------------------
@given("I click checkout")
@when("I click checkout")
def click_checkout(context: TestContext):
    context.cart_page.checkout()
    context.checkout_information_page.assert_loaded()


@when(parsers.re(r'I fill checkout information with "(?P<first>[^"]*)" "(?P<last>[^"]*)" "(?P<zip_code>[^"]*)"'))
def fill_checkout(context: TestContext, first: str, last: str, zip_code: str):
    context.checkout_information_page.fill(first, last, zip_code)   # asserts each field's value


@when(parsers.re(r'I enter first name "(?P<value>[^"]*)"'))
def enter_first_name(context: TestContext, value: str):
    context.checkout_information_page.enter_first_name(value)


@when(parsers.re(r'I enter last name "(?P<value>[^"]*)"'))
def enter_last_name(context: TestContext, value: str):
    context.checkout_information_page.enter_last_name(value)


@when(parsers.re(r'I enter postal code "(?P<value>[^"]*)"'))
def enter_postal_code(context: TestContext, value: str):
    context.checkout_information_page.enter_postal_code(value)


@when("I continue to the overview")
def continue_to_overview(context: TestContext):
    context.checkout_information_page.click_continue()


@when("I finish the order")
def finish_order(context: TestContext):
    context.checkout_overview_page.finish()


@when("I cancel the checkout")
def cancel_checkout(context: TestContext):
    context.checkout_information_page.cancel()


@when("I continue shopping")
def continue_shopping(context: TestContext):
    context.cart_page.continue_shopping()


# ---- Then -----------------------------------------------------------------------------
@then("I should be on the checkout overview page")
def on_overview(context: TestContext):
    context.checkout_overview_page.assert_loaded()


@then("I should see the order confirmation")
def order_confirmation(context: TestContext):
    context.checkout_complete_page.assert_loaded()


@then(parsers.re(r'the confirmation message should contain "(?P<text>[^"]*)"'))
def confirmation_contains(context: TestContext, text: str):
    context.checkout_complete_page.assert_message_contains(text)


@then(parsers.re(r'I should see a checkout error containing "(?P<message>[^"]*)"'))
def checkout_error(context: TestContext, message: str):
    context.checkout_information_page.assert_loaded()          # still on step one
    context.checkout_information_page.assert_error_contains(message)


@then(parsers.re(r"the overview should list (?P<count>\d+) items?"), converters={"count": int})
def overview_count(context: TestContext, count: int):
    context.checkout_overview_page.assert_item_count(count)


@then("the item total should equal the sum of the product prices")
def item_total(context: TestContext):
    context.checkout_overview_page.assert_item_total_is_sum_of_prices()


@then("the order total should equal item total plus tax")
def order_total(context: TestContext):
    context.checkout_overview_page.assert_total_is_subtotal_plus_tax()


@then("I should be on the cart page")
def on_cart_page(context: TestContext):
    context.cart_page.assert_loaded()


@then(parsers.re(r"the cart should list (?P<count>\d+) items?"), converters={"count": int})
def cart_count(context: TestContext, count: int):
    context.cart_page.assert_item_count(count)


@then("I should see the continue shopping button")
def continue_shopping_button(context: TestContext):
    context.cart_page.assert_continue_shopping_visible()


@then("I should see the checkout button")
def checkout_button(context: TestContext):
    context.cart_page.assert_checkout_visible()
