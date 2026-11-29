# Temporal, solo lectura: 29-11. No se fusiona a main.
import json,collections,urllib.request,os,datetime
raw=os.environ.get('CF','')
tok=next((p.strip().strip('"\'') for p in raw.split() if p.strip().strip('"\'').startswith('cfut_')), raw.strip().strip('"\''))
ACC='dee996483598974c337d0777f5ef047c'; SITE='532b57a6348a4babba29020993949dd7'
EXC=['/encuestas/calculadora-escanos/','/encuestas/simulador-pactos/']
AND='/actualidad/encuestas-andorra-29n/'
def gql(q):
    r=urllib.request.Request('https://api.cloudflare.com/client/v4/graphql',json.dumps({'query':q}).encode(),{'Authorization':'Bearer '+tok,'Content-Type':'application/json'})
    d=json.load(urllib.request.urlopen(r))
    if d.get('errors'): print('ERR',d['errors']); return []
    return d['data']['viewer']['accounts'][0]['g']
def grp(dims,limit,t1,t2,extra=''):
    f='{AND:[{siteTag:"%s"},{datetime_geq:"%s"},{datetime_lt:"%s"},{requestPath_notin:%s}%s]}'%(SITE,t1,t2,json.dumps(EXC),extra)
    q='{viewer{accounts(filter:{accountTag:"%s"}){g:rumPageloadEventsAdaptiveGroups(limit:%d,filter:%s,orderBy:[sum_visits_DESC]){count sum{visits} dimensions{%s}}}}}'%(ACC,limit,f,' '.join(dims))
    return gql(q)
Z=lambda d:d.strftime('%Y-%m-%dT%H:%M:00Z')
D=datetime.timedelta
now=datetime.datetime.utcnow().replace(second=0,microsecond=0)
HOY=datetime.datetime(2026,11,28,23)
corte=now-HOY
print('CORTE',Z(now),'madrid',(now+D(hours=1)).strftime('%H:%M'))
def hora(r): return (datetime.datetime.strptime(r['dimensions']['datetimeHour'][:13],'%Y-%m-%dT%H')+D(hours=1)).hour
def refn(h):
    h=h or '(directo)'
    if 'google' in h: return 'google'
    if h in ('t.co','x.com','twitter.com'): return 'x'
    if 'bing' in h: return 'bing'
    return h
def cat(p):
    if 'voto-util-29n' in p: return 'voto_util'
    if p==AND: return 'andorra'
    if 'votar-29n' in p: return 'votar_29n'
    if 'participacion' in p or 'avance' in p: return 'participacion'
    if 'mesas' in p: return 'mesas'
    if 'donde-voto' in p or 'colegio' in p: return 'donde_voto'
    if p=='/encuestas/': return 'encuestas_portada'
    if p.startswith('/encuestas/'): return 'encuestas_prov'
    if p.startswith('/actualidad/verificacion-debate'): return 'verificacion'
    if p.startswith('/actualidad/como-votar'): return 'como_votar'
    if p=='/': return 'portada'
    if 'resultados' in p: return 'resultados'
    if p.startswith('/actualidad/'): return 'actualidad_otras'
    if p.startswith('/elecciones/'): return 'elecciones_otras'
    return 'otras'
def informe(lab,a,b):
    hv=collections.Counter()
    for r in grp(['datetimeHour'],50,Z(a),Z(b)): hv[hora(r)]+=r['sum']['visits']
    print('TOT',lab,sum(hv.values()))
    print('HORA',lab,sorted(hv.items()))
    ref=collections.Counter(); c=collections.Counter(); cv=collections.Counter(); paths=collections.Counter(); nvu=set()
    for r in grp(['refererHost','requestPath'],10000,Z(a),Z(b)):
        p=r['dimensions']['requestPath']; v=r['sum']['visits']
        ref[refn(r['dimensions']['refererHost'])]+=v; c[cat(p)]+=v; cv[cat(p)]+=r['count']; paths[p]+=v
        if 'voto-util-29n' in p: nvu.add(p)
    print('REF',lab,sum(ref.values()),ref.most_common(8))
    print('CAT',lab,sorted(c.items(),key=lambda x:-x[1]))
    print('CATVISTAS',lab,sorted(cv.items(),key=lambda x:-x[1]))
    print('NVU',lab,len(nvu))
    print('TOP',lab,paths.most_common(25))
    pre=collections.Counter()
    for p,v in paths.items():
        if cat(p) in ('otras','elecciones_otras'): pre['/'.join(p.split('/')[:2])]+=v
    print('PRE',lab,pre.most_common(10))
    print('OTR',lab,[(p,v) for p,v in paths.most_common(600) if cat(p)=='otras'][:15])
    print('ACT',lab,[(p,v) for p,v in paths.most_common(400) if p.startswith('/actualidad/')][:20])
for lab,k in [('DOM29',0),('SAB28',1)]:
    a=HOY-D(days=k); informe('MISMAHORA_'+lab,a,a+corte)

raw2=os.environ.get('CFW','')
tok2=next((p.strip().strip('"\'') for p in raw2.split() if p.strip().strip('"\'').startswith('cfut_')), raw2.strip().strip('"\''))
def wq(t,a,b):
    q='{viewer{accounts(filter:{accountTag:"%s"}){w:workersInvocationsAdaptive(limit:2000,filter:{datetime_geq:"%s",datetime_lt:"%s"}){sum{requests errors subrequests} dimensions{scriptName datetimeHour status}}}}}'%(ACC,a,b)
    r=urllib.request.Request('https://api.cloudflare.com/client/v4/graphql',json.dumps({'query':q}).encode(),{'Authorization':'Bearer '+t,'Content-Type':'application/json'})
    d=json.load(urllib.request.urlopen(r))
    if d.get('errors'): print('WERR',d['errors'][:1]); return None
    return d['data']['viewer']['accounts'][0]['w']
for lab,k in [('DOM29',0),('SAB28',1)]:
    a=HOY-D(days=k); b=a+corte
    pv=collections.Counter()
    for r in grp(['datetimeHour'],50,Z(a),Z(b)): pv[hora(r)]+=r['count']
    w=None
    for t in (tok,tok2):
        if t: w=wq(t,Z(a),Z(b))
        if w is not None: break
    if w is None: continue
    hs=collections.defaultdict(collections.Counter); st=collections.Counter()
    for r in w:
        dm=r['dimensions']; h=(datetime.datetime.strptime(dm['datetimeHour'][:13],'%Y-%m-%dT%H')+D(hours=1)).hour
        hs[dm['scriptName']][h]+=r['sum']['requests']; st[(dm['scriptName'],dm['status'])]+=r['sum']['requests']
    print('WST',lab,st.most_common(10))
    for sc,c in hs.items(): print('WH',lab,sc,[(h,c[h],pv[h],round(c[h]/pv[h],1) if pv[h] else None) for h in sorted(set(c)|set(pv))])
