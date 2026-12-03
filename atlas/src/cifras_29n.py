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

# ---------------------------------------------------------------- 4. Vícar y Almonte: los dos municipios grandes donde ganó Vox (3-12-2026)
VIC, ALM = ix('Vícar'), ix('Almonte')
AND = ['04', '11', '14', '18', '21', '23', '29', '41']
vox_gana = [c for c in M.index if G26[c] == 'VOX']
vg5 = [c for c in vox_gana if M.at[c, 'censo'] >= 5000]
seg = lambda c: F26.loc[c].drop('VOX').idxmax()
def _mun(c, ks):
    return {'municipio': nm(c), 'provincia': R.prov(c), 'electores': int(M.at[c, 'censo']), 'ganador': G26[c],
            **{k: r1(F26.at[c, k]) for k in ks}, 'votos': {k: int(F26v.at[c, k]) for k in ks},
            **({'k23': {k: r1(F23.at[c, k]) for k in ks if k in F23.columns}, 'gana_23': G23[c]} if c in F23.index else {}),
            'part': r1(100 * M.at[c, 'votantes'] / M.at[c, 'censo'])}
def _prov(p, ks):
    ii = M.index[M.index.str[:2] == p]; v = F26v.loc[ii].sum(); w = M.loc[ii, 'validos'].sum()
    return {k: r1(100 * v[k] / w) for k in ks}
an = M.index[M.index.str[:2].isin(AND)]
vox5 = F26.loc[M.index[M.censo >= 5000], 'VOX'].sort_values(ascending=False)
C['vicar_almonte'] = {
    'vicar': _mun(VIC, ['VOX', 'PP', 'PSOE', 'FA', 'AA', 'SALF']), 'almonte': _mun(ALM, ['VOX', 'PP', 'PSOE', 'FA', 'AA', 'SALF']),
    'almeria': _prov('04', ['PP', 'PSOE', 'VOX']), 'huelva': _prov('21', ['PP', 'PSOE', 'VOX']),
    'espana_vox': r1(ES['VOX']), 'n_vox_gana': len(vox_gana), 'n_vox_gana_1000': sum(1 for c in vox_gana if M.at[c, 'censo'] >= 1000),
    'n_mun': int(len(M)), 'n_5000': int((M.censo >= 5000).sum()), 'vox_gana_5000': [nm(c) for c in vg5],
    'siguiente_vox_gana': max(((nm(c), int(M.at[c, 'censo'])) for c in vox_gana if M.at[c, 'censo'] < 5000), key=lambda x: x[1]),
    'n_and': int(len(an)), 'n_vox_and': sum(1 for c in an if G26[c] == 'VOX'),
    'segundo': {'vicar': seg(VIC), 'almonte': seg(ALM)},
    'vox_rank_5000': {'vicar': int(list(vox5.index).index(VIC)) + 1, 'almonte': int(list(vox5.index).index(ALM)) + 1},
    'vox_top_5000': [(nm(c), r1(v)) for c, v in vox5.head(4).items()],
    'margen': {'vicar': int(F26v.at[VIC, 'VOX'] - F26v.at[VIC, 'PP']), 'almonte': int(F26v.at[ALM, 'VOX'] - F26v.at[ALM, 'PP'])},
    'vox_gana_1000_lista': [{k: v for k, v in _mun(c, ['VOX', 'PP', 'PSOE']).items() if k not in ('votos', 'k23')}
                            for c in sorted(vox_gana, key=lambda c: -M.at[c, 'censo']) if M.at[c, 'censo'] >= 1000],
    'n_vox_gana_prov': {R.prov(c): sum(1 for d in vox_gana if d[:2] == c[:2]) for c in vox_gana},
    'vecinos_almeria': [_mun(ix(n), ['VOX', 'PP', 'PSOE']) for n in ('El Ejido', 'Roquetas de Mar', 'Adra', 'La Mojonera')],
}
va = C['vicar_almonte']
assert sorted(va['vox_gana_5000']) == ['Almonte', 'Vícar'] and va['segundo'] == {'vicar': 'PP', 'almonte': 'PP'}
assert va['vicar']['gana_23'] == 'PP' and va['almonte']['gana_23'] == 'PP' and va['vox_rank_5000']['vicar'] == 1
assert va['vicar']['votos']['VOX'] - va['vicar']['votos']['PP'] == 152 and va['almonte']['votos']['VOX'] - va['almonte']['votos']['PP'] == 120
pd.DataFrame([{k: v for k, v in _mun(c, ['VOX', 'PP', 'PSOE']).items() if k not in ('votos', 'k23')} for c in sorted(vox_gana, key=lambda c: -M.at[c, 'censo'])]
             ).to_csv(CSV / 'vicar-almonte.csv', index=False)
