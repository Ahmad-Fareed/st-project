"""CheckoutOverviewPage: /checkout-step-two.html (items, item total, tax, total)."""
from __future__ import annotations

import re

from playwright.sync_api import Page, expect

from framework.pages.base_page import BasePage
from framework.utils import PriceParser


class CheckoutOverviewPage(BasePage):
    URL_PATH = "/checkout-step-two.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.items = page.locator(".cart_item")
        self.item_prices = page.locator(".cart_item .inventory_item_price")
        self.subtotal_label = page.locator(".summary_subtotal_label")
        self.tax_label = page.locator(".summary_tax_label")
        self.total_label = page.locator(".summary_total_label")
        self.finish_button = page.locator("#finish")
        self.cancel_button = page.locator("#cancel")

    # ---- actions ----------------------------------------------------------------
    def finish(self) -> None:
        expect(self.finish_button, "Finish button should be enabled").to_be_enabled()
        self.finish_button.click()

    # ---- queries ----------------------------------------------------------------
    def subtotal(self) -> float:
        return PriceParser.parse(self.subtotal_label.inner_text())

    def tax(self) -> float:
        return PriceParser.parse(self.tax_label.inner_text())

    def total(self) -> float:
        return PriceParser.parse(self.total_label.inner_text())

    def prices(self) -> list[float]:
        return PriceParser.parse_all(self.item_prices.all_inner_texts())

    # ---- assertions ---------------------------------------------------------------
    def assert_loaded(self) -> None:
        expect(self.page, "Should be on checkout step two").to_have_url(re.compile(r".*/checkout-step-two\.html$"))
        self.assert_heading("Checkout: Overview")

    def assert_item_count(self, expected: int) -> None:
        expect(self.items, f"Overview should list {expected} item(s)").to_have_count(expected)

    def assert_item_total_is_sum_of_prices(self) -> None:
        expected = round(sum(self.prices()), 2)
        assert self.subtotal() == expected, f"Item total {self.subtotal()} != sum of prices {expected}"

    def assert_total_is_subtotal_plus_tax(self) -> None:
        expected = round(self.subtotal() + self.tax(), 2)
        assert self.total() == expected, f"Total {self.total()} != item total + tax {expected}"
