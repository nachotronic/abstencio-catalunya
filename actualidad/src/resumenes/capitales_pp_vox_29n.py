"""Las 52 capitales, de la más a la menos votante de PP y Vox el 29N (Nacho, 4-12-2026 8:04: «Temas para hoy? Tipo ránkings?»;
eligió los cuatro ránkings propuestos, 8:20).

PP + Vox sobre votos válidos (candidaturas y blancos), escrutinio provisional de Interior sin voto exterior. Pamplona: UPN-PP
(una lista el 29N) frente a UPN y PP sumados en 2023. Santa Cruz de Tenerife queda fuera de las comparaciones con 2023: Vox no
presentó lista en la provincia.
Uso, desde la raíz: python3 actualidad/src/resumenes/capitales_pp_vox_29n.py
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
SLUG = 'capitales-pp-vox-ranking-29n'
M, M23 = R.M26, R.M23
C = list(R.CAPITALES)
assert len(C) == 52
TF = '38038'
NOMBRE = {c: R.MUNI.at[c, 'municipio'] for c in C}
CORTO = {**NOMBRE, '20069': 'San Sebastián', '01059': 'Vitoria', '31201': 'Pamplona', '03014': 'Alicante', '46250': 'Valencia',
         '12040': 'Castellón', '35016': 'Las Palmas', '38038': 'Santa Cruz de Tenerife'}
pc = lambda D, k: 100 * D.loc[C, k] / D.loc[C, 'validos'] if k in D.columns else 0
OKDIARIO = 'https://okdiario.com/espana/pp-supera-pnv-san-sebastian-vuelve-ser-tercer-partido-mas-votado-bildu-psoe-21307114'
COPE = 'https://www.cope.es/emisoras/la-rioja/la-rioja-provincia/logrono/noticias/pp-gana-elecciones-rioja-psoe-recorta-distancias-vox-duplica-votos-queda-fuera-congreso-20261130_3484632.html'

K = pd.DataFrame({'pp': pc(M, 'PP'), 'vox': pc(M, 'VOX'), 'pp23': pc(M23, 'PP_NAV'), 'vox23': pc(M23, 'VOX')})
K['b'] = K.pp + K.vox
K['b23'] = K.pp23 + K.vox23
K['d'] = K.b - K.b23
K['dpp'] = K.pp - K.pp23
K['dvox'] = K.vox - K.vox23
K = K.sort_values('b', ascending=False)
K['rk'] = range(1, 53)
CMP = K.drop(TF)                       # comparables con 2023
assert len(CMP) == 51
ORD = list(K.index)
PRIM, ULT = ORD[0], ORD[-1]
assert CORTO[PRIM] == 'Murcia' and CORTO[ULT] == 'San Sebastián', (CORTO[PRIM], CORTO[ULT])
TOP5 = ORD[:5]
assert [CORTO[c] for c in TOP5] == ['Murcia', 'Ávila', 'Ciudad Real', 'Albacete', 'Badajoz']
BOT5 = ORD[-5:][::-1]
assert [CORTO[c] for c in BOT5] == ['San Sebastián', 'Bilbao', 'Girona', 'Barcelona', 'Vitoria']
SUBE = CMP[CMP.d > 0].sort_values('d', ascending=False)
assert {'25120', '17079'} <= set(SUBE.index[:6]), [CORTO[c] for c in SUBE.index[:6]]
BAJA = CMP[CMP.d < 0]
N_SUBE, N_BAJA = len(SUBE), len(BAJA)
assert N_SUBE == 49 and sorted(CORTO[c] for c in BAJA.index) == ['Ceuta', 'Melilla']
assert [CORTO[c] for c in SUBE.index[:4]] == ['Soria', 'Ávila', 'León', 'Teruel'], [CORTO[c] for c in SUBE.index[:6]]
N_VOX_SUBE = int((CMP.dvox > 0).sum()); N_PP_SUBE = int((CMP.dpp > 0).sum())
assert N_VOX_SUBE == 49 and N_PP_SUBE == 31
MAYORIA, MAYORIA23 = int((K.b > 50).sum()), int((K.b23 > 50).sum())
assert (MAYORIA, MAYORIA23) == (37, 35)
NUEVAS = sorted(CORTO[c] for c in C if K.at[c, 'b'] > 50 and K.at[c, 'b23'] <= 50)
PIERDE = sorted(CORTO[c] for c in C if K.at[c, 'b'] <= 50 and K.at[c, 'b23'] > 50)
assert NUEVAS == ['Huesca', 'Sevilla', 'Soria'] and PIERDE == ['Melilla'], (NUEVAS, PIERDE)
# los partidos provinciales que no repiten o se hunden
q = lambda D, c, k: 100 * D.at[c, k] / D.at[c, 'validos']
SY23, SY26 = q(M23, '42173', 'SY'), q(M, '42173', 'SY')
XAV23 = q(M23, '05019', 'XAV')
UPL23 = q(M23, '24089', 'UPL')
TE23, TE26 = q(M23, '44216', 'TE'), q(M, '44216', 'TE')
assert 'XAV' not in M.columns and 'UPL' not in M.columns
SO, AV, LE, TE = (K.loc[c] for c in ('42173', '05019', '24089', '44216'))
MU, MD, LO, SS, ML, CE = (K.loc[c] for c in ('30030', '28079', '26089', '20069', '52001', '51001'))
DIF_MS = MU.b - SS.b
BILDU_SS = q(M, '20069', 'BILDU')
assert abs(BILDU_SS - 29.14) < .01   # OKDiario: 29,14 %
T, T3 = R.T26, R.T23
ES = 100 * (T.PP + T.VOX) / T.validos
ES23 = 100 * (T3.PP_NAV + T3.VOX) / T3.validos
CAT = ['08019', '17079', '25120', '43148']
assert all(K.at[c, 'd'] > 4 for c in CAT)
G, LL = K.loc['17079'], K.loc['25120']

# ---------------------------------------------------------------- mapas y gráficos
AZ = '#2c5f9e'
tono = lambda v: f'color-mix(in srgb,{AZ} {round(18 + 80 * max(0, v - 20) / 48)}%,var(--bg))'
EXTRA = {c: (f'PP y Vox: {p(K.at[c, "b"])} %' + ('' if c == TF else f' ({sg(K.at[c, "d"])} desde 2023)') + f' · puesto {K.at[c, "rk"]} de 52') for c in C}
D = {'M29': {'cap': {'modo': 'lista', 'cods': C, 'colores': {c: tono(K.at[c, 'b']) for c in C}, 'marca': C, 'extra': EXTRA,
                     'etiqueta': 'Voto a PP y Vox en las capitales de provincia'}}}
g_mapa = figura('Murcia, arriba; San Sebastián, abajo',
                'Porcentaje del voto válido del 29N que suman PP y Vox en cada capital de provincia, más intenso cuanto más alto. '
                'Pasa el dedo o el ratón por cada capital para ver los votos, el porcentaje y el cambio de cada candidatura',
                mapa29n.caja('cap'),
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin el voto exterior. Cálculo propio.',
                leyenda=[('Menos del 30 %', tono(25)), ('50 %', tono(50)), ('Más del 60 %', tono(65))],
                tabla=(['Puesto', 'Capital', 'PP + Vox (%)', 'Cambio desde 2023', 'PP (%)', 'Vox (%)'],
                       [[str(K.at[c, 'rk']), CORTO[c], p(K.at[c, 'b']), 'sin comparación' if c == TF else sg(K.at[c, 'd']), p(K.at[c, 'pp']), p(K.at[c, 'vox'])] for c in ORD]))
g_rank = figura('El ránking de las 52 capitales',
                'Suma de PP y Vox en el voto válido del 29N; la línea marca el conjunto de España',
                barras([(CORTO[c], K.at[c, 'b'], tono(K.at[c, 'b']), f'{p(K.at[c, "b"])} %') for c in ORD], 80, 'PP y Vox en las capitales',
                       ml=175, alto=22, linea=(ES, f'España, {p(ES)} %'), separar=True),
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N, sin voto exterior. Cálculo propio.')
SUB8 = list(SUBE.index[:8]) + list(BAJA.sort_values('d').index[::-1])
g_cambio = figura('Dónde más sube el bloque',
                  'Cambio de la suma de PP y Vox desde 2023, en puntos: las ocho capitales donde más sube y las dos donde baja',
                  barras([(CORTO[c], abs(K.at[c, 'd']), AZ if K.at[c, 'd'] > 0 else '#c0563a', sg(K.at[c, 'd'])) for c in SUB8], 20,
                         'Cambio de PP y Vox en las capitales', ml=120, alto=24, separar=True),
                  'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin voto exterior. Sin Santa Cruz de Tenerife, donde Vox no se presentó en 2023. Cálculo propio.',
                  leyenda=[('Sube', AZ), ('Baja', '#c0563a')])

# ---------------------------------------------------------------- texto
cuerpo = f'''
<p data-tipo="dato">Murcia es la capital de provincia donde la derecha pesa más. El 29N, dos de cada tres votos válidos de la ciudad fueron al PP o a Vox: el {p(MU.b)} %, con el PP en el {p(MU.pp)} % y Vox en el {p(MU.vox)} %. Al otro lado de la lista está San Sebastián, donde los dos juntos se quedan en el {p(SS.b)} %. Entre una y otra, {p(DIF_MS)} puntos y un país entero.</p>
<p data-tipo="dato">Detrás de Murcia vienen {ord_([f'{CORTO[c]} ({p(K.at[c, "b"])} %)' for c in TOP5[1:]])}: tres capitales castellanas y una extremeña. Por abajo, las vascas y las catalanas: {ord_([f'{CORTO[c]} ({p(K.at[c, "b"])} %)' for c in BOT5])}. En el conjunto de España, PP y Vox suman el {p(ES)} %.</p>
{g_mapa}

<h2>Sube en 49 de 51</h2>
<p data-tipo="dato">El bloque crece en casi todas partes. De las 51 capitales que se pueden comparar con 2023 (en Santa Cruz de Tenerife, Vox no se presentó entonces), PP y Vox suben en {N_SUBE}. Solo bajan en Melilla ({sg(ML.d)} puntos), donde el PSOE pasó a ser el más votado, y en Ceuta ({sg(CE.d)}), donde Vox cae {p(-CE.dvox)} puntos: lo contamos en {L('ceuta-melilla-participacion-mesa-a-mesa-29n', 'Ceuta y Melilla, mesa a mesa')}.</p>
<p data-tipo="dato">Pero dentro del bloque el reparto cambia. Vox sube en {N_VOX_SUBE} de esas 51 capitales; el PP, en {N_PP_SUBE}. El caso más claro es Logroño: Vox gana {p(LO.dvox)} puntos y el PP pierde {p(-LO.dpp)}, de modo que la suma apenas se mueve ({sg(LO.d)}). En La Rioja, Vox «prácticamente duplica sus votos», resumía <a href="{COPE}">COPE</a> la noche electoral.</p>
{g_rank}

<h2>Donde los partidos de provincia se retiran</h2>
<p data-tipo="dato">Las cuatro mayores subidas coinciden con la retirada o el retroceso de un partido provincial. En Soria ({sg(SO.d)}), Soria ¡Ya! pasa del {p(SY23)} % al {p(SY26)} % en la capital. En Ávila ({sg(AV.d)}), Por Ávila, que en 2023 sacó el {p(XAV23)} %, no se presentó. En León ({sg(LE.d)}) tampoco lo hizo la Unión del Pueblo Leonés, que tuvo el {p(UPL23)} %. Y en Teruel ({sg(TE.d)}), Teruel Existe baja del {p(TE23)} % al {p(TE26)} %.</p>
<p data-tipo="dato">Lleida ({sg(LL.d)}) y Girona ({sg(G.d)}) también están entre las que más suben, aunque desde muy abajo; en Barcelona y Tarragona el bloque gana más de cuatro puntos. En Girona, el bloque pasa del {p(G.b23)} % al {p(G.b)} %, y aun así es la tercera capital donde menos pesa.</p>
{g_cambio}

<h2>Mayoría en 37</h2>
<p data-tipo="dato">PP y Vox superan juntos la mitad del voto en {MAYORIA} de las 52 capitales, dos más que en 2023. Cruzan esa línea Huesca, Sevilla y Soria; la pierde Melilla. Madrid se queda en el {p(MD.b)} %, casi igual que en 2023 ({sg(MD.d)}).</p>
<p data-tipo="contexto">En San Sebastián, la capital con menos voto de derecha, el 29N ganó EH Bildu con el {p(BILDU_SS)} %, según recogió también <a href="{OKDIARIO}">OKDiario</a>. Cómo se reparte el voto de la izquierda en las capitales lo contamos en {L('psoe-capitales-ranking-29n', 'dónde cae el PSOE')}.</p>
<p data-tipo="contexto">Que un bloque sume no quiere decir que sus votantes sean los mismos de una elección a otra ni que voten por las mismas razones: los datos son agregados por municipio. El resultado de cada capital, barrio a barrio, está en la <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">página de resultados</a>.</p>
'''
preguntas = [
    ('¿Qué capital vota más a PP y Vox?', f'Murcia: los dos suman el {p(MU.b)} % del voto válido el 29N.'),
    ('¿Y cuál menos?', f'San Sebastián, con el {p(SS.b)} %. Le siguen Bilbao ({p(K.at["48020", "b"])} %) y Girona ({p(G.b)} %).'),
    ('¿En cuántas capitales suben PP y Vox?', f'En {N_SUBE} de las 51 comparables con 2023. Bajan en Ceuta y Melilla.'),
]
enlaces = (f'{L("psoe-capitales-ranking-29n", "Dónde cae el PSOE")} · {L("bipartidismo-pp-psoe-provincias-29n", "El bipartidismo, provincia a provincia")} · '
           f'{L("capitales-partidas-por-barrios", "Las capitales partidas por barrios")}')
foot = 'Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin voto exterior. Cálculo: actualidad/src/resumenes/capitales_pp_vox_29n.py.'
titulo = f'Murcia, la capital que más vota a PP y Vox; San Sebastián, la que menos: el ránking de las 52 capitales'
dek = (f'PP y Vox suman el {p(MU.b)} % en Murcia y el {p(SS.b)} % en San Sebastián. El bloque sube en {N_SUBE} de las 51 capitales comparables, '
       f'sobre todo donde se retiran los partidos provinciales, y solo baja en Ceuta y Melilla.')
for _c in K.columns:   # registro de cifras: cada columna por capital
    globals()['K_' + _c] = {CORTO[c]: float(K.at[c, _c]) for c in K.index}
datos_js = '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + '</script>\n'
pieza(SLUG, 'Las capitales, de derecha a izquierda', titulo, dek, '4 de diciembre de 2026', mapa29n.ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek)
print(K.round(1).to_string())
