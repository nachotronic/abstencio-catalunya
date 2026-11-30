"""Contornos de Europa para el mapa de la pieza de la izquierda en el Consejo Europeo (izquierda-europa-consejo-europeo-29n).

Fuente: Natural Earth 1:50m, vía world-atlas 2.0.2 (https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/countries-50m.json).
Proyección acimutal equivalente de Lambert centrada en 10° E, 52° N; recortado a un rectángulo que va de Portugal a Chipre
y del norte de África al cabo Norte (las Canarias, las Azores, Madeira y los territorios de ultramar quedan fuera).
Uso, una vez: python3 actualidad/src/resumenes/europa_geo.py /ruta/countries-50m.json
Escribe actualidad/src/resumenes/datos/europa_paises.json: {'W','H','paises': [[iso2|'', nombre, d], ...], 'puntos': {iso2: [x, y]}}.
"""
import json
import math
import pathlib
import sys

UE = {'040': 'AT', '056': 'BE', '100': 'BG', '191': 'HR', '196': 'CY', '203': 'CZ', '208': 'DK', '233': 'EE', '246': 'FI',
      '250': 'FR', '276': 'DE', '300': 'GR', '348': 'HU', '372': 'IE', '380': 'IT', '428': 'LV', '440': 'LT', '442': 'LU',
      '470': 'MT', '528': 'NL', '616': 'PL', '620': 'PT', '642': 'RO', '703': 'SK', '705': 'SI', '724': 'ES', '752': 'SE'}
L0, F0 = math.radians(10), math.radians(52)


def laea(lon, lat):
    l, f = math.radians(lon), math.radians(lat)
    k = math.sqrt(2 / (1 + math.sin(F0) * math.sin(f) + math.cos(F0) * math.cos(f) * math.cos(l - L0)))
    return k * math.cos(f) * math.sin(l - L0), -k * (math.cos(F0) * math.sin(f) - math.sin(F0) * math.cos(f) * math.cos(l - L0))


def recorta(anillo, x0, y0, x1, y1):
    """Sutherland-Hodgman contra un rectángulo."""
    def corta(pts, dentro, cruce):
        out = []
        for i, p in enumerate(pts):
            q = pts[i - 1]
            if dentro(p):
                if not dentro(q):
                    out.append(cruce(q, p))
                out.append(p)
            elif dentro(q):
                out.append(cruce(q, p))
        return out
    ix = lambda xc: lambda a, b: (xc, a[1] + (b[1] - a[1]) * (xc - a[0]) / (b[0] - a[0]))
    iy = lambda yc: lambda a, b: (a[0] + (b[0] - a[0]) * (yc - a[1]) / (b[1] - a[1]), yc)
    pts = anillo
    for dentro, cruce in ((lambda p: p[0] >= x0, ix(x0)), (lambda p: p[0] <= x1, ix(x1)), (lambda p: p[1] >= y0, iy(y0)), (lambda p: p[1] <= y1, iy(y1))):
        if not pts:
            break
        pts = corta(pts, dentro, cruce)
    return pts


def main(ruta):
    t = json.load(open(ruta))
    sx, sy = t['transform']['scale']; tx, ty = t['transform']['translate']
    arcs = []
    for a in t['arcs']:
        x = y = 0; pts = []
        for dx, dy in a:
            x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)
    arco = lambda i: arcs[i] if i >= 0 else arcs[~i][::-1]
    # ventana: de Portugal (9,6° O) a Chipre (34,6° E), del sur de Malta y Chipre al cabo Norte
    xs = [laea(-10.5, 39)[0], laea(35.5, 35)[0]]
    ys = [laea(10, 71.5)[1], laea(10, 34.2)[1], laea(-10, 36)[1], laea(34.6, 34.4)[1]]
    x0, x1 = min(xs), max(xs); y0, y1 = laea(25, 71.2)[1], max(ys)
    W = 640; e = W / (x1 - x0); H = round((y1 - y0) * e)
    paises = []
    for g in t['objects']['countries']['geometries']:
        if g.get('type') is None:
            continue
        polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]
        d = ''
        for poly in polys:
            for ring in poly:
                pts = []
                for i in ring:
                    pts += arco(i)[1:] if pts else arco(i)
                p = recorta([laea(min(max(lo, -40), 75), max(la, 20)) for lo, la in pts], x0, y0, x1, y1)   # fuera de la ventana se aplasta y se recorta
                if len(p) < 3:
                    continue
                s, ult = '', None
                for x, y in p:
                    q = (round((x - x0) * e, 1), round((y - y0) * e, 1))
                    if ult and abs(q[0] - ult[0]) + abs(q[1] - ult[1]) < .9:
                        continue
                    s += ('L' if s else 'M') + f'{q[0]:g},{q[1]:g}'; ult = q
                if s.count('L') >= 2:
                    d += s + 'Z'
        if d:
            paises.append([UE.get(g.get('id'), ''), g['properties']['name'], d])
    paises.sort(key=lambda p: p[0] != '')   # los de fuera de la UE, debajo
    falta = set(UE.values()) - {p[0] for p in paises}
    if falta:
        raise SystemExit(f'Faltan países: {falta}')
    salida = pathlib.Path(__file__).parent / 'datos' / 'europa_paises.json'
    pt = lambda lo, la: [round((laea(lo, la)[0] - x0) * e, 1), round((laea(lo, la)[1] - y0) * e, 1)]
    puntos = {'MT': pt(14.44, 35.89), 'LU': pt(6.13, 49.6), 'CY': pt(33.2, 35.0)}   # los Estados pequeños llevan además un círculo
    salida.write_text(json.dumps({'W': W, 'H': H, 'paises': paises, 'puntos': puntos}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('escrito', salida, W, H, len(paises), salida.stat().st_size)


if __name__ == '__main__':
    main(sys.argv[1])
