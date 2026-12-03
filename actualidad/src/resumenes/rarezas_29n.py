"""Las rarezas del 29N: lo que casi nadie hizo, de la provincia a la sección censal (Nacho, 3-12-2026: «reportaje de los casos
de secciones, municipios etc más peculiares»; eligió todos los partidos, no solo Vox).

No repite los récords (records_29n.py, records-secciones-29n): aquí van las provincias que van contra la corriente de España,
los municipios que votan distinto de todos sus vecinos, los pueblos sin un voto a un gran partido, las secciones que votan al
revés que su ciudad, las secciones con un trasvase limpio del PSOE a Vox y los pueblos donde votó todo el censo.
Porcentajes sobre votos válidos (candidaturas y blancos), escrutinio provisional de Interior sin voto exterior.
Vecinos: municipios que comparten un tramo de límite en las líneas límite municipales del IGN (vía es-atlas).
Secciones: /mnt/project-files/cruces-29n/datos (voto por sección del Worker), sin las actas con errores evidentes (raras.csv).
Trasvase limpio: /mnt/project-files/vox-casos-29n (hilo de La Razón), mismo criterio que allí.
Uso, desde la raíz: python3 actualidad/src/resumenes/rarezas_29n.py
"""
import collections
import json

import numpy as np
import pandas as pd

import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, RAIZ, barras, esc, figura, mapa_provincias, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = lambda v: ('+' if v > 0 else '−' if v < 0 else '') + n(abs(v), 1)
SLUG = 'rarezas-elecciones-generales-29n'
M, M23 = R.M26[R.M26.validos > 0], R.M23
nom, col = R.nom, R.col
nm = lambda c: R.MUNI.at[c, 'municipio']
NP = R.PROV_NOMBRE
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')
G26, G23, _, _ = R.ganadores(M, M23)
CRU = '/mnt/project-files/cruces-29n/'
VOXC = '/mnt/project-files/vox-casos-29n/'


def fam(df, cols, f):
    out = {}
    for c in cols:
        k = f(c)
        out[k] = out.get(k, 0) + df[c]
    return pd.DataFrame(out)


F26v = fam(M, R.P26, lambda c: R.familia(c) or c)
F26 = F26v.div(M.validos, axis=0) * 100
C23 = [c for c in R.P23 if c not in ('PP', 'UPN')] + ['PP_NAV']
F23v = fam(M23, C23, lambda c: {'SUMAR': 'FA', 'PP_NAV': 'PP'}.get(c, c))
TODAS = list(F26.columns)

# ---------------------------------------------------------------- 1. provincias a contracorriente
SIN = {'VOX': {'38'}, 'FA': {'44', '51', '52'}}   # sin lista uno de los dos años (Vox en SC de Tenerife 2023; FA en Teruel, Ceuta y Melilla 2026)
PRV = sorted(set(M.index.str[:2]))
def pct(Fv, V, pref, k):
    i = Fv.index[Fv.index.str[:2] == pref] if pref else Fv.index
    return 100 * Fv.loc[i, k].sum() / V.loc[i].sum()
def pct_es(Fv, V, k, sin=()):
    i = Fv.index[~Fv.index.str[:2].isin(sin)]
    return 100 * Fv.loc[i, k].sum() / V.loc[i].sum()
CAMB = {k: {pr: pct(F26v, M.validos, pr, k) - pct(F23v, M23.validos, pr, k) for pr in PRV if pr not in SIN.get(k, ())} for k in ('PP', 'PSOE', 'VOX', 'FA')}
ESD = {k: pct_es(F26v, M.validos, k, SIN.get(k, ())) - pct_es(F23v, M23.validos, k, SIN.get(k, ())) for k in ('PP', 'PSOE', 'VOX', 'FA')}
CONTRA = {k: sorted([pr for pr, d in CAMB[k].items() if np.sign(round(d, 1)) == -np.sign(ESD[k]) and round(d, 1) != 0], key=lambda pr: CAMB[k][pr] * -np.sign(ESD[k]), reverse=True)
          for k in CAMB}
assert ESD['PP'] < 0 and ESD['PSOE'] < 0 and ESD['VOX'] > 0 and ESD['FA'] < 0
assert CONTRA['VOX'] == ['51', '52'] and CONTRA['FA'] == [] and len(CAMB['FA']) == 49
SY = {y: 100 * df.loc['42', 'SY'] / df.loc['42', 'validos'] for y, df in (('26', R.PR26), ('23', R.PR23))}
TE = {y: 100 * df.loc['44', 'TE'] / df.loc['44', 'validos'] for y, df in (('26', R.PR26), ('23', R.PR23))}
PP_MAS = CONTRA['PP'][:3]
assert all(CAMB[k]['42'] > 0 and CAMB[k]['44'] > 0 for k in ('PP', 'PSOE'))   # «en las dos, el PP y el PSOE crecieron a la vez»

