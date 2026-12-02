"""CheckoutInformationPage: /checkout-step-one.html (first name, last name, postal code)."""
from __future__ import annotations

import re

from playwright.sync_api import Page, expect

from framework.pages.base_page import BasePage


class CheckoutInformationPage(BasePage):
    URL_PATH = "/checkout-step-one.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.first_name_field = page.locator("#first-name")
        self.last_name_field = page.locator("#last-name")
        self.postal_code_field = page.locator("#postal-code")
        self.continue_button = page.locator("#continue")
        self.cancel_button = page.locator("#cancel")
        self.error_message = page.locator("[data-test='error']")

    # ---- actions ----------------------------------------------------------------
    def enter_first_name(self, value: str) -> None:
        self.first_name_field.fill(value)
        expect(self.first_name_field).to_have_value(value)

    def enter_last_name(self, value: str) -> None:
        self.last_name_field.fill(value)
        expect(self.last_name_field).to_have_value(value)

    def enter_postal_code(self, value: str) -> None:
        self.postal_code_field.fill(value)
        expect(self.postal_code_field).to_have_value(value)

    def fill(self, first_name: str, last_name: str, postal_code: str) -> None:
        self.enter_first_name(first_name)
        self.enter_last_name(last_name)
        self.enter_postal_code(postal_code)

    def click_continue(self) -> None:
        expect(self.continue_button, "Continue button should be enabled").to_be_enabled()
        self.continue_button.click()

    # def cancel(self) -> None:
    #     expect(self.cancel_button, "Cancel button should be visible").to_be_visible()
    #     self.cancel_button.click()

    # # ---- assertions ---------------------------------------------------------------
    # def assert_loaded(self) -> None:
    #     expect(self.page, "Should be on checkout step one").to_have_url(re.compile(r".*/checkout-step-one\.html$"))
    #     self.assert_heading("Checkout: Your Information")

    # def assert_error_contains(self, text: str) -> None:
    #     expect(self.error_message, f"Checkout error should contain '{text}'").to_contain_text(text)
