"""Participación final del 29N: récords, subidas y bajadas, abstención, blanco y nulo y la España de los pueblos pequeños.

Reportaje del 30-11-2026 (Nacho, 29-11: «Todas. Las haces con mucha amplitud, como reportajes»). Datos del 29N: escrutinio
provisional de Interior, copia del Worker al terminar (resultados_29n.py). Participación = votantes (candidaturas, blancos y
nulos) sobre el censo de residentes en España: el voto exterior (CERA) no se cuenta hasta el escrutinio general. 2023 y la
serie histórica, con la misma base (historico_participacion()).
Uso, desde la raíz: python3 actualidad/src/resumenes/participacion_final_29n.py
"""
import json

import numpy as np
import pandas as pd

import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, barras, esc, figura, n, pares, pieza
from graficos29n import dispersion

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = lambda v: ('+' if v > 0 else '−' if v < 0 else '') + n(abs(v), 1)
SLUG = 'participacion-final-elecciones-generales-29n'
M, M23, MU = R.M26, R.M23, R.MUNI
PART = lambda df: 100 * df.votantes / df.censo

# ---------------------------------------------------------------- España y la serie
H = R.historico_participacion()
SERIE = {y: 100 * v / c for y, (c, v) in H.items()}
assert sorted(SERIE, key=SERIE.get)[:3] == ['1979_03', '2016_06', '2019_11']   # noviembre de 2019, la 3.ª más baja (repaso del 30-11)
P26, P23 = SERIE['2026_11'], SERIE['2023_07']
D_PART = P26 - P23
VOTANTES26, VOTANTES23 = R.T26.votantes, R.T23.votantes
MAS_VOT = VOTANTES26 - VOTANTES23
ORDEN = sorted(SERIE, key=lambda y: -SERIE[y])
PUESTO = ORDEN.index('2026_11') + 1
POR_ENCIMA = [y for y in ORDEN[:PUESTO - 1]]
SUBIDAS = {y: SERIE[y] - SERIE[x] for x, y in zip(sorted(SERIE)[:-1], sorted(SERIE)[1:])}
MAYOR_SUBIDA = max(SUBIDAS, key=SUBIDAS.get)
# Censo de residentes de 2023 (repaso del 30-11): el de los ficheros por mesa de Interior (pollspaindata, sin el municipio 999 del
# voto exterior), 35.141.198; a resultados_secciones_largo.csv le faltan 2.478 electores (R.T23.censo = 35.138.720).
CENSO23 = 35_141_198
assert CENSO23 - R.T23.censo == 2478, R.T23.censo
assert R.T26.PSOE > R.T26.censo - R.T26.votantes > R.T26.VOX   # «más que cualquier partido salvo el PP y el PSOE»
PREVISION = 73.1   # MEDIANA (no media) de encuestas publicada en la pieza de previsión de participación (antes de la veda)
ABST26 = R.T26.censo - VOTANTES26

# ---------------------------------------------------------------- comunidades y provincias
def tabla(g26, g23):
    t = pd.DataFrame({'p26': PART(g26), 'p23': PART(g23)})
    t['d'] = t.p26 - t.p23
    return t


PR = tabla(R.PR26, R.PR23)
PR['n'] = [R.PROV_NOMBRE[c] for c in PR.index]
CC = tabla(R.CC26, R.CC23)
CC['n'] = [R.CCAA[c][0] for c in CC.index]
PRo = PR.sort_values('d', ascending=False)
CCo = CC.sort_values('p26', ascending=False)
SUBEN_PR = int((PR.d > 0).sum())

# ---------------------------------------------------------------- municipios
X = pd.DataFrame({'n': MU.municipio.reindex(M.index), 'prov': [R.prov(c) for c in M.index], 'censo': M.censo,
                  'p26': PART(M), 'p23': PART(M23.reindex(M.index))})
X['d'] = X.p26 - X.p23
G1000 = X[X.censo >= 1000].dropna()
G20 = X[X.censo >= 20000].dropna()
TOP_MAS = G1000.sort_values('p26', ascending=False).head(10)
TOP_MENOS = G1000.sort_values('p26').head(10)
SUBE_MAS = G1000.sort_values('d', ascending=False).head(10)
BAJA = G1000[G1000.d < 0]
N_SUBE = int((X.dropna().d > 0).sum())
N_MUN = int(X.d.notna().sum())
GR_MENOS = G20.sort_values('p26').head(8)

