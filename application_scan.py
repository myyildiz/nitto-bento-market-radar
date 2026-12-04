"""Scan every configured official website, preserving confidential targets in Actions secret."""
import os,json,re,hashlib,datetime as dt,urllib.parse,urllib.request,html
from html.parser import HTMLParser
from pathlib import Path
BAD=re.compile(r'\b(IPO|initial public offering|share price|stocks?|shares|investors?|dividend|equity|price target|earnings|market cap|mainboard|cutting board review|cookware review|titanium pans)\b',re.I)
GOOD=re.compile(r'diaper|incontinence|feminine hygiene|sanitary pad|nonwoven|closure tape|fasten|protective film|surface protection|laser cutting|stainless steel|alumini?um|PVC profile|facade|composite panel|carton seal|packaging tape|converting line|manufactur|production|factory|plant expansion|product launch|hygiene|recycl',re.I)
class Page(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.meta={};self.paras=[];self.buf=[];self.inp=False;self.title='';self.intitle=False
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a' and a.get('href'):self.links.append((a['href'],a.get('title','')))
  if tag=='meta':
   k=(a.get('property') or a.get('name') or '').lower()
   if k and a.get('content'):self.meta[k]=a['content']
  if tag=='p':self.inp=True;self.buf=[]
  if tag=='title':self.intitle=True
 def handle_data(self,d):
  if self.inp:self.buf.append(d)
  if self.intitle:self.title+=d
 def handle_endtag(self,tag):
  if tag=='p' and self.inp:
   s=' '.join(' '.join(self.buf).split());self.inp=False
   if len(s)>65:self.paras.append(s)
  if tag=='title':self.intitle=False
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; MarketRadar/1.0)'})
 with urllib.request.urlopen(req,timeout=8) as r:raw=r.read(450000)
 p=Page();p.feed(raw.decode('utf-8',errors='replace'));return p
def host(u):return (urllib.parse.urlparse(u).hostname or '').lower().removeprefix('www.')
def same(a,b):return urllib.parse.urlparse(a).scheme=='https' and host(a)==host(b)
def published(p):
 for k in ('article:published_time','datepublished','date','pubdate','dc.date'):
  m=re.search(r'20\d\d[-/]\d\d[-/]\d\d',p.meta.get(k,''))
  if m:return m.group().replace('/','-')
 return 'N/A'
def summary(p):
 lines=[]
 for para in p.paras:
  for x in re.split(r'(?<=[.!?])\s+',para):
   x=' '.join(html.unescape(x).split())
   if 60<len(x)<450 and x not in lines and not re.search('cookies|privacy policy|subscribe|newsletter',x,re.I):lines.append(x)
   if len(lines)==4:break
  if len(lines)==4:break
 return ' '.join(lines)
def main():
 raw=os.getenv('CUSTOMER_SITES_JSON','')
 if not raw:print('CUSTOMER_SITES_JSON not configured; no customer sites scanned');return
 targets=json.loads(raw)
 if not isinstance(targets,list):raise ValueError('Expected JSON array')
 # Domains are deduplicated, including subsidiaries sharing the same corporate website.
 sites={}
 for t in targets:
  url=t.get('url','');sector=t.get('sector','')
  if url.startswith('https://') and sector in ('Industrial','Hygiene') and host(url):sites[host(url)]=url
 p=Path(__file__).with_name('data.json');data=json.loads(p.read_text(encoding='utf-8'))
 records=data.setdefault('items',[]);seen={x.get('url','').rstrip('/') for x in records}
 now=dt.datetime.now(dt.timezone.utc);checked=0;unavailable=0;added=0
 for site in sites.values():
  try:
   home=fetch(site);archives=[]
   for href,label in home.links:
    link=urllib.parse.urljoin(site,href).split('#')[0]
    if same(link,site) and re.search('news|press|media|insight|blog|innovation',link+' '+label,re.I) and link not in archives:archives.append(link)
   for archive in archives[:3]:
    listing=fetch(archive)
    for href,label in listing.links[:90]:
     link=urllib.parse.urljoin(archive,href).split('#')[0]
     if not same(link,site) or link.rstrip('/') in seen or link.rstrip('/')==archive.rstrip('/'):continue
     if not re.search('news|press|article|release|2026|innovation',link,re.I):continue
     try:
      article=fetch(link);title=(article.meta.get('og:title') or article.title).split(' | ')[0].strip();body=summary(article)
      if len(title)<15 or len(body)<140 or BAD.search(title) or not GOOD.search(title+' '+body[:500]):continue
      date=published(article)
      if date!='N/A' and not '2026-01-01'<=date<=now.date().isoformat():continue
      records.append({'id':'APP-'+hashlib.sha256(link.encode()).hexdigest()[:16],'title':title,'category':'Application Follow-up','summary':body,'source':host(site)+' official website','date':date,'addedAt':now.isoformat(timespec='seconds'),'url':link,'type':'official'})
      seen.add(link.rstrip('/'));added+=1
     except Exception:continue
   checked+=1
  except Exception:unavailable+=1
 data['updated']=now.strftime('%Y-%m-%d %H:%M UTC | Application follow-up scan')
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Official sites checked:',checked,'unavailable:',unavailable,'new articles:',added)
if __name__=='__main__':main()
