"""Datos de «Ceuta y Melilla, mesa a mesa» (Nacho, 2-12-2026): prepara los ficheros pequeños que lee ceuta_melilla_29n.py.

Entradas (fuera del repositorio):
  1. Ficheros de mesa del 29N que leyó el Worker de Interior la noche electoral, copiados del archivo R2 con la Action de solo
     lectura .github/workflows/mesas-ceuta.yml: mesas/getAvances/2/<pp>.csv (avances de las 14.00 y las 18.00) y
     mesas/getEscrutinio/2/<pp>.csv (escrutinio provisional, lectura de las 3.30 del 30-11), para Ceuta (51) y Melilla (52).
  2. Generales de julio de 2023 y noviembre de 2019 por mesa (Interior, vía pollspaindata: raw_poll_stations_congress_*,
     raw_candidacies_poll_congress_*, raw_candidacies_congress_*). Sin el voto exterior (municipio 999).
  3. Votos por sección del 29N y de 2023 del cruce por secciones (cruces-29n/datos/resultados_*.csv y candidaturas_*.csv.gz),
     que son la suma de las mesas.
Salida: datos/ceuta_melilla_29n_mesas.csv (una fila por mesa) y datos/ceuta_melilla_29n_avances.json (voto después del avance
de las 18.00 en Ceuta, Melilla y España, 2023 y 2026).
Uso: python3 ceuta_melilla_prep_29n.py <carpeta R2> <carpeta pollspaindata> <carpeta cruces-29n/datos>
"""
import csv
import glob
import json
import sys
from pathlib import Path

import pandas as pd

R2, PSD, CRU = (Path(a) for a in sys.argv[1:4])
OUT = Path(__file__).parent / 'datos'
i = lambda x: int(x.strip() or 0)

# ---- 29N por mesa
filas = []
for p in ('51', '52'):
    av = {}
    for linea in open(sorted(glob.glob(str(R2 / f'*mesas_getAvances_2_{p}.csv')))[-1], encoding='utf-8'):
        c = linea.split(';')
        if len(c) < 23:
            continue
        av[c[5] + c[6] + c[7]] = (round(i(c[18]) * i(c[19]) / 10000), round(i(c[21]) * i(c[22]) / 10000))   # censo × % de cada avance
    for linea in open(sorted(glob.glob(str(R2 / f'*mesas_getEscrutinio_2_{p}.csv')))[-1], encoding='utf-8'):
        c = linea.split(';')
        if len(c) < 23:
            continue
        k = c[5] + c[6] + c[7]
        assert i(c[13]) == i(c[12]), k   # mesa escrutada
        d = {'prov': p, 'mesa': k, 'censo': i(c[12]), 'votantes': i(c[15]), 'blancos': i(c[19]), 'nulos': i(c[21])}
        for j in range(23, len(c) - 3, 4):
            s = c[j + 1].strip()
            if s:
                d['v_' + s] = i(c[j + 2])
        d['av14'], d['av18'] = av[k]
        filas.append(d)
M = pd.DataFrame(filas).fillna(0)
for c in M.columns:
    if c.startswith('v_'):
        M[c] = M[c].astype(int)
M['candidaturas'] = M[[c for c in M.columns if c.startswith('v_')]].sum(axis=1)
assert (M.blancos + M.nulos + M.candidaturas == M.votantes).all()


