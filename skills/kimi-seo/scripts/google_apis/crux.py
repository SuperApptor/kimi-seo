#!/usr/bin/env python3
"""
Chrome UX Report (CrUX) API
https://developer.chrome.com/docs/crux/api

Two endpoints:
- queryRecord: single URL or origin snapshot
- queryHistoryRecord: time-series history (requires API key)
"""

import json
import urllib.request
import urllib.parse
import urllib.error
import sys
from typing import Optional, Dict, Any

BASE_URL = "https://chromeuxreport.googleapis.com/v1/records:queryRecord"
HISTORY_URL = "https://chromeuxreport.googleapis.com/v1/records:queryHistoryRecord"


def query_record(
    api_key: str,
    url: Optional[str] = None,
    origin: Optional[str] = None,
    form_factor: Optional[str] = None,
    metrics: Optional[list] = None,
) -> Dict[str, Any]:
    """
    Query CrUX record for a URL or origin.

    Args:
        api_key: Google API key
        url: Exact URL (e.g., https://example.com/page)
        origin: Origin (e.g., https://example.com)
        form_factor: 'PHONE', 'TABLET', 'DESKTOP'
        metrics: List of metrics, e.g. ["largest_contentful_paint", "cumulative_layout_shift"]
    """
    if not url and not origin:
        raise ValueError("Provide either url or origin")

    payload: Dict[str, Any] = {}
    if url:
        payload["url"] = url
    if origin:
        payload["origin"] = origin
    if form_factor:
        payload["formFactor"] = form_factor
    if metrics:
        payload["metrics"] = metrics

    query = urllib.parse.urlencode({"key": api_key})
    full_url = f"{BASE_URL}?{query}"
    body = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        full_url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        raise RuntimeError(f"CrUX API error {e.code}: {error_body}")
    except Exception as e:
        raise RuntimeError(f"CrUX request failed: {e}")


def query_history(
    api_key: str,
    url: Optional[str] = None,
    origin: Optional[str] = None,
    form_factor: Optional[str] = None,
    metrics: Optional[list] = None,
) -> Dict[str, Any]:
    """Query CrUX history record (time-series)."""
    if not url and not origin:
        raise ValueError("Provide either url or origin")

    payload: Dict[str, Any] = {}
    if url:
        payload["url"] = url
    if origin:
        payload["origin"] = origin
    if form_factor:
        payload["formFactor"] = form_factor
    if metrics:
        payload["metrics"] = metrics

    query = urllib.parse.urlencode({"key": api_key})
    full_url = f"{HISTORY_URL}?{query}"
    body = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        full_url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        raise RuntimeError(f"CrUX History API error {e.code}: {error_body}")
    except Exception as e:
        raise RuntimeError(f"CrUX History request failed: {e}")


def format_record(data: Dict[str, Any]) -> str:
    record = data.get("record", {})
    key = record.get("key", {})
    metrics = record.get("metrics", {})
    coll_period = record.get("collectionPeriod", {})

    lines = []
    lines.append("CrUX Report")
    if key.get("url"):
        lines.append(f"URL: {key['url']}")
    if key.get("origin"):
        lines.append(f"Origin: {key['origin']}")
    if key.get("formFactor"):
        lines.append(f"Form Factor: {key['formFactor']}")
    lines.append(f"Collection Period: {coll_period.get('firstDate', {}).get('year')}-{coll_period.get('firstDate', {}).get('month')} to {coll_period.get('lastDate', {}).get('year')}-{coll_period.get('lastDate', {}).get('month')}")
    lines.append("")

    for metric_name, metric_data in metrics.items():
        hist = metric_data.get("histogram", [])
        percentiles = metric_data.get("percentiles", {})
        p75 = percentiles.get("p75", "N/A")
        lines.append(f"{metric_name}: p75 = {p75}")
        for bucket in hist:
            start = bucket.get("start")
            end = bucket.get("end")
            density = round(bucket.get("density", 0) * 100, 2)
            rng = f"{start}-{end}" if end is not None else f">= {start}"
            lines.append(f"  {rng}: {density}%")
        lines.append("")

    return "\n".join(lines)


def format_history(data: Dict[str, Any]) -> str:
    record = data.get("record", {})
    key = record.get("key", {})
    metrics = record.get("metrics", {})

    lines = []
    lines.append("CrUX History Report")
    if key.get("url"):
        lines.append(f"URL: {key['url']}")
    if key.get("origin"):
        lines.append(f"Origin: {key['origin']}")
    lines.append("")

    for metric_name, metric_data in metrics.items():
        lines.append(f"Metric: {metric_name}")
        for ts in metric_data.get("histogramTimeseries", []):
            # Each ts entry is a collectionPeriod + histogram
            # Simplified: just show we have data
            pass
        # Show p75 timeseries
        p75_series = metric_data.get("percentilesTimeseries", {}).get("p75s", [])
        lines.append(f"  p75 values over time: {p75_series}")
        lines.append("")

    return "\n".join(lines)


def main():
    if len(sys.argv) < 3:
        print("Usage: python crux.py <api_key> <url_or_origin> [--history] [--form-factor PHONE|DESKTOP|TABLET]")
        sys.exit(1)

    api_key = sys.argv[1]
    target = sys.argv[2]
    history = "--history" in sys.argv
    form_factor = None
    if "--form-factor" in sys.argv:
        idx = sys.argv.index("--form-factor")
        form_factor = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else None

    is_url = target.startswith("http://") or target.startswith("https://")
    kw = {"url": target} if is_url else {"origin": target}

    try:
        if history:
            data = query_history(api_key, form_factor=form_factor, **kw)
            print(format_history(data))
        else:
            data = query_record(api_key, form_factor=form_factor, **kw)
            print(format_record(data))
    except RuntimeError as e:
        print(str(e))
        sys.exit(1)


if __name__ == "__main__":
    main()
