#!/usr/bin/env python3
"""
Google Analytics 4 (GA4) Data API wrapper
https://developers.google.com/analytics/devguides/reporting/data/v1

Requires OAuth or Service Account with GA4 property access.
Scope: https://www.googleapis.com/auth/analytics.readonly
"""

import json
import urllib.request
import urllib.parse
import urllib.error
import sys
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta

BASE_URL = "https://analyticsdata.googleapis.com/v1beta"

# Optional: use google-auth if available
try:
    from .auth import get_access_token
except ImportError:
    try:
        from auth import get_access_token
    except ImportError:
        get_access_token = None


def _request(
    property_id: str,
    endpoint: str,
    access_token: str,
    method: str = "POST",
    payload: Optional[Dict] = None,
) -> Dict[str, Any]:
    url = f"{BASE_URL}/properties/{property_id}{endpoint}"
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
        raise RuntimeError(f"GA4 API error {e.code}: {body}")


def run_report(
    property_id: str,
    access_token: str,
    date_ranges: List[Dict[str, str]],
    metrics: List[Dict[str, str]],
    dimensions: Optional[List[Dict[str, str]]] = None,
    dimension_filter: Optional[Dict] = None,
    limit: int = 10000,
    offset: int = 0,
) -> Dict[str, Any]:
    """
    Run a GA4 report.

    Args:
        property_id: GA4 property ID (e.g., '123456789')
        date_ranges: [{"startDate": "7daysAgo", "endDate": "today"}]
        metrics: [{"name": "sessions"}, {"name": "totalUsers"}]
        dimensions: [{"name": "sessionDefaultChannelGrouping"}]
    """
    payload: Dict[str, Any] = {
        "dateRanges": date_ranges,
        "metrics": metrics,
        "limit": limit,
        "offset": offset,
    }
    if dimensions:
        payload["dimensions"] = dimensions
    if dimension_filter:
        payload["dimensionFilter"] = dimension_filter

    return _request(property_id, ":runReport", access_token, payload=payload)


def run_realtime_report(
    property_id: str,
    access_token: str,
    metrics: List[Dict[str, str]],
    dimensions: Optional[List[Dict[str, str]]] = None,
    limit: int = 10000,
) -> Dict[str, Any]:
    """Run a realtime report."""
    payload: Dict[str, Any] = {
        "metrics": metrics,
        "limit": limit,
    }
    if dimensions:
        payload["dimensions"] = dimensions
    return _request(property_id, ":runRealtimeReport", access_token, payload=payload)


def format_report(data: Dict[str, Any]) -> str:
    dimension_headers = [d.get("name") for d in data.get("dimensionHeaders", [])]
    metric_headers = [m.get("name") for m in data.get("metricHeaders", [])]
    rows = data.get("rows", [])

    lines = ["GA4 Report"]
    lines.append("Dimensions: " + ", ".join(dimension_headers))
    lines.append("Metrics: " + ", ".join(metric_headers))
    lines.append(f"Rows: {len(rows)}")
    lines.append("")

    for row in rows:
        dims = " | ".join(row.get("dimensionValues", []))
        mets = " | ".join(row.get("metricValues", []))
        lines.append(f"  {dims} — {mets}")
    return "\n".join(lines)


def main():
    if len(sys.argv) < 3:
        print("Usage: python ga4.py <property_id> <command> [args...]")
        print("Commands: report [days=28], realtime")
        sys.exit(1)

    property_id = sys.argv[1]
    cmd = sys.argv[2]

    if not get_access_token:
        print("ERROR: auth module not available.")
        sys.exit(1)

    token = get_access_token()

    if cmd == "report":
        days = int(sys.argv[3]) if len(sys.argv) > 3 else 28
        end = datetime.now().date()
        start = end - timedelta(days=days)
        data = run_report(
            property_id,
            token,
            date_ranges=[{"startDate": str(start), "endDate": str(end)}],
            metrics=[
                {"name": "sessions"},
                {"name": "totalUsers"},
                {"name": "screenPageViews"},
            ],
            dimensions=[{"name": "sessionDefaultChannelGrouping"}],
            limit=100,
        )
        print(format_report(data))

    elif cmd == "realtime":
        data = run_realtime_report(
            property_id,
            token,
            metrics=[{"name": "activeUsers"}],
            dimensions=[{"name": "country"}],
            limit=20,
        )
        print(format_report(data))

    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()
