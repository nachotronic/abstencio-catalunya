# Solo lectura: busca en el archivo R2 de la noche del 29N los ficheros de mesa de Ceuta (51) y Melilla (52) y los descarga.
import json, os, re, sys, time, urllib.request, urllib.parse
A = os.environ['CLOUDFLARE_ACCOUNT_ID']; T = os.environ['CLOUDFLARE_API_TOKEN'].strip(); B = 'generales-29n-descargas'
API = f'https://api.cloudflare.com/client/v4/accounts/{A}/r2/buckets/{B}/objects'
def get(url, raw=False):
    for i in range(8):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'Authorization': 'Bearer ' + T}), timeout=60)
            d = r.read(); return d if raw else json.loads(d)
        except Exception as e:
            print('reintento', i, e, file=sys.stderr); time.sleep(2 + 3 * i)
    raise SystemExit('fallo ' + url)
os.makedirs('salida', exist_ok=True)
claves = []
for dia in ['2026-11-29', '2026-11-30', '2026-12-01', '2026-12-02']:
    cur = ''
    while True:
        q = {'prefix': f'descargas/{dia}/', 'per_page': 1000}
        if cur: q['cursor'] = cur
        j = get(API + '?' + urllib.parse.urlencode(q))
        claves += [o['key'] for o in j['result']]
        ri = j.get('result_info') or {}
        cur = ri.get('cursor')
        if not cur or not ri.get('is_truncated'): break
print('claves', len(claves))
mes = [k for k in claves if 'mesa' in k.lower() or 'getescrutinio_2_5' in k.lower() or 'getavances_2_5' in k.lower()]
print('con mesa', len(mes))
open('salida/claves_mesas.txt', 'w').write('\n'.join(mes))
open('salida/claves_todas.txt', 'w').write('\n'.join(claves))
sel = [k for k in mes if re.search(r'(?<!\d)5[12](\.csv)?$', k)]
print('ceuta y melilla', len(sel))
for k in sel:
    d = get(API + '/' + urllib.parse.quote(k, safe=''), raw=True)
    open('salida/' + k.replace('/', '__'), 'wb').write(d)
    print('bajado', k, len(d))
