#!/usr/bin/env python3
"""
Programmatic SEO Report Formatter
"""

import json
from typing import Dict, Any, List


def generate_report(results: Dict[str, Any]) -> str:
    lines = []
    lines.append("=" * 60)
    lines.append("PROGRAMMATIC SEO ANALYSIS REPORT")
    lines.append("=" * 60)
    lines.append("")
    lines.append(f"Total pages analyzed: {results['total_pages']}")
    lines.append(f"Successful: {results['successful_pages']}")
    lines.append(f"Failed: {results['failed_pages']}")
    lines.append("")

    # Thin content
    thin = results.get("thin_content", [])
    lines.append(f"THIN CONTENT ({len(thin)} issues)")
    lines.append("-" * 40)
    if thin:
        for issue in thin:
            lines.append(f"URL: {issue['url']}")
            lines.append(f"  Reasons: {', '.join(issue['reasons'])}")
            lines.append(f"  Word count: {issue['word_count']}, Text ratio: {issue['text_ratio']}")
            lines.append("")
    else:
        lines.append("No thin content detected.")
    lines.append("")

    # Cannibalization
    canni = results.get("cannibalization", [])
    lines.append(f"CANNIBALIZATION ({len(canni)} pairs)")
    lines.append("-" * 40)
    if canni:
        for issue in canni:
            lines.append(f"URLs: {' vs '.join(issue['urls'])}")
            lines.append(f"  Title sim: {issue['title_similarity']}, H1 sim: {issue['h1_similarity']}, KW overlap: {issue['keyword_overlap']}")
            lines.append("")
    else:
        lines.append("No cannibalization detected.")
    lines.append("")

    # Duplicates
    dups = results.get("duplicate_content", [])
    lines.append(f"DUPLICATE CONTENT ({len(dups)} pairs)")
    lines.append("-" * 40)
    if dups:
        for issue in dups:
            lines.append(f"URLs: {' vs '.join(issue['urls'])}")
            lines.append(f"  Text similarity: {issue['text_similarity']}")
            lines.append("")
    else:
        lines.append("No duplicate content detected.")
    lines.append("")

    # Doorways
    doors = results.get("doorway_pages", [])
    lines.append(f"DOORWAY PAGES ({len(doors)} pairs)")
    lines.append("-" * 40)
    if doors:
        for issue in doors:
            lines.append(f"URLs: {' vs '.join(issue['urls'])}")
            lines.append(f"  Text similarity: {issue['text_similarity']}, Avg word count: {issue['avg_word_count']}")
            lines.append("")
    else:
        lines.append("No doorway pages detected.")
    lines.append("")

    lines.append("=" * 60)
    return "\n".join(lines)


def save_json(results: Dict[str, Any], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
