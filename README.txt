NITTO BENTO MARKET RADAR - OFFICIAL PRESS FIRST

ONE-TIME GITHUB CHANGE
1. Upload official_scan.py and official_sources.json to the repository root.
2. Replace .github/workflows/radar.yml with the version in this package using the GitHub file editor.
3. Keep your current index.html, scan.py, data.json, competitors.json, hygiene_competitors.json, Nitto100th.png and enrich.py unchanged.
4. Commit. Actions > Nitto Bento Market Radar Scan > Run workflow.
5. Inspect the job step "Scan official competitor news and press pages". Check the output line "New official press articles" and refresh the public site.

The workflow runs the existing RSS scanner and then checks official press/news pages for POLIFILM, Novacel, APLIX, tesa and Lohmann-koester. Add more verified press archive URLs to official_sources.json over time; the remaining competitors continue to be monitored by the existing RSS search. The script reads public article pages, extracts 2-4 sentences, and preserves source links and publication dates when detectable. It does not use OpenAI.

IMPORTANT: A successful workflow does not guarantee that every website can be crawled. Some sites block automated requests, use JavaScript rendering, or provide no reliable publication date. Results may require editorial verification. Historical search starts January 1, 2026; the press page must expose older links for them to be discovered. The POLIFILM 2026-09-15 example is within the revised window.
