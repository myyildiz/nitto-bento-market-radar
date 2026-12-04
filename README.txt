ONE CONSOLIDATED UPDATE (PUBLIC-SAFE)

Replace these three files in your existing repository:
- index.html
- scan.py
- .github/workflows/radar.yml

KEEP existing data.json, competitors.json, hygiene_competitors.json, Nitto100th.png and official_press_scan.py unchanged. Do not replace data.json: it contains your live history. The existing official press scanner continues to run as before.

After committing, run Actions > Nitto Bento Market Radar Scan > Run workflow and check all job steps. Refresh your website.

UI: Category menu, no New Entrants/Marketing Opportunities/PERSONAL, Istanbul Time, readable English dates, Total Entries and Latest Entries, Raw Materials Trend, Application Follow-up, no P1/P2/Bento badges or Impact/Action fields, chronological ordering.

RSS: Industry topics expanded to raw materials (especially nonwoven), protective film, laser cutting, packaging tape and hygiene applications. Public articles without summaries are displayed without generic filler. Existing records are not deleted. Official press extraction remains a separate step in the same workflow.

Limitations: This is not a full verified 3-4 sentence summary for every RSS item; sites may block article access. Existing RSS data can contain irrelevant historical entries. This version does not secretly embed or upload customer lists to public GitHub. Customer-specific website crawling is not implemented. Existing GitHub Pages remains public.
