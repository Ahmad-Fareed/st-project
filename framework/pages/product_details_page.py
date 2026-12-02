"""ProductDetailsPage: /inventory-item.html?id=N (one product)."""
from __future__ import annotations

import re

from playwright.sync_api import Page, expect

from framework.pages.base_page import BasePage
from framework.utils import PriceParser


class ProductDetailsPage(BasePage):
    URL_PATH = "/inventory-item.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.name = page.locator(".inventory_details_name")
        self.description = page.locator(".inventory_details_desc")
        self.price = page.locator(".inventory_details_price")
        self.image = page.locator("img.inventory_details_img")
        self.back_button = page.locator("#back-to-products")
        self.add_to_cart_button = page.get_by_role("button", name="Add to cart", exact=True)
        self.remove_button = page.get_by_role("button", name="Remove", exact=True)

    # ---- actions ----------------------------------------------------------------
    def add_to_cart(self) -> None:
        self.add_to_cart_button.click()
        expect(self.remove_button, "Remove button should replace Add to cart").to_be_visible()

    def back_to_products(self) -> None:
        expect(self.back_button, "Back to products should be visible").to_be_visible()
        self.back_button.click()

    def price_value(self) -> float:
        return PriceParser.parse(self.price.inner_text())

    # ---- assertions ---------------------------------------------------------------
    def assert_loaded(self) -> None:
        expect(self.page, "Should be on a product details page").to_have_url(re.compile(r".*/inventory-item\.html\?id=\d+"))
        expect(self.name).to_be_visible()

    def assert_name(self, expected: str) -> None:
        expect(self.name, f"Product name should be '{expected}'").to_have_text(expected)

    def assert_description_visible(self) -> None:
        expect(self.description).to_be_visible()
        expect(self.description).not_to_be_empty()

    def assert_price_visible(self) -> None:
        expect(self.price).to_have_text(re.compile(r"^\$\d+\.\d{2}$"))

    def assert_image_visible(self) -> None:
        expect(self.image).to_be_visible()
        src = self.image.get_attribute("src")
        assert src, "Product image has no src"

    def assert_add_to_cart_visible(self) -> None:
        expect(self.add_to_cart_button).to_be_visible()
        expect(self.add_to_cart_button).to_be_enabled()

    def assert_remove_visible(self) -> None:
        expect(self.remove_button).to_be_visible()

    def assert_back_button_visible(self) -> None:
        expect(self.back_button).to_be_visible()
        expect(self.back_button).to_have_text("Back to products")
