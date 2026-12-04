"""Monitor public news about privately configured companies within existing radar workflow.
Company list comes ONLY from GitHub Actions secret CUSTOMER_MONITOR_LIST (JSON array).
"""
import datetime as dt
import email.utils
import hashlib
import json
import os
from pathlib import Path
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

BASE=Path(__file__).resolve().parent
names_json=os.getenv('CUSTOMER_MONITOR_LIST','')
if not names_json:
 print('Customer monitoring not configured: no secret; no customer data written.')
 raise SystemExit(0)
try:
 names=json.loads(names_json)
 if not isinstance(names,list) or not all(isinstance(x,str) for x in names):raise ValueError('Expected a JSON list of names')
except Exception:
 raise SystemExit('CUSTOMER_MONITOR_LIST must be a JSON array of company names.')
# Avoid emitting company names to logs, repository, or the public page.
unique=[];seen_names=set()
for name in names:
 name=name.strip()
 if not name or name.casefold() in seen_names:continue
 unique.append(name);seen_names.add(name.casefold())
path=BASE/'data.json'
data=json.loads(path.read_text(encoding='utf-8'))
items=data.setdefault('items',[])
seen_urls={x.get('url') for x in items}
now=dt.datetime.now(dt.timezone.utc)
added=0;ok=0;failed=0
for name in unique:
 try:
  # Search only public, sector-related reporting. Do not write private target lists.
  query='"'+name.replace('"','')+'" (diaper OR hygiene OR nonwoven OR protective film OR laser cutting OR aluminum OR stainless steel OR packaging tape OR factory OR investment) when:7d'
  url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':query,'hl':'en-US','gl':'US','ceid':'US:en'})
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  with urllib.request.urlopen(req,timeout=12) as response:root=ET.fromstring(response.read())
  ok+=1
  for e in root.findall('./channel/item')[:5]:
   title=(e.findtext('title') or '').strip();link=(e.findtext('link') or '').strip()
   if not title or not link or link in seen_urls:continue
   try:date=email.utils.parsedate_to_datetime(e.findtext('pubDate') or '').date().isoformat()
   except (ValueError,TypeError,OverflowError):date='N/A'
   category='Application Follow-up'
   items.append({'id':'SECTOR-'+hashlib.sha256(link.encode()).hexdigest()[:16], 'category':category,'scope':'Bento','priority':'P3','title':title,'summary':'','source':(e.findtext('source') or 'Public news').strip(),'date':date,'addedAt':now.isoformat(timespec='seconds'),'url':link,'type':'unverified','summaryStatus':'Public headline; source review needed','impact':'','action':''})
   seen_urls.add(link);added+=1
 except Exception:
  failed+=1
# This does not create a list of customer names or explicitly label relationships.
data['updated']=now.strftime('%Y-%m-%d %H:%M UTC | Public sector news monitoring')
path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Private-target scan completed. Sources checked:',ok,'failed:',failed,'new public headlines:',added)
