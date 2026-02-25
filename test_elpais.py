"""
Test Module: El País Opinion Section Scraper
=============================================
This test navigates to El País, verifies Spanish language,
scrapes the first 5 Opinion articles, translates headers,
and performs word frequency analysis.

Works both locally (Chrome) and on BrowserStack (cross-browser).
"""

import os
import re
import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException,
)
from utils import download_image, translate_text, count_repeated_words


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
EL_PAIS_HOME = "https://elpais.com"
EL_PAIS_OPINION = "https://elpais.com/opinion/"
IMAGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloaded_images")
MAX_ARTICLES = 5


# ---------------------------------------------------------------------------
# Helper: accept cookie / consent banner if present
# ---------------------------------------------------------------------------
def _accept_cookies(driver):
    """Dismiss the cookie consent banner if it appears."""
    try:
        wait = WebDriverWait(driver, 5)
        accept_btn = wait.until(
            EC.element_to_be_clickable((By.ID, "didomi-notice-agree-button"))
        )
        accept_btn.click()
        print("  -> Cookie consent accepted.")
        time.sleep(1)
    except TimeoutException:
        print("  -> No cookie consent banner found (skipped).")


# ---------------------------------------------------------------------------
# Helper: scrape a single article page
# ---------------------------------------------------------------------------
def _scrape_article(driver, url: str, index: int) -> dict:
    """
    Navigate to an article URL and extract its title, content, and cover image.

    Returns a dict with keys: title, content, image_url, image_saved.
    """
    driver.get(url)
    time.sleep(2)

    article = {"title": "", "content": "", "image_url": None, "image_saved": False}

    # --- Title ---
    try:
        title_el = driver.find_element(By.CSS_SELECTOR, "h1.a_t")
        article["title"] = title_el.text.strip()
    except NoSuchElementException:
        try:
            title_el = driver.find_element(By.TAG_NAME, "h1")
            article["title"] = title_el.text.strip()
        except NoSuchElementException:
            article["title"] = "(Title not found)"

    # --- Content ---
    try:
        body_el = driver.find_element(By.CSS_SELECTOR, "div.a_c")
        paragraphs = body_el.find_elements(By.TAG_NAME, "p")
        article["content"] = "\n".join(p.text for p in paragraphs if p.text.strip())
    except NoSuchElementException:
        try:
            paragraphs = driver.find_elements(
                By.CSS_SELECTOR, "article p, .article_body p, .articulo-cuerpo p"
            )
            article["content"] = "\n".join(p.text for p in paragraphs if p.text.strip())
        except NoSuchElementException:
            article["content"] = "(Content not found)"

    # --- Cover Image ---
    try:
        img_el = driver.find_element(
            By.CSS_SELECTOR, "figure img, .a_m_w img, article img"
        )
        img_url = img_el.get_attribute("src")
        if img_url:
            article["image_url"] = img_url
            # Download the image
            ext = "jpg"
            safe_title = re.sub(r"[^\w\s-]", "", article["title"])[:50].strip().replace(" ", "_")
            filename = f"article_{index + 1}_{safe_title}.{ext}"
            save_path = os.path.join(IMAGE_DIR, filename)
            article["image_saved"] = download_image(img_url, save_path)
    except NoSuchElementException:
        print(f"  -> No cover image found for article {index + 1}.")

    return article


