#!/usr/bin/env python3
"""
Lightweight SERP scraper (no API key required)
Uses DuckDuckGo HTML results as fallback.
"""

import re
import urllib.request
import urllib.parse
import urllib.error
from html.parser import HTMLParser
from typing import List, Dict, Any


DDG_URL = "https://html.duckduckgo.com/html/"


def fetch_ddg(query: str) -> str:
    """Fetch DuckDuckGo HTML results."""
    data = urllib.parse.urlencode({"q": query, "kl": "us-en"})
    req = urllib.request.Request(
        DDG_URL,
        data=data.encode("utf-8"),
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        raise RuntimeError(f"DuckDuckGo fetch failed: {e}")


def extract_ddg_results(html: str) -> List[Dict[str, str]]:
    """Parse DuckDuckGo HTML for organic results."""
    results = []
    # Simple regex extraction (robust enough for DDG HTML)
    # Result blocks are usually in <div class="result__body">
    # Link: <a rel="nofollow" class="result__a" href="...">
    # Snippet: <a class="result__snippet">...

    pattern = re.compile(
        r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>.*?<a[^>]+class="result__snippet"[^>]*>(.*?)</a>',
        re.S | re.I,
    )
    for m in pattern.finditer(html):
        url = m.group(1)
        title = re.sub(r"<[^>]+>", "", m.group(2))
        snippet = re.sub(r"<[^>]+>", "", m.group(3))
        results.append({
            "url": urllib.parse.unquote(url),
            "title": title.strip(),
            "snippet": snippet.strip(),
        })
    return results


def search(query: str) -> List[Dict[str, str]]:
    """Search DuckDuckGo and return results."""
    html = fetch_ddg(query)
    return extract_ddg_results(html)


def main():
    import sys
    if len(sys.argv) < 2:
        print("Usage: python scraper.py <query>")
        sys.exit(1)

    query = sys.argv[1]
    results = search(query)
    for i, r in enumerate(results, 1):
        print(f"{i}. {r['title']}")
        print(f"   {r['url']}")
        print(f"   {r['snippet']}\n")


if __name__ == "__main__":
    main()
