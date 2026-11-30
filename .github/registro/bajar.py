# Solo lectura: baja el registro de descargas del Worker (cubo R2 generales-29n-descargas, prefijo registro/)
# y el índice (nombres y tamaños, sin contenido) de descargas/. Lo deja en salida/ para el artefacto de la Action.
import json, os, gzip, urllib.request, urllib.parse, concurrent.futures as cf
A = os.environ['CLOUDFLARE_ACCOUNT_ID']
T = os.environ['CLOUDFLARE_API_TOKEN'].split()[0].strip('"\'')
base = f'https://api.cloudflare.com/client/v4/accounts/{A}/r2/buckets/generales-29n-descargas/objects'

def get(url, raw=False):
    r = urllib.request.urlopen(urllib.request.Request(url, headers={'Authorization': f'Bearer {T}'}), timeout=60)
    d = r.read()
    return d if raw else json.loads(d)

def lista(prefijo):
    out, cur = [], None
    while True:
        q = {'prefix': prefijo, 'per_page': 1000}
        if cur: q['cursor'] = cur
        j = get(base + '?' + urllib.parse.urlencode(q))
        out += [{'key': o['key'], 'size': o.get('size'), 'last_modified': o.get('last_modified')} for o in j['result']]
        info = j.get('result_info') or {}
        cur = info.get('cursor')
        if not info.get('is_truncated') or not cur: break
    return out

os.makedirs('salida', exist_ok=True)
reg = lista('registro/'); print('registro/', len(reg), 'objetos', sum(o['size'] or 0 for o in reg), 'bytes')
des = lista('descargas/'); print('descargas/', len(des), 'objetos', sum(o['size'] or 0 for o in des), 'bytes')
with gzip.open('salida/indice_descargas.json.gz', 'wt') as f: json.dump(des, f)
with gzip.open('salida/indice_registro.json.gz', 'wt') as f: json.dump(reg, f)

import time
def uno(o):
    for i in range(8):   # la API de Cloudflare corta con 429 si se pide deprisa: reintento con espera creciente
        try: return o['key'], json.loads(get(base + '/' + urllib.parse.quote(o['key'], safe=''), raw=True))
        except Exception as e:
            err = str(e)
            time.sleep(2 * 2 ** i if '429' in err or '50' in err else 1)
    return o['key'], {'error': err}

n = err = 0
with cf.ThreadPoolExecutor(4) as ex, gzip.open('salida/registro.jsonl.gz', 'wt') as f:
    for k, v in ex.map(uno, reg):
        if isinstance(v, dict) and 'error' in v: err += 1
        f.write(json.dumps({'lectura': k, 'peticiones': v}) + '\n'); n += 1
print('lecturas bajadas', n, 'errores', err)
