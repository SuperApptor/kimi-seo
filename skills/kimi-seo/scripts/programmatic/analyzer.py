#!/usr/bin/env python3
"""
Programmatic SEO Analyzer
Detects thin content, cannibalization, doorway pages, and duplicate content.
"""

import re
import difflib
from collections import defaultdict, Counter
from typing import List, Dict, Any, Tuple, Set


# Thresholds
THIN_WORD_COUNT = 150
THIN_TEXT_RATIO = 0.02  # text chars / html chars
SIMILARITY_THRESHOLD = 0.85  # for duplicate / doorway detection
CANNIBALIZATION_THRESHOLD = 0.70  # title/h1 similarity


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())


def extract_keywords(text: str, min_len: int = 4, top_n: int = 10) -> List[str]:
    """Extract simple keyword candidates (word frequency)."""
    words = re.findall(r"\b[a-z]+\b", text.lower())
    # Filter common stop words
    stops = {
        "the", "and", "for", "are", "but", "not", "you", "all", "can", "had",
        "her", "was", "one", "our", "out", "day", "get", "has", "him", "his",
        "how", "man", "new", "now", "old", "see", "two", "way", "who", "boy",
        "did", "its", "let", "put", "say", "she", "too", "use", "with", "have",
        "this", "will", "your", "from", "they", "know", "want", "been", "good",
        "much", "some", "time", "very", "when", "come", "here", "just", "like",
        "long", "make", "many", "over", "such", "take", "than", "them", "well",
        "were", "what", "would", "there", "their", "said", "each", "which", "about",
        "could", "other", "after", "first", "never", "these", "think", "where",
        "being", "every", "great", "might", "shall", "still", "those", "while",
    }
    filtered = [w for w in words if w not in stops and len(w) >= min_len]
    counts = Counter(filtered)
    return [word for word, _ in counts.most_common(top_n)]


def text_similarity(a: str, b: str) -> float:
    """Return similarity ratio between two texts (0.0 - 1.0)."""
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def detect_thin_content(pages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Flag pages with low word count or poor text/HTML ratio."""
    issues = []
    for p in pages:
        if "error" in p:
            continue
        wc = p.get("word_count", 0)
        html_len = p.get("html_length", 1)
        text_len = len(p.get("text", ""))
        ratio = text_len / html_len if html_len else 0

        reasons = []
        if wc < THIN_WORD_COUNT:
            reasons.append(f"low_word_count ({wc} words)")
        if ratio < THIN_TEXT_RATIO:
            reasons.append(f"low_text_ratio ({ratio:.3f})")

        if reasons:
            issues.append({
                "url": p["url"],
                "type": "thin_content",
                "reasons": reasons,
                "word_count": wc,
                "text_ratio": round(ratio, 4),
            })
    return issues


def detect_cannibalization(pages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Flag pages targeting similar topics (similar titles/H1s/keywords)."""
    issues = []
    n = len(pages)
    for i in range(n):
        for j in range(i + 1, n):
            p1, p2 = pages[i], pages[j]
            if "error" in p1 or "error" in p2:
                continue

            title_sim = text_similarity(p1.get("title", ""), p2.get("title", ""))
            h1_sim = text_similarity(p1.get("h1", ""), p2.get("h1", ""))
            kw1 = set(extract_keywords(p1.get("text", "")))
            kw2 = set(extract_keywords(p2.get("text", "")))
            kw_overlap = len(kw1 & kw2) / max(len(kw1 | kw2), 1)

            if title_sim >= CANNIBALIZATION_THRESHOLD or h1_sim >= CANNIBALIZATION_THRESHOLD or kw_overlap >= 0.6:
                issues.append({
                    "urls": [p1["url"], p2["url"]],
                    "type": "cannibalization",
                    "title_similarity": round(title_sim, 3),
                    "h1_similarity": round(h1_sim, 3),
                    "keyword_overlap": round(kw_overlap, 3),
                })
    return issues


def detect_doorway_and_duplicates(pages: List[Dict[str, Any]]) -> Tuple[List[Dict], List[Dict]]:
    """Detect doorway pages (near-duplicates with thin content) and exact/near duplicates."""
    duplicates = []
    doorways = []
    n = len(pages)

    for i in range(n):
        for j in range(i + 1, n):
            p1, p2 = pages[i], pages[j]
            if "error" in p1 or "error" in p2:
                continue

            text_sim = text_similarity(p1.get("text", ""), p2.get("text", ""))
            if text_sim >= SIMILARITY_THRESHOLD:
                entry = {
                    "urls": [p1["url"], p2["url"]],
                    "text_similarity": round(text_sim, 3),
                }
                # Doorway: near-duplicate + thin
                avg_wc = (p1.get("word_count", 0) + p2.get("word_count", 0)) / 2
                if avg_wc < THIN_WORD_COUNT * 1.5:
                    entry["avg_word_count"] = round(avg_wc, 1)
                    doorways.append({**entry, "type": "doorway_page"})
                else:
                    duplicates.append({**entry, "type": "duplicate_content"})

    return duplicates, doorways


def analyze(pages: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Run all programmatic SEO checks."""
    return {
        "total_pages": len(pages),
        "successful_pages": len([p for p in pages if "error" not in p]),
        "failed_pages": len([p for p in pages if "error" in p]),
        "thin_content": detect_thin_content(pages),
        "cannibalization": detect_cannibalization(pages),
        "duplicate_content": detect_doorway_and_duplicates(pages)[0],
        "doorway_pages": detect_doorway_and_duplicates(pages)[1],
    }
