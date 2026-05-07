#!/usr/bin/env python3
"""
Google Search Console API wrapper
https://developers.google.com/webmaster-tools/search-console-api-original/v3

Requires OAuth or Service Account with access to the property.
Scopes:
- https://www.googleapis.com/auth/webmasters.readonly (read)
- https://www.googleapis.com/auth/webmasters (write)
"""

import json
import urllib.request
import urllib.parse
import urllib.error
import sys
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta

BASE_URL = "https://www.googleapis.com/webmasters/v3"

# Optional: use google-auth if available
try:
    from .auth import get_access_token
except ImportError:
    try:
        from auth import get_access_token
    except ImportError:
        get_access_token = None


def _request(
    endpoint: str,
    access_token: str,
    method: str = "GET",
    payload: Optional[Dict] = None,
    params: Optional[Dict] = None,
) -> Dict[str, Any]:
    url = f"{BASE_URL}{endpoint}"
    if params:
        url += "?" + urllib.parse.urlencode(params)

    data = json.dumps(payload).encode("utf-8") if payload else None
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        method=method,
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        raise RuntimeError(f"GSC API error {e.code}: {body}")


def list_sites(access_token: str) -> List[Dict[str, str]]:
    """List all Search Console properties."""
    data = _request("/sites", access_token)
    return data.get("siteEntry", [])


def get_site(access_token: str, site_url: str) -> Dict[str, Any]:
    """Get info about a specific property."""
    encoded = urllib.parse.quote(site_url, safe="")
    return _request(f"/sites/{encoded}", access_token)


def query_search_analytics(
    access_token: str,
    site_url: str,
    start_date: str,
    end_date: str,
    dimensions: Optional[List[str]] = None,
    row_limit: int = 25000,
    dimension_filter_groups: Optional[List[Dict]] = None,
    aggregation_type: Optional[str] = None,
    data_state: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Query Search Analytics data.

    Args:
        site_url: Full URL of the property (e.g., https://example.com/)
        start_date: YYYY-MM-DD
        end_date: YYYY-MM-DD
        dimensions: e.g., ["query", "page", "country", "device", "searchAppearance", "date"]
        row_limit: Max rows (default 25000)
    """
    encoded = urllib.parse.quote(site_url, safe="")
    payload: Dict[str, Any] = {
        "startDate": start_date,
        "endDate": end_date,
        "rowLimit": row_limit,
    }
    if dimensions:
        payload["dimensions"] = dimensions
    if dimension_filter_groups:
        payload["dimensionFilterGroups"] = dimension_filter_groups
    if aggregation_type:
        payload["aggregationType"] = aggregation_type
    if data_state:
        payload["dataState"] = data_state

    return _request(
        f"/sites/{encoded}/searchAnalytics/query",
        access_token,
        method="POST",
        payload=payload,
    )


def get_sitemaps(access_token: str, site_url: str) -> List[Dict[str, Any]]:
    """List sitemaps for a property."""
    encoded = urllib.parse.quote(site_url, safe="")
    data = _request(f"/sites/{encoded}/sitemaps", access_token)
    return data.get("sitemap", [])


def inspect_url(
    access_token: str,
    site_url: str,
    inspection_url: str,
    language_code: str = "en-US",
) -> Dict[str, Any]:
    """
    URL Inspection API (v1).
    https://developers.google.com/webmaster-tools/v1/urlInspection.index
    """
    encoded = urllib.parse.quote(site_url, safe="")
    payload = {
        "inspectionUrl": inspection_url,
        "siteUrl": site_url,
        "languageCode": language_code,
    }
    return _request(
        f"/sites/{encoded}/urlInspection/index/inspect",
        access_token,
        method="POST",
        payload=payload,
    )


def format_sites(sites: List[Dict[str, str]]) -> str:
    lines = ["Search Console Properties:"]
    for site in sites:
        lines.append(f"  - {site.get('siteUrl')} ({site.get('permissionLevel')})")
    return "\n".join(lines)


def format_analytics(data: Dict[str, Any]) -> str:
    rows = data.get("rows", [])
    lines = [f"Search Analytics — {len(rows)} rows"]
    for row in rows:
        keys = " | ".join(row.get("keys", []))
        clicks = row.get("clicks", 0)
        impressions = row.get("impressions", 0)
        ctr = row.get("ctr", 0)
        position = row.get("position", 0)
        lines.append(
            f"  {keys} — clicks={clicks}, impr={impressions}, ctr={round(ctr*100,2)}%, pos={round(position,1)}"
        )
    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("Usage: python search_console.py <command> [args...]")
        print("Commands: sites, analytics <site_url> [days], inspect <site_url> <inspection_url>")
        sys.exit(1)

    cmd = sys.argv[1]
    if not get_access_token:
        print("ERROR: auth module not available.")
        sys.exit(1)

    token = get_access_token()

    if cmd == "sites":
        sites = list_sites(token)
        print(format_sites(sites))

    elif cmd == "analytics":
        if len(sys.argv) < 3:
            print("Usage: python search_console.py analytics <site_url> [days_back=28]")
            sys.exit(1)
        site_url = sys.argv[2]
        days = int(sys.argv[3]) if len(sys.argv) > 3 else 28
        end = datetime.now().date()
        start = end - timedelta(days=days)
        data = query_search_analytics(
            token,
            site_url,
            str(start),
            str(end),
            dimensions=["query", "page"],
            row_limit=100,
        )
        print(format_analytics(data))

    elif cmd == "inspect":
        if len(sys.argv) < 4:
            print("Usage: python search_console.py inspect <site_url> <inspection_url>")
            sys.exit(1)
        site_url = sys.argv[2]
        inspection_url = sys.argv[3]
        data = inspect_url(token, site_url, inspection_url)
        print(json.dumps(data, indent=2))

    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()
