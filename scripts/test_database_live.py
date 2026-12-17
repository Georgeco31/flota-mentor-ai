import asyncio,json,sys,os
from pathlib import Path
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.config import get_settings
from app.database import database
from app.agent import build_agent
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langchain_core.messages import HumanMessage

async def main():
 get_settings();report={'date':'2026-12-17','scope':'PostgreSQL remoto real; ejecución local'}
 thread='probe-'+str(uuid4())
 async with database() as pool:
  async with pool.connection() as conn:
   await conn.execute('set search_path to flota_private,public')
   saver=AsyncPostgresSaver(conn)
   config={'configurable':{'thread_id':thread,'checkpoint_ns':''}}
   checkpoint={'v':4,'id':str(uuid4()),'ts':'2026-12-17T00:00:00+00:00','channel_values':{'messages':[HumanMessage(content='Prueba técnica sin datos personales')]},'channel_versions':{'messages':'1'},'versions_seen':{},'pending_sends':[]}
   await saver.aput(config,checkpoint,{'source':'input','step':0,'parents':{}},{'messages':'1'})
 async with database() as pool:
  async with pool.connection() as conn:
   await conn.execute('set search_path to flota_private,public')
   saver=AsyncPostgresSaver(conn)
   restored=await saver.aget_tuple(config)
   report['checkpoint_recovered_new_pool']=bool(restored and restored.checkpoint['channel_values']['messages'])
   retrieved=[]
   agent=build_agent(pool,saver,'live-local-probe',retrieved)
   try:
    result=await agent.ainvoke({'messages':[{'role':'user','content':'Consulta buscar_conocimiento_tecnico una sola vez: ¿qué reviso antes de salir de viaje? Resume y cita los pasajes.'}]},{'configurable':{'thread_id':str(uuid4())},'recursion_limit':10})
    report['tool_calls']=[c['name'] for m in result['messages'] for c in getattr(m,'tool_calls',[])]
    report['retrieved_ids']=[r['id'] for r in retrieved]
    report['response']=result['messages'][-1].content
   except Exception as e:report['agent_error_type']=type(e).__name__
 Path('docs/database-live-test.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+'\n')
 print(json.dumps(report,ensure_ascii=False,default=str))
asyncio.run(main())
