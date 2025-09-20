# =========
# Base image: Playwright + Python + browsers already installed
# =========
FROM mcr.microsoft.com/playwright/python:v1.47.0-jammy

# Workdir
WORKDIR /app

# System timezone (optional, helpful for logs)
ENV TZ=UTC

# Copy only dependency lists first (better layer caching)
COPY requirements.txt /app/requirements.txt

# Install Python deps (behave, requests, behave-html-formatter, etc.)
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy the rest of your project
COPY . /app

# Where we will write HTML reports inside the container
RUN mkdir -p /app/reports

# --- Runtime configuration ---
# Toggle headless/headful via env (your features/ui/environment.py already reads this)
ENV HEADLESS=true
# Base URL for UI tests (your code reads ctx.ui_base from env or default)
ENV UI_BASE=https://sdaia.gov.sa

# Default command: run ALL features and write a combined HTML report.
# You can override the CMD at `docker run` time to run UI-only or API-only.
CMD ["bash", "-lc", "\
  python -m behave -f pretty \
  -f behave_html_formatter:HTMLFormatter -o /app/reports/behave_report.html \
"]
