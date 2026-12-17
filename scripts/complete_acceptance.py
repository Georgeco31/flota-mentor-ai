"""Pruebas limitadas por API publicada, sin imprimir identidades ni credenciales."""
import asyncio,json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.config import get_settings
from app.database import database
BASE='https://flota-mentor-ai-backend.onrender.com'
AUTH='https://vinkbebxufofjmgpwggr.supabase.co/auth/v1'
KEY='sb_publishable_EyhUr_0esbvCaXrxx6qKfg_H9umHe9g'
async def send(c,h,thread,message):
 start=time.perf_counter();first=None;events=[]
 async with c.stream('POST',BASE+'/api/chat',headers=h,json={'thread_id':str(thread),'message':message}) as r:
  r.raise_for_status()
  async for line in r.aiter_lines():
   if line.startswith('data: '):
    event=json.loads(line[6:]);events.append(event)
    if first is None and event['type']=='token':first=round(time.perf_counter()-start,3)
 return dict(seconds=round(time.perf_counter()-start,3),first_token_seconds=first,tools=[e['data'] for e in events if e['type']=='tool'],answer=''.join(e['data'] for e in events if e['type']=='token'),sources=[s for e in events if e['type']=='sources' for s in e['data']],done=any(e['type']=='done' for e in events),controlled_error=any(e['type']=='error' for e in events))
async def main():
 get_settings();accounts=json.loads(Path('backend/.env.demo').read_text());report={'date':'2026-12-17','mode':'API pública con las dos cuentas reales existentes','checks':[]}
 async with database() as pool,httpx.AsyncClient(timeout=120) as c:
  headers={}
  for a in accounts:
   r=await c.post(AUTH+'/token?grant_type=password',headers={'apikey':KEY},json={'email':a['email'],'password':a['password']});r.raise_for_status();headers[a['label']]={'Authorization':'Bearer '+r.json()['access_token']}
  async with pool.connection() as conn:
   for a in accounts:
    row=await(await conn.execute('select count from flota_private.usage where bucket=%s',('llm:user:'+a['id']+':2026-12-17',))).fetchone()
    report[a['label']+'_llm_used_before']=row['count'] if row else 0
  Path('docs/acceptance-extension.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
  if '--inspect' in sys.argv:print(json.dumps(report));return
  t=time.perf_counter();health=await c.get(BASE+'/health');report['health_probe']={'http':health.status_code,'seconds':round(time.perf_counter()-t,3),'cold_start_confirmed':False}
  if report['aislamiento_llm_used_before']>3 or report['docente_llm_used_before']>4:raise SystemExit('Presupuesto por cuenta insuficiente; no se ejecutan llamadas')
  r=await c.post(BASE+'/api/conversations',headers=headers['aislamiento']);r.raise_for_status();thread=r.json()['id']
  private=Path('backend/.env.acceptance');private.write_text(json.dumps({'thread':thread}));private.chmod(0o600)
  report['brands_and_missing_part']=await send(c,headers['aislamiento'],thread,'Consulta una sola vez buscar_conocimiento_tecnico para comparar identificación Chevrolet NPR NQR FTR, Hino DUTRO CITY y JAC K7 HFC4260 manual. Responde máximo 220 palabras con tres apartados: qué datos tienes para cada marca y su alcance, citando solo IDs recuperados. Además, ¿puedes darme el número exacto del filtro de aceite de mi camión sin año, VIN ni motor? No inventes compatibilidad.')
  from datetime import datetime,timezone
  now=datetime.now(timezone.utc)
  async with pool.connection() as conn:
   minute=await(await conn.execute('select count from flota_private.usage where bucket=%s',(f'llm:minute:{now:%Y-%m-%dT%H:%M}',))).fetchone()
  if minute and minute['count']>=2:
   await asyncio.sleep(60-now.second-now.microsecond/1000000+0.1)
  r=await c.get(BASE+'/api/conversations',headers=headers['docente']);r.raise_for_status()
  thread_a=None;before=[]
  for candidate in r.json():
   r=await c.get(BASE+'/api/conversations/'+candidate['id'],headers=headers['docente']);r.raise_for_status()
   history=r.json()
   if len(history)>=2 and any(m.get('sources') for m in history):
    thread_a=candidate['id'];before=history;break
  if thread_a is None:raise RuntimeError('No hay historial previo con fuentes; no se consume una llamada')
  report['continuation']=await send(c,headers['docente'],thread_a,'Continúa nuestra conversación anterior: resume en una sola frase el tema que ya consulté. No consultes herramientas ni agregues datos nuevos.')
  r=await c.get(BASE+'/api/conversations/'+str(thread_a),headers=headers['docente']);after=r.json()
  report['checks'].append({'test':'Usuario A continúa su conversación previa y conserva mensajes','passed':report['continuation']['done'] and len(before)>=2 and after[:len(before)]==before and len(after)>=len(before)+2,'messages_before':len(before),'messages_after':len(after)})
  async with pool.connection() as conn:
   row=await(await conn.execute('select count from flota_private.usage where bucket=%s',('llm:user:'+accounts[0]['id']+':2026-12-17',))).fetchone()
  if row and row['count']>=5:
   report['quota_exhaustion']=await send(c,headers['docente'],thread_a,'Prueba del límite interno: responde hola.')
   async with pool.connection() as conn:
    after_count=await(await conn.execute('select count from flota_private.usage where bucket=%s',('llm:user:'+accounts[0]['id']+':2026-12-17',))).fetchone()
   report['checks'].append({'test':'Cuota real agotada rechaza sin enviar otra llamada LLM','passed':report['quota_exhaustion']['controlled_error'] and after_count==row})
  Path('docs/acceptance-extension.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
  print(json.dumps({'checks':report['checks'],'brands_done':report['brands_and_missing_part']['done'],'tools':report['brands_and_missing_part']['tools']},ensure_ascii=False))
if __name__=='__main__':
 import httpx
 asyncio.run(main())
