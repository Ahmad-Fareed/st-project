# Example Allure report

`index.html` in this folder is a complete Allure report from a real local run of the suite
(Chromium, headless), generated as a single self-contained file. Open it in any browser.
No server or Allure installation is needed.

Result of that run (1 Dec 2026): **all 59 UI scenarios passed**, and the 41 framework self-tests
(plain pytest, not Gherkin) passed too: **100 passed in 70 s** with 4 parallel workers. The
self-tests appear in the pytest output, not in this BDD report.

How it was produced:

```bash
pytest -n 4 --reruns 2                     # writes allure-results/
npx allure-commandline generate allure-results --single-file --clean -o docs/report
```

What to look at:

* **Overview**: pass rate, environment (browser, URL, data sources), categories
* **Behaviors**: Feature → Scenario → each Gherkin step with its status
* A scenario's **Scenario log** attachment (data source used, steps, outcome)
* **Retries** tab of a test that needed `--reruns` (network timeouts while loading saucedemo.com)

The live report for the latest `main` build is published by CI on GitHub Pages.