# ---------------------------------------------------------------- 2. municipios distintos de todos sus vecinos
# vecinos: municipios que comparten un tramo de límite en la topología del IGN (no vértices del mapa simplificado,
# que pierde límites cortos como Irun-Bera)
VEC = {k: set(v) for k, v in json.load(open(RAIZ / 'actualidad/src/resumenes/datos/vecinos_municipios_ign.json'))['vecinos'].items()}
ISLA = []
for c in M.index[M.censo >= 5000]:
    vs = [v for v in VEC.get(c, ()) if v in M.index]
    if len(vs) < 3 or G26[c] == 'EMPATE':
        continue
    if all(G26[v] not in (G26[c], 'EMPATE') for v in vs):
        agg = 100 * F26v.loc[vs].sum() / M.loc[vs, 'validos'].sum()
        dis = float((F26.loc[c, TODAS].fillna(0) - agg[TODAS].fillna(0)).abs().sum() / 2)
        ISLA.append(dict(c=c, n=nm(c), prov=R.prov(c), censo=int(M.at[c, 'censo']), g=G26[c], dis=dis, nv=len(vs),
                         vg=sorted(collections.Counter(G26[v] for v in vs).items(), key=lambda kv: (-kv[1], kv[0])), pg=float(F26.at[c, G26[c]])))
ISLA.sort(key=lambda d: -d['dis'])
IS = {d['n']: d for d in ISLA}
assert ISLA[0]['n'] == 'Matadepera' and ISLA[1]['n'] == 'Irun' and ISLA[1]['vg'] == [('BILDU', 5)]   # Irun linda con Hondarribia, Lezo, Oiartzun, Lesaka y Bera
ISLA_G = collections.Counter(d['g'] for d in ISLA)

# ---------------------------------------------------------------- 3. pueblos sin un voto a un gran partido
CERO = {k: M.index[F26v[k] == 0] for k in ('VOX', 'PP', 'PSOE')}
CERO23 = {'VOX': M23.index[(M23.VOX == 0) & (M23.index.str[:2] != '38') & (M23.validos > 0)],
          'PP': M23.index[(M23.PP_NAV == 0) & (M23.validos > 0)], 'PSOE': M23.index[(M23.PSOE == 0) & (M23.validos > 0)]}
MAYOR0 = {k: max(v, key=lambda c: M.at[c, 'censo']) for k, v in CERO.items()}
CERO_PROV = {k: collections.Counter(R.prov(c) for c in v).most_common(3) for k, v in CERO.items()}
assert len(CERO['VOX']) == 110 and nm(MAYOR0['VOX']) == 'Araitz'
assert 2 * (CERO_PROV['PP'][0][1] + CERO_PROV['PP'][1][1]) == len(CERO['PP'])   # «la mitad de ellos»

# ---------------------------------------------------------------- 4. secciones al revés que su ciudad
S = pd.read_csv(CRU + 'datos/resultados_2026_11.csv', dtype={'tract_code': str, 'mun_code': str})
RAR = set(pd.read_csv(CRU + 'salida/2026_11/raras.csv', dtype=str).tract_code)
S = S[~S.tract_code.isin(RAR)].copy()
PS = ['PP', 'PSOE', 'VOX', 'SUMAR', 'PODEMOS', 'SALF', 'ERC', 'JUNTS', 'CUP', 'PNV', 'BILDU', 'BNG', 'CC', 'AA']
FS = {'SUMAR': 'FA'}
S['val'] = S.candidaturas + S.blancos
MU = S.groupby('mun_code')[PS + ['val']].sum(); MU['nsec'] = S.groupby('mun_code').size()
MW = MU[PS].idxmax(axis=1)
PC = S[PS].div(S.val, axis=0) * 100
S['gw'] = S[PS].idxmax(axis=1); S['mw'] = S.mun_code.map(MW)
t2 = np.sort(S[PS].values, axis=1)[:, -2:]; S['emp'] = t2[:, 0] == t2[:, 1]
S['vent'] = [PC.at[i, a] - PC.at[i, b] for i, a, b in zip(S.index, S.gw, S.mw)]
BASE_I = S[(S.censo >= 500) & (S.mun_code.map(MU.nsec) >= 20)]
IS_S = BASE_I[(BASE_I.gw != BASE_I.mw) & ~BASE_I.emp].sort_values('vent', ascending=False)
_B = json.loads((RAIZ / 'generales-2026/data/barrios.json').read_text()); BAR = {k: _B['r'][v][0] for k, v in _B['s'].items()}
BAR['2807918045'] = 'Cañada Real, Villa de Vallecas'   # barrios.json la llama «Casco Histórico de Vallecas» (ver cruces-29n/piezas/util.py)
def secc(t):
    b = BAR.get(t)
    return f'{b}' if b else f'sección {t[5:7]}-{t[7:]}'
