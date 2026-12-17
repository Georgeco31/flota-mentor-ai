import os
from langchain.agents import create_agent
from langchain.agents.middleware import wrap_model_call, ModelCallLimitMiddleware, ToolCallLimitMiddleware
from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from app.database import reserve
from app.prompt import SYSTEM_PROMPT
from app.tools import consultar_pronostico, calcular_costo_operativo


def build_agent(pool, saver, user_id, retrieved):
    embeddings = GoogleGenerativeAIEmbeddings(model='models/gemini-embedding-001', output_dimensionality=768)

    @tool
    async def buscar_conocimiento_tecnico(consulta: str) -> list[dict]:
        """Recupera hasta cuatro pasajes auténticos de PostgreSQL pgvector con IDs y fuentes."""
        await reserve(pool, user_id, 'embedding')
        vector = await embeddings.aembed_query(consulta[:2000])
        async with pool.connection() as conn:
            rows = await (await conn.execute('select id, content, metadata, 1-(embedding <=> %s::vector) as similarity from flota_private.chunks order by embedding <=> %s::vector limit 4', (str(vector), str(vector)))).fetchall()
        rows = [r for r in rows if r['similarity'] >= 0.45]
        retrieved.extend(rows)
        return rows

    @wrap_model_call
    async def budget(request, handler):
        await reserve(pool, user_id, 'llm')
        return await handler(request)

    model = ChatGoogleGenerativeAI(model=os.getenv('GEMINI_LLM_MODEL', 'gemini-3.5-flash-lite'),
            max_output_tokens=512, max_retries=0, timeout=30)
    return create_agent(model=model, tools=[buscar_conocimiento_tecnico, consultar_pronostico,
            calcular_costo_operativo], system_prompt=SYSTEM_PROMPT, checkpointer=saver, middleware=[budget, ModelCallLimitMiddleware(run_limit=4, exit_behavior='error'), ToolCallLimitMiddleware(run_limit=3, exit_behavior='continue')])
