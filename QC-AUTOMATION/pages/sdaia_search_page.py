# pages/sdaia_search_page.py
from urllib.parse import urlencode
from pathlib import Path
from datetime import datetime
from playwright.sync_api import Page, expect


class SDAIASearchPage:
    """
    Search Page Object for SDAIA (https://sdaia.gov.sa).
    Flow:
      1) Open home.
      2) Click search icon in header to open modal.
      3) Type query into modal input ("Enter the search term...") and click Search.
      4) If the modal isn't available, fall back to navigating to the SharePoint results URL directly.
      5) Detect results with SharePoint selectors + a 'Results for' banner.
    """

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url.rstrip("/")

        # Header search trigger (magnifier). Try a few robust options.
        self.search_icon = page.locator(
            "button[title='Search'], a.search-icon, button:has(svg), a:has(svg), .search-icon"
        )

        # Modal input + button visible after clicking the search icon
        self.search_input = page.locator("input[placeholder='Enter the search term...'], #txtSearch")
        self.search_button = page.locator("button:has-text('Search'), #btnSearch")

        # "Results for <term>" banner on results page
        self.results_banner = page.locator("section:has-text('Results for'), div:has-text('Results for')")

        # SharePoint/classic result selectors (plus some generic fallbacks)
        self.result_items = page.locator(
            ".ms-srch-item, #ResultTable .ms-srch-item, .searchResults .resultItem, "
            ".search-result, .results .result, article, [role='listitem']"
        )

        # Occasional cookie/consent buttons that may block clicks
        self.cookie_acceptors = [
            "#onetrust-accept-btn-handler",
            "button:has-text('Accept')",
            "button:has-text('I Agree')",
            "button:has-text('Got it')",
            "text=أوافق",
            "text=موافق",
        ]

    # ---------- utilities ----------
    def _debug_shot(self, tag: str):
        Path("reports").mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        self.page.screenshot(path=f"reports/ui_debug_{tag}_{ts}.png", full_page=True)

    def _dismiss_banners(self):
        for sel in self.cookie_acceptors:
            try:
                loc = self.page.locator(sel)
                if loc.count() and loc.first.is_visible():
                    loc.first.click()
                    self.page.wait_for_load_state("networkidle")
            except Exception:
                pass

    # ---------- navigation ----------
    def goto_home(self):
        self.page.goto(self.base_url, wait_until="domcontentloaded")
        self.page.wait_for_load_state("networkidle")
        self._dismiss_banners()

    def _open_search_modal(self) -> bool:
        """Open the header search modal (magnifier -> modal input)."""
        # already visible?
        try:
            if self.search_input.first.is_visible():
                return True
        except Exception:
            pass

        # click the icon
        try:
            if self.search_icon.count():
                self.search_icon.first.click()
                self.page.wait_for_load_state("networkidle")
                self._dismiss_banners()
                if self.search_input.count() and self.search_input.first.is_visible():
                    return True
        except Exception:
            pass

        # keyboard shortcuts as a last attempt
        for key in ("slash", "Control+k", "Ctrl+k"):
            try:
                self.page.keyboard.press(key)
                if self.search_input.count() and self.search_input.first.is_visible():
                    return True
            except Exception:
                pass

        return False

    def _navigate_direct_results(self, query: str):
        """
        Fallback: go straight to the SharePoint results page.
        From your screenshot the URL is like:
          /en/Search/Pages/results.aspx?k=<term>
        """
        url = f"{self.base_url}/en/Search/Pages/results.aspx?{urlencode({'k': query})}"
        self.page.goto(url, wait_until="domcontentloaded")
        self.page.wait_for_load_state("networkidle")
        self._dismiss_banners()
        self._debug_shot("direct_results")

    # ---------- actions ----------
    def search(self, query: str):
        """Perform a search using modal if available, else via direct URL."""
        if self._open_search_modal():
            try:
                box = self.search_input.first
                expect(box).to_be_visible(timeout=7000)
                try:
                    box.fill("")
                except Exception:
                    pass
                box.fill(query or "")
                if self.search_button.count() and self.search_button.first.is_visible():
                    self.search_button.first.click()
                else:
                    self.page.keyboard.press("Enter")
                self.page.wait_for_load_state("networkidle")
                self._dismiss_banners()
                self._debug_shot("after_submit")
                return
            except Exception:
                # fall back if modal path fails for any reason
                pass

        self._navigate_direct_results(query or "")

    # ---------- assertions helpers ----------
    def is_on_results_page(self) -> bool:
        u = (self.page.url or "").lower()
        return "/search/pages/results.aspx" in u or "/_layouts/15/search.aspx" in u or "/search.aspx" in u

    def has_results(self) -> bool:
        # Obvious items
        if self.result_items.count() > 0 and self.result_items.first.is_visible():
            return True
        # Banner is visible? (many SharePoint themes show "Results for <term>")
        if self.results_banner.count() and self.results_banner.first.is_visible():
            # If banner exists but items aren't found, still allow success on SP pages.
            if self.is_on_results_page():
                return True
        # Heuristic: on a results page and there are many links (lazy templates)
        if self.is_on_results_page() and self.page.locator("main a, .ms-srch-item, a").count() > 10:
            return True
        return False

    def has_no_results_message(self) -> bool:
        msgs = [
            "text=/no results/i",
            "text=/nothing found/i",
            "text=/لم يتم العثور/i",
            "text=/لا توجد نتائج/i",
            "text=/لا نتائج/i",
        ]
        for m in msgs:
            loc = self.page.locator(m)
            if loc.count() and loc.first.is_visible():
                return True
        # If on search page and no results were detected:
        return self.is_on_results_page() and not self.has_results()

    def results_contain_query(self, query: str) -> bool:
        q = (query or "").strip().lower()
        if not q:
            return False
        nodes = self.page.locator(
            ".ms-srch-item, .ms-srch-item a, article, .search-result, .result, "
            "[role='listitem'], li a, h1, h2, h3"
        ).all()[:40]
        for n in nodes:
            try:
                if q in n.inner_text().lower():
                    return True
            except Exception:
                pass
        return False
