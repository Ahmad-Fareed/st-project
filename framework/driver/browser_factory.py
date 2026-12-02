"""BrowserFactory: starts Playwright and creates browsers / browser contexts."""
from __future__ import annotations

from enum import Enum
from pathlib import Path

from playwright.sync_api import Browser, BrowserContext, Playwright, sync_playwright

from framework.config import ConfigReader, PROJECT_ROOT
from framework.driver.network_optimizer import NetworkOptimizer


class BrowserName(str, Enum):
    """Every browser the framework can run on. Adding a browser = add one line here."""

    CHROMIUM = "chromium"
    FIREFOX = "firefox"
    WEBKIT = "webkit"
    CHROME = "chrome"      # installed Google Chrome (Chromium engine, "chrome" channel)
    MSEDGE = "msedge"      # installed Microsoft Edge (Chromium engine, "msedge" channel)

    @classmethod
    def from_string(cls, value: str) -> "BrowserName":
        try:
            return cls(value.strip().lower())
        except ValueError as error:
            allowed = ", ".join(b.value for b in cls)
            raise ValueError(f"Unknown browser '{value}'. Use one of: {allowed}") from error


class BrowserFactory:
    """Factory pattern: hides *how* each browser is launched from the rest of the code.

    One browser is started per test session (fast); every scenario then gets its own
    fresh ``BrowserContext`` (an isolated, incognito-like profile) so tests never share
    cookies, cart contents or logins.
    """

    VIDEO_DIR = PROJECT_ROOT / "test-output" / "videos"

    def __init__(self, config: ConfigReader) -> None:
        self._config = config
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._network = NetworkOptimizer()
        self.browser_name = BrowserName.from_string(config.browser)

    def start(self) -> Browser:
        self._playwright = sync_playwright().start()
        launch_options = {"headless": self._config.headless, "slow_mo": self._config.slow_mo}

        if self.browser_name is BrowserName.FIREFOX:
            self._browser = self._playwright.firefox.launch(**launch_options)
        elif self.browser_name is BrowserName.WEBKIT:
            self._browser = self._playwright.webkit.launch(**launch_options)
        elif self.browser_name in (BrowserName.CHROME, BrowserName.MSEDGE):
            self._browser = self._playwright.chromium.launch(channel=self.browser_name.value, **launch_options)
        else:
            self._browser = self._playwright.chromium.launch(**launch_options)

        assert self._browser.is_connected(), f"{self.browser_name.value} did not start"
        return self._browser

    def new_context(self) -> BrowserContext:
        assert self._browser is not None, "BrowserFactory.start() must be called first"
        options = {"viewport": self._config.viewport, "base_url": self._config.base_url}
        if self._config.get_bool("video_on_failure"):
            Path(self.VIDEO_DIR).mkdir(parents=True, exist_ok=True)
            options["record_video_dir"] = str(self.VIDEO_DIR)

        context = self._browser.new_context(**options)
        context.set_default_timeout(self._config.default_timeout)
        context.set_default_navigation_timeout(self._config.navigation_timeout)
        self._network.apply(context, cache_assets=self._config.get_bool("cache_static_assets", True))
        return context

    @property
    def browser_version(self) -> str:
        return self._browser.version if self._browser else "unknown"

    def stop(self) -> None:
        if self._browser:
            self._browser.close()
        if self._playwright:
            self._playwright.stop()
