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
for t in ['votos por pueblos','elecciones por pueblos','resultados por pueblos','resultados calle a calle','elecciones calle a calle','voto calle a calle']:
    for lab,a,b in [('29-30','2026-11-29','2026-11-30'),('1-3','2026-12-01','2026-12-03'),('4-6','2026-12-04','2026-12-06')]:
        rows=q({'startDate':a,'endDate':b,'dimensions':['page'],'dimensionFilterGroups':[{'filters':[{'dimension':'query','operator':'equals','expression':t}]}],'dataState':'all'})
        print('==',t,lab); [print('  ',f(r)) for r in rows]
for p in ['/elecciones/resultados-elecciones-por-municipio/','/elecciones/que-voto-tu-calle/']:
    print('== P',p); [print('  ',f(r)) for r in q({'startDate':'2026-11-26','endDate':'2026-12-06','dimensions':['date'],'dimensionFilterGroups':[{'filters':[{'dimension':'page','operator':'equals','expression':U+p}]}],'dataState':'all'})]
    [print('   q',f(r)) for r in q({'startDate':'2026-12-01','endDate':'2026-12-06','dimensions':['query'],'dimensionFilterGroups':[{'filters':[{'dimension':'page','operator':'equals','expression':U+p}]}],'rowLimit':8,'dataState':'all'})]
