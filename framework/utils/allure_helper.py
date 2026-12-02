"""AllureHelper: every attachment the framework adds to the Allure report goes through here."""
from __future__ import annotations

from pathlib import Path

import allure
from playwright.sync_api import Page


class AllureHelper:
    @staticmethod
    def attach_screenshot(page: Page, name: str = "Screenshot") -> None:
        try:
            allure.attach(page.screenshot(full_page=True), name=name,
                          attachment_type=allure.attachment_type.PNG)
        except Exception as error:  # page may already be closed
            allure.attach(str(error), name=f"{name} (failed)", attachment_type=allure.attachment_type.TEXT)

    @staticmethod
    def attach_text(text: str, name: str) -> None:
        allure.attach(text, name=name, attachment_type=allure.attachment_type.TEXT)

    @staticmethod
    def attach_file(path: Path, name: str, extension: str) -> None:
        if path and Path(path).exists():
            allure.attach.file(str(path), name=name, extension=extension)
