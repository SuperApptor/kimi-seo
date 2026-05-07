"""
Kimi SEO Toolkit — Google APIs Module

Provides access to Google SEO data:
- pagespeed: PageSpeed Insights v5 + CrUX field data (API key only)
- crux: Chrome UX Report (API key only)
- search_console: Search Console Analytics + URL Inspection (OAuth/SA)
- ga4: Google Analytics 4 Data API (OAuth/SA)
- indexing: URL Indexing API (OAuth/SA)
- auth: Authentication helpers
"""

from .pagespeed import run_pagespeed, extract_vitals, format_report
from .crux import query_record, query_history, format_record, format_history

__all__ = [
    "run_pagespeed",
    "extract_vitals",
    "format_report",
    "query_record",
    "query_history",
    "format_record",
    "format_history",
]