CEUTA = IS_S[IS_S.mun_code == '51001']
UNA = IS_S[IS_S.mun_code != '51001'].drop_duplicates('mun_code').head(10)
SEC = [dict(t=r.tract_code, mun=nm(r.mun_code), barrio=secc(r.tract_code), censo=int(r.censo), g=FS.get(r.gw, r.gw), pg=float(PC.at[i, r.gw]),
            m=FS.get(r.mw, r.mw), pm=float(PC.at[i, r.mw]), pmun=float(100 * MU.at[r.mun_code, r.mw] / MU.at[r.mun_code, 'val']), vent=float(r.vent))
       for i, r in UNA.iterrows()]
N_IS_S, N_BASE_I = len(IS_S), len(BASE_I)
CE = dict(n=len(CEUTA), max=float(CEUTA.vent.max() if len(CEUTA) else 0), ppsoe=float(PC.loc[CEUTA.index, 'PSOE'].max()) if len(CEUTA) else 0)
assert SEC[0]['g'] == 'PSOE' and SEC[0]['m'] == 'PP'
assert (CEUTA.gw == 'PSOE').all() and MW['51001'] == 'PP'   # «secciones que votan al PSOE en una ciudad que ganó el PP»
assert all(G26[next(c for c in MU.index if nm(c) == d['mun'])] == d['m'] for d in SEC[:3])   # el ganador del municipio coincide con el de Interior

# mapa de secciones: color del ganador solo en las secciones isla; el resto, gris claro
GEO = json.load(open(RAIZ / 'actualidad/datos-secciones-29n/geo_secciones.json'))['cod']
LEY = [('PSOE', 'PSOE'), ('PP', 'PP'), ('VOX', 'Vox'), ('FA', 'Frente Amplio'), ('BILDU', 'EH Bildu'), ('ERC', 'ERC'), ('JUNTS', 'Junts'), ('PNV', 'PNV'), ('BNG', 'BNG'), ('CC', 'CC')]
HEX = {'PSOE': '#e30613', 'PP': '#1d84ce', 'VOX': '#5ac035', 'FA': '#a2275f', 'BILDU': '#a5c400', 'ERC': '#f5b324', 'JUNTS': '#20c0b2', 'PNV': '#2b8a3e', 'BNG': '#7ab8e6', 'CC': '#f7d417'}   # el lienzo no entiende var(--…): los de mapa__ganador.json
PAL = [HEX[k] for k, _ in LEY] + ['#e4e0e2']
OSC = [HEX[k] for k, _ in LEY] + ['#3a363c']
IDX = {k: i for i, (k, _) in enumerate(LEY)}
isla_t = {r.tract_code: FS.get(r.gw, r.gw) for r in IS_S.itertuples()}
comp = set(BASE_I.tract_code)
V = [IDX.get(isla_t[t], len(LEY)) if t in isla_t else len(LEY) for t in GEO]   # el resto, gris (también las que quedan fuera del cálculo)
VISTAS = [['España', None]] + [[d['mun'], next(c for c in MU.index if nm(c) == d['mun'])] for d in SEC[:6]]
MAPA_SEC = {'titulo': 'Secciones que votan distinto que su municipio · 29N', 'leyenda': [[t, HEX[k]] for k, t in LEY if any(v == IDX[k] for v in V)] + [['El resto', '#e4e0e2']],
            'paleta': PAL, 'paleta_oscuro': OSC, 'v': V, 'vistas': VISTAS,
            'nota': 'Secciones de 500 electores o más en municipios de 20 secciones o más. En color, las que tienen un ganador distinto del de su municipio; en gris, el resto. Pasa el dedo o el ratón por una sección para ver su resultado.',
            'geo': 'geo_secciones.json', 'pop': 'pop_secciones.json'}
json.dump(MAPA_SEC, open(RAIZ / 'actualidad/datos-secciones-29n/mapa__rarezas-islas.json', 'w'), ensure_ascii=False, separators=(',', ':'))

