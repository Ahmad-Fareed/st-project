"""PriceParser: turns UI text such as "$29.99" or "Total: $32.39" into numbers."""
from __future__ import annotations

import re


class PriceParser:
    _NUMBER = re.compile(r"\d+(?:\.\d+)?")

    @classmethod
    def parse(cls, text: str) -> float:
        match = cls._NUMBER.search(text.split("$")[-1] if "$" in text else text)
        assert match, f"No price found in text '{text}'"
        return float(match.group())

    @classmethod
    def parse_all(cls, texts: list[str]) -> list[float]:
        return [cls.parse(text) for text in texts]
