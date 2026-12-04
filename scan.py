"""Public RSS collector: scans every competitor and discovers possible new entrants."""
from enrich import summarize
import datetime as dt, email.utils, hashlib, json, pathlib, re, urllib.parse, urllib.request, xml.etree.ElementTree as ET
P=pathlib.Path(__file__).resolve().parent
DATA=P/'data.json'; COMP=P/'competitors.json'; HYGIENE=P/'hygiene_competitors.json'
records=json.loads(DATA.read_text(encoding='utf-8')) if DATA.exists() else {'items':[]}
existing=records.get('items',[]); known={x.get('url') for x in existing}
competitors=json.loads(COMP.read_text(encoding='utf-8')) if COMP.exists() else []
hygiene=json.loads(HYGIENE.read_text(encoding='utf-8'))
for c in hygiene:
 if not any(x['name'].casefold()==c['name'].casefold() for x in competitors):
  competitors.append({**c,'verification':'User-provided competitor; website/product overlap may need verification','discoveryStatus':'Listed'})
# Other radar topics remain covered; all known competitors are queried individually.
feeds=[('Products & Applications','Bento','surface protection film laser cutting new product'),('Türkiye · Exports & Incentives','Bento','Turkey export investment incentives'),('Türkiye · Energy & Tax','Bento','Turkey industrial energy tariff tax'),('PE · Naphtha · Styrene','Bento','polyethylene naphtha styrene price'),('Global Economy','Global','global petrochemical freight manufacturing outlook'),('Webinars & Trade Fairs','Bento','EDANA EuroBLECH hygiene conference')]
for c in competitors:
 feeds.append(('Competitors & New Entrants','Bento',f'"{c["name"]}" (diaper OR hygiene OR adhesive OR fastening OR tape OR film)'))
# Broader discovery searches identify candidates, never mark them as verified competitors.
for q in ['new diaper fastening tape manufacturer launch','new hygiene hook loop fastening supplier market entry','new surface protection film manufacturer capacity']:
 feeds.append(('Competitors & New Entrants','Bento',q))
now=dt.datetime.now(dt.timezone.utc); added=0; success=0; discovered=0
START='2026-10-01'
for item in existing:
 if item.get('date')=='N/A' and not item.get('addedAt'):
  item['addedAt']=now.isoformat(timespec='seconds') # first migration scan, not original ingestion date
# Backfill remains enabled until at least one historical feed succeeds.
backfill=not records.get('historicalBackfillCompleted',False)
historical_success=0

for category,scope,query in feeds:
 for historical in ([True,False] if backfill else [False]):
  try:
   q = query + (f' after:{START} before:{(now.date()+dt.timedelta(days=1)).isoformat()}' if historical else ' when:7d')
   url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q,'hl':'en-US','gl':'US','ceid':'US:en'})
   req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
   with urllib.request.urlopen(req,timeout=18) as response:root=ET.fromstring(response.read())
   success+=1
   if historical:historical_success+=1
   for e in root.findall('./channel/item')[:100 if historical else 12]:
    title=(e.findtext('title') or '').strip();link=(e.findtext('link') or '').strip()
    if not title or not link or link in known:continue
    try:date=email.utils.parsedate_to_datetime(e.findtext('pubDate') or '').date().isoformat()
    except (TypeError,ValueError,OverflowError):
     # Keep the article without inventing a publication date.
     date='N/A'
    if date!='N/A' and (date<START or date>now.date().isoformat()):continue
    source=(e.findtext('source') or 'Google News RSS').strip()
    # Reject obvious unrelated matches from broad company names (e.g. 3M stock reports).
    relevant_terms=('diaper','hygiene','fastening','adhesive','tape','film','nonwoven','incontinence','protective','laser cutting','polyethylene','naphtha','styrene','tariff','export','manufactur','investment','acquisition','partnership','webinar','trade fair')
    if not any(term in title.lower() for term in relevant_terms):continue
    summary,summary_status=summarize(title,link,e.findtext('description') or '')
    record={'id':'RSS-'+hashlib.sha256(link.encode()).hexdigest()[:16],'category':category,'scope':scope,'priority':'P2' if category=='Competitors & New Entrants' else 'P3','title':title,'summary':summary,'summaryStatus':summary_status,'impact':'Potential relevance to Nitto Bento; confirm product overlap.','action':'Open the original source and verify the company, claim and business impact.','source':source,'date':date,'addedAt':now.isoformat(timespec='seconds'),'url':link,'type':'unverified'}
    existing.append(record);known.add(link);added+=1
    if query.startswith('new ') and re.search(r'\b(new|launches|enters|opens|establishes)\b',title,re.I) and re.search(r'\b(manufacturer|supplier|producer|company)\b',title,re.I):
     candidate=title.split(' - ')[0].split(' | ')[0].strip()
     if 5<len(candidate)<100 and not any(x['name'].casefold()==candidate.casefold() for x in competitors):
      competitors.append({'name':candidate,'market':'Unverified','country':'To verify','website':'','description':'Automatically detected potential entrant. Headline is not proof of direct competition.','segment':'Potential competitor','discoveryStatus':'Pending Verification','evidenceUrl':link,'discoveredOn':date});discovered+=1
  except Exception as ex:print('RSS warning',query[:35],str(ex)[:120])
# Clean up stale generic text without replacing it with another generic message.
for item in existing:
 if item.get('type')=='unverified' and item.get('summary','').startswith(('Automatically collected headline','Automatically discovered news headline')):
  item['summary']=''
# Improve older RSS records gradually without altering publication dates.
updated_summaries=0
for item in existing:
 if updated_summaries>=10:break
 if item.get('type')!='unverified' or item.get('summaryStatus'):continue
 if not item.get('summary'):
  summary,status=summarize(item.get('title',''),item.get('url',''))
  item['summary']=summary;item['summaryStatus']=status;updated_summaries+=1
if not success:raise SystemExit('No RSS feeds succeeded; existing files unchanged.')
cutoff=START
records['items']=[x for x in existing if x.get('type')!='unverified' or x.get('date','')=='N/A' or x.get('date','')>=cutoff]
records['historicalBackfillCompleted']=bool(historical_success) or records.get('historicalBackfillCompleted',False)
records['updated']=now.strftime('%Y-%m-%d %H:%M UTC | Automated RSS scan')
DATA.write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
COMP.write_text(json.dumps(competitors,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'Successful feed requests: {success}; historical requests: {historical_success}; new headlines: {added}; candidate entrants: {discovered}; competitors: {len(competitors)}')
