# SEO Drift Monitor Skill

## Purpose
Track SEO changes over time by saving baselines and comparing future audits against them.

## When to use
- After a site migration
- During A/B testing of meta changes
- Monthly SEO health tracking
- Before/after content updates

## Workflow
1. **Baseline**: Call `seo_drift` with `action: baseline` to capture current state
2. **Compare**: After changes, call with `action: compare` to see what changed
3. **History**: Call with `action: history` to see all saved snapshots

## Tracked fields
| Field | Significance |
|-------|-------------|
| Title | CTR + ranking signal |
| Description | CTR signal |
| Canonical | Duplicate content risk |
| Word count | Content depth signal |
| SEO score | Overall health trend |
| H1/H2/H3 | Structural changes |
| Schema types | Rich results eligibility |

## Output format
Return a drift report:
- Baseline date vs. current date
- List of changes (field, old → new, delta)
- Regression warnings (score dropped, content removed)
- Improvement highlights
- Recommended actions if drift is negative
