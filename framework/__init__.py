"""SauceDemo Web UI test automation framework (Playwright + pytest-bdd + Allure).

Layers (each one only uses the layers above it):

    config   -> ConfigReader           settings from CLI / env / config.ini
    driver   -> BrowserFactory         starts Playwright and the browser
    pages    -> Page Objects           locators + actions + assertions for each screen
    data     -> TestDataSource classes Excel, CSV, Database, Redis
    context  -> TestContext            one object per scenario that holds the page objects
    tests    -> features + step_defs   Gherkin scenarios and their Python steps
"""
