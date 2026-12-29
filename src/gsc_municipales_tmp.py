# Informe temporal de Search Console sobre búsquedas de municipales/autonómicas 2027 (no fusionar).
import json, os, re, collections
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
cr = service_account.Credentials.from_service_account_info(json.loads(os.environ['GSC_CREDENTIALS']), scopes=['https://www.googleapis.com/auth/webmasters.readonly'])
S = AuthorizedSession(cr)
U = 'https://www.googleapis.com/webmasters/v3/sites/sc-domain%3Amapaelectoral.es/searchAnalytics/query'
def q(body):
    out, start = [], 0
    while True:
        b = dict(body, rowLimit=25000, startRow=start)
        r = S.post(U, json=b).json().get('rows', [])
        out += r
        if len(r) < 25000: return out
        start += 25000
INI, FIN = '2026-09-30', '2026-12-28'
rows = q({'startDate': INI, 'endDate': FIN, 'dimensions': ['query', 'page'], 'dataState': 'all'})
print('filas', len(rows))
PAT = re.compile(r'municipal|alcald|concejal|ayuntamiento|2027|23m|23-m|23 de mayo|quien gobierna|quién gobierna|autonómic|autonomic|mayo 2023|2023|candidat|pleno', re.I)
sel = [r for r in rows if PAT.search(r['keys'][0])]
def tipo(p):
    p = p.replace('https://mapaelectoral.es', '')
    for k, v in [(r'^/actualidad/[^/]+-municipales-23m/', 'pieza ciudad 23m'), (r'^/actualidad/provincia-', 'pieza provincia 23m'),
                 (r'^/actualidad/', 'otra pieza actualidad'), (r'^/encuestas/municipales-2027', 'encuestas municipales 2027'),
                 (r'^/encuestas/autonomicas-2027', 'encuestas autonomicas 2027'), (r'^/elecciones/autonomicas-2027', 'elecciones ccaa 2027'),
                 (r'^/municipio/[^/]+/[^/]+/[^/]+/', 'ficha barrio'), (r'^/municipio/[^/]+/[^/]+/', 'ficha municipio'), (r'^/municipio/', 'pagina provincia'),
                 (r'^/elecciones/', 'paginas territorio/tema'), (r'^/$', 'portada'), (r'^/encuestas/', 'otras encuestas')]:
        if re.search(k, p): return v
    return 'otras'
G = collections.defaultdict(lambda: [0, 0, 0.0])
for r in sel:
    g = G[tipo(r['keys'][1])]; g[0] += r['clicks']; g[1] += r['impressions']; g[2] += r['position'] * r['impressions']
print('\n## Por tipo de página (búsquedas filtradas)', INI, FIN)
for k, (c, i, p) in sorted(G.items(), key=lambda x: -x[1][1]): print(f'{k:32} clics {c:7} impr {i:8} ctr {100*c/max(i,1):5.1f} pos {p/max(i,1):5.1f}')
# familias de búsqueda
F = [('elecciones municipales 2027', r'municipal.*2027|2027.*municipal'), ('elecciones <lugar> 2027 (sin municipales)', r'^elecciones (?!municipales|autonomicas|autonómicas|generales).*2027'),
     ('alcalde de X / quién gobierna', r'alcald|quien gobierna|quién gobierna'), ('concejales', r'concejal'), ('municipales 2023 / resultados', r'municipal.*2023|2023.*municipal|resultados.*municipal'),
     ('autonómicas 2027', r'auton.*2027|2027.*auton'), ('encuestas 2027', r'encuesta.*2027|sondeo.*2027'), ('candidatos 2027', r'candidat.*2027|2027.*candidat'),
     ('23 de mayo / 23-M', r'23 de mayo|23m|23-m'), ('elecciones municipales (sin año)', r'^elecciones municipales[a-záéíóúñ ]*$')]
print('\n## Familias de búsqueda')
for n, rx in F:
    rs = [r for r in rows if re.search(rx, r['keys'][0], re.I)]
    c = sum(r['clicks'] for r in rs); i = sum(r['impressions'] for r in rs); p = sum(r['position'] * r['impressions'] for r in rs)
    pg = collections.Counter(); [pg.update({tipo(r['keys'][1]): r['impressions']}) for r in rs]
    print(f'{n:42} clics {c:6} impr {i:7} ctr {100*c/max(i,1):5.1f} pos {p/max(i,1):5.1f} | ' + ', '.join(f'{k} {v}' for k, v in pg.most_common(3)))
print('\n## Top 150 búsquedas filtradas (por impresiones), con página')
Q = collections.defaultdict(lambda: [0, 0, 0.0, collections.Counter()])
for r in sel:
    x = Q[r['keys'][0]]; x[0] += r['clicks']; x[1] += r['impressions']; x[2] += r['position'] * r['impressions']; x[3][r['keys'][1].replace('https://mapaelectoral.es', '')] += r['impressions']
for k, (c, i, p, pg) in sorted(Q.items(), key=lambda x: -x[1][1])[:150]:
    print(f'{i:6} {c:5} {100*c/max(i,1):5.1f}% pos {p/max(i,1):5.1f} | {k} -> {pg.most_common(1)[0][0]}')
print('\n## Páginas 23-M con más impresiones y CTR bajo (pos <= 10, ctr < 3 %, impr >= 200), todas las búsquedas')
P = collections.defaultdict(lambda: [0, 0, 0.0])
for r in rows:
    pth = r['keys'][1].replace('https://mapaelectoral.es', '')
    if tipo(r['keys'][1]) in ('pieza ciudad 23m', 'pieza provincia 23m', 'encuestas municipales 2027', 'encuestas autonomicas 2027', 'elecciones ccaa 2027'):
        x = P[pth]; x[0] += r['clicks']; x[1] += r['impressions']; x[2] += r['position'] * r['impressions']
for k, (c, i, p) in sorted(P.items(), key=lambda x: -x[1][1])[:80]:
    print(f'{i:6} {c:5} {100*c/max(i,1):5.1f}% pos {p/max(i,1):5.1f} {k}')
print('\n## Semanas, todo el grupo 23-M')
for r in q({'startDate': INI, 'endDate': FIN, 'dimensions': ['date'], 'dimensionFilterGroups': [{'filters': [{'dimension': 'query', 'operator': 'includingRegex', 'expression': '(?i)municipal|alcald|concejal|2027'}]}]}):
    print(r['keys'][0], int(r['clicks']), int(r['impressions']), round(r['position'], 1))
