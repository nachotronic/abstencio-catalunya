# Temporal, solo lectura. No se fusiona a main.
import json,os
from urllib.parse import quote
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
c=service_account.Credentials.from_service_account_info(json.loads(os.environ['GSC_CREDENTIALS']),scopes=['https://www.googleapis.com/auth/webmasters.readonly'])
s=AuthorizedSession(c); SITE='sc-domain:mapaelectoral.es'; U='https://mapaelectoral.es'
API='https://searchconsole.googleapis.com/webmasters/v3/sites/%s/searchAnalytics/query'%quote(SITE,safe='')
def q(body):
    r=s.post(API,json=body)
    if r.status_code!=200: print('ERR',r.status_code,r.text[:300]); return []
    return r.json().get('rows',[])
def f(r): return '%s | %d | %d | %.1f%% | %.1f'%(' / '.join(r.get('keys',[])).replace(U,''),r['clicks'],r['impressions'],100*r['ctr'],r['position'])
print('== SITIO por hora 28-30 (PT)')
for r in q({'startDate':'2026-11-28','endDate':'2026-11-30','dimensions':['hour'],'dataState':'hourly_all'}): print(f(r))
QS=['mapa electoral','mapa electoral españa 2026','mapa elecciones','mapa elecciones 2026','resultados elecciones 2026','votos por pueblos','voto por calles','votos por barrios','resultados calle a calle']
for t in QS:
    print('== Q',t)
    for r in q({'startDate':'2026-11-22','endDate':'2026-11-30','dimensions':['date'],'dimensionFilterGroups':[{'filters':[{'dimension':'query','operator':'equals','expression':t}]}],'dataState':'all'}): print('  d',f(r))
    for r in q({'startDate':'2026-11-29','endDate':'2026-11-30','dimensions':['hour'],'dimensionFilterGroups':[{'filters':[{'dimension':'query','operator':'equals','expression':t}]}],'dataState':'hourly_all'})[-14:]: print('  h',f(r))
for p,op in [('/','equals'),('/municipio/','contains'),('/elecciones/resultados-elecciones-generales-2026/','equals')]:
    print('== P',p)
    for r in q({'startDate':'2026-11-29','endDate':'2026-11-30','dimensions':['hour'],'dimensionFilterGroups':[{'filters':[{'dimension':'page','operator':op,'expression':U+p}]}],'dataState':'hourly_all'})[-20:]: print('  h',f(r))
