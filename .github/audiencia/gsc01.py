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
D=dict(startDate='2026-11-26',endDate='2026-12-01',dimensions=['date'],dataState='all')
print('== SITIO'); [print(f(r)) for r in q(D)]
for t in ['mapa electoral','mapa electoral españa 2026','mapa elecciones','mapa votos españa','voto por barrios','votos por barrios','voto por calles','votos por calle','voto calle a calle','votos por pueblos']:
    print('== Q',t); [print('  ',f(r)) for r in q({**D,'dimensionFilterGroups':[{'filters':[{'dimension':'query','operator':'equals','expression':t}]}]})]
for p,op in [('/','equals'),('/municipio/','contains'),('/elecciones/resultados-elecciones-por-municipio/','equals'),('/elecciones/que-voto-tu-calle/','equals')]:
    print('== P',p); [print('  ',f(r)) for r in q({**D,'dimensionFilterGroups':[{'filters':[{'dimension':'page','operator':op,'expression':U+p}]}]})]
