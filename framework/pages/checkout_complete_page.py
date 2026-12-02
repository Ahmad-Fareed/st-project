"""CheckoutCompletePage: /checkout-complete.html (order confirmation)."""
from __future__ import annotations

import re

from playwright.sync_api import Page, expect

from framework.pages.base_page import BasePage


class CheckoutCompletePage(BasePage):
    URL_PATH = "/checkout-complete.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.confirmation_header = page.locator(".complete-header")
        self.confirmation_text = page.locator(".complete-text")
        self.back_home_button = page.locator("#back-to-products")

    def confirmation_message(self) -> str:
        return f"{self.confirmation_header.inner_text()} {self.confirmation_text.inner_text()}"

    # ---- assertions ---------------------------------------------------------------
    def assert_loaded(self) -> None:
        expect(self.page, "Should be on the order complete page").to_have_url(re.compile(r".*/checkout-complete\.html$"))
        self.assert_heading("Checkout: Complete!")
        expect(self.confirmation_header).to_be_visible()

    def assert_message_contains(self, text: str) -> None:
        expect(self.confirmation_header, f"Confirmation should contain '{text}'").to_contain_text(text)
        assert text in self.confirmation_message()
