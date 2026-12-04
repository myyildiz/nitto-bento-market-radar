NITTO BENTO RADAR - PREPARED UPDATE

Replace scan.py and .github/workflows/radar.yml, and upload customer_sites_scan.py.
Keep current index.html, data.json, competitors.json, and Nitto100th.png unchanged.

Optional: In GitHub Settings > Secrets and variables > Actions, create CUSTOMER_SITES_JSON with JSON array of {name,url,sector} objects. Never put the list in the public repository. Verify all official URLs and get internal security approval first. Without the secret, customer-site scanning skips. The workflow still searches sector and competitor news.

WARNING: Public article titles/URLs may reveal the monitored company set indirectly. Official pages may block automated access. This is a best-effort extractor, not a guarantee of all news or 3-4 sentences per item. Missing publication dates are N/A. No OpenAI service.

GitHub Pages is public. After committing, run Actions > Nitto Bento Market Radar Scan > Run workflow, check the logs, and refresh the site. No deployment has been made from this environment.
