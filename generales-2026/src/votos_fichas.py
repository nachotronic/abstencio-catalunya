"""Votos exactos de cada familia para las fichas del mapa (al pulsar un municipio o una sección), elecciones anteriores al 29N.

El mapa (data/municipios.json, data/e/, data/sec/) guarda solo porcentajes redondeados a tres decimales: de ahí no salen
votos exactos. Este script los toma de las descargas, que llevan los votos de Interior con las mismas familias:
  - por sección: descargas/resultados_secciones_largo.csv (generales 2004-2023) y
    descargas/resultados_secciones_largo_municipales_europeas.csv (municipales y europeas con mesas);
  - por municipio: la suma de esas secciones (con las fusiones de municipios de construir.py) y, en las elecciones que
    van solo por municipio, las columnas v<familia> de descargas/municipios.csv y descargas/municipios_historico.csv;
  - la segunda lista del espacio de Sumar (2011-2019): descargas/listas_separadas.csv.

Comprobación: en cada municipio y sección, los votos tienen que dar exactamente los porcentajes del mapa: tiene que
haber un número de votos válidos con el que todas las familias redondeen a su porcentaje, y una familia con 0 votos
tiene que tener 0 en el mapa. Una celda que no cuadra no lleva votos (la ficha enseña solo el %); una elección con
alguna familia del mapa que falta en las descargas, tampoco. Nunca un voto aproximado.

Salida: data/votos/<elección>.json (municipios, en el orden de data/municipios.json) y
data/votos/sec/<provincia>_<elección>.json (secciones, en el orden de data/sec/<provincia>.json):
{"<familia>": [votos...], "SUMAR_B": [...]} con null donde no hay dato o no cuadra.
Uso:  python3 generales-2026/src/votos_fichas.py
"""
import glob, json, math, os, sys
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(AQUI, '..')
DESC, DATA = os.path.join(BASE, 'descargas'), os.path.join(BASE, 'data')
OUT = os.path.join(DATA, 'votos')
FUSIONES = {'15026': '15902', '15063': '15902', '36011': '36902', '36012': '36902'}   # como en construir.py
NOFAM = {'part', 'gana', 'censo', 'SUMAR_A', 'SUMAR_B', 'fus'}


def familias(d, y):
    return [k[len(y) + 1:] for k in d if k.startswith(y + '_') and k[len(y) + 1:] not in NOFAM]


def cuadra(votos, cuotas, nsum=None):
    """¿Hay unos votos válidos V (entero, >= suma de votos) con round(v/V, 3) == cuota para todas las familias?"""
    lo, hi = sum(votos[:nsum]), math.inf   # nsum: las filas que suman (las dos listas de Sumar ya están en SUMAR)
    for v, s in zip(votos, cuotas):
        if s is None:
            continue
        if v == 0:
            if s != 0:
                return False
            continue
        if s < 0:
            return False
        lo = max(lo, v / (s + .0005))   # s = 0 con votos: menos del 0,05 %
        if s > .0005:
            hi = min(hi, v / (s - .0005))
    return math.floor(hi) >= math.ceil(lo - 1e-9) if hi < math.inf else True


def bloque(d, y, cods, fuente, sumar_b):
    # municipales: en los municipios de menos de 250 habitantes las listas son abiertas (votos a candidatos, más de uno por
    # votante) y los votos de las listas suman más que los válidos; ahí no se exige que sumen menos
    abiertas = y.startswith('M')
    """Arrays de votos alineados con cods; None donde no cuadra. Devuelve (dict, celdas, fallos) o None si falta alguna familia."""
    fs = familias(d, y)
    if any(f not in fuente.columns for f in fs):
        return None, [f for f in fs if f not in fuente.columns]
    src = fuente.reindex(cods)[fs].to_numpy(dtype=float)
    out = {f: [None] * len(cods) for f in fs}
    hayB = sumar_b is not None and y + '_SUMAR_B' in d
    if hayB:
        out['SUMAR_B'] = [None] * len(cods)
        sb = sumar_b.groupby(level=0).sum().reindex(cods).fillna(0).to_numpy()
    celdas = fallos = 0
    for i in range(len(cods)):
        cu = [d[y + '_' + f][i] for f in fs]
        if all(c is None for c in cu):
            continue
        fila = src[i]
        if pd.isna(fila).any():
            continue
        vs = [int(round(x)) for x in fila]
        celdas += 1
        ok = cuadra(vs, cu, 0 if abiertas else None)
        if ok and hayB:
            b = int(round(sb[i])); sa, sbm = d[y + '_SUMAR_A'][i], d[y + '_SUMAR_B'][i]
            if sbm is not None:   # las dos listas también tienen que dar sus porcentajes, con los mismos válidos
                ok = cuadra(vs + [vs[fs.index('SUMAR')] - b, b], cu + [sa, sbm], len(vs)) if 'SUMAR' in fs else False
        if not ok:
            fallos += 1
            continue
        for f, v in zip(fs, vs):
            out[f][i] = v
        if hayB:
            out['SUMAR_B'][i] = int(round(sb[i]))
    return out, (celdas, fallos)


