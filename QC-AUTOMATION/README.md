# QC-AUTOMATION

A complete QA automation project that combines **API testing** (DummyJSON Auth API) and **UI testing** (SDAIA website) using **Python + Behave (BDD)**.  
UI is automated with **Playwright**; API uses **requests**. The suite is **containerized with Docker**.

---

## 1) Project Structure

```
QC-AUTOMATION/
├─ features/
│  ├─ api/
│  │  ├─ auth_api.feature
│  │  └─ steps/
│  │     └─ api_steps.py
│  ├─ ui/
│  │  ├─ ui_search.feature
│  │  └─ steps/
│  │     └─ ui_steps.py
│  └─ steps/                 # aggregator so Behave can run from repo root
│     └─ loader.py
├─ pages/
│  └─ sdaia_search_page.py   # Page Object (Playwright)
├─ utils/
│  ├─ api_client.py
│  └─ config.py
├─ reports/                  # HTML reports & screenshots are written here
├─ requirements.txt
├─ Dockerfile
└─ README.md
```

> **Note:** `features/steps/loader.py` imports both `features.api.steps.api_steps` and `features.ui.steps.ui_steps`, allowing `python -m behave` to work from the repo root.

---

## 2) Prerequisites (local)

- Python **3.11** (or 3.10+)
- pip
- (Windows PowerShell recommended for the commands below)
- Chrome/Edge/Firefox not required (Playwright downloads its own browsers)

Install Python deps:

```powershell
pip install -r requirements.txt
```

Install Playwright browsers (one-time):

```powershell
python -m playwright install chromium
```

> If you see: “BrowserType.launch: Executable doesn’t exist …”, run the line above.

---

## 3) Running the Tests (local)

### Run everything (API + UI)

```powershell
python -m behave -f pretty
```

### Run only API tests

```powershell
python -m behave features\api -f pretty
```

### Run only UI tests

```powershell
python -m behave features\ui --tags=@ui -f pretty
```

---

## 4) HTML Reports

Install the HTML formatter (one-time):

```powershell
pip install behave-html-formatter
```

> **Important:** The `-o` applies to the **formatter immediately before it**.  
> Put `-o` right after the HTML formatter and add `-f pretty` for console output.

### Create separate API & UI reports (to your path)

```powershell
python -m behave features\ui  -f behave_html_formatter:HTMLFormatter -o "C:\Users\Lenovo\Downloads\QC-AUTOMATION\reports\ui_report.html"  -f pretty ; `
python -m behave features\api -f behave_html_formatter:HTMLFormatter -o "C:\Users\Lenovo\Downloads\QC-AUTOMATION\reports\api_report.html" -f pretty
```

### Create one combined report (all features)

```powershell
python -m behave -f behave_html_formatter:HTMLFormatter -o "C:\Users\Lenovo\Downloads\QC-AUTOMATION\reports\behave_report.html" -f pretty
```

Open the `.html` file(s) in your browser.

---

## 5) Tags

- API feature/scenarios can be tagged with `@api`
- UI feature/scenarios are tagged with `@ui`

Examples:

```powershell
python -m behave --tags=@api -f pretty
python -m behave --tags=@ui  -f pretty
```

---

## 6) Configuration / Environment

### UI base URL
- Default base: `https://sdaia.gov.sa`
- You can override via env var (used by the Playwright environment):

```powershell
$env:UI_BASE = "https://sdaia.gov.sa"
python -m behave features\ui --tags=@ui -f pretty
```

### Headless vs. Headful
- By default we run **headless** in CI/Docker.
- For local debugging you can switch to headful in `features/ui/environment.py` or via env var if you added one.

---

## 7) Docker (recommended for CI/consistent runs)

We use Microsoft’s **Playwright Python** image so browsers & OS deps are preinstalled.

### Build

```powershell
docker build -t qc-automation .
```

### Run all tests in Docker (HTML report mounted to your host)

```powershell
docker run --rm -e HEADLESS=true `
  -v "C:\Users\Lenovo\Downloads\QC-AUTOMATION\reports:/app/reports" `
  qc-automation
```

This creates:
```
C:\Users\Lenovo\Downloads\QC-AUTOMATION\reports\behave_report.html
```

### Run UI-only in Docker

```powershell
docker run --rm -e HEADLESS=true `
  -e UI_BASE="https://sdaia.gov.sa" `
  -v "C:\Users\Lenovo\Downloads\QC-AUTOMATION\reports:/app/reports" `
  qc-automation bash -lc `
  "python -m behave features/ui -f behave_html_formatter:HTMLFormatter -o /app/reports/ui_report.html -f pretty"
```

### Run API-only in Docker

```powershell
docker run --rm `
  -v "C:\Users\Lenovo\Downloads\QC-AUTOMATION\reports:/app/reports" `
  qc-automation bash -lc `
  "python -m behave features/api -f behave_html_formatter:HTMLFormatter -o /app/reports/api_report.html -f pretty"
```

---

## 8) What’s Tested

### Part 1 – API (DummyJSON)
- `/auth/login` success & failure, response codes and tokens
- `/auth/me` (protected) with/without token
- `/auth/refresh` refresh flow

### Part 2 – UI (SDAIA)
- Opens homepage, clicks header search icon to open modal
- Types query, submits, verifies results page and content
- Valid searches, invalid searches, empty/edge cases
- Robust Playwright selectors with fallbacks (and screenshots saved to `reports/` when enabled)

---

## 9) Troubleshooting

- **Plain text “report.html”**  
  You likely wrote `-o` after `-f pretty`. Always put `-o` after the HTML formatter:
  ```
  -f behave_html_formatter:HTMLFormatter -o reports\report.html -f pretty
  ```

- **Playwright browser not found**  
  Run:
  ```
  python -m playwright install chromium
  ```

- **Behave can’t find steps when running from root**  
  Ensure `features/steps/loader.py` exists and imports:
  ```python
  from importlib import import_module
  import_module("features.api.steps.api_steps")
  import_module("features.ui.steps.ui_steps")
  ```

- **CI / Docker headful debugging**  
  Prefer local headful runs; Docker headful requires X server setup on Windows.

---

## 10) Tech Stack

- Language: **Python**
- BDD: **Behave**
- UI: **Playwright**
- API: **requests**
- Reports: **behave-html-formatter**
- Container: **Docker** (Playwright base image)

---

## 11) Quick Commands (cheat-sheet)

```powershell
# UI only (console)
python -m behave features\ui --tags=@ui -f pretty

# API only (console)
python -m behave features\api -f pretty

# Separate HTML reports (UI + API)
python -m behave features\ui  -f behave_html_formatter:HTMLFormatter -o "C:\Users\Lenovo\Downloads\QC-AUTOMATION\reports\ui_report.html"  -f pretty ; `
python -m behave features\api -f behave_html_formatter:HTMLFormatter -o "C:\Users\Lenovo\Downloads\QC-AUTOMATION\reports\api_report.html" -f pretty

# All tests + one combined HTML report
python -m behave -f behave_html_formatter:HTMLFormatter -o "C:\Users\Lenovo\Downloads\QC-AUTOMATION\reports\behave_report.html" -f pretty
```
