"""
Utility functions for El Pais scraper.
- Image downloading
- Text translation (Rapid Translate Multi Traduction API via RapidAPI)
- Word frequency analysis
"""

import os
import re
import requests
from collections import Counter


# ---------------------------------------------------------------------------
# Rapid Translate Multi Traduction API (RapidAPI)
# ---------------------------------------------------------------------------
RAPIDAPI_KEY = "8d359227femsh1e3a593eff972ecp138b4bjsn37d48ee80bc0"
RAPIDAPI_HOST = "rapid-translate-multi-traduction.p.rapidapi.com"
RAPIDAPI_URL = f"https://{RAPIDAPI_HOST}/t"


def download_image(url: str, save_path: str) -> bool:
    """
    Download an image from a URL and save it to disk.

    Args:
        url: Image URL to download.
        save_path: Local file path to save the image.

    Returns:
        True if download succeeded, False otherwise.
    """
    try:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        response = requests.get(url, stream=True, timeout=15)
        response.raise_for_status()
        with open(save_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"  [OK] Image saved: {save_path}")
        return True
    except Exception as e:
        print(f"  [FAIL] Failed to download image: {e}")
        return False


def translate_text(text: str, src: str = "es", dest: str = "en") -> str:
    """
    Translate text using Rapid Translate Multi Traduction API (RapidAPI).

    Args:
        text: Text to translate.
        src: Source language code (default: Spanish - "es").
        dest: Destination language code (default: English - "en").

    Returns:
        Translated text string.
    """
    try:
        headers = {
            "Content-Type": "application/json",
            "x-rapidapi-host": RAPIDAPI_HOST,
            "x-rapidapi-key": RAPIDAPI_KEY,
        }
        payload = {
            "from": src,
            "to": dest,
            "q": [text],
        }
        response = requests.post(RAPIDAPI_URL, json=payload, headers=headers, timeout=15)
        response.raise_for_status()
        result = response.json()
        # API returns a list of translated strings
        if isinstance(result, list) and len(result) > 0:
            return result[0]
        return str(result)
    except Exception as e:
        print(f"  [FAIL] Translation failed for '{text[:50]}...': {e}")
        return text  # Return original text on failure


def count_repeated_words(texts: list, threshold: int = 2) -> dict:
    """
    Count words that appear more than `threshold` times across all texts.

    Args:
        texts: List of strings to analyze.
        threshold: Minimum count for a word to be considered repeated.

    Returns:
        Dictionary of {word: count} for words exceeding the threshold.
    """
    # Combine all texts, lowercase, and extract words
    combined = " ".join(texts).lower()
    words = re.findall(r"[a-z]+", combined)

    # Filter out common stop words
    stop_words = {
        "the", "a", "an", "of", "in", "to", "and", "is", "it", "for",
        "on", "that", "this", "with", "as", "are", "was", "be", "by",
        "at", "or", "not", "but", "from", "its", "has", "have", "had",
        "do", "does", "did", "will", "would", "could", "should", "may",
        "can", "if", "no", "so", "up", "out", "about", "than",
        "them", "then", "he", "she", "we", "they", "his", "her", "our",
        "my", "your", "who", "what", "when", "where", "how", "all",
        "each", "which", "their", "there", "been", "more", "also",
    }

    # Count occurrences, filtering stop words and single-character words
    word_counts = Counter(w for w in words if len(w) > 1 and w not in stop_words)

    # Return only words exceeding the threshold
    return {word: count for word, count in word_counts.items() if count > threshold}
