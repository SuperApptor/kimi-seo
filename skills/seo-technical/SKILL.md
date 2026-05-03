# Technical SEO Skill

## Purpose
Validate technical SEO foundations: crawlability, indexability, performance, and mobile readiness.

## When to use
- Site migration or redesign
- Core Web Vitals failures in Search Console
- Index coverage issues
- Mobile usability warnings

## Workflow
1. Call `seo_technical` with the URL
2. Check critical failures first (HTTPS, canonical, viewport)
3. If score < 80, investigate further:
   - robots.txt accessibility
   - XML sitemap presence
   - Redirect chains
   - Hreflang correctness
4. Recommend tools: PageSpeed Insights, Search Console, Screaming Frog

## Critical checks
| Check | Why it matters |
|-------|---------------|
| HTTPS | Security ranking signal + user trust |
| Canonical | Prevents duplicate content penalties |
| Viewport | Mobile-first indexing requirement |
| Robots meta | Controls indexing per page |
| Charset | Proper rendering & international SEO |

## Output format
Return a technical audit table:
- Pass/Fail per check
- Severity (Critical / Warning / OK)
- Fix instructions with code snippets where applicable
