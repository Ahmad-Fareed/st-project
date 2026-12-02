@echo off
REM ---------------------------------------------------------------------------
REM  Windows helper.  Examples:
REM     run_tests.bat                     whole suite, chromium, headless
REM     run_tests.bat -m Smoke            only @Smoke scenarios
REM     run_tests.bat --browser firefox   another browser
REM     run_tests.bat --headed            watch the browser
REM  Any pytest option can be added. The Allure report opens at the end.
REM ---------------------------------------------------------------------------
setlocal
cd /d "%~dp0"

if not exist .venv (
    echo [setup] Creating virtual environment...
    python -m venv .venv || goto :error
    .venv\Scripts\python -m pip install --upgrade pip
    .venv\Scripts\pip install -r requirements.txt || goto :error
    .venv\Scripts\python -m playwright install chromium firefox webkit || goto :error
)

.venv\Scripts\python -m pytest %*
set RESULT=%ERRORLEVEL%

where allure >nul 2>nul
if %ERRORLEVEL%==0 (
    allure serve allure-results
) else (
    echo.
    echo Allure CLI not found. View the report with:  npx allure-commandline serve allure-results
)
exit /b %RESULT%

:error
echo Setup failed.
exit /b 1
