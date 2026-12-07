"""Dónde cae el PSOE: las 52 capitales de provincia ordenadas por el cambio de su voto desde 2023 (Nacho, 4-12-2026 8:04:
«Temas para hoy? Tipo ránkings?»; eligió los cuatro ránkings propuestos, 8:20).

PSOE sobre votos válidos (candidaturas y blancos), escrutinio provisional de Interior sin voto exterior. «Izquierda del PSOE»
el 29N: Frente Amplio, Podemos y Adelante Andalucía; en 2023, Sumar (que incluía a Podemos).
Uso, desde la raíz: python3 actualidad/src/resumenes/psoe_capitales_29n.py
"""
import json

import pandas as pd

import mapa29n
import resultados_29n as R
from comun import BASE, barras, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = lambda v: ('+' if round(v, 1) > 0 else '−' if round(v, 1) < 0 else '') + n(abs(v), 1)
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')
SLUG = 'psoe-capitales-ranking-29n'
M, M23 = R.M26, R.M23
C = list(R.CAPITALES)
NOMBRE = {c: R.MUNI.at[c, 'municipio'] for c in C}
CORTO = {**NOMBRE, '20069': 'San Sebastián', '01059': 'Vitoria', '31201': 'Pamplona', '03014': 'Alicante', '46250': 'Valencia',
         '12040': 'Castellón', '35016': 'Las Palmas', '38038': 'Santa Cruz de Tenerife'}
q = lambda D, k: 100 * D.loc[C, k] / D.loc[C, 'validos'] if k in D.columns else 0
ELPLURAL = 'https://www.elplural.com/autonomias/andalucia/sevilla-cadiz-pugnan-nueva-particular-batalla-voto-andalucista_805780102'
OKDIARIO = 'https://okdiario.com/espana/pp-supera-pnv-san-sebastian-vuelve-ser-tercer-partido-mas-votado-bildu-psoe-21307114'

K = pd.DataFrame({'ps': q(M, 'PSOE'), 'ps23': q(M23, 'PSOE'), 'aa': q(M, 'AA'),
                  'izq': q(M, 'FA') + q(M, 'PODEMOS') + q(M, 'AA'), 'izq23': q(M23, 'SUMAR'), 'pp': q(M, 'PP')})
