"""
TEST SUITE 2: Selenium UI Automation Tests
Tests a Canadian e-commerce checkout page for UI defects.

NOTE: These tests use Chrome in headless mode.
      Run: pytest tests/test_selenium_ui.py -v
      Requires: pip install selenium webdriver-manager
"""

import pytest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Try importing Selenium — skip gracefully if not installed
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

pytestmark = pytest.mark.skipif(
    not SELENIUM_AVAILABLE,
    reason="Selenium not installed. Run: pip install selenium webdriver-manager"
)


@pytest.fixture(scope="module")
def driver():
    """Setup Chrome headless driver."""
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    try:
        from webdriver_manager.chrome import ChromeDriverManager
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
    except Exception:
        driver = webdriver.Chrome(options=options)

    driver.implicitly_wait(10)
    yield driver
    driver.quit()


def get_dashboard_path():
    """Get absolute path to the local dashboard HTML file."""
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    return f"file://{base_dir}/dashboard/index.html"


class TestDashboardUI:

    def test_dashboard_page_loads(self, driver):
        """
        TC-UI-001: Dashboard page loads successfully.
        Expected: Page title contains 'Canadian E-Commerce'
        Severity: P1
        """
        driver.get(get_dashboard_path())
        assert "Canadian E-Commerce" in driver.title, (
            f"Page title mismatch. Got: {driver.title}"
        )

    def test_dashboard_has_kpi_cards(self, driver):
        """
        TC-UI-002: KPI summary cards are visible.
        Expected: At least 3 KPI cards rendered on page.
        Severity: P1
        """
        driver.get(get_dashboard_path())
        kpi_cards = driver.find_elements(By.CLASS_NAME, "kpi-card")
        assert len(kpi_cards) >= 3, (
            f"Expected at least 3 KPI cards, found {len(kpi_cards)}"
        )

    def test_defect_table_is_present(self, driver):
        """
        TC-UI-003: Defect summary table renders on page.
        Expected: Table with defect data visible.
        Severity: P2
        """
        driver.get(get_dashboard_path())
        table = driver.find_elements(By.TAG_NAME, "table")
        assert len(table) >= 1, "No defect table found on dashboard"

    def test_page_has_no_broken_headings(self, driver):
        """
        TC-UI-004: All section headings are present.
        Expected: H1 and H2 headings exist and are non-empty.
        Severity: P2
        """
        driver.get(get_dashboard_path())
        headings = driver.find_elements(By.XPATH, "//h1 | //h2")
        assert len(headings) > 0, "No headings found on dashboard"
        for h in headings:
            assert h.text.strip() != "", f"Empty heading found: {h.get_attribute('outerHTML')}"

    def test_province_section_present(self, driver):
        """
        TC-UI-005: Province breakdown section is visible.
        Expected: Province chart or section exists.
        Severity: P2
        """
        driver.get(get_dashboard_path())
        body_text = driver.find_element(By.TAG_NAME, "body").text
        assert "Province" in body_text or "province" in body_text, (
            "Province section not found on dashboard"
        )

    def test_defects_section_present(self, driver):
        """
        TC-UI-006: Defects section is displayed on page.
        Expected: 'Defect' keyword visible in dashboard.
        Severity: P1
        """
        driver.get(get_dashboard_path())
        body_text = driver.find_element(By.TAG_NAME, "body").text
        assert "Defect" in body_text or "defect" in body_text, (
            "Defects section not found on dashboard"
        )

    def test_cad_currency_displayed(self, driver):
        """
        TC-UI-007: CAD currency symbol appears on dashboard.
        Expected: '$' or 'CAD' visible confirming Canadian currency.
        Severity: P2
        """
        driver.get(get_dashboard_path())
        body_text = driver.find_element(By.TAG_NAME, "body").text
        assert "$" in body_text or "CAD" in body_text, (
            "No CAD currency indicator found on dashboard"
        )
