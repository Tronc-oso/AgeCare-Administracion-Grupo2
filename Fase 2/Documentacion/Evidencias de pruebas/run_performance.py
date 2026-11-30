"""Prueba exploratoria local. Solo GET; sin datos reales ni umbrales SLA asumidos."""
import asyncio, json, math, time, platform, os
from datetime import datetime, timezone
from pathlib import Path
import httpx

BASE=os.environ.get('AGECARE_PERF_BASE','http://127.0.0.1:58040')
if BASE!='http://127.0.0.1:58040':raise SystemExit('Este ensayo está limitado al entorno Docker local de evaluación.')
ENDPOINTS=['/api/v1/admin/auth/me','/api/v1/admin/support/tickets?page=1','/api/v1/admin/metrics/commercial/summary?period=current_month']
N=40;LEVELS=[1,5,10]
async def main():
    results=[]
    async with httpx.AsyncClient(base_url=BASE,timeout=30,limits=httpx.Limits(max_connections=30,max_keepalive_connections=30)) as client:
        health=await client.get('/health');health.raise_for_status()
        login=await client.post('/api/v1/admin/auth/login',json={'email':os.environ.get('AGECARE_PERF_EMAIL','admin@wellq.co.uk'),'password':os.environ.get('AGECARE_PERF_PASSWORD','Admin123!')})
        login.raise_for_status();headers={'Authorization':'Bearer '+login.json()['access_token']}
        for route in ENDPOINTS:
            for _ in range(3):
                warm=await client.get(route,headers=headers);warm.raise_for_status()
            for concurrency in LEVELS:
                sem=asyncio.Semaphore(concurrency);samples=[]
                async def request_once(index):
                    async with sem:
                        started=time.perf_counter();status=None;error=None;valid=False
                        try:
                            response=await client.get(route,headers=headers);status=response.status_code
                            data=response.json()
                            valid=status==200 and ((route.endswith('/auth/me') and data.get('role')=='admin') or ('/support/tickets' in route and isinstance(data.get('items'),list)) or ('/metrics/commercial' in route and 'period' in data))
                        except Exception as e:error=type(e).__name__
                        samples.append({'request':index,'ms':round((time.perf_counter()-started)*1000,3),'status':status,'valid':valid,'error':error})
                start=time.perf_counter();await asyncio.gather(*(request_once(i+1) for i in range(N)));elapsed=time.perf_counter()-start
                times=sorted(s['ms'] for s in samples)
                pct=lambda p:times[max(0,math.ceil(len(times)*p)-1)]
                result={'endpoint':route,'concurrency':concurrency,'requests':N,'valid':sum(s['valid'] for s in samples),'errors':sum(not s['valid'] for s in samples),'elapsed_s':round(elapsed,3),'requests_per_second':round(N/elapsed,2),'min_ms':times[0],'mean_ms':round(sum(times)/len(times),2),'p50_ms':pct(.5),'p95_ms':pct(.95),'p99_ms':pct(.99),'max_ms':times[-1],'samples':samples}
                results.append(result);print(json.dumps({k:v for k,v in result.items() if k!='samples'}),flush=True)
    out={'executed_at_utc':datetime.now(timezone.utc).isoformat(),'base_url':BASE,'code_commit':'b060456','python':platform.python_version(),'client':'httpx '+httpx.__version__,'design':'40 solicitudes por endpoint y nivel; tres GET; concurrencia 1, 5 y 10; tres calentamientos previos por endpoint; percentiles por rango más próximo. Login y calentamiento fuera de métricas. Sin umbral SLA preestablecido.','total_measured_requests':N*len(LEVELS)*len(ENDPOINTS),'results':results}
    Path(__file__).with_name('results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
asyncio.run(main())