# ---------------------------------------------------------------- tamaño de municipio (población del padrón a 1-1-2023)
TRAMOS = [(0, 1000, 'Menos de 1.000 habitantes'), (1000, 5000, 'De 1.000 a 5.000'), (5000, 20000, 'De 5.000 a 20.000'),
          (20000, 100000, 'De 20.000 a 100.000'), (100000, 10 ** 9, 'Más de 100.000')]
pob = MU.poblacion.reindex(M.index)
TAM = []
for a, b, nom in TRAMOS:
    k = pob[(pob >= a) & (pob < b)].index
    g26, g23 = M.loc[k].sum(), M23.reindex(k).dropna(how='all').sum()
    TAM.append(dict(nom=nom, nmun=len(k), p26=100 * g26.votantes / g26.censo, p23=100 * g23.votantes / g23.censo,
                    censo=g26.censo, **{f: 100 * g26[f] / g26.validos for f in ('PP', 'PSOE', 'VOX', 'FA')},
                    **{f + '23': 100 * g23[R.COMP23[f]] / g23.validos for f in ('PP', 'PSOE', 'VOX', 'FA')}))
PEQ, GRAN = TAM[0], TAM[-1]

# ---------------------------------------------------------------- blanco y nulo
BL26 = 100 * R.T26.blancos / R.T26.validos
NU26 = 100 * R.T26.nulos / R.T26.votantes
BN = R.HIST_BN.copy()
BN.loc['2026_11'] = [R.T26.blancos, R.T26.nulos, R.T26.candidaturas, R.T26.votantes]
BN['bl'] = 100 * BN.blancos / (BN.blancos + BN.candidaturas)
BN['nu'] = 100 * BN.nulos / BN.votantes
BL_RANK = int((BN.bl > BL26).sum()) + 1
NU_RANK = int((BN.nu > NU26).sum()) + 1
BL_MAX_ANT = BN.drop('2026_11').bl.idxmax()

# ---------------------------------------------------------------- participación y voto (municipios de más de 5.000 electores)
V = M[M.censo >= 5000].copy()
V23 = M23.reindex(V.index)
dpart = PART(V) - PART(V23)
dvox = 100 * V.VOX / V.validos - 100 * V23.VOX / V23.validos
dpp = 100 * V.PP / V.validos - 100 * V23.PP_NAV / V23.validos
dpsoe = 100 * V.PSOE / V.validos - 100 * V23.PSOE / V23.validos
w = V.censo


