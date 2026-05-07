#!/usr/bin/env python3
"""
head_audit.py — Audit SEO fiable du <head> et structure de page.

Corrige les faux négatifs de seo_audit natif sur certaines pages WordPress/Yoast
en parsant correctement le HTML brut avec html.parser.

Usage:
    python head_audit.py <url>
"""

import sys
import json
import re
import ssl
from urllib.request import urlopen, Request
from urllib.parse import urljoin
from html.parser import HTMLParser


class HeadAuditParser(HTMLParser):
    """Parse le <head> et le <body> pour extraire les signaux SEO."""

    def __init__(self, base_url):
        super().__init__()
        self.base_url = base_url
        self.in_head = False
        self.in_body = False
        self.in_script_ld_json = False
        self.current_tag = None
        self.data = {
            "url": base_url,
            "title": None,
            "meta_description": None,
            "meta_robots": None,
            "canonical": None,
            "viewport": None,
            "charset": None,
            "lang": None,
            "hreflang": [],
            "og_tags": {},
            "twitter_tags": {},
            "schemas": [],
            "h1_count": 0,
            "h1_texts": [],
            "images": [],
            "links": [],
        }

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        self.current_tag = tag

        # Détection head/body
        if tag == "head":
            self.in_head = True
        elif tag == "body":
            self.in_head = False
            self.in_body = True
        elif tag == "html":
            self.data["lang"] = attrs_dict.get("lang")

        # Parsing <head>
        if self.in_head:
            if tag == "title":
                self.current_tag = "title"
            elif tag == "meta":
                name = attrs_dict.get("name", "").lower()
                prop = attrs_dict.get("property", "").lower()
                content = attrs_dict.get("content")
                charset = attrs_dict.get("charset")

                if charset:
                    self.data["charset"] = charset
                if name == "description" and content:
                    self.data["meta_description"] = content
                if name == "robots" and content:
                    self.data["meta_robots"] = content
                if name == "viewport" and content:
                    self.data["viewport"] = content
                if prop.startswith("og:") and content:
                    self.data["og_tags"][prop] = content
                if prop.startswith("twitter:") and content:
                    self.data["twitter_tags"][prop] = content

            elif tag == "link":
                rel = attrs_dict.get("rel", "").lower()
                href = attrs_dict.get("href")
                hreflang = attrs_dict.get("hreflang")
                if rel == "canonical" and href:
                    self.data["canonical"] = urljoin(self.base_url, href)
                if rel == "alternate" and hreflang and href:
                    self.data["hreflang"].append({"lang": hreflang, "href": urljoin(self.base_url, href)})

            elif tag == "script":
                type_attr = attrs_dict.get("type", "")
                if type_attr == "application/ld+json":
                    self.in_script_ld_json = True

        # Parsing <body> — structure
        if self.in_body:
            if tag == "h1":
                self.current_tag = "h1"
            elif tag == "img":
                src = attrs_dict.get("src", "")
                alt = attrs_dict.get("alt", "")
                self.data["images"].append({
                    "src": urljoin(self.base_url, src) if src else "",
                    "alt": alt,
                    "missing_alt": not bool(alt),
                })
            elif tag == "a":
                href = attrs_dict.get("href", "")
                if href.startswith("http"):
                    is_external = not href.startswith(self.base_url)
                    self.data["links"].append({"href": href, "external": is_external})
                elif href and not href.startswith(("#", "javascript:", "mailto:", "tel:")):
                    self.data["links"].append({"href": urljoin(self.base_url, href), "external": False})

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
        elif tag == "script" and self.in_script_ld_json:
            self.in_script_ld_json = False
        self.current_tag = None

    def handle_data(self, data):
        if self.current_tag == "title" and self.in_head:
            self.data["title"] = data.strip()
        elif self.current_tag == "h1" and self.in_body:
            text = data.strip()
            if text:
                self.data["h1_count"] += 1
                self.data["h1_texts"].append(text)
        elif self.in_script_ld_json:
            text = data.strip()
            if text:
                try:
                    schema = json.loads(text)
                    self.data["schemas"].append(schema)
                except json.JSONDecodeError:
                    pass  # JSON-LD malformé, on ignore


