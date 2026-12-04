"""Official-site application news discovery using private GitHub Actions configuration.
No customer names/targets are stored in the public repository.
"""
import os,json,re,hashlib,datetime as dt,urllib.parse,urllib.request,html
from html.parser import HTMLParser
from pathlib import Path

BAD=re.compile(r'\b(ipo|initial public offering|share price|stock|shares|investors?|trading|equity|dividend|earnings|price target|market cap|analyst rating|fundraise|stock exchange|kitchen review|cookware review|best pans|cutting board review)\b',re.I)
GOOD=re.compile(r'\b(diaper|incontinence|feminine hygiene|sanitary pad|nonwoven|closure tape|fasten|protective film|surface protection|laser cutting|stainless steel|alumini?um profile|pvc profile|facade|composite panel|carton seal|packaging tape|converting line|manufacturing capacity|production line|factory|plant expansion|product launch|new product|hygiene production|recyclable packaging)\b',re.I)
class Page(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.paragraphs=[];self.meta={};self.buf=[];self.p=False;self.title='';self.t=False
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a' and a.get('href'):self.links.append((a['href'],a.get('title','')))
  if tag=='meta':
   k=(a.get('property') or a.get('name') or '').lower()
   if k and a.get('content'):self.meta[k]=a['content']
  if tag=='p':self.p=True;self.buf=[]
  if tag=='title':self.t=True
 def handle_data(self,d):
  if self.p:self.buf.append(d)
  if self.t:self.title+=d
 def handle_endtag(self,tag):
  if tag=='p' and self.p:
   s=' '.join(' '.join(self.buf).split());self.p=False
   if len(s)>70:self.paragraphs.append(s)
  if tag=='title':self.t=False
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; NittoBentoRadar/1.2)'})
 with urllib.request.urlopen(req,timeout=8) as r:raw=r.read(500000)
 p=Page();p.feed(raw.decode('utf-8',errors='replace'));return p
def same_site(link,base):
 a=urllib.parse.urlparse(link);b=urllib.parse.urlparse(base)
 return a.scheme=='https' and a.hostname and b.hostname and a.hostname.removeprefix('www.')==b.hostname.removeprefix('www.')
def date(p):
 for k in ('article:published_time','datepublished','date','pubdate','dc.date'):
  m=re.search(r'20\d\d[-/]\d\d[-/]\d\d',p.meta.get(k,''))
  if m:return m.group().replace('/','-')
 return 'N/A'
def summarize(p):
 lines=[]
 for para in p.paragraphs:
  for x in re.split(r'(?<=[.!?])\s+',para):
   x=' '.join(html.unescape(x).split())
   if 65<len(x)<420 and x not in lines and not re.search(r'cookie|privacy policy|subscribe|newsletter',x,re.I):lines.append(x)
   if len(lines)==4:break
  if len(lines)==4:break
 return ' '.join(lines)
def main():
 raw=os.getenv('CUSTOMER_SITES_JSON','')
 if not raw:
  print('No CUSTOMER_SITES_JSON configured; official application scan skipped safely.')
  return
 targets=json.loads(raw)
 if not isinstance(targets,list):raise ValueError('Expected JSON array')
 path=Path(__file__).with_name('data.json');data=json.loads(path.read_text(encoding='utf-8'))
 records=data.setdefault('items',[]);seen={r.get('url','').rstrip('/') for r in records};now=dt.datetime.now(dt.timezone.utc)
 ok=0;fail=0;added=0
 # Each distinct official domain is checked once per run, even when multiple entities share it.
 unique={}
 for t in targets:
  url=t.get('url','').strip();sector=t.get('sector','')
  if not url.startswith('https://') or sector not in ('Industrial','Hygiene'):continue
  host=urllib.parse.urlparse(url).hostname
  if host:unique[host.removeprefix('www.')]=url
 for site in unique.values():
  try:
   homepage=fetch(site);archives=[]
   for href,label in homepage.links:
    link=urllib.parse.urljoin(site,href).split('#')[0]
    if same_site(link,site) and re.search('news|press|media|insight|blog|innovation',link+' '+label,re.I) and link not in archives:archives.append(link)
   for archive in archives[:3]:
    listing=fetch(archive)
    for href,label in listing.links[:90]:
     link=urllib.parse.urljoin(archive,href).split('#')[0]
     if not same_site(link,site) or link.rstrip('/') in seen or link.rstrip('/')==archive.rstrip('/'):continue
     if not re.search('news|press|article|release|2026|innovation',link,re.I):continue
     try:
      article=fetch(link);title=(article.meta.get('og:title') or article.title).split(' | ')[0].strip()
      body=summarize(article)
      if len(body)<140 or len(title)<15 or BAD.search(title) or not GOOD.search(title+' '+body[:500]):continue
      published=date(article)
      if published!='N/A' and not '2026-01-01'<=published<=now.date().isoformat():continue
      records.append({'id':'APP-'+hashlib.sha256(link.encode()).hexdigest()[:16],'title':title,'category':'Application Follow-up','summary':body,'source':urllib.parse.urlparse(site).hostname+' official website','date':published,'addedAt':now.isoformat(timespec='seconds'),'url':link,'type':'official'})
      seen.add(link.rstrip('/'));added+=1
     except Exception:continue
   ok+=1
  except Exception:fail+=1
 data['updated']=now.strftime('%Y-%m-%d %H:%M UTC | Application follow-up scan')
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Official sites checked:',ok,'unavailable:',fail,'new relevant articles:',added)
if __name__=='__main__':main()
