import json, os, sys, urllib.request
from datetime import datetime, timezone
tok = next(p for p in (x.strip().strip('"\'') for x in os.environ["CF"].split()) if p.startswith("cfut_"))
ACC = "dee996483598974c337d0777f5ef047c"; SITE = "532b57a6348a4babba29020993949dd7"
def run(t0, t1, extra):
    qq = '{viewer{accounts(filter:{accountTag:"%s"}){rumPageloadEventsAdaptiveGroups(limit:10000,filter:{siteTag:"%s",datetime_geq:"%s",datetime_lt:"%s"%s}){count sum{visits} dimensions{date refererHost refererPath requestPath}}}}}' % (ACC, SITE, t0, t1, extra)
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", data=json.dumps({"query": qq}).encode(), headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r))
    if d.get("errors"): print(d["errors"]); sys.exit(1)
    return d["data"]["viewer"]["accounts"][0]["rumPageloadEventsAdaptiveGroups"]
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
print("NOW", now)
print("== periodico 28-11 ->")
for r in sorted(run("2026-11-28T00:00:00Z", now, ',refererHost_like:"%periodico%"'), key=lambda r: (r["dimensions"]["date"], -r["sum"]["visits"])):
    d = r["dimensions"]; print(r["sum"]["visits"], r["count"], d["date"], d["refererHost"], d["refererPath"], "->", d["requestPath"])
print("== all non-search referers 6-12 00 Madrid ->")
skip = ("google", "bing", "mapaelectoral", "duckduckgo", "yahoo", "ecosia", "")
agg = {}
for r in run("2026-12-05T23:00:00Z", now, ""):
    d = r["dimensions"]; h = d["refererHost"] or ""
    if any(s and s in h for s in skip[:-1]) or h == "": continue
    k = (d["date"], h, d["refererPath"], d["requestPath"]); agg[k] = agg.get(k, 0) + r["sum"]["visits"] + 0*r["count"]
    agg[k] = agg[k]
for k, v in sorted(agg.items(), key=lambda kv: -kv[1])[:80]:
    print(v, *k)
