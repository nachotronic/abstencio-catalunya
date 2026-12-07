"""Secciones del 29N con el seccionado oficial del INE de 2026 (data/sec26/<prov>.json).

Interior dio los resultados del 29N por las secciones vigentes el 1-1-2026; el mapa dibuja las de 2023 (ineAtlas), así que
unas 220 secciones de 2023 quedaban «Aún sin escrutar» y unas 500 nuevas no se veían (Nacho, 1-12: «Sí, capa del 29N con
2026»). Este script escribe, por provincia, solo lo que cambia frente a data/sec/<prov>.json:

  quita  índices de las secciones de 2023 que no siguen igual (mismo código y casi la misma forma)
  cod    códigos de 2026 que las sustituyen
  poly   su geometría (mismo formato que data/sec: deltas enteros, S = 10000; Canarias desplazada como en el mapa)
  c23    para cada una, las secciones de 2023 de las que salen sus cifras (renta, edad, extranjeros y el 23J): la que se le
         superpone casi entera (renumeradas, retocadas) o, si es la unión de varias de 2023, todas ellas (la ficha las
         suma); [] si no hay correspondencia limpia (partidas en dos, etc.). La ficha solo compara con el 23J si el censo
         cambió un 15 % o menos.
  madre  si no hay c23: la sección de 2023 dentro de la que cae casi entera (una partida en dos); de ella se toman solo las
         tasas (renta, pobreza, edad, % de extranjeros), no los habitantes ni el 23J. -1 si no hay.

Uso: python3 src/secciones_2026.py <SECC_CE_20260101.shp>   (INE, «Contornos de secciones censales» 2026, ETRS89 H30)
"""
import json
import os
import sys

import shapefile
from pyproj import Transformer
from shapely.geometry import MultiPolygon, Polygon, shape
from shapely.ops import transform
from shapely.strtree import STRtree

AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(AQUI, '..', 'data')
S = 10000
DX, DY = 5.6, 6.6          # recuadro de Canarias (META.canarias, src/construir.py)
CANARIAS = ('35', '38')
IGUAL = 0.85               # mismo código y esta superposición (IoU) o más: se queda la de 2023 (las dos fuentes no se
                           # generalizan igual: en el centro de las ciudades, la misma sección da 0,90-0,95)
PARECIDA = 0.80            # para c23: la sección de 2023 que se superpone así con la de 2026
DENTRO = 0.90              # o las de 2023 que caen dentro de la de 2026 en un 90 % y la cubren en un 90 %

a_utm = Transformer.from_crs(4326, 25830, always_xy=True).transform
a_geo = Transformer.from_crs(25830, 4326, always_xy=True).transform


def decodifica(f):
    x, y = f[0], f[1]
    r = [(x / S, y / S)]
    for k in range(2, len(f), 2):
        x += f[k]; y += f[k + 1]; r.append((x / S, y / S))
    return r


def _anillo(coords):
    cs = [(round(x * S), round(y * S)) for x, y in coords[:-1]]
    cs = [c for k, c in enumerate(cs) if k == 0 or c != cs[k - 1]]
    if len(cs) < 3:
        return None
    flat = [cs[0][0], cs[0][1]]
    for k in range(1, len(cs)):
        flat += [cs[k][0] - cs[k - 1][0], cs[k][1] - cs[k - 1][1]]
    return flat


def _partes(geom):
    return [geom] if isinstance(geom, Polygon) else list(geom.geoms)


def codifica(geom):
    return [r for r in (_anillo(p.exterior.coords) for p in _partes(geom)) if r]


def huecos(i, geom):
    """Los huecos de la geometría i, en el formato de la clave 'h' (ver huecos() en construir.py): [i, parte, anillo...]."""
    out, k = [], 0
    for p in _partes(geom):
        if not _anillo(p.exterior.coords):
            continue
        out += [[i, k] + r for r in (_anillo(h.coords) for h in p.interiors) if r]
        k += 1
    return out


