import asyncio
from pathlib import Path
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from app.config import load_local_env
from app.database import database

async def main():
    load_local_env()
    async with database() as pool:
        async with pool.connection() as conn:
            await conn.execute(Path(__file__).resolve().parents[1].joinpath('migrations/001_core.sql').read_text(), prepare=False)
            await conn.execute(Path(__file__).resolve().parents[1].joinpath('migrations/002_evidence.sql').read_text(), prepare=False)
            await conn.execute('set search_path to flota_private,public')
            await AsyncPostgresSaver(conn).setup()
            for table in ('checkpoints','checkpoint_blobs','checkpoint_writes','checkpoint_migrations'):
                await conn.execute(f'alter table flota_private.{table} enable row level security')
                await conn.execute(f'revoke all on flota_private.{table} from public,anon,authenticated')
if __name__ == '__main__': asyncio.run(main())
