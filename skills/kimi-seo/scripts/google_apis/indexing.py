#!/usr/bin/env python3
"""
Google Indexing API wrapper
https://developers.google.com/search/apis/indexing-api/v3

Use this to notify Google about new, updated, or deleted URLs.
Requires Indexing API access (Service Account recommended).
Scope: https://www.googleapis.com/auth/indexing
"""

import json
import urllib.request
import urllib.parse
import urllib.error
import sys
from typing import Optional, Dict, Any

BASE_URL = "https://indexing.googleapis.com/v3/urlNotifications:publish"

# Optional: use google-auth if available
try:
    from .auth import get_access_token
except ImportError:
    try:
        from auth import get_access_token
    except ImportError:
        get_access_token = None


def submit_url(
    url: str,
    access_token: str,
    notification_type: str = "URL_UPDATED",
) -> Dict[str, Any]:
    """
    Submit a URL to the Indexing API.

    Args:
        url: The URL to notify Google about
        access_token: Valid OAuth access token
        notification_type: 'URL_UPDATED' or 'URL_DELETED'
    """
    payload = {
        "url": url,
        "type": notification_type,
    }
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BASE_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        raise RuntimeError(f"Indexing API error {e.code}: {body}")


def get_metadata(url: str, access_token: str) -> Dict[str, Any]:
    """Get notification metadata for a URL."""
    encoded = urllib.parse.quote(url, safe="")
    endpoint = f"https://indexing.googleapis.com/v3/urlNotifications/metadata?url={encoded}"
    req = urllib.request.Request(
        endpoint,
        headers={"Authorization": f"Bearer {access_token}"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        raise RuntimeError(f"Indexing API error {e.code}: {body}")


def main():
    if len(sys.argv) < 3:
        print("Usage: python indexing.py <command> <url> [URL_UPDATED|URL_DELETED]")
        print("Commands: submit, metadata")
        sys.exit(1)

    cmd = sys.argv[1]
    url = sys.argv[2]
    ntype = sys.argv[3] if len(sys.argv) > 3 else "URL_UPDATED"

    if not get_access_token:
        print("ERROR: auth module not available.")
        sys.exit(1)

    token = get_access_token()

    if cmd == "submit":
        result = submit_url(url, token, notification_type=ntype)
        print(json.dumps(result, indent=2))
    elif cmd == "metadata":
        result = get_metadata(url, token)
        print(json.dumps(result, indent=2))
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()
