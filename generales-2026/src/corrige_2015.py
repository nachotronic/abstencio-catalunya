"""Corrige la base de los porcentajes del 20D 2015 en el mapa y en las descargas.

En el fichero de mesas de Interior de 2015 la casilla «votos a candidaturas» no coincide con la suma de los votos de las
listas en 26.356 de 57.563 mesas (43.292 votos de menos en total). La suma de las listas da el total oficial
(25.023.181 votos a candidaturas = 25.211.313 válidos - 188.132 en blanco) y los nulos también cuadran (227.225 frente a
227.219): la casilla es la que está mal. construir.py dividía por ella, así que los % de 2015 salían algo inflados y la
participación algo baja. Desde este cambio construir.py usa la suma de las listas; este script aplica lo mismo a los
ficheros ya publicados sin reconstruirlo todo:
  - descargas/resultados_secciones_largo.csv: candidaturas y votantes de 2015_12;
  - data/municipios.json, data/e/2015_12.json, data/sec/<provincia>.json: 2015_12_part, los % de cada familia y
    2015_12_SUMAR_A / _SUMAR_B;
  - descargas/municipios.csv y descargas/secciones.csv: 2015_12_part, los % de cada familia y 2015_12_votantes.
Los votos de cada familia, el censo y el ganador no cambian (el ganador sale de los votos).
Secciones con más votantes que censo (votos de listas cambiados de mesa en el origen): sin participación ni reparto.

Antes de escribir comprueba que, con la base antigua, reproduce exactamente lo publicado; si no, no toca nada.
Uso:  python3 generales-2026/src/corrige_2015.py [--escribe]
"""
import glob, json, os, sys
import numpy as np, pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(AQUI, '..')
DESC, DATA = os.path.join(BASE, 'descargas'), os.path.join(BASE, 'data')
Y = '2015_12'
FUSIONES = {'15026': '15902', '15063': '15902', '36011': '36902', '36012': '36902'}   # como en construir.py
NOFAM = ('tract_code', 'censo', 'blancos', 'nulos', 'candidaturas', 'votantes', 'eleccion', 'mun_code')


def tasas(t, fam, cand):
    vot = t.blancos + t.nulos + cand
    part = (vot / t.censo.where(t.censo > 0)).where(lambda p: p <= 1)
    val = (cand + t.blancos).where(lambda x: x > 0)
    out = pd.DataFrame({'part': part, 'votantes': vot})
    for f in fam:
        out[f] = t[f] / val
    out['SUMAR_A'] = (t.SUMAR - t.sumar_b) / val
    out['SUMAR_B'] = t.sumar_b / val
    return out


def tablas():
    lar = pd.read_csv(os.path.join(DESC, 'resultados_secciones_largo.csv'), dtype={'tract_code': str, 'mun_code': str, 'eleccion': str}, low_memory=False)
    fam = [c for c in lar.columns if c not in NOFAM]
    r = lar[lar.eleccion == Y].copy()
    ls = pd.read_csv(os.path.join(DESC, 'listas_separadas.csv'), dtype={'tract_code': str, 'eleccion': str})
    r['sumar_b'] = r.tract_code.map(ls[ls.eleccion == Y].set_index('tract_code').sumar_b).fillna(0)
    r[fam] = r[fam].fillna(0)
    r['mun_code'] = r.mun_code.replace(FUSIONES)
    m = r.groupby('mun_code')[['censo', 'blancos', 'nulos', 'candidaturas', 'sumar_b'] + fam].sum()
    s = r.set_index('tract_code')
    res = {}
    for nivel, t in (('sec', s), ('mun', m)):
        nueva = t[fam].sum(axis=1)
        viejo, nuevo = tasas(t, fam, t.candidaturas), tasas(t, fam, nueva)
        if nivel == 'sec':
            imp = (t.blancos + t.nulos + nueva) > t.censo
            nuevo.loc[imp, [c for c in nuevo.columns if c != 'votantes']] = np.nan
            print('secciones con más votantes que censo, sin reparto:', ', '.join(t.index[imp]) or 'ninguna')
        res[nivel] = (viejo, nuevo)
    return lar, fam, res


def r3(x, k):
    # como lo publicado: las familias con round() de Python (construir.py), las dos listas de Sumar con pandas .round(3)
    # (mapa_listas_separadas.py); difieren en los empates de redondeo
    if x is None or pd.isna(x):
        return None
    return float(np.round(x, 3)) if k in ('SUMAR_A', 'SUMAR_B') else round(float(x), 3)


