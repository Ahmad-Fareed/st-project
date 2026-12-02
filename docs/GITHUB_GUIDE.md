# Managing the code on GitHub

## Branching

```
main                      protected, always green, deployed report
 ├── feature/login-tests          new tests / features
 ├── fix/checkout-total-assert    bug fixes
 ├── docs/run-guide               documentation
 └── ci/browser-matrix            workflow changes
```

Never commit directly to `main`.

## Daily workflow

```bash
git checkout main && git pull
git checkout -b feature/cart-remove-test         # 1. branch per issue
# ... write code ...
pytest -m selftest && pytest -m Product           # 2. test locally
git add -A
git commit -m "test(cart): remove item from cart page (#12)"   # 3. small commits
git push -u origin feature/cart-remove-test
gh pr create --fill                               # 4. open a PR (template auto-fills)
```

5. CI runs on the PR; the partner reviews it (CODEOWNERS requests the review).
6. Fix review comments by pushing more commits to the same branch.
7. Approved + green → **Squash and merge** (or add the `automerge` label).
8. The merge triggers the full CI run on `main` and refreshes the report on GitHub Pages.

## Commit messages (Conventional Commits)

| Prefix | For |
|---|---|
| `feat:` | framework feature (new data source, new option) |
| `test:` | new or changed scenarios / steps |
| `fix:` | bug fix |
| `docs:` | documentation |
| `ci:` | workflows |
| `refactor:` | restructuring without behaviour change |

Reference the issue: `test(login): locked-out user scenario (#4)`. `Closes #4` in the PR closes the issue on merge.

## Issues and the project board

* Every task is an issue created from a template: **Bug / failing test**, **New test case**, **Framework task**.
* Labels: `test-case`, `framework`, `ci`, `docs`, `bug`, `enhancement`, `automerge`, `dependencies`.
* Milestone: **Phase 2 - Web UI framework**.
* Project board (GitHub Projects): columns **Todo → In progress → In review → Done**; PRs linked to issues move automatically.
* `scripts/setup_github.sh` creates the labels, milestone and task issues with the `gh` CLI.

## Task split (two members)

| Area | Owner |
|---|---|
| Config, BrowserFactory, conftest hooks, CI workflows | 23F3008 |
| Login, form and UI-validation features + steps | 23F3008 |
| Page Objects, HeaderComponent | 23F3029 |
| Data layer (Excel, CSV, Database, Redis) + data-sources feature | 23F3029 |
| Product and checkout features + steps, Allure setup | 23F3029 |
| Documentation and presentation | both |

## Code review checklist

* Steps contain no locators; they call page-object methods.
* Every step and page action asserts something.
* New tags are registered in `pytest.ini`.
* Self-tests and the affected feature pass locally.
* Docs updated if behaviour changed.
