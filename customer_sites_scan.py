"""Optional official-site monitoring; secret holds private target URLs, never written to public repo."""
import os,json,urllib.parse,urllib.request,re,datetime as dt,hashlib
from html.parser import HTMLParser
from pathlib import Path
class Page(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.paragraphs=[];self._p=False;self.buf=[];self.title='';self._title=False
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a' and a.get('href'):self.links.append(a['href'])
  if tag=='p':self._p=True;self.buf=[]
  if tag=='title':self._title=True
 def handle_data(self,d):
  if self._p:self.buf.append(d)
  if self._title:self.title+=d
 def handle_endtag(self,tag):
  if tag=='p' and self._p:
   t=' '.join(' '.join(self.buf).split());self._p=False
   if len(t)>70:self.paragraphs.append(t)
  if tag=='title':self._title=False
def fetch(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=8) as r:raw=r.read(350000)
 p=Page();p.feed(raw.decode('utf-8',errors='replace'));return p
def main():
 raw=os.environ.get('CUSTOMER_SITES_JSON','')
 if not raw:print('Private target list not configured; skipping');return
 targets=json.loads(raw);p=Path(__file__).with_name('data.json');data=json.loads(p.read_text());seen={r.get('url') for r in data['items']};now=dt.datetime.now(dt.timezone.utc);added=0
 for target in targets:
  site=target.get('url','');sector=target.get('sector','')
  if not site.startswith('https://') or sector not in ('Hygiene','Industrial'):continue
  try:
   base=fetch(site);domain=urllib.parse.urlparse(site).hostname
   archives=[]
   for href in base.links:
    link=urllib.parse.urljoin(site,href)
    if urllib.parse.urlparse(link).hostname==domain and re.search('news|press|media|blog',link,re.I) and link not in archives:archives.append(link)
   for archive in archives[:2]:
    listing=fetch(archive)
    for href in listing.links[:60]:
     link=urllib.parse.urljoin(archive,href)
     if urllib.parse.urlparse(link).hostname!=domain or link in seen or not re.search('news|press|article|release|2026',link,re.I):continue
     try:
      article=fetch(link);body=' '.join(article.paragraphs[:4])
      if len(body)<140:continue
      data['items'].append({'id':hashlib.sha256(link.encode()).hexdigest()[:16],'title':article.title[:180],'category':'Application Follow-up','summary':body[:1200],'source':domain+' official website','date':'N/A','addedAt':now.isoformat(),'url':link,'type':'official'})
      seen.add(link);added+=1
     except Exception:pass
  except Exception:pass
 data['updated']=now.strftime('%Y-%m-%d %H:%M UTC | Application follow-up scan')
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 print('New public application articles:',added)
if __name__=='__main__':main()
