import json, os
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
s = AuthorizedSession(service_account.Credentials.from_service_account_info(json.loads(os.environ["GSC_CREDENTIALS"]), scopes=["https://www.googleapis.com/auth/webmasters.readonly"]))
U = "https://searchconsole.googleapis.com/webmasters/v3/sites/sc-domain%3Amapaelectoral.es/searchAnalytics/query"
def q(body):
    r = s.post(U, json=body); r.raise_for_status(); return r.json().get("rows", [])
print("== daily (PT days), dataState all")
for r in q({"startDate": "2026-11-27", "endDate": "2026-12-06", "dimensions": ["date"], "dataState": "all"}):
    print(r["keys"][0], int(r["clicks"]), int(r["impressions"]), round(r["position"], 1))
print("== hourly PT (hourly_all) 25-11..3-12")
for r in q({"startDate": "2026-11-26", "endDate": "2026-12-06", "dimensions": ["hour"], "dataState": "hourly_all", "rowLimit": 500}):
    print(r["keys"][0], int(r["clicks"]), int(r["impressions"]))
print("== top pages 6-12 PT (partial)")
for r in q({"startDate": "2026-12-06", "endDate": "2026-12-06", "dimensions": ["page"], "dataState": "all", "rowLimit": 15}):
    print(int(r["clicks"]), int(r["impressions"]), round(r["position"], 1), r["keys"][0])
print("== top queries 6-12 PT (partial)")
for r in q({"startDate": "2026-12-06", "endDate": "2026-12-06", "dimensions": ["query"], "dataState": "all", "rowLimit": 15}):
    print(int(r["clicks"]), int(r["impressions"]), round(r["position"], 1), r["keys"][0])
