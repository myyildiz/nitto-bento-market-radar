"""Official competitor-site press crawler, conservative and auditable; stdlib only."""
import datetime as dt, email.utils, hashlib, html, json, re, time, urllib.parse, urllib.request
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parent
START='2026-01-01'
HEADERS={'User-Agent':'Mozilla/5.0 (compatible; NittoBentoMarketRadar/1.0)'}
class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.links=[];self.meta={};self.paragraphs=[];self.title='';self._title=False;self._p=False;self._buf=[];self._article=0;self._time=[];self.visible=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a' and a.get('href'):self.links.append(a['href'])
  if tag=='meta':
   k=(a.get('property') or a.get('name') or '').lower()
   if k and a.get('content'):self.meta[k]=a['content']
  if tag=='title':self._title=True
  if tag=='article':self._article+=1
  if tag=='p':self._p=True;self._buf=[]
  if tag=='time' and a.get('datetime'):self._time.append(a['datetime'])
 def handle_data(self,d):
  if self._title:self.title+=d
  if self._p:self._buf.append(d)
  if d.strip():self.visible.append(d.strip())
 def handle_endtag(self,tag):
  if tag=='title':self._title=False
  if tag=='p' and self._p:
   t=' '.join(' '.join(self._buf).split());self._p=False
   if len(t)>55:self.paragraphs.append((self._article>0,t))
  if tag=='article':self._article=max(0,self._article-1)
def get(url):
 req=urllib.request.Request(url,headers=HEADERS)
 with urllib.request.urlopen(req,timeout=12) as response:
  if response.status!=200:return None
  raw=response.read(650000)
 p=Page();p.feed(raw.decode('utf-8',errors='replace'));return p

def date_from(p):
 for k in ['article:published_time','datepublished','date','pubdate','dc.date','date.created','article:modified_time']:
  v=p.meta.get(k,'');m=re.search(r'(20\d\d[-/]\d\d[-/]\d\d)',v)
  if m:return m.group(1).replace('/','-')
 for v in p._time:
  m=re.search(r'(20\d\d-\d\d-\d\d)',v)
  if m:return m.group(1)
 # Recognize a publication date displayed in the opening article area.
 opening=' '.join(p.visible[:100])
 match=re.search(r'\b(2026[-/]\d{2}[-/]\d{2})\b',opening)
 if match:return match.group(1).replace('/','-')
 return 'N/A'

def summary(p):
 raw=[x for article,x in p.paragraphs if article] or [x for _,x in p.paragraphs]
 if not raw:
  raw=[p.meta.get('og:description',''),p.meta.get('description','')]
 sentences=[]
 for paragraph in raw:
  for sentence in re.split(r'(?<=[.!?])\s+',paragraph):
   t=' '.join(sentence.split())
   if 65<=len(t)<=420 and t not in sentences and not re.search(r'cookie|privacy policy|newsletter|subscribe|contact us',t,re.I):sentences.append(t)
   if len(sentences)==4:break
  if len(sentences)==4:break
 return ' '.join(sentences)

def run():
 datafile=ROOT/'data.json';sourcefile=ROOT/'official_sources.json'
 data=json.loads(datafile.read_text(encoding='utf-8')) if datafile.exists() else {'items':[]}
 sources=json.loads(sourcefile.read_text(encoding='utf-8'))
 items=data.setdefault('items',[])
 seen={r.get('url','').rstrip('/') for r in items}
 today=dt.datetime.now(dt.timezone.utc)
 total=0
 for source in sources:
  try:
   base=get(source['url']);assert base
   domain=source['domain'];path=source['path']
   links=[]
   for href in base.links:
    link=urllib.parse.urljoin(source['url'],href).split('#')[0]
    parsed=urllib.parse.urlparse(link)
    if parsed.scheme!='https' or parsed.hostname not in (domain,'www.'+domain):continue
    if not parsed.path.startswith(path) or parsed.path.rstrip('/')==urllib.parse.urlparse(source['url']).path.rstrip('/'):continue
    if len(parsed.path.rstrip('/').split('/'))<3:continue
    if link not in links:links.append(link)
   for link in links[:35]:
    if link.rstrip('/') in seen:continue
    try:
     p=get(link)
     if not p:continue
     title=(p.meta.get('og:title') or p.title).split(' | ')[0].strip()
     if len(title)<12:continue
     published=date_from(p)
     if published!='N/A' and not START<=published<=today.date().isoformat():continue
     body=summary(p)
     if published=='N/A' and not any(k in p.meta for k in ('article:published_time','datepublished')):continue # avoid treating undated navigation pages as news
     if len(body)<100:continue # no fabricated or repeated generic summary
     item={'id':'OFF-'+hashlib.sha256(link.encode()).hexdigest()[:16], 'category':'Competitors & New Entrants', 'scope':'Bento','priority':'P2','title':title,'summary':body,'impact':'','action':'','source':source['company']+' official website','date':published,'addedAt':today.isoformat(timespec='seconds'),'url':link,'type':'official','summaryStatus':'Extracted from official article text'}
     items.append(item);seen.add(link.rstrip('/'));total+=1
    except Exception as e:print('Article warning',link,str(e)[:100])
  except Exception as e:print('Official source warning',source['company'],str(e)[:120])
 data['updated']=today.strftime('%Y-%m-%d %H:%M UTC | Official press + RSS scan')
 datafile.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('New official press articles:',total)
if __name__=='__main__':run()
