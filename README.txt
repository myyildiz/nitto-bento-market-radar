NITTO BENTO - ALL COMPETITOR PRESS MONITORING

ONE-TIME CHANGE:
1. Upload official_press_scan.py to your GitHub repository root.
2. Replace .github/workflows/radar.yml with the version in this package (GitHub file editor).
3. Keep index.html, scan.py, competitors.json, data.json, logo, and other existing files unchanged.
4. Commit, then Actions > Nitto Bento Market Radar Scan > Run workflow.
5. Inspect the job logs and the newly generated press_scan_status.json for each company.

The new step loops over EVERY company in competitors.json. For known official press archives, it visits them directly. For other companies with a supplied website, it attempts to find News/Press links from their homepages. If none are found, it records that limitation rather than fabricating a URL. Existing RSS search still covers these companies. It never marks a company as verified merely because a URL was supplied.

Known official archive mappings: POLIFILM, Novacel, APLIX, Lohmann-koester, Avery Dennison, 3M, ORAFOL, tesa, Velcro Companies, Scapa. Other companies receive automatic discovery attempts.

This is an automated extraction, not a guarantee of exhaustive coverage. JavaScript-only sites, blocked pages, and undated articles may not be ingested. Summaries are selected source sentences, not AI-written editorial summaries. Publication date is N/A if not found. Historical start: 2026-01-01. GitHub Pages is public. No OpenAI API is used.
