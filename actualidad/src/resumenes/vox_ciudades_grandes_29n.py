"""Vox en las 106 ciudades de más de 50.000 electores: cuánto sube en cada una desde 2023 (Nacho, 4-12-2026 8:04: «Temas
para hoy? Tipo ránkings?»; eligió los cuatro ránkings propuestos, 8:20).

Vox sobre votos válidos (candidaturas y blancos), escrutinio provisional de Interior sin voto exterior. Fuera Santa Cruz de
Tenerife y San Cristóbal de La Laguna: Vox no presentó lista en la provincia en 2023. Daniel V. Guisado publicó el 3-12 el puesto
de Madrid y las tres mayores subidas con el mismo criterio; las cifras coinciden.
Uso, desde la raíz: python3 actualidad/src/resumenes/vox_ciudades_grandes_29n.py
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
SLUG = 'vox-sube-ciudades-grandes-29n'
M, M23 = R.M26, R.M23
GUISADO = 'https://danielvguisado.substack.com/p/se-esta-volviendo-obrero-el-voto'
COPE = 'https://www.cope.es/emisoras/la-rioja/la-rioja-provincia/logrono/noticias/pp-gana-elecciones-rioja-psoe-recorta-distancias-vox-duplica-votos-queda-fuera-congreso-20261130_3484632.html'

OK = [c for c in M.index if c[:2] != '38' and c in M23.index and M.at[c, 'validos'] > 0 and M23.at[c, 'validos'] > 0]
TF_GRANDES = [c for c in M.index if c[:2] == '38' and M.at[c, 'censo'] > 50000]
assert len(TF_GRANDES) == 2
GR = [c for c in OK if M.at[c, 'censo'] > 50000]
assert len(GR) == 106
NOM = {c: R.MUNI.at[c, 'municipio'] for c in GR}
CORTO = {**NOM, '20069': 'San Sebastián', '01059': 'Vitoria', '31201': 'Pamplona', '03014': 'Alicante', '46250': 'Valencia',
         '03065': 'Elche', '46220': 'Sagunto', '35016': 'Las Palmas de Gran Canaria', '12040': 'Castellón'}
K = pd.DataFrame({'v': 100 * M.loc[GR, 'VOX'] / M.loc[GR, 'validos'], 'v23': 100 * M23.loc[GR, 'VOX'] / M23.loc[GR, 'validos'],
                  'censo': M.loc[GR, 'censo']})
K['d'] = K.v - K.v23
K['ccaa'] = [R.PROV_CCAA[c[:2]] for c in K.index]
K = K.sort_values('d', ascending=False)
K['rk'] = range(1, 107)
ORD = list(K.index)
TOP = ORD[:10]
assert [CORTO[c] for c in TOP[:3]] == ['Logroño', 'La Línea de la Concepción', 'Algeciras']
LO, LL, AL = (K.loc[c] for c in TOP[:3])
assert round(LO.d, 1) == 7.7 and round(LL.d, 1) == 6.6 and round(AL.d, 1) == 6.3   # Guisado: 7,7, 6,6 y 6,3
MD = K.loc['28079']
assert MD.rk == 91 and round(MD.v23, 1) == 12.4 and round(MD.v, 1) == 13.7   # Guisado: 91.º, del 12,4 % al 13,7 %
SUBE = K[K.d > 0]
N_SUBE = len(SUBE)
BAJA = K[K.d < 0]
assert N_SUBE == 103 and sorted(CORTO[c] for c in BAJA.index) == ['Ceuta', 'Getxo', 'Melilla']
CE, ME, GX = K.loc['51001'], K.loc['52001'], K.loc['48044']
AND20 = int((K.ccaa.iloc[:20] == 'andalucia').sum())
N_AND = int((K.ccaa == 'andalucia').sum())
assert AND20 == 10, AND20
COLA = ORD[-10:-3][::-1]   # las que menos suben, sin las tres que bajan
CAMPO = [c for c in ORD if CORTO[c] in ('Algeciras', 'La Línea de la Concepción', 'Mijas', 'Vélez-Málaga', 'Marbella')]
ALTO = K.sort_values('v', ascending=False)
MAXV = ALTO.index[0]
assert CORTO[MAXV] == 'Algeciras', CORTO[MAXV]
ROQ = K.loc['04079']
BAJO = ALTO.index[-1]
# por tamaño del municipio
S = lambda idx: 100 * M.loc[idx, 'VOX'].sum() / M.loc[idx, 'validos'].sum() - 100 * M23.loc[idx, 'VOX'].sum() / M23.loc[idx, 'validos'].sum()
TRAMOS = [('Menos de 1.000 electores', 0, 1000), ('De 1.000 a 5.000', 1000, 5000), ('De 5.000 a 20.000', 5000, 20000),
          ('De 20.000 a 50.000', 20000, 50000), ('Más de 50.000', 50000, 10 ** 9)]
TR = {}
for t, a, b in TRAMOS:
    i = [c for c in OK if a < M.at[c, 'censo'] <= b]
    TR[t] = (S(i), len(i), 100 * M.loc[i, 'validos'].sum() / M.loc[OK, 'validos'].sum())
D_GR = TR['Más de 50.000'][0]
D_TODO = S(OK)
assert D_GR < min(v[0] for k, v in TR.items() if k != 'Más de 50.000')
PESO_GR = TR['Más de 50.000'][2]
T, T3 = R.T26, R.T23
ES_D = 100 * T.VOX / T.validos - 100 * T3.VOX / T3.validos
assert round(ES_D, 1) == 3.7
AST = [c for c in ORD if K.at[c, 'ccaa'] == 'asturias']
assert [CORTO[c] for c in AST] == ['Oviedo', 'Avilés', 'Gijón'] and all(K.at[c, 'rk'] <= 16 for c in AST)

# ---------------------------------------------------------------- mapas y gráficos
VE = R.col('VOX')
tono = lambda d: f'color-mix(in srgb,{VE} {round(min(95, 15 + d * 11))}%,var(--bg))' if d > 0 else '#c0563a'
EXTRA = {c: f'Vox: {p(K.at[c, "v"])} % ({sg(K.at[c, "d"])} desde 2023) · puesto {K.at[c, "rk"]} de 106' for c in GR}
D = {'M29': {'gr': {'modo': 'lista', 'cods': GR, 'colores': {c: tono(K.at[c, 'd']) for c in GR}, 'marca': GR, 'extra': EXTRA,
                    'etiqueta': 'Cambio del voto a Vox en los municipios de más de 50.000 electores'}}}
g_mapa = figura(f'Vox sube en {N_SUBE} de las 106 ciudades grandes',
                'Cambio del porcentaje de Vox desde 2023 en los municipios de más de 50.000 electores; más intenso, más sube; teja, baja. '
                'Pasa el dedo o el ratón por cada ciudad para ver los votos, el porcentaje y el cambio de cada candidatura',
                mapa29n.caja('gr'),
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin el voto exterior. Sin Santa Cruz de Tenerife ni La Laguna, donde Vox no se presentó en 2023. Cálculo propio.',
                leyenda=[('Sube poco', tono(1)), ('Sube mucho', tono(7)), ('Baja', '#c0563a')],
                tabla=(['Puesto', 'Municipio', 'Provincia', 'Vox 29N (%)', 'Vox 2023 (%)', 'Cambio (puntos)'],
                       [[str(K.at[c, 'rk']), CORTO[c], R.prov(c), p(K.at[c, 'v']), p(K.at[c, 'v23']), sg(K.at[c, 'd'])] for c in ORD]))
SEL = ORD[:15] + ['28079'] + ORD[-6:]
g_rank = figura('Las que más suben, Madrid y las que menos',
                'Cambio del porcentaje de Vox desde 2023, en puntos: las 15 ciudades grandes donde más sube, Madrid y las seis del final de la lista',
                barras([(f'{K.at[c, "rk"]}. {CORTO[c]}', abs(K.at[c, 'd']), tono(K.at[c, 'd']) if c != '28079' else 'var(--fg)', sg(K.at[c, 'd'])) for c in SEL], 9,
                       'Cambio de Vox en las ciudades grandes', ml=215, alto=22, separar=True),
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin voto exterior. Largo de la barra: puntos ganados (verde) o perdidos (teja). Cálculo propio.')
g_tramos = figura('Cuanto más grande el municipio, menos sube Vox',
                  'Cambio del voto a Vox desde 2023 según el número de electores del municipio, en puntos (suma de votos de cada grupo)',
                  barras([(t, v[0], VE, f'{sg(v[0])} ({n(v[1])} municipios)') for t, v in TR.items()], 6, 'Cambio de Vox por tamaño del municipio',
                         ml=190, alto=28, separar=True),
                  'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin voto exterior. Sin la provincia de Santa Cruz de Tenerife. Cálculo propio.')

# ---------------------------------------------------------------- texto
top4_10 = [f'{CORTO[c]} ({sg(K.at[c, "d"])})' for c in TOP[3:10]]
cuerpo = f'''
<p data-tipo="dato">De las 106 ciudades españolas con más de 50.000 electores, Logroño es donde más creció Vox el 29N: pasó del {p(LO.v23)} % al {p(LO.v)} % del voto válido, {p(LO.d)} puntos más. Madrid, la mayor de todas, ocupa el puesto 91: Vox subió allí {p(MD.d)} puntos, del {p(MD.v23)} % al {p(MD.v)} %.</p>
<blockquote class="cita"><p>«Entre los 106 municipios con más de 50.000 electores, Madrid es el 91.º por crecimiento de Vox»</p><footer>Daniel V. Guisado, politólogo, en <a href="{GUISADO}">¿Se está volviendo obrero el voto a Vox?</a> (3-12-2026)</footer></blockquote>
<p data-tipo="contexto">El cálculo lo adelantó el politólogo Daniel V. Guisado, que dio también las tres primeras: Logroño, La Línea de la Concepción y Algeciras. Las cifras coinciden con las nuestras. Aquí está la lista completa, con el mapa de las 106.</p>
{g_mapa}

<h2>Logroño y el Campo de Gibraltar</h2>
<p data-tipo="dato">Logroño encabeza la lista por un punto largo. En La Rioja, Vox «prácticamente duplica sus votos», contaba <a href="{COPE}">COPE</a> la noche electoral, aunque se quedó sin diputado. En la capital, el avance de Vox coincide con un retroceso del PP: lo contamos en {L('capitales-pp-vox-ranking-29n', 'el ránking de las capitales')}.</p>
<p data-tipo="dato">Detrás vienen las dos ciudades del Campo de Gibraltar: La Línea ({sg(LL.d)}) y Algeciras ({sg(AL.d)}), que con el {p(AL.v)} % es además la ciudad grande donde Vox tiene más voto. Completan los diez primeros puestos {ord_(top4_10)}. La mitad de las veinte primeras son andaluzas, y las tres asturianas de la lista, Oviedo, Avilés y Gijón, están entre las dieciséis primeras.</p>
{g_rank}

<h2>Donde menos</h2>
<p data-tipo="dato">Vox solo baja en tres: Ceuta ({sg(CE.d)}), Melilla ({sg(ME.d)}) y Getxo ({sg(GX.d)}). Y apenas se mueve en San Sebastián, Pozuelo de Alarcón, Ourense y Valladolid, todas por debajo de medio punto. Madrid, con {sg(MD.d)}, queda en el último tramo de la lista junto a Santander, Bilbao o Lugo.</p>

<h2>Las ciudades suben menos que los pueblos</h2>
<p data-tipo="dato">En el conjunto de las 106 ciudades grandes, Vox gana {p(D_GR)} puntos. En el resto de tramos de tamaño, entre {p(min(v[0] for k, v in TR.items() if k != 'Más de 50.000'))} y {p(max(v[0] for k, v in TR.items() if k != 'Más de 50.000'))}. Como esas 106 ciudades reúnen el {p(PESO_GR)} % del voto válido, frenan la media: en toda España, Vox sube {p(ES_D)} puntos.</p>
{g_tramos}
<p data-tipo="contexto">Que Vox suba más en unas ciudades que en otras no dice por qué. Dentro de cada ciudad, dónde crece y con qué tipo de barrio coincide lo contamos en {L('vox-empleo-secciones-29n', 'Vox y el empleo, barrio a barrio')} y en {L('vox-renta-estudios-29n', 'Vox, la renta y los estudios')}. El resultado de cada municipio está en la <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">página de resultados</a>.</p>
'''
preguntas = [
    ('¿En qué ciudad grande sube más Vox el 29N?', f'En Logroño: {p(LO.d)} puntos, del {p(LO.v23)} % al {p(LO.v)} %. Le siguen La Línea de la Concepción y Algeciras.'),
    ('¿Qué puesto ocupa Madrid?', f'El 91 de 106 municipios de más de 50.000 electores: Vox sube {p(MD.d)} puntos.'),
    ('¿Dónde baja Vox entre las ciudades grandes?', f'En Ceuta ({sg(CE.d)}), Melilla ({sg(ME.d)}) y Getxo ({sg(GX.d)}).'),
]
enlaces = (f'{L("vox-empleo-secciones-29n", "Vox y el empleo")} · {L("capitales-pp-vox-ranking-29n", "PP y Vox en las capitales")} · '
           f'{L("vox-cambio-secciones-29n", "Dónde cambia Vox, sección a sección")}')
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin voto exterior. '
        f'Primer cálculo del puesto de Madrid: <a href="{GUISADO}">Daniel V. Guisado</a>. Cálculo: actualidad/src/resumenes/vox_ciudades_grandes_29n.py.')
titulo = f'Vox sube en {N_SUBE} de las 106 ciudades grandes: Logroño encabeza la lista y Madrid es la 91'
dek = (f'En Logroño gana {p(LO.d)} puntos; en La Línea, {p(LL.d)}, y en Algeciras, {p(AL.d)}. En Madrid, {p(MD.d)}. '
       f'En el conjunto de las ciudades de más de 50.000 electores sube {p(D_GR)} puntos, menos que en los municipios pequeños.')
for _c in ('v', 'v23', 'd', 'rk'):   # registro de cifras: cada columna por ciudad
    globals()['K_' + _c] = {CORTO[c]: float(K.at[c, _c]) for c in K.index}
TR_D = {t: float(v[0]) for t, v in TR.items()}
TR_N = {t: float(v[1]) for t, v in TR.items()}
TR_MIN = min(v[0] for k, v in TR.items() if k != 'Más de 50.000')
TR_MAX = max(v[0] for k, v in TR.items() if k != 'Más de 50.000')
N_GR = len(GR)
datos_js = '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + '</script>\n'
pieza(SLUG, 'Vox, ciudad a ciudad', titulo, dek, '4 de diciembre de 2026', mapa29n.ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek)
print(TR, CORTO[BAJO], ALTO.head(3).round(1))
print(K.round(1).tail(12).to_string())