def fetch_html(url, timeout=15):
    """Récupère le HTML brut avec un User-Agent réaliste."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    req = Request(url, headers=headers)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    with urlopen(req, timeout=timeout, context=ctx) as response:
        charset = response.headers.get_content_charset("utf-8")
        return response.read().decode(charset, errors="replace")


def compute_score(data):
    """Calcule un score SEO approximatif /100."""
    score = 0
    checks = []

    # Title (10 pts)
    if data["title"]:
        score += 10
        checks.append(("Title", True))
        if len(data["title"]) > 60:
            checks.append(("Title length <= 60", False))
        else:
            checks.append(("Title length <= 60", True))
            score += 2
    else:
        checks.append(("Title", False))
        checks.append(("Title length <= 60", False))

    # Meta description (10 pts)
    if data["meta_description"]:
        score += 10
        checks.append(("Meta description", True))
        if 50 <= len(data["meta_description"]) <= 160:
            score += 2
            checks.append(("Meta desc length OK", True))
        else:
            checks.append(("Meta desc length OK", False))
    else:
        checks.append(("Meta description", False))
        checks.append(("Meta desc length OK", False))

    # Canonical (10 pts)
    if data["canonical"]:
        score += 10
        checks.append(("Canonical", True))
    else:
        checks.append(("Canonical", False))

    # Viewport (10 pts)
    if data["viewport"]:
        score += 10
        checks.append(("Viewport", True))
    else:
        checks.append(("Viewport", False))

    # Charset (5 pts)
    if data["charset"]:
        score += 5
        checks.append(("Charset", True))
    else:
        checks.append(("Charset", False))

    # Lang (5 pts)
    if data["lang"]:
        score += 5
        checks.append(("HTML lang", True))
    else:
        checks.append(("HTML lang", False))

    # H1 (10 pts)
    if data["h1_count"] == 1:
        score += 10
        checks.append(("Single H1", True))
    elif data["h1_count"] > 1:
        checks.append(("Single H1", False))
        score += 3  # au moins il y en a
    else:
        checks.append(("Single H1", False))

    # Images alt (15 pts)
    total_images = len(data["images"])
    missing_alt = sum(1 for img in data["images"] if img["missing_alt"])
    if total_images == 0:
        score += 15
        checks.append(("Images alt", True))
    else:
        ratio = (total_images - missing_alt) / total_images
        score += int(15 * ratio)
        checks.append(("Images alt", ratio >= 0.8))

    # Schema (10 pts)
    if data["schemas"]:
        score += 10
        checks.append(("Schema.org JSON-LD", True))
    else:
        checks.append(("Schema.org JSON-LD", False))

    # Robots meta (5 pts) — bonus, moins critique
    if data["meta_robots"]:
        score += 5
        checks.append(("Meta robots", True))
    else:
        checks.append(("Meta robots", False))

    # Hreflang (5 pts) — bonus pour sites multilingues
    if data["hreflang"]:
        score += 5
        checks.append(("Hreflang", True))
    else:
        checks.append(("Hreflang", False))

    # Open Graph (5 pts) — bonus
    if data["og_tags"]:
        score += 5
        checks.append(("Open Graph", True))
    else:
        checks.append(("Open Graph", False))

    return score, checks


def print_report(data, score, checks):
    """Affiche le rapport final."""
    print(f"\n{'='*60}")
    print(f"  HEAD AUDIT — {data['url']}")
    print(f"{'='*60}\n")

    print(f"📊 SCORE SEO : {score}/100\n")

    print("🔍 Éléments <head> détectés :")
    print(f"   Title        : {data['title'] or '❌ MANQUANT'}")
    print(f"   Meta desc    : {(data['meta_description'][:60] + '...') if data['meta_description'] and len(data['meta_description']) > 60 else (data['meta_description'] or '❌ MANQUANT')}")
    print(f"   Canonical    : {data['canonical'] or '❌ MANQUANT'}")
    print(f"   Viewport     : {data['viewport'] or '❌ MANQUANT'}")
    print(f"   Charset      : {data['charset'] or '❌ MANQUANT'}")
    print(f"   HTML lang    : {data['lang'] or '❌ MANQUANT'}")
    print(f"   Meta robots  : {data['meta_robots'] or '❌ MANQUANT'}")
    print(f"   Open Graph   : {len(data['og_tags'])} tags")
    print(f"   Twitter Card : {len(data['twitter_tags'])} tags")
    print(f"   Hreflang     : {len(data['hreflang'])} tags")

    print(f"\n📐 Structure de page :")
    print(f"   H1 count     : {data['h1_count']}")
    for h1 in data["h1_texts"]:
        print(f"   → {h1[:80]}")

    total_img = len(data["images"])
    missing_alt = sum(1 for img in data["images"] if img["missing_alt"])
    print(f"\n🖼️  Images : {total_img} total, {missing_alt} sans alt ({missing_alt}/{total_img})")
    if missing_alt > 0:
        for img in data["images"]:
            if img["missing_alt"]:
                src = img["src"]
                print(f"   ⚠️  {src[:80]}{'...' if len(src) > 80 else ''}")

    print(f"\n🔗 Liens : {len(data['links'])} total")
    external = sum(1 for l in data["links"] if l["external"])
    print(f"   Externes : {external}")
    print(f"   Internes : {len(data['links']) - external}")

    print(f"\n📦 Schema.org JSON-LD : {len(data['schemas'])} trouvé(s)")
    for i, schema in enumerate(data["schemas"][:3], 1):
        schema_type = schema.get("@type", "Unknown")
        if schema_type == "Unknown" and "@graph" in schema:
            types = [g.get("@type", "Unknown") for g in schema["@graph"]]
            schema_type = ", ".join(types)
        print(f"   {i}. {schema_type}")
    if len(data["schemas"]) > 3:
        print(f"   ... et {len(data['schemas']) - 3} autres")

    print(f"\n{'='*60}")
    print("  CHECKLIST DÉTAILLÉE")
    print(f"{'='*60}")
    passed = sum(1 for _, ok in checks if ok)
    for check, ok in checks:
        status = "✅" if ok else "❌"
        print(f"   {status} {check}")
    print(f"\n   Total : {passed}/{len(checks)} checks passés")
    print(f"{'='*60}\n")


def main():
    if len(sys.argv) < 2:
        print("Usage: python head_audit.py <url>")
        sys.exit(1)

    url = sys.argv[1]
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    print(f"🔍 Récupération de {url} ...")
    try:
        html = fetch_html(url)
    except Exception as e:
        print(f"❌ Erreur de récupération : {e}")
        sys.exit(1)

    parser = HeadAuditParser(url)
    parser.feed(html)
    parser.close()

    score, checks = compute_score(parser.data)
    print_report(parser.data, score, checks)

    # Export JSON optionnel
    if "--json" in sys.argv:
        output = {
            "url": url,
            "score": score,
            "checks": checks,
            "data": parser.data,
        }
        with open("head_audit_result.json", "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        print("💾 Export JSON : head_audit_result.json\n")


if __name__ == "__main__":
    main()
