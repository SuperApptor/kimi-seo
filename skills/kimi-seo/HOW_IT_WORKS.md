# Comment fonctionne le skill `kimi-seo`

Ce document explique l'architecture, les outils et les workflows du skill `kimi-seo`.

---

## 1. Vue d'ensemble

Le skill `kimi-seo` est un **méta-skill** qui regroupe :
- **Les outils natifs Kimi SEO** (zero setup, instantanés)
- **Des scripts Python complémentaires** (pour les besoins avancés)

Il est installé dans :
```
~/.config/agents/skills/kimi-seo/
```

---

## 2. Les outils natifs (recommandés en premier)

Ces outils sont intégrés directement dans Kimi. Aucune installation requise.

| Outil | Ce qu'il fait | Note globale ? | PDF ? |
|-------|---------------|----------------|-------|
| `seo_audit(url)` | Audit technique complet (title, meta, headings, images, liens, schema, etc.) | ✅ **Oui, score /100** | ❌ |
| `seo_pagespeed(url, strategy="mobile\|desktop")` | Core Web Vitals + Lighthouse (perf, accessibilité, best practices, SEO) | ✅ **Oui, scores /100** | ❌ |
| `seo_report(url, type="full\|audit\|technical\|page\|schema\|local\|geo")` | Rapport complet professionnel | ✅ Inclus | ✅ **Oui, génère un PDF** |
| `seo_page(url)` | Analyse approfondie d'une page (E-E-A-T, contenu, structure) | ✅ Score qualité | ❌ |
| `seo_technical(url)` | Checklist technique (robots, canonical, hreflang, sitemap, etc.) | ✅ Pass/Fail | ❌ |
| `seo_schema(url)` | Détection et validation des JSON-LD Schema.org | ✅ Compteur | ❌ |
| `seo_content(url)` | Analyse qualité du contenu (lisibilité, E-E-A-T, mots-clés) | ✅ Score | ❌ |
| `seo_images(url)` | Audit des images (alt text, formats modernes, lazy loading) | ✅ Stats | ❌ |
| `seo_backlinks(url)` | Analyse du profil de liens + recommandations | ❌ | ❌ |
| `seo_local(url)` | SEO local (NAP, GBP, schema local) | ✅ Checklist | ❌ |
| `seo_geo(url)` | Optimisation pour les moteurs IA (GEO) | ✅ Score | ❌ |
| `seo_cluster(url)` | Clustering sémantique des topics | ❌ | ❌ |
| `seo_competitor(url, competitor_url)` | Comparaison côte à côte | ❌ | ❌ |
| `seo_ecommerce(url)` | SEO e-commerce (produits, offres, ratings) | ✅ Checklist | ❌ |
| `seo_hreflang(url)` | Audit des balises hreflang | ✅ Compteur | ❌ |
| `seo_sitemap(url)` | Analyse du sitemap XML | ✅ Stats | ❌ |
| `seo_robots(url)` | Audit du robots.txt | ✅ Checklist | ❌ |
| `seo_social(url)` | Open Graph, Twitter Cards | ✅ Checklist | ❌ |
| `seo_security(url)` | Headers de sécurité (HTTPS, HSTS, CSP, etc.) | ✅ Checklist | ❌ |
| `seo_drift(action="baseline\|compare\|history", url)` | Suivi des changements SEO dans le temps | ❌ | ❌ |
| `seo_plan(url)` | Plan d'action stratégique SEO | ❌ | ❌ |
| `seo_csv(url, type="full")` | Export CSV des métriques | ❌ | ❌ (CSV) |

### Exemples rapides

```bash
# Audit avec score global
seo_audit https://example.com
# → Retourne : SEO Score: 50/100 | Issues: 5 | OK: 2

# PageSpeed Insights (Lighthouse scores)
seo_pagespeed https://example.com mobile
# → Retourne : Performance 85, Accessibility 90, Best Practices 95, SEO 88

# Rapport PDF complet
seo_report https://example.com type="full"
# → Génère un fichier PDF téléchargeable
```

---

## 3. Les scripts Python étendus

Quand les outils natifs ne suffisent pas (besoin de données Google APIs, analyse à grande échelle, personas, crawling complet), utilise les scripts dans `scripts/`.

### Prérequis
- Python 3.10+
- `google-auth` uniquement pour les flux OAuth (optionnel)

### Modules disponibles

| Module | Chemin | Usage |
|--------|--------|-------|
| **Google APIs** | `scripts/google_apis/` | PageSpeed, CrUX, Search Console, GA4, Indexing API |
| **Programmatic SEO** | `scripts/programmatic/` | Détection de thin content, cannibalisation, duplicate content à l'échelle |
| **SXO** | `scripts/sxo/` | Personas, user stories, recommandations par type de page |
| **Crawler** | `scripts/crawler/` | Spider BFS complet avec respect robots.txt, export CSV/JSON |
| **SERP** | `scripts/serp/` | Résultats de recherche live (DuckDuckGo ou Bing API) |