def iou(a, b):
    try:
        i = a.intersection(b).area
    except Exception:
        a, b = a.buffer(0), b.buffer(0); i = a.intersection(b).area
    u = a.area + b.area - i
    return i / u if u else 0


def main(shp):
    nuevas = {}
    r = shapefile.Reader(shp)
    campos = [f[0] for f in r.fields[1:]]
    ic = campos.index('CUSEC')
    for sr in r.iterShapeRecords():
        g = shape(sr.shape.__geo_interface__)
        if not g.is_valid:
            g = g.buffer(0)
        nuevas.setdefault(sr.record[ic][:2], {})[sr.record[ic]] = g
    os.makedirs(os.path.join(DATOS, 'sec26'), exist_ok=True)
    tam = tq = tn = 0
    for p in sorted(nuevas):
        d = json.load(open(os.path.join(DATOS, 'sec', f'{p}.json')))
        dx, dy = (DX, DY) if p in CANARIAS else (0, 0)
        viejas, hh = [], {}
        for h in d.get('h', []):   # los huecos de las de 2023 (la que rodea el casco urbano no es un polígono lleno)
            hh.setdefault((h[0], h[1]), []).append([(x - dx, y - dy) for x, y in decodifica(h[2:])])
        for i, parts in enumerate(d['poly']):
            ps = [Polygon([(x - dx, y - dy) for x, y in decodifica(f)], hh.get((i, k))) for k, f in enumerate(parts)]
            g = MultiPolygon(ps) if len(ps) > 1 else ps[0]
            g = transform(a_utm, g)
            viejas.append(g if g.is_valid else g.buffer(0))
        pos = {c: k for k, c in enumerate(d['cod'])}
        arbol = STRtree(viejas)
        sigue, out = set(), {'quita': [], 'cod': [], 'poly': [], 'h': [], 'c23': [], 'madre': [], 'S': S}
        nv = nuevas[p]
        simpl = {c: g.simplify(9, preserve_topology=True) for c, g in nv.items()}   # como data/sec: 12 en Mercator, unos 9 m
        for c in sorted(nv):
            k = pos.get(c)
            if k is not None and iou(viejas[k], simpl[c]) >= IGUAL:
                sigue.add(k); continue
            mejor, mv, dentro, cubre, madre = -1, 0, [], 0, -1
            for j in arbol.query(simpl[c]):
                v = iou(viejas[j], simpl[c])
                if v > mv:
                    mejor, mv = int(j), v
                try:
                    i = viejas[j].intersection(simpl[c]).area
                except Exception:
                    i = viejas[j].buffer(0).intersection(simpl[c].buffer(0)).area
                if i >= DENTRO * simpl[c].area:
                    madre = int(j)
                if viejas[j].area and i >= DENTRO * viejas[j].area:
                    dentro.append(int(j)); cubre += i
            c23 = [mejor] if mv >= PARECIDA else sorted(dentro) if dentro and cubre >= DENTRO * simpl[c].area else []
            g = transform(a_geo, simpl[c])
            if dx:
                g = transform(lambda x, y, z=None: (x + dx, y + dy), g)
            out['h'] += huecos(len(out['cod']), g)
            out['cod'].append(c); out['poly'].append(codifica(g)); out['c23'].append(c23); out['madre'].append(-1 if c23 else madre)
        out['quita'] = [k for k in range(len(d['cod'])) if k not in sigue]
        f = os.path.join(DATOS, 'sec26', f'{p}.json')
        json.dump(out, open(f, 'w'), separators=(',', ':'))
        tam += os.path.getsize(f); tq += len(out['quita']); tn += len(out['cod'])
        print(p, 'quita', len(out['quita']), 'pone', len(out['cod']))
    print(f'total: quita {tq} de 2023, pone {tn} de 2026, {tam / 1e6:.2f} MB')


if __name__ == '__main__':
    main(sys.argv[1])
