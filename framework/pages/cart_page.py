"""CartPage: /cart.html."""
from __future__ import annotations

import re

from playwright.sync_api import Page, expect

from framework.pages.base_page import BasePage


class CartPage(BasePage):
    URL_PATH = "/cart.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.cart_items = page.locator(".cart_item")
        self.item_names = page.locator(".cart_item .inventory_item_name")
        self.continue_shopping_button = page.locator("#continue-shopping")
        self.checkout_button = page.locator("#checkout")

    # ---- actions ----------------------------------------------------------------
    def continue_shopping(self) -> None:
        expect(self.continue_shopping_button, "Continue Shopping should be visible").to_be_visible()
        self.continue_shopping_button.click()

    def checkout(self) -> None:
        expect(self.checkout_button, "Checkout button should be enabled").to_be_enabled()
        self.checkout_button.click()

    # ---- queries ----------------------------------------------------------------
    def names_in_cart(self) -> list[str]:
        return self.item_names.all_inner_texts()

    # ---- assertions ---------------------------------------------------------------
    def assert_loaded(self) -> None:
        expect(self.page, "Should be on the cart page").to_have_url(re.compile(r".*/cart\.html$"))
        self.assert_heading("Your Cart")

    def assert_item_count(self, expected: int) -> None:
        expect(self.cart_items, f"Cart should list {expected} item(s)").to_have_count(expected)

    def assert_contains_exactly(self, expected_names: list[str]) -> None:
        self.assert_item_count(len(expected_names))
        actual = self.names_in_cart()
        assert sorted(actual) == sorted(expected_names), f"Cart has {actual}, expected {expected_names}"

    def assert_continue_shopping_visible(self) -> None:
        expect(self.continue_shopping_button).to_be_visible()
        expect(self.continue_shopping_button).to_have_text("Continue Shopping")

    def assert_checkout_visible(self) -> None:
        expect(self.checkout_button).to_be_visible()
        expect(self.checkout_button).to_have_text("Checkout")
