# Solo lectura: lista el cubo R2 generales-29n-descargas (archivo de la noche del 29N) y resume cuántos objetos y cuánto ocupa.
import json, os, sys, time, urllib.request, urllib.parse, collections
A = os.environ['CLOUDFLARE_ACCOUNT_ID']; T = os.environ['CLOUDFLARE_API_TOKEN'].strip(); B = 'generales-29n-descargas'
API = f'https://api.cloudflare.com/client/v4/accounts/{A}/r2/buckets/{B}'
def get(url):
    for i in range(10):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'Authorization': 'Bearer ' + T}), timeout=60)
            return json.loads(r.read())
        except Exception as e:
            print('reintento', i, e, file=sys.stderr); time.sleep(3 + 5 * i)
    raise SystemExit('fallo ' + url)
os.makedirs('salida', exist_ok=True)
try: uso = get(API + '/usage')
except SystemExit: uso = None
objs, cur = [], ''
while True:
    q = {'per_page': 1000}
    if cur: q['cursor'] = cur
    j = get(API + '/objects?' + urllib.parse.urlencode(q))
    objs += [(o['key'], o.get('size', 0)) for o in j['result']]
    ri = j.get('result_info') or {}
    cur = ri.get('cursor')
    if len(objs) % 20000 < 1000: print(len(objs), file=sys.stderr)
    if not cur or not ri.get('is_truncated'): break
tot = sum(s for _, s in objs)
pref = collections.Counter(); pb = collections.Counter()
for k, s in objs:
    p = '/'.join(k.split('/')[:2]); pref[p] += 1; pb[p] += s
res = {'uso_api': uso and uso.get('result'), 'objetos': len(objs), 'bytes': tot,
       'por_prefijo': {p: [pref[p], pb[p]] for p in sorted(pref)}}
json.dump(res, open('salida/resumen.json', 'w'), indent=1)
with open('salida/claves.tsv', 'w') as f:
    for k, s in objs: f.write(f'{k}\t{s}\n')
print(json.dumps(res)[:3000])
