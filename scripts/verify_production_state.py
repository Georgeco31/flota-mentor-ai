import asyncio,json,sys,re
from pathlib import Path
import httpx
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.config import get_settings
from app.database import database
async def main():
 get_settings();accounts=json.loads(Path('backend/.env.demo').read_text());checks=[]
 async with database() as pool:
  async with pool.connection() as conn:
   rows=await(await conn.execute('select id,title from public.conversations where user_id=%s order by created_at desc',(accounts[0]['id'],))).fetchall()
   if not rows:return
   thread=rows[0]['id']
 async with httpx.AsyncClient(timeout=30) as client:
  r=await client.post('https://vinkbebxufofjmgpwggr.supabase.co/auth/v1/token?grant_type=password',headers={'apikey':'sb_publishable_EyhUr_0esbvCaXrxx6qKfg_H9umHe9g'},json={'email':accounts[0]['email'],'password':accounts[0]['password']});r.raise_for_status();h={'Authorization':'Bearer '+r.json()['access_token']}
  r=await client.get('https://flota-mentor-ai-backend.onrender.com/api/conversations/'+str(thread),headers=h);r.raise_for_status();messages=r.json()
  checks.append({'test':'Historial real recuperable por API autenticada','passed':len(messages)>=2,'messages':len(messages)})
  source_ids={s['id'] for m in messages for s in m.get('sources',[])}
  checks.append({'test':'Fuentes persistentes recuperadas','passed':bool(source_ids),'source_count':len(source_ids)})
  response='\n'.join(m['content'] for m in messages if m['role']=='assistant')
  checks.append({'test':'Cita corresponde a pasaje recuperado','passed':bool(source_ids) and bool(re.findall(r'\b[a-f0-9]{64}\b',response)) and set(re.findall(r'\b[a-f0-9]{64}\b',response)).issubset(source_ids)})
 report={'date':'2026-12-17','checks':checks,'public_sample':messages}
 Path('docs/production-chat-tests.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(checks,ensure_ascii=False))
asyncio.run(main())
