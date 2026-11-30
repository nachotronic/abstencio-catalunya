import os, json, urllib.request, datetime as dt
from collections import Counter, defaultdict
raw = os.environ["CF"]
tok = [p.strip().strip('"\'') for p in raw.split() if p.strip().strip('"\'').startswith("cfut_")]
tok = tok[0] if tok else raw.strip()
ACC = "dee996483598974c337d0777f5ef047c"; SITE = "532b57a6348a4babba29020993949dd7"
Q = """query($a:String!,$f:AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject){viewer{accounts(filter:{accountTag:$a}){
g: rumPageloadEventsAdaptiveGroups(limit:10000, filter:$f){count sum{visits} dimensions{%s}}}}}"""
def win(s, e, dims, extra=None):
    f = {"siteTag": SITE, "datetime_geq": s.strftime("%Y-%m-%dT%H:%M:%SZ"), "datetime_lt": e.strftime("%Y-%m-%dT%H:%M:%SZ")}
    f.update(extra or {})
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", data=json.dumps({"query": Q % dims, "variables": {"a": ACC, "f": f}}).encode(),
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=90))
    if d.get("errors"): print("ERR", d["errors"])
    return d["data"]["viewer"]["accounts"][0]["g"]
now = dt.datetime.utcnow(); print("NOW UTC", now)
s = dt.datetime(2026, 11, 22, 23, 0)
F = {"requestPath_like": "/insertar%"}
g = win(s, now, "requestPath refererHost refererPath", F)
print("INSERTAR por referer (visits, views)")
for x in sorted(g, key=lambda x: -x["count"])[:60]:
    d = x["dimensions"]; print("   ", x["sum"]["visits"], x["count"], d["requestPath"], d["refererHost"], d["refererPath"])
g = win(s, now, "refererHost datetimeHour", F)
first = {}; byday = defaultdict(Counter)
for x in g:
    h = x["dimensions"]["refererHost"]; t = x["dimensions"]["datetimeHour"]
    if h not in first or t < first[h]: first[h] = t
    byday[h][t[:10]] += x["count"]
print("PRIMERA HORA (UTC) y vistas por dia")
for h in sorted(byday, key=lambda h: -sum(byday[h].values()))[:20]: print("   ", h, first[h], dict(sorted(byday[h].items())))
