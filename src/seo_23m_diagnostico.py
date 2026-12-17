"""Diagnóstico SEO/GEO para el 23-M (temporal, no fusionar).

Lee GSC_CREDENTIALS y, si está, BING_WEBMASTER_KEY. Escribe Markdown por la salida estándar.
"""
import json, os, re, urllib.parse, urllib.request
from datetime import date, timedelta

from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession

SITIO = "sc-domain:mapaelectoral.es"
H = "https://mapaelectoral.es"
API = "https://searchconsole.googleapis.com/webmasters/v3"
s = AuthorizedSession(service_account.Credentials.from_service_account_info(
    json.loads(os.environ["GSC_CREDENTIALS"]),
    scopes=["https://www.googleapis.com/auth/webmasters.readonly"]))
hoy = date.today()


def q(ini, fin, dims, filtros=(), filas=25000):
    body = {"startDate": ini, "endDate": fin, "dimensions": dims, "rowLimit": filas, "dataState": "all"}
    if filtros:
        body["dimensionFilterGroups"] = [{"filters": [
            {"dimension": d, "operator": "includingRegex", "expression": e} for d, e in filtros]}]
    r = s.post(f"{API}/sites/{urllib.parse.quote(SITIO, safe='')}/searchAnalytics/query", json=body)
    r.raise_for_status()
    return r.json().get("rows", [])


def tipo(u):
    u = u.replace(H, "")
    if re.match(r"^/actualidad/provincia-.*-municipales-23m/", u): return "pieza provincia 23-M"
    if re.match(r"^/actualidad/.*-municipales-23m/", u): return "pieza ciudad 23-M"
    if re.match(r"^/actualidad/.*23m", u): return "otras piezas 23-M"
    if "/encuestas/municipales-2027" in u or "/encuestas/autonomicas-2027" in u: return "encuestas 2027"
    for pre, t in (("/municipio/", "ficha municipio"), ("/actualidad/", "actualidad (resto)"),
                   ("/encuestas/", "encuestas (resto)"), ("/elecciones/", "elecciones/"),
                   ("/listas-electorales", "listas"), ("/atlas/", "atlas")):
        if u.startswith(pre): return t
    return "portada" if u in ("", "/") else "otras"


def fmt(x): return f"{x:,.0f}".replace(",", ".")


def agrupar(filas, idx=0):
    a = {}
    for f in filas:
        k = tipo(f["keys"][idx]); v = a.setdefault(k, [0, 0, 0.0])
        v[0] += f["clicks"]; v[1] += f["impressions"]; v[2] += f["position"] * f["impressions"]
    print("| Tipo | Clics | Impr. | Pos. |\n|---|---:|---:|---:|")
    for k, v in sorted(a.items(), key=lambda x: -x[1][1]):
        print(f"| {k} | {fmt(v[0])} | {fmt(v[1])} | {v[2]/max(v[1],1):.1f} |")
    print()


def tabla(filas, n=60, cab="Búsqueda"):
    print(f"| {cab} | Clics | Impr. | CTR | Pos. |\n|---|---:|---:|---:|---:|")
    for f in sorted(filas, key=lambda f: -f["impressions"])[:n]:
        k = " · ".join(x.replace(H, "") for x in f["keys"])
        print(f"| {k} | {fmt(f['clicks'])} | {fmt(f['impressions'])} | {f['ctr']*100:.1f} % | {f['position']:.1f} |")
    print()


fin = hoy.isoformat()
for dias in (7, 28):
    ini = (hoy - timedelta(days=dias)).isoformat()
    print(f"## Páginas por tipo, {ini} a {fin}\n")
    agrupar(q(ini, fin, ["page"]))

print("## Por día (últimos 21 días)\n")
tabla(sorted(q((hoy - timedelta(days=21)).isoformat(), fin, ["date"]), key=lambda f: f["keys"][0]), 30, "Día")

rx23 = r"municipal|auton[oó]mic|2027|alcald|concejal|ayuntamiento|23m|23-m|23 de mayo|diputaci"
ini90 = (hoy - timedelta(days=90)).isoformat()
print(f"## Búsquedas 23-M ({rx23}), {ini90} a {fin}\n")
tabla(q(ini90, fin, ["query"], [("query", rx23)]), 120)
print("### Las mismas, búsqueda · página (top 60)\n")
tabla(q(ini90, fin, ["query", "page"], [("query", rx23)]), 60)
print("### Por tipo de página\n")
agrupar(q(ini90, fin, ["query", "page"], [("query", rx23)]), 1)

ini10 = "2026-12-10"
print(f"## Piezas 23-M con impresiones desde {ini10}\n")
p = q(ini10, fin, ["page"], [("page", r"23m|2027")])
print(f"{len(p)} URL con al menos una impresión.\n")
tabla(p, 40, "Página")
print("### Búsquedas que llevan a piezas de ciudad/provincia 23-M\n")
tabla(q(ini10, fin, ["query", "page"], [("page", r"municipales-23m")]), 60)

