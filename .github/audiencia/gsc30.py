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
A,B='2026-11-29','2026-11-30'
print('== SITIO por dia')
for r in q({'startDate':'2026-11-27','endDate':B,'dimensions':['date'],'dataState':'all'}): print(f(r))
print('== PAGINAS 29-30 top 30')
for r in q({'startDate':A,'endDate':B,'dimensions':['page'],'rowLimit':30,'dataState':'all'}): print(f(r))
print('== QUERIES 29-30 top 50')
for r in q({'startDate':A,'endDate':B,'dimensions':['query'],'rowLimit':50,'dataState':'all'}): print(f(r))
for t in ['resultados','mapa','calle','pueblo','municipio','escrutinio','quien ha ganado','quién ha ganado','barrio','seccion','sección']:
    rows=q({'startDate':A,'endDate':B,'dimensions':['query','page'],'dimensionFilterGroups':[{'filters':[{'dimension':'query','operator':'contains','expression':t}]}],'rowLimit':20,'dataState':'all'})
    print('== TERMINO',t,'impr',sum(r['impressions'] for r in rows))
    for r in rows: print('  ',f(r))
print('== RESULTADOS pagina queries')
for r in q({'startDate':A,'endDate':B,'dimensions':['query'],'dimensionFilterGroups':[{'filters':[{'dimension':'page','operator':'equals','expression':U+'/elecciones/resultados-elecciones-generales-2026/'}]}],'rowLimit':25,'dataState':'all'}): print(f(r))
print('== MUNICIPIO paginas')
rows=q({'startDate':A,'endDate':B,'dimensions':['page'],'dimensionFilterGroups':[{'filters':[{'dimension':'page','operator':'contains','expression':'/municipio/'}]}],'rowLimit':1000,'dataState':'all'})
print('n',len(rows),'impr',sum(r['impressions'] for r in rows),'clics',sum(r['clicks'] for r in rows))
for r in rows[:15]: print(f(r))
