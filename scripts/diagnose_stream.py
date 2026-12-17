import asyncio,sys
from pathlib import Path
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.config import get_settings
from app.database import database
from app.agent import build_agent
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
async def main():
 get_settings()
 async with database() as pool:
  async with pool.connection() as conn:
   await conn.execute('set search_path to flota_private,public')
   agent=build_agent(pool,AsyncPostgresSaver(conn),'diagnose-stream',[])
   try:
    async for e in agent.astream_events({'messages':[{'role':'user','content':'Usa buscar_conocimiento_tecnico una vez para inspección previa al viaje. Responde brevemente con citas.'}]},{'configurable':{'thread_id':str(uuid4())},'recursion_limit':24},version='v2'):
     if e['event'] in ['on_tool_start','on_chat_model_end','on_chain_end']:print(e['event'],e['name'])
    print('Streaming OK')
   except Exception as e:
    import traceback
    print('Error type:',type(e).__name__)
    for frame in traceback.extract_tb(e.__traceback__)[-5:]:print(Path(frame.filename).name,frame.lineno,frame.name)
asyncio.run(main())