# ---------------------------------------------------------------- 5. trasvase limpio del PSOE a Vox (hilo de La Razón)
TL = pd.read_csv(VOXC + 'trasvase_limpio.csv', dtype={'tract_code': str})
TL['dv'] = TL.VOX - TL.VOX23; TL['dp'] = TL.PSOE23 - TL.PSOE
TL = TL.sort_values('dv', ascending=False)
assert len(TL) == 7

# ---------------------------------------------------------------- 6. votó todo el censo
PART = 100 * M.votantes / M.censo
TODO = M.index[M.votantes == M.censo]
TODO_P = collections.Counter(R.prov(c) for c in TODO).most_common(3)
TODO_MAX = max(TODO, key=lambda c: M.at[c, 'censo'])
TODO23 = int(((M23.votantes == M23.censo) & (M23.censo > 0)).sum())

# cifras con nombre para la verificación (src/verificar_piezas.py)
CIF = {'n_contra_pp': len(CONTRA['PP']), 'n_contra_psoe': len(CONTRA['PSOE']), 'n_prov': len(PRV), 'n_fa_prov': len(CAMB['FA']),
       'n_isla': len(ISLA), 'n_isla_psoe': ISLA_G['PSOE'], 'n_isla_pp': ISLA_G['PP'], 'nv_matadepera': ISLA[0]['nv'],
       'vg_mat_1': ISLA[0]['vg'][0][1], 'vg_mat_2': ISLA[0]['vg'][1][1],
       'n_cero_vox': len(CERO['VOX']), 'n_cero_pp': len(CERO['PP']), 'n_cero_psoe': len(CERO['PSOE']),
       'n_cero23_vox': len(CERO23['VOX']), 'n_cero23_pp': len(CERO23['PP']), 'n_cero23_psoe': len(CERO23['PSOE']),
       'censo_cero_vox': int(M.at[MAYOR0['VOX'], 'censo']), 'censo_cero_pp': int(M.at[MAYOR0['PP'], 'censo']), 'censo_cero_psoe': int(M.at[MAYOR0['PSOE'], 'censo']),
       'cero_vox_prov1': CERO_PROV['VOX'][0][1], 'cero_vox_prov2': CERO_PROV['VOX'][1][1],
       'n_sec_base': N_BASE_I, 'n_sec_isla': N_IS_S, 'n_ceuta': CE['n'], 'n_trasvase': len(TL),
       'tl_vox23': int(TL.iloc[0].VOX23), 'tl_vox': int(TL.iloc[0].VOX), 'tl_psoe23': int(TL.iloc[0].PSOE23), 'tl_psoe': int(TL.iloc[0].PSOE),
       'n_todo': len(TODO), 'n_todo23': TODO23, 'censo_todo_max': int(M.at[TODO_MAX, 'censo']), 'todo_prov1': TODO_P[0][1],
       'min_censo_isla': 5000, 'min_vecinos': 3, 'min_censo_sec': 500, 'min_nsec': 20}

# ---------------------------------------------------------------- mapas y gráficos
EXTRA_IS = {d['c']: f'Gana {nom(d["g"])}; sus {d["nv"]} vecinos, ' + ' y '.join(f'{nom(k)} ({v})' for k, v in d['vg']) + f'. Se aparta {p(d["dis"])} puntos del voto de sus vecinos' for d in ISLA}
COL0 = {}
EXTRA0 = {}
for k in ('PSOE', 'PP', 'VOX'):
    for c in CERO[k]:
        COL0.setdefault(c, col(k))
        EXTRA0[c] = (EXTRA0.get(c, '') + ' · ' if c in EXTRA0 else '') + f'Ningún voto a {nom(k)}'
D = {'M29': {
    'islas': {'modo': 'lista', 'cods': [d['c'] for d in ISLA], 'extra': EXTRA_IS, 'etiqueta': 'Municipios de más de 5.000 electores con un ganador distinto del de todos sus vecinos'},
    'cero': {'modo': 'lista', 'cods': sorted(EXTRA0), 'colores': COL0, 'extra': EXTRA0, 'etiqueta': 'Municipios sin un solo voto a Vox, al PP o al PSOE'},
    'todo': {'modo': 'lista', 'cods': list(TODO), 'extra': {c: f'Votaron los {int(M.at[c, "censo"])} electores' for c in TODO}, 'etiqueta': 'Municipios donde votó todo el censo'},
}}
POPP = {k: R.pop_prov(k, f'<b>{NP[k]}</b><br>PP {sg(CAMB["PP"][k])} · PSOE {sg(CAMB["PSOE"][k])}' + (f' · Vox {sg(CAMB["VOX"][k])}' if k in CAMB['VOX'] else '') + ' puntos desde 2023', filas=6)
        for k in PRV}
