import os, json, urllib.request, datetime as dt
from collections import Counter
raw = os.environ["CF"]
tok = [p.strip().strip('"\'') for p in raw.split() if p.strip().strip('"\'').startswith("cfut_")]
tok = tok[0] if tok else raw.strip()
ACC = "dee996483598974c337d0777f5ef047c"; SITE = "532b57a6348a4babba29020993949dd7"
EXC = ["/encuestas/calculadora-escanos/", "/encuestas/simulador-pactos/"]
Q = """query($a:String!,$f:AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject){viewer{accounts(filter:{accountTag:$a}){
g: rumPageloadEventsAdaptiveGroups(limit:10000, filter:$f){count sum{visits} dimensions{%s}}}}}"""
def q(s, e, dims, extra=None):
    f = {"siteTag": SITE, "datetime_geq": s.strftime("%Y-%m-%dT%H:%M:%SZ"), "datetime_lt": e.strftime("%Y-%m-%dT%H:%M:%SZ"), "requestPath_notin": EXC}
    if extra: f.update(extra)
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", data=json.dumps({"query": Q % dims, "variables": {"a": ACC, "f": f}}).encode(),
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=90))
    if d.get("errors"): print("ERR", d["errors"])
    return d["data"]["viewer"]["accounts"][0]["g"]
def tot(s, e, extra=None):
    g = q(s, e, "date", extra); return sum(x["sum"]["visits"] for x in g), sum(x["count"] for x in g)
def hours(s, e):
    hrs = Counter()
    for x in q(s, e, "datetimeHour"):
        h = dt.datetime.strptime(x["dimensions"]["datetimeHour"][:19], "%Y-%m-%dT%H:%M:%S") + dt.timedelta(hours=1)
        hrs[h.strftime("%d %H")] += x["sum"]["visits"]
    return dict(sorted(hrs.items()))
INS = {"requestPath": "/insertar/"}
now = dt.datetime.utcnow(); print("NOW UTC", now)
D = lambda d: dt.datetime(2026, 11, 30, 23) - dt.timedelta(days=d)  # start of Madrid day; D(0)=1-12
for lab, k in [("DIA 30-11", 1), ("DIA 29-11", 2), ("DIA 28-11", 3), ("DIA 23-11", 8)]:
    s = D(k); v, pv = tot(s, s + dt.timedelta(days=1)); iv, ipv = tot(s, s + dt.timedelta(days=1), INS)
    print(lab, "visits", v, "views", pv, "| insertar visits", iv, "views", ipv, "| sin insertar", v - iv)
s = D(1); print("HORAS 30-11", hours(s, s + dt.timedelta(days=1)))
g = q(s, s + dt.timedelta(days=1), "refererHost", INS)
print("INSERTAR 30-11 por host", sorted([(x["sum"]["visits"], x["dimensions"]["refererHost"]) for x in g], reverse=True)[:12])
g = q(s, s + dt.timedelta(days=1), "refererHost"); c = Counter()
for x in g: c[x["dimensions"]["refererHost"]] += x["sum"]["visits"]
print("REF 30-11", c.most_common(10))
g = q(s, s + dt.timedelta(days=1), "requestPath"); c = Counter()
for x in g: c[x["dimensions"]["requestPath"]] += x["sum"]["visits"]
print("TOP 30-11", c.most_common(15))
el = now - D(0)
for lab, k in [("HOY 1-12", 0), ("LUN 30-11 misma hora", 1), ("MAR 24-11 misma hora", 7)]:
    s = D(k); v, pv = tot(s, s + el); iv, ipv = tot(s, s + el, INS)
    print(lab, "visits", v, "views", pv, "| insertar", iv, "| sin insertar", v - iv)
print("HORAS HOY", hours(D(0), now))
g = q(D(0), now, "refererHost", INS)
print("INSERTAR HOY por host", sorted([(x["sum"]["visits"], x["dimensions"]["refererHost"]) for x in g], reverse=True)[:10])
g = q(D(0), now, "requestPath"); c = Counter()
for x in g: c[x["dimensions"]["requestPath"]] += x["sum"]["visits"]
print("TOP HOY", c.most_common(12))
