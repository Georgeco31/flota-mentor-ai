"""Fixtures Auth autorizadas: registro normal y confirmación administrativa individual."""
import asyncio,json,secrets,sys,os
from pathlib import Path
from uuid import UUID
import httpx
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.config import get_settings
from app.database import database
URL='https://vinkbebxufofjmgpwggr.supabase.co'
KEY='sb_publishable_EyhUr_0esbvCaXrxx6qKfg_H9umHe9g'
async def main():
 get_settings();out=Path('backend/.env.demo')
 accounts=json.loads(out.read_text()) if out.exists() else []
 base,domain=os.environ['DEMO_EMAIL_BASE'].split('@',1)
 async with httpx.AsyncClient(timeout=30) as client:
  for label in ['docente','aislamiento']:
   if any(a['label']==label for a in accounts):continue
   email=f'{base}+flota-{label}@{domain}';password=secrets.token_urlsafe(24)
   r=await client.post(URL+'/auth/v1/signup',headers={'apikey':KEY},json={'email':email,'password':password})
   if r.status_code>=300:print('Registro falló:',r.status_code);return
   user=r.json().get('user') or r.json();id_=str(UUID(user['id']))
   accounts.append({'label':label,'id':id_,'email':email,'password':password})
   out.write_text(json.dumps(accounts,indent=2));out.chmod(0o600)
 async with database() as pool:
  async with pool.connection() as conn:
   for a in accounts:
    await conn.execute('update auth.users set email_confirmed_at=coalesce(email_confirmed_at,now()) where id=%s and email=%s',(a['id'],a['email']))
 checks=[]
 async with httpx.AsyncClient(timeout=20) as client:
  for a in accounts:
   r=await client.post(URL+'/auth/v1/token?grant_type=password',headers={'apikey':KEY},json={'email':a['email'],'password':a['password']})
   checks.append({'account':a['label'],'login_http':r.status_code})
 Path('docs/auth-live-test.json').write_text(json.dumps({'date':'2026-12-17','method':'signup API + confirmación administrativa individual de fixtures; no prueba de entrega del correo','checks':checks},ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(checks))
asyncio.run(main())
