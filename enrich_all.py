"""Add source-grounded extracts to all market news categories; no AI or invented summaries."""
import datetime as dt
import html
import json
import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

P=Path(__file__).resolve().parent
TARGETS={'Raw Materials Trend','Türkiye Economy','Global Economy'}
GENERIC=('Automatically collected','Automatically discovered','Full article text could not','Potential relevance','Public headline','Source review required')
class Extract(HTMLParser):
 def __init__(self):
  super().__init__();self.paras=[];self.meta={};self.in_p=False;self.buf=[];self.in_article=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='article':self.in_article+=1
  if tag=='p':self.in_p=True;self.buf=[]
  if tag=='meta':
   k=(a.get('property') or a.get('name') or '').lower()
   if k in ('og:description','description','twitter:description') and a.get('content'):self.meta[k]=a['content']
 def handle_data(self,data):
  if self.in_p:self.buf.append(data)
 def handle_endtag(self,tag):
  if tag=='p' and self.in_p:
   t=' '.join(' '.join(self.buf).split());self.in_p=False
   if len(t)>60:self.paras.append((self.in_article>0,t))
  if tag=='article':self.in_article=max(0,self.in_article-1)
def get_summary(url,title):
 u=urllib.parse.urlparse(url)
 if u.scheme!='https' or not u.hostname:return ''
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; NittoBentoMarketRadar/1.0)'})
  with urllib.request.urlopen(req,timeout=7) as r:
   if 'html' not in r.headers.get('Content-Type','').lower():return ''
   body=r.read(500000).decode('utf-8',errors='replace')
  parser=Extract();parser.feed(body)
  paras=[t for is_article,t in parser.paras if is_article] or [t for _,t in parser.paras]
  if not paras:paras=[parser.meta.get('og:description',''),parser.meta.get('description','')]
  sentences=[]
  for para in paras:
   for sent in re.split(r'(?<=[.!?])\s+',html.unescape(para)):
    sent=' '.join(sent.split())
    if not 65<=len(sent)<=440:continue
    if re.search('cookie|privacy policy|subscribe|newsletter|all rights reserved|advertisement',sent,re.I):continue
    if sent in sentences or sent.casefold()==title.casefold():continue
    sentences.append(sent)
    if len(sentences)==4:break
   if len(sentences)==4:break
  return ' '.join(sentences) if len(sentences)>=2 else ''
 except Exception:return ''
def category(r):
 c=r.get('category','')
 if c in TARGETS:return c
 if c=='PE · Naphtha · Styrene':return 'Raw Materials Trend'
 if c in ('Türkiye · Exports & Incentives','Türkiye · Energy & Tax'):return 'Türkiye Economy'
 return ''
def main():
 path=P/'data.json';data=json.loads(path.read_text(encoding='utf-8'))
 pending=[r for r in data.get('items',[]) if category(r) and r.get('type')!='watch' and (not r.get('summary') or r.get('summary','').startswith(GENERIC))]
 # Limit requests so scheduled GitHub job remains reliable. Subsequent runs continue backlog.
 updated=0
 for r in pending[:40]:
  text=get_summary(r.get('url',''),r.get('title',''))
  if text:
   r['summary']=text;r['summaryStatus']='Extracted from source page; not independently verified';updated+=1
  else:
   r['summary']='Source article text unavailable. Select View source to read the full report.'
   r['summaryStatus']='Source text unavailable'
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Market news summaries processed:',min(40,len(pending)),'source extracts:',updated,'unavailable:',min(40,len(pending))-updated)
if __name__=='__main__':main()