MAPA_VA = {'cods': [c for c in an], 'marca': [VIC, ALM],
           'extra': {c: f'Vox saca {_miles(F26v.at[c, "VOX"] - F26v.at[c, seg(c)])} más que el {NB.get(seg(c), seg(c))}' for c in an if G26[c] == 'VOX'}}

# ---------------------------------------------------------------- 5. Gáldar: la lista de su alcalde, el doble que el PSOE (3-12-2026)
GAL, GUI = ix('Gáldar'), '35023'
GC = ['35001', '35002', '35005', '35006', '35008', '35009', '35011', '35012', '35013', '35016', '35019', '35020',
      '35021', '35022', '35023', '35025', '35026', '35027', '35031', '35032', '35033']   # Gran Canaria
pl = R.W['ambitos']['PR']['35']
cc_lista = next(x for x in pl['c'] if x[0].startswith('1.'))
nc_lista = next(x for x in pl['c'] if x[0].startswith('NC-BC'))
can = M.index[M.index.str[:2].isin(['35', '38'])]
cc_rank = F26.loc[can, 'CC'].sort_values(ascending=False)
gal_ks = ['CC', 'PSOE', 'PP', 'VOX', 'FA']
C['galdar'] = {
    'galdar': _mun(GAL, gal_ks), 'guia': _mun(GUI, gal_ks),
    'galdar_23': {k: r1(F23.at[GAL, k]) for k in ('NC', 'PSOE', 'PP', 'VOX', 'FA', 'CC')}, 'galdar_23_votos': {k: int(M23.at[GAL, k]) for k in ('NC', 'CC')},
    'guia_23': {k: r1(F23.at[GUI, k]) for k in ('NC', 'PSOE', 'PP', 'CC')},
    'provincia': {**_prov('35', ['PSOE', 'PP', 'VOX', 'CC', 'FA']), 'gana': max(['PSOE', 'PP', 'VOX', 'CC', 'FA'], key=lambda k: _prov('35', [k])[k])},
    'lista_cc': cc_lista[0], 'cc_votos_prov': int(cc_lista[1]), 'cc_escanos': int(cc_lista[2]),
    'lista_nc': nc_lista[0], 'escrutado_prov': pl['esc'],
    'gran_canaria': [_mun(c, gal_ks) for c in GC],
    'cc_top_canarias': [(nm(c), r1(v)) for c, v in cc_rank.head(4).items()],
    'cc_gana_canarias': [nm(c) for c in can if G26[c] == 'CC'],
    'n_gc_cc': sum(1 for c in GC if G26[c] == 'CC'),
}
gd = C['galdar']
assert gd['provincia']['gana'] == 'PSOE' and gd['galdar']['ganador'] == 'CC' and gd['cc_top_canarias'][0][0] == 'Gáldar' and gd['cc_escanos'] == 1
assert gd['galdar']['votos']['CC'] == 6941 and gd['galdar']['votos']['FA'] == 744 and gd['galdar']['CC'] > 2 * gd['galdar']['PSOE']
assert gd['n_gc_cc'] == 2 and gd['galdar_23']['NC'] == 38.4
pd.DataFrame([{k: v for k, v in x.items() if k not in ('votos', 'k23')} for x in gd['gran_canaria']]).to_csv(CSV / 'galdar.csv', index=False)
MAPA_GAL = {'marca': [GAL, GUI], 'extra': {c: f'Primero Canarias-CC: {_miles(F26v.at[c, "CC"])} ({str(r1(F26.at[c, "CC"])).replace(".", ",")} %)' for c in GC}}

