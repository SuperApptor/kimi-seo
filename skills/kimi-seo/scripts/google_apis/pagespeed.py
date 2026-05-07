#!/usr/bin/env python3
"""
PageSpeed Insights v5 + CrUX Field Data
Google API Key required (no OAuth needed for PSI)
https://developers.google.com/speed/docs/insights/v5/get-started
"""

import json
import urllib.request
import urllib.parse
import urllib.error
import sys
from typing import Optional, Dict, Any

BASE_URL = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"


def run_pagespeed(
    url: str,
    api_key: str,
    strategy: str = "mobile",
    category: Optional[str] = None,
    locale: str = "en_US",
    utm_campaign: Optional[str] = None,
    utm_source: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Run PageSpeed Insights for a URL.

    Args:
        url: The URL to analyze
        api_key: Google API key
        strategy: 'mobile' or 'desktop'
        category: 'PERFORMANCE', 'ACCESSIBILITY', 'BEST_PRACTICES', 'SEO', 'PWA'
        locale: Locale for results
    """
    params = {
        "url": url,
        "key": api_key,
        "strategy": strategy,
        "locale": locale,
    }
    if category:
        params["category"] = category
    if utm_campaign:
        params["utm_campaign"] = utm_campaign
    if utm_source:
        params["utm_source"] = utm_source

    query = urllib.parse.urlencode(params)
    full_url = f"{BASE_URL}?{query}"

    try:
        with urllib.request.urlopen(full_url, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        try:
            err = json.loads(error_body)
            raise RuntimeError(f"PSI API error: {err.get('error', {}).get('message', error_body)}")
        except json.JSONDecodeError:
            raise RuntimeError(f"PSI HTTP error {e.code}: {error_body}")
    except Exception as e:
        raise RuntimeError(f"PSI request failed: {e}")


def extract_vitals(data: Dict[str, Any]) -> Dict[str, Any]:
    """Extract Core Web Vitals and scores from PSI response."""
    result = {}

    # Lighthouse result
    lighthouse = data.get("lighthouseResult", {})
    result["requestedUrl"] = lighthouse.get("requestedUrl")
    result["finalUrl"] = lighthouse.get("finalUrl")
    result["strategy"] = data.get("analysisUTCTimestamp", "unknown")

    # Categories
    categories = lighthouse.get("categories", {})
    result["scores"] = {
        cat_id: cat.get("score")
        for cat_id, cat in categories.items()
    }

    # Audits
    audits = lighthouse.get("audits", {})
    vitals = {}

    # Core Web Vitals
    cwv_map = {
        "largest-contentful-paint": "LCP",
        "interaction-to-next-paint": "INP",
        "cumulative-layout-shift": "CLS",
        "first-contentful-paint": "FCP",
        "total-blocking-time": "TBT",
        "speed-index": "SI",
        "max-potential-fid": "MPF",
    }

    for audit_id, label in cwv_map.items():
        audit = audits.get(audit_id, {})
        if audit:
            vitals[label] = {
                "value": audit.get("numericValue"),
                "displayValue": audit.get("displayValue"),
                "score": audit.get("score"),
            }

    result["lighthouse_vitals"] = vitals

    # CrUX field data (if available)
    loading_experience = data.get("loadingExperience", {})
    metrics = loading_experience.get("metrics", {})
    crux = {}
    for key, metric in metrics.items():
        crux[key] = {
            "percentile": metric.get("percentile"),
            "category": metric.get("category"),  # FAST, AVERAGE, SLOW
            "distributions": metric.get("distributions"),
        }
    result["crux_field_data"] = crux
    result["crux_overall_category"] = loading_experience.get("overall_category")

    # Origin fallback
    origin_le = data.get("originLoadingExperience", {})
    if origin_le:
        result["crux_origin_overall"] = origin_le.get("overall_category")
        result["crux_origin_metrics"] = {
            k: {
                "percentile": v.get("percentile"),
                "category": v.get("category"),
            }
            for k, v in origin_le.get("metrics", {}).items()
        }

    return result


def format_report(data: Dict[str, Any], strategy: str) -> str:
    """Return a human-readable report string."""
    r = extract_vitals(data)
    lines = []
    lines.append(f"PageSpeed Insights Report — {strategy.upper()}")
    lines.append(f"URL: {r.get('finalUrl') or r.get('requestedUrl')}")
    lines.append("")

    # Scores
    lines.append("Lighthouse Scores:")
    for cat, score in r.get("scores", {}).items():
        s = score if score is None else round(score * 100)
        lines.append(f"  {cat}: {s}/100")
    lines.append("")

    # CrUX
    crux = r.get("crux_field_data", {})
    if crux:
        lines.append("CrUX Field Data (real users):")
        for key, metric in crux.items():
            pct = metric.get("percentile")
            cat = metric.get("category")
            lines.append(f"  {key}: {pct} ({cat})")
        lines.append(f"Overall: {r.get('crux_overall_category')}")
    else:
        lines.append("No CrUX field data available (insufficient real-user data).")
    lines.append("")

    # Lighthouse vitals
    vitals = r.get("lighthouse_vitals", {})
    if vitals:
        lines.append("Lighthouse Lab Data:")
        for key, metric in vitals.items():
            dv = metric.get("displayValue", "N/A")
            sc = metric.get("score")
            sc_str = f"score={round(sc*100)}" if sc is not None else "score=N/A"
            lines.append(f"  {key}: {dv} ({sc_str})")

    return "\n".join(lines)


def main():
    if len(sys.argv) < 3:
        print("Usage: python pagespeed.py <url> <api_key> [mobile|desktop]")
        sys.exit(1)

    url = sys.argv[1]
    api_key = sys.argv[2]
    strategy = sys.argv[3] if len(sys.argv) > 3 else "mobile"

    print(f"Running PSI for {url} ({strategy})...")
    data = run_pagespeed(url, api_key, strategy=strategy)
    print(format_report(data, strategy))


if __name__ == "__main__":
    main()
