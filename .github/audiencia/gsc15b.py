exec(open(".github/audiencia/gsc15.py").read().split('print("== daily')[0])
from collections import defaultdict
def typ(u):
    p=u.split("mapaelectoral.es",1)[1]
    if p=="/": return "portada"
    return "/"+p.strip("/").split("/")[0]
for day in ("2026-12-07","2026-12-11","2026-12-12","2026-12-13","2026-12-14"):
    agg=defaultdict(lambda:[0,0,0.0])
    for r in q({"startDate":day,"endDate":day,"dimensions":["page"],"dataState":"all","rowLimit":25000}):
        a=agg[typ(r["keys"][0])]; a[0]+=r["clicks"]; a[1]+=r["impressions"]; a[2]+=r["position"]*r["impressions"]
    print("==",day)
    for k,a in sorted(agg.items(), key=lambda x:-x[1][1])[:8]:
        print(k, int(a[0]), int(a[1]), round(a[2]/a[1],1))
print("== portada + home queries by day")
for r in q({"startDate":"2026-12-07","endDate":"2026-12-14","dimensions":["date"],"dimensionFilterGroups":[{"filters":[{"dimension":"page","operator":"equals","expression":"https://mapaelectoral.es/"}]}],"dataState":"all"}):
    print(r["keys"][0], int(r["clicks"]), int(r["impressions"]), round(r["position"],1))
print("== query 'mapa electoral' by day")
for r in q({"startDate":"2026-12-07","endDate":"2026-12-14","dimensions":["date"],"dimensionFilterGroups":[{"filters":[{"dimension":"query","operator":"equals","expression":"mapa electoral"}]}],"dataState":"all"}):
    print(r["keys"][0], int(r["clicks"]), int(r["impressions"]), round(r["position"],1))
