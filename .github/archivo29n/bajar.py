# Solo lectura: baja del cubo R2 generales-29n-descargas los ficheros de la noche del 29N (descargas/ desde el 28-11 y todo
# registro/). Deja fuera la prueba de medios del 25 y 26-11 (datos de ensayo de Interior, 72 GB). No borra nada.
import os, sys, time, gzip, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
A = os.environ['CLOUDFLARE_ACCOUNT_ID']; T = os.environ['CLOUDFLARE_API_TOKEN'].strip(); B = 'generales-29n-descargas'
API = f'https://api.cloudflare.com/client/v4/accounts/{A}/r2/buckets/{B}/objects/'
claves = [l.split('\t') for l in gzip.open('archivo-29n/claves.tsv.gz', 'rt').read().splitlines()]
sel = [(k, int(s)) for k, s in claves if k.startswith('registro/') or (k.startswith('descargas/') and k[10:20] >= '2026-11-28')]
print('ficheros', len(sel), 'bytes', sum(s for _, s in sel), flush=True)
def baja(ks):
    k, s = ks; dst = os.path.join('archivo', k)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    for i in range(10):
        try:
            d = urllib.request.urlopen(urllib.request.Request(API + urllib.parse.quote(k, safe=''), headers={'Authorization': 'Bearer ' + T}), timeout=120).read()
            if len(d) != s: raise ValueError(f'tamaño {len(d)} != {s}')
            open(dst, 'wb').write(d); return 0
        except Exception as e:
            print('reintento', i, k, e, file=sys.stderr, flush=True); time.sleep(3 + 5 * i)
    print('FALLO', k, flush=True); return 1
with ThreadPoolExecutor(6) as ex: fallos = sum(ex.map(baja, sel))
print('fallos', fallos, flush=True)
sys.exit(1 if fallos else 0)
