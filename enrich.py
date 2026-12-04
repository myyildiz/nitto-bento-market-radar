"""Extract concise factual summaries from accessible source pages, no AI or invented claims."""
import html, re, urllib.request, urllib.parse, ipaddress, socket
from html.parser import HTMLParser

class Extractor(HTMLParser):
 def __init__(self):
  super().__init__();self.in_p=False;self.in_article=0;self.paragraphs=[];self.buf=[];self.meta=[];self.title='';self.in_title=False
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='article':self.in_article+=1
  if tag=='p':self.in_p=True;self.buf=[]
  if tag=='title':self.in_title=True
  if tag=='meta' and (a.get('name','').lower() in ('description','twitter:description') or a.get('property','').lower() in ('og:description','article:description')):
   if a.get('content'):self.meta.append(a['content'])
 def handle_data(self,data):
  if self.in_p:self.buf.append(data)
  if self.in_title:self.title+=data
 def handle_endtag(self,tag):
  if tag=='p' and self.in_p:
   text=' '.join(' '.join(self.buf).split());self.in_p=False
   if len(text)>75:self.paragraphs.append((self.in_article>0,text))
  if tag=='article':self.in_article=max(0,self.in_article-1)
  if tag=='title':self.in_title=False

def clean(t):return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',t or ''))).strip()
def summarize(title,url,rss_description=''):
 """Return (summary, status); never invent information to reach four sentences."""
 parts=[]
 try:
  u=urllib.parse.urlparse(url)
  if u.scheme!='https' or not u.hostname:raise ValueError('Unsupported URL')
  # Only public web hosts; refuse private destinations.
  for result in socket.getaddrinfo(u.hostname,443):
   ip=ipaddress.ip_address(result[4][0]);
   if not ip.is_global:raise ValueError('Non-public address')
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; NittoBentoRadar/1.0)'})
  with urllib.request.urlopen(req,timeout=7) as r:
   if int(r.headers.get('Content-Length','0') or 0)>1000000:raise ValueError('Page too large')
   raw=r.read(350000);page=raw.decode('utf-8',errors='replace')
  parser=Extractor();parser.feed(page)
  preferred=[p for in_article,p in parser.paragraphs if in_article]
  content=preferred if preferred else [clean(x) for x in parser.meta]+[p for _,p in parser.paragraphs]
  for item in content:
   for sentence in re.split(r'(?<=[.!?])\s+',clean(item)):
    if len(sentence)<55 or len(sentence)>550:continue
    if any(z in sentence.lower() for z in ['cookie policy','privacy policy','subscribe to','sign up for']):continue
    if sentence.lower() in title.lower() or sentence in parts:continue
    parts.append(sentence)
    if len(parts)==4:break
   if len(parts)==4:break
 except Exception as e:print('Article not accessible:',str(e)[:80])
 if len(parts)>=2:return ' '.join(parts[:4]),'source-page excerpt (automated, not editorially verified)'
 # RSS description often repeats only the title; don't make up a narrative.
 desc=clean(rss_description)
 if len(desc)>90 and desc.casefold()!=title.casefold() and not desc.casefold().startswith(title.casefold()):
  return desc,'RSS excerpt (not independently verified)'
 return 'Full article text could not be retrieved automatically. Open the source to read the report.','summary unavailable'
