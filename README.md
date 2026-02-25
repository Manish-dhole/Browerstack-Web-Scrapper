# El País Opinion Section Scraper — Selenium + BrowserStack

Automated Selenium test that scrapes articles from **El País** (Opinion section), translates headers from Spanish to English, analyzes word frequency, and runs cross-browser tests on **BrowserStack**.

---

## Features

- ✅ Visits [El País](https://elpais.com) and verifies Spanish language
- ✅ Scrapes the first 5 Opinion articles (title + content)
- ✅ Downloads cover images to `./downloaded_images/`
- ✅ Translates article titles from Spanish → English (Google Translate)
- ✅ Identifies words repeated more than twice across all translated headers
- ✅ Runs locally with Chrome (headless)
- ✅ Runs on BrowserStack across 5 parallel browsers (3 desktop + 2 mobile)

---

## Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.8+ |
| Google Chrome | Latest (for local runs) |
| ChromeDriver | Matching Chrome version |
| BrowserStack Account | Free trial available |

---

## Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd manish-browerstack
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set BrowserStack credentials (for cross-browser testing)

```bash
# Windows (PowerShell)
$env:BROWSERSTACK_USERNAME = "your_username"
$env:BROWSERSTACK_ACCESS_KEY = "your_access_key"

# macOS/Linux
export BROWSERSTACK_USERNAME="your_username"
export BROWSERSTACK_ACCESS_KEY="your_access_key"
```

> You can find your credentials at [BrowserStack Account Settings](https://www.browserstack.com/accounts/settings).

---

## Running the Tests

### Run Locally (Chrome headless)

```bash
pytest test_elpais.py -v -s
```

### Run on BrowserStack (5 parallel threads)

```bash
browserstack-sdk pytest test_elpais.py -v -s
```

This will execute the test across 5 browser/platform combinations simultaneously:

| # | Browser | OS / Device |
|---|---|---|
| 1 | Chrome (latest) | Windows 11 |
| 2 | Firefox (latest) | macOS Sonoma |
| 3 | Edge (latest) | Windows 10 |
| 4 | Chrome | Samsung Galaxy S23 |
| 5 | Safari | iPhone 15 |

---

## Project Structure

```
├── browserstack.yml      # BrowserStack SDK configuration
├── conftest.py            # Pytest fixtures (WebDriver setup)
├── test_elpais.py         # Main test: scrape, translate, analyze
├── utils.py               # Helpers: download, translate, word count
├── requirements.txt       # Python dependencies
├── downloaded_images/     # Saved article cover images (auto-created)
├── .gitignore
└── README.md
```

---

## Sample Output

```
=============================================================
  EL PAÍS — OPINION SECTION SCRAPER
=============================================================

▶ STEP 1: Visiting El País homepage...
  Page language attribute: 'es'
  ✓ Confirmed: Website is displayed in Spanish.

▶ STEP 2: Navigating to Opinion section...
  ✓ Loaded: https://elpais.com/opinion/

▶ STEP 3: Finding article links in Opinion section...
  Found 5 article link(s)

▶ STEP 4: Scraping articles...
  Title (ES): La democracia necesita verdad
  Content (ES): ...
  ✓ Image saved: downloaded_images/article_1_La_democracia_necesita_verdad.jpg

▶ STEP 5: Translating article titles to English...
  [1] ES: La democracia necesita verdad
       EN: Democracy needs truth

▶ STEP 6: Analyzing translated headers for repeated words...
  Words repeated more than twice across all headers:
  ----------------------------------------
    'democracy' → 3 times

=============================================================
  ✓ TEST COMPLETE
=============================================================
```

---

## Tech Stack

- **Python 3** — Core language
- **Selenium WebDriver** — Browser automation
- **Pytest** — Test framework
- **pytest-xdist** — Parallel test execution
- **googletrans** — Google Translate API (free)
- **BrowserStack SDK** — Cloud cross-browser testing

---

## License

MIT
