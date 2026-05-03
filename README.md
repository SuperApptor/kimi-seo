# Kimi-SEO

MVP SEO plugin for **Kimi CLI**. Adapted from the Claude-SEO ecosystem.

## Features

| Tool | Description |
|------|-------------|
| `seo_audit` | Quick SEO audit (score, issues, checklist) |
| `seo_page` | Deep page analysis + keyword placement |
| `seo_technical` | Technical SEO validation (HTTPS, canonical, mobile, etc.) |
| `seo_schema` | Schema.org JSON-LD detection & recommendations |
| `seo_local` | Local SEO checklist (NAP, LocalBusiness schema) |
| `seo_backlinks` | Link profile analysis + free-source recommendations |
| `seo_cluster` | Semantic topic clustering from page structure |
| `seo_competitor` | Side-by-side competitor comparison |
| `seo_geo` | AI-search optimization (GEO / AI Overviews) |
| `seo_drift` | Baseline, compare & track SEO changes over time |

## Installation

```bash
node install.mjs
```

Then restart Kimi CLI.

## Usage

In Kimi CLI, ask:

```
Run an SEO audit on https://example.com
```

```
Analyze the schema markup on https://example.com/product
```

```
Do a technical SEO check on https://example.com
```

## Architecture

```
kimi-seo/
├── plugin/
│   ├── plugin.json              # Tool definitions for Kimi
│   └── scripts/
│       └── seo-orchestrator.mjs # Fetches pages & returns JSON analysis
├── skills/
│   ├── seo-audit/SKILL.md
│   ├── seo-page/SKILL.md
│   ├── seo-technical/SKILL.md
│   ├── seo-schema/SKILL.md
│   └── seo-local/SKILL.md
└── install.mjs
```

## Roadmap

- [ ] Competitor analysis (`seo_competitor`)
- [ ] Backlink profile check (`seo_backlinks`)
- [ ] Semantic clustering (`seo_cluster`)
- [ ] GEO / AI-Overviews optimization (`seo_geo`)
- [ ] PDF report generation
- [ ] DataForSEO / Firecrawl extensions

## License

MIT
