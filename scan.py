"""Public news monitoring; no confidential company lists stored in repository."""
import os,json,datetime as dt,urllib.parse,urllib.request,xml.etree.ElementTree as ET,email.utils,hashlib
from pathlib import Path
P=Path(__file__).parent; path=P/'data.json';data=json.loads(path.read_text()) if path.exists() else {'items':[]}
items=data.setdefault('items',[]);seen={x.get('url') for x in items};now=dt.datetime.now(dt.timezone.utc)
topics={'Raw Materials Trend':['nonwoven spunbond hygiene capacity innovation','SIS SBS SIBS synthetic rubber market','polyethylene polypropylene BOPP packaging film','naphtha toluene solvent based printing ink'], 'Application Follow-up':['diaper adult incontinence feminine hygiene innovation','stainless steel laser cutting surface protection','PVC aluminium window profiles protective film','composite sandwich panel protective film','carton sealing tape packaging automation'],'Türkiye Economy':['Turkey manufacturing exports incentives industrial energy'],'Global Economy':['global manufacturing logistics petrochemicals outlook']}
competitors=json.loads((P/'competitors.json').read_text()) if (P/'competitors.json').exists() else []
for c in competitors:
 if c.get('name'):topics.setdefault('Competitor News',[]).append('"'+c['name'].replace('"','')+'" (diaper OR hygiene OR film OR tape OR manufacturing)')
added=0;ok=0
for category,queries in topics.items():
 for q in queries:
  try:
   url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q+' when:7d','hl':'en-US','gl':'US','ceid':'US:en'})
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=12) as response:root=ET.fromstring(response.read())
   ok+=1
   for entry in root.findall('./channel/item')[:8]:
    title=(entry.findtext('title') or '').strip();link=(entry.findtext('link') or '').strip()
    if not title or not link or link in seen:continue
    try:published=email.utils.parsedate_to_datetime(entry.findtext('pubDate') or '').date().isoformat()
    except (ValueError,TypeError,OverflowError):published='N/A'
    items.append({'id':hashlib.sha256(link.encode()).hexdigest()[:16],'title':title,'category':category,'summary':'','source':(entry.findtext('source') or 'Public news').strip(),'date':published,'addedAt':now.isoformat(),'url':link,'type':'unverified'})
    seen.add(link);added+=1
  except Exception:continue
if not ok:raise SystemExit('No news sources reachable')
data['updated']=now.strftime('%Y-%m-%d %H:%M UTC | RSS scan')
path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('New public headlines:',added,'successful searches:',ok)
