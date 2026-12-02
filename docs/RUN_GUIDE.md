# Run guide: install and run the project step by step

Each step has the command, what you should see, and a short note in Roman Urdu (*Urdu:*).

---

## 0. What you need

| Tool | Version | Needed for | Check |
|---|---|---|---|
| Python | 3.10 or newer (3.12 recommended) | everything | `python --version` |
| Git | any | cloning | `git --version` |
| Node.js | 18+ | *optional*: viewing the Allure HTML report | `node --version` |
| Java | 11+ (17 recommended) | *optional*: Allure report generator | `java -version` |
| Docker | any | *optional*: real Redis server | `docker --version` |

*Urdu: Sirf Python aur Git zaroori hain. Node + Java sirf Allure report dekhne ke liye, Docker sirf asli Redis ke liye. Redis na ho to framework khud in-memory "fakeredis" use kar leta hai.*

---

## 1. Get the code

```bash
git clone https://github.com/Ahmad-Fareed/st-project.git
cd st-project
```

*Urdu: Repository download karein aur us folder mein chale jayein. Agar zip mila hai to unzip kar ke folder mein terminal kholein.*

## 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

| OS | Command |
|---|---|
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| Windows (cmd) | `.venv\Scripts\activate.bat` |
| macOS / Linux | `source .venv/bin/activate` |

You should now see `(.venv)` at the start of the prompt.

*Urdu: venv project ki apni alag Python hai, taa ke packages system Python se mix na hon. PowerShell "running scripts is disabled" error de to ek dafa yeh chalayein:*
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

**VS Code:** `Ctrl+Shift+P` → *Python: Select Interpreter* → choose `.venv`. Otherwise VS Code shows
"package not installed" hints because it is looking at the global Python.

## 3. Install the packages and browsers

```bash
pip install -r requirements.txt
python -m playwright install chromium firefox webkit
```

*Urdu: Pehli command Python libraries install karti hai (playwright, pytest-bdd, allure, openpyxl, redis). Doosri command teeno browsers download karti hai (taqreeban 300 MB, sirf pehli dafa).*

## 4. Check the setup (no browser, about 10 seconds)

```bash
pytest -m selftest
```

Expected: `41 passed`. This checks that Excel, CSV, the database and Redis all return the same data, and
that every Page Object follows the POM rules.

*Urdu: Agar yeh pass ho gaya to installation theek hai.*

## 5. Run the UI tests

| What | Command |
|---|---|
| Smoke tests (quick demo, about 1 min) | `pytest -m Smoke` |
| Smoke tests and **watch the browser** | `pytest -m Smoke --headed --slow-mo 500` |
| Whole suite (59 UI tests + 41 self-tests) | `pytest` |
| Whole suite, 4 tests at a time | `pytest -n 4` |
| Only one feature | `pytest -m Login` / `-m Checkout` / `-m Product` / `-m Form` / `-m UIValidation` / `-m DataSources` |
| Only one file | `pytest tests/test_login.py` |
| One scenario by name | `pytest -k "standard_user_logs_in_successfully"` |
| Another browser | `pytest --browser firefox` (or `webkit`, `chrome`, `msedge`) |
| Use the database as the default source | `pytest --data-source database` |
| Re-run only the tests that failed last time | `pytest --lf` |

Windows shortcut: `run_tests.bat -m Smoke` (it creates the venv and installs everything on the first run).
macOS/Linux: `./run_tests.sh -m Smoke`.

*Urdu: Presentation/demo ke liye best command:* `pytest -m Smoke --headed --slow-mo 500`
*Is se browser khulta hai aur har step aahista chalta hai taa ke teacher dekh sakein.*

### What the output means

```
tests/test_login.py::test_standard_user_logs_in_successfully PASSED
tests/test_login.py::test_login_is_rejected__case[locked out user-...] PASSED
...
===== 100 passed in 312.4s =====
```

Each line is one Scenario (or one Examples row of a Scenario Outline).

## 6. Open the Allure report

Results are written to `allure-results/` on every run. To see the HTML report:

```bash
npx allure-commandline serve allure-results
```

(First time: `npx` asks to install `allure-commandline`; answer `y`. Java must be installed.)
If you installed the Allure CLI (`scoop install allure` / `brew install allure`): `allure serve allure-results`.

In the report:
* **Overview**: totals, pass rate, environment (browser, URL, data sources)
* **Behaviors**: grouped by feature → scenario → Gherkin steps
* **Categories**: failures grouped (assertion failed, timeout, test data, ...)
* Click a test: steps, tags, parameters, **Scenario log**, and on failure a **screenshot** and **trace**

*Urdu: Report mein har scenario ke andar Gherkin steps dikhte hain, fail hone par screenshot aur trace bhi attach hota hai. Trace file https://trace.playwright.dev par khol kar test ko step-by-step replay kar sakte hain.*

An already generated example report is in `docs/report/`: open `docs/report/index.html` in a browser.

## 7. Optional: real Redis

```bash
docker compose up -d redis      # start
pytest -m Redis                 # Redis scenarios now use the real server
docker compose down             # stop
```

*Urdu: Docker na ho to koi masla nahi, fakeredis automatically use hota hai (log mein "using in-memory fakeredis" likha aata hai).*

## 8. Settings

All settings are in `config/config.ini`. Override them without editing the file:

```bash
pytest --browser webkit --headed            # command-line options
set HEADLESS=false && pytest                # Windows cmd: environment variable
$env:BROWSER="firefox"; pytest              # PowerShell
BROWSER=firefox pytest                      # macOS / Linux
```

Useful keys: `browser`, `headless`, `slow_mo`, `base_url`, `default_timeout`, `screenshot_mode`
(`on_failure` / `every_step` / `off`), `trace_on_failure`, `video_on_failure`, `default_data_source`,
`redis_host`, `redis_fallback` (`fakeredis` / `skip`).

## 9. Troubleshooting

| Problem | Fix |
|---|---|
| `Executable doesn't exist ... playwright install` | `python -m playwright install chromium firefox webkit` |
| `ModuleNotFoundError: framework` | run `pytest` from the project root (where `pytest.ini` is) |
| `unrecognized arguments: --headed --slow-mo` (`inifile: None`) | you are one folder too high: `cd` into the folder that contains `pytest.ini` |
| `Timeout ... exceeded` on `goto` | slow internet: run with fewer workers (`-n 2`) or add `--reruns 1`; or raise `navigation_timeout` |
| `'X' not found in markers` | a new Gherkin tag must be added under `markers` in `pytest.ini` |
| `StepDefinitionNotFoundError` | the Gherkin line has no matching step: check spelling/quotes or add a step |
| `allure: command not found` | use `npx allure-commandline serve allure-results` |
| PowerShell won't activate the venv | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| Redis scenarios skipped | `redis_fallback = skip` and no server running: start Docker Redis or use `fakeredis` |
