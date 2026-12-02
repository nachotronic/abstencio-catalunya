import os, json, urllib.request, datetime as dt
from collections import defaultdict
tok=[p.strip('"\'') for p in os.environ['CF'].split() if p.strip('"\'').startswith('cfut_')][0]
ACC='dee996483598974c337d0777f5ef047c'; SITE='532b57a6348a4babba29020993949dd7'
def q(query):
    r=urllib.request.Request('https://api.cloudflare.com/client/v4/graphql',data=json.dumps({'query':query}).encode(),headers={'Authorization':'Bearer '+tok,'Content-Type':'application/json'})
    d=json.load(urllib.request.urlopen(r))
    if d.get('errors'): print('ERR',d['errors'])
    return d['data']['viewer']['accounts'][0]['g']
def grp(dims,start,end,extra='',limit=10000,order='sum_visits_DESC'):
    return q('{viewer{accounts(filter:{accountTag:"%s"}){g:rumPageloadEventsAdaptiveGroups(limit:%d,orderBy:[%s],filter:{siteTag:"%s",datetime_geq:"%s",datetime_lt:"%s"%s}){count sum{visits} dimensions{%s}}}}}'%(ACC,limit,order,SITE,start,end,extra,dims))
now=dt.datetime.utcnow().replace(microsecond=0)
print('NOW UTC',now)
S='2026-11-21T23:00:00Z'; E=now.strftime('%Y-%m-%dT%H:%M:%SZ')
def madrid(h): return dt.datetime.strptime(h,'%Y-%m-%dT%H:%M:%SZ')+dt.timedelta(hours=1)
tot=defaultdict(lambda:[0,0]); ins=defaultdict(lambda:[0,0])
for extra,store in (('',tot),(',requestPath_like:"/insertar/%"',ins)):
    for r in grp('datetimeHour',S,E,extra):
        m=madrid(r['dimensions']['datetimeHour']); store[m][0]+=r['sum']['visits']; store[m][1]+=r['count']
nm=now+dt.timedelta(hours=1); print('NOW MADRID',nm)
days=defaultdict(lambda:[0,0,0,0]); same=defaultdict(lambda:[0,0])
for m,(v,c) in tot.items():
    d=m.date(); days[d][0]+=v; days[d][1]+=c; days[d][2]+=ins[m][0]
    if m.time()<=nm.time(): same[d][0]+=v; same[d][1]+=ins[m][0]
print('DAY(Madrid) visits views insertar sin_insertar | mismo_tramo visits sin_insertar')
for d in sorted(days): v,c,i,_=days[d]; print(d,v,c,i,v-i,'|',same[d][0],same[d][0]-same[d][1])
print('HOURS 1-12 and 2-12 (Madrid): visits insertar')
for m in sorted(tot):
    if m>=dt.datetime(2026,12,1): print(m.strftime('%d %Hh'),tot[m][0],ins[m][0])
for lab,a,b in (('1-12 22h','2026-12-01T21:00:00Z','2026-12-01T22:00:00Z'),('1-12 21h','2026-12-01T20:00:00Z','2026-12-01T21:00:00Z')):
    print('== TOP PATHS',lab)
    for r in grp('requestPath',a,b,limit=12): print(r['sum']['visits'],r['count'],r['dimensions']['requestPath'])
    print('== TOP REFERERS',lab)
    for r in grp('refererHost',a,b,limit=12): print(r['sum']['visits'],r['dimensions']['refererHost'])
    print('== DEVICE/COUNTRY',lab)
    for r in grp('deviceType countryName',a,b,limit=8): print(r['sum']['visits'],r['dimensions'])
for r in grp('datetimeMinute',"2026-12-01T21:00:00Z","2026-12-01T22:00:00Z",limit=60,order='datetimeMinute_ASC'): print(r['dimensions']['datetimeMinute'][11:16],r['sum']['visits'])
