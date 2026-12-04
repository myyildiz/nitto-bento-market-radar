NITTO BENTO RADAR - APPLICATION QUALITY FIX

Files prepared: application_scan.py, application_filter.js, .github/workflows/radar.yml.

1. Upload application_scan.py and application_filter.js to the repository root.
2. In index.html, add <script src="application_filter.js"></script> BEFORE the existing inline <script> block.
3. In the existing index.html `render()` function, after `let rows=items.filter(...)` for news and BEFORE `rows.sort(...)`, add:
   if(active==='Application Follow-up') rows=rows.filter(window.radarApplicationRelevant);
   This hides IPO, stock-market and unrelated consumer reviews from the Application Follow-up page. It does not delete existing data.json history.
4. Replace .github/workflows/radar.yml with the version in this package. Preserve current scan.py and official_press_scan.py.
5. Set GitHub Actions secret CUSTOMER_SITES_JSON as an approved JSON array of {name,url,sector}, with sector Industrial or Hygiene. Example format:
   [{"name":"Example","url":"https://example.com/","sector":"Hygiene"}]
   DO NOT put real customer names or URLs in any public GitHub file. The example is not real customer data.
6. Commit, run Actions > Nitto Bento Market Radar Scan > Run workflow and inspect 'Scan application companies official websites'.

CRITICAL: The supplied company list has not been loaded into the secret by this package, so full customer coverage is NOT active until configured. Some websites cannot be crawled automatically, and article summaries may be unavailable. The public dashboard can reveal selected public company news; obtain Nitto IT/security approval before using sensitive company relationships in GitHub Actions secrets. This code has only been syntax-checked, not live-tested against all company websites. No OpenAI service is used.
