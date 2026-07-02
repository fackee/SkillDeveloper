#!/usr/bin/env python3
# /// script
# dependencies = [
#   "httpx",
#   "beautifulsoup4",
# ]
# ///
"""
Fetch GitHub Trending repositories and output structured JSON.

Usage:
    uv run scripts/fetch_github_trending.py [--language LANG] [--since daily|weekly|monthly] [--limit N]

Examples:
    uv run scripts/fetch_github_trending.py
    uv run scripts/fetch_github_trending.py --language python --since weekly
    uv run scripts/fetch_github_trending.py --since daily --limit 10
"""

import argparse
import json
import sys
from datetime import datetime

import httpx
from bs4 import BeautifulSoup


def fetch_trending(language: str = "", since: str = "daily", limit: int = 20) -> list[dict]:
    url = "https://github.com/trending"
    if language:
        url += f"/{language.lower()}"
    params = {"since": since}

    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9",
    }

    try:
        resp = httpx.get(url, params=params, headers=headers, follow_redirects=True, timeout=15)
        resp.raise_for_status()
    except httpx.HTTPError as e:
        print(f"Error fetching GitHub Trending: {e}", file=sys.stderr)
        sys.exit(1)

    soup = BeautifulSoup(resp.text, "html.parser")
    articles = soup.select("article.Box-row")

    results = []
    for article in articles[:limit]:
        # Repo name
        h2 = article.select_one("h2.h3 a")
        if not h2:
            continue
        repo_path = h2.get("href", "").strip("/")
        repo_url = f"https://github.com/{repo_path}"

        # Description
        desc_el = article.select_one("p.col-9")
        description = desc_el.get_text(strip=True) if desc_el else ""

        # Language
        lang_el = article.select_one("[itemprop='programmingLanguage']")
        lang = lang_el.get_text(strip=True) if lang_el else ""

        # Stars (total)
        stars_el = article.select_one("a[href$='/stargazers']")
        stars_raw = stars_el.get_text(strip=True) if stars_el else "0"
        stars_raw = stars_raw.replace(",", "").strip()

        # Stars today/this period
        stars_period_el = article.select_one("span.d-inline-block.float-sm-right")
        stars_period = stars_period_el.get_text(strip=True) if stars_period_el else ""
        # Normalize: "456 stars today" -> "+456"
        if stars_period:
            digits = "".join(c for c in stars_period if c.isdigit() or c == ",")
            digits = digits.replace(",", "")
            stars_period = f"+{digits}" if digits else stars_period

        results.append({
            "repo": repo_path,
            "url": repo_url,
            "description": description,
            "language": lang,
            "stars": stars_raw,
            "stars_period": stars_period,
        })

    return results


def main():
    parser = argparse.ArgumentParser(description="Fetch GitHub Trending repositories")
    parser.add_argument("--language", default="", help="Filter by programming language (e.g. python)")
    parser.add_argument("--since", default="daily", choices=["daily", "weekly", "monthly"],
                        help="Time range (default: daily)")
    parser.add_argument("--limit", type=int, default=20, help="Max number of repos to return (default: 20)")
    args = parser.parse_args()

    repos = fetch_trending(language=args.language, since=args.since, limit=args.limit)

    output = {
        "fetched_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        "since": args.since,
        "language_filter": args.language or "all",
        "count": len(repos),
        "repositories": repos,
    }

    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
