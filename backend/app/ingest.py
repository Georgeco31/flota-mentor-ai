"""Ingesta idempotente de documentos originales; sin descargas ni llamadas en modo --dry-run."""
import argparse
import asyncio
import hashlib
import json
import os
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from psycopg.types.json import Jsonb
from app.config import load_local_env
from app.database import database, reserve

def chunks(path):
    from pypdf import PdfReader
    text = '\n'.join(p.extract_text() or '' for p in PdfReader(path).pages) if path.suffix == '.pdf' else path.read_text()
    text = '\n'.join(line.rstrip() for line in text.replace('\r\n', '\n').splitlines()).strip()
    metadata = json.loads(path.with_suffix('.json').read_text())
    version = hashlib.sha256(text.encode()).hexdigest()
    splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=150,
            separators=['\n## ', '\n\n', '\n', '. ', ' ', ''])
    return [(hashlib.sha256(f'{path.stem}:{version}:{i}'.encode()).hexdigest(), part,
             {**metadata, 'hash': version, 'section': part.splitlines()[0]})
            for i, part in enumerate(splitter.split_text(text))]

async def main(dry_run):
    load_local_env()
    paths = sorted((Path(__file__).resolve().parents[2] / 'data/library').glob('*.md'))
    if dry_run:
        print(json.dumps({p.name: len(chunks(p)) for p in paths}, ensure_ascii=False)); return
    if os.getenv('GOOGLE_FREE_TIER_VERIFIED') != 'true':
        raise SystemExit('Bloqueado: verificar facturación y cuotas antes de indexar')
    from langchain_google_genai import GoogleGenerativeAIEmbeddings
    embeddings = GoogleGenerativeAIEmbeddings(model='models/gemini-embedding-001', output_dimensionality=768)
    async with database() as pool:
        changed = []
        metadata_only = []
        for path in paths:
            parts = chunks(path)
            async with pool.connection() as conn:
                old = await (await conn.execute('select id, metadata from flota_private.chunks where document_id=%s', (path.stem,))).fetchall()
            if set(r['id'] for r in old) == set(p[0] for p in parts):
                previous = {r['id']: r['metadata'] for r in old}
                metadata_only.extend((id_, meta) for id_, _, meta in parts if previous[id_] != meta)
                continue
            changed.append((path, parts))
        flat = [part for _, parts in changed for part in parts]
        vectors = []
        # Ocho fragmentos de <=900 caracteres quedan dentro de un lote del SDK.
        # Cada petición real reserva cuota antes de enviarse; sin reindexar lo igual.
        for start in range(0, len(flat), 8):
            batch = flat[start:start+8]
            await reserve(pool, 'ingestion', 'embedding')
            result = await embeddings.aembed_documents([p[1] for p in batch], batch_size=8)
            if len(result) != len(batch) or any(len(v) != 768 for v in result):
                raise RuntimeError('Embeddings incompletos; se conserva el índice anterior')
            vectors.extend(result)
        async with pool.connection() as conn:
            async with conn.transaction():
                offset = 0
                for path, parts in changed:
                    await conn.execute('delete from flota_private.chunks where document_id=%s', (path.stem,))
                    for (id_, content, meta), vec in zip(parts, vectors[offset:offset+len(parts)]):
                        await conn.execute('insert into flota_private.chunks values (%s,%s,%s,%s,%s::vector)', (id_, path.stem, content, Jsonb(meta), str(vec)))
                    offset += len(parts)
                for id_, meta in metadata_only:
                    await conn.execute('update flota_private.chunks set metadata=%s where id=%s', (Jsonb(meta), id_))
        print(json.dumps({'updated_documents': len(changed), 'embedded_chunks': len(flat),
                          'embedding_requests': (len(flat)+7)//8, 'metadata_updates': len(metadata_only)}))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--dry-run', action='store_true')
    asyncio.run(main(parser.parse_args().dry_run))
