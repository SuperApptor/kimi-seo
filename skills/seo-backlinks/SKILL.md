# SEO Backlinks Skill

## Purpose
Analyze on-page link profile and recommend backlink acquisition strategies using free sources.

## When to use
- Link building campaign start
- Competitor link gap analysis
- Recovering from a penalty
- New domain launch

## Workflow
1. Call `seo_backlinks` with the target URL
2. Review internal vs. external link ratio
3. Check unique referring domains
4. Use the provided free-source URLs to dig deeper:
   - Bing `linkfromdomain:` operator
   - Moz Domain Analysis (free tier)
   - Common Crawl index

## Free backlink sources
| Source | URL Pattern |
|--------|-------------|
| Bing | `https://www.bing.com/search?q=linkfromdomain%3A{domain}` |
| Moz | `https://moz.com/domain-analysis?subdomain={domain}` |
| Common Crawl | `https://index.commoncrawl.org/` (index API) |

## Recommendations checklist
- [ ] 3+ authoritative outbound links per page
- [ ] Internal link mesh (every page linked from 3+ others)
- [ ] Wikipedia / edu / gov citations where relevant
- [ ] Broken link reclamation opportunities
- [ ] Guest post / HARO / directory submissions

## Output format
Return a link profile brief:
- Link counts (total, external, internal, unique domains)
- Top 10 external destinations
- 3 link-building tactics prioritized by effort/impact
