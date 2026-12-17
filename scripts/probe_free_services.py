"""Prueba única autorizada tras verificar Free Tier en AI Studio. Máximo 3 llamadas LLM."""
import asyncio, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.config import get_settings
from app.tools import calcular_costo_operativo, consultar_pronostico
from app.prompt import SYSTEM_PROMPT
from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

async def main():
    settings=get_settings()
    model=ChatGoogleGenerativeAI(model=settings.llm_model,google_api_key=settings.google_api_key,max_output_tokens=512,max_retries=0,timeout=30)
    agent=create_agent(model, tools=[calcular_costo_operativo],system_prompt=SYSTEM_PROMPT,
            middleware=[ModelCallLimitMiddleware(run_limit=3,exit_behavior='error')])
    report={'date':'2026-12-17','scope':'real local; sin PostgreSQL ni despliegue'}
    try:
        result=await agent.ainvoke({'messages':[{'role':'user','content':'Usa calcular_costo_operativo para 200 km, rendimiento 5 km/l, precio 1 USD/l y otros costos 10 USD.'}]}, {'recursion_limit':6})
        report['tool_calls']=[call['name'] for m in result['messages'] for call in getattr(m,'tool_calls',[])]
        report['calculator_tool_result']=[m.content for m in result['messages'] if m.type=='tool']
        report['llm_response']=result['messages'][-1].content
    except Exception as e: report['llm_error_type']=type(e).__name__
    report['previous_probe']='free-probe.json'
    path=Path(__file__).resolve().parents[1]/'docs/llm-probe.json'
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))
asyncio.run(main())
