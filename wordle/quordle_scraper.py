#!/usr/bin/env python3
"""
quordle_scraper.py

Look up the Quordle answer for a given date by scraping the publicly
posted answer archive at tryhardguides.com.

Usage:
    python quordle_scraper.py 2026-08-15
    python quordle_scraper.py "August 15, 2026"
    python quordle_scraper.py            # defaults to today

Requires:
    pip install requests beautifulsoup4 python-dateutil --break-system-packages
"""

import re
import sys
from datetime import date

import requests
from bs4 import BeautifulSoup
from dateutil import parser as dateparser
from datetime import date, timedelta


ARCHIVE_URL = "https://tryhardguides.com/quordle-answers/"
USER_AGENT = "Mozilla/5.0 (compatible; QuordleLookup/1.0; +https://example.com)"

# Matches lines like:
# "Quordle 1680 – August 31st, 2026 – ALIVE, LOUSE, ABOVE, MOSSY"
LINE_PATTERN = re.compile(
    r"Quordle\s+(\d+)\s*[–-]\s*"
    r"([A-Za-z]+ \d{1,2}(?:st|nd|rd|th)?,?\s*\d{4})\s*[–-]\s*"
    r"([A-Z]{5}(?:,\s*[A-Z]{5}){1,3})"
)


def fetch_archive_text() -> str:
    """Download the archive page and return its visible text."""
    resp = requests.get(ARCHIVE_URL, headers={"User-Agent": USER_AGENT}, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    return soup.get_text("\n")


def parse_archive(text: str) -> dict:
    """
    Parse the archive text into {date_object: {"puzzle_number": int, "words": [...]}}
    """
    results = {}
    for match in LINE_PATTERN.finditer(text):
        puzzle_number, raw_date, raw_words = match.groups()
        # Strip ordinal suffixes (1st, 2nd, 3rd, 4th...) so dateutil can parse cleanly
        clean_date = re.sub(r"(\d)(st|nd|rd|th)", r"\1", raw_date)
        try:
            parsed_date = dateparser.parse(clean_date).date()
        except (ValueError, OverflowError):
            continue
        words = [w.strip() for w in raw_words.split(",")]
        results[parsed_date] = {"puzzle_number": int(puzzle_number), "words": words}
    return results


def get_quordle_for_date(target: date) -> dict | None:
    text = fetch_archive_text()
    archive = parse_archive(text)
    return archive.get(target)


def old_main():
    if len(sys.argv) > 1:
        raw_input_date = " ".join(sys.argv[1:])
        try:
            target_date = dateparser.parse(raw_input_date).date()
        except (ValueError, OverflowError):
            print(f"Could not parse date: {raw_input_date!r}")
            sys.exit(1)
    else:
        target_date = date.today()

    print(f"Looking up Quordle answer for {target_date.isoformat()} ...")
    result = get_quordle_for_date(target_date)

    if result is None:
        print(
            "No answer found for that date. It may be outside the archive's "
            "range, or the site's format may have changed."
        )
        sys.exit(1)

    print(f"Quordle #{result['puzzle_number']} ({target_date.isoformat()}):")
    print(", ".join(result["words"]))

def main():
    today = date.today()
    num_days = 1700  # how many days back you want to go

    for i in range(1, num_days+1):
        current_date = today - timedelta(days=i)

        result = get_quordle_for_date(current_date)
        if result is None:
            print(
                "No answer found for that date. It may be outside the archive's "
                "range, or the site's format may have changed."
            )

        print(f"{result['puzzle_number']},{current_date.isoformat()}," + ",".join(result["words"]))
        

if __name__ == "__main__":
    main()
