#!/usr/bin/env python3
"""
Simple robots.txt parser
"""

import urllib.request
import urllib.parse
import re
from typing import List, Tuple


class RobotsParser:
    def __init__(self, base_url: str, user_agent: str = "*"):
        self.base_url = base_url.rstrip("/")
        self.user_agent = user_agent
        self.disallows: List[str] = []
        self.sitemaps: List[str] = []
        self.crawl_delay: int = 0
        self._parse()

    def _fetch(self) -> str:
        robots_url = f"{self.base_url}/robots.txt"
        try:
            req = urllib.request.Request(robots_url, headers={"User-Agent": "Kimi-SEO-Bot/1.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception:
            return ""

    def _parse(self):
        content = self._fetch()
        applicable = False
        for line in content.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if ":" not in line:
                continue
            key, val = line.split(":", 1)
            key = key.strip().lower()
            val = val.strip()

            if key == "user-agent":
                applicable = (val == "*" or self.user_agent.lower() in val.lower())
            elif applicable:
                if key == "disallow":
                    self.disallows.append(val)
                elif key == "allow":
                    # Simple allow logic not fully implemented; skip for now
                    pass
                elif key == "crawl-delay":
                    try:
                        self.crawl_delay = int(val)
                    except ValueError:
                        pass
                elif key == "sitemap":
                    self.sitemaps.append(val)

    def can_fetch(self, path: str) -> bool:
        for dis in self.disallows:
            if path.startswith(dis):
                return False
        return True
