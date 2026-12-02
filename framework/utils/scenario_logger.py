"""ScenarioLogger: logs to the console AND keeps the lines so they can go into Allure."""
from __future__ import annotations

import logging
from datetime import datetime


class ScenarioLogger:
    def __init__(self, scenario_name: str) -> None:
        self.scenario_name = scenario_name
        self._lines: list[str] = []
        self._logger = logging.getLogger(f"scenario.{scenario_name}")

    def _record(self, level: str, message: str) -> None:
        self._lines.append(f"{datetime.now():%H:%M:%S.%f}"[:-3] + f" [{level}] {message}")

    def info(self, message: str) -> None:
        self._record("INFO", message)
        self._logger.info(message)

    def warning(self, message: str) -> None:
        self._record("WARN", message)
        self._logger.warning(message)

    def error(self, message: str) -> None:
        self._record("ERROR", message)
        self._logger.error(message)

    @property
    def text(self) -> str:
        return "\n".join(self._lines)
