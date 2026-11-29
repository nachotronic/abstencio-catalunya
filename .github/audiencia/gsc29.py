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
for t in ['mapa elecc','mapa de las elecc','mapa de elecc','mapa resultados','mapa de resultados','mapa electoral']:
    g=[{'filters':[{'dimension':'query','operator':'contains','expression':t}]}]
    for r in q({'startDate':'2026-11-22','endDate':'2026-11-28','dimensions':['query'],'dimensionFilterGroups':g,'rowLimit':12,'dataState':'all'}): print('Q7',t,f(r))
    for r in q({'startDate':'2026-11-22','endDate':'2026-11-28','dimensions':['date'],'dimensionFilterGroups':g,'dataState':'all'}): print('D',t,f(r))
    for r in q({'startDate':'2026-11-22','endDate':'2026-11-28','dimensions':['page'],'dimensionFilterGroups':g,'rowLimit':4,'dataState':'all'}): print('P7',t,f(r))
