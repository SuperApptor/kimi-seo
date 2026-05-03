# Schema Markup Skill

## Purpose
Detect, validate, and recommend Schema.org structured data (JSON-LD).

## When to use
- Rich results eligibility check
- Product page optimization (e-commerce)
- Article/FAQ/HowTo markup for AI Overviews
- LocalBusiness markup for map pack

## Workflow
1. Call `seo_schema` with the URL
2. Review found schema types
3. Compare against recommended types for the page category
4. Generate corrected or missing JSON-LD snippets

## Recommended schemas by page type
| Page type | Recommended schemas |
|-----------|---------------------|
| Homepage | WebSite, Organization |
| Article | Article, Author, BreadcrumbList |
| Product | Product, Offer, AggregateRating, FAQPage |
| Local business | LocalBusiness, OpeningHoursSpecification |
| FAQ | FAQPage (gov/health only since Aug 2023) |
| Event | Event, Offer, Place |

## Output format
Return:
- List of found schemas with validation status
- Missing schemas for the detected page type
- Ready-to-use JSON-LD code blocks for missing schemas
- Google Rich Results Test link hint
