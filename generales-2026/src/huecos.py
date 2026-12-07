"""Añade los huecos de las geometrías (clave 'h') a los JSON del mapa ya construidos, sin rehacerlos con construir.py.

Uso:  python3 huecos.py [ruta a census_tracts_2023.gpkg]   (por defecto, el de la caché de construir.py)

codifica() solo guardaba el contorno exterior de cada sección, municipio y provincia: las que tienen forma de rosco
(la sección que rodea el casco urbano, el municipio que rodea un enclave) se pintaban llenas y tapaban lo de dentro.
En Silla (Valencia), la sección 01-008 tapaba las 001 a 007 (aviso de un lector, 4-12-2026). construir.py ya escribe
'h' (ver huecos()); esto lo añade a los ficheros actuales, comprobando antes que cada contorno sale idéntico al guardado
(misma simplificación), para no mezclar geometrías distintas.
"""
import glob, json, os, sys
import geopandas as gpd
from shapely.geometry import Polygon
from shapely.ops import unary_union
from construir import CACHE, _anillo, a_canarias, codifica, huecos, uno

WEB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')   # los que sirve el mapa


def poner(f, cod, geoms, S):
    d = json.load(open(f))
    assert d['cod'] == cod, f
    distintos = sum(codifica(g, S) != p for g, p in zip(geoms, d['poly']))
    assert not distintos, (f, distintos, 'contornos distintos de los guardados: rehacer con construir.py')
    d['h'] = huecos(geoms, S)
    json.dump(d, open(f, 'w'), separators=(',', ':'), ensure_ascii=False)
    return len({h[0] for h in d['h']})


def _dec(f, S=10000):
    x, y = f[0], f[1]; r = [(x / S, y / S)]
    for k in range(2, len(f), 2):
        x += f[k]; y += f[k + 1]; r.append((x / S, y / S))
    return r


def huecos26():
    """sec26: no hay aquí el seccionado de 2026 del INE (src/secciones_2026.py ya escribe 'h' si se vuelve a pasar),
    así que el hueco de cada sección nueva se saca de lo que tiene dentro: el contorno de las secciones del 29N
    (de 2023 que siguen o de 2026) que caen dentro de ella en un 90 % o más."""
    n = 0
    for f in sorted(glob.glob(os.path.join(WEB, 'sec26', '*.json'))):
        p = os.path.basename(f)[:2]
        d, s = json.load(open(f)), json.load(open(os.path.join(WEB, 'sec', f'{p}.json')))
        hh = {}
        for h in s.get('h', []):
            hh.setdefault((h[0], h[1]), []).append(_dec(h[2:]))
        fuera = set(d['quita'])
        vis = [unary_union([Polygon(_dec(r), hh.get((i, k))).buffer(0) for k, r in enumerate(s['poly'][i])])
               for i in range(len(s['cod'])) if i not in fuera]
        vis += [unary_union([Polygon(_dec(r)).buffer(0) for r in parts]) for parts in d['poly']]
        base = len(vis) - len(d['poly'])
        h26 = []
        for j, parts in enumerate(d['poly']):
            for k, r in enumerate(parts):
                P = Polygon(_dec(r)).buffer(0)
                dentro = [g for m, g in enumerate(vis) if m != base + j and g.area and g.intersection(P).area >= 0.9 * g.area]
                if not dentro:
                    continue
                u = unary_union(dentro)
                for q in ([u] if u.geom_type == 'Polygon' else list(u.geoms)):
                    a = _anillo(q.exterior.coords, 10000)
                    if a:
                        h26.append([j, k] + a)
        if h26:
            print(p, 'sec26 con huecos:', sorted({d['cod'][h[0]] for h in h26}))
        n += len({h[0] for h in h26})
        d['h'] = h26
        json.dump(d, open(f, 'w'), separators=(',', ':'))
    print('sec26 con huecos:', n)


def main():
    gpkg = sys.argv[1] if len(sys.argv) > 1 else uno(os.path.join(CACHE, 'atlas'), 'geometries_2023')
    geo = gpd.read_file(gpkg)[['tract_code', 'geometry']]
    geo['tract_code'] = geo.tract_code.astype(str)
    # secciones (igual que en construir.py)
    gs = geo.copy()
    gs['geometry'] = gs.geometry.simplify(12, preserve_topology=True)
    gs = gs.to_crs(4326).rename(columns={'tract_code': 'cod'}); gs = a_canarias(gs)
    n = 0
    for p, sub in gs.groupby(gs.cod.str[:2]):
        n += poner(os.path.join(WEB, 'sec', f'{p}.json'), sub.cod.tolist(), list(sub.geometry), 10000)
    print('secciones con huecos:', n)
    # municipios
    gm = geo.assign(mun_code=geo.tract_code.str[:5]).dissolve('mun_code').reset_index()[['mun_code', 'geometry']]
    gm['geometry'] = gm.geometry.simplify(200, preserve_topology=True)
    gm = gm.to_crs(4326).rename(columns={'mun_code': 'cod'}); gm = a_canarias(gm)
    for f in ('municipios.json', 'municipios-ligero.json'):
        print(f, 'con huecos:', poner(os.path.join(WEB, f), gm.cod.tolist(), list(gm.geometry), 2000))
    # provincias
    gp = geo.assign(p=geo.tract_code.str[:2]).dissolve('p').reset_index()[['p', 'geometry']]
    gp['geometry'] = gp.geometry.simplify(400, preserve_topology=True)
    gp = gp.to_crs(4326).rename(columns={'p': 'cod'}); gp = a_canarias(gp)
    huecos26()
    print('provincias con huecos:', poner(os.path.join(WEB, 'provincias.json'), gp.cod.tolist(), list(gp.geometry), 1000))


if __name__ == '__main__':
    main()
