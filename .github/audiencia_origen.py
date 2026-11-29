import os, json, urllib.request, datetime as dt
from collections import Counter, defaultdict
raw = os.environ["CF"]
tok = [p.strip().strip('"\'') for p in raw.split() if p.strip().strip('"\'').startswith("cfut_")]
tok = tok[0] if tok else raw.strip()
ACC = "dee996483598974c337d0777f5ef047c"; SITE = "532b57a6348a4babba29020993949dd7"
EXC = ["/encuestas/calculadora-escanos/", "/encuestas/simulador-pactos/"]
now = dt.datetime.utcnow(); print("NOW UTC", now)
Q = """query($a:String!,$f:AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject){viewer{accounts(filter:{accountTag:$a}){
g: rumPageloadEventsAdaptiveGroups(limit:10000, filter:$f){count sum{visits} dimensions{%s}}}}}"""
def win(s, e, dims):
    f = {"siteTag": SITE, "datetime_geq": s.strftime("%Y-%m-%dT%H:%M:%SZ"), "datetime_lt": e.strftime("%Y-%m-%dT%H:%M:%SZ"), "requestPath_notin": EXC}
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", data=json.dumps({"query": Q % dims, "variables": {"a": ACC, "f": f}}).encode(),
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=60))
    if d.get("errors"): print("ERR", d["errors"])
    return d["data"]["viewer"]["accounts"][0]["g"]
s20 = dt.datetime(2026, 11, 29, 19, 0)
for lab, s in [("DESDE20h HOY", s20), ("MISMA FRANJA SAB", s20 - dt.timedelta(days=1))]:
    g = win(s, s + (now - s20), "refererHost")
    c = Counter()
    for x in g: c[x["dimensions"]["refererHost"]] += x["sum"]["visits"]
    print(lab, "total", sum(c.values())); [print("   ", n, h or "(directo/sin referer)") for h, n in c.most_common(25)]
g = win(s20, now, "refererHost requestPath")
c = defaultdict(Counter)
for x in g: c[x["dimensions"]["refererHost"]][x["dimensions"]["requestPath"]] += x["sum"]["visits"]
for h in ["www.google.com", "", "www.bing.com", "t.co", "news.google.com"]:
    print("DESTINO de", h or "directo", c[h].most_common(8))
# non-search referrers
SE = ("google", "bing", "duckduckgo", "ecosia", "yahoo", "brave", "qwant", "yandex", "mapaelectoral")
otros = Counter({h: sum(v.values()) for h, v in c.items() if h and not any(k in h for k in SE)})
print("REFERERS NO BUSCADOR", otros.most_common(25))
g = win(s20, now, "refererHost refererPath")
for x in sorted(g, key=lambda x: -x["sum"]["visits"]):
    h = x["dimensions"]["refererHost"]
    if h and not any(k in h for k in SE) and x["sum"]["visits"] >= 10: print("  REFPATH", x["sum"]["visits"], h, x["dimensions"]["refererPath"])
g = win(s20, now, "deviceType countryName")
d = Counter(); co = Counter()
for x in g: d[x["dimensions"]["deviceType"]] += x["sum"]["visits"]; co[x["dimensions"]["countryName"]] += x["sum"]["visits"]
print("DEVICE", d.most_common()); print("PAIS", co.most_common(6))

# ---- Search Console
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
from urllib.parse import quote
s = AuthorizedSession(service_account.Credentials.from_service_account_info(json.loads(os.environ["GSC"]), scopes=["https://www.googleapis.com/auth/webmasters.readonly"]))
URL = "https://searchconsole.googleapis.com/webmasters/v3/sites/" + quote("sc-domain:mapaelectoral.es", safe="") + "/searchAnalytics/query"
def gsc(body):
    r = s.post(URL, json=body)
    if r.status_code != 200: print("GSC ERR", r.status_code, r.text[:400]); return []
    return r.json().get("rows", [])
rows = gsc({"startDate": "2026-11-28", "endDate": "2026-11-30", "dimensions": ["hour"], "dataState": "hourly_all", "rowLimit": 100})
print("GSC POR HORA (hora PT del API)")
for r in rows: print("   ", r["keys"][0], int(r["clicks"]), int(r["impressions"]), round(r["position"], 1))
last = rows[-1]["keys"][0] if rows else None
print("GSC ULTIMA HORA CON DATOS", last)
for lab, st, ds in [("29-11 PT (dataState all)", "2026-11-29", "all")]:
    q = gsc({"startDate": st, "endDate": st, "dimensions": ["query"], "dataState": ds, "rowLimit": 40})
    print("GSC QUERIES", lab); [print("   ", int(r["clicks"]), int(r["impressions"]), round(r["position"], 1), r["keys"][0]) for r in q]
    p = gsc({"startDate": st, "endDate": st, "dimensions": ["page"], "dataState": ds, "rowLimit": 15})
    print("GSC PAGES", lab); [print("   ", int(r["clicks"]), int(r["impressions"]), round(r["position"], 1), r["keys"][0]) for r in p]
# hourly with query (evening hours)
q = gsc({"startDate": "2026-11-29", "endDate": "2026-11-30", "dimensions": ["hour", "query"], "dataState": "hourly_all", "rowLimit": 2000})
print("GSC HOUR+QUERY rows", len(q))
byq = Counter(); impq = Counter(); hrs = set()
for r in q:
    h = r["keys"][0]
    if h >= "2026-11-29T11:00": byq[r["keys"][1]] += r["clicks"]; impq[r["keys"][1]] += r["impressions"]; hrs.add(h)
print("GSC QUERIES desde 11:00 PT (=20:00 Madrid), horas:", sorted(hrs))
for k, n in byq.most_common(30): print("   ", int(n), int(impq[k]), k)
