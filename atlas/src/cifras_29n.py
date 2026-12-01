"""Atlas: cifras de las piezas del 29N (30-11-2026). Escribe atlas/src/cifras_29n.json y un CSV por pieza en atlas/datos/.

Fuente del 29N: el escrutinio provisional de Interior que sirvió el Worker de la noche electoral, el mismo de las piezas de
actualidad (actualidad/src/resumenes/resultados_29n.py): municipios sin el voto exterior (CERA), que se suma en el escrutinio
general. 2023: resultados por mesa de Interior sumados por municipio. Porcentajes sobre voto válido (candidaturas + blancos).
Familias como en resultados_29n: Frente Amplio frente a Sumar 2023; Podemos aparte; PP de Navarra con UPN.

Uso: python3 atlas/src/cifras_29n.py (antes de controles.py y paginas.py).
"""
import json
import pathlib
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'actualidad/src/resumenes'))
import resultados_29n as R  # noqa: E402

OUT = ROOT / 'atlas/src/cifras_29n.json'
CSV = ROOT / 'atlas/datos'
B = ['PP', 'PSOE', 'VOX', 'FA']                       # los cuatro partidos que se presentan en toda España
NB = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'FA': 'Frente Amplio', 'AA': 'Adelante Andalucía', 'PODEMOS': 'Podemos', 'SALF': 'SALF'}
r1 = lambda x: round(float(x), 1)
nm = lambda c: R.MUNI.at[c, 'municipio']
ix = lambda n: R.MUNI.index[R.MUNI.municipio == n][0]

M = R.M26[R.M26.votantes > 0].copy()
M23 = R.M23


def familias(df, cols, f):
    out = {}
    for c in cols:
        k = f(c)
        out[k] = out.get(k, 0) + df[c]
    return pd.DataFrame(out)


F26v = familias(M, R.P26, lambda c: R.familia(c) or c)                        # votos por familia
F26 = F26v.div(M.validos, axis=0) * 100
ES = familias(R.T26.to_frame().T, R.P26, lambda c: R.familia(c) or c).iloc[0] / R.T26.validos * 100
C23 = [c for c in R.P23 if c not in ('PP', 'UPN')] + ['PP_NAV']
F23 = familias(M23, C23, lambda c: {'SUMAR': 'FA', 'PP_NAV': 'PP'}.get(c, c)).div(M23.validos, axis=0) * 100
ES23 = familias(R.T23.to_frame().T, C23, lambda c: {'SUMAR': 'FA', 'PP_NAV': 'PP'}.get(c, c)).iloc[0] / R.T23.validos * 100
G26, G23, _, _ = R.ganadores(M, M23)
C = {}