K['d'] = K.ps - K.ps23
K = K.sort_values('d')
ORD = list(K.index)
BAJA, SUBE = K[K.d < 0], K[K.d > 0]
N_BAJA, N_SUBE = len(BAJA), len(SUBE)
assert (N_BAJA, N_SUBE) == (32, 20), (N_BAJA, N_SUBE)
assert [CORTO[c] for c in ORD[:3]] == ['Málaga', 'Cádiz', 'Sevilla'], [CORTO[c] for c in ORD[:6]]
MA, CA, SE = (K.loc[c] for c in ORD[:3])
SIG4 = ORD[3:7]
assert [CORTO[c] for c in SIG4] == ['Lleida', 'Las Palmas', 'Valencia', 'Barcelona'], [CORTO[c] for c in SIG4]
AND = [c for c in C if c[:2] in R.CCAA['andalucia'][2]]
assert len(AND) == 8 and all(K.at[c, 'd'] < 0 for c in AND)
TOPSUBE = ORD[::-1][:4]
assert [CORTO[c] for c in TOPSUBE] == ['Melilla', 'Pamplona', 'Teruel', 'Ceuta'], [CORTO[c] for c in TOPSUBE]
ML, PA, TE, CE = (K.loc[c] for c in TOPSUBE)
T, T3 = R.T26, R.T23
ES_D = 100 * T.PSOE / T.validos - 100 * T3.PSOE / T3.validos
assert abs(ES_D + 2.8) < .05
# ganadores
G26, G23, _, _ = R.ganadores(M, M23)
GAN = {c: G26[c] for c in C}
GAN23 = {c: G23[c] for c in C}
PSOE_GANA = [c for c in C if GAN[c] == 'PSOE']
PSOE_GANA23 = [c for c in C if GAN23[c] == 'PSOE']
assert (len(PSOE_GANA), len(PSOE_GANA23)) == (8, 10)
PIERDE = {CORTO[c]: GAN[c] for c in PSOE_GANA23 if GAN[c] != 'PSOE'}
GANA = {CORTO[c]: GAN23[c] for c in PSOE_GANA if GAN23[c] != 'PSOE'}
N_PIERDE = len(PIERDE)
assert PIERDE == {'Cádiz': 'PP', 'Soria': 'PP', 'Las Palmas': 'PP', 'San Sebastián': 'BILDU'}, PIERDE
assert GANA == {'Melilla': 'PP', 'Santa Cruz de Tenerife': 'PP'}, GANA
N_PP_GANA = sum(1 for c in C if GAN[c] == 'PP')
assert N_PP_GANA == 43
BILDU_SS = 100 * M.at['20069', 'BILDU'] / M.at['20069', 'validos']
PS_SS = K.at['20069', 'ps']
# Cádiz: la izquierda suma más que en 2023; en Sevilla y Málaga, menos
IZT = lambda c: (K.at[c, 'ps'] + K.at[c, 'izq'], K.at[c, 'ps23'] + K.at[c, 'izq23'])
CA_IZ, SE_IZ, MA_IZ = IZT('11012'), IZT('41091'), IZT('29067')
assert CA_IZ[0] > CA_IZ[1] and SE_IZ[0] < SE_IZ[1] and MA_IZ[0] < MA_IZ[1]
AA_PROV_CA = 100 * R.PR26.at['11', 'AA'] / R.PR26.at['11', 'validos']
assert abs(AA_PROV_CA - 15.50) < .01   # El Plural: 15,50 %
PA_BILDU, PA_BILDU23 = 100 * M.at['31201', 'BILDU'] / M.at['31201', 'validos'], 100 * M23.at['31201', 'BILDU'] / M23.at['31201', 'validos']

# ---------------------------------------------------------------- mapas y gráficos
RO, GR = '#e30613', '#6b6b6b'
tono = lambda d: f'color-mix(in srgb,{RO if d > 0 else GR} {round(min(95, 20 + abs(d) * 9))}%,var(--bg))'
EXTRA = {c: f'PSOE: {p(K.at[c, "ps"])} % ({sg(K.at[c, "d"])} desde 2023)' for c in C}
D = {'M29': {'cap': {'modo': 'lista', 'cods': C, 'colores': {c: tono(K.at[c, 'd']) for c in C}, 'marca': C, 'extra': EXTRA,
                     'etiqueta': 'Cambio del voto al PSOE en las capitales de provincia'}}}
g_mapa = figura(f'El PSOE baja en {N_BAJA} de las 52 capitales',
                'Cambio del porcentaje del PSOE desde 2023 en cada capital; rojo, sube; gris, baja; cuanto más intenso, más cambia. '
                'Pasa el dedo o el ratón por cada capital para ver los votos, el porcentaje y el cambio de cada candidatura',
                mapa29n.caja('cap'),
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin el voto exterior. Cálculo propio.',
                leyenda=[('Sube', RO), ('Baja', GR)],
                tabla=(['Capital', 'PSOE 29N (%)', 'PSOE 2023 (%)', 'Cambio (puntos)', 'Más votado 29N'],
                       [[CORTO[c], p(K.at[c, 'ps']), p(K.at[c, 'ps23']), sg(K.at[c, 'd']), R.nom(GAN[c])] for c in ORD]))
g_rank = figura('De Málaga a Melilla',
                'Cambio del voto al PSOE desde 2023 en cada capital de provincia, en puntos, de la mayor caída a la mayor subida',
                barras([(CORTO[c], abs(K.at[c, 'd']), RO if K.at[c, 'd'] > 0 else GR, sg(K.at[c, 'd'])) for c in ORD[:-1]], 10,
                       'Cambio del PSOE en las capitales', ml=175, alto=22, separar=True),
                f'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin voto exterior. Largo de la barra: puntos ganados (rojo) o perdidos (gris). En España, {sg(ES_D)}. Sin Melilla ({sg(ML.d)}), que se saldría del gráfico. Cálculo propio.',
                leyenda=[('Sube', RO), ('Baja', GR)])
