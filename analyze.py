"""Evidence-limited public headline analysis. Requires OPENAI_API_KEY in GitHub Actions secrets."""
import datetime as dt
import json
import os
from pathlib import Path
from pydantic import BaseModel, Field
from openai import OpenAI

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data.json'
OUTPUT = ROOT / 'analysis.json'
MODEL = os.getenv('OPENAI_MODEL', 'gpt-6.2-sol')

class Finding(BaseModel):
    id: str
    priority: str
    confidence: str
    relevance: str
    business_impact: str
    opportunity_or_risk: str
    recommended_action: str
    verification_needed: str

class Briefing(BaseModel):
    executive_summary: str
    key_risks: list[str]
    key_opportunities: list[str]
    findings: list[Finding]


def main():
    if not os.getenv('OPENAI_API_KEY'):
        raise SystemExit('OPENAI_API_KEY missing. AI analysis was not run.')
    data = json.loads(DATA.read_text(encoding='utf-8'))
    items = data.get('items', [])
    # Only recent, unverified headlines. Do not spend money re-analyzing unchanged headlines.
    cutoff = (dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=14)).isoformat()
    candidates = [x for x in items if x.get('type') == 'unverified' and x.get('date','') >= cutoff]
    candidates = sorted(candidates, key=lambda x: (x.get('scope') != 'Bento', x.get('date','')), reverse=False)[:20]
    previous = json.loads(OUTPUT.read_text(encoding='utf-8')) if OUTPUT.exists() else {}
    previous_ids = {f.get('id') for f in previous.get('findings', [])}
    new = [x for x in candidates if x['id'] not in previous_ids]
    if not new:
        print('No new headlines to analyze; no paid API request.')
        return
    # Minimal factual inputs, all public; the model must not invent article content.
    payload = [{k:x.get(k) for k in ('id','title','source','date','url','category','scope')} for x in new]
    instructions = '''You are a market-intelligence analyst for Nitto Bento, a manufacturer of surface protection films and hygiene fastening components. Nitto Bento relevance outranks Nitto Global relevance. Analyze only the supplied PUBLIC RSS headline metadata. Do not assume you read the article or verified any claim. Never invent market prices, policy changes, dates, figures, customer names, or investment announcements. If the evidence is insufficient, say so and set confidence Low. Distinguish fact, possibility and recommended investigation. Use concise, professional English. Provide practical follow-ups for: competitors/new entrants, new products and applications, Türkiye exports/incentives/energy/tax, PE/naphtha/styrene, global economic effects and fairs/webinars. Priority is P1/P2/P3, but use P1 only for clearly material signals; prioritize Bento. Every finding must use an input id. No confidential company information.'''
    client = OpenAI(timeout=110, max_retries=1)
    response = client.responses.parse(
        model=MODEL,
        reasoning={'effort':'high'},
        input=[{'role':'system','content':instructions}, {'role':'user','content':json.dumps(payload, ensure_ascii=False)}],
        text_format=Briefing,
        max_output_tokens=7000,
    )
    result = response.output_parsed
    if result is None:
        raise RuntimeError('AI did not return a valid structured analysis; existing results preserved.')
    allowed = {x['id'] for x in new}
    findings = []
    for f in result.findings:
        if f.id not in allowed:
            continue
        d = f.model_dump()
        d['priority'] = d['priority'] if d['priority'] in ('P1','P2','P3') else 'P3'
        d['confidence'] = d['confidence'] if d['confidence'] in ('Low','Medium','High') else 'Low'
        findings.append(d)
    if not findings:
        raise RuntimeError('No valid input-linked findings; existing results preserved.')
    previous_findings = [f for f in previous.get('findings',[]) if f.get('id') not in {x['id'] for x in findings}]
    output = {'updated':dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
              'model':MODEL,'status':'AI headline assessment, not independent article verification',
              'executive_summary':result.executive_summary,
              'key_risks':result.key_risks[:5],
              'key_opportunities':result.key_opportunities[:5],
              'findings':(findings + previous_findings)[:80]}
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
    print(f'Analyzed {len(findings)} new public headlines. Model: {MODEL}')

if __name__ == '__main__':
    main()
