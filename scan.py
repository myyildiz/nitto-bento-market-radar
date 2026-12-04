"""Public RSS scanner with market relevance checks and historical retention."""
import datetime as dt, email.utils, hashlib, json, re, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parent;START='2026-01-01'
TOPICS={
 'Raw Materials Trend':['SIS SBS SIBS synthetic rubber market','polyethylene resin PE price','polypropylene resin PP price','BOPP biaxially oriented polypropylene film','naphtha petrochemical feedstock','solvent based printing inks packaging','toluene chemical market','nonwoven spunbond meltblown hygiene investment'],
 'Application Follow-up':['stainless steel protective film laser cutting fiber CO2','PVC window profile protective film','aluminium extrusion protective film','composite sandwich panel surface protection','carton sealing packaging tape innovation','baby diaper closure tape landing zone','adult incontinence fastening nonwoven','feminine hygiene pad tape innovation'],
 'Türkiye Economy':['Türkiye export manufacturing investment incentive','Türkiye industrial electricity natural gas tariff tax'],
 'Global Economy':['global manufacturing outlook petrochemical logistics','global industrial packaging demand']}
BAD=re.compile(r'\b(stock price|share price|price target|analyst rating|earnings per share|dividend|nasdaq|nyse|stock market|hedge fund|top 10 brands|ranking)\b',re.I)
GOOD=re.compile(r'\b(diaper|hygiene|nonwoven|fasten|adhesive|tape|film|protective|laser|steel|alumin|alumini|pvc|packag|polyethy|polyprop|bopp|naphtha|styrene|rubber|toluene|ink|manufactur|factory|capacity|acquisit|investment|production|plant|sustainab|recycl|export|energy|tariff)\b',re.I)
def main():
 datafile=ROOT/'data.json';data=json.loads(datafile.read_text(encoding='utf-8')) if datafile.exists() else {'items':[]};items=data.setdefault('items',[])
 competitors=json.loads((ROOT/'competitors.json').read_text(encoding='utf-8')) if (ROOT/'competitors.json').exists() else []
 seen={x.get('url') for x in items};now=dt.datetime.now(dt.timezone.utc);added=0;ok=0
 searches=[(cat,q) for cat,queries in TOPICS.items() for q in queries]
 searches += [('Competitor News','"'+c['name'].replace('"','')+'" (diaper OR hygiene OR tape OR adhesive OR film OR manufacturing)') for c in competitors if c.get('name')]
 backfill=not data.get('historicalBackfillCompleted',False)
 for cat,q in searches:
  for historical in ([True,False] if backfill else [False]):
   try:
    search=q+(f' after:{START} before:{(now.date()+dt.timedelta(days=1)).isoformat()}' if historical else ' when:7d')
    url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':search,'hl':'en-US','gl':'US','ceid':'US:en'})
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=15) as resp:root=ET.fromstring(resp.read())
    ok+=1
    for e in root.findall('./channel/item')[:35 if historical else 10]:
     title=(e.findtext('title') or '').strip();link=(e.findtext('link') or '').strip()
     if not title or not link or link in seen or BAD.search(title) or not GOOD.search(title):continue
     try:published=email.utils.parsedate_to_datetime(e.findtext('pubDate') or '').date().isoformat()
     except (TypeError,ValueError,OverflowError):published='N/A'
     if published!='N/A' and not START<=published<=now.date().isoformat():continue
     # No generic repeated summary. Official-source step can enrich article content.
     items.append({'id':'RSS-'+hashlib.sha256(link.encode()).hexdigest()[:16],'category':cat,'scope':'Bento','priority':'P3','title':title,'summary':'','source':(e.findtext('source') or 'News RSS').strip(),'date':published,'addedAt':now.isoformat(timespec='seconds'),'url':link,'type':'unverified','summaryStatus':'Article text not yet verified'})
     seen.add(link);added+=1
   except Exception as ex:print('Feed warning:',cat,str(ex)[:90])
 if not ok:raise SystemExit('No RSS feeds succeeded; data unchanged')
 data['historicalBackfillCompleted']=True
 data['updated']=now.strftime('%Y-%m-%d %H:%M UTC | RSS scan')
 datafile.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('New headlines:',added,'successful feeds:',ok)
if __name__=='__main__':main()
