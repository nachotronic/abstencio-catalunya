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
a = datetime(2026,12,23,18,0,tzinfo=timezone.utc)
H = ["amp.elperiodico.com","www.elperiodico.com","elperiodico.com","legal-removals.corp.google.com","ost.lexisnexisrisk.eu","jodergiova.neocities.org","l.meta.ai","cadenaser.com","www.castelloninformacion.com","obarbanza.gal","www.facebook.com","m.facebook.com","facebook.com","l.instagram.com","www.canva.com","leganesactivo.com","t.co"]
for rep in (1,2):
    print("=== drill run", rep)
    for r in sorted(run(a, now, "date refererHost refererPath requestPath", ',refererHost_in:%s' % json.dumps(H)), key=lambda r: (r["dimensions"]["refererHost"], r["dimensions"]["date"])):
        d=r["dimensions"]; print(d["date"], r["sum"]["visits"], r["count"], d["refererHost"], d["refererPath"], "->", d["requestPath"])
    time.sleep(10)
start = datetime(2026, 12, 28, 23, 0, tzinfo=timezone.utc)
print("== all referer hosts today")
for r in sorted(run(start, now, "refererHost"), key=lambda r: -r["sum"]["visits"])[:30]:
    print(r["sum"]["visits"], r["dimensions"]["refererHost"])
print("== 15h Madrid today top paths + referers")
t0 = datetime(2026,12,29,14,0,tzinfo=timezone.utc)
for r in sorted(run(t0, t0+timedelta(hours=1), "requestPath refererHost"), key=lambda r: -r["sum"]["visits"])[:20]:
    print(r["sum"]["visits"], r["dimensions"]["requestPath"], r["dimensions"]["refererHost"])
print("== referers to abstencion-psoe and investidura today")
for r in sorted(run(start, now, "requestPath refererHost", ',requestPath_in:["/actualidad/abstencion-psoe-investidura-feijoo-29n/","/actualidad/despues-elecciones-generales-29n-investidura/"]'), key=lambda r: -r["sum"]["visits"]):
    print(r["sum"]["visits"], r["dimensions"]["requestPath"], r["dimensions"]["refererHost"])
