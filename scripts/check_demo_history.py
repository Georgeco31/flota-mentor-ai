import asyncio,json,sys,hashlib
from pathlib import Path
import httpx
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.config import get_settings
from app.database import database
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
async def main():
 get_settings();accounts=json.loads(Path('backend/.env.demo').read_text());report={'date':'2026-12-17','checks':[],'histories':{}}
 async with database() as pool, httpx.AsyncClient(timeout=40) as client:
  for account in accounts:
   async with pool.connection() as conn:
    row=await(await conn.execute('select id from public.conversations where user_id=%s order by created_at desc limit 1',(account['id'],))).fetchone()
    thread=str(row['id']);await conn.execute('set search_path to flota_private,public')
    state=await AsyncPostgresSaver(conn).aget_tuple({'configurable':{'thread_id':thread}})
    messages=state.checkpoint['channel_values']['messages'];tools=[m.name for m in messages if m.type=='tool']
   r=await client.post('https://vinkbebxufofjmgpwggr.supabase.co/auth/v1/token?grant_type=password',headers={'apikey':'sb_publishable_EyhUr_0esbvCaXrxx6qKfg_H9umHe9g'},json={'email':account['email'],'password':account['password']});r.raise_for_status()
   r=await client.get('https://flota-mentor-ai-backend.onrender.com/api/conversations/'+thread,headers={'Authorization':'Bearer '+r.json()['access_token']});r.raise_for_status();history=r.json()
   report['checks'].append({'test':account['label']+' historial y tool call real','passed':len(history)>=2 and bool(tools),'tools':tools,'messages':len(history)})
   report['histories'][account['label']]=hashlib.sha256(json.dumps(history,sort_keys=True).encode()).hexdigest()
   if account['label']=='aislamiento':
    for m in messages:
     if m.type=='tool' and m.name=='consultar_pronostico':
      try:report['weather_tool_output']=json.loads(m.content)
      except (TypeError,ValueError):pass
 old=Path('docs/checkpoint-before-restart.json')
 if '--after' in sys.argv:
  before=json.loads(old.read_text());report['checks'].append({'test':'Historial idéntico tras reiniciar backend mediante redespliegue','passed':before['histories']==report['histories']})
  Path('docs/checkpoint-after-restart.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 else:old.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(report['checks'],ensure_ascii=False))
asyncio.run(main())
