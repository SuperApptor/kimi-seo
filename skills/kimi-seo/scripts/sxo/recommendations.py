#!/usr/bin/env python3
"""
SXO Recommendations Engine
Generates actionable fixes per page type based on crawl data.
"""

from typing import Dict, Any, List


def generate_recommendations(page_types: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    """Generate SXO recommendations per page type."""
    recs = []

    for ptype, pages in page_types.items():
        if not pages:
            continue

        # Aggregate stats
        avg_wc = sum(p.get("word_count", 0) for p in pages) / len(pages)
        missing_h1 = [p["url"] for p in pages if p.get("h1_count", 0) == 0]
        multiple_h1 = [p["url"] for p in pages if p.get("h1_count", 0) > 1]
        missing_canonical = [p["url"] for p in pages if not p.get("canonical")]
        missing_desc = [p["url"] for p in pages if not p.get("meta_description")]

        type_recs = {
            "page_type": ptype,
            "page_count": len(pages),
            "avg_word_count": round(avg_wc, 1),
            "issues": [],
        }

        if ptype == "homepage":
            if avg_wc < 100:
                type_recs["issues"].append("Homepage text is too thin; add value proposition copy.")
            if missing_h1:
                type_recs["issues"].append(f"{len(missing_h1)} homepage-like pages missing H1.")

        elif ptype == "product":
            if missing_desc:
                type_recs["issues"].append(f"{len(missing_desc)} product pages missing meta description.")
            if avg_wc < 200:
                type_recs["issues"].append("Product descriptions are too short; add specs, benefits, FAQ.")
            if missing_canonical:
                type_recs["issues"].append(f"{len(missing_canonical)} product pages missing canonical tag.")

        elif ptype == "category":
            if avg_wc < 150:
                type_recs["issues"].append("Category pages lack intro text; add 150+ words of curated content.")
            if missing_h1:
                type_recs["issues"].append(f"{len(missing_h1)} category pages missing H1.")

        elif ptype == "article":
            if avg_wc < 300:
                type_recs["issues"].append("Articles are thin; aim for 800+ words with depth.")
            if missing_h1:
                type_recs["issues"].append(f"{len(missing_h1)} articles missing H1.")
            if multiple_h1:
                type_recs["issues"].append(f"{len(multiple_h1)} articles have multiple H1s; fix structure.")

        elif ptype == "landing":
            if missing_desc:
                type_recs["issues"].append(f"{len(missing_desc)} landing pages missing meta description.")
            if avg_wc > 600:
                type_recs["issues"].append("Landing pages have too much text; reduce friction, focus on CTA.")

        elif ptype == "contact":
            if not any("form" in p.get("text", "").lower() for p in pages):
                type_recs["issues"].append("Contact pages should include a form or clear CTA.")

        elif ptype == "checkout":
            if missing_canonical:
                type_recs["issues"].append("Checkout pages should have self-referencing canonicals.")

        if missing_h1 and ptype not in ("homepage", "category", "article"):
            type_recs["issues"].append(f"{len(missing_h1)} pages missing H1.")

        recs.append(type_recs)

    return recs


def format_recommendations(recs: List[Dict[str, Any]]) -> str:
    lines = []
    for r in recs:
        lines.append(f"## {r['page_type'].upper()} ({r['page_count']} pages, avg {r['avg_word_count']} words)")
        if r["issues"]:
            for issue in r["issues"]:
                lines.append(f"- [ ] {issue}")
        else:
            lines.append("- No major SXO issues detected.")
        lines.append("")
    return "\n".join(lines)