D['POP'] = {'prov': POPP}
g_prov = figura(f'El PP baja en España, pero sube en {len(CONTRA["PP"])} provincias',
                'Cambio del voto al PP desde 2023 en cada provincia, en puntos; azul intenso, sube; claro, baja. Pasa el dedo o el ratón para ver los votos, el porcentaje y el cambio de cada candidatura',
                '<div data-pop="prov">' + mapa_provincias({k: col('PP') for k in PRV}, {}, 'Cambio del voto al PP por provincia',
                                                          opacidad={k: (.9 if CAMB['PP'][k] > 0 else .18) for k in PRV}, claves=True,
                                                          rotulos={k: sg(CAMB['PP'][k]) for k in PRV}) + '</div>',
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin el voto exterior. En Navarra, UPN-PP frente a UPN y PP sumados en 2023. Cálculo propio.',
                leyenda=[('Sube', col('PP')), ('Baja', f'color-mix(in srgb,{col("PP")} 18%,var(--bg))')],
                tabla=(['Provincia', 'PP', 'PSOE', 'Vox', 'Frente Amplio'],
                       [[NP[k], sg(CAMB['PP'][k]), sg(CAMB['PSOE'][k]), sg(CAMB['VOX'][k]) if k in CAMB['VOX'] else 'sin lista en 2023',
                         sg(CAMB['FA'][k]) if k in CAMB['FA'] else 'sin lista en 2026'] for k in sorted(PRV, key=lambda k: NP[k])]))
g_islas = figura(f'{len(ISLA)} municipios votan distinto que todos sus vecinos',
                 'Municipios de más de 5.000 electores y al menos tres vecinos cuyo partido más votado el 29N no ganó en ninguno de los municipios con los que lindan. Color del ganador; pasa el dedo o el ratón para ver su voto y el de sus vecinos',
                 mapa29n.caja('islas'), 'Fuente: Ministerio del Interior, escrutinio provisional del 29N. Vecinos, según los límites del mapa municipal. Cálculo propio.',
                 [(nom(k), col(k)) for k, _ in ISLA_G.most_common(6)],
                 tabla=(['Municipio', 'Provincia', 'Electores', 'Gana', 'Ganan sus vecinos', 'Distancia (puntos)'],
                        [[d['n'], d['prov'], n(d['censo']), nom(d['g']), ', '.join(f'{nom(k)} ({v})' for k, v in d['vg']), p(d['dis'])] for d in ISLA]))
g_cero = figura(f'{len(CERO["VOX"])} pueblos sin un voto a Vox, {len(CERO["PSOE"])} sin uno al PSOE y {len(CERO["PP"])} sin uno al PP',
                'Municipios donde Vox, el PP o el PSOE no sacaron ningún voto el 29N, en el color del partido que se quedó a cero. Pasa el dedo o el ratón por cada uno',
                mapa29n.caja('cero'), 'Fuente: Ministerio del Interior, escrutinio provisional del 29N, sin voto exterior. Cálculo propio.',
                [(f'Sin votos a {nom(k)}', col(k)) for k in ('VOX', 'PSOE', 'PP')])
g_sec = ('<figure class="mapa-sec" data-src="../datos-secciones-29n/mapa__rarezas-islas.json"></figure>')
g_sect = figura('Las secciones más a contracorriente de su municipio', 'La sección de cada municipio donde el ganador local saca más ventaja al partido que gana en el conjunto del municipio (una por municipio; Ceuta aparte)',
                '<div class="tbl"><table><thead><tr><th>Sección</th><th>Municipio</th><th class="n">Electores</th><th>Gana en la sección</th><th>Gana en el municipio</th></tr></thead><tbody>'
                + ''.join(f'<tr><td>{esc(d["barrio"])}</td><td>{esc(d["mun"])}</td><td class="n">{n(d["censo"])}</td><td>{nom(d["g"])}, {p(d["pg"])} %</td>'
                          f'<td>{nom(d["m"])}: {p(d["pmun"])} % en el municipio, {p(d["pm"])} % en la sección</td></tr>' for d in SEC)
                + '</tbody></table></div>', 'Fuente: Ministerio del Interior, voto por sección censal del 29N, sin voto exterior. Secciones de 500 electores o más en municipios de 20 secciones o más; sin las actas con errores evidentes. Nombres de barrio: OpenStreetMap, aproximados. Cálculo propio.')