# ---------------------------------------------------------------- 1. Tías, el municipio que más se parece a España
dist = (F26[B] - ES[B]).abs().sum(axis=1)                     # suma de las diferencias, en puntos, con los cuatro
dist23 = (F23[B] - ES23[B]).abs().sum(axis=1)
grandes = M.index[M.censo >= 10000]
rk = dist[grandes].sort_values()
TIAS = ix('Tías')
rk23 = dist23.reindex(grandes).dropna().sort_values()
c50 = dist[M.index[M.censo >= 50000]].sort_values()
suma = (dist + dist23).reindex(grandes).dropna().sort_values()   # las dos elecciones juntas
assert suma.index[0] == TIAS and rk.index[1] == TIAS and nm(rk.index[0]) == 'Tuineje', (nm(suma.index[0]), nm(rk.index[0]))
pen50 = [c for c in c50.index if c[:2] not in ('35', '38', '07')]
C['tias'] = {
    'espana': {k: r1(ES[k]) for k in B}, 'espana_23': {k: r1(ES23[k]) for k in B},
    'tias': {k: r1(F26.at[TIAS, k]) for k in B}, 'tias_23': {k: r1(F23.at[TIAS, k]) for k in B},
    'otros_espana': r1(100 - ES[B].sum()), 'otros_tias': r1(100 - F26.loc[TIAS, B].sum()),   # todo lo demás, blancos incluidos
    'cc_tias': r1(100 * M.at[TIAS, 'CC'] / M.at[TIAS, 'validos']),
    'dist': r1(dist[TIAS]), 'dist_23': r1(dist23[TIAS]), 'puesto_23': int(list(rk23.index).index(TIAS)) + 1,
    'n_10k': int(len(grandes)), 'censo': int(M.at[TIAS, 'censo']), 'ganador': G26[TIAS], 'ganador_23': G23.get(TIAS),
    'part': r1(100 * M.at[TIAS, 'votantes'] / M.at[TIAS, 'censo']), 'part_espana': r1(100 * R.T26.votantes / R.T26.censo),
    'siguientes': [{'municipio': nm(c), 'provincia': R.prov(c), 'censo': int(M.at[c, 'censo']), 'dist': r1(dist[c]),
                    **{k: r1(F26.at[c, k]) for k in B}} for c in rk.index[:10]],
    'mas_50k': [{'municipio': nm(c), 'provincia': R.prov(c), 'censo': int(M.at[c, 'censo']), 'dist': r1(dist[c]),
                 **{k: r1(F26.at[c, k]) for k in B}} for c in c50.index[:5]],
    'peninsula_50k': {'municipio': nm(pen50[0]), 'dist': r1(dist[pen50[0]])},
    'suma': r1(suma[TIAS]), 'suma_segundo': {'municipio': nm(suma.index[1]), 'suma': r1(suma.iloc[1])},
    'puesto_26': 2, 'primero_26': {'municipio': nm(rk.index[0]), 'dist': r1(rk.iloc[0]), 'dist_23': r1(dist23[rk.index[0]]),
                                   'puesto_23': int(list(rk23.index).index(rk.index[0])) + 1, 'otros': r1(100 - F26.loc[rk.index[0], B].sum())},
    'primero_23': {'municipio': nm(rk23.index[0]), 'dist': r1(rk23.iloc[0])},
    'n_menos_10': int((dist[M.index[M.censo >= 1000]] < 10).sum()), 'n_1000': int((M.censo >= 1000).sum()),
}
assert C['tias']['ganador'] == 'PP'
pd.DataFrame(C['tias']['siguientes']).to_csv(CSV / 'tias-29n.csv', index=False)
MAPA_TIAS = {'cods': [c for c in M.index[M.censo >= 1000] if dist[c] < 10],
             'extra': {c: f'Se aparta {str(r1(dist[c])).replace(".", ",")} puntos del voto de España' for c in M.index[M.censo >= 1000] if dist[c] < 10}}

