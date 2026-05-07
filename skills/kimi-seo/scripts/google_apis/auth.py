#!/usr/bin/env python3
"""
Google API Authentication Helper
Supports Service Account JSON and API Keys.

For OAuth2 user flows, use gcloud or the Google Cloud Console.
"""

import json
import os
import sys
from typing import Optional, Dict, Any

# Optional dependency: google-auth
# Install with: pip install google-auth google-auth-oauthlib google-auth-httplib2
try:
    from google.oauth2 import service_account
    from google.auth.transport.requests import Request
    _HAS_GOOGLE_AUTH = True
except ImportError:
    _HAS_GOOGLE_AUTH = False


def get_credentials(
    service_account_file: Optional[str] = None,
    scopes: Optional[list] = None,
) -> Any:
    """
    Load service account credentials.

    Args:
        service_account_file: Path to service_account.json
        scopes: OAuth scopes list
    Returns:
        google.auth.credentials.Credentials or None
    """
    if not _HAS_GOOGLE_AUTH:
        raise RuntimeError(
            "google-auth is required for OAuth/API access. "
            "Install: pip install google-auth google-auth-oauthlib google-auth-httplib2"
        )

    if not service_account_file:
        # Try env variable
        service_account_file = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")

    if not service_account_file or not os.path.exists(service_account_file):
        raise FileNotFoundError(
            "Service account JSON not found. Set GOOGLE_APPLICATION_CREDENTIALS env var "
            "or pass service_account_file."
        )

    if scopes is None:
        scopes = ["https://www.googleapis.com/auth/webmasters.readonly"]

    credentials = service_account.Credentials.from_service_account_file(
        service_account_file,
        scopes=scopes,
    )
    return credentials


def get_access_token(service_account_file: Optional[str] = None) -> str:
    """Get a valid access token string."""
    creds = get_credentials(service_account_file)
    if hasattr(creds, 'token') and creds.token:
        return creds.token
    # Refresh if needed
    creds.refresh(Request())
    return creds.token


def discover_api_key() -> Optional[str]:
    """Return API key from env var GOOGLE_API_KEY if set."""
    return os.environ.get("GOOGLE_API_KEY")


if __name__ == "__main__":
    if not _HAS_GOOGLE_AUTH:
        print("ERROR: google-auth not installed.")
        sys.exit(1)
    try:
        token = get_access_token()
        print(f"Access token acquired: {token[:20]}...")
    except Exception as e:
        print(f"Auth failed: {e}")
        sys.exit(1)
