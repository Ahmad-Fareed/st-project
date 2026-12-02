"""Framework self-tests: check the data layer and the Page Object structure without a browser.

Run only these:   pytest -m selftest
"""
import inspect

import pytest

from framework.config import ConfigReader
from framework.data import DataSourceFactory, Dataset, TestDataSource
from framework.driver import BrowserName
from framework.pages import BasePage
import framework.pages as pages_module
from framework.utils import PriceParser

pytestmark = pytest.mark.selftest

ALL_SOURCES = ["excel", "csv", "database", "redis"]


# ---- data layer -------------------------------------------------------------------------
@pytest.mark.parametrize("source_name", ALL_SOURCES)
def test_factory_returns_the_requested_source(source_name):
    source = DataSourceFactory.get(source_name)
    assert isinstance(source, TestDataSource)
    assert source.name == source_name


@pytest.mark.parametrize("source_name", ALL_SOURCES)
@pytest.mark.parametrize("dataset", list(Dataset))
def test_every_source_has_every_dataset(source_name, dataset):
    records = DataSourceFactory.get(source_name).get_all(dataset)
    assert records, f"{source_name} has no {dataset.name} records"
    for record in records:
        assert record[dataset.key_field], f"Record without key in {source_name}: {record}"


@pytest.mark.parametrize("source_name", ["csv", "database", "redis"])
@pytest.mark.parametrize("dataset", list(Dataset))
def test_all_sources_hold_the_same_data_as_excel(source_name, dataset):
    excel = {r[dataset.key_field]: r for r in DataSourceFactory.get("excel").get_all(dataset)}
    other = {r[dataset.key_field]: r for r in DataSourceFactory.get(source_name).get_all(dataset)}
    assert set(other) == set(excel), f"{source_name} keys differ from Excel for {dataset.name}"
    for key, record in excel.items():
        for field, value in record.items():
            if field == "price":
                assert float(other[key][field]) == float(value)
            else:
                assert other[key][field] == value, f"{source_name}.{dataset.name}[{key}].{field}"


def test_get_by_key_returns_the_right_user():
    user = DataSourceFactory.get("database").get(Dataset.USERS, "standard_user")
    assert user["password"] == "secret_sauce"
    assert user["expected"] == "success"


def test_unknown_key_raises_lookup_error():
    with pytest.raises(LookupError):
        DataSourceFactory.get("csv").get(Dataset.USERS, "nobody")


def test_unknown_source_is_rejected():
    with pytest.raises(ValueError, match="Unknown data source"):
        DataSourceFactory.get("mongodb")


# ---- config / driver / utils ---------------------------------------------------------
def test_config_is_a_singleton():
    assert ConfigReader() is ConfigReader()


def test_unknown_browser_is_rejected():
    with pytest.raises(ValueError, match="Unknown browser"):
        BrowserName.from_string("netscape")


@pytest.mark.parametrize("text, expected", [("$29.99", 29.99), ("Item total: $39.98", 39.98), ("Tax: $3.20", 3.2)])
def test_price_parser(text, expected):
    assert PriceParser.parse(text) == expected


# ---- Page Object Model rules ---------------------------------------------------------
PAGE_CLASSES = [cls for _, cls in inspect.getmembers(pages_module, inspect.isclass)
                if issubclass(cls, BasePage) and cls is not BasePage]


def test_there_is_a_page_object_for_every_screen():
    names = {cls.__name__ for cls in PAGE_CLASSES}
    assert names == {"LoginPage", "ProductsPage", "ProductDetailsPage", "CartPage",
                     "CheckoutInformationPage", "CheckoutOverviewPage", "CheckoutCompletePage"}


@pytest.mark.parametrize("page_class", PAGE_CLASSES, ids=lambda c: c.__name__)
def test_every_page_object_follows_the_pom_rules(page_class):
    assert issubclass(page_class, BasePage), "Page Objects extend BasePage"
    assert page_class.URL_PATH.startswith("/"), "Page Objects declare their URL_PATH"
    assert "assert_loaded" in page_class.__dict__, "Page Objects define how to recognise themselves"
    assert any(name.startswith("assert_") for name in dir(page_class)), "Page Objects hold assertions"
