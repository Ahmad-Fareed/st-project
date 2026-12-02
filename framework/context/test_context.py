"""TestContext: one object per scenario that every step receives.

It owns the Playwright page and creates each Page Object the first time a step asks
for it (``context.login_page``), then reuses the same object for the rest of the
scenario. Steps therefore always work through objects:

    context.login_page.login("standard_user", "secret_sauce")
    context.products_page.assert_loaded()
"""
from __future__ import annotations

from typing import Any, TypeVar

import pytest
from playwright.sync_api import BrowserContext, Page

from framework.config import ConfigReader
from framework.data import DataSourceFactory, DataSourceUnavailableError, TestDataSource
from framework.pages import (
    BasePage, CartPage, CheckoutCompletePage, CheckoutInformationPage, CheckoutOverviewPage,
    LoginPage, ProductDetailsPage, ProductsPage,
)
from framework.utils import ScenarioLogger

P = TypeVar("P", bound=BasePage)


class TestContext:
    __test__ = False  # not a pytest test class

    # URL fragment -> page class, used by ``current_page``
    PAGES_BY_URL: dict[str, type[BasePage]] = {
        "/inventory.html": ProductsPage,
        "/inventory-item.html": ProductDetailsPage,
        "/cart.html": CartPage,
        "/checkout-step-one.html": CheckoutInformationPage,
        "/checkout-step-two.html": CheckoutOverviewPage,
        "/checkout-complete.html": CheckoutCompletePage,
    }

    def __init__(self, page: Page, browser_context: BrowserContext, config: ConfigReader,
                 log: ScenarioLogger) -> None:
        self.page = page
        self.browser_context = browser_context
        self.config = config
        self.log = log
        self.scenario_data: dict[str, Any] = {}   # share values between steps
        self._pages: dict[type, BasePage] = {}

    # ---- page objects (created once per scenario) ---------------------------------------
    def _get(self, page_class: type[P]) -> P:
        if page_class not in self._pages:
            self._pages[page_class] = page_class(self.page)
        return self._pages[page_class]  # type: ignore[return-value]

    @property
    def login_page(self) -> LoginPage:
        return self._get(LoginPage)

    @property
    def products_page(self) -> ProductsPage:
        return self._get(ProductsPage)

    @property
    def product_details_page(self) -> ProductDetailsPage:
        return self._get(ProductDetailsPage)

    @property
    def cart_page(self) -> CartPage:
        return self._get(CartPage)

    @property
    def checkout_information_page(self) -> CheckoutInformationPage:
        return self._get(CheckoutInformationPage)

    @property
    def checkout_overview_page(self) -> CheckoutOverviewPage:
        return self._get(CheckoutOverviewPage)

    @property
    def checkout_complete_page(self) -> CheckoutCompletePage:
        return self._get(CheckoutCompletePage)

    @property
    def current_page(self) -> BasePage:
        """The Page Object for whatever page the browser shows now (used by generic steps)."""
        for fragment, page_class in self.PAGES_BY_URL.items():
            if fragment in self.page.url:
                return self._get(page_class)
        return self.login_page

    # ---- data ---------------------------------------------------------------------------
    def data_source(self, name: str | None = None) -> TestDataSource:
        try:
            source = DataSourceFactory.get(name)
        except DataSourceUnavailableError as error:
            pytest.skip(str(error))   # e.g. Redis not running and redis_fallback = skip
        self.log.info(f"Using the '{source.name}' data source")
        return source
