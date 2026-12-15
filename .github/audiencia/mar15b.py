import json, os, sys, urllib.request
from datetime import datetime, timedelta, timezone
exec(open(".github/audiencia/mar15.py").read().split("now = datetime")[0])
now = datetime.now(timezone.utc).replace(second=0, microsecond=0)
t0 = datetime(2026,12,8,23,0,tzinfo=timezone.utc)
print("== referer host+requestPath+date for selected hosts since 9-12")
for r in sorted(run(t0, now, "refererHost refererPath requestPath date"), key=lambda r: r["dimensions"]["date"]):
    d=r["dimensions"]; h=d["refererHost"] or ""
    if any(k in h for k in ("recortes","publico.pt","reddit","weloversize","perplexity","facebook","lexis","canva","share.google")):
        print(d["date"], r["sum"]["visits"], r["count"], h, d["refererPath"], "->", d["requestPath"])
print("== new pieces since 14-12 13:00 UTC")
for r in run(datetime(2026,12,14,13,0,tzinfo=timezone.utc), now, "requestPath date"):
    p=r["dimensions"]["requestPath"]
    if any(k in p for k in ("rarezas","sorteo","empate","camerun")):
        print(r["dimensions"]["date"], r["sum"]["visits"], r["count"], p)
