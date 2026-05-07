#!/usr/bin/env python3
"""
Programmatic SEO CLI
Usage:
  python cli.py urls url1 url2 url3 ...
  python cli.py sitemap https://example.com/sitemap.xml
  python cli.py file urls.txt
"""

import sys
import urllib.request
import xml.etree.ElementTree as ET
from crawler import crawl_urls
from analyzer import analyze
from report import generate_report, save_json


def fetch_sitemap_urls(sitemap_url: str) -> list:
    """Extract URLs from an XML sitemap."""
    try:
        req = urllib.request.Request(sitemap_url, headers={"User-Agent": "Kimi-SEO-Bot/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            xml = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"Failed to fetch sitemap: {e}")
        sys.exit(1)

    urls = []
    try:
        root = ET.fromstring(xml)
        # Handle sitemapindex or urlset
        for elem in root.iter():
            if elem.tag.endswith("loc"):
                urls.append(elem.text.strip())
    except ET.ParseError:
        # Fallback: regex extract
        import re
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

    print("Analyzing...")
    results = analyze(pages)

    print(generate_report(results))

    # Save JSON
    save_json(results, "programmatic_seo_report.json")
    print("\nFull JSON report saved to programmatic_seo_report.json")


if __name__ == "__main__":
    main()
