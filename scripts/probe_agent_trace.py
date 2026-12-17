import asyncio,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.config import get_settings
from app.tools import calcular_costo_operativo
from app.prompt import SYSTEM_PROMPT
from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware,ToolCallLimitMiddleware
from langchain_google_genai import ChatGoogleGenerativeAI

async def main():
 settings=get_settings();report={'date':'2026-12-17','scope':'real local, sin checkpointer','events':[]}
 model=ChatGoogleGenerativeAI(model=settings.llm_model,google_api_key=settings.google_api_key,max_output_tokens=512,max_retries=0,timeout=30)
 agent=create_agent(model,tools=[calcular_costo_operativo],system_prompt=SYSTEM_PROMPT+' Después de obtener el resultado de una herramienta, responde con ese resultado. No repitas una operación que ya terminó.',middleware=[ModelCallLimitMiddleware(run_limit=2,exit_behavior='end'),ToolCallLimitMiddleware(run_limit=1,exit_behavior='continue')])
 try:
  async for event in agent.astream_events({'messages':[{'role':'user','content':'Calcula 200 km a 5 km/l y 1 USD/l, otros costos 10 USD. Usa la calculadora una sola vez.'}]},{'recursion_limit':12},version='v2'):
   if event['event']=='on_tool_start':report['events'].append({'type':'tool_start','name':event['name']})
   if event['event']=='on_tool_end':report['events'].append({'type':'tool_end','name':event['name'],'result':str(event['data']['output'])})
   if event['event']=='on_chat_model_end':
    output=event['data']['output'];report['events'].append({'type':'model_end','content':output.content,'tool_calls':getattr(output,'tool_calls',[])})
 except Exception as e:report['error_type']=type(e).__name__
 Path('docs/agent-trace.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False))
asyncio.run(main())
