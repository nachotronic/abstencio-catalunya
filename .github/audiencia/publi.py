import os, json, urllib.request, datetime as dt
from collections import Counter, defaultdict
raw = os.environ["CF"]
tok = [p.strip().strip('"\'') for p in raw.split() if p.strip().strip('"\'').startswith("cfut_")]
tok = tok[0] if tok else raw.strip()
ACC = "dee996483598974c337d0777f5ef047c"
EXC = ["/encuestas/calculadora-escanos/", "/encuestas/simulador-pactos/"]
Q = """query($a:String!,$f:AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject){viewer{accounts(filter:{accountTag:$a}){
g: rumPageloadEventsAdaptiveGroups(limit:10000, filter:$f){count sum{visits} dimensions{%s}}}}}"""
def win(site, s, e, dims, exc=True):
    f = {"siteTag": site, "datetime_geq": s.strftime("%Y-%m-%dT%H:%M:%SZ"), "datetime_lt": e.strftime("%Y-%m-%dT%H:%M:%SZ")}
    if exc: f["requestPath_notin"] = EXC
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", data=json.dumps({"query": Q % dims, "variables": {"a": ACC, "f": f}}).encode(),
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=120))
    if d.get("errors"): print("ERR", d["errors"]); return []
    return d["data"]["viewer"]["accounts"][0]["g"]
now = dt.datetime.utcnow(); print("NOW UTC", now)
start = dt.datetime(2026, 8, 31, 22, 0)
for SITE in ["532b57a6348a4babba29020993949dd7", "2b68033e82044a929a32f9a166ebe68e"]:
    vis = Counter(); pv = Counter(); pvall = Counter(); dev = defaultdict(Counter); ctry = defaultdict(Counter)
    s = start
    while s < now:
        e = min(s + dt.timedelta(days=20), now)
        for x in win(SITE, s, e, "datetimeHour"):
            d = (dt.datetime.strptime(x["dimensions"]["datetimeHour"][:19], "%Y-%m-%dT%H:%M:%S") + dt.timedelta(hours=1 if x["dimensions"]["datetimeHour"][5:7] in ("11","12","01","02","03") or x["dimensions"]["datetimeHour"]>="2026-10-25T01" else 2)).date()
            vis[d] += x["sum"]["visits"]; pv[d] += x["count"]
        for x in win(SITE, s, e, "datetimeHour", exc=False):
            d = (dt.datetime.strptime(x["dimensions"]["datetimeHour"][:19], "%Y-%m-%dT%H:%M:%S") + dt.timedelta(hours=1 if x["dimensions"]["datetimeHour"]>="2026-10-25T01" else 2)).date()
            pvall[d] += x["count"]
        for x in win(SITE, s, e, "date deviceType"):
            dev[x["dimensions"]["date"][:7]][x["dimensions"]["deviceType"]] += x["count"]
        for x in win(SITE, s, e, "date countryName"):
            ctry[x["dimensions"]["date"][:7]][x["dimensions"]["countryName"]] += x["count"]
        s = e
    print("=== SITE", SITE)
    print("fecha_madrid,visitas,vistas_sin_calc,vistas_todas")
    for d in sorted(vis): print(f"{d},{vis[d]},{pv[d]},{pvall[d]}")
    m = defaultdict(lambda: [0, 0, 0, 0])
    for d in vis: k = str(d)[:7]; m[k][0] += vis[d]; m[k][1] += pv[d]; m[k][2] += pvall[d]; m[k][3] += 1
    print("MES visitas vistas vistas_todas dias", dict(m))
    for k in sorted(dev): print("DEV", k, dict(dev[k]))
    for k in sorted(ctry): t = sum(ctry[k].values()); print("PAIS", k, t, ctry[k].most_common(6))
# GSC daily clicks, full history
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
from urllib.parse import quote
ss = AuthorizedSession(service_account.Credentials.from_service_account_info(json.loads(os.environ["GSC"]), scopes=["https://www.googleapis.com/auth/webmasters.readonly"]))
URL = "https://searchconsole.googleapis.com/webmasters/v3/sites/" + quote("sc-domain:mapaelectoral.es", safe="") + "/searchAnalytics/query"
r = ss.post(URL, json={"startDate": "2025-07-01", "endDate": "2026-11-30", "dimensions": ["date"], "dataState": "all", "rowLimit": 1000})
rows = r.json().get("rows", []) if r.status_code == 200 else print("GSC ERR", r.text[:300]) or []
mm = defaultdict(lambda: [0, 0, 0])
for x in rows: k = x["keys"][0][:7]; mm[k][0] += int(x["clicks"]); mm[k][1] += int(x["impressions"]); mm[k][2] += 1
print("GSC MES clics impr dias"); [print("  ", k, v) for k, v in sorted(mm.items())]
print("GSC DIA"); [print("  ", x["keys"][0], int(x["clicks"])) for x in rows if x["keys"][0] >= "2026-08-15"]
