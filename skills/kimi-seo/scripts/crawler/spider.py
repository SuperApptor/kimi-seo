#!/usr/bin/env python3
"""
Full-site spider (BFS) with robots.txt respect.
"""

import re
import urllib.request
import urllib.parse
import urllib.error
import time
from html.parser import HTMLParser
from collections import deque
from typing import Set, Dict, Any, List, Optional
from robots import RobotsParser


class LinkExtractor(HTMLParser):
    def __init__(self, base_url: str):
        super().__init__()
        self.base_url = base_url
        self.base_parsed = urllib.parse.urlparse(base_url)
        self.links: Set[str] = set()

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "a":
            return
        attrs_dict = dict(attrs)
        href = attrs_dict.get("href", "")
        if not href:
            return
        absolute = urllib.parse.urljoin(self.base_url, href)
        parsed = urllib.parse.urlparse(absolute)
        # Only same origin
        if parsed.netloc == self.base_parsed.netloc:
            # Normalize
            clean = parsed._replace(fragment="").geturl()
            # Skip non-http(s)
            if parsed.scheme in ("http", "https"):
                self.links.add(clean)


def fetch_head(url: str, timeout: int = 10, user_agent: str = "Kimi-SEO-Bot/1.0") -> Dict[str, Any]:
    """Fetch headers and optionally body for HTML pages."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": user_agent})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.getcode()
            content_type = resp.headers.get("Content-Type", "")
            final_url = resp.geturl()
            if "text/html" in content_type:
                body = resp.read().decode("utf-8", errors="replace")
                return {
                    "url": url,
                    "final_url": final_url,
                    "status": status,
                    "content_type": content_type,
                    "body": body,
                    "error": None,
                }
            else:
                return {
                    "url": url,
                    "final_url": final_url,
                    "status": status,
                    "content_type": content_type,
                    "body": None,
                    "error": None,
                }
    except Exception as e:
        return {
            "url": url,
            "final_url": url,
            "status": None,
            "content_type": None,
            "body": None,
            "error": str(e),
        }


def extract_title(html: str) -> str:
    m = re.search(r"<title[^>]*>([^<]+)</title>", html, re.I)
    return m.group(1).strip() if m else ""


def crawl(
    start_url: str,
    max_pages: int = 200,
    max_depth: int = 5,
    delay: float = 0.2,
    respect_robots: bool = True,
    user_agent: str = "Kimi-SEO-Bot/1.0",
) -> List[Dict[str, Any]]:
    """
    BFS crawl of a website.

    Args:
        start_url: Entry point
        max_pages: Stop after N pages
        max_depth: Max link depth from start
        delay: Seconds between requests
        respect_robots: Check robots.txt
        user_agent: User-Agent string
    """
    parsed_start = urllib.parse.urlparse(start_url)
    base = f"{parsed_start.scheme}://{parsed_start.netloc}"

    robots = RobotsParser(base, user_agent) if respect_robots else None

    visited: Set[str] = set()
    results: List[Dict[str, Any]] = []
    queue: deque = deque([(start_url, 0)])

    while queue and len(visited) < max_pages:
        url, depth = queue.popleft()
        if url in visited:
            continue
        if depth > max_depth:
            continue

        parsed = urllib.parse.urlparse(url)
        path = parsed.path or "/"

        if robots and not robots.can_fetch(path):
            continue

        visited.add(url)
        res = fetch_head(url, user_agent=user_agent)

        if res["body"]:
            res["title"] = extract_title(res["body"])
            extractor = LinkExtractor(url)
            try:
                extractor.feed(res["body"])
                for link in extractor.links:
                    if link not in visited:
                        queue.append((link, depth + 1))
            except Exception:
                pass
        else:
            res["title"] = ""

        results.append(res)
        time.sleep(delay)

    return results