FIL = [('Cádiz', '11012'), ('Sevilla', '41091'), ('Málaga', '29067')]
g_and = figura('Lo que gana Adelante en las tres capitales donde más cae el PSOE',
               'Porcentaje del voto válido del 29N: PSOE, Adelante Andalucía y el resto de la izquierda (Frente Amplio y Podemos)',
               barras(sum([[(f'{t}, PSOE', K.at[c, 'ps'], RO, f'{p(K.at[c, "ps"])} % ({sg(K.at[c, "d"])})'),
                            (f'{t}, Adelante', K.at[c, 'aa'], R.col('AA'), f'{p(K.at[c, "aa"])} %'),
                            (f'{t}, FA y Podemos', K.at[c, 'izq'] - K.at[c, 'aa'], R.col('FA'), f'{p(K.at[c, "izq"] - K.at[c, "aa"])} %')] for t, c in FIL], []),
                      40, 'PSOE y Adelante en Cádiz, Sevilla y Málaga', ml=190, alto=22, separar=True),
               'Fuente: Ministerio del Interior, escrutinio provisional del 29N, sin voto exterior. Entre paréntesis, el cambio del PSOE desde 2023. Cálculo propio.')

# ---------------------------------------------------------------- texto
cuerpo = f'''
<p data-tipo="dato">En Málaga, el PSOE sacó el 29N el {p(MA.ps)} % del voto; en 2023 había tenido el {p(MA.ps23)} %. Son {p(-MA.d)} puntos menos, la mayor caída entre las 52 capitales de provincia. Le siguen Cádiz ({sg(CA.d)}) y Sevilla ({sg(SE.d)}). Tres capitales andaluzas encabezan una lista en la que el PSOE retrocede en {N_BAJA} capitales y avanza en {N_SUBE}. En el conjunto de España, pierde {p(-ES_D)} puntos.</p>
{g_mapa}

<h2>Las ocho andaluzas, a la baja</h2>
<p data-tipo="dato">El PSOE pierde voto en las ocho capitales andaluzas. En las tres donde más cae, el dato que más se mueve a su lado es el de Adelante Andalucía, que el 29N saca el {p(CA.aa)} % en Cádiz, el {p(SE.aa)} % en Sevilla y el {p(MA.aa)} % en Málaga. En la provincia de Cádiz, Adelante cosechó «117.288 votos, un 15,50% del total», según <a href="{ELPLURAL}">El Plural</a>.</p>
<p data-tipo="dato">Las tres capitales no cuentan la misma historia. En Cádiz, PSOE e izquierda a su izquierda suman más que en 2023 ({p(CA_IZ[0])} % frente a {p(CA_IZ[1])} %): el voto se reparte de otra manera dentro del mismo espacio. En Sevilla ({p(SE_IZ[0])} % frente a {p(SE_IZ[1])} %) y en Málaga ({p(MA_IZ[0])} % frente a {p(MA_IZ[1])} %), el conjunto encoge. Lo contamos con más detalle en {L('adelante-andalucia-psoe-29n', 'el reportaje sobre Adelante y el PSOE')}.</p>
{g_and}

<h2>Cuatro capitales perdidas, dos ganadas</h2>
<p data-tipo="dato">El PSOE fue el partido más votado en {len(PSOE_GANA)} capitales, dos menos que en 2023. Pierde Cádiz, Soria y Las Palmas de Gran Canaria, que pasan al PP, y San Sebastián, donde gana EH Bildu con el {p(BILDU_SS)} %, frente al {p(PS_SS)} % de los socialistas; el dato lo recogió también <a href="{OKDIARIO}">OKDiario</a>. A cambio, gana Melilla y Santa Cruz de Tenerife. El PP es el más votado en {N_PP_GANA}.</p>
<p data-tipo="dato">Tras Málaga, Cádiz y Sevilla, las mayores caídas del PSOE están en {ord_([f'{CORTO[c]} ({sg(K.at[c, "d"])})' for c in SIG4])}.</p>
{g_rank}

<h2>Donde sube</h2>
<p data-tipo="dato">La mayor subida es la de Melilla: del {p(ML.ps23)} % al {p(ML.ps)} %, un vuelco que contamos {L('ceuta-melilla-participacion-mesa-a-mesa-29n', 'mesa a mesa')}. Después vienen Pamplona ({sg(PA.d)}), Teruel ({sg(TE.d)}) y Ceuta ({sg(CE.d)}). En Pamplona sube también EH Bildu, del {p(PA_BILDU23)} % al {p(PA_BILDU)} %, mientras la lista a la izquierda del PSOE baja del {p(K.at['31201', 'izq23'])} % de Sumar al {p(K.at['31201', 'izq'])} % del Frente Amplio y Podemos.</p>
<p data-tipo="contexto">Son datos agregados por municipio: dicen cuánto cambia cada partido, no quién se va de uno a otro. Dónde vota más a PP y Vox cada capital lo contamos en {L('capitales-pp-vox-ranking-29n', 'el ránking de las 52 capitales')}, y el resultado de cada una, barrio a barrio, está en la <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">página de resultados</a>.</p>
'''
preguntas = [
    ('¿En qué capital cae más el PSOE el 29N?', f'En Málaga, {p(-MA.d)} puntos: del {p(MA.ps23)} % al {p(MA.ps)} %. Le siguen Cádiz y Sevilla.'),
    ('¿En cuántas capitales gana el PSOE?', f'En {len(PSOE_GANA)}, dos menos que en 2023: pierde Cádiz, Soria, Las Palmas y San Sebastián y gana Melilla y Santa Cruz de Tenerife.'),
    ('¿Dónde sube el PSOE?', f'En {N_SUBE} capitales; más que en ninguna, en Melilla ({sg(ML.d)} puntos), Pamplona y Teruel.'),
]
enlaces = (f'{L("capitales-pp-vox-ranking-29n", "PP y Vox en las 52 capitales")} · {L("adelante-andalucia-psoe-29n", "Adelante y el PSOE")} · '
           f'{L("bipartidismo-pp-psoe-provincias-29n", "El bipartidismo, provincia a provincia")}')
