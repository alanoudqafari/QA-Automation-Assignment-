# features/ui/environment.py
from playwright.sync_api import sync_playwright
from config.settings import UI_BASE

def before_all(context):
    # start Playwright once for this suite
    context.pw = sync_playwright().start()
    context.browser = context.pw.chromium.launch(headless=True)
    context.context = context.browser.new_context()
    context.page = context.context.new_page()
    context.ui_base = UI_BASE
    # quick sanity print (you can remove later)
    print("[UI ENV] Playwright started. UI_BASE =", UI_BASE)

def after_all(context):
    try:
        context.page.close()
        context.context.close()
        context.browser.close()
        context.pw.stop()
        print("[UI ENV] Playwright closed.")
    except Exception as e:
        print("[UI ENV] Cleanup warning:", e)
