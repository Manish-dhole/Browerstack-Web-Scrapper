"""
BrowserStack Cross-Browser Test Runner
=======================================
Runs the El Pais scraper test across 5 different browser/platform combos
in parallel using pytest-xdist.

Usage:
    pytest test_browserstack.py -v -s -n 5

Each test function targets a specific browser/platform on BrowserStack
via webdriver.Remote. All 5 run in parallel with -n 5.
"""

import os
import re
import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.safari.options import Options as SafariOptions
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException,
)
from utils import download_image, translate_text, count_repeated_words


# ---------------------------------------------------------------------------
# BrowserStack credentials
# ---------------------------------------------------------------------------
BS_USERNAME = os.environ.get("BROWSERSTACK_USERNAME", "amanishdhole_LYMRjJ")
BS_ACCESS_KEY = os.environ.get("BROWSERSTACK_ACCESS_KEY", "HHbCRVr3LzVyrnCBnk9r")
BS_HUB_URL = f"https://{BS_USERNAME}:{BS_ACCESS_KEY}@hub-cloud.browserstack.com/wd/hub"

EL_PAIS_HOME = "https://elpais.com"
EL_PAIS_OPINION = "https://elpais.com/opinion/"
IMAGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloaded_images")
MAX_ARTICLES = 5


# ---------------------------------------------------------------------------
# 5 Browser/Platform configurations
# ---------------------------------------------------------------------------
BROWSER_CONFIGS = [
    {
        "name": "Chrome_Win11",
        "bstack:options": {
            "os": "Windows",
            "osVersion": "11",
            "browserName": "Chrome",
            "browserVersion": "latest",
            "projectName": "El Pais Scraper",
            "buildName": "Cross-Browser Test",
            "sessionName": "Chrome - Windows 11",
        },
    },
    {
        "name": "Firefox_macOS",
        "bstack:options": {
            "os": "OS X",
            "osVersion": "Sonoma",
            "browserName": "Firefox",
            "browserVersion": "latest",
            "projectName": "El Pais Scraper",
            "buildName": "Cross-Browser Test",
            "sessionName": "Firefox - macOS Sonoma",
        },
    },
    {
        "name": "Edge_Win10",
        "bstack:options": {
            "os": "Windows",
            "osVersion": "10",
            "browserName": "Edge",
            "browserVersion": "latest",
            "projectName": "El Pais Scraper",
            "buildName": "Cross-Browser Test",
            "sessionName": "Edge - Windows 10",
        },
    },
    {
        "name": "Samsung_Galaxy_S23",
        "bstack:options": {
            "deviceName": "Samsung Galaxy S23",
            "osVersion": "13.0",
            "projectName": "El Pais Scraper",
            "buildName": "Cross-Browser Test",
            "sessionName": "Samsung Galaxy S23",
        },
    },
    {
        "name": "iPhone_15",
        "bstack:options": {
            "deviceName": "iPhone 15",
            "osVersion": "17",
            "projectName": "El Pais Scraper",
            "buildName": "Cross-Browser Test",
            "sessionName": "iPhone 15 - Safari",
        },
    },
]


# ---------------------------------------------------------------------------
# Helper functions (same as test_elpais.py)
# ---------------------------------------------------------------------------
def _accept_cookies(driver):
    try:
        wait = WebDriverWait(driver, 5)
        accept_btn = wait.until(
            EC.element_to_be_clickable((By.ID, "didomi-notice-agree-button"))
        )
        accept_btn.click()
        time.sleep(1)
    except TimeoutException:
        pass


def _create_bs_driver(config):
    """Create a BrowserStack Remote WebDriver for the given config."""
    bstack_options = config["bstack:options"]

    options = ChromeOptions()
    options.set_capability("bstack:options", bstack_options)

    driver = webdriver.Remote(
        command_executor=BS_HUB_URL,
        options=options,
    )
    driver.implicitly_wait(10)
    driver.set_page_load_timeout(60)
    return driver


def _run_scraper_test(driver, config_name):
    """
    Run the full El Pais scraper test on the given driver.
    Returns True on success, raises on failure.
    """
    print(f"\n{'='*60}")
    print(f"  BROWSERSTACK: {config_name}")
    print(f"{'='*60}")

    # Step 1: Visit homepage & verify Spanish
    print(f"\n  [{config_name}] Step 1: Visiting El Pais...")
    driver.get(EL_PAIS_HOME)
    time.sleep(3)
    _accept_cookies(driver)

    html_tag = driver.find_element(By.TAG_NAME, "html")
    lang = html_tag.get_attribute("lang") or ""
    print(f"  [{config_name}] Page lang: '{lang}'")
    assert lang.startswith("es"), f"Expected Spanish, got '{lang}'"

    # Step 2: Navigate to Opinion
    print(f"  [{config_name}] Step 2: Navigating to Opinion...")
    driver.get(EL_PAIS_OPINION)
    time.sleep(3)
    _accept_cookies(driver)

    # Step 3: Find article links
    print(f"  [{config_name}] Step 3: Finding articles...")
    article_links = []
    article_elements = driver.find_elements(
        By.CSS_SELECTOR, "article h2 a, .c_t a"
    )
    seen = set()
    for el in article_elements:
        try:
            href = el.get_attribute("href")
            if href and href not in seen:
                seen.add(href)
                article_links.append(href)
                if len(article_links) >= MAX_ARTICLES:
                    break
        except StaleElementReferenceException:
            continue

    print(f"  [{config_name}] Found {len(article_links)} articles")
    assert len(article_links) > 0, "No articles found!"

    # Step 4: Scrape articles
    print(f"  [{config_name}] Step 4: Scraping articles...")
    titles = []
    for i, link in enumerate(article_links[:MAX_ARTICLES]):
        driver.get(link)
        time.sleep(2)
        try:
            title = driver.find_element(By.CSS_SELECTOR, "h1").text.strip()
        except NoSuchElementException:
            title = "(No title)"
        titles.append(title)
        print(f"    [{i+1}] {title}")

    # Step 5: Translate
    print(f"  [{config_name}] Step 5: Translating titles...")
    translated = []
    for i, t in enumerate(titles):
        tr = translate_text(t, src="es", dest="en")
        translated.append(tr)
        print(f"    [{i+1}] EN: {tr}")

    # Step 6: Word analysis
    print(f"  [{config_name}] Step 6: Word frequency analysis...")
    repeated = count_repeated_words(translated, threshold=2)
    if repeated:
        for word, count in sorted(repeated.items(), key=lambda x: -x[1]):
            print(f"    '{word}' => {count} times")
    else:
        print(f"    No words repeated more than twice.")

    print(f"\n  [{config_name}] [OK] PASSED")
    return True


# ---------------------------------------------------------------------------
# Test functions — one per browser (pytest-xdist runs them in parallel)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("config", BROWSER_CONFIGS, ids=[c["name"] for c in BROWSER_CONFIGS])
def test_elpais_cross_browser(config):
    """Run the El Pais scraper on a BrowserStack browser."""
    driver = None
    try:
        driver = _create_bs_driver(config)
        _run_scraper_test(driver, config["name"])
        if driver:
            driver.execute_script(
                'browserstack_executor: {"action": "setSessionStatus", "arguments": {"status":"passed","reason":"Test passed"}}'
            )
    except Exception as e:
        if driver:
            try:
                driver.execute_script(
                    f'browserstack_executor: {{"action": "setSessionStatus", "arguments": {{"status":"failed","reason":"{str(e)[:200]}"}}}}'
                )
            except Exception:
                pass
        raise
    finally:
        if driver:
            driver.quit()
