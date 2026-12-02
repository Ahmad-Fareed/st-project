"""LoginPage: https://www.saucedemo.com/ (the login form)."""
from __future__ import annotations

import re

from playwright.sync_api import Page, expect

from framework.pages.base_page import BasePage


class LoginPage(BasePage):
    URL_PATH = "/"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.logo = page.locator(".login_logo")
        self.username_field = page.locator("#user-name")
        self.password_field = page.locator("#password")
        self.login_button = page.locator("#login-button")
        self.error_message = page.locator("[data-test='error']")
        self.error_close_button = page.locator(".error-button")

    # ---- actions ----------------------------------------------------------------
    def enter_username(self, username: str) -> None:
        self.username_field.fill(username)
        expect(self.username_field).to_have_value(username)

    def enter_password(self, password: str) -> None:
        self.password_field.fill(password)
        expect(self.password_field).to_have_value(password)

    def click_login(self) -> None:
        expect(self.login_button, "Login button should be enabled").to_be_enabled()
        self.login_button.click()

    def login(self, username: str, password: str) -> None:
        """Fill both fields and submit. The outcome is checked by the caller."""
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    def clear_username(self) -> None:
        self.username_field.clear()
        expect(self.username_field, "Username should be empty").to_have_value("")

    def clear_password(self) -> None:
        self.password_field.clear()
        expect(self.password_field, "Password should be empty").to_have_value("")

    def dismiss_error(self) -> None:
        expect(self.error_close_button, "Error close (X) button should be visible").to_be_visible()
        self.error_close_button.click()

    def error_text(self) -> str:
        return self.error_message.inner_text()

    # ---- assertions ---------------------------------------------------------------
    def assert_loaded(self) -> None:
        expect(self.page, "Should be on the login page").to_have_url(re.compile(r"^https://www\.saucedemo\.com/?$"))
        expect(self.login_button, "Login button should be visible").to_be_visible()

    def assert_logo_visible(self) -> None:
        expect(self.logo, "Login logo should be visible").to_be_visible()
        expect(self.logo).to_have_text("Swag Labs")

    def assert_username_field_visible(self) -> None:
        expect(self.username_field).to_be_visible()
        expect(self.username_field).to_be_editable()
        expect(self.username_field).to_have_attribute("placeholder", "Username")

    def assert_password_field_visible(self) -> None:
        expect(self.password_field).to_be_visible()
        expect(self.password_field).to_be_editable()
        expect(self.password_field, "Password should be masked").to_have_attribute("type", "password")

    def assert_login_button_visible(self) -> None:
        expect(self.login_button).to_be_visible()
        expect(self.login_button).to_have_value("Login")

    def assert_error_visible(self) -> None:
        expect(self.error_message, "An error message should be displayed").to_be_visible()

    def assert_error_contains(self, text: str) -> None:
        expect(self.error_message, f"Error should contain '{text}'").to_contain_text(text)
        assert text in self.error_text(), f"'{text}' not found in error '{self.error_text()}'"

    def assert_error_hidden(self) -> None:
        expect(self.error_message, "Error message should not be displayed").to_be_hidden()