def corr(x, y, w):
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    return float(np.average((x - mx) * (y - my), weights=w) / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


R_VOX, R_PP, R_PSOE = corr(dpart, dvox, w), corr(dpart, dpp, w), corr(dpart, dpsoe, w)
# los municipios grandes en cinco grupos del mismo censo, por cuánto sube la participación
orden = dpart.sort_values().index
cum = w[orden].cumsum() / w.sum()
QUI = pd.cut(cum, [0, .2, .4, .6, .8, 1.0001], labels=[1, 2, 3, 4, 5])
QG = []
for q in [1, 2, 3, 4, 5]:
    k = QUI[QUI == q].index
    a, b = V.loc[k].sum(), V23.loc[k].sum()
    QG.append(dict(q=q, dpart=100 * a.votantes / a.censo - 100 * b.votantes / b.censo,
                   dvox=100 * a.VOX / a.validos - 100 * b.VOX / b.validos, dpp=100 * a.PP / a.validos - 100 * b.PP_NAV / b.validos,
                   dpsoe=100 * a.PSOE / a.validos - 100 * b.PSOE / b.validos))

# ---------------------------------------------------------------- gráficos
DESTACA = 'var(--acc)'
g_serie = figura(f'La participación del 29N, {p(P26)} %, es la {"más alta" if PUESTO == 1 else f"{PUESTO}.ª más alta"} de las 17 elecciones generales',
                 'Votantes sobre el censo de residentes en España en cada elección general (sin el voto exterior), en %',
                 barras([(R.ANIO[y], SERIE[y], DESTACA if y == '2026_11' else 'var(--muted)', p(SERIE[y]) + ' %') for y in sorted(SERIE)],
                        100, 'Participación en las elecciones generales desde 1977', W=440, ml=80, fmt=p),
                 'Fuente: Ministerio del Interior, resultados por municipio (1977-2000), por mesa (2004-2023) y escrutinio provisional del 29N. Sin el voto exterior en ninguna elección. Cálculo propio.',
                 tabla=(['Elección', 'Participación (%)'], [[R.ANIO[y], p(SERIE[y])] for y in sorted(SERIE)]))

g_ccaa = figura(f'La participación subió en las {len(CC)} comunidades y ciudades autónomas',
                'Participación en 2023 (barra clara) y el 29N (oscura), en %, de más a menos en 2026',
                pares([(f['n'].replace('Comunitat ', 'C. ').replace('Comunidad de ', 'C. de ').replace('Castilla-La Mancha', 'Castilla-La M.'), f['p23'], f['p26'], DESTACA)
                       for _, f in CCo.iterrows()], 100, 'Participación por comunidad en 2023 y el 29N', ['2023', '2026'], W=440, ml=120),
                'Fuente: Ministerio del Interior. Votantes sobre el censo de residentes en España. Cálculo propio.',
                tabla=(['Comunidad', '2023 (%)', '2026 (%)', 'Cambio (puntos)'], [[f['n'], p(f['p23']), p(f['p26']), sg(f['d'])] for _, f in CCo.iterrows()]))

g_prov = figura(f'Donde más subió, {PRo.iloc[0]["n"]}: {sg(PRo.iloc[0]["d"])} puntos',
                'Cambio de la participación entre 2023 y el 29N en cada provincia, en puntos',
                barras([(f['n'].split('/')[0], f['d'], DESTACA, sg(f['d'])) for _, f in PRo.iterrows()], float(PRo.d.max()) * 1.05,
                       'Cambio de la participación por provincia', W=440, ml=130, alto=19, fmt=sg),
                'Fuente: Ministerio del Interior. Cálculo propio.',
                tabla=(['Provincia', '2023 (%)', '2026 (%)', 'Cambio (puntos)'], [[f['n'], p(f['p23']), p(f['p26']), sg(f['d'])] for _, f in PRo.iterrows()]))

D = {'M29': {'dpart': {'modo': 'dpart', 'tramos': [2, 6, 10, 14], 'etiqueta': 'Cambio de la participación desde 2023, municipio a municipio'},
             'part': {'modo': 'part', 'tramos': [60, 70, 75, 80, 85, 90], 'etiqueta': 'Participación del 29N, municipio a municipio'}},
     'POP': {'qg': {}}}
LEY_DPART = [('Sube más de 14 puntos', 'color-mix(in srgb,#2f6db5 100%,var(--bg))'), ('De 6 a 10', 'color-mix(in srgb,#2f6db5 50%,var(--bg))'),
             ('Menos de 2', 'var(--grid)'), ('Baja de 6 a 10', 'color-mix(in srgb,#c0563a 50%,var(--bg))')]
g_mapa = figura(f'La participación subió en {n(N_SUBE)} de los {n(N_MUN)} municipios',
                'Cambio de la participación entre 2023 y el 29N, en puntos. Toca o pasa por encima de un municipio para ver sus datos',
                mapa29n.caja('dpart'),
                'Fuente: Ministerio del Interior, escrutinio provisional (sin voto exterior). Cálculo propio. Los municipios muy pequeños cambian mucho con pocos votantes.',
                LEY_DPART)
LEY_PART = [('Menos del 60 %', 'var(--grid)'), ('70-75 %', 'color-mix(in srgb,#3a5a9b 33%,var(--bg))'), ('80-85 %', 'color-mix(in srgb,#3a5a9b 67%,var(--bg))'),
            ('90 % o más', 'color-mix(in srgb,#3a5a9b 100%,var(--bg))')]
g_mapa2 = figura('El mapa de la participación del 29N', 'Votantes sobre censo de residentes en cada municipio, en %',
                 mapa29n.caja('part'), 'Fuente: Ministerio del Interior, escrutinio provisional (sin voto exterior). Cálculo propio.', LEY_PART)

tab_mun = lambda df: (['Municipio', 'Provincia', 'Electores', '2023 (%)', '2026 (%)', 'Cambio'],
                      [[f['n'], f['prov'], n(f['censo']), p(f['p23']), p(f['p26']), sg(f['d'])] for _, f in df.iterrows()])
g_top = figura(f'{TOP_MAS.iloc[0]["n"]}, el municipio de más de 1.000 electores que más votó: {p(TOP_MAS.iloc[0]["p26"])} %',
               'Participación del 29N en los diez municipios con más de 1.000 electores que más votaron, en %',
               barras([(f'{f["n"]} ({f["prov"]})'.replace('/', '/ '), f['p26'], 'color-mix(in srgb,#3a5a9b 85%,var(--bg))', p(f['p26']) + ' %') for _, f in TOP_MAS.iterrows()],
                      100, 'Municipios que más votaron', W=440, ml=200, fmt=p),
               'Fuente: Ministerio del Interior. Cálculo propio.', tabla=tab_mun(TOP_MAS))
g_menos = figura(f'Y el que menos, {TOP_MENOS.iloc[0]["n"]}: {p(TOP_MENOS.iloc[0]["p26"])} %',
                 'Participación del 29N en los diez municipios con más de 1.000 electores que menos votaron, en %',
                 barras([(f'{f["n"]} ({f["prov"]})', f['p26'], 'var(--muted)', p(f['p26']) + ' %') for _, f in TOP_MENOS.iterrows()],
                        100, 'Municipios que menos votaron', W=440, ml=200, fmt=p),
                 'Fuente: Ministerio del Interior. Cálculo propio.', tabla=tab_mun(TOP_MENOS))

g_tam = figura(f'Los pueblos de menos de 1.000 habitantes votaron un {p(PEQ["p26"])} %; las ciudades de más de 100.000, un {p(GRAN["p26"])} %',
               'Participación en 2023 (barra clara) y el 29N (oscura) según la población del municipio, en %',
               pares([(t['nom'].replace(' habitantes', ''), t['p23'], t['p26'], DESTACA) for t in TAM], 100,
                     'Participación por tamaño de municipio', ['2023', '2026'], W=440, ml=150),
               'Fuente: Ministerio del Interior; población del padrón municipal del INE a 1 de enero de 2023. Cálculo propio.',
               tabla=(['Municipios', 'Número', '2023 (%)', '2026 (%)', 'PP', 'PSOE', 'Vox', 'Frente Amplio'],
                      [[t['nom'], n(t['nmun']), p(t['p23']), p(t['p26']), p(t['PP']), p(t['PSOE']), p(t['VOX']), p(t['FA'])] for t in TAM]))

FILAS_TAM = []
for t in TAM:
    FILAS_TAM.append((t['nom'].replace(' habitantes', ''), [(t['PP'], 'var(--pp)', 1, 'PP'), (t['PSOE'], 'var(--psoe)', 1, 'PSOE'), (t['VOX'], 'var(--vox)', 1, 'Vox'), (t['FA'], 'var(--sumar)', 1, 'Frente Amplio')]))
from mapa_ccaa import grupos  # noqa: E402
g_tamvoto = figura('Cómo votó cada tamaño de municipio',
                   'Porcentaje del voto válido de PP, PSOE, Vox y Frente Amplio el 29N según la población del municipio',
                   grupos(FILAS_TAM, max(max(t[k] for k in ('PP', 'PSOE', 'VOX', 'FA')) for t in TAM) * 1.08, 'Voto por tamaño de municipio', W=440, ml=110, fmt=p),
                   'Fuente: Ministerio del Interior; padrón del INE a 1-1-2023. Porcentajes sobre votos válidos (candidaturas y blancos). Cálculo propio.',
                   [('PP', 'var(--pp)'), ('PSOE', 'var(--psoe)'), ('Vox', 'var(--vox)'), ('Frente Amplio', 'var(--sumar)')])

pts = []
for c in V.index:
    D['POP']['qg'][c] = (f'<b>{esc(MU.at[c, "municipio"])}</b> ({esc(R.prov(c))})<br>Participación {sg(float(dpart[c]))} puntos<br>'
                         f'Vox {sg(float(dvox[c]))} · PP {sg(float(dpp[c]))} · PSOE {sg(float(dpsoe[c]))}')
    pts.append((float(dpart[c]), float(dvox[c]), 'var(--vox)', c, float(w[c])))
g_disp = figura('Donde más subió la participación, ¿subió más Vox?',
                'Municipios de más de 5.000 electores: cambio de la participación (horizontal) y del voto a Vox (vertical) entre 2023 y el 29N, en puntos. El tamaño del punto, el censo',
                dispersion(pts, 'Cambio de participación y de voto a Vox por municipio', 'Cambio de la participación (puntos)', 'Cambio de Vox (puntos)',
                           pop='qg', W=640, H=420, fx=lambda v: sg(v), fy=lambda v: sg(v), cero_y=True, radio=9,
                           x0=float(np.floor(dpart.quantile(.002))), x1=float(np.ceil(dpart.quantile(.998))),
                           y0=float(np.floor(dvox.quantile(.002))), y1=float(np.ceil(dvox.quantile(.998)))),
                f'Fuente: Ministerio del Interior. {n(len(V))} municipios; correlación ponderada por censo: {n(R_VOX, 2)}. Cálculo propio.')

g_qg = figura('Los municipios grandes, en cinco grupos según cuánto subió la participación',
              'Municipios de más de 5.000 electores en cinco grupos con el mismo censo, de menos a más subida de la participación: cambio del voto a cada partido desde 2023, en puntos',
              grupos([(f'Grupo {q["q"]} ({sg(q["dpart"])} part.)', [(q['dpp'] - min(0, min(x['dpp'] for x in QG)), 'var(--pp)', 1, 'PP'), ]) for q in QG], 1, 'x') if False else
              '<div class="tbl"><table><thead><tr><th>Grupo de municipios</th><th class="n">Participación</th><th class="n">PP</th><th class="n">PSOE</th><th class="n">Vox</th></tr></thead><tbody>'
              + ''.join(f'<tr><td>{["El que menos sube", "Segundo", "Tercero", "Cuarto", "El que más sube"][q["q"] - 1]}</td><td class="n">{sg(q["dpart"])}</td><td class="n">{sg(q["dpp"])}</td><td class="n">{sg(q["dpsoe"])}</td><td class="n">{sg(q["dvox"])}</td></tr>' for q in QG)
              + '</tbody></table></div>',
              'Fuente: Ministerio del Interior. Cambios en puntos de porcentaje del voto válido entre 2023 y el 29N. Cálculo propio.')

g_bn = figura(f'El voto en blanco, {p(BL26)} % del voto válido{"; el más alto desde que hay datos por mesa" if BL_RANK == 1 else ""}',
              'Voto en blanco (sobre votos válidos) y nulo (sobre votantes) en las generales desde 2004, en %',
              grupos([(R.ANIO[y], [(f['bl'], 'var(--muted)', 1, 'En blanco'), (f['nu'], 'var(--fg)', .55, 'Nulo')]) for y, f in BN.iterrows()],
                     float(max(BN.bl.max(), BN.nu.max())) * 1.15, 'Voto en blanco y nulo desde 2004', W=440, ml=90, fmt=lambda v: n(v, 2)),
              'Fuente: Ministerio del Interior, resultados por mesa (2004-2023) y escrutinio provisional del 29N, sin voto exterior. Cálculo propio.',
              [('En blanco', 'var(--muted)'), ('Nulo', 'color-mix(in srgb,var(--fg) 55%,var(--bg))')],
              (['Elección', 'En blanco (%)', 'Nulo (%)', 'En blanco', 'Nulos'], [[R.ANIO[y], n(f['bl'], 2), n(f['nu'], 2), n(f['blancos']), n(f['nulos'])] for y, f in BN.iterrows()]))

# ---------------------------------------------------------------- texto
GOMEZ = 'https://www.equaltimes.org/spip.php?action=converser&redirect=19582&var_lang=es'
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')
anios_mas = ord_([R.ANIO[y] for y in POR_ENCIMA]) if POR_ENCIMA else ''
mas_alta = 'la más alta de la democracia' if PUESTO == 1 else (f'la más alta desde {R.ANIO[POR_ENCIMA[-1]] if False else ""}' if False else f'la {PUESTO}.ª más alta de las 17 generales')
cuerpo = f'''
<p data-tipo="dato">Votaron <strong>{n(VOTANTES26)}</strong> personas de las {n(R.T26.censo)} inscritas en el censo de residentes en España: el <strong>{p(P26)} %</strong>, {p(D_PART)} puntos más que en julio de 2023. Son {n(MAS_VOT)} votantes más que entonces. Es {mas_alta}{f", solo por detrás de {anios_mas}" if POR_ENCIMA else ""}, según la serie de Interior desde 1977 contada siempre sin el voto exterior, que no se suma hasta el escrutinio general.</p>
<p data-tipo="dato">Nadie lo esperaba así. La mediana de las encuestas que publicaron participación antes de la veda daba un {p(PREVISION)} %, como contamos en {L("participacion-elecciones-generales-29n-prevision", "la previsión de participación")}: la realidad la ha superado en {p(P26 - PREVISION)} puntos. Y el 29N caía en noviembre, el mes de {L("votar-en-noviembre", "una de las participaciones más bajas de la democracia")}, la de 2019 ({p(SERIE["2019_11"])} %); solo 1979 ({p(SERIE["1979_03"])} %) y 2016 ({p(SERIE["2016_06"])} %) quedaron por debajo.</p>
{g_serie}
<h2>Una subida que no se veía desde {R.ANIO[MAYOR_SUBIDA] if MAYOR_SUBIDA != "2026_11" else "nunca"}</h2>
<p data-tipo="dato">De una elección a la siguiente, la participación ha subido {"más que ahora solo una vez" if sorted(SUBIDAS.values(), reverse=True).index(SUBIDAS["2026_11"]) == 1 else "como ahora nunca" if MAYOR_SUBIDA == "2026_11" else f"más que ahora {sorted(SUBIDAS.values(), reverse=True).index(SUBIDAS['2026_11'])} veces"}: {sg(SUBIDAS["2026_11"])} puntos frente a 2023. La mayor subida de la serie es la de {R.ANIO[max(SUBIDAS, key=SUBIDAS.get)]} ({sg(max(SUBIDAS.values()))} puntos).</p>
<p data-tipo="dato">Los {n(ABST26)} electores que no votaron siguen siendo muchos: más que los votos de cualquier partido salvo el PP y el PSOE. Pero son {n(CENSO23 - VOTANTES23 - ABST26)} menos que en 2023, aunque el censo ha crecido en {n(R.T26.censo - CENSO23)} personas.</p>
<blockquote class="cita"><p>«Me siento satisfecho y orgulloso de que los ciudadanos hayan salido masivamente a votar»</p><footer>Juanma Moreno, presidente de la Junta de Andalucía, según el directo de <a href="https://www.elmira.es/articulo/nacional/elecciones-29n-2026-directo-votaciones-ultima-hora-feijoo-abascal-pedro-sanchez/20261129132439631590.html">El MIRA</a> (29-11-2026)</footer></blockquote>
<p data-tipo="contexto">Por la mañana, tras votar, Pedro Sánchez ya lo había notado: «Veo una movilización histórica y tengo buenas sensaciones», según el directo de <a href="https://es.euronews.com/2026/11/29/elecciones-generales-29n-en-directo-ultima-hora-de-las-votaciones-encuestas-y-escrutinio">Euronews</a>.</p>
<h2>Subió en todas partes, y más en la periferia</h2>
<p data-tipo="dato">La participación subió en las {SUBEN_PR} provincias. Donde más, en {ord_([f"{f['n']} ({sg(f['d'])})" for _, f in PRo.head(4).iterrows()])}; donde menos, en {ord_([f"{f['n']} ({sg(f['d'])})" for _, f in PRo.tail(3).iterrows()])}. Después de Ceuta y Melilla, entre las ocho que más suben están las tres provincias vascas, las cuatro catalanas y Huelva, que suelen votar menos que la media en las generales.{"" if set(PRo.index[2:10]) == {"01", "48", "20", "08", "17", "25", "43", "21"} else 1/0}</p>
<p data-tipo="dato">Por comunidades, la que más votó fue {CCo.iloc[0]["n"]} ({p(CCo.iloc[0]["p26"])} %) y la que menos, {CCo.iloc[-1]["n"]} ({p(CCo.iloc[-1]["p26"])} %). La Comunidad de Madrid, la que más diputados elige, pasa del {p(CC.at["madrid", "p23"])} % al {p(CC.at["madrid", "p26"])} %.</p>
{g_ccaa}
{g_prov}
{g_mapa}
<h2>Los que más votaron y los que menos</h2>
<p data-tipo="dato">Entre los municipios de más de 1.000 electores, donde unos pocos votantes no mueven tanto el porcentaje, el que más votó fue <strong>{TOP_MAS.iloc[0]["n"]}</strong> ({TOP_MAS.iloc[0]["prov"]}), con el {p(TOP_MAS.iloc[0]["p26"])} %, seguido de {TOP_MAS.iloc[1]["n"]} ({p(TOP_MAS.iloc[1]["p26"])} %) y {TOP_MAS.iloc[2]["n"]} ({p(TOP_MAS.iloc[2]["p26"])} %). En el otro extremo, {TOP_MENOS.iloc[0]["n"]} ({TOP_MENOS.iloc[0]["prov"]}) se quedó en el {p(TOP_MENOS.iloc[0]["p26"])} % y {TOP_MENOS.iloc[1]["n"]} ({TOP_MENOS.iloc[1]["prov"]}), en el {p(TOP_MENOS.iloc[1]["p26"])} %.</p>
{g_top}
{g_menos}
<p data-tipo="dato">Entre las ciudades de más de 20.000 electores, las que menos votaron fueron {ord_([f"{f['n']} ({p(f['p26'])} %)" for _, f in GR_MENOS.head(5).iterrows()])}. La participación bajó en {n(len(BAJA))} de los {n(len(G1000))} municipios de más de 1.000 electores.</p>
<p data-tipo="contexto">Que se vote menos en los barrios y municipios con menos renta es uno de los patrones más estables de la geografía electoral española, como contamos en {L("barrios-donde-vota-menos-de-la-mitad", "los barrios donde vota menos de la mitad")}. «La participación es contagiosa», resumía el politólogo Braulio Gómez, de la Universidad de Deusto, en <a href="{GOMEZ}">una entrevista con Equal Times</a>. Y el círculo se alimenta solo, según Joan Font, del CSIC, en el mismo reportaje: «Como no van a votar, los políticos tienen menos incentivos para escucharles, así el círculo se va retroalimentando». El cruce de la participación del 29N con la renta de cada barrio está en las piezas por secciones censales.</p>
<blockquote class="cita"><p>«La participación es contagiosa.»</p><footer>Braulio Gómez, Universidad de Deusto, en <a href="{GOMEZ}">Equal Times</a> (2019)</footer></blockquote>
{g_mapa2}
<h2>La España de los pueblos pequeños vota más</h2>
<p data-tipo="dato">Los {n(PEQ["nmun"])} municipios de menos de 1.000 habitantes votaron un {p(PEQ["p26"])} % ({sg(PEQ["p26"] - PEQ["p23"])} puntos desde 2023), y las ciudades de más de 100.000, un {p(GRAN["p26"])} % ({sg(GRAN["p26"] - GRAN["p23"])}). La subida ha sido mayor en las ciudades, que partían de más abajo.</p>
<p data-tipo="dato">El voto también cambia con el tamaño. En los pueblos de menos de 1.000 habitantes, el PP sacó el {p(PEQ["PP"])} % y el PSOE el {p(PEQ["PSOE"])} %; en las ciudades de más de 100.000, el {p(GRAN["PP"])} % y el {p(GRAN["PSOE"])} %. Vox sacó el {p(PEQ["VOX"])} % en los pueblos más pequeños y el {p(GRAN["VOX"])} % en las ciudades grandes, y el Frente Amplio, el {p(PEQ["FA"])} % y el {p(GRAN["FA"])} %.</p>
{g_tam}
{g_tamvoto}
<h2>¿A quién benefició la subida?</h2>
<p data-tipo="patron">En los {n(len(V))} municipios de más de 5.000 electores, la relación entre cuánto subió la participación y cuánto cambió cada partido es {"débil" if max(abs(R_VOX), abs(R_PP), abs(R_PSOE)) < .3 else "moderada" if max(abs(R_VOX), abs(R_PP), abs(R_PSOE)) < .5 else "clara"}: la correlación, ponderada por censo, es de {n(R_VOX, 2)} con Vox, {n(R_PP, 2)} con el PP y {n(R_PSOE, 2)} con el PSOE. En el grupo de municipios donde la participación subió menos ({sg(QG[0]["dpart"])} puntos), Vox cambió {sg(QG[0]["dvox"])} puntos; en el que más subió ({sg(QG[-1]["dpart"])}), {sg(QG[-1]["dvox"])}.</p>
<p data-tipo="contexto">Es una relación entre territorios, no entre personas: que Vox crezca más donde se vota más no significa que los nuevos votantes hayan votado a Vox. Para eso hacen falta encuestas postelectorales como la del CIS, que llegará en unas semanas. En {L("a-quien-beneficia-abstencion-29n", "la pieza sobre a quién beneficia la abstención")} explicamos por qué esta pregunta es más difícil de lo que parece.</p>
{g_disp}
{g_qg}
<h2>Más votos en blanco y más nulos</h2>
<p data-tipo="dato">El voto en blanco fue el {p(BL26)} % del voto válido ({n(R.T26.blancos)} papeletas) y el nulo, el {p(NU26)} % de los votantes ({n(R.T26.nulos)}). En 2023 fueron el {p(BN.at["2023_07", "bl"])} % y el {p(BN.at["2023_07", "nu"])} %. Entre las nueve generales desde 2004, el blanco del 29N es el {BL_RANK}.º más alto y el nulo, el {NU_RANK}.º{"" if BL_RANK == 1 else f"; el blanco más alto fue el de {R.ANIO[BL_MAX_ANT]} ({p(BN.at[BL_MAX_ANT, 'bl'])} %)"}. Qué cuenta como voto válido, en blanco o nulo lo explicamos en {L("voto-blanco-nulo-elecciones-generales-29n", "la guía del voto en blanco y nulo")}.</p>
{g_bn}
<h2>Qué falta por contar</h2>
<p data-tipo="contexto">Estas cifras son del escrutinio provisional de la noche, que no incluye el voto de los españoles que viven en el extranjero (CERA). Ese voto se cuenta en el escrutinio general, como explicamos en {L("voto-exterior-cera-loreg-29n", "la pieza del voto exterior")}, y en 2023 votó menos del 10 % de ese censo, así que apenas mueve la participación total. Todos los municipios, con su participación y sus votos, están en la <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">página de resultados</a>.</p>
'''

preguntas = [
    ('¿Cuál fue la participación en las elecciones generales del 29N?',
     f'El {p(P26)} % del censo de residentes en España: {n(VOTANTES26)} votantes. Son {p(D_PART)} puntos más que en 2023 ({p(P23)} %). Sin contar el voto exterior, que se suma en el escrutinio general.'),
    ('¿Es la participación más alta de la historia?',
     'Sí, es la más alta de las 17 elecciones generales desde 1977.' if PUESTO == 1 else f'No: es la {PUESTO}.ª más alta de las 17 generales desde 1977, por detrás de {anios_mas}.'),
    ('¿Dónde se votó más el 29N?',
     f'Por comunidades, en {CCo.iloc[0]["n"]} ({p(CCo.iloc[0]["p26"])} %). Entre los municipios de más de 1.000 electores, en {TOP_MAS.iloc[0]["n"]} ({TOP_MAS.iloc[0]["prov"]}), con el {p(TOP_MAS.iloc[0]["p26"])} %.'),
    ('¿Cuánto voto en blanco hubo el 29N?',
     f'{n(R.T26.blancos)} papeletas, el {p(BL26)} % del voto válido. En 2023 fue el {p(BN.at["2023_07", "bl"])} %.'),
]
enlaces = (f'<a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026</a> · '
           f'{L("participacion-elecciones-generales-2026", "Participación a las 14.00 y a las 18.00")} · {L("votar-en-noviembre", "Votar en noviembre")}')
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N (sin voto exterior) y resultados de las generales de 1977 a 2023; INE, padrón municipal '
        'a 1-1-2023. Cálculo: actualidad/src/resumenes/participacion_final_29n.py.')