# ---------------------------------------------------------------- 2. Cáceres: la provincia por 339 votos, la capital del PP
pr = R.W['ambitos']['PR']['10']
votos = {k: v for k, v, _ in pr['c']}
assert pr['c'][0][0] == 'PSOE' and pr['c'][1][0] == 'PP' and pr['esc'] == 100
gan_prov = {k: v['c'][0][0] for k, v in R.W['ambitos']['PR'].items()}
psoe_prov = sorted(R.PROV_NOMBRE[k] for k, g in gan_prov.items() if R.familia(g) == 'PSOE')
CAP = '10037'
assert nm(CAP) == 'Cáceres'
mp = M[M.index.str[:2] == '10']
resto = mp[mp.index != CAP]
fr = lambda df, k: 100 * F26v.loc[df.index, k].sum() / df.validos.sum()
gp = G26[mp.index]
plas = ix('Plasencia')
cera = json.load(open(ROOT / 'atlas/src/cera_2023_caceres.json'))
MAD = json.load(open(ROOT / 'atlas/src/cifras.json'))['madrid']   # voto exterior de Madrid en 2023 (construir.py)
C['caceres'] = {
    'psoe': int(votos['PSOE']), 'pp': int(votos['PP']), 'margen': int(votos['PSOE'] - votos['PP']), 'vox': int(votos['VOX']),
    'escanos': {k: e for k, _, e in pr['c'] if e}, 'censo': int(pr['ct']), 'votantes': int(pr['vo']),
    'pct_psoe': r1(100 * votos['PSOE'] / (sum(votos.values()) + pr['bl'])), 'pct_pp': r1(100 * votos['PP'] / (sum(votos.values()) + pr['bl'])),
    'provincias_psoe': psoe_prov, 'n_provincias_psoe': len(psoe_prov),
    'capital': {k: r1(F26.at[CAP, k]) for k in B}, 'capital_23': {k: r1(F23.at[CAP, k]) for k in B},
    'capital_votos': {k: int(F26v.at[CAP, k]) for k in ('PP', 'PSOE', 'VOX')}, 'capital_censo': int(M.at[CAP, 'censo']),
    'resto': {k: r1(fr(resto, k)) for k in B}, 'resto_votos': {k: int(F26v.loc[resto.index, k].sum()) for k in ('PP', 'PSOE')},
    'n_mun': int(len(mp)), 'mun_psoe': int((gp == 'PSOE').sum()), 'mun_pp': int((gp == 'PP').sum()),
    'mun_empate': int((gp == 'EMPATE').sum()), 'mun_vox': int((gp == 'VOX').sum()),
    'plasencia': {k: r1(F26.at[plas, k]) for k in B}, 'plasencia_votos': {k: int(F26v.at[plas, k]) for k in ('PP', 'PSOE')},
    'prov_23_margen': int(R.PR23.at['10', 'PSOE'] - R.PR23.at['10', 'PP']),
    'prov_23': {k: int(R.PR23.at['10', c]) for k, c in (('PP', 'PP'), ('PSOE', 'PSOE'))},
    'cera_2023': cera, 'cera_umbral': r1(100 * (votos['PSOE'] - votos['PP']) / cera['votos_candidaturas']),
    'madrid_cera_ventaja_pct': r1(100 * (MAD['cera_pp'] - MAD['cera_psoe']) / MAD['cera_total_candidaturas']),
    'madrid_cera_recorte': int(round((MAD['cera_pp'] - MAD['cera_psoe']) / MAD['cera_total_candidaturas'] * cera['votos_candidaturas'])),
    'cuarto_cociente': int(votos['PP'] // 2), 'falta_vox': int(votos['PP'] // 2 - votos['VOX']) + 1,
    'capital_ventaja_pp': int(F26v.at[CAP, 'PP'] - F26v.at[CAP, 'PSOE']), 'resto_ventaja_psoe': int(F26v.loc[resto.index, 'PSOE'].sum() - F26v.loc[resto.index, 'PP'].sum()),
}
assert C['caceres']['psoe'] // 2 > C['caceres']['vox'] and C['caceres']['falta_vox'] > C['caceres']['cera_2023']['votos_candidaturas']   # el CERA no puede mover escaños
assert C['caceres']['capital_ventaja_pp'] - C['caceres']['resto_ventaja_psoe'] == -339
assert C['caceres']['margen'] == 339 and len(psoe_prov) == 11, psoe_prov
# las que gana el PSOE fuera de Cataluña, País Vasco, Navarra, Canarias y Melilla: solo Cáceres
assert [p for k, p in R.PROV_NOMBRE.items() if R.familia(gan_prov[k]) == 'PSOE' and k not in ('08', '17', '25', '43', '01', '20', '48', '31', '35', '38', '52')] == ['Cáceres']
pd.DataFrame([{'municipio': nm(c), 'electores': int(M.at[c, 'censo']), 'ganador': G26[c], **{k: r1(F26.at[c, k]) for k in B}}
              for c in mp.sort_values('censo', ascending=False).index]).to_csv(CSV / 'caceres-29n.csv', index=False)
_miles = lambda x: f'{int(x):,}'.replace(',', '.') + (' voto' if int(x) == 1 else ' votos')
MAPA_CAC = {'extra': {c: (f'El PSOE saca {_miles(F26v.at[c, "PSOE"] - F26v.at[c, "PP"])} más que el PP' if F26v.at[c, 'PSOE'] > F26v.at[c, 'PP']
                          else f'El PP saca {_miles(F26v.at[c, "PP"] - F26v.at[c, "PSOE"])} más que el PSOE' if F26v.at[c, 'PP'] > F26v.at[c, 'PSOE'] else 'PP y PSOE empatan en votos')
                      for c in mp.index}}

# ---------------------------------------------------------------- 3. Trebujena y Jerez
TRE, JER = ix('Trebujena'), ix('Jerez de la Frontera')
VEC = ['Jerez de la Frontera', 'Sanlúcar de Barrameda', 'Lebrija', 'La Puebla del Río', 'Aznalcázar']   # vecinos (Wikipedia, IGN)
TODAS = [k for k in F26.columns]
dis = lambda a, b: r1((F26.loc[a, TODAS].fillna(0) - F26.loc[b, TODAS].fillna(0)).abs().sum() / 2)
t = {k: r1(F26.at[TRE, k]) for k in B + ['AA', 'PODEMOS']}
mc = M[M.index.str[:2] == '11']
pp_min = F26.loc[mc.index, 'PP'].sort_values()
izq = (F26.loc[mc.index, 'PSOE'] + F26.loc[mc.index, 'FA']).sort_values(ascending=False)
H = pd.read_csv('/mnt/project-files/generales/datos/historico/municipios_largo.csv.gz', dtype={'mun_code': str})
ht = H[(H.tipo == 'generales') & (H.mun_code == TRE)].sort_values('eleccion')
hist = [{'eleccion': e, 'gana': g, 'PSOE': r1(100 * p / (v)) if v else None, 'SUMAR': r1(100 * s / v) if v else None}
        for e, g, p, s, v in zip(ht.eleccion, ht.gana, ht.PSOE.fillna(0), ht.SUMAR.fillna(0), ht[['PP', 'PSOE', 'VOX', 'SUMAR', 'CS', 'UPYD', 'ERC', 'JUNTS', 'PNV', 'BILDU', 'BNG', 'CC', 'UCD', 'CDS', 'OTROS']].fillna(0).sum(axis=1))]
C['trebujena'] = {
    'trebujena': t, 'jerez': {k: r1(F26.at[JER, k]) for k in B + ['AA', 'PODEMOS']},
    'trebujena_votos': {k: int(F26v.at[TRE, k]) for k in B + ['AA']}, 'jerez_votos': {k: int(F26v.at[JER, k]) for k in B + ['AA']},
    'trebujena_23': {k: r1(F23.at[TRE, k]) for k in B + ['AA']}, 'aa_votos_23': int(M23.at[TRE, 'AA']), 'jerez_23': {k: r1(F23.at[JER, k]) for k in B},
    'censo_t': int(M.at[TRE, 'censo']), 'censo_j': int(M.at[JER, 'censo']),
    'part_t': r1(100 * M.at[TRE, 'votantes'] / M.at[TRE, 'censo']), 'part_j': r1(100 * M.at[JER, 'votantes'] / M.at[JER, 'censo']),
    'gana_t': G26[TRE], 'gana_j': G26[JER],
    'dis_jerez': dis(TRE, JER), 'dis_jerez_23': r1((F23.loc[TRE].fillna(0) - F23.loc[JER].fillna(0)).abs().sum() / 2),
    'v2008': {k: int(ht.loc[ht.eleccion == '2008_03', k].iloc[0]) for k in ('PSOE', 'SUMAR')},
    'n_hist': int(len(ht)), 'n_izq_gana': int((ht.gana == 'SUMAR').sum()), 'falta_1982': '1982_10' not in set(ht.eleccion),
    'listas_izq': {'1977_06': 'PCE', '1986_06': 'IU', '2015_12': 'Podemos', '2023_07': 'Sumar'},
    'vecinos': [{'municipio': n, 'provincia': R.prov(ix(n)), 'electores': int(M.at[ix(n), 'censo']), 'ganador': G26[ix(n)], 'dis': dis(TRE, ix(n)),
                 **{k: r1(F26.at[ix(n), k]) for k in B + ['AA']}} for n in VEC],
    'pp_menos_primero': {'municipio': nm(pp_min.index[0]), 'PP': r1(pp_min.iloc[0])}, 'izq_primero': {'municipio': nm(izq.index[0]), 'izq': r1(izq.iloc[0])},
    'pp_puesto_menos': int(list(pp_min.index).index(TRE)) + 1, 'n_mun_cadiz': int(len(mc)),
    'izq_puesto': int(list(izq.index).index(TRE)) + 1, 'izq_t': r1(izq[TRE]),
    'historia': hist,
}
assert C['trebujena']['gana_t'] == 'PSOE' and C['trebujena']['gana_j'] == 'PP'
assert C['trebujena']['n_hist'] == 15 and C['trebujena']['n_izq_gana'] == 14 and C['trebujena']['falta_1982'] and C['trebujena']['v2008'] == {'PSOE': 1711, 'SUMAR': 1709}
assert min(v['dis'] for v in C['trebujena']['vecinos']) > 29
pd.DataFrame([{'municipio': 'Trebujena', 'provincia': 'Cádiz', 'electores': C['trebujena']['censo_t'], 'ganador': 'PSOE', 'dis': 0,
               **{k: t[k] for k in B + ['AA']}}] + C['trebujena']['vecinos']).to_csv(CSV / 'trebujena-jerez.csv', index=False)
MAPA_TRE = {'cods': [TRE] + [ix(n) for n in VEC], 'marca': [TRE],
            'extra': {ix(n): f'Se aparta {str(dis(TRE, ix(n))).replace(".", ",")} puntos del voto de Trebujena' for n in VEC}}

C['mapas'] = {'tias': MAPA_TIAS, 'caceres': MAPA_CAC, 'trebujena': MAPA_TRE}
json.dump(C, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print({k: v for k, v in C['tias'].items() if k in ('dist', 'dist_23', 'puesto_23', 'n_10k', 'n_menos_10')},
      C['caceres']['margen'], C['caceres']['capital'], C['caceres']['resto'], C['caceres']['mun_psoe'], C['caceres']['mun_pp'],
      C['trebujena']['dis_jerez'], C['trebujena']['pp_puesto_menos'], [(v['municipio'], v['dis']) for v in C['trebujena']['vecinos']])
