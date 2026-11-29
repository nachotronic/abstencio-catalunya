# Temporal, solo lectura: Search Console 29-11. No se fusiona a main.
import json,os,requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request
c=service_account.Credentials.from_service_account_info(json.loads(os.environ['GSC_CREDENTIALS']),scopes=['https://www.googleapis.com/auth/webmasters.readonly'])
c.refresh(Request())
U='https://www.googleapis.com/webmasters/v3/sites/sc-domain%3Amapaelectoral.es/searchAnalytics/query'
def q(body):
    r=requests.post(U,json=body,headers={'Authorization':'Bearer '+c.token})
    if r.status_code!=200: print('ERR',r.status_code,r.text[:300]); return []
    return r.json().get('rows',[])
def f(r): return '%s clics=%d impr=%d ctr=%.1f%% pos=%.1f'%('|'.join(r.get('keys',[])),r['clicks'],r['impressions'],100*r['ctr'],r['position'])
for r in q({'startDate':'2026-11-22','endDate':'2026-11-29','dimensions':['date'],'dataState':'all'}): print('DIA',f(r))
for r in q({'startDate':'2026-11-28','endDate':'2026-11-29','dimensions':['hour'],'dataState':'hourly_all'}): print('HORA',f(r))
FAM={'eg2026':['elecciones generales 2026'],'e2026':['elecciones 2026'],'resultados':['resultados'],
 'participacion':['participaci'],'dondevoto':['donde voto','dónde voto','donde votar','dónde votar','colegio electoral'],
 'mesas':['mesa electoral','mesas electorales'],'mapa':['mapa electoral'],'hoy':['elecciones hoy','elecciones 29']}
for k,terms in FAM.items():
    for d in ['2026-11-28','2026-11-29']:
        for t in terms:
            g=[{'filters':[{'dimension':'query','operator':'contains','expression':t}]}]
            for r in q({'startDate':d,'endDate':d,'dimensions':['query'],'dimensionFilterGroups':g,'rowLimit':6,'dataState':'all'}): print('Q',k,d,f(r))
            for r in q({'startDate':d,'endDate':d,'dimensions':['page'],'dimensionFilterGroups':g,'rowLimit':4,'dataState':'all'}): print('P',k,d,f(r))
