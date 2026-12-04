"""Public RSS market news collection for Nitto Bento. No Copilot Think Deeper claim."""
import datetime as dt
import email.utils
import hashlib
import json
import os
from pathlib import Path
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parent
DATA = BASE / 'data.json'
if not DATA.exists():
    raise SystemExit('data.json missing. Run this script in the repository root.')
existing = json.loads(DATA.read_text(encoding='utf-8'))
items = existing.get('items', [])
known = {x.get('url') for x in items}
now = dt.datetime.now(dt.timezone.utc)

# Specific monitoring areas, Bento first. Google News RSS search results are
# discovery leads, not verified research or evidence of a confirmed event.
searches = [
 ('Competitors & New Entrants','Bento','Novacel POLIFILM ORAFOL protective film investment launch'),
 ('Competitors & New Entrants','Bento','APLIX Lohmann Koester diaper fastening new product'),
 ('Products & Applications','Bento','fiber laser cutting surface protection film industrial tapes'),
 ('Products & Applications','Bento','diaper closure tape landing zone hygiene innovation'),
 ('Türkiye · Exports & Incentives','Bento','Turkey export investment incentive manufacturing'),
 ('Türkiye · Energy & Tax','Bento','Turkey industrial electricity tariffs tax customs regulation'),
 ('PE · Naphtha · Styrene','Bento','polyethylene naphtha styrene monomer price Europe'),
 ('Global Economy','Global','global manufacturing petrochemicals freight demand outlook'),
 ('Webinars & Trade Fairs','Bento','EuroBLECH EDANA trade fair webinar hygiene film'),
]
added = 0
success = 0
for category, scope, query in searches:
    try:
        rss = 'https://news.google.com/rss/search?' + urllib.parse.urlencode({
            'q': query + ' when:7d', 'hl': 'en-US', 'gl': 'US', 'ceid': 'US:en'})
        request = urllib.request.Request(rss, headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(request, timeout=25) as response:
            feed = ET.fromstring(response.read())
        success += 1
        for entry in feed.findall('./channel/item')[:12]:
            title = (entry.findtext('title') or '').strip()
            link = (entry.findtext('link') or '').strip()
            source = (entry.findtext('source') or 'Google News RSS').strip()
            if not title or not link or link in known:
                continue
            raw_date = entry.findtext('pubDate') or ''
            try:
                published = email.utils.parsedate_to_datetime(raw_date).date().isoformat()
            except (TypeError, ValueError, OverflowError):
                published = now.date().isoformat()
            items.append({
                'id': 'RSS-' + hashlib.sha256(link.encode()).hexdigest()[:16],
                'category': category, 'scope': scope,
                'priority': 'P2' if scope == 'Bento' else 'P3',
                'title': title,
                'summary': 'Automatically discovered news headline. The article and its claims have not yet been independently verified.',
                'impact': 'Potential relevance to Nitto Bento.' if scope == 'Bento' else 'Potential relevance to Nitto Global.',
                'action': 'Open the source, verify the publication date and claims, and assess business relevance.',
                'source': source, 'date': published, 'url': link,
                'type': 'unverified',
            })
            known.add(link)
            added += 1
    except Exception as exc:
        print(f'Feed error: {category}: {exc}')
if not success:
    raise SystemExit('All RSS requests failed; keeping existing data.json unchanged.')
# Retain the baseline and a 60-day rolling RSS window.
cutoff = (now.date() - dt.timedelta(days=60)).isoformat()
items = [item for item in items if item.get('type') != 'unverified' or item.get('date','') >= cutoff]
existing['items'] = items
existing['updated'] = now.strftime('%Y-%m-%d %H:%M UTC | Automated RSS scan (not Think Deeper)')
DATA.write_text(json.dumps(existing, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'RSS sources successful: {success}/{len(searches)}; new headlines: {added}; total: {len(items)}')