def guarda(f, o):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    json.dump(o, open(f, 'w'), separators=(',', ':'))


def main():
    meta = json.load(open(os.path.join(DATA, 'meta.json')))
    elecs = [e for e in meta['elecciones'] if not e['cod'].startswith('193')]   # República: listas abiertas, sin votos por lista
    M = json.load(open(os.path.join(DATA, 'municipios.json'))); mcods = M['cod']
    lar = pd.concat([pd.read_csv(os.path.join(DESC, f), dtype={'tract_code': str, 'mun_code': str, 'eleccion': str}, low_memory=False)
                     for f in ('resultados_secciones_largo.csv', 'resultados_secciones_largo_municipales_europeas.csv')], ignore_index=True)
    lar['mun_code'] = lar.tract_code.str[:5]
    ls = pd.read_csv(os.path.join(DESC, 'listas_separadas.csv'), dtype={'tract_code': str, 'eleccion': str})
    mun = pd.concat([pd.read_csv(os.path.join(DESC, f), dtype={'mun_code': str}, low_memory=False).set_index('mun_code')
                     for f in ('municipios.csv', 'municipios_historico.csv')], axis=1)
    mun = mun.loc[:, ~mun.columns.duplicated()]
    resumen = []
    for e in elecs:
        y = e['cod']
        d = M if (y + '_part') in M else json.load(open(os.path.join(DATA, 'e', f'{y}.json')))
        r = lar[lar.eleccion == y]
        b = ls[ls.eleccion == y].set_index('tract_code').sumar_b if (ls.eleccion == y).any() else None
        # municipios: suma de secciones si la elección las tiene; si no, los votos por municipio de las descargas
        if len(r):
            num = r.select_dtypes('number').columns
            fm = r.assign(mun_code=r.mun_code.replace(FUSIONES)).groupby('mun_code')[list(num)].sum()
            bm = None
            if b is not None:
                bm = r[['tract_code', 'mun_code']].assign(mun_code=r.mun_code.replace(FUSIONES), sb=r.tract_code.map(b).fillna(0)).groupby('mun_code').sb.sum()
        else:
            cols = {c[len(y) + 2:]: c for c in mun.columns if c.startswith(y + '_v')}
            fm = mun[list(cols.values())].rename(columns={v: k for k, v in cols.items()}); bm = None
        o, st = bloque(d, y, mcods, fm, bm)
        if o is None:
            resumen.append(f'{y}: municipios sin votos (faltan en las descargas: {", ".join(st)})'); continue
        guarda(os.path.join(OUT, f'{y}.json'), o)
        linea = f'{y}: municipios {st[0] - st[1]:,} con votos, {st[1]} no cuadran'
        if e.get('secciones') and len(r):
            rs = r.set_index('tract_code'); tc = tf = 0; falta = None
            for f in sorted(glob.glob(os.path.join(DATA, 'sec', '[0-9][0-9].json'))):
                p = os.path.basename(f)[:2]
                S = json.load(open(f))
                ds = S if (y + '_part') in S else json.load(open(os.path.join(DATA, 'sec', f'{p}_{y}.json')))
                os_, st2 = bloque(ds, y, S['cod'], rs, b)
                if os_ is None:
                    falta = st2; break
                guarda(os.path.join(OUT, 'sec', f'{p}_{y}.json'), os_); tc += st2[0]; tf += st2[1]
            linea += f'; secciones: faltan {", ".join(falta)}' if falta else f'; secciones {tc - tf:,} con votos, {tf} no cuadran'
        resumen.append(linea)
    print('\n'.join(resumen))


if __name__ == '__main__':
    main()
