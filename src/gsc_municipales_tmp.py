"""Temporal: búsquedas relacionadas con municipales/autonómicas 2027 en GSC (no fusionar)."""
import json, os, re
from datetime import date, timedelta
from urllib.parse import quote
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
API = "https://searchconsole.googleapis.com/webmasters/v3"
s = AuthorizedSession(service_account.Credentials.from_service_account_info(
    json.loads(os.environ["GSC_CREDENTIALS"]),
    scopes=["https://www.googleapis.com/auth/webmasters.readonly"]))
SITIO = "sc-domain:mapaelectoral.es"
def q(ini, fin, dims, filtros=None, n=25000):
    body = {"startDate": ini, "endDate": fin, "dimensions": dims, "rowLimit": n, "dataState": "all"}
    if filtros:
        body["dimensionFilterGroups"] = [{"groupType": "and", "filters": filtros}]
    r = s.post(f"{API}/sites/{quote(SITIO, safe='')}/searchAnalytics/query", json=body)
    r.raise_for_status()
    return r.json().get("rows", [])
RX = re.compile(r"municipal|alcald|ayuntamiento|concejal|gobierna|2027|auton[oó]mic|pacto|mayor[ií]a absoluta|"
                r"23 ?m|23 de mayo|mayo|cabildo|diputaci|asamblea|cortes|parlament|corts|junta|consell|vox gobierna|"
                r"pp y vox|lista abierta|listas abiertas|concejo|pedan|entidad local|sorteo|empate|moci[oó]n de censura|"
                r"extranjeros|residentes|votar en las municipales|qui[eé]n puede votar|censo", re.I)
fin = date.today()
for nombre, dias in (("90d", 90), ("16m", 480)):
    ini = (fin - timedelta(days=dias)).isoformat()
    filas = q(ini, fin.isoformat(), ["query", "page"])
    sel = [f for f in filas if RX.search(f["keys"][0])]
    sel.sort(key=lambda f: -f["impressions"])
    print(f"## {nombre} ({ini}..{fin}) filas {len(filas)} seleccionadas {len(sel)}")
    for f in sel[:700]:
        print(f"{f['keys'][0]}\t{f['keys'][1].replace('https://mapaelectoral.es','')}\t{f['clicks']:.0f}\t{f['impressions']:.0f}\t{f['position']:.1f}")
# semanal últimas 4 semanas para términos 2027
ini = (fin - timedelta(days=28)).isoformat()
filas = q(ini, fin.isoformat(), ["query"], [{"dimension": "query", "operator": "contains", "expression": "2027"}])
print("## 28d query contiene 2027", len(filas))
for f in sorted(filas, key=lambda f: -f["impressions"])[:400]:
    print(f"{f['keys'][0]}\t{f['clicks']:.0f}\t{f['impressions']:.0f}\t{f['position']:.1f}")
