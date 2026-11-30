# Solo lectura del cubo R2 privado generales-29n-descargas: baja los ficheros de Interior del Congreso del 29 y 30-11
# (getEscrutinioTotales/2 enteros; getEscrutinioMunicipios/2 resumidos aquí a % escrutado por municipio y hora).
import json, os, gzip, re, time, urllib.request, urllib.parse, concurrent.futures as cf
A = os.environ['CLOUDFLARE_ACCOUNT_ID']
T = os.environ['CLOUDFLARE_API_TOKEN'].split()[0].strip('"\'')
base = f'https://api.cloudflare.com/client/v4/accounts/{A}/r2/buckets/generales-29n-descargas/objects'

def get(url, raw=False):
    r = urllib.request.urlopen(urllib.request.Request(url, headers={'Authorization': f'Bearer {T}'}), timeout=120)
    d = r.read()
    return d if raw else json.loads(d)

def lista(prefijo):
    out, cur = [], None
    while True:
        q = {'prefix': prefijo, 'per_page': 1000}
        if cur: q['cursor'] = cur
        j = get(base + '?' + urllib.parse.urlencode(q))
        out += [o['key'] for o in j['result']]
        info = j.get('result_info') or {}
        cur = info.get('cursor')
        if not info.get('is_truncated') or not cur: break
    return out

def baja(k):
    err = ''
    for i in range(8):   # 429 de la API si se pide deprisa: espera creciente
        try: return k, get(base + '/' + urllib.parse.quote(k, safe=''), raw=True)
        except Exception as e:
            err = str(e); time.sleep(2 * 2 ** i)
    return k, None

claves = lista('descargas/2026-11-29/') + lista('descargas/2026-11-30/')
tot = [k for k in claves if '_getEscrutinioTotales_2_' in k]
mun = [k for k in claves if '_getEscrutinioMunicipios_2_' in k]
print('totales', len(tot), 'municipios', len(mun))
os.makedirs('salida', exist_ok=True)

def texto(b): return b.decode('latin-1')
fallos = []
with cf.ThreadPoolExecutor(6) as ex, gzip.open('salida/totales.jsonl.gz', 'wt') as f:
    for k, b in ex.map(baja, tot):
        if b is None: fallos.append(k); continue
        f.write(json.dumps({'k': k, 'txt': texto(b)}) + '\n')

# municipios: por cada fichero, cada registro de municipio (distrito 99): código, % escrutado (campo 9), censo,
# censo escrutado, votantes, fecha del registro (campo 0) y votos por siglas
ANCHO = [10, 2, 2, 1, 3, 2, 50, 2, 2, 5, 8, 8, 5, 8, 5, 8, 5, 8, 5, 8, 5]; CAND = [4, 55, 8, 5]
def campos(l):
    if ';' in l: return [x.strip() for x in l.split(';')]
    out, i = [], 0
    for w in ANCHO: out.append(l[i:i + w].strip()); i += w
    while i < len(l):
        for w in CAND: out.append(l[i:i + w].strip()); i += w
    return out
ent = lambda x: int(x) if x.strip().isdigit() else 0
with cf.ThreadPoolExecutor(6) as ex, gzip.open('salida/municipios.jsonl.gz', 'wt') as f:
    for k, b in ex.map(baja, mun):
        if b is None: fallos.append(k); continue
        filas = []
        for l in texto(b).splitlines():
            if not l.strip(): continue
            c = campos(l)
            if len(c) < 21 or c[5] != '99': continue
            v = {}
            for j in range(len(ANCHO), len(c) - 2, len(CAND)):
                if c[j + 1] and ent(c[j + 2]): v[c[j + 1]] = v.get(c[j + 1], 0) + ent(c[j + 2])
            filas.append([c[2].zfill(2) + c[4].zfill(3), c[6], c[0], ent(c[9]), ent(c[10]), ent(c[11]), ent(c[13]), v])
        f.write(json.dumps({'k': k, 'f': filas}) + '\n')
print('fallos', len(fallos), fallos[:5])
