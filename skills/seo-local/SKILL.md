# Local SEO Skill

## Purpose
Audit and optimize local search presence (Google Business Profile, citations, NAP consistency).

## When to use
- Local business onboarding
- Multi-location franchise audit
- Map pack ranking drops
- New location launch

## Workflow
1. Call `seo_local` with the business URL and optional `business_name`
2. Check LocalBusiness schema presence
3. Verify NAP (Name, Address, Phone) consistency:
   - On the website
   - On GBP (manual check recommended)
   - On top citation sites
4. Review review signals (volume, recency, responses)

## Local SEO checklist
- [ ] LocalBusiness or Organization schema with full address
- [ ] NAP exactly matching GBP
- [ ] Embedded Google Map
- [ ] Location page per physical address (if multi-location)
- [ ] Customer reviews schema (AggregateRating)
- [ ] Opening hours in schema and visible on page
- [ ] Service-area schema (if no physical storefront)

## Output format
Return a local SEO action plan:
- GBP optimization tasks
- Citation building priorities
- Schema additions needed
- Review generation strategy
