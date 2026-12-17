import asyncio,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.config import get_settings
from app.ingest import chunks
from langchain_google_genai import GoogleGenerativeAIEmbeddings

def quote(value): return "'"+str(value).replace("'","''")+"'"
async def main():
 settings=get_settings();parts=[]
 for path in sorted(Path('data/library').glob('*.md')):
  parts.extend((path.stem,*p) for p in chunks(path))
 embeddings=GoogleGenerativeAIEmbeddings(model='models/gemini-embedding-001',google_api_key=settings.google_api_key,output_dimensionality=768)
 vectors=await embeddings.aembed_documents([p[2] for p in parts])
 sql='insert into flota_private.chunks(id,document_id,content,metadata,embedding) values '+','.join('('+','.join([quote(id_),quote(stem),quote(text),quote(json.dumps(meta,ensure_ascii=False))+'::jsonb',quote(json.dumps(vec))+'::vector'])+')' for (stem,id_,text,meta),vec in zip(parts,vectors))+' on conflict(id) do nothing;'
 Path('/private/tmp/flota-index.sql').write_text(sql)
 print('Prepared',len(parts),'vectors; no credentials included')
asyncio.run(main())