# ---- 2023 y 2019 por mesa (pollspaindata), sin voto exterior
def anterior(y):
    ps = pd.read_parquet(PSD / f'raw_poll_stations_congress_{y}.parquet')
    cp = pd.read_parquet(PSD / f'raw_candidacies_poll_congress_{y}.parquet')
    cc = pd.read_parquet(PSD / f'raw_candidacies_congress_{y}.parquet')
    ps = ps[ps.cod_INE_prov.isin(['51', '52']) & (ps.cod_INE_mun != '999')].copy()
    cp = cp[cp.cod_INE_prov.isin(['51', '52']) & (cp.cod_INE_mun != '999')].copy()
    ab = cc.drop_duplicates('id_candidacies').set_index('id_candidacies').abbrev_candidacies.str.strip()
    fam = lambda s: 'PP' if s == 'PP' else 'PSOE' if 'PSOE' in s else 'VOX' if s == 'VOX' else 'CPM' if s in ('CPM', 'C.P.M.') or 'COALICION POR MELILLA' in s else 'OTROS'
    cp['f'] = cp.id_candidacies.map(ab).fillna('').map(fam)
    for d in (ps, cp):
        d['prov'] = d.cod_INE_prov
        d['mesa'] = d.cod_mun_district + d.cod_sec + d.cod_poll_station
    w = cp.pivot_table(index=['prov', 'mesa'], columns='f', values='ballots', aggfunc='sum').fillna(0)
    ps = ps.set_index(['prov', 'mesa'])
    a = y[2:4]
    out = pd.DataFrame({f'censo{a}': ps.census_INE, f'votantes{a}': ps.blank_ballots + ps.invalid_ballots + ps.party_ballots,
                        f'av18_{a}': ps.ballots_2, f'validos{a}': ps.blank_ballots + ps.party_ballots})
    for f in ('PP', 'PSOE', 'VOX', 'CPM'):
        out[f'{f}{a}'] = w[f] if f in w else 0
    tot = {p: {'votantes': int(out.loc[p][f'votantes{a}'].sum()), 'av18': int(out.loc[p][f'av18_{a}'].sum()), 'censo': int(out.loc[p][f'censo{a}'].sum())} for p in ('51', '52')}
    # España, la misma cuenta (votantes después del avance de las 18.00), sin el voto exterior
    e = pd.read_parquet(PSD / f'raw_poll_stations_congress_{y}.parquet')
    e = e[e.cod_INE_mun != '999']
    tot['es'] = {'votantes': int((e.blank_ballots + e.invalid_ballots + e.party_ballots).sum()), 'av18': int(e.ballots_2.sum()), 'censo': int(e.census_INE.sum())}
    return out.astype(float), tot


A23, T23 = anterior('2023_07')
A19, T19 = anterior('2019_11')
X = M.set_index(['prov', 'mesa']).join(A23).join(A19)
X.reset_index().to_csv(OUT / 'ceuta_melilla_29n_mesas.csv', index=False, float_format='%.0f')

# ---- España el 29N: avance de las 18.00 y votantes, por sección (cruces-29n, copia del Worker)
r = {x['tract_code']: float(x['votantes']) for x in csv.DictReader(open(CRU / 'resultados_2026_11.csv'))}
CENSO_ES = sum(float(x['censo']) for x in csv.DictReader(open(CRU / 'resultados_2026_11.csv')))
VOT_ES = sum(r.values())
v18 = vf = 0
for f in glob.glob(str(CRU / 'secciones_29n_worker' / '*.json')):
    for k, (a1, a2) in json.load(open(f)).get('av', {}).items():
        if k in r and a2[0]:
            v18 += a2[1]
            vf += r[k]
T26 = {p: {'votantes': int(M[M.prov == p].votantes.sum()), 'av18': int(M[M.prov == p].av18.sum()), 'censo': int(M[M.prov == p].censo.sum())} for p in ('51', '52')}
T26['es'] = {'votantes': int(vf), 'av18': int(v18), 'part': 100 * VOT_ES / CENSO_ES}
(OUT / 'ceuta_melilla_29n_avances.json').write_text(json.dumps({'2026_11': T26, '2023_07': T23, '2019_11': T19}, indent=1), encoding='utf-8')
print(len(X), 'mesas;', {k: v for k, v in T26.items()})
print('2023', T23)

