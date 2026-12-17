"""Una petición de embeddings para evaluar recuperación real; sin llamadas LLM."""
import asyncio,json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.config import get_settings
from app.database import database,reserve
from app.ingest import chunks
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
CASES=[('Chevrolet NPR NQR FTR identificación comercial Ecuador','identificacion'),('Hino Dutro City 514 616 alcance documental','hino'),('JAC K7 HFC 4260 motor WP13.550A0 transmisión manual','jac-k7'),('Foton Aumark S 8.0 toneladas versión Ecuador','foton-aumark'),('Neumáticos dirección suspensión presión carga revisión','rodaje'),('Mantenimiento preventivo plan defectos relevo conductor','mantenimiento'),('Qué filtro exacto compatible comprar sin VIN ni número de motor','repuestos')]
async def main():
 get_settings();embed=GoogleGenerativeAIEmbeddings(model='models/gemini-embedding-001',output_dimensionality=768)
 async with database() as pool:
  await reserve(pool,'library-evaluation','embedding');t=time.perf_counter()
  vectors=await embed.aembed_documents([q for q,_ in CASES],task_type='RETRIEVAL_QUERY',batch_size=8)
  embedding_seconds=round(time.perf_counter()-t,3);results=[]
  async with pool.connection() as c:
   for (query,expected),vector in zip(CASES,vectors):
    t=time.perf_counter();rows=await(await c.execute('select document_id,id,1-(embedding <=> %s::vector) similarity from flota_private.chunks order by embedding <=> %s::vector limit 4',(str(vector),str(vector)))).fetchall();elapsed=round((time.perf_counter()-t)*1000,2)
    results.append(dict(query=query,expected_document=expected,top4=rows,sql_ms=elapsed,expected_in_top4=any(r['document_id']==expected and r['similarity']>=.45 for r in rows),top1=rows[0]['document_id']==expected))
 report=dict(date='2026-12-17',mode='Real Gemini embeddings y pgvector; sin LLM',embedding_requests=1,embedding_batch_seconds=embedding_seconds,queries=results,recall_at_4=sum(r['expected_in_top4'] for r in results)/len(results),top1_accuracy=sum(r['top1'] for r in results)/len(results),threshold=.45)
 texts=[p.read_text() for p in Path('data/library').glob('*.md')];report['chunking_comparison']=[]
 for size,overlap in [(600,100),(900,150),(1200,200)]:
  splitter=RecursiveCharacterTextSplitter(chunk_size=size,chunk_overlap=overlap,separators=['\n## ','\n\n','\n','. ',' ',''])
  split=[s for text in texts for s in splitter.split_text(text.strip())]
  report['chunking_comparison'].append(dict(size=size,overlap=overlap,chunks=len(split),max_chars=max(map(len,split))))
 Path('docs/rag-evaluation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k not in ['queries']},ensure_ascii=False))
asyncio.run(main())
