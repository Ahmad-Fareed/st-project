"""Dataset: the logical test-data sets. Every source stores the same sets with the same fields.

    USERS     key = username       fields: username, password, user_type, expected
    PRODUCTS  key = product_name   fields: product_name, price, description
    CHECKOUT  key = id             fields: id, first_name, last_name, zip_code
"""
from __future__ import annotations

from enum import Enum


class Dataset(Enum):
    #          excel sheet   csv / redis name   db table          key field
    USERS = ("Users", "users", "users", "username")
    PRODUCTS = ("Products", "products", "products", "product_name")
    CHECKOUT = ("Checkout", "checkout", "checkout_info", "id")

    def __init__(self, excel_sheet: str, file_name: str, table: str, key_field: str) -> None:
        self.excel_sheet = excel_sheet
        self.file_name = file_name
        self.table = table
        self.key_field = key_field

    @property
    def csv_file(self) -> str:
        return f"{self.file_name}.csv"

    @property
    def redis_name(self) -> str:
        return self.file_name
