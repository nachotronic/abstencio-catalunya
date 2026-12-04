"""El bipartidismo, provincia a provincia: PP y PSOE el 29N frente a 2023 (Nacho, 4-12-2026 8:04: «Temas para hoy? Tipo
ránkings?»; eligió los cuatro ránkings propuestos, 8:20).

PP + PSOE sobre votos válidos (candidaturas y blancos), escrutinio provisional de Interior sin voto exterior. En Navarra,
UPN-PP (una lista el 29N) frente a UPN y PP sumados en 2023. Serie 1982-2023: generales-2026/data/agregados.json (familia PP y
PSOE por provincia, con voto exterior); 29N, sin él.
Uso, desde la raíz: python3 actualidad/src/resumenes/bipartidismo_provincias_29n.py
"""
import json

import pandas as pd

import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, RAIZ, barras, figura, mapa_provincias, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = lambda v: ('+' if round(v, 1) > 0 else '−' if round(v, 1) < 0 else '') + n(abs(v), 1)
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')
SLUG = 'bipartidismo-pp-psoe-provincias-29n'
NP = R.PROV_NOMBRE
P, Q = R.PR26, R.PR23
pc = lambda D, k: 100 * D[k] / D.validos if k in D.columns else 0 * D.validos
MUNDIARIO = 'https://www.mundiario.com/politica/que-pp-psoe-mantienen-fuerza-pese-crecimiento-extremos/20261201101006455943.html'
ELPLURAL = 'https://www.elplural.com/autonomias/andalucia/sevilla-cadiz-pugnan-nueva-particular-batalla-voto-andalucista_805780102'

# ---------------------------------------------------------------- provincias
B = pd.DataFrame({'b26': pc(P, 'PP') + pc(P, 'PSOE'), 'b23': pc(Q, 'PP_NAV') + pc(Q, 'PSOE'),
                  'pp': pc(P, 'PP'), 'psoe': pc(P, 'PSOE'),
                  'psoe23': pc(Q, 'PSOE'), 'dpp': pc(P, 'PP') - pc(Q, 'PP_NAV'), 'dpsoe': pc(P, 'PSOE') - pc(Q, 'PSOE'),
                  'dvox': pc(P, 'VOX') - pc(Q, 'VOX'), 'aa': pc(P, 'AA'), 'salf': pc(P, 'SALF'),
                  'dizq': pc(P, 'FA') + pc(P, 'PODEMOS') - pc(Q, 'SUMAR')})
B['d'] = B.b26 - B.b23
B['ccaa'] = [R.PROV_CCAA[k] for k in B.index]
assert len(B) == 52
BAJA = B[B.d < 0].sort_values('d')
SUBE = B[B.d > 0].sort_values('d', ascending=False)
N_BAJA, N_SUBE = len(BAJA), len(SUBE)
assert N_BAJA + N_SUBE == 52 and N_BAJA == 34, (N_BAJA, N_SUBE)
T26, T23 = R.T26, R.T23
ES26 = 100 * (T26.PP + T26.PSOE) / T26.validos
ES23 = 100 * (T23.PP_NAV + T23.PSOE) / T23.validos
PP_ES, PSOE_ES = 100 * T26.PP / T26.validos, 100 * T26.PSOE / T26.validos
assert abs(ES26 - 61.8) < .05 and abs(ES23 - 65.0) < .05, (ES26, ES23)
CAIDA = round(ES23, 1) - round(ES26, 1)   # 3,2: la resta de las dos cifras que se leen (65,0 y 61,8)
MIN, MAX = B.b26.idxmin(), B.b26.idxmax()
assert NP[MIN] == 'Gipuzkoa' and NP[MAX] == 'Melilla'
MENOS50 = B[B.b26 < 50].sort_values('b26')
assert list(MENOS50.ccaa.unique()) and set(MENOS50.ccaa) == {'pais-vasco', 'cataluna'}, MENOS50
N_MENOS50 = len(MENOS50)
assert N_MENOS50 == 7
MAS75 = B[B.b26 >= 75]
N_MAS75 = len(MAS75)
AND = B[B.ccaa == 'andalucia']
assert (AND.d < 0).all() and len(AND) == 8
PV = B[B.ccaa == 'pais-vasco']
assert (PV.d > 0).all() and len(PV) == 3
CAT_SUBEN = B[(B.ccaa == 'cataluna') & (B.d > 0)].index.tolist()
assert sorted(NP[k] for k in CAT_SUBEN) == ['Girona', 'Lleida']
# las tres mayores caídas, andaluzas; la cuarta, Santa Cruz de Tenerife (Vox vuelve a presentarse)
assert [NP[k] for k in BAJA.index[:4]] == ['Cádiz', 'Málaga', 'Sevilla', 'Santa Cruz de Tenerife'], BAJA.index[:4]
CA, MA, SE, TF = (B.loc[k] for k in ('11', '29', '41', '38'))
assert CA.dpsoe < -7 and SE.dpsoe < -7 and MA.dpsoe < -6.5
# subidas: Melilla (PSOE), Soria (Soria ¡Ya! baja), Ceuta (Vox baja), León (UPL no se presenta)
assert [NP[k] for k in SUBE.index[:4]] == ['Melilla', 'Soria', 'Ceuta', 'León'], SUBE.index[:4]
SY23, SY26 = (100 * Q.at['42', 'SY'] / Q.at['42', 'validos'], 100 * P.at['42', 'SY'] / P.at['42', 'validos'])
UPL23 = 100 * Q.at['24', 'UPL'] / Q.at['24', 'validos']
assert 'UPL' not in P.columns and 'XAV' not in P.columns
TE23, TE26 = (100 * Q.at['44', 'TE'] / Q.at['44', 'validos'], 100 * P.at['44', 'TE'] / P.at['44', 'validos'])
ME, CE, SO, LE = (B.loc[k] for k in ('52', '51', '42', '24'))

