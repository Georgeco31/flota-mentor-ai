"""Bloqueo concurrente y controles HTTP reales sin llamadas al proveedor."""
import asyncio,json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import httpx
from app.config import get_settings
from app.database import database
from complete_acceptance import AUTH,BASE,KEY
async def main():
 get_settings();a=next(a for a in json.loads(Path('backend/.env.demo').read_text()) if a['label']=='aislamiento');checks=[]
 async with database() as pool,httpx.AsyncClient(timeout=45) as c:
  r=await c.post(AUTH+'/token?grant_type=password',headers={'apikey':KEY},json={'email':a['email'],'password':a['password']});r.raise_for_status();h={'Authorization':'Bearer '+r.json()['access_token']}
  r=await c.get(BASE+'/api/conversations',headers=h);r.raise_for_status();thread=r.json()[0]['id']
  async with pool.connection() as conn:
   before=await(await conn.execute("select bucket,count from flota_private.usage where bucket like '%%:day:%%' order by bucket")).fetchall()
   await conn.execute('select pg_advisory_lock(hashtextextended(%s,0))',(thread,))
   try:
    t=time.perf_counter();r=await c.post(BASE+'/api/chat',headers=h,json={'thread_id':thread,'message':'Prueba de exclusión concurrente; no ejecutar el modelo.'});events=[json.loads(line[6:]) for line in r.text.splitlines() if line.startswith('data: ')]
    checks.append(dict(test='Hilo ocupado se rechaza antes de invocar el modelo',passed=r.status_code==200 and any(e['type']=='error' for e in events) and not any(e['type'] in ('token','tool') for e in events),seconds=round(time.perf_counter()-t,3)))
   finally:await conn.execute('select pg_advisory_unlock(hashtextextended(%s,0))',(thread,))
   after=await(await conn.execute("select bucket,count from flota_private.usage where bucket like '%%:day:%%' order by bucket")).fetchall()
   checks.append(dict(test='Rechazo concurrente no consume cuota externa',passed=before==after))
  r=await c.post(BASE+'/api/chat',headers=h,json={'thread_id':thread,'message':'x'*4001});checks.append(dict(test='Entrada de más de 4000 caracteres rechazada',passed=r.status_code==422,http=r.status_code))
  r=await c.options(BASE+'/api/chat',headers={'Origin':'https://untrusted.invalid','Access-Control-Request-Method':'POST'});checks.append(dict(test='CORS rechaza un origen no autorizado',passed=r.status_code==400 and 'access-control-allow-origin' not in r.headers,http=r.status_code))
  r=await c.get(BASE+'/api/conversations',headers={'Authorization':'Bearer invalid'});checks.append(dict(test='Token manipulado no permite listar conversaciones',passed=r.status_code==401,http=r.status_code))
  r=await c.get(BASE+'/api/conversations');checks.append(dict(test='Solicitud anónima rechazada',passed=r.status_code in (401,403),http=r.status_code))
 report=dict(date='2026-12-17',checks=checks,external_model_calls=0)
 Path('docs/runtime-controls.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False))
asyncio.run(main())
