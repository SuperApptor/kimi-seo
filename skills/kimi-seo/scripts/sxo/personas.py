#!/usr/bin/env python3
"""
SXO Persona Generator
Infer user personas from page types and content signals.
"""

import re
from typing import Dict, Any, List


PERSONA_TEMPLATES = {
    "homepage": {
        "name": "The Explorer",
        "goal": "Understand what the site offers and find the right section quickly.",
        "frustrations": ["Confusing navigation", "Too many CTAs", "Slow load"],
        "needs": ["Clear value proposition", "Intuitive menu", "Trust signals"],
    },
    "product": {
        "name": "The Buyer",
        "goal": "Evaluate the product and make a purchase decision.",
        "frustrations": ["Missing specs", "Hidden pricing", "No reviews"],
        "needs": ["Detailed info", "Social proof", "Clear CTA", "Shipping info"],
    },
    "category": {
        "name": "The Browser",
        "goal": "Compare options and narrow down choices.",
        "frustrations": ["Poor filtering", "No sorting", "Broken pagination"],
        "needs": ["Faceted filters", "Sorting", "Quick view", "Stock status"],
    },
    "article": {
        "name": "The Learner",
        "goal": "Find in-depth information and answers.",
        "frustrations": ["Thin content", "No TOC", "Intrusive ads"],
        "needs": ["Scannable structure", "Related content", "Author credibility"],
    },
    "landing": {
        "name": "The Clicker",
        "goal": "Act on an offer (download, signup, buy).",
        "frustrations": ["Long forms", "Unclear offer", "Distractions"],
        "needs": ["Single CTA", "Benefit bullets", "Trust badges"],
    },
    "contact": {
        "name": "The Seeker",
        "goal": "Get in touch or verify legitimacy.",
        "frustrations": ["No phone", "Broken form", "Slow response"],
        "needs": ["Multiple channels", "Fast form", "Map/address"],
    },
    "checkout": {
        "name": "The Closer",
        "goal": "Complete the transaction quickly and securely.",
        "frustrations": ["Hidden fees", "Forced account", "Errors"],
        "needs": ["Guest checkout", "Progress indicator", "Multiple payment"],
    },
    "other": {
        "name": "The Visitor",
        "goal": "Find what they came for.",
        "frustrations": ["Irrelevant content", "Dead ends"],
        "needs": ["Clear hierarchy", "Internal search"],
    },
}


def generate_personas(page_types: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    """Generate SXO personas based on detected page types."""
    personas = []
    for ptype, pages in page_types.items():
        template = PERSONA_TEMPLATES.get(ptype, PERSONA_TEMPLATES["other"]).copy()
        template["page_type"] = ptype
        template["page_count"] = len(pages)
        # Extract sample URLs
        template["sample_urls"] = [p["url"] for p in pages[:3]]
        personas.append(template)
    return personas


def format_personas(personas: List[Dict[str, Any]]) -> str:
    lines = []
    for p in personas:
        lines.append(f"## {p['name']} ({p['page_type']})")
        lines.append(f"Pages: {p['page_count']}")
        lines.append(f"Goal: {p['goal']}")
        lines.append(f"Needs: {', '.join(p['needs'])}")
        lines.append(f"Frustrations: {', '.join(p['frustrations'])}")
        lines.append(f"Samples: {', '.join(p['sample_urls'])}")
        lines.append("")
    return "\n".join(lines)
