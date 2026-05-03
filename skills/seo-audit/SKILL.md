# SEO Audit Skill

## Purpose
Run a comprehensive, high-level SEO audit on any website or URL.

## When to use
- At the start of an SEO engagement
- When a client reports ranking drops
- Before launching a new site
- During quarterly SEO reviews

## Workflow
1. Call `seo_audit` with the target URL
2. Review the returned score, issues, and OK items
3. For each critical issue, run a deeper analysis:
   - Missing schema → `seo_schema`
   - Technical red flags → `seo_technical`
   - Content gaps → `seo_page`
4. Produce a prioritized action plan (Quick Wins → Medium → Long-term)

## Interpretation guide
| Score | Status | Action |
|-------|--------|--------|
| 90-100 | Excellent | Monitor & maintain |
| 70-89 | Good | Fix minor issues |
| 50-69 | Needs work | Address critical issues first |
| 0-49 | Poor | Full technical SEO overhaul |

## Output format
Return findings as a structured markdown report with:
- Executive summary (score + top 3 issues)
- Critical issues table
- Quick wins checklist
- Recommended next tools to run
