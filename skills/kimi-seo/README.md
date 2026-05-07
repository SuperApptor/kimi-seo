# Kimi SEO Skill

Comprehensive SEO toolkit for **Kimi Code CLI**. Combines native Kimi SEO tools with complementary Python scripts for advanced workflows.

## What’s included

| Category | Capability |
|----------|------------|
| **Native Kimi SEO** | `seo_audit`, `seo_page`, `seo_technical`, `seo_schema`, `seo_pagespeed`, `seo_content`, `seo_images`, `seo_backlinks`, `seo_local`, `seo_geo`, `seo_cluster`, `seo_competitor`, `seo_ecommerce`, `seo_hreflang`, `seo_sitemap`, `seo_robots`, `seo_social`, `seo_security`, `seo_drift`, `seo_plan`, `seo_report`, `seo_csv` |
| **Google APIs** | PageSpeed Insights v5, CrUX (snapshot + history), Search Console, GA4, URL Indexing API |
| **Programmatic SEO** | Thin-content detection, cannibalization analysis, duplicate-content & doorway detection at scale |
| **SXO** | Page-type classification, user personas, user stories, actionable recommendations per archetype |
| **Crawler** | Full-site BFS spider with `robots.txt` respect, CSV/JSON export |
| **SERP** | Live keyword suggestions and search results via Bing API (free tier) or DuckDuckGo fallback |

## Installation

```bash
# User-level (recommended)
git clone https://github.com/SuperApptor/kimi-seo.git ~/.config/agents/skills/kimi-seo

# Or project-level
git clone https://github.com/SuperApptor/kimi-seo.git .agents/skills/kimi-seo
```

Restart Kimi Code CLI after installation.

## Quick usage

### Native tools (zero setup)
```
seo_audit https://example.com
seo_pagespeed https://example.com mobile
seo_schema https://example.com
```

### Extended scripts
```bash
# PageSpeed Insights + CrUX field data
python scripts/google_apis/pagespeed.py https://example.com YOUR_API_KEY mobile

# Programmatic SEO analysis from sitemap
python scripts/programmatic/cli.py sitemap https://example.com/sitemap_index.xml

# SXO — personas & recommendations
python scripts/sxo/cli.py sitemap https://example.com/sitemap_index.xml

# Full-site crawl
python scripts/crawler/cli.py https://example.com --max-pages 300 --max-depth 4

# Live SERP & keywords
python scripts/serp/cli.py search "best seo tools"
python scripts/serp/cli.py keywords "seo tools"
```

## Google APIs setup

See [`references/google_apis_setup.md`](references/google_apis_setup.md) for API key and Service Account configuration.

## Requirements

- Python 3.10+
- Optional: `google-auth` for OAuth / Service Account flows only

## License

MIT
