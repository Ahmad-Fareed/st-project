#!/usr/bin/env bash
# One-time GitHub setup with the gh CLI: labels, a milestone and one issue per project task.
#   gh auth login      (once)
#   ./scripts/setup_github.sh
set -euo pipefail

label() { gh label create "$1" --color "$2" --description "$3" --force; }
label "test-case"    "0e8a16" "New or changed test scenario"
label "framework"    "1d76db" "Framework code (config, driver, pages, data, hooks)"
label "ci"           "5319e7" "GitHub Actions / reporting"
label "docs"         "c5def5" "Documentation"
label "automerge"    "fbca04" "Merge automatically when CI is green"
label "dependencies" "0366d6" "Dependency updates"

gh api repos/:owner/:repo/milestones -f title="Phase 2 - Web UI framework" >/dev/null 2>&1 || true

task() { gh issue create --title "$1" --label "$2" --body "$3" --milestone "Phase 2 - Web UI framework"; }
task "Config + BrowserFactory (multi-browser)"           framework "ConfigReader, BrowserFactory, CLI options"
task "Page Objects for all SauceDemo screens"             framework "BasePage, HeaderComponent and 7 page classes with assertions"
task "Data sources: Excel, CSV, Database, Redis"          framework "TestDataSource interface + 4 implementations + factory"
task "Login and form validation features"                 test-case "login.feature, form.feature + steps"
task "Product, cart and checkout features"                test-case "product.feature, checkout.feature + steps"
task "UI validation and data-source features"             test-case "ui-validation.feature, data-sources.feature"
task "Allure reporting (screenshots, traces, logs)"       ci        "allure-pytest-bdd, categories, environment"
task "GitHub Actions CI, browser matrix, Pages report"    ci        "ci.yml + auto-merge.yml"
task "Documentation"                                      docs      "README, docs/*, run guide, Roman Urdu guide"
echo "Done."
