import json, os
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
s = AuthorizedSession(service_account.Credentials.from_service_account_info(json.loads(os.environ["GSC_CREDENTIALS"]), scopes=["https://www.googleapis.com/auth/webmasters.readonly"]))
U = "https://searchconsole.googleapis.com/webmasters/v3/sites/sc-domain%3Amapaelectoral.es/searchAnalytics/query"
def q(body):
    r = s.post(U, json=body); r.raise_for_status(); return r.json().get("rows", [])
print("== daily")
for r in q({"startDate": "2026-12-09", "endDate": "2026-12-23", "dimensions": ["date"], "dataState": "all"}):
    print(r["keys"][0], int(r["clicks"]), int(r["impressions"]), round(r["position"], 1))
for lab, a, b in (("7d", "2026-12-16", "2026-12-22"), ("28d", "2026-11-25", "2026-12-22")):
    rows = q({"startDate": a, "endDate": b, "dimensions": ["query"], "dataState": "all", "rowLimit": 5000})
    print(f"== {lab} {a}..{b} queries total {len(rows)}")
    print("-- top by clicks")
    for r in sorted(rows, key=lambda r: -r["clicks"])[:40]:
        print(int(r["clicks"]), int(r["impressions"]), round(r["ctr"]*100,1), round(r["position"],1), r["keys"][0])
    print("-- pos<=3 and impr>=50, by impressions")
    for r in sorted([r for r in rows if r["position"]<=3 and r["impressions"]>=50], key=lambda r: -r["impressions"])[:50]:
        print(int(r["clicks"]), int(r["impressions"]), round(r["ctr"]*100,1), round(r["position"],1), r["keys"][0])
    print("-- pos 3-10 and impr>=200 (opportunity)")
    for r in sorted([r for r in rows if 3<r["position"]<=10 and r["impressions"]>=200], key=lambda r: -r["impressions"])[:30]:
        print(int(r["clicks"]), int(r["impressions"]), round(r["ctr"]*100,1), round(r["position"],1), r["keys"][0])
print("== 7d query+page for pos<=3 impr>=50")
for r in sorted(q({"startDate": "2026-12-16", "endDate": "2026-12-22", "dimensions": ["query","page"], "dataState": "all", "rowLimit": 5000}), key=lambda r: -r["impressions"]):
    if r["position"]<=3 and r["impressions"]>=50: print(int(r["clicks"]), int(r["impressions"]), round(r["position"],1), r["keys"][0], "|", r["keys"][1])
