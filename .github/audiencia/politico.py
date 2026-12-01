import json,collections,urllib.request,os
raw=os.environ.get('CF','')
tok=next((p.strip().strip('"\'') for p in raw.split() if p.strip().strip('"\'').startswith('cfut_')), raw.strip().strip('"\''))
ACC='dee996483598974c337d0777f5ef047c'; SITE='532b57a6348a4babba29020993949dd7'
def call(q):
    r=urllib.request.Request('https://api.cloudflare.com/client/v4/graphql',json.dumps({'query':q}).encode(),{'Authorization':'Bearer '+tok,'Content-Type':'application/json'})
    try: d=json.load(urllib.request.urlopen(r))
    except Exception as e: print('EXC',e); return None
    if d.get('errors'): print('ERR',json.dumps(d['errors'])[:600]); return None
    return d['data']
def rum(dims,t1,t2,extra='',limit=5000):
    f='{AND:[{siteTag:"%s"},{datetime_geq:"%s"},{datetime_lt:"%s"}%s]}'%(SITE,t1,t2,extra)
    q='{viewer{accounts(filter:{accountTag:"%s"}){g:rumPageloadEventsAdaptiveGroups(limit:%d,filter:%s,orderBy:[sum_visits_DESC]){count sum{visits} dimensions{%s}}}}}'%(ACC,limit,f,' '.join(dims))
    d=call(q); return d['viewer']['accounts'][0]['g'] if d else []
NOW='2026-12-01T09:00:00Z'
# 1 referers since 07Z today (8:00 Madrid)
for r in rum(['refererHost'],'2026-12-01T07:00:00Z',NOW,limit=200): print('REF',r['dimensions']['refererHost'] or '(vacio)',r['sum']['visits'],r['count'])
# 2 politico / mail referers since 29-11
for pat in ['%politico%','%mail%','%outlook%','%substack%','%newsletter%','%link%','%t.co%','%lnkd%']:
    for r in rum(['refererHost','refererPath','requestPath','datetimeHour'],'2026-11-29T00:00:00Z',NOW,',{refererHost_like:"%s"}'%pat,200):
        d=r['dimensions']; print('PAT',pat,d['datetimeHour'],d['refererHost'],d['refererPath'],d['requestPath'],r['sum']['visits'],r['count'])
# 3 hourly totals today vs yesterday vs 24-11
for day in ['2026-12-01','2026-11-30','2026-11-24']:
    hh=collections.Counter()
    for r in rum(['datetimeHour'],day+'T04:00:00Z',day+'T09:00:00Z'): hh[r['dimensions']['datetimeHour'][11:13]]+=r['sum']['visits']
    print('HORAS',day,sorted(hh.items()))
# 4 paths per hour today 06-09Z, excluding insertar
for h in ['06','07','08']:
    for r in rum(['requestPath'],'2026-12-01T%s:00:00Z'%h,'2026-12-01T%02d:00:00Z'%(int(h)+1),',{requestPath_notlike:"/insertar/%"}',25):
        print('PATH',h,r['dimensions']['requestPath'],r['sum']['visits'],r['count'])
# 5 candidate pieces by hour since 30-11 with referer
for pat in ['%vuelco%','%psoe-pp%','%psoe-al-pp%','%secciones%']:
    for r in rum(['requestPath','datetimeHour','refererHost'],'2026-11-30T00:00:00Z',NOW,',{requestPath_like:"%s"}'%pat,300):
        d=r['dimensions']; print('PIEZA',pat,d['datetimeHour'],d['requestPath'],d['refererHost'] or '(vacio)',r['sum']['visits'],r['count'])
# 6 zone-level http requests: utm / politico referer
d=None
try:
    r=urllib.request.Request('https://api.cloudflare.com/client/v4/zones?name=mapaelectoral.es',headers={'Authorization':'Bearer '+tok})
    z=json.load(urllib.request.urlopen(r)); print('ZONES',[(x['id'],x['plan']['name']) for x in z['result']])
    ZID=z['result'][0]['id']
except Exception as e: print('ZONEEXC',e); ZID=None
if ZID:
    for flt,dims in [(',{clientRequestQuery_like:"%utm%"}','clientRequestPath clientRequestQuery datetimeHour'),(',{clientRequestReferer_like:"%politico%"}','clientRequestPath clientRequestReferer datetimeHour')]:
        q='{viewer{zones(filter:{zoneTag:"%s"}){g:httpRequestsAdaptiveGroups(limit:200,filter:{AND:[{datetime_geq:"2026-11-30T23:00:00Z"},{datetime_lt:"%s"}%s]},orderBy:[count_DESC]){count dimensions{%s}}}}}'%(ZID,NOW,flt,dims)
        dd=call(q)
        if dd:
            for r in dd['viewer']['zones'][0]['g']: print('ZONE',r['count'],r['dimensions'])
