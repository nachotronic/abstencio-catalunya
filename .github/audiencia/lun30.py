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
# today so far
el = now - d30
for lab, s in [("LUN 30-11 HOY", d30), ("DOM 29-11 misma hora", d29), ("LUN 23-11 misma hora", d30 - dt.timedelta(days=7))]:
    h, v = hours(s, s + el); print(lab, "visits", sum(h.values()), "views", v); print("  horas", dict(sorted(h.items())))
c, pv, n = paths(d30, now); print("HOY rows", n, "GRUPOS", grp(c))
for p, k in c.most_common(25): print("   ", k, pv[p], p)
r = refs(d30, now); print("HOY REF total", sum(r.values())); [print("   ", k, h or "(directo)") for h, k in r.most_common(15)]
g = win(d30, now, "deviceType"); print("HOY DEVICE", [(x["dimensions"]["deviceType"], x["sum"]["visits"]) for x in g])
act = Counter({p: k for p, k in c.items() if p.startswith("/actualidad/")})
print("ACTUALIDAD HOY"); [print("   ", k, pv[p], p) for p, k in act.most_common(30)]
c2, pv2, _ = paths(now - dt.timedelta(minutes=60), now); print("ULT60 visits", sum(c2.values()))
s1247 = dt.datetime(2026, 11, 30, 11, 47)
c3, pv3, _ = paths(s1247, now); print("DESDE 12:47 visits", sum(c3.values()))
for p, k in c3.most_common(15): print("   ", k, pv3[p], p)
for lab, s in [("HOY", d30), ("DOM misma hora", d29)]:
    g = win(s, s + el, "refererHost", None) if False else None
F = {"siteTag": SITE, "datetime_geq": d30.strftime("%Y-%m-%dT%H:%M:%SZ"), "datetime_lt": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "requestPath": "/insertar/"}
r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", data=json.dumps({"query": Q % "refererHost", "variables": {"a": ACC, "f": F}}).encode(), headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
g = json.load(urllib.request.urlopen(r, timeout=90))["data"]["viewer"]["accounts"][0]["g"]
print("INSERTAR visits por host", sorted([(x["sum"]["visits"], x["dimensions"]["refererHost"]) for x in g], reverse=True)[:12])