# ---------------------------------------------------------------------------
# Main test
# ---------------------------------------------------------------------------
def test_scrape_opinion_articles(driver):
    """
    End-to-end test:
    1. Visit El País and verify Spanish language
    2. Navigate to Opinion section
    3. Scrape first 5 articles (title, content, image)
    4. Translate titles to English
    5. Analyze translated headers for repeated words
    """

    print("\n" + "=" * 80)
    print("  EL PAIS - OPINION SECTION SCRAPER")
    print("=" * 80)

    # ------------------------------------------------------------------
    # STEP 1: Visit El País homepage & verify Spanish
    # ------------------------------------------------------------------
    print("\n>> STEP 1: Visiting El Pais homepage...")
    driver.get(EL_PAIS_HOME)
    time.sleep(3)

    _accept_cookies(driver)

    # Verify the page is in Spanish
    html_tag = driver.find_element(By.TAG_NAME, "html")
    lang = html_tag.get_attribute("lang") or ""
    print(f"  Page language attribute: '{lang}'")

    # El País uses "es" or "es-ES" for Spanish
    assert lang.startswith("es"), (
        f"Expected page language to be Spanish ('es'), but got '{lang}'."
    )
    print("  [OK] Confirmed: Website is displayed in Spanish.\n")

    # ------------------------------------------------------------------
    # STEP 2: Navigate to Opinion section
    # ------------------------------------------------------------------
    print(">> STEP 2: Navigating to Opinion section...")
    driver.get(EL_PAIS_OPINION)
    time.sleep(3)

    _accept_cookies(driver)
    print(f"  [OK] Loaded: {driver.current_url}\n")

    # ------------------------------------------------------------------
    # STEP 3: Collect first 5 article links
    # ------------------------------------------------------------------
    print(">> STEP 3: Finding article links in Opinion section...")

    article_links = []
    try:
        # Try to find article links in the opinion section
        article_elements = driver.find_elements(
            By.CSS_SELECTOR, "article h2 a, .c_t a, div[data-dtm-region='portada_apertura'] h2 a"
        )

        seen_urls = set()
        for el in article_elements:
            try:
                href = el.get_attribute("href")
                if href and href not in seen_urls and "/opinion/" in href:
                    seen_urls.add(href)
                    article_links.append(href)
                    if len(article_links) >= MAX_ARTICLES:
                        break
            except StaleElementReferenceException:
                continue

        # If we didn't get enough with the strict filter, relax it
        if len(article_links) < MAX_ARTICLES:
            all_links = driver.find_elements(By.CSS_SELECTOR, "article h2 a, .c_t a")
            for el in all_links:
                try:
                    href = el.get_attribute("href")
                    if href and href not in seen_urls:
                        seen_urls.add(href)
                        article_links.append(href)
                        if len(article_links) >= MAX_ARTICLES:
                            break
                except StaleElementReferenceException:
                    continue

    except Exception as e:
        print(f"  [FAIL] Error finding articles: {e}")

    print(f"  Found {len(article_links)} article link(s):")
    for i, link in enumerate(article_links):
        print(f"    [{i + 1}] {link}")

    assert len(article_links) > 0, "No articles found in the Opinion section!"
    print()

    # ------------------------------------------------------------------
    # STEP 4: Scrape each article
    # ------------------------------------------------------------------
    print(">> STEP 4: Scraping articles...\n")

    articles = []
    for i, link in enumerate(article_links[:MAX_ARTICLES]):
        print(f"  -- Article {i + 1} of {min(len(article_links), MAX_ARTICLES)} --")
        print(f"  URL: {link}")
        article_data = _scrape_article(driver, link, i)
        articles.append(article_data)

        print(f"  Title (ES): {article_data['title']}")
        content_preview = article_data["content"][:300] + "..." if len(article_data["content"]) > 300 else article_data["content"]
        print(f"  Content (ES): {content_preview}")
        print(f"  Image URL: {article_data['image_url'] or 'N/A'}")
        print(f"  Image Saved: {'Yes' if article_data['image_saved'] else 'No'}")
        print()

    # ------------------------------------------------------------------
    # STEP 5: Translate titles to English
    # ------------------------------------------------------------------
    print(">> STEP 5: Translating article titles to English...\n")

    translated_titles = []
    for i, article in enumerate(articles):
        original = article["title"]
        translated = translate_text(original, src="es", dest="en")
        translated_titles.append(translated)
        print(f"  [{i + 1}] ES: {original}")
        print(f"       EN: {translated}")
        print()

    # ------------------------------------------------------------------
    # STEP 6: Analyze repeated words in translated headers
    # ------------------------------------------------------------------
    print(">> STEP 6: Analyzing translated headers for repeated words...\n")

    repeated = count_repeated_words(translated_titles, threshold=2)

    if repeated:
        print("  Words repeated more than twice across all headers:")
        print("  " + "-" * 40)
        for word, count in sorted(repeated.items(), key=lambda x: -x[1]):
            print(f"    '{word}' => {count} times")
    else:
        print("  No words are repeated more than twice across the headers.")

    print()
    print("=" * 80)
    print("  [OK] TEST COMPLETE")
    print("=" * 80)
    print()
