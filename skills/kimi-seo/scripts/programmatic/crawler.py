#!/usr/bin/env python3
"""
Lightweight crawler for programmatic SEO analysis.
Fetches a list of URLs and extracts core on-page data.
"""

import json
import re
import urllib.request
import urllib.error
import urllib.parse
from html.parser import HTMLParser
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed


class SimpleHTMLExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.in_script = False
        self.in_style = False
        self.title = ""
        self.meta_description = ""
        self.h1s: List[str] = []
        self.h2s: List[str] = []
        self.text_parts: List[str] = []
        self.canonical = ""
        self.robots = ""
        self._current_tag = None

    def handle_starttag(self, tag, attrs):
        self._current_tag = tag
        attrs_dict = dict(attrs)
        lower_tag = tag.lower()

        if lower_tag == "title":
            self.in_title = True
        elif lower_tag in ("script", "noscript"):
            self.in_script = True
        elif lower_tag == "style":
            self.in_style = True
        elif lower_tag == "meta":
            name = attrs_dict.get("name", "").lower()
            prop = attrs_dict.get("property", "").lower()
            if name == "description":
                self.meta_description = attrs_dict.get("content", "")
            if name == "robots":
                self.robots = attrs_dict.get("content", "")
        elif lower_tag == "link":
            rel = attrs_dict.get("rel", "").lower()
            if rel == "canonical":
                self.canonical = attrs_dict.get("href", "")

    def handle_endtag(self, tag):
        lower_tag = tag.lower()
        if lower_tag == "title":
            self.in_title = False
        elif lower_tag in ("script", "noscript"):
            self.in_script = False
        elif lower_tag == "style":
            self.in_style = False
        self._current_tag = None

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        elif self.in_script or self.in_style:
            return
        elif self._current_tag in ("h1", "h2"):
            text = data.strip()
            if text:
                if self._current_tag == "h1":
                    self.h1s.append(text)
                else:
                    self.h2s.append(text)
        else:
            # Collect visible text (very rough)
            stripped = data.strip()
            if stripped:
                self.text_parts.append(stripped)

    def get_text(self) -> str:
        return " ".join(self.text_parts)


def fetch_url(url: str, timeout: int = 15, user_agent: str = "Kimi-SEO-Bot/1.0") -> Optional[Dict[str, Any]]:
    """Fetch a URL and extract basic SEO data."""
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": user_agent, "Accept": "text/html"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            content_type = resp.headers.get("Content-Type", "")
            if "text/html" not in content_type:
                return None
            html = resp.read().decode("utf-8", errors="replace")
            status = resp.getcode()
    except Exception as e:
        return {"url": url, "error": str(e)}

    extractor = SimpleHTMLExtractor()
    try:
        extractor.feed(html)
    except Exception:
        pass

    text = extractor.get_text()
    word_count = len(re.findall(r"\b\w+\b", text))

    return {
        "url": url,
        "status": status,
        "title": extractor.title.strip(),
        "meta_description": extractor.meta_description.strip(),
        "h1": " | ".join(extractor.h1s),
        "h1_count": len(extractor.h1s),
        "h2_count": len(extractor.h2s),
        "canonical": extractor.canonical,
        "robots": extractor.robots,
        "word_count": word_count,
        "text": text,
        "html_length": len(html),
    }


def crawl_urls(urls: List[str], max_workers: int = 5) -> List[Dict[str, Any]]:
    """Crawl multiple URLs in parallel."""
    results: List[Dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(fetch_url, url): url for url in urls}
        for future in as_completed(futures):
            res = future.result()
            if res:
                results.append(res)
    return results
