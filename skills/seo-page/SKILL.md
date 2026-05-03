# SEO Page Analysis Skill

## Purpose
Deep single-page SEO analysis for content quality, keyword optimization, and E-E-A-T signals.

## When to use
- Optimizing a landing page for a target keyword
- Content refresh before republication
- Competitor page reverse-engineering
- Checking E-E-A-T for YMYL (Your Money Your Life) topics

## Workflow
1. Call `seo_page` with URL and optional `keyword`
2. Analyze:
   - Title & H1 keyword placement
   - Content depth (word count)
   - Heading structure (H2/H3 topical coverage)
   - Image optimization (alt text, file size hints)
   - Internal/external link ratio
3. Give concrete rewrite recommendations

## E-E-A-T checklist
- [ ] Author bio or byline visible
- [ ] Publication date and "last updated" date
- [ ] External citations to authoritative sources
- [ ] About/Contact page linked
- [ ] No excessive ads above the fold
- [ ] Clear main content vs. supplementary content

## Output format
Return a content optimization brief:
- Current state (score, word count, keyword usage)
- 3 highest-impact changes
- Suggested new H2/H3 outline
- Image optimization tasks