# ---------------------------------------------------------------- serie histórica (familias PP y PSOE de agregados.json)
AG = json.load(open(RAIZ / 'generales-2026/data/agregados.json'))
ETQ = {'1982_10': '1982', '1986_06': '1986', '1989_10': '1989', '1993_06': '1993', '1996_03': '1996', '2000_03': '2000',
       '2004_03': '2004', '2008_03': '2008', '2011_11': '2011', '2015_12': '2015', '2016_06': '2016', '2019_04': 'abr. 2019',
       '2019_11': 'nov. 2019', '2023_07': '2023'}
SERIE = {}
for y, e in AG.items():
    bip = val = 0
    for r in e['PR'].values():
        val += r['bl'] + sum(x[1] for x in r['c'])
        bip += sum(x[1] for x in r['c'] if x[3] in ('PP', 'PSOE'))
    SERIE[ETQ[y]] = 100 * bip / val
SERIE['29N'] = ES26
assert max(SERIE, key=SERIE.get) == '2008' and min(SERIE, key=SERIE.get) == 'abr. 2019'
MAX_SERIE, MIN_SERIE = SERIE['2008'], SERIE['abr. 2019']
POR_DEBAJO = [e for e in SERIE if SERIE[e] < ES26]
assert POR_DEBAJO == ['2015', '2016', 'abr. 2019', 'nov. 2019'], POR_DEBAJO
# 2015, el último año con el PP y el PSOE por debajo del 61,8 %... salvo las cuatro de 2015 a 2019
ANTES2015 = [e for e in list(SERIE)[:9] if SERIE[e] < ES26]
assert ANTES2015 == []

# ---------------------------------------------------------------- mapas y gráficos
COL_S, COL_B = '#6a4c93', '#c0563a'
op = lambda d: min(.95, .22 + abs(d) / 11)
POPP = {k: R.pop_prov(k, f'<b>{NP[k]}</b><br>PP y PSOE: {p(B.at[k, "b26"])} % ({sg(B.at[k, "d"])} desde 2023)', filas=6) for k in B.index}
g_mapa = figura(f'PP y PSOE suman menos que en 2023 en {N_BAJA} provincias',
                'Cambio de la suma de PP y PSOE desde 2023, en puntos; granate, baja; morado, sube; cuanto más intenso, más cambia. '
                'Pasa el dedo o el ratón para ver los votos, el porcentaje y el cambio de cada candidatura',
                '<div data-pop="prov">' + mapa_provincias({k: (COL_S if B.at[k, 'd'] > 0 else COL_B) for k in B.index}, {}, 'Cambio de la suma de PP y PSOE por provincia',
                                                          opacidad={k: op(B.at[k, 'd']) for k in B.index}, claves=True,
                                                          rotulos={k: sg(B.at[k, 'd']) for k in B.index}) + '</div>',
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin el voto exterior. En Navarra, UPN-PP frente a UPN y PP sumados en 2023. Cálculo propio.',
                leyenda=[('Baja', COL_B), ('Sube', COL_S)],
                tabla=(['Provincia', 'PP + PSOE 29N (%)', '2023 (%)', 'Cambio (puntos)', 'PP', 'PSOE'],
                       [[NP[k], p(B.at[k, 'b26']), p(B.at[k, 'b23']), sg(B.at[k, 'd']), sg(B.at[k, 'dpp']), sg(B.at[k, 'dpsoe'])]
                        for k in B.sort_values('d').index]))
