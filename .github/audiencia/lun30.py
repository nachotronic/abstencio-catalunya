import os, json, urllib.request, datetime as dt
from collections import Counter, defaultdict
raw = os.environ["CF"]
tok = [p.strip().strip('"\'') for p in raw.split() if p.strip().strip('"\'').startswith("cfut_")]
tok = tok[0] if tok else raw.strip()
ACC = "dee996483598974c337d0777f5ef047c"; SITE = "532b57a6348a4babba29020993949dd7"
Q = """query($a:String!,$f:AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject){viewer{accounts(filter:{accountTag:$a}){
g: rumPageloadEventsAdaptiveGroups(limit:10000, filter:$f){count sum{visits} dimensions{%s}}}}}"""
def win(s, e, dims):
    f = {"siteTag": SITE, "datetime_geq": s.strftime("%Y-%m-%dT%H:%M:%SZ"), "datetime_lt": e.strftime("%Y-%m-%dT%H:%M:%SZ")}
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", data=json.dumps({"query": Q % dims, "variables": {"a": ACC, "f": f}}).encode(),
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=90))
    if d.get("errors"): print("ERR", d["errors"])
    return d["data"]["viewer"]["accounts"][0]["g"]
now = dt.datetime.utcnow(); print("NOW UTC", now)
cut = dt.datetime(2026, 11, 30, 13, 57)
old = set(x["dimensions"]["refererHost"] for x in win(dt.datetime(2026, 11, 1), cut, "refererHost"))
g = win(cut, now, "refererHost refererPath requestPath")
agg = defaultdict(Counter); tot = Counter()
for x in g:
    d = x["dimensions"]; tot[d["refererHost"]] += x["count"]; agg[d["refererHost"]][(d["refererPath"], d["requestPath"])] += x["count"]
print("DESDE 14:57 hosts (vistas) NUEVO=no visto antes en noviembre")
SE = ("google", "bing", "duckduckgo", "ecosia", "yahoo", "brave", "qwant", "yandex", "mapaelectoral", "localhost")
for h, n in tot.most_common(60):
    if any(k in h for k in SE) or not h: continue
    print("   ", n, "NUEVO" if h not in old else "", h, agg[h].most_common(3))
