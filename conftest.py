"""Root conftest.py: pytest fixtures and hooks (the equivalent of Cucumber "Hooks").

Life of one scenario:

    session start   config -> browser_factory (Playwright + browser launched ONCE)
    scenario start  context fixture: new BrowserContext + Page + TestContext object
    each step       pytest-bdd finds the step function and calls it with `context`
    step fails      screenshot + URL attached to that step in Allure
    scenario end    trace / video / scenario log attached, BrowserContext closed
    session end     environment.properties + categories.json written for Allure
"""
from __future__ import annotations

import json
import platform
import shutil
from pathlib import Path

import allure
import pytest
from playwright.sync_api import expect

from framework.config import ConfigReader, PROJECT_ROOT
from framework.context import TestContext
from framework.data import DataSourceFactory
from framework.driver import BrowserFactory, BrowserName
from framework.utils import AllureHelper, ScenarioLogger

# Load every step-definition module for every feature (steps are shared across features).
pytest_plugins = [
    "tests.step_defs.common_steps",
    "tests.step_defs.login_steps",
    "tests.step_defs.product_steps",
    "tests.step_defs.cart_checkout_steps",
    "tests.step_defs.data_source_steps",
]

TRACE_DIR = PROJECT_ROOT / "test-output" / "traces"
SEVERITY_TAGS = {"blocker": "blocker", "critical": "critical"}


# ---- command-line options ------------------------------------------------------------
def pytest_addoption(parser):
    group = parser.getgroup("framework")
    group.addoption("--browser", action="store", default=None,
                    help=f"Browser: {', '.join(b.value for b in BrowserName)}")
    group.addoption("--headed", action="store_true", default=False, help="Show the browser window")
    group.addoption("--slow-mo", action="store", default=None, help="Slow each action by N ms")
    group.addoption("--data-source", action="store", default=None,
                    help="Default data source: excel | csv | database | redis")


def pytest_configure(config):
    settings = ConfigReader()
    settings.set_override("browser", config.getoption("--browser"))
    settings.set_override("slow_mo", config.getoption("--slow-mo"))
    settings.set_override("default_data_source", config.getoption("--data-source"))
    if config.getoption("--headed"):
        settings.set_override("headless", "false")
    # expect() has its own 5 s default; use the framework timeout for every assertion instead
    expect.set_options(timeout=settings.default_timeout)


def pytest_collection_modifyitems(items):
    """Gherkin tags @blocker / @critical -> Allure severity; every test gets the epic label."""
    for item in items:
        item.add_marker(allure.epic("SauceDemo Web UI"))
        for tag, severity in SEVERITY_TAGS.items():
            if item.get_closest_marker(tag):
                item.add_marker(allure.severity(severity))


# ---- fixtures ----------------------------------------------------------------------
@pytest.fixture(scope="session")
def config() -> ConfigReader:
    return ConfigReader()


@pytest.fixture(scope="session")
def browser_factory(config: ConfigReader):
    """Launch Playwright and the browser once per test session (per worker with -n)."""
    factory = BrowserFactory(config)
    factory.start()
    yield factory
    factory.stop()


@pytest.fixture
def context(request, browser_factory: BrowserFactory, config: ConfigReader):
    """A fresh, isolated browser context + page + TestContext for every scenario."""
    log = ScenarioLogger(request.node.name)
    browser_context = browser_factory.new_context()
    trace_on = config.get_bool("trace_on_failure")
    if trace_on:
        browser_context.tracing.start(screenshots=True, snapshots=True, sources=False)
    page = browser_context.new_page()
    log.info(f"Browser: {browser_factory.browser_name.value} {browser_factory.browser_version}, "
             f"headless={config.headless}")

    test_context = TestContext(page, browser_context, config, log)
    yield test_context

    # ---- teardown: evidence for the Allure report --------------------------------------
    report = getattr(request.node, "rep_call", None)
    failed = report is not None and report.failed
    if trace_on:
        if failed:
            TRACE_DIR.mkdir(parents=True, exist_ok=True)
            trace_file = TRACE_DIR / f"{_safe_name(request.node.name)}.zip"
            browser_context.tracing.stop(path=str(trace_file))
            AllureHelper.attach_file(trace_file, "Playwright trace (open at trace.playwright.dev)", "zip")
        else:
            browser_context.tracing.stop()
    video = page.video
    browser_context.unroute_all(behavior="ignoreErrors")  # let in-flight cached requests finish quietly
    browser_context.close()
    if failed and video:
        AllureHelper.attach_file(Path(video.path()), "Video", "webm")
    log.info("Scenario " + ("FAILED" if failed else "finished"))
    AllureHelper.attach_text(log.text, "Scenario log")


# ---- hooks -------------------------------------------------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Store each phase's report on the test item so fixtures can see if the test failed."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


@pytest.hookimpl(trylast=True)
def pytest_bdd_before_scenario(request, feature, scenario):
    allure.dynamic.parameter("browser", ConfigReader().browser)
    if "context" in request.fixturenames:
        request.getfixturevalue("context").log.info(f"Scenario: {scenario.name}")


@pytest.hookimpl(tryfirst=True)
def pytest_bdd_after_step(request, feature, scenario, step, step_func, step_func_args):
    ctx = _context_of(request)
    if ctx:
        ctx.log.info(f"PASSED  {step.keyword} {step.name}")
        if ctx.config.screenshot_mode == "every_step":
            AllureHelper.attach_screenshot(ctx.page, f"After: {step.name}")


@pytest.hookimpl(tryfirst=True)
def pytest_bdd_step_error(request, feature, scenario, step, step_func, step_func_args, exception):
    ctx = _context_of(request)
    if ctx:
        ctx.log.error(f"FAILED  {step.keyword} {step.name}: {exception}")
        if ctx.config.screenshot_mode != "off":
            AllureHelper.attach_screenshot(ctx.page, "Screenshot on failure")
        AllureHelper.attach_text(ctx.page.url, "URL at failure")


def pytest_sessionfinish(session):
    """Allure extras: environment widget and failure categories."""
    results_dir = session.config.getoption("allure_report_dir", default=None)
    if not results_dir or hasattr(session.config, "workerinput"):  # xdist workers skip this
        return
    results = Path(results_dir)
    results.mkdir(parents=True, exist_ok=True)
    settings = ConfigReader()
    environment = {
        "Browser": settings.browser,
        "Headless": settings.headless,
        "Base.URL": settings.base_url,
        "Default.data.source": settings.default_data_source,
        "Data.sources": ", ".join(DataSourceFactory.available()),
        "Python": platform.python_version(),
        "OS": f"{platform.system()} {platform.release()}",
    }
    (results / "environment.properties").write_text(
        "\n".join(f"{k}={v}" for k, v in environment.items()), encoding="utf-8")
    categories = PROJECT_ROOT / "test_data" / "allure_categories.json"
    if categories.exists():
        shutil.copy(categories, results / "categories.json")
    executor = {"name": "Local run", "type": "local"}
    (results / "executor.json").write_text(json.dumps(executor), encoding="utf-8")


# ---- helpers ------------------------------------------------------------------------
def _context_of(request) -> TestContext | None:
    if "context" not in request.fixturenames:
        return None
    try:
        return request.getfixturevalue("context")
    except Exception:
        return None


def _safe_name(name: str) -> str:
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in name)[:120]
