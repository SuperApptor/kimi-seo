#!/usr/bin/env python3
"""
SXO CLI
Usage:
  python cli.py urls <url1> <url2> ...
  python cli.py sitemap <sitemap_url>
  python cli.py file <path_to_txt>
"""

import sys
import os

# Allow importing programmatic crawler
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "programmatic"))
from crawler import crawl_urls

from page_type import classify_pages
from personas import generate_personas, format_personas
from user_stories import generate_user_stories, format_user_stories
from recommendations import generate_recommendations, format_recommendations


def fetch_sitemap_urls(sitemap_url: str) -> list:
    import urllib.request
    import re
    import xml.etree.ElementTree as ET
    try:
        req = urllib.request.Request(sitemap_url, headers={"User-Agent": "Kimi-SEO-Bot/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            xml = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"Failed to fetch sitemap: {e}")
        return []
    urls = []
    try:
        root = ET.fromstring(xml)
        for elem in root.iter():
            if elem.tag.endswith("loc"):
                urls.append(elem.text.strip())
    except ET.ParseError:
        urls = re.findall(r"<loc>([^<]+)</loc>", xml)
    return urls


def load_urls_from_file(path: str) -> list:
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]


def main():
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python cli.py urls <url1> <url2> ...")
        print("  python cli.py sitemap <sitemap_url>")
        print("  python cli.py file <path_to_txt>")
        sys.exit(1)

    mode = sys.argv[1]
    if mode == "urls":
        urls = sys.argv[2:]
    elif mode == "sitemap":
        urls = fetch_sitemap_urls(sys.argv[2])
        print(f"Found {len(urls)} URLs in sitemap.")
    elif mode == "file":
        urls = load_urls_from_file(sys.argv[2])
        print(f"Loaded {len(urls)} URLs from file.")
    else:
        print(f"Unknown mode: {mode}")
        sys.exit(1)

    if not urls:
        print("No URLs to analyze.")
        sys.exit(1)

    print(f"Crawling {len(urls)} pages...")
    pages = crawl_urls(urls, max_workers=5)
    print(f"Crawled {len(pages)} pages successfully.")

    print("Classifying page types...")
    page_types = classify_pages([p for p in pages if "error" not in p])
    for ptype, plist in page_types.items():
        print(f"  {ptype}: {len(plist)}")

    print("\n" + "=" * 60)
    print("PERSONAS")
    print("=" * 60)
    personas = generate_personas(page_types)
    print(format_personas(personas))

    print("=" * 60)
    print("USER STORIES")
    print("=" * 60)
    stories = generate_user_stories(page_types)
    print(format_user_stories(stories))

    print("=" * 60)
    print("SXO RECOMMENDATIONS")
    print("=" * 60)
    recs = generate_recommendations(page_types)
    print(format_recommendations(recs))


if __name__ == "__main__":
    main()
