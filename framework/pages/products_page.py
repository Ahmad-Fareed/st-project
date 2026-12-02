"""ProductsPage: /inventory.html (product list, sorting, add/remove to cart)."""
from __future__ import annotations

import re

from playwright.sync_api import Locator, Page, expect

from framework.pages.base_page import BasePage
from framework.utils import PriceParser


class ProductsPage(BasePage):
    URL_PATH = "/inventory.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.items = page.locator(".inventory_item")
        self.item_names = page.locator(".inventory_item_name")
        self.item_prices = page.locator(".inventory_item_price")
        self.item_images = page.locator(".inventory_item_img img")
        self.sort_dropdown = page.locator(".product_sort_container")
        self.active_sort_option = page.locator(".active_option")

    # ---- locators for one product -----------------------------------------------------
    def item(self, product_name: str) -> Locator:
        return self.items.filter(has=self.page.get_by_text(product_name, exact=True))

    def add_to_cart_button(self, product_name: str) -> Locator:
        return self.item(product_name).get_by_role("button", name="Add to cart", exact=True)

    def remove_button(self, product_name: str) -> Locator:
        return self.item(product_name).get_by_role("button", name="Remove", exact=True)

    # ---- actions ----------------------------------------------------------------
    def add_to_cart(self, product_name: str) -> None:
        expect(self.item(product_name), f"Product '{product_name}' should be listed").to_have_count(1)
        self.add_to_cart_button(product_name).click()
        expect(self.remove_button(product_name), f"'{product_name}' should now show Remove").to_be_visible()

    def remove_from_cart(self, product_name: str) -> None:
        self.remove_button(product_name).click()
        expect(self.add_to_cart_button(product_name), f"'{product_name}' should show Add to cart again").to_be_visible()

    def open_product(self, product_name: str) -> None:
        expect(self.item(product_name), f"Product '{product_name}' should be listed").to_have_count(1)
        self.item(product_name).locator(".inventory_item_name").click()

    def sort_by(self, visible_label: str) -> None:
        self.sort_dropdown.select_option(label=visible_label)
        expect(self.active_sort_option, f"Sort option should be '{visible_label}'").to_have_text(visible_label)

    # ---- queries ----------------------------------------------------------------
    def product_names(self) -> list[str]:
        expect(self.item_names.first).to_be_visible()
        return self.item_names.all_inner_texts()

    def product_prices(self) -> list[float]:
        expect(self.item_prices.first).to_be_visible()
        return PriceParser.parse_all(self.item_prices.all_inner_texts())

    def price_of(self, product_name: str) -> float:
        return PriceParser.parse(self.item(product_name).locator(".inventory_item_price").inner_text())

    # ---- assertions ---------------------------------------------------------------
    def assert_loaded(self) -> None:
        expect(self.page, "Should be on the products page").to_have_url(re.compile(r".*/inventory\.html$"))
        self.assert_heading("Products")
        expect(self.items.first, "At least one product should be listed").to_be_visible()

    def assert_sorted(self, field: str, direction: str) -> None:
        assert field in ("price", "name"), f"Unknown sort field '{field}'"
        assert direction in ("ascending", "descending"), f"Unknown direction '{direction}'"
        actual = self.product_prices() if field == "price" else self.product_names()
        expected = sorted(actual, reverse=(direction == "descending"))
        assert actual == expected, f"Products not sorted by {field} {direction}.\nActual:   {actual}\nExpected: {expected}"

    def assert_product_count(self, expected: int) -> None:
        expect(self.items, f"Page should list {expected} products").to_have_count(expected)

    def assert_button_label(self, product_name: str, label: str) -> None:
        button = self.item(product_name).get_by_role("button", name=label, exact=True)
        expect(button, f"'{product_name}' should show the '{label}' button").to_be_visible()

    def assert_sort_dropdown_visible(self) -> None:
        expect(self.sort_dropdown).to_be_visible()
        expect(self.sort_dropdown.locator("option"), "Sort dropdown should have 4 options").to_have_count(4)

    def assert_every_card_complete(self) -> None:
        count = self.items.count()
        assert count > 0, "No products on the page"
        for index in range(count):
            card = self.items.nth(index)
            card.scroll_into_view_if_needed()
            name = card.locator(".inventory_item_name")
            expect(name).to_be_visible()
            expect(name).not_to_be_empty()
            expect(card.locator(".inventory_item_price")).to_have_text(re.compile(r"^\$\d+\.\d{2}$"))
            # the image element must exist, describe the product and point at an image file
            # (whether the pixels finished downloading is a network matter, not a UI defect)
            image = card.locator("img")
            expect(image).to_be_attached()
            expect(image).to_have_attribute("alt", name.inner_text())
            expect(image).to_have_attribute("src", re.compile(r"\.(jpg|jpeg|png|webp|svg)$"))
            expect(card.get_by_role("button", name="Add to cart")).to_be_visible()

    def assert_every_image_has_source(self) -> None:
        count = self.item_images.count()
        assert count > 0, "No product images found"
        for index in range(count):
            src = self.item_images.nth(index).get_attribute("src")
            assert src and src.strip(), f"Image {index + 1} has no src"
            assert re.search(r"\.(jpg|jpeg|png|webp|svg)$", src), f"Image {index + 1} src is not an image: {src}"