# ---------------------------------------------------------------- 6. Irun, el municipio del PSOE entre vecinos de EH Bildu (3-12-2026)
IRU, HON = ix('Irun'), ix('Hondarribia')
VEC_I = ['Hondarribia', 'Lezo', 'Oiartzun', 'Bera', 'Lesaka']   # vecinos en España (Wikipedia; areq.net); además Hendaya, Urruña y Biriatou, en Francia
gi = M.index[M.index.str[:2] == '20']
g5 = gi[M.censo[gi] >= 5000]
rk = lambda k: int(list(F26.loc[g5, k].sort_values(ascending=False).index).index(IRU)) + 1
iks = ['PSOE', 'BILDU', 'PNV', 'PP', 'VOX', 'FA']
C['irun'] = {
    'irun': _mun(IRU, iks), 'hondarribia': _mun(HON, iks),
    'gipuzkoa': _prov('20', iks), 'n_gip': int(len(gi)), 'n_gip_5000': int(len(g5)),
    'gip_gana': {g: sum(1 for c in gi if G26[c] == g) for g in set(G26[c] for c in gi)},
    'gip_psoe': [nm(c) for c in sorted(gi, key=lambda c: -M.at[c, 'censo']) if G26[c] == 'PSOE'],
    'dis_hon': dis(IRU, HON), 'dis_hon_23': r1((F23.loc[IRU].fillna(0) - F23.loc[HON].fillna(0)).abs().sum() / 2),
    'vecinos': [{**{k: v for k, v in _mun(ix(n), iks).items() if k not in ('votos', 'k23')}, 'dis': dis(IRU, ix(n))} for n in VEC_I],
    'rank_5000': {k: rk(k) for k in ('BILDU', 'PP', 'VOX', 'PSOE')},
}
ir = C['irun']
assert ir['irun']['ganador'] == 'PSOE' and ir['hondarribia']['ganador'] == 'BILDU' and ir['irun']['gana_23'] == 'PSOE' and ir['hondarribia']['gana_23'] == 'PNV'
assert min(v['dis'] for v in ir['vecinos']) == ir['dis_hon'] > 23 and ir['rank_5000']['BILDU'] == ir['n_gip_5000'] and ir['rank_5000']['VOX'] == 1
assert ir['gip_psoe'][0] == 'Irun' and ir['gip_gana'].get('PSOE') == 4
pd.DataFrame([{'municipio': 'Irun', 'provincia': 'Gipuzkoa', 'electores': ir['irun']['electores'], 'ganador': 'PSOE', **{k: ir['irun'][k] for k in iks}, 'gana_23': ir['irun']['gana_23'], 'part': ir['irun']['part'], 'dis': 0}] +
             ir['vecinos']).to_csv(CSV / 'irun-hondarribia.csv', index=False)
MAPA_IRU = {'marca': [IRU, HON], 'extra': {ix(n): f'Se aparta {str(dis(IRU, ix(n))).replace(".", ",")} puntos del voto de Irun' for n in VEC_I}}

C['mapas'] = {'tias': MAPA_TIAS, 'caceres': MAPA_CAC, 'trebujena': MAPA_TRE, 'vicar_almonte': MAPA_VA, 'galdar': MAPA_GAL, 'irun': MAPA_IRU}
json.dump(C, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print({k: v for k, v in C['tias'].items() if k in ('dist', 'dist_23', 'puesto_23', 'n_10k', 'n_menos_10')},
      C['caceres']['margen'], C['caceres']['capital'], C['caceres']['resto'], C['caceres']['mun_psoe'], C['caceres']['mun_pp'],
      C['trebujena']['dis_jerez'], C['trebujena']['pp_puesto_menos'], [(v['municipio'], v['dis']) for v in C['trebujena']['vecinos']])
