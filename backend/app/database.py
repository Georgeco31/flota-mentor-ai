import os
from contextlib import asynccontextmanager
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

@asynccontextmanager
async def database():
    url = os.getenv('DATABASE_URL', '')
    if not url or 'sslmode=require' not in url:
        raise RuntimeError('Se requiere PostgreSQL privado con sslmode=require')
    async with AsyncConnectionPool(url, min_size=1, max_size=4, open=False,
            kwargs={"autocommit": True, "prepare_threshold": None, "row_factory": dict_row}) as pool:
        yield pool

async def reserve(pool, user_id, kind):
    """Reserva antes de cada llamada; intentos fallidos también consumen presupuesto."""
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    limits = [(f'{kind}:day:{now:%Y-%m-%d}', 20),
              (f'{kind}:minute:{now:%Y-%m-%dT%H:%M}', 2),
              (f'{kind}:user:{user_id}:{now:%Y-%m-%d}', 5)]
    async with pool.connection() as conn:
        async with conn.transaction():
            await conn.execute("select pg_advisory_xact_lock(9911703)")
            for bucket, limit in limits:
                row = await (await conn.execute('select count from flota_private.usage where bucket=%s', (bucket,))).fetchone()
                if row and row['count'] >= limit:
                    raise RuntimeError('Cuota interna agotada')
            for bucket, _ in limits:
                await conn.execute('insert into flota_private.usage values (%s,1) on conflict(bucket) do update set count=usage.count+1', (bucket,))
