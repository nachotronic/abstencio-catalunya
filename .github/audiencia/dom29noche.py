import os, json, urllib.request, datetime as dt
from collections import Counter
raw = os.environ["CF"]
tok = [p.strip().strip('"\'') for p in raw.split() if p.strip().strip('"\'').startswith("cfut_")]
tok = tok[0] if tok else raw.strip()
ACC = "dee996483598974c337d0777f5ef047c"; SITE = "532b57a6348a4babba29020993949dd7"
EXC = ["/encuestas/calculadora-escanos/", "/encuestas/simulador-pactos/"]
def q(query, v):
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql",
        data=json.dumps({"query": query, "variables": v}).encode(),
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=60))
    if d.get("errors"): print("ERR", d["errors"])
    return d["data"]["viewer"]["accounts"][0]["g"]
Q = """query($a:String!,$f:AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject){viewer{accounts(filter:{accountTag:$a}){
g: rumPageloadEventsAdaptiveGroups(limit:10000, filter:$f){count sum{visits} dimensions{%s}}}}}"""
now = dt.datetime.utcnow()
print("NOW UTC", now.isoformat())
def win(start, end, dims):
    f = {"siteTag": SITE, "datetime_geq": start.strftime("%Y-%m-%dT%H:%M:%SZ"), "datetime_lt": end.strftime("%Y-%m-%dT%H:%M:%SZ"), "requestPath_notin": EXC}
    return q(Q % dims, {"a": ACC, "f": f})
d0 = dt.datetime(2026, 11, 28, 23, 0)  # 0:00 Madrid 29-11
el = now - d0
for name, s in [("HOY 29-11", d0), ("SAB 28-11", d0 - dt.timedelta(days=1)), ("DOM 22-11", d0 - dt.timedelta(days=7))]:
    g = win(s, s + el, "datetimeHour")
    hrs = Counter(); views = 0
    for x in g:
        h = (dt.datetime.strptime(x["dimensions"]["datetimeHour"][:19], "%Y-%m-%dT%H:%M:%S") + dt.timedelta(hours=1)).hour
        hrs[h] += x["sum"]["visits"]; views += x["count"]
    print(name, "TOTAL visits", sum(hrs.values()), "views", views)
    print("  por hora Madrid:", {h: hrs[h] for h in sorted(hrs)})
# last 60 min and since 20:00 Madrid
for lab, s in [("ULT60", now - dt.timedelta(minutes=60)), ("DESDE2130", dt.datetime(2026, 11, 29, 20, 30))]:
    g = win(s, now, "requestPath")
    c = Counter({x["dimensions"]["requestPath"]: x["sum"]["visits"] for x in g})
    pv = Counter({x["dimensions"]["requestPath"]: x["count"] for x in g})
    print(lab, "visits", sum(c.values()), "views", sum(pv.values()))
    for p, n in c.most_common(15): print("   ", n, pv[p], p)
g = win(d0, now, "requestPath")
c = Counter(); pv = Counter()
for x in g: c[x["dimensions"]["requestPath"]] += x["sum"]["visits"]; pv[x["dimensions"]["requestPath"]] += x["count"]
print("TOP HOY (visits, views, path)")
for p, n in c.most_common(20): print("   ", n, pv[p], p)
grp = Counter()
for p, n in c.items():
    k = ("municipio" if p.startswith("/municipio/") else "resultados" if "resultados-elecciones-generales-2026" in p
         else "participacion" if "participacion" in p else "encuestas" if p.startswith("/encuestas/") else "voto-util" if "voto-util" in p
         else "portada" if p == "/" else "actualidad" if p.startswith("/actualidad/") else "elecciones" if p.startswith("/elecciones/") else "otros")
    grp[k] += n
print("GRUPOS", dict(grp.most_common()))
print("ROWS", len(g))
g = win(d0, now, "refererHost")
r = Counter()
for x in g: r[x["dimensions"]["refererHost"]] += x["sum"]["visits"]
print("REFERERS", r.most_common(10))