g_tl = figura('Siete secciones donde los votos del PSOE parecen pasar a Vox',
              'Votos de PSOE y Vox en 2023 y el 29N en las secciones donde el PSOE pierde casi lo mismo que gana Vox, con la misma participación y el resto de partidos casi quietos',
              '<div class="tbl"><table><thead><tr><th>Sección</th><th>Provincia</th><th class="n">Electores</th><th class="n">PSOE 2023 → 29N</th><th class="n">Vox 2023 → 29N</th><th class="n">PP 2023 → 29N</th></tr></thead><tbody>'
              + ''.join(f'<tr><td>{esc(r.municipio)} ({r.tract_code[5:7]}-{r.tract_code[7:]})</td><td>{esc(r.provincia.split('/')[0])}</td><td class="n">{n(r.censo)}</td>'
                        f'<td class="n">{n(r.PSOE23)} → {n(r.PSOE)}</td><td class="n">{n(r.VOX23)} → {n(r.VOX)}</td><td class="n">{n(r.PP23)} → {n(r.PP)}</td></tr>' for r in TL.itertuples())
              + '</tbody></table></div>', 'Fuente: Ministerio del Interior, voto por sección de 2023 y del 29N, sin voto exterior. Criterio: Vox gana 25 votos o más; el PSOE pierde entre el 70 % y el 130 % de esa cifra; los votantes cambian un 5 % o menos, y el resto de candidaturas, blancos y nulos se mueven en total menos del 60 % de lo que gana Vox. Son datos agregados: no dicen qué votó cada persona. Cálculo propio.')
g_todo = figura(f'{len(TODO)} pueblos donde votaron todos', 'Municipios donde el número de votantes del 29N fue igual al de electores del censo (sin el voto exterior). Pasa el dedo o el ratón para ver cada uno',
                mapa29n.caja('todo'), 'Fuente: Ministerio del Interior, escrutinio provisional del 29N. Cálculo propio.')

