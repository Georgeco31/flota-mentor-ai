"""Sonda única tras inactividad propia; no mantiene despierto Render ni llama a Gemini."""
import argparse,asyncio,json,time
from datetime import datetime,timezone
from pathlib import Path
import httpx
async def main(idle_since):
 if idle_since>time.time():raise SystemExit('El inicio de inactividad debe estar en el pasado')
 wait=max(0,idle_since+930-time.time())
 print(json.dumps({'waiting_seconds':round(wait,1),'provider_calls_planned':0}),flush=True)
 while wait>0:
  await asyncio.sleep(min(wait,60));wait=max(0,idle_since+930-time.time())
 report={'date':datetime.now(timezone.utc).date().isoformat(),'method':'Una solicitud health tras al menos 15 minutos 30 segundos sin tráfico propio al backend; el tráfico de terceros no se controla','idle_since_utc':datetime.fromtimestamp(idle_since,timezone.utc).isoformat(),'probe_started_at':datetime.now(timezone.utc).isoformat(),'known_idle_seconds':round(time.time()-idle_since,3),'cold_start_confirmed_by_logs':False,'gemini_calls':0}
 start=time.perf_counter()
 try:
  async with httpx.AsyncClient(timeout=120) as client:
   r=await client.get('https://flota-mentor-ai-backend.onrender.com/health')
  report.update(http=r.status_code,health=r.json() if r.status_code==200 else None,seconds=round(time.perf_counter()-start,3))
 except (httpx.HTTPError,ValueError) as exc:report.update(error_type=type(exc).__name__,seconds=round(time.perf_counter()-start,3))
 report['finished_at']=datetime.now(timezone.utc).isoformat()
 Path('docs/cold-start.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--idle-since-epoch',type=float,default=time.time());args=parser.parse_args();asyncio.run(main(args.idle_since_epoch))
