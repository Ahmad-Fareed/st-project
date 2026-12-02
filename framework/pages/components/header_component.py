"""HeaderComponent: the top bar (logo, cart icon, burger menu) shown on every logged-in page.

It is a *component*, not a page: pages contain it (``page_object.header``) instead of
repeating the same locators in every class.
"""
from __future__ import annotations

from playwright.sync_api import Page, expect


class HeaderComponent:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.app_logo = page.locator(".app_logo")
        self.cart_link = page.locator(".shopping_cart_link")
        self.cart_badge = page.locator(".shopping_cart_badge")
        self.menu_button = page.locator("#react-burger-menu-btn")
        self.logout_link = page.locator("#logout_sidebar_link")

    # ---- actions ----------------------------------------------------------------
    def open_cart(self) -> None:
        expect(self.cart_link, "Cart icon should be visible").to_be_visible()
        self.cart_link.click()

    def open_menu(self) -> None:
        self.menu_button.click()
        expect(self.logout_link, "Side menu should open and show Logout").to_be_visible()

    def logout(self) -> None:
        self.open_menu()
        self.logout_link.click()

    # ---- queries ----------------------------------------------------------------
    def cart_count(self) -> int:
        return int(self.cart_badge.inner_text().strip()) if self.cart_badge.count() else 0

    # ---- assertions ---------------------------------------------------------------
    def assert_visible(self) -> None:
        expect(self.app_logo, "App logo should be visible").to_be_visible()
        expect(self.app_logo).to_have_text("Swag Labs")
        expect(self.cart_link, "Cart icon should be visible").to_be_visible()
        expect(self.menu_button, "Menu button should be visible").to_be_visible()

    def assert_cart_count(self, expected: int) -> None:
        expect(self.cart_badge, f"Cart badge should show {expected}").to_have_text(str(expected))
        assert self.cart_count() == expected, f"Cart count {self.cart_count()} != {expected}"

    def assert_cart_badge_hidden(self) -> None:
        expect(self.cart_badge, "Cart badge should not be displayed").to_be_hidden()
        assert self.cart_count() == 0, "Cart should be empty"