# ---------------------------------------------------------------- texto
i0, i1, i2 = ISLA[0], ISLA[1], ISLA[2]
s0, s1, s2 = SEC[0], SEC[1], SEC[2]
vg_txt = lambda d: ' y '.join(f'{nom(k)} ({v})' for k, v in d['vg'])
pp3 = [f'{NP[k]} ({sg(CAMB["PP"][k])})' for k in PP_MAS]
ps3 = [f'{NP[k]} ({sg(CAMB["PSOE"][k])})' for k in CONTRA['PSOE'][:3]]
t0 = TL.iloc[0]
cuerpo = f'''
<p data-tipo="dato">Hay un 29N que no sale en los titulares. En él, Matadepera, un municipio de {n(i0['censo'])} electores pegado a Terrassa, vota a Junts mientras todos los municipios con los que linda votan a otros; en Araitz, en Navarra, ninguno de sus {n(M.at[MAYOR0['VOX'], 'censo'])} electores eligió la papeleta de Vox, y en {nm(TODO_MAX)} ({R.prov(TODO_MAX)}) votaron los {n(M.at[TODO_MAX, 'censo'])} del censo. Esta pieza recoge esas excepciones, de la provincia a la sección censal. No son récords, que ya contamos en {L("records-municipios-elecciones-generales-29n", "los récords por municipio")} y {L("records-secciones-29n", "por sección")}: son lugares que hicieron algo que casi nadie hizo.</p>

<h2>Las provincias a contracorriente</h2>
<p data-tipo="dato">El PP bajó en el conjunto de España {p(-ESD['PP'])} puntos respecto a 2023, pero subió en {len(CONTRA['PP'])} de las 52 provincias. Las mayores subidas, en {ord_(pp3)}. En Soria, Soria ¡Ya! pasó del {p(SY['23'])} % al {p(SY['26'])} %, y en Teruel, Teruel Existe, del {p(TE['23'])} % al {p(TE['26'])} %; en las dos, el PP y el PSOE crecieron a la vez.</p>
<p data-tipo="dato">El PSOE perdió {p(-ESD['PSOE'])} puntos en España, pero ganó voto en {len(CONTRA['PSOE'])} provincias; donde más, en {ord_(ps3)}. Lo de Melilla, donde el PSOE pasó a ser el más votado, lo contamos en {L('ceuta-melilla-participacion-mesa-a-mesa-29n', 'Ceuta y Melilla, mesa a mesa')}. Vox, que creció {p(ESD['VOX'])} puntos, subió en todas las provincias donde se presentó las dos veces salvo en dos: Ceuta ({sg(CAMB['VOX']['51'])}) y Melilla ({sg(CAMB['VOX']['52'])}). Y el Frente Amplio no tiene excepción: retrocede frente a Sumar en las {len(CAMB['FA'])} provincias donde hubo lista los dos años.</p>
{g_prov}

<h2>El municipio que no se parece a ninguno de sus vecinos</h2>
<p data-tipo="dato">Entre los municipios de más de 5.000 electores, {len(ISLA)} eligieron un ganador que no ganó en ninguno de los municipios con los que lindan. El que más se aparta es <strong>Matadepera</strong> (Barcelona): Junts fue el más votado, con el {p(i0['pg'])} %, mientras en sus {i0['nv']} vecinos ganaron {vg_txt(i0)}. Para medir la distancia, la pieza suma las diferencias de todas las candidaturas con el voto conjunto de los vecinos y divide entre dos: el porcentaje de votantes que tendría que cambiar de papeleta para que votaran igual. En Matadepera sale {p(i0['dis'])} puntos.</p>
<p data-tipo="dato">Le sigue <strong>Irun</strong>, donde el PSOE sacó el {p(i1['pg'])} % rodeado de municipios de EH Bildu ({p(i1['dis'])} puntos), un caso que contamos en el <a href="{BASE}atlas/fronteras/irun-hondarribia/">Atlas de las anomalías</a>; y <strong>{i2['n']}</strong> ({i2['prov']}), también del PSOE entre vecinos de {nom(i2['vg'][0][0])}. Por partidos, el PSOE es el ganador solitario en {ISLA_G['PSOE']} de estos municipios y el PP, en {ISLA_G['PP']}.</p>
{g_islas}

<h2>Ni un solo voto</h2>
<p data-tipo="dato">En {len(CERO['VOX'])} municipios, Vox no sacó ningún voto el 29N; en 2023 fueron {len(CERO23['VOX'])}, sin contar Santa Cruz de Tenerife, donde no se presentó. El mayor es Araitz (Navarra), con {n(M.at[MAYOR0['VOX'], 'censo'])} electores, y la provincia con más casos, {CERO_PROV['VOX'][0][0]} ({CERO_PROV['VOX'][0][1]}), seguida de {CERO_PROV['VOX'][1][0]} ({CERO_PROV['VOX'][1][1]}).</p>
<p data-tipo="dato">Al PSOE le pasó en {len(CERO['PSOE'])} municipios (en 2023, {len(CERO23['PSOE'])}); el mayor, {nm(MAYOR0['PSOE'])} ({R.prov(MAYOR0['PSOE'])}), con {n(M.at[MAYOR0['PSOE'], 'censo'])} electores. Y al PP, en {len(CERO['PP'])} (en 2023, {len(CERO23['PP'])}), la mitad de ellos en {CERO_PROV['PP'][0][0]} y {CERO_PROV['PP'][1][0]}; el mayor, {nm(MAYOR0['PP'])}, con {n(M.at[MAYOR0['PP'], 'censo'])}.</p>
{g_cero}

<h2>Islas dentro de la ciudad</h2>
<p data-tipo="dato">Dentro de cada ciudad también hay quien rema al revés. De las {n(N_BASE_I)} secciones censales de 500 electores o más en municipios con al menos 20 secciones, {n(N_IS_S)} eligieron un ganador distinto del de su municipio. La más extrema está en <strong>{s0['mun']}</strong>, en {s0['barrio']}: el {nom(s0['m'])}, que ganó la ciudad con el {p(s0['pmun'])} %, se quedó allí en el {p(s0['pm'])} %, y el {nom(s0['g'])} llegó al {p(s0['pg'])} %.</p>
<p data-tipo="dato">Le siguen {s1['barrio']}, en {s1['mun']} ({nom(s1['g'])} {p(s1['pg'])} %, {nom(s1['m'])} {p(s1['pm'])} %), y {s2['barrio']}, en {s2['mun']} ({nom(s2['g'])} {p(s2['pg'])} %, {nom(s2['m'])} {p(s2['pm'])} %). En Ceuta, {CE['n']} secciones votan al PSOE en una ciudad que ganó el PP; en la más extrema, el PSOE llega al {p(CE['ppsoe'])} %.</p>
{g_sec}
{g_sect}

<h2>Siete secciones donde el PSOE parece pasar a Vox</h2>
<p data-tipo="dato">Casi ninguna sección deja ver un trasvase de votos a simple vista: en la mayoría subió mucho la participación. Hay siete donde sí se dibuja: el PSOE pierde casi exactamente los votos que gana Vox, votan prácticamente los mismos y el resto de candidaturas apenas se mueve. La de más volumen está en {t0.municipio} ({t0.provincia.split('/')[0]}): Vox pasa de {n(t0.VOX23)} a {n(t0.VOX)} votos y el PSOE, de {n(t0.PSOE23)} a {n(t0.PSOE)}.</p>
<p data-tipo="contexto">Son datos agregados por sección, no de personas: el mismo resultado puede salir de votantes que cambian en varias direcciones. El cálculo del trasvase para toda España está en {L("de-donde-salen-votos-vox-29n", "de dónde salen los votos de Vox")}.</p>
{g_tl}

<h2>Votaron todos</h2>
<p data-tipo="dato">En {len(TODO)} municipios votó el censo entero (en 2023, {TODO23}). Son pueblos diminutos: el mayor, {nm(TODO_MAX)} ({R.prov(TODO_MAX)}), tiene {n(M.at[TODO_MAX, 'censo'])} electores, y {TODO_P[0][1]} de ellos están en {TODO_P[0][0]}. El voto de los residentes en el extranjero, que se suma el viernes, no cambia la cuenta: es un censo aparte.</p>
{g_todo}
<p data-tipo="contexto">Todos estos datos son del escrutinio provisional. El de cada municipio y cada sección se puede consultar en la <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">página de resultados</a>.</p>
'''
preguntas = [
    ('¿En cuántos municipios no sacó Vox ningún voto el 29N?', f'En {len(CERO["VOX"])}. El mayor es Araitz (Navarra), con {n(M.at[MAYOR0["VOX"], "censo"])} electores.'),
    ('¿Qué municipio vota más distinto de sus vecinos?', f'Entre los de más de 5.000 electores, Matadepera (Barcelona): ganó Junts y en sus vecinos ganaron {vg_txt(i0)}.'),
    ('¿En qué provincias bajó Vox el 29N?', f'Solo en Ceuta y Melilla. Subió en todas las demás donde se presentó también en 2023.'),
]
enlaces = (f'{L("records-municipios-elecciones-generales-29n", "Los récords del 29N")} · {L("records-secciones-29n", "Récords por sección")} · '
           f'{L("cambios-ganador-municipios-elecciones-generales-29n", "Cambios de ganador")} · <a href="{BASE}atlas/">Atlas de las anomalías</a>')
