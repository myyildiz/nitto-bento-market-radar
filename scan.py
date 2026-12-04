"""Public RSS monitoring; no AI reasoning claim. Optional OPENAI_API_KEY enables AI classification."""
import os,json,datetime,urllib.request,urllib.parse,xml.etree.ElementTree as ET, pathlib,re,hashlib
P=pathlib.Path(__file__).parent; path=P/'data.json'; data=json.loads(path.read_text(encoding='utf-8')); existing=data['items']; seen={x['url'] for x in existing}
feeds=[('Rakipler & Yeni Girişler','Bento','Novacel POLIFILM protective film competitor'),('Rakipler & Yeni Girişler','Bento','APLIX Lohmann Koester diaper fastening'),('Ürün & Uygulama','Bento','fiber laser protective film industrial tape innovation'),('Türkiye · İhracat & Teşvik','Bento','Türkiye ihracat yatırım teşvikleri'),('Türkiye · Enerji & Vergi','Bento','Türkiye elektrik sanayi tarifesi vergi Resmi Gazete'),('PE · Nafta · Stiren','Bento','polyethylene naphtha styrene monomer price'),('Küresel Ekonomi','Global','global manufacturing shipping petrochemical outlook'),('Webinar & Fuar','Bento','EuroBLECH EDANA trade fair webinar')]
for category,scope,query in feeds:
 try:
  url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':query+' when:7d','hl':'en','gl':'US','ceid':'US:en'})
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 NittoBentoRadar/1.0'})
  xml=urllib.request.urlopen(req,timeout=20).read(); root=ET.fromstring(xml)
  for item in root.findall('.//item')[:8]:
   title=(item.findtext('title') or '').strip(); link=(item.findtext('link') or '').strip(); pub=item.findtext('pubDate') or ''
   if not title or not link or link in seen:continue
   try:date=datetime.datetime.strptime(pub[:25],'%a, %d %b %Y %H:%M:%S').strftime('%Y-%m-%d')
   except ValueError:date=datetime.date.today().isoformat()
   source=(item.findtext('source') or 'Google News RSS').strip(); pri='P2' if scope=='Bento' else 'P3'
   existing.append(dict(id=hashlib.sha1(link.encode()).hexdigest()[:12],category=category,scope=scope,priority=pri,title=title,summary='Otomatik RSS başlık kaydı; içerik ve iş etkisi henüz editoryal olarak doğrulanmadı.',impact='Nitto Bento ürünleriyle bağlantı kontrol edilmeli.' if scope=='Bento' else 'Nitto Global açısından önem kontrol edilmeli.',action='Orijinal yayını aç, tarihi ve iddiayı doğrula.',source=source,date=date,url=link,type='unverified'))
   seen.add(link)
 except Exception as e:print('Feed failed',category,str(e))
# Avoid endlessly accumulating old RSS records.
cutoff=(datetime.date.today()-datetime.timedelta(days=60)).isoformat()
existing=[x for x in existing if x.get('type')!='unverified' or x.get('date','')>=cutoff]
data['items']=existing;data['updated']=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC · RSS taraması (AI Think Deeper değildir)')
path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('Records:',len(existing))
