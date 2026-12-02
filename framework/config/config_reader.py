"""ConfigReader: the single place that knows every framework setting."""
from __future__ import annotations

import configparser
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_FILE = PROJECT_ROOT / "config" / "config.ini"
SECTION = "framework"


class ConfigReader:
    """Reads settings with this priority (highest first):

    1. overrides set from pytest options (``--browser firefox``)
    2. environment variables (``BROWSER=firefox``)
    3. ``config/config.ini``

    It is a Singleton: every part of the framework gets the same object, so a value
    overridden on the command line is seen everywhere.
    """

    _instance: "ConfigReader | None" = None

    def __new__(cls) -> "ConfigReader":
        if cls._instance is None:
            instance = super().__new__(cls)
            instance._parser = configparser.ConfigParser()
            read = instance._parser.read(CONFIG_FILE, encoding="utf-8")
            assert read, f"Config file not found: {CONFIG_FILE}"
            assert instance._parser.has_section(SECTION), f"[{SECTION}] section missing in {CONFIG_FILE}"
            instance._overrides = {}
            cls._instance = instance
        return cls._instance

    # ---- generic access -------------------------------------------------------
    def set_override(self, key: str, value) -> None:
        if value is not None:
            self._overrides[key] = str(value)

    def get(self, key: str, default: str | None = None) -> str | None:
        if key in self._overrides:
            return self._overrides[key]
        env_value = os.environ.get(key.upper())
        if env_value not in (None, ""):
            return env_value
        return self._parser.get(SECTION, key, fallback=default)

    def get_bool(self, key: str, default: bool = False) -> bool:
        value = self.get(key)
        if value is None:
            return default
        return value.strip().lower() in ("true", "1", "yes", "on")

    def get_int(self, key: str, default: int = 0) -> int:
        value = self.get(key)
        return int(value) if value not in (None, "") else default

    def get_path(self, key: str) -> Path:
        """Relative paths in the config are resolved from the project root."""
        value = self.get(key)
        assert value, f"Config key '{key}' is empty"
        path = Path(value)
        return path if path.is_absolute() else PROJECT_ROOT / path

    # ---- typed shortcuts used across the framework -------------------------------
    @property
    def browser(self) -> str:
        return self.get("browser", "chromium").lower()

    @property
    def headless(self) -> bool:
        return self.get_bool("headless", True)

    @property
    def base_url(self) -> str:
        return self.get("base_url").rstrip("/")

    @property
    def slow_mo(self) -> int:
        return self.get_int("slow_mo", 0)

    @property
    def default_timeout(self) -> int:
        return self.get_int("default_timeout", 15000)

    @property
    def navigation_timeout(self) -> int:
        return self.get_int("navigation_timeout", 30000)

    @property
    def viewport(self) -> dict:
        return {"width": self.get_int("viewport_width", 1366), "height": self.get_int("viewport_height", 768)}

    @property
    def screenshot_mode(self) -> str:
        return self.get("screenshot_mode", "on_failure").lower()

    @property
    def default_data_source(self) -> str:
        return self.get("default_data_source", "excel").lower()
