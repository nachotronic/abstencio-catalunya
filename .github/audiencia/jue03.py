import json, os, sys, time, urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
tok = [p.strip().strip('"\'') for p in os.environ["CF"].split()]
tok = next(p for p in tok if p.startswith("cfut_"))
ACC = "dee996483598974c337d0777f5ef047c"; SITE = "532b57a6348a4babba29020993949dd7"
EXCL = ["/encuestas/calculadora-escanos/", "/encuestas/simulador-pactos/"]
def q(query):
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r))
    if d.get("errors"): print(d["errors"]); sys.exit(1)
    return d["data"]["viewer"]["accounts"][0]["rumPageloadEventsAdaptiveGroups"]
def run(t0, t1, dims, extra=""):
    ex = json.dumps(EXCL)
    return q('{viewer{accounts(filter:{accountTag:"%s"}){rumPageloadEventsAdaptiveGroups(limit:10000,filter:{siteTag:"%s",datetime_geq:"%s",datetime_lt:"%s",requestPath_notin:%s%s}){count sum{visits} dimensions{%s}}}}}' % (ACC, SITE, t0, t1, ex, extra, dims))
def madrid(day):  # Madrid day in UTC (CET, +1)
    d = datetime.fromisoformat(day).replace(tzinfo=timezone.utc) - timedelta(hours=1)
    return d.strftime("%Y-%m-%dT%H:%M:%SZ"), (d + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
def total(day):
    a, b = madrid(day)
    rows = run(a, b, "requestPath")
    v = sum(r["sum"]["visits"] for r in rows); c = sum(r["count"] for r in rows)
    vi = sum(r["sum"]["visits"] for r in rows if r["dimensions"]["requestPath"].startswith("/insertar/"))
    return v, c, vi, rows
for rep in (1, 2):
    print(f"=== RUN {rep}")
    for day in ["2026-11-25", "2026-12-01", "2026-12-02", "2026-12-03"]:
        v, c, vi, _ = total(day)
        print(f"{day} visits {v} views {c} insertar {vi} sin {v-vi}")
    time.sleep(20)
day = "2026-12-02"; a, b = madrid(day)
_, _, _, rows = total(day)
print("== top paths")
for r in sorted(rows, key=lambda r: -r["sum"]["visits"])[:30]:
    print(r["sum"]["visits"], r["count"], r["dimensions"]["requestPath"])
print("== hours (Madrid)")
h = defaultdict(int)
for r in run(a, b, "datetimeHour"):
    t = datetime.fromisoformat(r["dimensions"]["datetimeHour"].replace("Z", "+00:00")) + timedelta(hours=1)
    h[t.hour] += r["sum"]["visits"]
for k in sorted(h): print(k, h[k])
print("== referers")
for r in sorted(run(a, b, "refererHost"), key=lambda r: -r["sum"]["visits"])[:20]:
    print(r["sum"]["visits"], r["dimensions"]["refererHost"])
print("== embeds referers")
for r in sorted(run(a, b, "refererHost", ',requestPath_like:"/insertar/%"'), key=lambda r: -r["sum"]["visits"])[:12]:
    print(r["sum"]["visits"], r["dimensions"]["refererHost"])
