"""Límites entre distritos censales de un mismo municipio, para dibujarlos en el mapa (Nacho, 1-12).

Las secciones de data/sec/<prov>.json están simplificadas una a una, así que sus lados comunes no coinciden vértice a
vértice: se unen las secciones de cada distrito (con un pequeño búfer que cierra las rendijas), se toma el contorno de
cada distrito y se le quita el contorno del municipio. Salida: data/distritos/<prov>.json, {"S": escala, "l": [línea]},
"m": municipio de cada línea; cada línea con el mismo formato que los anillos de sec/ (x0, y0 y luego deltas enteros).
"""
import json, os, sys, glob
from collections import defaultdict
from shapely.geometry import Polygon, LineString, MultiLineString
from shapely.ops import unary_union, linemerge

AQUI = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(AQUI, '..', 'data')
EPS = 0.00006   # unos 6 m, en grados


def anillo(f, S):
    x, y = f[0], f[1]; r = [(x / S, y / S)]
    for k in range(2, len(f), 2):
        x += f[k]; y += f[k + 1]; r.append((x / S, y / S))
    return r


def lineas(g):
    if g.is_empty: return []
    if isinstance(g, LineString): return [g]
    if isinstance(g, MultiLineString): return list(g.geoms)
    return [x for h in getattr(g, 'geoms', []) for x in lineas(h)]


def provincia(p):
    d = json.load(open(os.path.join(DATA, 'sec', p + '.json')))
    S = d['S']; por = defaultdict(lambda: defaultdict(list))
    for i, parts in enumerate(d['poly']):
        c = d['cod'][i]
        for f in parts:
            r = anillo(f, S)
            if len(r) >= 3:
                pg = Polygon(r)
                if not pg.is_valid: pg = pg.buffer(0)
                por[c[:5]][c[5:7]].append(pg)
    out, ms = [], []
    for mun, D in por.items():
        if len(D) < 2: continue
        U = {k: unary_union(v).buffer(EPS, join_style=2).buffer(-EPS, join_style=2) for k, v in D.items()}
        borde_mun = unary_union(list(U.values())).buffer(EPS * 1.5, join_style=2).buffer(-EPS * 1.5, join_style=2).boundary.buffer(EPS * 2)
        ls = unary_union([u.boundary for u in U.values()]).difference(borde_mun)
        ls = linemerge(lineas(ls)) if lineas(ls) else ls
        for l in lineas(ls):
            l = l.simplify(EPS / 3)
            if l.length < EPS * 12: continue   # sin restos sueltos de menos de ~70 m
            q = [(round(x * S), round(y * S)) for x, y in l.coords]
            f = [q[0][0], q[0][1]]
            for (a, b), (c, e) in zip(q, q[1:]):
                if (c - a, e - b) != (0, 0): f += [c - a, e - b]
            if len(f) >= 4: out.append(f); ms.append(mun)
    json.dump({'S': S, 'l': out, 'm': ms}, open(os.path.join(DATA, 'distritos', p + '.json'), 'w'), separators=(',', ':'))
    return len(out)


if __name__ == '__main__':
    provs = sys.argv[1:] or sorted(os.path.basename(f)[:2] for f in glob.glob(os.path.join(DATA, 'sec', '[0-9][0-9].json')))
    for p in provs: print(p, provincia(p), flush=True)
