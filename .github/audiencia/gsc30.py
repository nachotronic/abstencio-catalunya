import os, json, re
from collections import defaultdict
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
from urllib.parse import quote
s = AuthorizedSession(service_account.Credentials.from_service_account_info(json.loads(os.environ["GSC"]), scopes=["https://www.googleapis.com/auth/webmasters.readonly"]))
URL = "https://searchconsole.googleapis.com/webmasters/v3/sites/" + quote("sc-domain:mapaelectoral.es", safe="") + "/searchAnalytics/query"
def gsc(body):
    out = []; st = 0
    while True:
        b = dict(body, rowLimit=25000, startRow=st); r = s.post(URL, json=b)
        if r.status_code != 200: print("GSC ERR", r.status_code, r.text[:300]); return out
        rows = r.json().get("rows", []); out += rows
        if len(rows) < 25000: return out
        st += 25000
CATS = [("mapa", r"\bmapa"), ("calle", r"\bcalle"), ("barrio", r"\bbarrio"), ("seccion", r"secci[oó]n|censal"),
        ("municipio/pueblo", r"municipio|pueblo|\blocalidad"), ("resultados", r"resultado")]
for lab, a, b in [("29-11", "2026-11-29", "2026-11-29"), ("27-29 nov", "2026-11-27", "2026-11-29")]:
    tot = gsc({"startDate": a, "endDate": b, "dimensions": [], "dataState": "all"})
    print("=====", lab, "TOTAL SITIO", [(int(x["clicks"]), int(x["impressions"])) for x in tot])
    rows = gsc({"startDate": a, "endDate": b, "dimensions": ["query"], "dataState": "all"})
    print("filas query", len(rows), "clics con query", int(sum(x["clicks"] for x in rows)))
    for cat, rx in CATS:
        m = [x for x in rows if re.search(rx, x["keys"][0])]
        c = sum(x["clicks"] for x in m); i = sum(x["impressions"] for x in m); p = sum(x["position"]*x["impressions"] for x in m)/i if i else 0
        top3 = sum(x["impressions"] for x in m if x["position"] <= 3)
        print(f"## {cat}: consultas {len(m)} clics {int(c)} impr {int(i)} pos media pond {p:.1f} | impr en top3 {top3/i*100 if i else 0:.0f}%")
        for x in sorted(m, key=lambda x: -x["impressions"])[:25]:
            print(f"   {int(x['clicks']):6d} {int(x['impressions']):7d} {x['ctr']*100:5.1f}% pos {x['position']:5.1f}  {x['keys'][0]}")
KEY = ["mapa electoral", "mapa electoral españa 2026", "mapa elecciones", "mapa elecciones 2026", "mapa elecciones españa", "elecciones españa 2026 mapa",
       "resultados elecciones", "resultados elecciones generales 2026", "resultados elecciones 2026", "resultados elecciones por municipio",
       "voto por calles", "votos por barrios", "voto por barrios", "resultados por calles", "resultados elecciones por calles", "resultados elecciones por barrios", "mapa electoral por calles", "mapa electoral por secciones"]
rows = gsc({"startDate": "2026-11-29", "endDate": "2026-11-29", "dimensions": ["query", "page"], "dataState": "all"})
d = defaultdict(list)
for x in rows: d[x["keys"][0]].append(x)
print("===== PAGINAS POR CONSULTA 29-11")
for k in KEY:
    print(" >", k); [print(f"     {int(x['clicks'])} {int(x['impressions'])} pos {x['position']:.1f} {x['keys'][1]}") for x in sorted(d.get(k, []), key=lambda x: -x['impressions'])[:3]]
rows = gsc({"startDate": "2026-11-23", "endDate": "2026-11-29", "dimensions": ["date", "query"], "dataState": "all"})
print("===== EVOLUCION DIARIA")
for k in ["mapa electoral", "mapa electoral españa 2026", "mapa elecciones", "mapa elecciones 2026", "resultados elecciones", "resultados elecciones generales 2026", "voto por barrios", "voto por calles"]:
    print(" >", k, [(x["keys"][0][5:], int(x["clicks"]), int(x["impressions"]), round(x["position"], 1)) for x in rows if x["keys"][1] == k])
