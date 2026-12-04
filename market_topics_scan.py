"""Public industry monitoring without exposing customer relationships."""
import datetime as dt, email.utils, hashlib, json, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parent
START='2026-01-01'
def main():
 datafile=ROOT/'data.json'
 data=json.loads(datafile.read_text(encoding='utf-8'))
 topics=json.loads((ROOT/'public_market_topics.json').read_text(encoding='utf-8'))
 items=data.setdefault('items',[]);known={x.get('url') for x in items};added=0;errors=[]
 now=dt.datetime.now(dt.timezone.utc)
 for category,queries in topics.items():
  for q in queries:
   try:
    url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q+' when:7d','hl':'en-US','gl':'US','ceid':'US:en'})
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=15) as r:root=ET.fromstring(r.read())
    for e in root.findall('./channel/item')[:8]:
     title=(e.findtext('title') or '').strip();link=(e.findtext('link') or '').strip()
     if not title or not link or link in known:continue
     try:date=email.utils.parsedate_to_datetime(e.findtext('pubDate') or '').date().isoformat()
     except (TypeError,ValueError,OverflowError):date='N/A'
     if date!='N/A' and not START<=date<=now.date().isoformat():continue
     items.append({'id':'TOPIC-'+hashlib.sha256(link.encode()).hexdigest()[:16],'category':category,'scope':'Bento','priority':'P3','title':title,'summary':'','source':(e.findtext('source') or 'Google News RSS').strip(),'date':date,'addedAt':now.isoformat(timespec='seconds'),'url':link,'type':'unverified','summaryStatus':'Source review required','impact':'','action':''})
     known.add(link);added+=1
   except Exception as ex:errors.append(f'{category}: {q[:32]}: {ex}')
 data['updated']=now.strftime('%Y-%m-%d %H:%M UTC | Public industry monitoring')
 datafile.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('New public industry headlines:',added,'Feed errors:',len(errors))
 for e in errors[:8]:print('WARNING',e)
if __name__=='__main__':main()
