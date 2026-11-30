import os, json, urllib.request, datetime as dt
from collections import Counter
raw = os.environ["CF"]
tok = [p.strip().strip('"\'') for p in raw.split() if p.strip().strip('"\'').startswith("cfut_")]
tok = tok[0] if tok else raw.strip()
ACC = "dee996483598974c337d0777f5ef047c"; SITE = "532b57a6348a4babba29020993949dd7"
EXC = ["/encuestas/calculadora-escanos/", "/encuestas/simulador-pactos/"]
Q = """query($a:String!,$f:AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject){viewer{accounts(filter:{accountTag:$a}){
g: rumPageloadEventsAdaptiveGroups(limit:10000, filter:$f){count sum{visits} dimensions{%s}}}}}"""
def win(s, e, dims):
    f = {"siteTag": SITE, "datetime_geq": s.strftime("%Y-%m-%dT%H:%M:%SZ"), "datetime_lt": e.strftime("%Y-%m-%dT%H:%M:%SZ"), "requestPath_notin": EXC}
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", data=json.dumps({"query": Q % dims, "variables": {"a": ACC, "f": f}}).encode(),
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=90))
    if d.get("errors"): print("ERR", d["errors"])
    return d["data"]["viewer"]["accounts"][0]["g"]
now = dt.datetime.utcnow(); print("NOW UTC", now)
def hours(s, e):
    g = win(s, e, "datetimeHour"); hrs = Counter(); v = 0
    for x in g:
        h = (dt.datetime.strptime(x["dimensions"]["datetimeHour"][:19], "%Y-%m-%dT%H:%M:%S") + dt.timedelta(hours=1))
        hrs[h.strftime("%d %H")] += x["sum"]["visits"]; v += x["count"]
    return hrs, v
def paths(s, e):
    g = win(s, e, "requestPath"); c = Counter(); pv = Counter()
    for x in g: c[x["dimensions"]["requestPath"]] += x["sum"]["visits"]; pv[x["dimensions"]["requestPath"]] += x["count"]
    return c, pv, len(g)
def refs(s, e):
    g = win(s, e, "refererHost"); c = Counter()
    for x in g: c[x["dimensions"]["refererHost"]] += x["sum"]["visits"]
    return c
def grp(c):
    G = Counter()
    for p, n in c.items():
        k = ("municipio" if p.startswith("/municipio/") else "resultados" if "resultados-elecciones-generales-2026" in p
             else "participacion" if "participacion" in p else "encuestas" if p.startswith("/encuestas/") else "voto-util" if "voto-util" in p
             else "portada" if p == "/" else "actualidad" if p.startswith("/actualidad/") else "elecciones" if p.startswith("/elecciones/") else "otros")
        G[k] += n
    return dict(G.most_common())
d29 = dt.datetime(2026, 11, 28, 23, 0); d30 = d29 + dt.timedelta(days=1)
# full days
for lab, s in [("DOM 29-11 COMPLETO", d29), ("SAB 28-11 COMPLETO", d29 - dt.timedelta(days=1))]:
    h, v = hours(s, s + dt.timedelta(days=1))
    print(lab, "visits", sum(h.values()), "views", v); print("  horas", dict(sorted(h.items())))
c, pv, n = paths(d29, d30); print("DOM29 rows", n, "GRUPOS", grp(c))
for p, k in c.most_common(25): print("   ", k, pv[p], p)
r = refs(d29, d30); print("DOM29 REF total", sum(r.values())); [print("   ", k, h or "(directo)") for h, k in r.most_common(15)]
# today so far
el = now - d30
for lab, s in [("LUN 30-11 HOY", d30), ("DOM 29-11 misma hora", d29), ("LUN 23-11 misma hora", d30 - dt.timedelta(days=7))]:
    h, v = hours(s, s + el); print(lab, "visits", sum(h.values()), "views", v); print("  horas", dict(sorted(h.items())))
c, pv, n = paths(d30, now); print("HOY rows", n, "GRUPOS", grp(c))
for p, k in c.most_common(25): print("   ", k, pv[p], p)
r = refs(d30, now); print("HOY REF total", sum(r.values())); [print("   ", k, h or "(directo)") for h, k in r.most_common(15)]
g = win(d30, now, "deviceType"); print("HOY DEVICE", [(x["dimensions"]["deviceType"], x["sum"]["visits"]) for x in g])
# GSC
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
from urllib.parse import quote
s = AuthorizedSession(service_account.Credentials.from_service_account_info(json.loads(os.environ["GSC"]), scopes=["https://www.googleapis.com/auth/webmasters.readonly"]))
URL = "https://searchconsole.googleapis.com/webmasters/v3/sites/" + quote("sc-domain:mapaelectoral.es", safe="") + "/searchAnalytics/query"
def gsc(body):
    r = s.post(URL, json=body)
    if r.status_code != 200: print("GSC ERR", r.status_code, r.text[:300]); return []
    return r.json().get("rows", [])
print("GSC POR DIA (PT, all)")
for x in gsc({"startDate": "2026-11-22", "endDate": "2026-11-30", "dimensions": ["date"], "dataState": "all"}):
    print("   ", x["keys"][0], int(x["clicks"]), int(x["impressions"]), round(x["ctr"]*100, 1), round(x["position"], 1))
rows = gsc({"startDate": "2026-11-29", "endDate": "2026-11-30", "dimensions": ["hour"], "dataState": "hourly_all", "rowLimit": 100})
print("GSC POR HORA (PT)"); [print("   ", x["keys"][0], int(x["clicks"]), int(x["impressions"])) for x in rows]
for st in ["2026-11-29"]:
    print("GSC QUERIES", st); [print("   ", int(x["clicks"]), int(x["impressions"]), round(x["position"], 1), x["keys"][0]) for x in gsc({"startDate": st, "endDate": st, "dimensions": ["query"], "dataState": "all", "rowLimit": 25})]
    print("GSC PAGES", st); [print("   ", int(x["clicks"]), int(x["impressions"]), round(x["position"], 1), x["keys"][0]) for x in gsc({"startDate": st, "endDate": st, "dimensions": ["page"], "dataState": "all", "rowLimit": 15})]