def json_web(f, viejo, nuevo, fam, escribe):
    d = json.load(open(f))
    cods = d.get('cod') or json.load(open(os.path.join(DATA, 'municipios.json')))['cod']
    malos = cambios = 0
    claves = [k for k in ['part'] + fam + ['SUMAR_A', 'SUMAR_B'] if f'{Y}_{k}' in d]
    for k in claves:
        a = d[f'{Y}_{k}']
        vo, nu = viejo[k].reindex(cods), nuevo[k].reindex(cods)
        for i in range(len(cods)):
            if a[i] is None:
                continue
            if r3(vo.iloc[i], k) != a[i]:
                malos += 1
                continue
            n = r3(nu.iloc[i], k)
            cambios += n != a[i]
            a[i] = n
    if escribe and not malos:
        json.dump(d, open(f, 'w'), separators=(',', ':'), ensure_ascii=False)
    return malos, cambios


def csv_desc(f, clave, viejo, nuevo, fam, escribe):
    d = pd.read_csv(f, dtype={clave: str}, low_memory=False, keep_default_na=False, na_values=[''])
    raw = pd.read_csv(f, dtype=str, keep_default_na=False)
    idx = d[clave]
    malos = cambios = 0
    for k in ['part'] + fam + ['votantes']:
        c = f'{Y}_{k}'
        if c not in d:
            continue
        vo, nu = viejo[k].reindex(idx).to_numpy(), nuevo[k].reindex(idx).to_numpy()
        pub = d[c].to_numpy(dtype=float)
        hay = ~np.isnan(pub)
        dif = hay & ~np.isclose(np.round(vo, 6), pub, atol=1.1e-6, equal_nan=True)
        malos += int(dif.sum())
        txt = np.where(np.isnan(nu), '', [repr(round(float(x), 6)) if not np.isnan(x) else '' for x in nu])
        if k == 'votantes':
            txt = np.where(np.isnan(nu), '', [repr(float(x)) if not np.isnan(x) else '' for x in nu])
        cambia = hay & (np.round(nu, 6) != np.round(pub, 6))
        cambios += int(cambia.sum())
        raw.loc[hay, c] = txt[hay]
    if escribe and not malos:
        raw.to_csv(f, index=False)
    return malos, cambios


def main():
    escribe = '--escribe' in sys.argv
    lar, fam, res = tablas()
    total_malos = 0
    vs, ns = res['sec']; vm, nm = res['mun']
    for f in [os.path.join(DATA, 'municipios.json'), os.path.join(DATA, 'e', f'{Y}.json')]:
        m, c = json_web(f, vm, nm, fam, False); total_malos += m
        print(os.path.relpath(f, BASE), 'no reproducen:', m, 'cambian:', c)
    for f in sorted(glob.glob(os.path.join(DATA, 'sec', '[0-9][0-9].json'))):
        m, c = json_web(f, vs, ns, fam, False); total_malos += m
        if m:
            print(os.path.relpath(f, BASE), 'no reproducen:', m)
    for f, clave, v, n in (('municipios.csv', 'mun_code', vm, nm), ('secciones.csv', 'tract_code', vs, ns)):
        m, c = csv_desc(os.path.join(DESC, f), clave, v, n, fam, False); total_malos += m
        print('descargas/' + f, 'no reproducen:', m, 'cambian:', c)
    if not escribe:
        print('comprobación hecha; para escribir: --escribe'); return
    if total_malos:
        sys.exit('no escribo: hay celdas que no reproducen lo publicado')
    for f in [os.path.join(DATA, 'municipios.json'), os.path.join(DATA, 'e', f'{Y}.json')]:
        json_web(f, vm, nm, fam, True)
    for f in sorted(glob.glob(os.path.join(DATA, 'sec', '[0-9][0-9].json'))):
        json_web(f, vs, ns, fam, True)
    for f, clave, v, n in (('municipios.csv', 'mun_code', vm, nm), ('secciones.csv', 'tract_code', vs, ns)):
        csv_desc(os.path.join(DESC, f), clave, v, n, fam, True)
    f = os.path.join(DESC, 'resultados_secciones_largo.csv')
    raw = pd.read_csv(f, dtype=str, keep_default_na=False)
    sel = (raw.eleccion == Y).to_numpy()
    cand = lar.loc[sel, fam].fillna(0).sum(axis=1)
    raw.loc[sel, 'candidaturas'] = [repr(float(x)) for x in cand]
    raw.loc[sel, 'votantes'] = [repr(float(x)) for x in cand + lar.loc[sel, 'blancos'] + lar.loc[sel, 'nulos']]
    raw.to_csv(f, index=False)
    print('escrito')


if __name__ == '__main__':
    main()