ORD = B.sort_values('b26', ascending=False)
g_rank = figura('De Melilla a Gipuzkoa: lo que suman PP y PSOE en cada provincia',
                'Porcentaje del voto válido del 29N que se llevan entre los dos; la línea marca el conjunto de España',
                barras([(NP[k], B.at[k, 'b26'], COL_S if B.at[k, 'd'] > 0 else COL_B, f'{p(B.at[k, "b26"])} %') for k in ORD.index], 100,
                       'Suma de PP y PSOE por provincia', ml=170, alto=22, linea=(ES26, f'España, {p(ES26)} %'), separar=True),
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N, sin voto exterior. Color: granate, baja desde 2023; morado, sube. Cálculo propio.',
                leyenda=[('Baja desde 2023', COL_B), ('Sube desde 2023', COL_S)])
g_serie = figura('El bipartidismo, de 1982 al 29N',
                 'Porcentaje del voto válido que suman las candidaturas del PP (y sus antecesores AP y CP, con UPN cuando fue en coalición) y del PSOE en cada elección general',
                 barras([(e, v, 'var(--fg)' if e == '29N' else 'var(--muted)', f'{p(v)} %') for e, v in SERIE.items()], 100, 'Suma de PP y PSOE desde 1982',
                        ml=90, alto=22, separar=True),
                 'Fuente: Ministerio del Interior. De 1982 a 2023, con el voto exterior; el 29N, escrutinio provisional sin él. Cálculo propio.')

