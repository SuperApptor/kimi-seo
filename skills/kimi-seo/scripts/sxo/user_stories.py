#!/usr/bin/env python3
"""
SXO User Stories Generator
Maps page types to search-experience user stories.
"""

from typing import Dict, Any, List


USER_STORY_TEMPLATES = {
    "homepage": [
        "As an Explorer, I want to understand the brand in <3 seconds so I know I'm in the right place.",
        "As an Explorer, I want clear navigation so I can jump to the relevant section.",
        "As an Explorer, I want trust signals (reviews, logos) so I feel safe browsing.",
    ],
    "product": [
        "As a Buyer, I want to see price and availability immediately so I can decide.",
        "As a Buyer, I want detailed specs and images so I can evaluate quality.",
        "As a Buyer, I want reviews and ratings so I can trust the product.",
        "As a Buyer, I want a clear CTA and shipping info so I can complete the purchase.",
    ],
    "category": [
        "As a Browser, I want filters and sorting so I can narrow options quickly.",
        "As a Browser, I want to compare items side-by-side so I can choose the best.",
        "As a Browser, I want breadcrumbs so I know where I am and can go back.",
    ],
    "article": [
        "As a Learner, I want a table of contents so I can jump to the relevant section.",
        "As a Learner, I want scannable headings and lists so I can scan quickly.",
        "As a Learner, I want related articles so I can go deeper.",
        "As a Learner, I want author credentials so I trust the information.",
    ],
    "landing": [
        "As a Clicker, I want the offer to be crystal clear so I don't bounce.",
        "As a Clicker, I want minimal distractions so I focus on the CTA.",
        "As a Clicker, I want social proof so I trust the offer.",
    ],
    "contact": [
        "As a Seeker, I want multiple contact options so I choose my preferred channel.",
        "As a Seeker, I want a fast form with few fields so I don't abandon.",
        "As a Seeker, I want a physical address/map so I verify legitimacy.",
    ],
    "checkout": [
        "As a Closer, I want guest checkout so I don't have to create an account.",
        "As a Closer, I want a progress indicator so I know how many steps remain.",
        "As a Closer, I want multiple payment options so I can use my preferred method.",
        "As a Closer, I want transparent fees so there are no surprises.",
    ],
    "other": [
        "As a Visitor, I want clear page purpose so I don't get lost.",
        "As a Visitor, I want related links so I can continue my journey.",
    ],
}


def generate_user_stories(page_types: Dict[str, List[Dict[str, Any]]]) -> Dict[str, List[str]]:
    """Return user stories mapped to each page type present."""
    stories = {}
    for ptype in page_types:
        stories[ptype] = USER_STORY_TEMPLATES.get(ptype, USER_STORY_TEMPLATES["other"])
    return stories


def format_user_stories(stories: Dict[str, List[str]]) -> str:
    lines = []
    for ptype, story_list in stories.items():
        lines.append(f"## {ptype.upper()}")
        for s in story_list:
            lines.append(f"- {s}")
        lines.append("")
    return "\n".join(stories)
