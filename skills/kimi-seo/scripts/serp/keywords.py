#!/usr/bin/env python3
"""
Keyword suggestion module
Uses free sources: DuckDuckGo related searches and autocomplete.
"""

import urllib.request
import urllib.parse
import json
import re
from typing import List, Dict


def ddg_autocomplete(query: str) -> List[str]:
    """Fetch DuckDuckGo autocomplete suggestions."""
    url = f"https://duckduckgo.com/ac/?q={urllib.parse.quote(query)}&type=list"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            # Response format: ["query", ["suggestion1", "suggestion2", ...]]
            if isinstance(data, list) and len(data) > 1:
                return data[1]
    except Exception:
        pass
    return []


def ddg_related(query: str) -> List[str]:
    """Fetch related searches from DuckDuckGo HTML."""
    from scraper import fetch_ddg, extract_ddg_results
    html = fetch_ddg(query)
    # Look for <div class="result__a"> inside related searches block
    # DuckDuckGo sometimes has a separate related queries section
    related = []
    pattern = re.compile(r'<a[^>]+class="result__a"[^>]+href="[^"]*q=([^"&]+)"[^>]*>(.*?)</a>', re.S | re.I)
    for m in pattern.finditer(html):
        text = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        if text and text.lower() != query.lower():
            related.append(text)
    return list(dict.fromkeys(related))[:10]


def get_suggestions(query: str) -> Dict[str, List[str]]:
    """Get keyword suggestions from multiple free sources."""
    return {
        "autocomplete": ddg_autocomplete(query),
        "related": ddg_related(query),
    }


def main():
    import sys
    if len(sys.argv) < 2:
        print("Usage: python keywords.py <query>")
        sys.exit(1)

    query = sys.argv[1]
    print(f"Suggestions for: {query}\n")
    suggestions = get_suggestions(query)
    print("Autocomplete:")
    for s in suggestions["autocomplete"]:
        print(f"  - {s}")
    print("\nRelated:")
    for s in suggestions["related"]:
        print(f"  - {s}")


if __name__ == "__main__":
    main()
