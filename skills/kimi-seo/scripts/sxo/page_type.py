#!/usr/bin/env python3
"""
Page Type Classifier for SXO
Heuristic detection of page archetypes based on URL, structure, and content.
"""

import re
from typing import Dict, Any


COMMON_PATTERNS = {
    "homepage": [
        r"^/$",
        r"^/index\.",
        r"^/home$",
    ],
    "product": [
        r"/product[/-]?",
        r"/produit[/-]?",
        r"/item[/-]?",
        r"/p/[\w-]+",
        r"/shop/[\w-]+",
        r"/buy[/-]?",
    ],
    "category": [
        r"/catego",
        r"/categorie",
        r"/collection",
        r"/cat/[\w-]+",
        r"/shop$",
        r"/products$",
        r"/department",
    ],
    "article": [
        r"/blog[/-]?",
        r"/article[/-]?",
        r"/post[/-]?",
        r"/news[/-]?",
        r"/[0-9]{4}/[0-9]{2}/",
        r"/guide[/-]?",
        r"/how[- ]?to",
    ],
    "landing": [
        r"/landing",
        r"/lp[/-]?",
        r"/promo",
        r"/offer",
        r"/campaign",
        r"/go[/-]?",
    ],
    "contact": [
        r"/contact",
        r"/about",
        r"/team",
        r"/a-propos",
    ],
    "checkout": [
        r"/checkout",
        r"/cart",
        r"/basket",
        r"/panier",
        r"/order",
        r"/payment",
    ],
}


def classify_page(page: Dict[str, Any]) -> str:
    """
    Classify a page into an archetype.
    Returns one of: homepage, product, category, article, landing, contact, checkout, other
    """
    url = page.get("url", "")
    path = re.sub(r"^https?://[^/]+", "", url)
    title = page.get("title", "").lower()
    h1 = page.get("h1", "").lower()
    text = page.get("text", "").lower()

    scores = {ptype: 0 for ptype in COMMON_PATTERNS}
    scores["other"] = 0

    # URL path matching
    for ptype, patterns in COMMON_PATTERNS.items():
        for pat in patterns:
            if re.search(pat, path, re.I):
                scores[ptype] += 2

    # Content signals
    if "price" in text or "add to cart" in text or "buy now" in text:
        scores["product"] += 1
    if "category" in title or "collection" in title:
        scores["category"] += 1
    if "blog" in path or "article" in path:
        scores["article"] += 1
    if "contact" in title or "contact" in path:
        scores["contact"] += 1
    if re.search(r"\$[0-9,]+\.[0-9]{2}", text):
        scores["product"] += 1
    if "form" in text and "submit" in text:
        scores["landing"] += 0.5

    # Homepage heuristics
    if path in ("/", "", "/index.html"):
        scores["homepage"] += 5

    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "other"


def classify_pages(pages: list) -> Dict[str, list]:
    """Group pages by detected type."""
    groups = {}
    for p in pages:
        ptype = classify_page(p)
        groups.setdefault(ptype, []).append(p)
    return groups
