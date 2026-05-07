#!/usr/bin/env python3
"""
Full-site crawler CLI
Usage:
  python cli.py https://example.com [--max-pages 200] [--max-depth 5] [--delay 0.2]
"""

import sys
import json
import csv
from spider import crawl


def main():
    if len(sys.argv) < 2:
        print("Usage: python cli.py <start_url> [--max-pages N] [--max-depth D] [--delay S] [--no-robots]")
        sys.exit(1)

    start_url = sys.argv[1]
    max_pages = 200
    max_depth = 5
    delay = 0.2
    respect_robots = True

    i = 2
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == "--max-pages" and i + 1 < len(sys.argv):
            max_pages = int(sys.argv[i + 1])
            i += 2
        elif arg == "--max-depth" and i + 1 < len(sys.argv):
            max_depth = int(sys.argv[i + 1])
            i += 2
        elif arg == "--delay" and i + 1 < len(sys.argv):
            delay = float(sys.argv[i + 1])
            i += 2
        elif arg == "--no-robots":
            respect_robots = False
            i += 1
        else:
            i += 1

    print(f"Crawling {start_url} (max {max_pages} pages, depth {max_depth}, delay {delay}s)...")
    results = crawl(
        start_url,
        max_pages=max_pages,
        max_depth=max_depth,
        delay=delay,
        respect_robots=respect_robots,
    )

    print(f"Crawled {len(results)} pages.")

    # Summary
    ok = sum(1 for r in results if r["status"] and r["status"] < 300)
    redirects = sum(1 for r in results if r["status"] and 300 <= r["status"] < 400)
    errors = sum(1 for r in results if r["status"] is None or r["status"] >= 400)
    print(f"OK: {ok}, Redirects: {redirects}, Errors: {errors}")

    # Save JSON
    json_path = "crawl_results.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"Saved JSON: {json_path}")

    # Save CSV
    csv_path = "crawl_results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["url", "final_url", "status", "title", "content_type", "error"])
        for r in results:
            writer.writerow([
                r["url"],
                r.get("final_url", ""),
                r.get("status", ""),
                r.get("title", ""),
                r.get("content_type", ""),
                r.get("error", ""),
            ])
    print(f"Saved CSV: {csv_path}")


if __name__ == "__main__":
    main()
