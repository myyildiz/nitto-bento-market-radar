"""Official competitor press monitoring. Public sources only; no AI or guessed dates."""
import datetime as dt
import hashlib
import html
import json
import re
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parent
START='2026-01-01'
HEADERS={'User-Agent':'Mozilla/5.0 (compatible; NittoBentoMarketRadar/1.1)'}
# Verified source pages; other companies are discovered from their own homepages.
KNOWN={
 'POLIFILM PROTECTION':['https://www.polifilm.com/press/'],
 'Novacel':['https://www.novacel-solutions.com/news'],
 'APLIX':['https://www.aplix.com/en/news'],
 'Lohmann-koester':['https://www.lohmann-koester.com/en/news__874/'],
 'Avery Dennison':['https://tapes.averydennison.com/na/en/home/insights/news.html','https://www.averydennison.com/en/home/news/press-releases.html'],
 '3M':['https://news.3m.com/press-releases'],
 'ORAFOL':['https://www.orafol.com/en/news-and-events/news-events/press'],
 'tesa':['https://www.tesa.com/en/about-tesa/press-insights'],
 'Velcro Companies':['https://www.velcro.com/news-and-blog/categories/news/','https://www.velcro.com/news-and-blog/'],
 'Scapa (Mativ)':['https://www.scapa.com/en/news_1'],
}
class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.links=[];self.meta={};self.text=[];self.title='';self._title=False;self._p=False;self._buf=[];self.paragraphs=[];self.times=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a' and a.get('href'):self.links.append((a['href'],a.get('title','')))
  if tag=='meta':
   key=(a.get('property') or a.get('name') or '').lower()
   if key and a.get('content'):self.meta[key]=a['content']
  if tag=='time' and a.get('datetime'):self.times.append(a['datetime'])
  if tag=='title':self._title=True
  if tag=='p':self._p=True;self._buf=[]
 def handle_data(self,d):
  if self._title:self.title+=d
  if self._p:self._buf.append(d)
  if d.strip():self.text.append(d.strip())
 def handle_endtag(self,tag):
  if tag=='title':self._title=False
  if tag=='p' and self._p:
   t=' '.join(' '.join(self._buf).split());self._p=False
   if len(t)>60:self.paragraphs.append(t)
def fetch(url):
 req=urllib.request.Request(url,headers=HEADERS)
 with urllib.request.urlopen(req,timeout=10) as response:
  if response.status!=200:return None
  if int(response.headers.get('Content-Length','0') or 0)>2000000:return None
  data=response.read(500000)
 p=Page();p.feed(data.decode('utf-8',errors='replace'));return p

def domain(url):return (urllib.parse.urlparse(url).hostname or '').lower().removeprefix('www.')
def is_same_site(url,base):return domain(url)==domain(base) and urllib.parse.urlparse(url).scheme=='https'
def date_of(p):
 for v in [p.meta.get(k,'') for k in ('article:published_time','datepublished','date','pubdate','dc.date','date.created')]+p.times:
  m=re.search(r'20\d\d[-/]\d\d[-/]\d\d',v)
  if m:return m.group(0).replace('/','-')
 # Detect visible ISO and European dates near article heading only.
 first=' '.join(p.text[:45]);m=re.search(r'\b(20\d\d-\d\d-\d\d)\b',first)
 if m:return m.group(1)
 m=re.search(r'\b(\d{2})[./](\d{2})[./](20\d\d)\b',first)
 if m:return f'{m.group(3)}-{m.group(2)}-{m.group(1)}'
 return 'N/A'
def summary(p):
 sentences=[]
 for para in p.paragraphs:
  for x in re.split(r'(?<=[.!?])\s+',para):
   x=' '.join(html.unescape(x).split())
   if 65<=len(x)<=430 and x not in sentences and not re.search('cookie|privacy policy|newsletter|subscribe',x,re.I):sentences.append(x)
   if len(sentences)==4:break
  if len(sentences)==4:break
 return ' '.join(sentences)
