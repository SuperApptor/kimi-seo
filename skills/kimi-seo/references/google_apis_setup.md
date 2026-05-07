# Google APIs Setup Guide

## PageSpeed Insights & CrUX (API Key only)

1. Go to https://console.cloud.google.com/
2. Create a project or select existing
3. Enable APIs:
   - PageSpeed Insights API
   - Chrome UX Report API
4. Go to **Credentials** → **Create credentials** → **API key**
5. Set environment variable:
   ```powershell
   $env:GOOGLE_API_KEY = "your_api_key"
   ```

## Search Console, GA4, Indexing API (OAuth / Service Account)

1. Enable APIs in Google Cloud Console:
   - Google Search Console API
   - Google Analytics Data API (GA4)
   - Indexing API
2. Go to **Credentials** → **Create credentials** → **Service account**
3. Create key → JSON → download the `.json` file
4. Set environment variable:
   ```powershell
   $env:GOOGLE_APPLICATION_CREDENTIALS = "C:\path\to\service_account.json"
   ```
5. For Search Console / GA4: share the property with the service account email
6. For Indexing API: add the service account as owner in Search Console

## Optional Python Dependencies

Only needed for OAuth/Service Account flows:

```powershell
pip install google-auth google-auth-oauthlib google-auth-httplib2
```

PageSpeed Insights and CrUX work without any pip install.
