/* Application Follow-up quality gate: suppress finance, IPO and unrelated consumer reviews. */
window.radarApplicationRelevant=function(r){
 const title=String(r.title||'');const body=String(r.summary||'');
 const bad=/\b(IPO|initial public offering|stock|shares|share price|stock market|investors?|dividend|equity|price target|earnings|market cap|analyst rating|cookware review|cutting board review|best pans)\b/i;
 const good=/\b(diaper|incontinence|feminine hygiene|sanitary pad|nonwoven|closure tape|fasten|protective film|surface protection|laser cutting|stainless steel|alumini?um profile|PVC profile|facade|composite panel|carton seal|packaging tape|converting line|manufacturing capacity|production line|factory|plant expansion|product launch|new product|hygiene production|recyclable packaging)\b/i;
 return !bad.test(title)&&good.test(title+' '+body);
};
