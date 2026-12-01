# Temporal, solo lectura. No se fusiona a main.
import json,urllib.request,os
raw=os.environ.get('CF','')
tok=next((p.strip().strip('"\'') for p in raw.split() if p.strip().strip('"\'').startswith('cfut_')), raw.strip().strip('"\''))
ACC='dee996483598974c337d0777f5ef047c'; SITE='532b57a6348a4babba29020993949dd7'
def gql(q):
    r=urllib.request.Request('https://api.cloudflare.com/client/v4/graphql',json.dumps({'query':q}).encode(),{'Authorization':'Bearer '+tok,'Content-Type':'application/json'})
    d=json.load(urllib.request.urlopen(r))
    if d.get('errors'): print('ERR',d['errors']); return []
    return d['data']['viewer']['accounts'][0]['g']
def grp(dims,t1,t2,limit=500):
    f='{AND:[{siteTag:"%s"},{datetime_geq:"%s"},{datetime_lt:"%s"}]}'%(SITE,t1,t2)
    return gql('{viewer{accounts(filter:{accountTag:"%s"}){g:rumPageloadEventsAdaptiveGroups(limit:%d,filter:%s,orderBy:[count_DESC]){count sum{visits} dimensions{%s}}}}}'%(ACC,limit,f,' '.join(dims)))
SKIP=['google','mapaelectoral','bing','duckduckgo','yahoo','ecosia','t.co','facebook','instagram','x.com','twitter','linkedin','whatsapp','android-app','telegram','qwant','brave','search','yandex','startpage','chatgpt','perplexity','threads','reddit','youtube','msn','gemini','copilot','claude']
for lab,t1,t2 in [('NUEVO 30-11 20h-01-12 12h Madrid','2026-11-30T19:00:00Z','2026-12-01T11:15:00Z'),('ANTES 27-11..30-11 20h','2026-11-27T00:00:00Z','2026-11-30T19:00:00Z')]:
    print('==',lab)
    rows=grp(['refererHost','refererPath','requestPath'],t1,t2,2000)
    agg={}
    for r in rows:
        h=r['dimensions']['refererHost'] or ''
        if not h or any(s in h for s in SKIP): continue
        a=agg.setdefault(h,[0,0,{}]); a[0]+=r['count']; a[1]+=r['sum']['visits']
        k=(r['dimensions']['refererPath'] or '')[:90]+' -> '+r['dimensions']['requestPath']; a[2][k]=a[2].get(k,0)+r['count']
    for h,(c,v,d) in sorted(agg.items(),key=lambda x:-x[1][0])[:40]:
        print(c,v,h); [print('    ',n,k) for k,n in sorted(d.items(),key=lambda x:-x[1])[:3]]