def archive_links(p,base):
 out=[]
 for href,label in p.links:
  link=urllib.parse.urljoin(base,href).split('#')[0]
  if not is_same_site(link,base):continue
  path=urllib.parse.urlparse(link).path.lower()
  if link.rstrip('/')==base.rstrip('/') or re.search(r'\.(jpg|png|pdf|svg|css|js)$',path):continue
  if not (re.search('news|press|article|innovation|release|insight|blog|product|story|2026',path) or len(label)>20):continue
  if link not in out:out.append(link)
 return out[:60]
def discover(home):
 p=fetch(home)
 if not p:return []
 matches=[]
 for href,label in p.links:
  link=urllib.parse.urljoin(home,href).split('#')[0]
  if not is_same_site(link,home):continue
  if re.search(r'news|press|media|blog|insight|innovation|updates',link+' '+label,re.I) and link not in matches:matches.append(link)
 return matches[:3]
def run():
 competitors=json.loads((ROOT/'competitors.json').read_text(encoding='utf-8'))
 datafile=ROOT/'data.json';data=json.loads(datafile.read_text(encoding='utf-8'))
 items=data.setdefault('items',[]);seen={x.get('url','').rstrip('/') for x in items}
 now=dt.datetime.now(dt.timezone.utc);report=[];added=0
 for c in competitors:
  name=c.get('name','');website=c.get('website','')
  archives=KNOWN.get(name,[])
  # Some competitor rows have unverified/missing websites. Never guess their domains.
  if not archives and website.startswith('https://'):
   try:archives=discover(website)
   except Exception as e:print('Discovery error',name,str(e)[:80])
  stats={'company':name,'officialWebsite':website,'archives':archives,'status':'No verified press archive' if not archives else 'Checked','articlesAdded':0,'errors':[]}
  for archive in archives[:3]:
   try:
    page=fetch(archive)
    if not page:raise RuntimeError('Page unavailable')
    for link in archive_links(page,archive):
     if link.rstrip('/') in seen:continue
     try:
      article=fetch(link)
      if not article:continue
      title=(article.meta.get('og:title') or article.title).split(' | ')[0].strip()
      if len(title)<18:continue
      published=date_of(article)
      if published!='N/A' and not START<=published<=now.date().isoformat():continue
      body=summary(article)
      if len(body)<120:continue
      # Avoid accidental homepage/navigation matches and unrelated stock tickers.
      if not re.search(r'film|tape|adhesive|hygiene|diaper|fasten|nonwoven|protection|manufactur|capacity|investment|acquisit|plant|innovation|sustainab|recycl|new product|closure|factory|technology|partnership',title+' '+body[:250],re.I):continue
      items.append({'id':'OFF-'+hashlib.sha256(link.encode()).hexdigest()[:16],'category':'Competitors & New Entrants','scope':'Bento','priority':'P2','title':title,'summary':body,'impact':'','action':'','source':name+' official website','date':published,'addedAt':now.isoformat(timespec='seconds'),'url':link,'type':'official','summaryStatus':'Extracted from source article'})
      seen.add(link.rstrip('/'));stats['articlesAdded']+=1;added+=1
     except Exception as e:stats['errors'].append(str(e)[:100])
   except Exception as e:stats['errors'].append(str(e)[:100])
  if not archives:stats['status']='No verified press archive; existing RSS coverage continues'
  elif stats['errors'] and not stats['articlesAdded']:stats['status']='Archive found; automated extraction incomplete'
  report.append(stats)
 data['updated']=now.strftime('%Y-%m-%d %H:%M UTC | RSS and official press scan')
 datafile.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (ROOT/'press_scan_status.json').write_text(json.dumps({'updated':now.isoformat(),'companies':report},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Companies checked:',len(report),'Official articles added:',added,'No archive:',sum(not x['archives'] for x in report))
if __name__=='__main__':run()