# ---- Secciones: geometría (generales-2026/data/sec y sec26) y votos de todas las candidaturas, 29N y 23J, para los mapas
import gzip  # noqa: E402
import collections  # noqa: E402
RAIZ = Path(__file__).resolve().parents[3]
NOMS = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'SUMAR': 'Sumar', 'SALF': 'SALF', 'PAZ,CASA Y TRABAJO': 'Podemos (Paz, Casa y Trabajo)',
        'FRENTE OBRERO': 'Frente Obrero', 'FO': 'Frente Obrero', 'CPM': 'Coalición por Melilla', 'PACMA': 'PACMA', 'LB': 'Libres',
        'RECORTES CERO': 'Recortes Cero', 'PUM+J': 'PUM+J'}


def res(f):
    return {x['tract_code']: {k: float(x[k] or 0) for k in ('censo', 'votantes', 'blancos', 'nulos', 'candidaturas')}
            for x in csv.DictReader(open(CRU / f)) if x['tract_code'][:2] in ('51', '52')}


def cand(f):
    o = collections.defaultdict(dict)
    for x in csv.DictReader(gzip.open(CRU / f, 'rt')):
        if x['tract_code'][:2] in ('51', '52'):
            o[x['tract_code']][x['siglas']] = int(float(x['votos']))
    return o


def dec(poly, S):
    out = []
    for parts in poly:
        rs = []
        for f in parts:
            x, y = f[0], f[1]
            r = [(x / S, y / S)]
            for k in range(2, len(f), 2):
                x += f[k]
                y += f[k + 1]
                r.append((x / S, y / S))
            rs.append(r)
        out.append(rs)
    return out


R26, R23 = res('resultados_2026_11.csv'), res('resultados_2023_07.csv')
C26, C23 = cand('candidaturas_2026_11.csv.gz'), cand('candidaturas_2023_07.csv.gz')
SEC = {}
for p in ('51', '52'):
    g = json.load(open(RAIZ / f'generales-2026/data/sec/{p}.json'))
    nv = json.load(open(RAIZ / f'generales-2026/data/sec26/{p}.json'))
    geo = dec(g['poly'], g['S'])
    i19 = {c: k for k, c in enumerate(g['cod'])}
    items = [(c, geo[k]) for k, c in enumerate(g['cod']) if k not in nv['quita']] + list(zip(nv['cod'], dec(nv['poly'], nv['S'])))
    S = []
    for c, rings in items:
        a, b = R26[c], R23.get(c)
        val = a['candidaturas'] + a['blancos']
        comp = bool(b) and 1 / 1.15 <= b['censo'] / a['censo'] <= 1.15 and c not in nv['cod']   # mismo código y censo parecido
        val0 = (b['candidaturas'] + b['blancos']) if b else 0
        k = i19.get(c)
        S.append({'c': c, 'censo': int(a['censo']), 'vot': int(a['votantes']), 'val': int(val), 'comp': comp,
                  'censo23': int(b['censo']) if comp else None, 'vot23': int(b['votantes']) if comp else None, 'val23': int(val0) if comp else None,
                  'part19': g['2019_11_part'][k] if (k is not None and comp) else None,
                  'v': {NOMS.get(s, s): x for s, x in C26[c].items() if x}, 'v23': {NOMS.get(s, s): x for s, x in C23[c].items() if x} if comp else {},
                  'rings': [[[round(x, 5), round(y, 5)] for x, y in r] for r in rings]})
    SEC[p] = S
(OUT / 'ceuta_melilla_29n_secciones.json').write_text(json.dumps(SEC, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print({p: len(s) for p, s in SEC.items()}, 'secciones')

# ---- Sociodemografía por sección (covariables del cruce por secciones): renta por unidad de consumo (INE, Atlas de Renta),
#      tasa de paro (Censo 2021), universitarios sobre mayores de 15 años y nacidos en África (Censo anual)
cv = pd.read_csv(CRU / 'covariables_2026.csv', dtype={'tract_code': str})
cv = cv[cv.tract_code.str[:2].isin(['51', '52'])]
cv[['tract_code', 'renta_anyo', 'renta_uc', 'paro', 'censo_est_anyo', 'est_superior', 'censo_anyo', 'nac_africa']].to_csv(
    OUT / 'ceuta_melilla_29n_sociodemo.csv', index=False)
print(len(cv), 'secciones con sociodemografía')