foot = 'Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin voto exterior. Vecinos: líneas límite municipales del <a href="https://centrodedescargas.cnig.es/CentroDescargas/limites-municipales-provinciales-autonomicos">IGN</a>, vía <a href="https://github.com/martgnz/es-atlas">es-atlas</a>. Cálculo: actualidad/src/resumenes/rarezas_29n.py.'
titulo = f'Matadepera, contra todos sus vecinos; {len(CERO["VOX"])} pueblos sin un voto a Vox; un barrio de {s0["mun"]} al revés que su ciudad: las rarezas del 29N'
dek = (f'El PP bajó en España y subió en {len(CONTRA["PP"])} provincias; Vox subió en todas menos Ceuta y Melilla. '
       f'{len(ISLA)} municipios grandes votan distinto de todos sus vecinos, en {len(TODO)} pueblos votó el censo entero y en siete secciones los votos del PSOE parecen pasar a Vox.')
DATOS = {**D}
datos_js = ('<script>const D=' + json.dumps(DATOS, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS
            + '["../datos-secciones-29n/mapa-secciones.js"].forEach(u=>{const s=document.createElement("script");s.src=u;s.defer=true;document.head.appendChild(s)});</script>\n')
pieza(SLUG, 'Las rarezas del 29N', titulo, dek, '3 de diciembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek)
print({k: len(v) for k, v in CERO.items()}, {k: len(v) for k, v in CERO23.items()}, {k: nm(c) for k, c in MAYOR0.items()}, CERO_PROV)
print('PP contra', [(NP[k], round(CAMB['PP'][k], 1)) for k in CONTRA['PP']]); print('PSOE contra', [(NP[k], round(CAMB['PSOE'][k], 1)) for k in CONTRA['PSOE']])
print({k: round(v, 2) for k, v in ESD.items()}, SY, TE)
print([(d['n'], d['g'], round(d['dis'], 1), d['vg']) for d in ISLA[:6]], ISLA_G)
print(SEC[:4], CE, N_IS_S, N_BASE_I)
print(len(TODO), TODO23, nm(TODO_MAX), TODO_P)
