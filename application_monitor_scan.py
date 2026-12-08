"""Public official news discovery from application_monitoring.json; stdlib only."""
import json,datetime as dt,hashlib,html,re,urllib.parse,urllib.request
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parent
GOOD=re.compile(r'diaper|incontinence|feminine hygiene|sanitary pad|nonwoven|closure tape|fasten|protective film|surface protection|laser cutting|stainless steel|alumini?um|PVC profile|facade|composite panel|carton seal|packaging tape|converting line|manufactur|production|factory|plant expansion|product launch|hygiene|recycl',re.I)
BAD=re.compile(r'\b(IPO|initial public offering|share price|stocks?|shares|investors?|dividend|equity|price target|earnings|market cap|cookware review|cutting board review)\b',re.I)
class Page(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.paragraphs=[];self.meta={};self._p=False;self._buf=[];self._title=False;self.title=''
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a' and a.get('href'):self.links.append((a['href'],a.get('title','')))
  if tag=='p':self._p=True;self._buf=[]
  if tag=='title':self._title=True
  if tag=='meta':
   k=(a.get('name') or a.get('property') or '').lower()
   if k and a.get('content'):self.meta[k]=a['content']
 def handle_data(self,data):
  if self._p:self._buf.append(data)
  if self._title:self.title+=data
 def handle_endtag(self,tag):
  if tag=='title':self._title=False
  if tag=='p' and self._p:
   t=' '.join(' '.join(self._buf).split());self._p=False
   if len(t)>60:self.paragraphs.append(t)
def fetch(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; NittoMarketRadar/1.0)'}),timeout=8) as r:
  content=r.read(400000)
 p=Page();p.feed(content.decode('utf-8',errors='replace'));return p
def hostname(u):return (urllib.parse.urlparse(u).hostname or '').lower().removeprefix('www.')
def same(u,base):return urllib.parse.urlparse(u).scheme=='https' and hostname(u)==hostname(base)
def publication(p):
 for k in ('article:published_time','datepublished','date','pubdate','dc.date'):
  m=re.search(r'20\d\d[-/]\d\d[-/]\d\d',p.meta.get(k,''))
  if m:return m.group().replace('/','-')
 return 'N/A'
def excerpt(p):
 sentences=[]
 for para in p.paragraphs:
  for x in re.split(r'(?<=[.!?])\s+',para):
   x=' '.join(html.unescape(x).split())
   if 60<len(x)<420 and x not in sentences and not re.search(r'cookie|privacy policy|newsletter|subscribe',x,re.I):sentences.append(x)
   if len(sentences)==4:break
  if len(sentences)==4:break
 return ' '.join(sentences)
def main():
 directory=json.loads((ROOT/'application_monitoring.json').read_text())['companies']
 datafile=ROOT/'data.json';data=json.loads(datafile.read_text())
 items=data.setdefault('items',[]);seen={x.get('url','').rstrip('/') for x in items}
 sites=list(dict.fromkeys(c['website'] for c in directory));now=dt.datetime.now(dt.timezone.utc)
 ok=0;unavailable=0;added=0
 for site in sites:
  try:
   home=fetch(site);archives=[]
   for href,label in home.links:
    link=urllib.parse.urljoin(site,href).split('#')[0]
    if same(link,site) and re.search('news|press|media|blog|insight|innovation',link+' '+label,re.I) and link not in archives:archives.append(link)
   for archive in archives[:3]:
    listing=fetch(archive)
    for href,label in listing.links[:70]:
     link=urllib.parse.urljoin(archive,href).split('#')[0]
     if not same(link,site) or link.rstrip('/') in seen or link.rstrip('/')==archive.rstrip('/'):continue
     if not re.search('news|press|article|release|2026|innovation',link,re.I):continue
     try:
      article=fetch(link);title=(article.meta.get('og:title') or article.title).split(' | ')[0].strip();body=excerpt(article)
      if len(title)<15 or len(body)<140 or BAD.search(title) or not GOOD.search(title+' '+body[:500]):continue
      date=publication(article)
      if date!='N/A' and not '2026-01-01'<=date<=now.date().isoformat():continue
      items.append({'id':'APP-'+hashlib.sha256(link.encode()).hexdigest()[:16],'title':title,'category':'Application Follow-up','summary':body,'source':hostname(site)+' official website','date':date,'addedAt':now.isoformat(timespec='seconds'),'url':link,'type':'official'})
      seen.add(link.rstrip('/'));added+=1
     except Exception:continue
   ok+=1
  except Exception:unavailable+=1
 data['updated']=now.strftime('%Y-%m-%d %H:%M UTC | Public application monitoring')
 datafile.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 print('Official sites checked:',ok,'unavailable:',unavailable,'new public articles:',added)
if __name__=='__main__':main()
