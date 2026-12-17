"""Continuación real sobre un hilo que ya contiene mensajes; una llamada LLM prevista."""
import asyncio,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import httpx
from complete_acceptance import send,BASE,AUTH,KEY
from app.config import get_settings
from app.database import database
async def main():
 get_settings();a=next(a for a in json.loads(Path('backend/.env.demo').read_text()) if a['label']=='aislamiento')
 async with database() as pool,httpx.AsyncClient(timeout=120) as c:
  async with pool.connection() as conn:
   used=await(await conn.execute('select count from flota_private.usage where bucket=%s',('llm:user:'+a['id']+':2026-12-17',))).fetchone()
  if used and used['count']>=5:raise SystemExit('Cuota de la cuenta agotada; no se reintenta')
  r=await c.post(AUTH+'/token?grant_type=password',headers={'apikey':KEY},json={'email':a['email'],'password':a['password']});r.raise_for_status();h={'Authorization':'Bearer '+r.json()['access_token']}
  r=await c.get(BASE+'/api/conversations',headers=h);r.raise_for_status()
  row=next(v for v in r.json() if 'pronóstico' in v['title'].lower());thread=row['id']
  r=await c.get(BASE+'/api/conversations/'+thread,headers=h);r.raise_for_status();before=r.json()
  assert len(before)>=2 and any(m['role']=='assistant' for m in before)
  result=await send(c,h,thread,'Resume en una sola frase el pronóstico para Manta que obtuvimos antes en esta conversación. Usa el historial y no vuelvas a consultar herramientas.')
  r=await c.get(BASE+'/api/conversations/'+thread,headers=h);r.raise_for_status();after=r.json()
 report=json.loads(Path('docs/acceptance-extension.json').read_text())
 report['checks'][0]['passed']=False;report['checks'][0]['reason']='El selector inicial eligió un hilo vacío; no acredita continuación.'
 report['continuation_corrected']={**result,'messages_before':len(before),'messages_after':len(after),'previous_messages_unchanged':after[:len(before)]==before}
 report['checks'].append({'test':'Cuenta B continúa un hilo meteorológico previamente persistido','passed':len(after)>=len(before)+2 and after[:len(before)]==before and result['done'] and not result['tools'] and any(w in result['answer'].lower() for w in ['lluv','precip','temperatura']),'messages_before':len(before),'messages_after':len(after)})
 Path('docs/acceptance-extension.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'checks':report['checks'],'answer':result['answer']},ensure_ascii=False))
asyncio.run(main())
