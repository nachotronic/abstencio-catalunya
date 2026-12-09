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
start = datetime(2026, 12, 8, 23, 0, tzinfo=timezone.utc)  # 9-12 00:00 Madrid
span = now - start
print("NOW UTC", now.strftime(F), "span", span)
def tot(t0, t1):
    rows = run(t0, t1, "requestPath")
    v = sum(r["sum"]["visits"] for r in rows); c = sum(r["count"] for r in rows)
    vi = sum(r["sum"]["visits"] for r in rows if r["dimensions"]["requestPath"].startswith("/insertar/"))
    return v, c, vi, rows
for rep in (1, 2):
    print(f"=== RUN {rep} (same span from 00:00 Madrid)")
    for back in (0, 1, 7):
        a = start - timedelta(days=back)
        v, c, vi, _ = tot(a, a + span)
        print((a + timedelta(hours=1)).date(), f"visits {v} views {c} insertar {vi} sin {v-vi}")
    time.sleep(15)
print("=== full days")
for back in (1, 7):
    a = start - timedelta(days=back)
    v, c, vi, _ = tot(a, a + timedelta(days=1))
    print((a + timedelta(hours=1)).date(), f"visits {v} views {c} insertar {vi} sin {v-vi}")
_, _, _, rows = tot(start, now)
print("== top paths today")
for r in sorted(rows, key=lambda r: -r["sum"]["visits"])[:35]:
    print(r["sum"]["visits"], r["count"], r["dimensions"]["requestPath"])
print("== hours (Madrid) today | 8-12 | 2-12")
H = {}
for back in (0, 1, 7):
    a = start - timedelta(days=back); h = defaultdict(int)
    for r in run(a, a + span, "datetimeHour"):
        t = datetime.fromisoformat(r["dimensions"]["datetimeHour"].replace("Z", "+00:00")) + timedelta(hours=1)
        h[t.hour] += r["sum"]["visits"]
    H[back] = h
for k in range(24):
    if any(H[b].get(k) for b in H): print(k, H[0].get(k, 0), H[1].get(k, 0), H[7].get(k, 0))
print("== referers today")
for r in sorted(run(start, now, "refererHost"), key=lambda r: -r["sum"]["visits"])[:40]:
    print(r["sum"]["visits"], r["dimensions"]["refererHost"])
print("== embeds referers today")
for r in sorted(run(start, now, "refererHost", ',requestPath_like:"/insertar/%"'), key=lambda r: -r["sum"]["visits"])[:25]:
    print(r["sum"]["visits"], r["dimensions"]["refererHost"])
print("== referer host+path+requestPath since 8-12 00:00 Madrid (non-search)")
SKIP = ("google", "bing", "mapaelectoral", "duckduckgo", "yahoo", "ecosia", "qwant", "yandex", "baidu", "brave")
a = start - timedelta(days=1)
rr = run(a, now, "refererHost refererPath requestPath")
for r in sorted(rr, key=lambda r: -r["sum"]["visits"]):
    d = r["dimensions"]; h = d["refererHost"] or ""
    if not h or any(s in h for s in SKIP): continue
    print(r["sum"]["visits"], r["count"], h, d["refererPath"], "->", d["requestPath"])
print("== actualidad paths today")
for r in sorted(rows, key=lambda r: -r["sum"]["visits"]):
    if r["dimensions"]["requestPath"].startswith("/actualidad/"):
        print(r["sum"]["visits"], r["count"], r["dimensions"]["requestPath"])
print("== t.co / x.com referers today by requestPath")
for r in sorted(run(start, now, "refererHost requestPath"), key=lambda r: -r["sum"]["visits"]):
    h = r["dimensions"]["refererHost"] or ""
    if h in ("t.co", "x.com", "twitter.com", "mobile.twitter.com"):
        print(r["sum"]["visits"], h, r["dimensions"]["requestPath"])
print("== larazon / any referer containing razon since 8-12 00:00 Madrid")
for r in sorted(rr, key=lambda r: -r["sum"]["visits"]):
    d = r["dimensions"]; h = d["refererHost"] or ""
    if "razon" in h: print(r["sum"]["visits"], h, d["refererPath"], "->", d["requestPath"])
print("== referer hosts last 14 days containing razon")
for r in run(start - timedelta(days=14), now, "refererHost date", ',refererHost_like:"%razon%"'):
    print(r["sum"]["visits"], r["dimensions"])