# ---------------------------------------------------------------- texto
baja3 = [f'{NP[k]} ({sg(B.at[k, "d"])})' for k in BAJA.index[:3]]
cuerpo = f'''
<p data-tipo="dato">En Melilla, casi nueve de cada diez votos del 29N fueron al PP o al PSOE: el {p(ME.b26)} %. En Gipuzkoa, poco más de un tercio: el {p(B.at[MIN, 'b26'])} %. Entre esos dos extremos cabe todo el mapa del bipartidismo español, que el 29N sumó el {p(ES26)} % del voto válido, {p(CAIDA)} puntos menos que en 2023. Es la media de un país que se movió en direcciones opuestas: PP y PSOE perdieron peso en {N_BAJA} provincias y lo ganaron en {N_SUBE}.</p>
<p data-tipo="contexto">«El bipartidismo sigue demostrando una notable capacidad de resistencia», escribía en <a href="{MUNDIARIO}">Mundiario</a> María P. Martínez dos días después de las elecciones. La resistencia, mirada provincia a provincia, tiene geografía: aguanta y hasta crece en el norte y en buena parte de Castilla y León, y se resquebraja en Andalucía, en la Comunitat Valenciana y en Santa Cruz de Tenerife.</p>
{g_mapa}

<h2>Andalucía, donde más se abre la brecha</h2>
<p data-tipo="dato">Las tres mayores caídas están en Andalucía: {ord_(baja3)}. Las ocho provincias andaluzas retroceden, y en las tres primeras el golpe lo encaja sobre todo el PSOE: pierde {p(-CA.dpsoe)} puntos en Cádiz, {p(-MA.dpsoe)} en Málaga y {p(-SE.dpsoe)} en Sevilla, mientras el PP cede {p(-CA.dpp)}, {p(-MA.dpp)} y {p(-SE.dpp)}. A la vez crecen Adelante Andalucía, que saca el {p(CA.aa)} % en Cádiz, el {p(SE.aa)} % en Sevilla y el {p(MA.aa)} % en Málaga, y Vox, que sube {p(CA.dvox)}, {p(SE.dvox)} y {p(MA.dvox)} puntos.</p>
<p data-tipo="contexto">Sevilla fue «la única provincia» en la que Adelante sumó dos diputados, recordaba <a href="{ELPLURAL}">El Plural</a> el 1 de diciembre. Lo contamos con detalle en {L('adelante-andalucia-diputados-elecciones-generales-29n', 'el reportaje sobre la entrada de Adelante en el Congreso')}.</p>
<p data-tipo="dato">La cuarta caída es de otra naturaleza. En Santa Cruz de Tenerife, PP y PSOE pierden {p(-TF.d)} puntos en una elección en la que Vox, que en 2023 no presentó lista allí, vuelve a la papeleta y saca el {p(pc(P, 'VOX')['38'])} %: lo explicamos en {L('vox-vuelve-tenerife-29n', 'Vox vuelve a Tenerife')}. En la Comunitat Valenciana bajan las tres provincias, con Valencia a la cabeza ({sg(B.at['46', 'd'])}).</p>

<h2>Donde el bipartidismo sube</h2>
<p data-tipo="dato">En el otro extremo, el mayor salto es el de Melilla: {sg(ME.d)} puntos, con el PSOE pasando del {p(ME.psoe23)} % al {p(ME.psoe)} %, un vuelco que contamos {L('ceuta-melilla-participacion-mesa-a-mesa-29n', 'mesa a mesa')}. En Ceuta ({sg(CE.d)}) crecen los dos grandes mientras Vox baja {p(-CE.dvox)} puntos.</p>
<p data-tipo="dato">En Soria ({sg(SO.d)}) y en León ({sg(LE.d)}) el bipartidismo sube a la vez que retroceden los partidos provinciales. Soria ¡Ya! pasa del {p(SY23)} % al {p(SY26)} %, y la Unión del Pueblo Leonés, que en 2023 sacó el {p(UPL23)} % en León, no se presentó. En Teruel, Teruel Existe baja del {p(TE23)} % al {p(TE26)} % y PP y PSOE suben {p(B.at['44', 'd'])} puntos.</p>
<p data-tipo="dato">Las tres provincias vascas también suben: Bizkaia {sg(B.at['48', 'd'])}, Gipuzkoa {sg(B.at['20', 'd'])} y Álava {sg(B.at['01', 'd'])}. Aun así, siguen entre las siete provincias donde PP y PSOE no llegan juntos a la mitad del voto, todas vascas o catalanas. En Cataluña, Girona y Lleida suben; Barcelona y Tarragona bajan.</p>
{g_rank}

<h2>Lejos de 2008, lejos de 2019</h2>
<p data-tipo="dato">El {p(ES26)} % del 29N queda en mitad de la serie. Está muy por debajo del {p(MAX_SERIE)} % de 2008, el máximo desde 1982, y muy por encima del {p(MIN_SERIE)} % de abril de 2019, el mínimo. Solo en las cuatro elecciones entre 2015 y 2019 sumaron PP y PSOE menos que ahora.</p>
<p data-tipo="contexto">La cifra depende de cómo se cuente. Aquí el PP incluye la lista conjunta UPN-PP de Navarra, y el porcentaje se calcula sobre los votos válidos sin el voto exterior, que se suma en el escrutinio general. Mundiario, que solo cuenta las siglas del PP, da un 61,4 %. Y en la serie histórica, que incluye el voto exterior, 2023 queda en el {p(SERIE['2023'])} %.</p>
{g_serie}
<p data-tipo="contexto">Los datos de cada provincia y de cada municipio están en la <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">página de resultados</a>.</p>
'''
preguntas = [
    ('¿Cuánto suman PP y PSOE el 29N?', f'El {p(ES26)} % del voto válido, frente al {p(ES23)} % de 2023 (escrutinio provisional, sin voto exterior, con UPN-PP en Navarra).'),
    ('¿Dónde cae más el bipartidismo?', f'En Cádiz ({sg(CA.d)} puntos), Málaga ({sg(MA.d)}) y Sevilla ({sg(SE.d)}).'),
    ('¿En qué provincia suman menos PP y PSOE?', f'En Gipuzkoa, con el {p(B.at[MIN, "b26"])} %. Donde más, en Melilla: {p(ME.b26)} %.'),
]
enlaces = (f'{L("adelante-andalucia-diputados-elecciones-generales-29n", "Adelante Andalucía en el Congreso")} · {L("rarezas-elecciones-generales-29n", "Las rarezas del 29N")} · '
           f'{L("desgaste-gobernar-pp-psoe-29n", "El desgaste de gobernar")}')
foot = 'Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023 a 1982. Cálculo: actualidad/src/resumenes/bipartidismo_provincias_29n.py.'
titulo = f'PP y PSOE pierden peso en {N_BAJA} de las 52 provincias: el bipartidismo cae más en Cádiz y crece en Melilla'
dek = (f'Suman el {p(ES26)} % del voto, {p(CAIDA)} puntos menos que en 2023. Caen en las ocho provincias andaluzas y suben en las tres vascas, '
       f'en Soria y en León. En Gipuzkoa no llegan al 37 %.')
DATOS = {'POP': {'prov': POPP}}
for _c in B.columns:   # registro de cifras: cada columna por provincia
    if _c != 'ccaa':
        globals()['B_' + _c] = {NP[k]: float(B.at[k, _c]) for k in B.index}
SERIE_F = {k: float(v) for k, v in SERIE.items()}
TR_TF_VOX = float(pc(P, 'VOX')['38'])
datos_js = '<script>const D=' + json.dumps(DATOS, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + POP_JS + '</script>\n'
pieza(SLUG, 'El bipartidismo, provincia a provincia', titulo, dek, '4 de diciembre de 2026', POP_ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek)
print(B.sort_values('d').round(1)[['b26', 'b23', 'd']].head(5)); print(SERIE)