### Exemples

```bash
# Depuis le dossier du skill
cd ~/.config/agents/skills/kimi-seo

# Google APIs
python scripts/google_apis/pagespeed.py https://example.com YOUR_API_KEY mobile

# Programmatic SEO (depuis un sitemap)
python scripts/programmatic/cli.py sitemap https://example.com/sitemap.xml

# Crawling complet
python scripts/crawler/cli.py https://example.com --max-pages 300 --max-depth 4

# Recherche live
python scripts/serp/cli.py search "meilleur outil SEO"
```

---

## 4. Architecture décisionnelle

```
Besoin SEO ?
    │
    ├─→ Audit rapide avec score → seo_audit(url)
    │
    ├─→ Rapport client PDF → seo_report(url)
    │
    ├─→ Performance / Core Web Vitals → seo_pagespeed(url)
    │
    ├─→ Données Google historiques (GSC, GA4, CrUX)
    │   └─→ scripts/google_apis/
    │
    ├─→ Site avec 100+ pages à auditer
    │   └─→ scripts/programmatic/cli.py sitemap ...
    │
    ├─→ Besoin de personas / user stories
    │   └─→ scripts/sxo/cli.py sitemap ...
    │
    ├─→ Découverte d'URLs inconnues
    │   └─→ scripts/crawler/cli.py ...
    │
    └─→ Recherche de mots-clés live
        └─→ scripts/serp/cli.py keywords ...
```

---

## 5. Interprétation des scores

### `seo_audit` — Score /100
- Basé sur une checklist technique (title, meta, canonical, schema, headings, images, liens)
- **50/100** = il y a des problèmes critiques à résoudre
- Chaque élément manquant ou incorrect fait baisser le score

### `seo_pagespeed` — Scores Lighthouse /100
- **Performance** : vitesse de chargement
- **Accessibility** : accessibilité (contraste, ARIA, etc.)
- **Best Practices** : bonnes pratiques web
- **SEO** : optimisation pour les moteurs

### `seo_report` — Rapport PDF
- Agrège plusieurs audits en un document professionnel
- Disponible en plusieurs focuses : `full`, `audit`, `technical`, `page`, `schema`, `local`, `geo`

---

## 6. Mise à jour depuis GitHub

Le skill est versionné sur GitHub :
```bash
cd ~/.config/agents/skills/kimi-seo
git pull origin main
```

Ou réinstallation complète :
```bash
rm -rf ~/.config/agents/skills/kimi-seo
git clone https://github.com/SuperApptor/kimi-seo.git ~/.config/agents/skills/kimi-seo
```

---

## 7. Structure du dépôt GitHub

```
SuperApptor/kimi-seo
├── install.mjs                  # Installeur du plugin Kimi
├── plugin/                      # Plugin Kimi (orchestration native)
│   ├── plugin.json
│   └── scripts/
└── skills/                      # Skills individuels
    ├── seo-audit/
    ├── seo-backlinks/
    ├── seo-cluster/
    ├── seo-competitor/
    ├── seo-drift/
    ├── seo-geo/
    ├── seo-local/
    ├── seo-page/
    ├── seo-schema/
    ├── seo-technical/
    └── kimi-seo/               ← CE SKILL (meta + scripts Python)
        ├── SKILL.md
        ├── README.md
        ├── HOW_IT_WORKS.md     ← Ce fichier
        ├── references/
        └── scripts/
```

---

## 8. FAQ rapide

**Q : Le skill donne-t-il une note globale ?**
R : Oui, via `seo_audit` (score /100) et `seo_pagespeed` (scores Lighthouse /100). Les autres outils donnent des checklists ou des métriques spécifiques.

**Q : Peut-on générer un PDF ?**
R : Oui, avec `seo_report(url)` qui produit un rapport PDF professionnel.

**Q : Quelle est la différence entre `seo_audit` et `seo_report` ?**
R : `seo_audit` retourne les données brutes + score dans la conversation. `seo_report` génère un fichier PDF téléchargeable.

**Q : Les scripts Python remplacent-ils les outils natifs ?**
R : Non. Ils les complètent pour les cas non couverts nativement (Google APIs, crawling complet, analyse de milliers de pages, SERP live).

**Q : Est-ce que ça fonctionne offline ?**
R : Les outils natifs nécessitent une connexion Internet. Les scripts Python utilisent `urllib` et nécessitent aussi une connexion pour crawler/analyser des sites.
