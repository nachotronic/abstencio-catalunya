import json, os
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
s = AuthorizedSession(service_account.Credentials.from_service_account_info(json.loads(os.environ["GSC_CREDENTIALS"]), scopes=["https://www.googleapis.com/auth/webmasters.readonly"]))
U = "https://searchconsole.googleapis.com/webmasters/v3/sites/sc-domain%3Amapaelectoral.es/searchAnalytics/query"
def q(a, b, dims, extra=None):
    out=[]; start=0
    while True:
        body={"startDate":a,"endDate":b,"dimensions":dims,"rowLimit":25000,"startRow":start,"dataState":"final"}
        if extra: body.update(extra)
        r=s.post(U,json=body); r.raise_for_status(); rows=r.json().get("rows",[])
        out+=rows
        if len(rows)<25000: return out
        start+=25000
W={"A":("2026-12-08","2026-12-14"),"B":("2026-12-15","2026-12-21"),"C":("2026-12-22","2026-12-28")}
D={k:{r["keys"][0]:r for r in q(a,b,["query"])} for k,(a,b) in W.items()}
for k in D: print("window",k,W[k],"queries",len(D[k]), "clicks", int(sum(r["clicks"] for r in D[k].values())))
def row(qr):
    c=D["C"][qr]; b=D["B"].get(qr); a=D["A"].get(qr)
    f=lambda r: f'{int(r["clicks"])}/{int(r["impressions"])}/{r["position"]:.1f}' if r else "-"
    return f'{f(c):>16} | B {f(b):>16} | A {f(a):>16} | {qr}'
print("== TOP 60 by clicks C (22-28 dic): clics/impr/pos | B 15-21 | A 8-14")
for qr in sorted(D["C"], key=lambda x:-D["C"][x]["clicks"])[:60]: print(row(qr))
print("== NEW or RISING: impr C>=40, pos C<=10, and (absent in B or impr B < C/2 or pos improved >=2)")
L=[]
for qr,c in D["C"].items():
    b=D["B"].get(qr)
    if c["impressions"]>=40 and c["position"]<=10 and (b is None or b["impressions"]<c["impressions"]/2 or b["position"]-c["position"]>=2):
        L.append(qr)
for qr in sorted(L,key=lambda x:-D["C"][x]["impressions"])[:80]: print(row(qr))
print("== near top: impr C>=100 pos 4-15 (opportunities)")
for qr in sorted([x for x,c in D["C"].items() if c["impressions"]>=100 and 4<=c["position"]<=15], key=lambda x:-D["C"][x]["impressions"])[:40]: print(row(qr))
print("== 23-M related (municipal|autonom|2027|alcald|23m|mayo) C top 50 by impr")
import re
R=re.compile(r"municipal|auton|2027|alcald|23m|23-m|mayo|concejal|ayuntamiento")
for qr in sorted([x for x in D["C"] if R.search(x)], key=lambda x:-D["C"][x]["impressions"])[:50]: print(row(qr))
print("== pages C top 40 with B")
P={k:{r["keys"][0]:r for r in q(a,b,["page"])} for k,(a,b) in W.items() if k in "BC"}
for p in sorted(P["C"], key=lambda x:-P["C"][x]["clicks"])[:40]:
    c=P["C"][p]; b=P["B"].get(p)
    print(int(c["clicks"]), int(c["impressions"]), round(c["position"],1), "| B", (int(b["clicks"]), int(b["impressions"]), round(b["position"],1)) if b else "-", p)
