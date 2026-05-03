# GEO / AI Search Optimization Skill

## Purpose
Optimize pages for AI-powered search engines (Google AI Overviews, ChatGPT web search, Perplexity).

## When to use
- Ranking in Google AI Overviews
- Getting cited by ChatGPT / Perplexity
- Featured snippet optimization
- FAQ / definition content

## Workflow
1. Call `seo_geo` with the target URL
2. Review the 7 GEO checks
3. Fix low-scoring items
4. Re-run to validate improvements

## GEO checklist
| Signal | Why AI uses it |
|--------|---------------|
| Direct answer in intro | AI pulls the first 1-2 sentences as citation |
| Definitions | AI quotes definitions for "What is X" queries |
| Structured lists | AI summarizes lists as bullet answers |
| FAQ schema | AI pulls Q&A pairs directly |
| HowTo schema | AI extracts step-by-step instructions |
| Data tables | AI compares products/features from tables |
| Question headings | AI matches H2s to user questions |

## Writing tips for AI citations
- Start with a clear, standalone answer (40-300 chars)
- Define key terms in the first paragraph
- Use "X is..." or "X refers to..." sentence structure
- Add a TL;DR box at the top of long articles
- Use numbered steps for procedural content

## Output format
Return a GEO optimization brief:
- GEO score (0-100)
- Pass/fail per signal
- Rewrite suggestions for intro + headings
- Schema additions needed