DATOS = {'SERIE': SERIE, 'TAM': TAM, 'QG': QG, 'BN': {y: [float(f.bl), float(f.nu)] for y, f in BN.iterrows()},
         'PR': {c: [float(f.p23), float(f.p26)] for c, f in PR.iterrows()}, 'CC': {c: [float(f.p23), float(f.p26)] for c, f in CC.iterrows()},
         'TOT': [float(R.T26.censo), float(VOTANTES26), float(R.T23.censo), float(VOTANTES23), float(R.T26.blancos), float(R.T26.nulos)],
         'R': [R_VOX, R_PP, R_PSOE], **D}
datos_js = ('<script>const D=' + json.dumps(DATOS, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS + '</script>\n')
titulo = (f'La participación del 29N, {p(P26)} %, la más alta de la democracia: {n(MAS_VOT / 1e6, 1)} millones de votantes más que en 2023' if PUESTO == 1 else
          f'La participación del 29N sube {p(D_PART)} puntos, hasta el {p(P26)} %: la más alta desde {R.ANIO[POR_ENCIMA[0]] if len(POR_ENCIMA) == 1 else R.ANIO[max(POR_ENCIMA)]}')
dek = (f'Votó el {p(P26)} % del censo de residentes, {p(P26 - PREVISION)} puntos más de lo que preveían las encuestas. Subió en las 52 provincias, más en Ceuta, Melilla, '
       f'el País Vasco y Cataluña. En {TOP_MAS.iloc[0]["n"]} votó el {p(TOP_MAS.iloc[0]["p26"])} %.') if SUBEN_PR == 52 else \
      f'Votó el {p(P26)} % del censo de residentes, {p(P26 - PREVISION)} puntos más de lo que preveían las encuestas.'
pieza(SLUG, 'Participación final del 29N', titulo, dek, '30 de noviembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek)
print('puesto', PUESTO, 'subidas', sorted(SUBIDAS.items(), key=lambda x: -x[1])[:4], 'R', R_VOX, R_PP, R_PSOE, 'BL', BL_RANK, NU_RANK)
