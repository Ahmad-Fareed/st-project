"""BasePage: the parent class of every Page Object."""
from __future__ import annotations

import re
from abc import ABC, abstractmethod

from playwright.sync_api import Page, expect

from framework.config import ConfigReader
from framework.pages.components.header_component import HeaderComponent


class BasePage(ABC):
    """Everything all pages share: the Playwright ``page``, navigation, the page heading,
    URL/title checks and the header component.

    Rules every Page Object follows:
      * locators are defined once, in ``__init__``  (if the UI changes, fix it in one place)
      * action methods (click, fill...) assert their own effect
      * ``assert_*`` methods hold the checks, using Playwright's auto-waiting ``expect``
      * step definitions never touch locators directly, they only call page methods
    """

    URL_PATH: str = "/"  # each page sets its own path, e.g. "/cart.html"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.config = ConfigReader()
        self.heading = page.locator(".title")
        self.header = HeaderComponent(page)

    # ---- navigation -------------------------------------------------------------
    def open(self) -> "BasePage":
        """Navigate straight to this page and assert that it loaded."""
        response = self.page.goto(self.config.base_url + self.URL_PATH, wait_until="domcontentloaded")
        assert response is None or response.ok, f"GET {self.URL_PATH} returned HTTP {response.status}"
        self.assert_loaded()
        return self

    @abstractmethod
    def assert_loaded(self) -> None:
        """Every page must say how to recognise that it is displayed."""

    # ---- shared assertions --------------------------------------------------------
    def assert_heading(self, expected: str) -> None:
        expect(self.heading, f"Page heading should be '{expected}'").to_have_text(expected)

    def assert_url_contains(self, fragment: str) -> None:
        expect(self.page, f"URL should contain '{fragment}'").to_have_url(re.compile(f".*{re.escape(fragment)}.*"))

    def assert_title(self, expected: str) -> None:
        expect(self.page, f"Browser title should be '{expected}'").to_have_title(expected)

    @property
    def current_url(self) -> str:
        return self.page.url
