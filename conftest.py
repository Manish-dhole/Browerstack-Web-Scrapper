"""
Pytest configuration and fixtures for El Pais Selenium tests.

Run modes:
  Local:        pytest test_elpais.py -v -s
  BrowserStack: pytest test_browserstack.py -v -s -n 5
"""

import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions


@pytest.fixture(scope="function")
def driver():
    """
    Create a local Chrome WebDriver (headless).
    Used by test_elpais.py for local validation.
    """
    chrome_options = ChromeOptions()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--lang=es")

    browser = webdriver.Chrome(options=chrome_options)
    browser.implicitly_wait(10)
    browser.set_page_load_timeout(60)

    yield browser

    browser.quit()
