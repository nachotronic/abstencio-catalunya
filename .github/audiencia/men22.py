import json, os, sys, time, urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
tok = [p.strip().strip('"\'') for p in os.environ["CF"].split()]
tok = next(p for p in tok if p.startswith("cfut_"))
ACC = "dee996483598974c337d0777f5ef047c"; SITE = "532b57a6348a4babba29020993949dd7"
EXCL = ["/encuestas/calculadora-escanos/", "/encuestas/simulador-pactos/"]
F = "%Y-%m-%dT%H:%M:%SZ"
def q(query):
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r))
    if d.get("errors"): print(d["errors"]); sys.exit(1)
    return d["data"]["viewer"]["accounts"][0]["rumPageloadEventsAdaptiveGroups"]
def run(t0, t1, dims, extra=""):
    return q('{viewer{accounts(filter:{accountTag:"%s"}){rumPageloadEventsAdaptiveGroups(limit:10000,filter:{siteTag:"%s",datetime_geq:"%s",datetime_lt:"%s",requestPath_notin:%s%s}){count sum{visits} dimensions{%s}}}}}' % (ACC, SITE, t0.strftime(F), t1.strftime(F), json.dumps(EXCL), extra, dims))
now = datetime.now(timezone.utc).replace(second=0, microsecond=0)
start = datetime(2026, 12, 18, 23, 0, tzinfo=timezone.utc)  # 19-12 00:00 Madrid
print("NOW UTC", now.strftime(F))
SKIP = ("google", "bing", "mapaelectoral", "duckduckgo", "yahoo", "ecosia", "qwant", "yandex", "baidu", "brave")
print("== referer host+path+requestPath since 19-12 00:00 Madrid (non-search)")
for r in sorted(run(start, now, "refererHost refererPath requestPath date"), key=lambda r: -r["sum"]["visits"]):
    d = r["dimensions"]; h = d["refererHost"] or ""
    if not h or any(s in h for s in SKIP): continue
    print(r["sum"]["visits"], d["date"], h, d["refererPath"], "->", d["requestPath"])
print("== embeds referers since 19-12")
for r in sorted(run(start, now, "refererHost", ',requestPath_like:"/insertar/%"'), key=lambda r: -r["sum"]["visits"])[:25]:
    print(r["sum"]["visits"], r["dimensions"]["refererHost"])
print("== new referer hosts: since 19-12 not seen 15-11..18-12")
old=set((r["dimensions"]["refererHost"] or "") for r in run(datetime(2026,11,14,23,0,tzinfo=timezone.utc), start, "refererHost"))
for r in sorted(run(start, now, "refererHost"), key=lambda r: -r["sum"]["visits"]):
    h=r["dimensions"]["refererHost"] or ""
    if h not in old: print(r["sum"]["visits"], h)
print("== daily 15-12..")
for r in sorted(run(datetime(2026,12,14,23,0,tzinfo=timezone.utc), now, "date"), key=lambda r: r["dimensions"]["date"]):
    print(r["dimensions"]["date"], r["sum"]["visits"])
