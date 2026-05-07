#!/usr/bin/env python3
"""
Bing Web Search API wrapper
Microsoft offers a free tier (1000 queries/month).
Sign up: https://www.microsoft.com/en-us/bing/apis/bing-web-search-api
"""

import json
import urllib.request
import urllib.parse
import urllib.error
import sys
from typing import Optional, Dict, Any

BASE_URL = "https://api.bing.microsoft.com/v7.0/search"


def search(
    query: str,
    api_key: str,
    market: str = "en-US",
    count: int = 50,
    offset: int = 0,
    mkt: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Execute a Bing search.

    Args:
        query: Search query
        api_key: Bing API key
        market: Market code (e.g., en-US, fr-FR)
        count: Number of results (max 50)
        offset: Pagination offset
    """
    params = {
        "q": query,
        "count": min(count, 50),
        "offset": offset,
        "textDecorations": "false",
        "textFormat": "HTML",
    }
    if mkt:
        params["mkt"] = mkt
    elif market:
        params["mkt"] = market

    query_str = urllib.parse.urlencode(params)
    url = f"{BASE_URL}?{query_str}"

    req = urllib.request.Request(
        url,
        headers={"Ocp-Apim-Subscription-Key": api_key},
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        raise RuntimeError(f"Bing API error {e.code}: {body}")


def extract_organic(data: Dict[str, Any]) -> list:
    """Extract organic web results."""
    return data.get("webPages", {}).get("value", [])


def extract_related(data: Dict[str, Any]) -> list:
    """Extract related searches."""
    return data.get("relatedSearches", {}).get("value", [])


def format_results(data: Dict[str, Any]) -> str:
    lines = []
    organic = extract_organic(data)
    lines.append(f"Organic results: {len(organic)}")
    for i, r in enumerate(organic, 1):
        lines.append(f"{i}. {r.get('name')}")
        lines.append(f"   URL: {r.get('url')}")
        lines.append(f"   {r.get('snippet', '')}")
        lines.append("")

    related = extract_related(data)
    if related:
        lines.append("Related searches:")
        for r in related:
            lines.append(f"  - {r.get('text')}")
    return "\n".join(lines)


def main():
    if len(sys.argv) < 3:
        print("Usage: python bing_search.py <api_key> <query> [market=en-US]")
        sys.exit(1)

    api_key = sys.argv[1]
    query = sys.argv[2]
    market = sys.argv[3] if len(sys.argv) > 3 else "en-US"

    data = search(query, api_key, market=market)
    print(format_results(data))


if __name__ == "__main__":
    main()
