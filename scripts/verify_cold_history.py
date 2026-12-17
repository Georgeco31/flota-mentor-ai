"""Comprueba el hilo existente después de la reactivación, sin llamar al LLM."""
import asyncio,json
from pathlib import Path
import httpx
from complete_acceptance import AUTH,BASE,KEY
async def main():
 report=json.loads(Path('docs/cold-start.json').read_text())
 if report.get('http')!=200:raise SystemExit('La sonda no confirmó disponibilidad; no se afirma recuperación')
 a=next(a for a in json.loads(Path('backend/.env.demo').read_text()) if a['label']=='aislamiento')
 async with httpx.AsyncClient(timeout=40) as c:
  r=await c.post(AUTH+'/token?grant_type=password',headers={'apikey':KEY},json={'email':a['email'],'password':a['password']});r.raise_for_status();h={'Authorization':'Bearer '+r.json()['access_token']}
  r=await c.get(BASE+'/api/conversations',headers=h);r.raise_for_status();thread=next(t['id'] for t in r.json() if 'pronóstico' in t['title'].lower())
  r=await c.get(BASE+'/api/conversations/'+thread,headers=h);r.raise_for_status();history=r.json()
 expected=json.loads(Path('docs/acceptance-extension.json').read_text())['continuation_corrected']['answer']
 report['history_after_reactivation']={'messages':len(history),'passed':len(history)>=4 and history[-1]['content']==expected,'llm_calls':0}
 Path('docs/cold-start.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report['history_after_reactivation']))
asyncio.run(main())
