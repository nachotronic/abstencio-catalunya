import json, os, sys, urllib.request
from datetime import datetime, timezone
tok = next(p for p in (x.strip().strip('"\'') for x in os.environ["CF"].split()) if p.startswith("cfut_"))
ACC = "dee996483598974c337d0777f5ef047c"; SITE = "532b57a6348a4babba29020993949dd7"
def run(t0, t1):
    qq = '{viewer{accounts(filter:{accountTag:"%s"}){rumPageloadEventsAdaptiveGroups(limit:10000,filter:{siteTag:"%s",datetime_geq:"%s",datetime_lt:"%s",refererHost_like:"%%razon%%"}){count sum{visits} dimensions{date refererHost refererPath requestPath}}}}}' % (ACC, SITE, t0, t1)
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", data=json.dumps({"query": qq}).encode(), headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r))
    if d.get("errors"): print(d["errors"]); sys.exit(1)
    return d["data"]["viewer"]["accounts"][0]["rumPageloadEventsAdaptiveGroups"]
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
for a, b in (("2026-11-01T00:00:00Z", "2026-12-02T00:00:00Z"), ("2026-12-02T00:00:00Z", now)):
    print("== window", a, b)
    for r in sorted(run(a, b), key=lambda r: r["dimensions"]["date"]):
        d = r["dimensions"]; print(r["sum"]["visits"], r["count"], d["date"], d["refererHost"], d["refererPath"], "->", d["requestPath"])
