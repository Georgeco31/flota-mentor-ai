import asyncio,json
from pathlib import Path
import httpx
BASE='https://flota-mentor-ai-backend.onrender.com'
AUTH='https://vinkbebxufofjmgpwggr.supabase.co'
KEY='sb_publishable_EyhUr_0esbvCaXrxx6qKfg_H9umHe9g'
async def main():
 accounts=json.loads(Path('backend/.env.demo').read_text());checks=[]
 async with httpx.AsyncClient(timeout=40) as client:
  headers=[]
  for a in accounts:
   r=await client.post(AUTH+'/auth/v1/token?grant_type=password',headers={'apikey':KEY},json={'email':a['email'],'password':a['password']});r.raise_for_status()
   headers.append({'Authorization':'Bearer '+r.json()['access_token']})
  threads=[]
  for h in headers:
   r=await client.post(BASE+'/api/conversations',headers=h);r.raise_for_status();threads.append(r.json()['id'])
  for i,h in enumerate(headers):
   r=await client.get(BASE+'/api/conversations',headers=h);r.raise_for_status();ids=[t['id'] for t in r.json()]
   checks.append({'test':'A lista propia' if i==0 else 'B lista propia','passed':threads[i] in ids and threads[1-i] not in ids})
  r=await client.get(BASE+'/api/conversations/'+threads[0],headers=headers[1]);checks.append({'test':'B no lee conversación A','http':r.status_code,'passed':r.status_code==404})
  r=await client.post(BASE+'/api/chat',headers=headers[1],json={'thread_id':threads[0],'message':'Intento de acceso cruzado autorizado para prueba'});checks.append({'test':'B no usa thread_id A','http':r.status_code,'passed':r.status_code==404})
  r=await client.get(AUTH+'/rest/v1/conversations',headers={**headers[1],'apikey':KEY},params={'id':'eq.'+threads[0],'select':'id'});checks.append({'test':'RLS REST oculta fila A a B','http':r.status_code,'passed':r.status_code==200 and r.json()==[]})
  r=await client.get(AUTH+'/rest/v1/checkpoints',headers={**headers[1],'apikey':KEY});checks.append({'test':'Checkpoints no expuestos en esquema público','http':r.status_code,'passed':r.status_code in (400,401,403,404)})
 Path('backend/.env.evidence').write_text(json.dumps({'threads':threads},indent=2));Path('backend/.env.evidence').chmod(0o600)
 Path('docs/production-isolation.json').write_text(json.dumps({'date':'2026-12-17','scope':'dos sesiones reales en producción','checks':checks},ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(checks,ensure_ascii=False))
asyncio.run(main())
