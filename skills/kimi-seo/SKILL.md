---
name: kimi-seo
description: |
  Comprehensive SEO toolkit for Kimi Code CLI. Combines native Kimi SEO tools 
  (seo_audit, seo_page, seo_technical, seo_schema, seo_pagespeed, seo_content, 
  seo_images, seo_backlinks, seo_local, seo_geo, seo_cluster, seo_competitor, 
  seo_ecommerce, seo_hreflang, seo_sitemap, seo_robots, seo_social, seo_security, 
  seo_drift, seo_plan, seo_report, seo_csv) with complementary Python scripts 
  for Google APIs integration, programmatic SEO analysis, SXO/personas, full-site 
  crawling, and live SERP data. Use whenever the user needs SEO analysis, 
  optimization, audits, competitive research, or search strategy — especially 
  when native tools need to be extended with Google Search Console, GA4, 
  PageSpeed Insights historical data, CrUX, programmatic thin-content detection, 
  cannibalization analysis, user-persona mapping, or live keyword/SERP research.
---

# Kimi SEO Skill

## Philosophy

Use **native Kimi SEO tools first** (zero setup, instant results). Fall back to 
**bundled Python scripts** only when the user needs capabilities not covered 
natively (Google API data, programmatic scale, SXO personas, full-site crawling, 
live SERP without paid APIs).

## Native Tools Quick Reference

Run these directly — no installation required:

| Task | Native Tool |
|------|-------------|
| Full audit | `seo_audit(url)` |
| Single page deep dive | `seo_page(url)` |
| Technical SEO | `seo_technical(url)` |
| Schema/JSON-LD | `seo_schema(url)` |
| Core Web Vitals | `seo_pagespeed(url, strategy="mobile\|desktop")` |
| Content quality / E-E-A-T | `seo_content(url)` |
| Image optimization | `seo_images(url)` |
| Backlinks | `seo_backlinks(url)` |
| Local SEO | `seo_local(url)` |
| GEO / AI search | `seo_geo(url)` |
| Topic clustering | `seo_cluster(url)` |
| Competitor comparison | `seo_competitor(url, competitor_url)` |
| E-commerce SEO | `seo_ecommerce(url)` |
| Hreflang / i18n | `seo_hreflang(url)` |
| Sitemap analysis | `seo_sitemap(url)` |
| robots.txt | `seo_robots(url)` |
| Social meta | `seo_social(url)` |
| Security headers | `seo_security(url)` |
| Change monitoring | `seo_drift(action="baseline\|compare\|history", url)` |
| Strategic planning | `seo_plan(url)` |
| PDF report | `seo_report(url, type="full\|audit\|technical\|page\|schema\|local\|geo")` |
| CSV export | `seo_csv(url, type="full\|audit\|technical\|schema\|local\|geo\|sitemap\|content\|images\|security")` |

## Extended Workflows (Bundled Scripts)

When native tools are insufficient, use the scripts in `scripts/`.

### 1. Google APIs — PSI, CrUX, GSC, GA4, Indexing

**When to use**: Need historical CrUX data, GSC query analytics, GA4 organic 
traffic, or notify Google of new URLs via Indexing API.

**Prerequisites**: See `references/google_apis_setup.md` for API key / Service 
Account setup.

```bash
# PageSpeed Insights + CrUX field data
python scripts/google_apis/pagespeed.py <url> <api_key> <mobile|desktop>

# CrUX snapshot
python scripts/google_apis/crux.py <api_key> <url_or_origin>

# CrUX history
python scripts/google_apis/crux.py <api_key> <url_or_origin> --history

# Search Console — list properties
python scripts/google_apis/search_console.py sites

# Search Console — analytics (last 28 days)
python scripts/google_apis/search_console.py analytics <site_url> 28

# GA4 — traffic report
python scripts/google_apis/ga4.py <property_id> report 28

# GA4 — realtime
python scripts/google_apis/ga4.py <property_id> realtime

# Indexing — notify Google
python scripts/google_apis/indexing.py submit <url>
```

### 2. Programmatic SEO

**When to use**: Analyzing large page sets for thin content, cannibalization, 
doorway pages, or duplicate content at scale.

```bash
# From sitemap
python scripts/programmatic/cli.py sitemap <sitemap_url>

# From URL list file
python scripts/programmatic/cli.py file <urls.txt>

# Direct URLs
python scripts/programmatic/cli.py urls <url1> <url2> ...
```

Outputs:
- Human-readable report to stdout
- `programmatic_seo_report.json` with full machine-readable data

### 3. SXO — Search Experience Optimization

**When to use**: Need page-type classification, user personas, user stories, 
and actionable SXO fixes per archetype.

```bash
python scripts/sxo/cli.py sitemap <sitemap_url>
python scripts/sxo/cli.py file <urls.txt>
python scripts/sxo/cli.py urls <url1> <url2> ...
```

Outputs personas, user stories, and prioritized recommendations per page type 
(article, product, landing, homepage, etc.).

### 4. Full-Site Crawling

**When to use**: Need to discover all URLs on a site, export crawl data as 
CSV/JSON, or analyze internal link structure beyond what native tools expose.

```bash
python scripts/crawler/cli.py <start_url> --max-pages 300 --max-depth 4 --delay 0.2
```

Outputs:
- `crawl_results.json`
- `crawl_results.csv`

Supports `robots.txt` respect, depth limiting, and polite delays.

### 5. Live SERP & Keywords

**When to use**: Need real-time search results, competitor positioning, or 
keyword suggestions without a paid tool subscription.

```bash
# DuckDuckGo fallback (no API key)
python scripts/serp/cli.py search "your keyword"
python scripts/serp/cli.py keywords "your keyword"

# Bing Web Search API (free tier: 1000 queries/month)
python scripts/serp/cli.py search "your keyword" --bing-key <api_key>
```

## Workflow Decision Tree

1. **Audit rapide** → Native `seo_audit(url)`
2. **Besoin de données Google historiques** → `scripts/google_apis/`
3. **Site avec 100+ pages à auditer** → `scripts/programmatic/cli.py sitemap ...`
4. **Besoin de personas / user stories** → `scripts/sxo/cli.py sitemap ...`
5. **Découverte d'URLs inconnues** → `scripts/crawler/cli.py ...`
6. **Recherche de mots-clés live** → `scripts/serp/cli.py keywords ...`
7. **Rapport final client** → Native `seo_report(url)` or `seo_csv(url)`

## Notes

- All scripts use Python standard library only, except `google-auth` for OAuth 
  flows (see `references/google_apis_setup.md`).
- On Windows, run scripts with `python` (tested with Python 3.10+).
- Respect rate limits and robots.txt when crawling.