print("## Búsquedas de «elecciones <comunidad>» y «mesa electoral» (90 días)\n")
tabla(q(ini90, fin, ["query"], [("query", r"elecciones (madrid|asturias|cantabria|murcia|rioja|castilla.la mancha|valencia|comunitat|baleares|balears|canarias|navarra|arag[oó]n|extremadura|castilla y le[oó]n)")]), 50)
tabla(q("2026-11-01", fin, ["query"], [("query", r"mesa electoral")]), 15)

# ---------- URL Inspection
def inspeccionar(url):
    r = s.post("https://searchconsole.googleapis.com/v1/urlInspection/index:inspect",
               json={"inspectionUrl": url, "siteUrl": SITIO, "languageCode": "es"})
    if r.status_code != 200:
        return {"error": r.status_code}
    x = r.json()["inspectionResult"]["indexStatusResult"]
    return {"cov": x.get("coverageState"), "crawl": (x.get("lastCrawlTime") or "")[:16],
            "canon": x.get("googleCanonical", "")}

raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ciudades = sorted(d for d in os.listdir(os.path.join(raiz, "actualidad"))
                  if d.endswith("-municipales-23m") and not d.startswith("provincia-"))
provs = sorted(d for d in os.listdir(os.path.join(raiz, "actualidad")) if d.startswith("provincia-") and d.endswith("23m"))
import random
random.seed(17)
muestra = ["madrid-municipales-23m", "barcelona-municipales-23m", "valencia-municipales-23m", "sevilla-municipales-23m",
           "zaragoza-municipales-23m", "valladolid-municipales-23m", "vitoria-municipales-23m", "badalona-municipales-23m"]
muestra = [m for m in muestra if m in ciudades] + random.sample(ciudades, 32)
urls = [f"{H}/actualidad/{m}/" for m in muestra] + [f"{H}/actualidad/{m}/" for m in random.sample(provs, 8)]
urls += [f"{H}/encuestas/municipales-2027/", f"{H}/encuestas/autonomicas-2027/", f"{H}/actualidad/",
         f"{H}/municipio/valladolid/valladolid/", f"{H}/municipio/madrid/madrid/", f"{H}/elecciones/"]
print("## URL Inspection (muestra)\n\n| URL | Estado | Último rastreo | Canónica Google |\n|---|---|---|---|")
cuenta = {}
for u in urls:
    r = inspeccionar(u)
    cuenta[r.get("cov")] = cuenta.get(r.get("cov"), 0) + 1
    canon = "igual" if r.get("canon") == u else r.get("canon", "")
    print(f"| {u.replace(H,'')} | {r.get('cov', r)} | {r.get('crawl','')} | {canon} |")
print("\nResumen:", cuenta, "\n")

# ---------- Bing
KEY = os.environ.get("BING_WEBMASTER_KEY")
if KEY:
    def bing(m, extra=None):
        p = {"siteUrl": H + "/", "apikey": KEY}; p.update(extra or {})
        try:
            return json.loads(urllib.request.urlopen(
                f"https://ssl.bing.com/webmaster/api.svc/json/{m}?" + urllib.parse.urlencode(p), timeout=60).read() or b"{}")
        except Exception as e:
            return {"error": str(e)[:200]}
    print("## Bing\n")
    st = bing("GetRankAndTrafficStats").get("d", [])
    print("Últimos 14 días (fecha, clics, impresiones):", [(x["Date"][6:16], x["Clicks"], x["Impressions"]) for x in st[-14:]], "\n")
    cs = bing("GetCrawlStats").get("d", [])
    if cs:
        print("Último crawl stats:", {k: v for k, v in cs[-1].items() if k in ("Date", "InIndex", "CrawledPages", "CrawlErrors", "InLinks")}, "\n")
    qs = bing("GetQueryStats").get("d", [])
    qs = sorted(qs, key=lambda x: -x.get("Impressions", 0))[:30]
    print("| Búsqueda Bing | Clics | Impr. | Pos. |\n|---|---:|---:|---:|")
    for x in qs:
        print(f"| {x['Query']} | {x['Clicks']} | {x['Impressions']} | {x.get('AvgImpressionPosition')} |")
    print()
    for u in urls[:6] + urls[40:42]:
        r = bing("GetUrlInfo", {"url": u})
        d = r.get("d") or {}
        print(f"- {u.replace(H,'')}: {('descubierta ' + str(d.get('DiscoveryDate',''))[6:16] + ', rastreada ' + str(d.get('LastCrawledDate',''))[6:16] + ', http ' + str(d.get('HttpStatus'))) if d else r}")
