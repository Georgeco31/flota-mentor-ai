import math
from unittest.mock import AsyncMock, MagicMock, patch
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.tools import calcular_costo_operativo, consultar_pronostico
from app.ingest import chunks
from pathlib import Path

def test_calculation():
    r = calcular_costo_operativo.invoke({'distancia_km':200,'rendimiento_km_l':5,'precio_usd_l':1,'otros_costos_usd':10})
    assert r['litros_estimados'] == 40 and r['total_usd'] == 50 and r['usd_por_km'] == .25

@pytest.mark.parametrize('distance', [0,-1,math.inf,math.nan])
def test_invalid_calculation(distance):
    assert 'error' in calcular_costo_operativo.invoke({'distancia_km':distance,'rendimiento_km_l':5,'precio_usd_l':1})

@pytest.mark.asyncio
async def test_location_rejected_without_network():
    assert 'error' in await consultar_pronostico.ainvoke({'ciudad':'http://localhost'})

def test_no_anonymous_access():
    with TestClient(app) as c:
        assert c.post('/api/conversations').status_code in (401,403)
        assert c.get('/api/conversations').status_code in (401,403)
        assert c.get('/api/conversations/00000000-0000-0000-0000-000000000001').status_code in (401,403)

def test_ingestion_stable():
    paths = list(Path('../data/library').glob('*.md'))
    assert paths
    for p in paths:
        assert chunks(p) == chunks(p)
        assert all(len(content)<=900 for _,content,_ in chunks(p))

@pytest.mark.asyncio
async def test_ownership_denied_before_checkpoint():
    from app.main import owned
    from fastapi import HTTPException
    pool = MagicMock(); conn=AsyncMock()
    pool.connection.return_value.__aenter__.return_value=conn
    cursor=AsyncMock();cursor.fetchone.return_value=None;conn.execute.return_value=cursor
    with patch('app.main.get_pool',return_value=pool):
        with pytest.raises(HTTPException) as err: await owned('foreign-thread','user-b')
        assert err.value.status_code == 404
        assert conn.execute.call_args.args[1] == ('foreign-thread','user-b')

@pytest.mark.asyncio
async def test_create_agent_with_simulated_model_calls_real_tool():
    from langchain.agents import create_agent
    from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
    from langchain_core.messages import AIMessage
    class ToolModel(FakeMessagesListChatModel):
        def bind_tools(self, tools, **kwargs): return self
    model=ToolModel(responses=[AIMessage(content='',tool_calls=[{'name':'calcular_costo_operativo','args':{'distancia_km':200,'rendimiento_km_l':5,'precio_usd_l':1},'id':'calc-1','type':'tool_call'}]),AIMessage(content='El gasto estimado es 40 USD.')])
    agent=create_agent(model,tools=[calcular_costo_operativo])
    result=await agent.ainvoke({'messages':[{'role':'user','content':'Calcula el viaje'}]})
    assert any(m.type=='tool' and '40' in m.content for m in result['messages'])
    assert result['messages'][-1].content == 'El gasto estimado es 40 USD.'

def test_history_normalizes_provider_blocks():
    from app.main import plain_text
    assert plain_text([{'type':'text','text':'Respuesta con fuente'},{'type':'thinking','text':'privado'}]) == 'Respuesta con fuente'
    assert plain_text('Historial') == 'Historial'

@pytest.mark.asyncio
async def test_graph_budget_allows_final_response_after_tool():
    from langchain.agents import create_agent
    from langchain.agents.middleware import ModelCallLimitMiddleware,ToolCallLimitMiddleware
    from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
    from langchain_core.messages import AIMessage
    class Model(FakeMessagesListChatModel):
        def bind_tools(self,tools,**kwargs):return self
    model=Model(responses=[AIMessage(content='',tool_calls=[{'name':'calcular_costo_operativo','args':{'distancia_km':200,'rendimiento_km_l':5,'precio_usd_l':1},'id':'budget-call','type':'tool_call'}]),AIMessage(content='40 USD')])
    agent=create_agent(model,tools=[calcular_costo_operativo],middleware=[ModelCallLimitMiddleware(run_limit=4,exit_behavior='error'),ToolCallLimitMiddleware(run_limit=3,exit_behavior='continue')])
    output=await agent.ainvoke({'messages':[{'role':'user','content':'Calcula'}]},{'recursion_limit':24})
    assert output['messages'][-1].content=='40 USD'
