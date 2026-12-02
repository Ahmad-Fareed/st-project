# CI/CD with GitHub Actions

## Workflows

### `.github/workflows/ci.yml`

| Trigger | When |
|---|---|
| `push` to `main` | **every merged pull request** (a merge is a push to main) and direct pushes |
| `pull_request` to `main` | every PR, and again on every new commit to it (feature branches are tested here, once per update) |
| `workflow_dispatch` | manually from the Actions tab, with an optional marker expression |

| Job | What it does |
|---|---|
| `selftest` | installs dependencies, runs flake8 (syntax errors / undefined names), runs `pytest -m selftest` |
| `ui-tests` | matrix **chromium / firefox / webkit** in parallel; real Redis service container; `pytest -n 4 --reruns 1`; uploads `allure-results-<browser>` |
| `allure-report` | merges the results of all browsers, adds environment/executor/categories, generates the HTML report, writes a job summary table, uploads the `allure-report` artifact |
| `deploy` | only on `main`: publishes the report to **GitHub Pages** (marked `continue-on-error`, so it cannot turn the run red before Pages is enabled) |

### `.github/workflows/auto-merge.yml`

Add the label **`automerge`** to a pull request and GitHub merges it (squash, branch deleted)
automatically once the required checks pass and the review is approved.

### `.github/dependabot.yml`

Weekly pull requests that update pip packages and GitHub Actions, **grouped**: at most one PR for
Python packages and one for Actions each week. CI tests each one before it can be merged.

## One-time repository settings

1. **Settings → Pages → Source: GitHub Actions** (for the report site).
2. **Settings → General → Allow auto-merge** (for `auto-merge.yml`).
3. **Settings → Branches → Add rule for `main`**:
   * Require a pull request before merging, 1 approval, require review from Code Owners
   * Require status checks: `Lint + framework self-tests`, `UI tests (chromium)`, `UI tests (firefox)`, `UI tests (webkit)`
   * Require branches to be up to date; do not allow force pushes
4. Collaborators: add your partner with **Write** access.

## Reading a run

* Actions tab → run → **Summary** shows the pass/fail table.
* Artifacts: `allure-report` (download, unzip, open with `npx allure-commandline open allure-report`)
  and the raw `allure-results-<browser>`.
* Main branch: the report is live at `https://<user>.github.io/<repo>/`.
