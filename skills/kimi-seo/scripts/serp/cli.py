#!/usr/bin/env python3
"""
SERP CLI — Live search data without paid tools (mostly)
Usage:
  python cli.py search "seo tools" [--bing-key KEY]
  python cli.py keywords "seo tools"
"""

import sys
import json


def cmd_search(args: list):
    query = args[0]
    bing_key = None
    if "--bing-key" in args:
        idx = args.index("--bing-key")
        bing_key = args[idx + 1] if idx + 1 < len(args) else None

    if bing_key:
        from bing_search import search, format_results
        data = search(query, bing_key)
        print(format_results(data))
    else:
        from scraper import search
        results = search(query)
        for i, r in enumerate(results, 1):
            print(f"{i}. {r['title']}")
            print(f"   {r['url']}")
            print(f"   {r['snippet']}\n")


def cmd_keywords(args: list):
    query = args[0]
    from keywords import get_suggestions
    suggestions = get_suggestions(query)
    print(json.dumps(suggestions, indent=2, ensure_ascii=False))


def main():
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python cli.py search <query> [--bing-key KEY]")
        print("  python cli.py keywords <query>")
        sys.exit(1)

    cmd = sys.argv[1]
    args = sys.argv[2:]

    if cmd == "search":
        cmd_search(args)
    elif cmd == "keywords":
        cmd_keywords(args)
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()
