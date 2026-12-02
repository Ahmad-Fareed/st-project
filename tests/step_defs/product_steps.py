"""Steps for product.feature and the product parts of ui-validation.feature."""
from pytest_bdd import given, parsers, then, when

from framework.context import TestContext


# ---- Given / When -------------------------------------------------------------------------
@when(parsers.re(r'I sort products by "(?P<option>[^"]*)"'))
def sort_products(context: TestContext, option: str):
    context.products_page.sort_by(option)


@when(parsers.re(r'I open product "(?P<name>[^"]*)"'))
def open_product(context: TestContext, name: str):
    context.products_page.open_product(name)
    context.product_details_page.assert_loaded()
    context.product_details_page.assert_name(name)


@given(parsers.re(r'I add product "(?P<name>[^"]*)" to cart'))
@when(parsers.re(r'I add product "(?P<name>[^"]*)" to cart'))
def add_product(context: TestContext, name: str):
    context.products_page.add_to_cart(name)       # asserts the button turned into "Remove"
    context.scenario_data.setdefault("cart", []).append(name)


@when("I add the following products to cart:")
def add_products_from_table(context: TestContext, datatable):
    names = [row[0] for row in datatable]
    assert names, "The data table is empty"
    for name in names:
        context.products_page.add_to_cart(name)
    context.scenario_data["cart"] = names


@when(parsers.re(r'I remove product "(?P<name>[^"]*)" from cart'))
def remove_product(context: TestContext, name: str):
    context.products_page.remove_from_cart(name)  # asserts the button turned back into "Add to cart"


@when("I click Add to cart on the details page")
def add_from_details(context: TestContext):
    context.product_details_page.add_to_cart()


@when("I click Back to products")
def back_to_products(context: TestContext):
    context.product_details_page.back_to_products()
    context.products_page.assert_loaded()


# ---- Then -----------------------------------------------------------------------------
@then(parsers.re(r"the products should be sorted by (?P<field>price|name) in (?P<direction>ascending|descending) order"))
def products_sorted(context: TestContext, field: str, direction: str):
    context.products_page.assert_sorted(field, direction)


@then(parsers.re(r"the cart badge should show (?P<count>\d+) items?"), converters={"count": int})
def cart_badge_count(context: TestContext, count: int):
    context.current_page.header.assert_cart_count(count)


@then("the cart badge should not be displayed")
def cart_badge_hidden(context: TestContext):
    context.current_page.header.assert_cart_badge_hidden()


@then(parsers.re(r'product "(?P<name>[^"]*)" should show the "(?P<label>[^"]*)" button'))
def product_button(context: TestContext, name: str, label: str):
    context.products_page.assert_button_label(name, label)


@then("the cart should contain exactly those products")
def cart_contains_exactly(context: TestContext):
    expected = context.scenario_data.get("cart", [])
    assert expected, "No products were added in this scenario"
    context.current_page.header.open_cart()
    context.cart_page.assert_loaded()
    context.cart_page.assert_contains_exactly(expected)


@then("I should be on the product details page")
def on_details_page(context: TestContext):
    context.product_details_page.assert_loaded()


@then("I should see the product image")
def product_image(context: TestContext):
    context.product_details_page.assert_image_visible()


@then("the details page should show the Remove button")
def details_remove_button(context: TestContext):
    context.product_details_page.assert_remove_visible()


@then("I should see the product sort dropdown")
def sort_dropdown(context: TestContext):
    context.products_page.assert_sort_dropdown_visible()


@then(parsers.re(r"the page should list (?P<count>\d+) products"), converters={"count": int})
def product_count(context: TestContext, count: int):
    context.products_page.assert_product_count(count)


@then("every product should show a name, price, image and Add to cart button")
def every_card_complete(context: TestContext):
    context.products_page.assert_every_card_complete()


@then("every product image should have a valid source")
def every_image_has_source(context: TestContext):
    context.products_page.assert_every_image_has_source()


@then(parsers.re(r'I should see the product name "(?P<name>[^"]*)"'))
def details_name(context: TestContext, name: str):
    context.product_details_page.assert_name(name)


@then("I should see the product description")
def details_description(context: TestContext):
    context.product_details_page.assert_description_visible()


@then("I should see the product price")
def details_price(context: TestContext):
    context.product_details_page.assert_price_visible()


@then("I should see the Add to cart button on the details page")
def details_add_button(context: TestContext):
    context.product_details_page.assert_add_to_cart_visible()


@then("I should see the Back to products button")
def details_back_button(context: TestContext):
    context.product_details_page.assert_back_button_visible()
