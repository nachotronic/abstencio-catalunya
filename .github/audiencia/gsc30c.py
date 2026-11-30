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
print('== SITIO por dia')
for r in q({'startDate':'2026-11-28','endDate':'2026-11-30','dimensions':['date'],'dataState':'all'}): print(f(r))
for d in ['2026-11-29','2026-11-30']:
    rows=q({'startDate':d,'endDate':d,'dimensions':['query'],'rowLimit':5000,'dataState':'all'})
    print('== TOP CLICS',d)
    for r in sorted(rows,key=lambda r:-r['clicks'])[:25]: print(f(r))
    print('== TOP5 por impresiones',d)
    for r in sorted([r for r in rows if r['position']<=5],key=lambda r:-r['impressions'])[:25]: print(f(r))
print('== ULTIMA HORA')
for r in q({'startDate':'2026-11-30','endDate':'2026-11-30','dimensions':['hour'],'dataState':'hourly_all'})[-3:]: print(f(r))
