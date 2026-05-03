# SEO Clustering Skill

## Purpose
Build a semantic topic cluster architecture from page headings and content structure.

## When to use
- Planning a content hub / pillar page
- Reorganizing blog architecture
- Finding content gaps vs. competitors
- Building internal linking strategy

## Workflow
1. Call `seo_cluster` with URL and optional `seed_keyword`
2. Extract H2/H3 topics from the page
3. Group H3s under their parent H2 topics
4. Suggest URL slugs and internal links

## Cluster model
```
Pillar: /main-topic
├── Cluster 1: /main-topic/subtopic-a
│   └── Sub-cluster: /main-topic/subtopic-a/detail-1
├── Cluster 2: /main-topic/subtopic-b
└── Cluster 3: /main-topic/subtopic-c
```

## Internal linking rules
- Pillar links to every cluster page
- Every cluster page links back to pillar
- Related clusters link to each other (sibling links)
- Use descriptive anchor text (not "click here")

## Output format
Return a content architecture map:
- Pillar page concept
- Cluster pages (H2 topics)
- Sub-cluster pages (H3 topics)
- Suggested URL slugs
- Internal link graph (who links to whom)
