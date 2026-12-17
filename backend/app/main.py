"""API con identidad validada en Supabase y propiedad comprobada antes del checkpointer."""
import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager
from uuid import UUID, uuid4
import httpx
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from app.config import get_settings
from app.database import database
from app.agent import build_agent

settings = get_settings()
logger = logging.getLogger('flota')
security = HTTPBearer()

@asynccontextmanager
async def lifespan(app):
    app.state.pool = None
    if os.getenv('DATABASE_URL'):
        async with database() as pool:
            app.state.pool = pool
            yield
    else:
        yield

app = FastAPI(title='Flota Mentor AI', lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(CORSMiddleware, allow_origins=[os.getenv('FRONTEND_URL', 'http://localhost:3000')],
                   allow_methods=['GET', 'POST'], allow_headers=['Authorization', 'Content-Type'])

@app.get('/health')
def health():
    return {'status': 'ok'}

def chat_disabled():
    return JSONResponse(status_code=503, content={'code': 'AI_DISABLED_ZERO_BUDGET',
        'message': 'IA deshabilitada hasta verificar cuota gratuita y controles de acceso.'})

async def identity(credentials: HTTPAuthorizationCredentials = Depends(security)):
    url = os.getenv('SUPABASE_URL', '')
    key = os.getenv('SUPABASE_PUBLISHABLE_KEY', '')
    if not url or not key: raise HTTPException(503, 'Autenticación aún no configurada')
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(url + '/auth/v1/user', headers={'apikey': key, 'Authorization': 'Bearer ' + credentials.credentials})
        if r.status_code != 200: raise HTTPException(401, 'Sesión inválida o caducada')
        return str(UUID(r.json()['id']))
    except (httpx.HTTPError, ValueError, KeyError):
        raise HTTPException(503, 'No se pudo verificar la sesión') from None

def get_pool():
    pool = getattr(app.state, 'pool', None)
    if pool is None: raise HTTPException(503, 'Base de datos aún no configurada')
    return pool

async def owned(thread_id, user_id):
    async with get_pool().connection() as conn:
        row = await (await conn.execute('select id from public.conversations where id=%s and user_id=%s', (thread_id, user_id))).fetchone()
    if not row: raise HTTPException(404, 'Conversación no encontrada')

@app.get('/api/conversations')
async def conversations(user=Depends(identity)):
    async with get_pool().connection() as conn:
        return await (await conn.execute('select id,title,created_at from public.conversations where user_id=%s order by created_at desc limit 100', (user,))).fetchall()

@app.post('/api/conversations')
async def new_conversation(user=Depends(identity)):
    id_ = uuid4()
    async with get_pool().connection() as conn:
        await conn.execute('insert into public.conversations(id,user_id) values (%s,%s)', (id_,user))
    return {'id': str(id_), 'title': 'Nueva conversación'}

@app.get('/api/conversations/{thread_id}')
async def history(thread_id: UUID, user=Depends(identity)):
    await owned(thread_id, user)
    async with get_pool().connection() as conn:
        await conn.execute('set search_path to flota_private,public')
        checkpoint = await AsyncPostgresSaver(conn).aget_tuple({'configurable': {'thread_id': str(thread_id)}})
    messages = checkpoint.checkpoint.get('channel_values', {}).get('messages', []) if checkpoint else []
    return [{'role': 'user' if m.type == 'human' else 'assistant', 'content': m.content}
            for m in messages if m.type in ('human','ai') and m.content and not getattr(m,'tool_calls',None)]

class Chat(BaseModel):
    thread_id: UUID
    message: str = Field(min_length=1, max_length=4000)

@app.post('/api/chat')
async def chat(body: Chat, user=Depends(identity)):
    await owned(body.thread_id, user)
    if os.getenv('GOOGLE_FREE_TIER_VERIFIED') != 'true': return chat_disabled()
    pool = get_pool()
    async def stream():
        retrieved = []
        try:
            async with asyncio.timeout(90), pool.connection() as conn:
                await conn.execute('set search_path to flota_private,public')
                # Une seule ejecución por thread, incluso con múltiples procesos.
                lock = await (await conn.execute('select pg_try_advisory_lock(hashtextextended(%s,0)) as acquired', (str(body.thread_id),))).fetchone()
                if not lock['acquired']: raise RuntimeError('Conversación ocupada')
                try:
                    agent = build_agent(pool, AsyncPostgresSaver(conn), user, retrieved)
                    async for event in agent.astream_events({'messages':[{'role':'user','content':body.message}]},
                            {'configurable':{'thread_id':str(body.thread_id)}, 'recursion_limit':8}, version='v2'):
                        kind = event['event']
                        if kind == 'on_tool_start':
                            logger.info('tool_start name=%s', event['name'])
                            yield packet('tool', event['name'])
                        elif kind == 'on_chat_model_stream':
                            content = event['data']['chunk'].content
                            if isinstance(content, str) and content: yield packet('token', content)
                            elif isinstance(content, list):
                                for block in content:
                                    if isinstance(block, dict) and block.get('type') == 'text':
                                        yield packet('token', block.get('text', ''))
                    sources = {r['id']: r for r in retrieved}
                    yield packet('sources', list(sources.values()))
                    yield packet('done', True)
                finally:
                    await conn.execute('select pg_advisory_unlock(hashtextextended(%s,0))', (str(body.thread_id),))
        except Exception:
            # No guardar cuerpos ni excepciones del proveedor: pueden contener secretos.
            logger.warning('chat_execution_failed')
            yield packet('error', 'No se pudo completar la consulta. Puede existir un límite de cuota o conexión; no se reintentó automáticamente.')
    return StreamingResponse(stream(), media_type='text/event-stream', headers={'Cache-Control':'no-store','X-Accel-Buffering':'no'})

def packet(kind, data):
    return 'data: ' + json.dumps({'type':kind,'data':data}, ensure_ascii=False, default=str) + '\n\n'