foot = 'Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin voto exterior. Cálculo: actualidad/src/resumenes/psoe_capitales_29n.py.'
titulo = 'El PSOE cae más en las capitales andaluzas: Málaga, Cádiz y Sevilla encabezan su retroceso'
dek = (f'Pierde {p(-MA.d)} puntos en Málaga, {p(-CA.d)} en Cádiz y {p(-SE.d)} en Sevilla, donde Adelante Andalucía pasa del 13 %. '
       f'Baja en {N_BAJA} de las 52 capitales y gana en ocho, dos menos que en 2023.')
assert min(MA.aa, CA.aa, SE.aa) > 13
for _c in K.columns:   # registro de cifras: cada columna por capital
    globals()['K_' + _c] = {CORTO[c]: float(K.at[c, _c]) for c in K.index}
K_izqsin = {CORTO[c]: float(K.at[c, 'izq'] - K.at[c, 'aa']) for c in K.index}
IZ_TOT = {'Cádiz': CA_IZ, 'Sevilla': SE_IZ, 'Málaga': MA_IZ}
IZ26 = {k: float(v[0]) for k, v in IZ_TOT.items()}
IZ23 = {k: float(v[1]) for k, v in IZ_TOT.items()}
datos_js = '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + '</script>\n'
pieza(SLUG, 'Dónde cae el PSOE', titulo, dek, '4 de diciembre de 2026', mapa29n.ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek)
print(K.round(1).to_string())
