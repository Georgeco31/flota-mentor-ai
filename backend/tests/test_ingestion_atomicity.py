"""Un proveedor incompleto no debe borrar el índice documental vigente."""
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock,MagicMock,patch
import pytest
from app.ingest import main

@pytest.mark.asyncio
async def test_invalid_embedding_batch_preserves_previous_index(monkeypatch):
    monkeypatch.setenv('GOOGLE_FREE_TIER_VERIFIED','true')
    pool=MagicMock();conn=AsyncMock();cursor=AsyncMock()
    cursor.fetchall.return_value=[];conn.execute.return_value=cursor
    pool.connection.return_value.__aenter__.return_value=conn
    @asynccontextmanager
    async def fake_database():yield pool
    embed=MagicMock();embed.aembed_documents=AsyncMock(return_value=[[0.0]])
    with patch('app.ingest.database',fake_database),patch('app.ingest.reserve',new=AsyncMock()) as reserve,patch('langchain_google_genai.GoogleGenerativeAIEmbeddings',return_value=embed):
        with pytest.raises(RuntimeError,match='se conserva el índice anterior'):
            await main(False)
    reserve.assert_awaited_once()
    assert not any('delete' in call.args[0].lower() or 'insert' in call.args[0].lower() for call in conn.execute.call_args_list)

@pytest.mark.asyncio
async def test_metadata_change_does_not_reembed_unchanged_text(monkeypatch):
    from pathlib import Path
    from app.ingest import chunks
    monkeypatch.setenv('GOOGLE_FREE_TIER_VERIFIED','true')
    pool=MagicMock();conn=AsyncMock();conn.transaction=MagicMock();pool.connection.return_value.__aenter__.return_value=conn
    paths={p.stem:p for p in Path('../data/library').glob('*.md')}
    async def execute(sql,args):
        cursor=AsyncMock()
        if sql.startswith('select'):
            parts=chunks(paths[args[0]])
            rows=[{'id':id_,'metadata':dict(meta)} for id_,_,meta in parts]
            if args[0]=='hino':rows[0]['metadata']['title']='Título anterior'
            cursor.fetchall.return_value=rows
        return cursor
    conn.execute.side_effect=execute
    @asynccontextmanager
    async def fake_database():yield pool
    embed=MagicMock();embed.aembed_documents=AsyncMock()
    with patch('app.ingest.database',fake_database),patch('app.ingest.reserve',new=AsyncMock()) as reserve,patch('langchain_google_genai.GoogleGenerativeAIEmbeddings',return_value=embed):
        await main(False)
    reserve.assert_not_awaited();embed.aembed_documents.assert_not_awaited()
    updates=[call for call in conn.execute.call_args_list if call.args[0].startswith('update')]
    assert len(updates)==1
    assert updates[0].args[1][0].obj['title']==chunks(paths['hino'])[0][2]['title']
    assert not any(call.args[0].startswith('delete') for call in conn.execute.call_args_list)
