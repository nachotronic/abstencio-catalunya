"""Nueve piezas cortas y generales sobre las municipales y autonómicas del 23 de mayo de 2027.

Nacho, 11-12-2026: «Cúrrate temas grales de las mun y aa. Unos 10 titulares. No hace falta piezas muy extensas»; «ok a todas».
La décima propuesta (extranjeros que votan en las municipales) se queda fuera: el INE da el censo de extranjeros (CERE) por
provincia, no por municipio, y la cifra por municipio que salía de restar censos no cuadra con la oficial.

Datos: actualidad/src/resumenes/datos/municipales_23m.csv y municipales_23m_listas.json (municipales_23m_datos.py), el 29N de
resultados_29n.py y el padrón oficial del INE. Uso, desde la raíz: python3 actualidad/src/resumenes/municipales_23m.py
"""
import json
from datetime import date, timedelta

import pandas as pd

import mapa23m
import mapa29n
import resultados_29n as R
from comun import BASE, RAIZ, SRC, barras, esc, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p1 = lambda v: n(v, 1)
FECHA = '11 de diciembre de 2026'
DATOS = SRC / 'resumenes' / 'datos'
INTERIOR = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/'
LOREG = 'https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672'
RD_PADRON = 'https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-25458'
INE_PADRON = 'https://www.ine.es/jaxiT3/Tabla.htm?t=2881'
RD_PARCIALES = 'https://www.boe.es/boe/dias/2023/10/03/pdfs/BOE-A-2023-20501.pdf'
INE_NP23 = 'https://www.ine.es/prensa/elec_mayo_2023.pdf'
ESTATUTO_M = 'https://www.boe.es/buscar/act.php?id=BOE-A-1983-6317'
ELESPANOL_ASAMBLEA = 'https://www.elespanol.com/madrid/comunidad/20260707/asamblea-madrid-escanos-numero-diputados-aumentara-elecciones/1003744312661_0.html'
ENC_AUT = f'{BASE}encuestas/autonomicas-2027/'
W_MAD23 = 'https://es.wikipedia.org/wiki/Elecciones_a_la_Asamblea_de_Madrid_de_2023'
ENC_MUN = f'{BASE}encuestas/municipales-2027/'

M = pd.read_csv(DATOS / 'municipales_23m.csv', dtype={'cod': str}).set_index('cod')
LI = json.load(open(DATOS / 'municipales_23m_listas.json', encoding='utf-8'))
EXISTIA = M.pob22.notna()                       # los municipios de 2023 (cinco son posteriores)
COLF = {'PP': 'var(--pp)', 'PSOE': 'var(--psoe)', 'VOX': 'var(--vox)', 'BILDU': 'var(--bildu)', 'PNV': 'var(--pnv)', 'ERC': 'var(--erc)',
        'JUNTS': 'var(--junts)', 'BNG': 'var(--bng)', 'CC': 'var(--cc)', 'CS': '#eb6109', 'IZQ': 'var(--sumar)', 'OTRO': 'var(--otros)'}
NOMF = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'BILDU': 'EH Bildu', 'PNV': 'PNV', 'ERC': 'ERC', 'JUNTS': 'Junts', 'BNG': 'BNG',
        'CC': 'Coalición Canaria', 'CS': 'Ciudadanos', 'IZQ': 'Izquierda (IU, Podemos, Compromís, Más Madrid…)', 'OTRO': 'Listas locales y otras'}
EMPATE = '#8a8486'
DIF_ES, DIF_MENOS = '#2f6db5', '#c0563a'
nombre = lambda c: (M.at[c, 'municipio'].split('/')[-1] if '/' in str(M.at[c, 'municipio']) else M.at[c, 'municipio'])
CORTO = {'35016': 'Las Palmas de Gran Canaria', '03065': 'Elche', '46131': 'Gandia', '46250': 'Valencia', '03014': 'Alicante',
         '07040': 'Palma', '20069': 'San Sebastián', '48020': 'Bilbao', '01059': 'Vitoria', '15030': 'A Coruña', '31201': 'Pamplona'}
nom = lambda c: CORTO.get(c, nombre(c))


def filas_listas(c):
    return [[esc(a), COLF.get(f, 'var(--otros)'), v, pc, e] for a, f, v, pc, e in LI.get(c, [])]


def js(datos):
    for o in datos['M23'].values():
        mapa23m.compacta(o)
    return ('<script>const D=' + json.dumps(datos, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa23m.JS + '</script>\n')


def js29(datos):
    return ('<script>const D=' + json.dumps(datos, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + '</script>\n')


CIF = {}
FUENTE_M23 = (f'Fuente: Ministerio del Interior (municipales de mayo de 2023, por mesa, con todas las candidaturas) e INE (padrón a '
              f'1-1-2022, el que fijó los concejales de 2023). Cálculo propio.')

# =============================================================== 1. participación: municipales frente a generales
P = M[EXISTIA & M.censo_m23.notna() & M.censo_g23.notna() & (M.censo_m23 > 0) & (M.censo_g23 > 0)].copy()
# Censo de las mesas tal como lo da Interior: el «censo del INE», que ya incluye a los extranjeros inscritos (CERE). Hasta el
# 14-12-2026 los datos sumaban el CERE otra vez y aquí se compensaba ajustando cada provincia al censo oficial; ya no hace falta.
TRAMOS = [(0, 1000, 'Menos de 1.000'), (1000, 5000, 'De 1.000 a 5.000'), (5000, 20000, 'De 5.000 a 20.000'),
          (20000, 100000, 'De 20.000 a 100.000'), (100000, 10 ** 8, 'Más de 100.000')]
TP = []
for lo, hi, et in TRAMOS:
    g = P[(P.pob22 >= lo) & (P.pob22 < hi)] if lo else P[P.pob22 < hi]
    pm, pg = 100 * g.vot_m23.sum() / g.censo_m23.sum(), 100 * g.vot_g23.sum() / g.censo_g23.sum()
    TP.append((et, len(g), pm, pg, pm - pg))
G20 = P[P.pob22 >= 20000]
PM20, PG20 = 100 * G20.vot_m23.sum() / G20.censo_m23.sum(), 100 * G20.vot_g23.sum() / G20.censo_g23.sum()
DIF20 = PG20 - PM20
N20 = len(G20)
PEQ = P[P.pob22 < 1000]
PMP, PGP = 100 * PEQ.vot_m23.sum() / PEQ.censo_m23.sum(), 100 * PEQ.vot_g23.sum() / PEQ.censo_g23.sum()
PM_ES, PG_ES = 100 * P.vot_m23.sum() / P.censo_m23.sum(), 100 * P.vot_g23.sum() / P.censo_g23.sum()
P['dif'] = 100 * (P.vot_m23 / P.censo_m23 - P.vot_g23 / P.censo_g23)
N_MAS = int((P.dif > 0).sum())
N_P = len(P)
GRANDES = P[P.pob22 >= 100000].sort_values('dif')
BAJA_MAS = [nom(c) for c in GRANDES.index[:3]]
print("DIF20", DIF20, PM20, PG20, PMP, PGP)
assert DIF20 > 7 and PMP > PGP


def color_dif(d):
    for t, k in ((15, 100), (10, 75), (5, 50), (2, 30)):
        if abs(d) >= t:
            return f'color-mix(in srgb,{DIF_ES if d > 0 else DIF_MENOS} {k}%,var(--bg))'
    return 'var(--grid)'


POP1 = {}
for c, r in P.iterrows():
    POP1[c] = ['', [['Municipales 2023', DIF_ES, int(r.vot_m23), round(1000 * r.vot_m23 / r.censo_m23), -1],
                    ['Generales 2023', DIF_MENOS, int(r.vot_g23), round(1000 * r.vot_g23 / r.censo_g23), -1]]]
D1 = {'M23': {'p': {'colores': {c: color_dif(d) for c, d in P.dif.items()}, 'pop': POP1,
                    'etiqueta': 'Diferencia de participación entre las municipales de mayo de 2023 y las generales de julio de 2023, por municipio'}}}
g1b = figura('En los pueblos se vota más al alcalde; en las ciudades, al Gobierno',
             'Participación en las municipales de mayo de 2023 y en las generales de julio de 2023, por tamaño del municipio',
             barras([(f'{et}: municipales', pm, DIF_ES, f'{p1(pm)} %') for et, _, pm, pg, _ in TP for _ in [0]][:0]
                    + sum([[(f'{et}, municipales', pm, DIF_ES, f'{p1(pm)} %'), (f'{et}, generales', pg, DIF_MENOS, f'{p1(pg)} %')] for et, _, pm, pg, _ in TP], []),
                    100, 'Participación por tamaño de municipio', W=640, ml=230),
             'Fuente: Ministerio del Interior (municipales de 2023 por mesa; generales de 2023 sin voto exterior) e INE (padrón a 1-1-2022). Participación: votantes sobre censo. Cálculo propio.',
             tabla=(['Habitantes', 'Municipios', 'Municipales', 'Generales', 'Diferencia'],
                    [[et, n(k), p1(pm) + ' %', p1(pg) + ' %', ('+' if d > 0 else '') + p1(d)] for et, k, pm, pg, d in TP]))
g1m = figura('Dónde se vota más al alcalde y dónde al Gobierno',
             'Diferencia de participación entre las municipales de mayo de 2023 y las generales de julio de 2023. En azul, municipios donde votó más gente en las municipales; en naranja, donde votó más en las generales. Pasa el dedo o el ratón para ver los votantes y el porcentaje de cada una',
             mapa23m.caja('p'), 'Fuente: Ministerio del Interior. Cálculo propio.',
             leyenda=[('Más en las municipales', DIF_ES), ('Más en las generales', DIF_MENOS), ('Menos de 2 puntos de diferencia', 'var(--grid)')])
T1 = f'En las ciudades se vota {p1(DIF20)} puntos menos al alcalde que al Gobierno'
K1 = (f'En los municipios de más de 20.000 habitantes, en mayo de 2023 votó el {p1(PM20)} % del censo para elegir alcalde; dos meses después, el {p1(PG20)} % para elegir '
      f'Gobierno. En los pueblos de menos de 1.000 habitantes pasa lo contrario: se vota más al alcalde.')
C1 = f'''
<p data-tipo="dato">Las municipales de mayo de 2023 y las generales de julio de 2023 se celebraron con dos meses de diferencia y casi el mismo censo. En los {n(N20)} municipios de más de 20.000 habitantes, donde vive la mayoría de los electores, la participación fue del {p1(PM20)} % en las municipales y del {p1(PG20)} % en las generales: {p1(DIF20)} puntos menos para elegir alcalde que para elegir Gobierno.</p>
<p data-tipo="dato">En los pueblos pequeños es al revés. En los municipios de menos de 1.000 habitantes votó el {p1(PMP)} % en las municipales y el {p1(PGP)} % en las generales. En total, en {n(N_MAS)} de los {n(N_P)} municipios votó más gente en mayo que en julio.</p>
{g1b}
<p data-tipo="patron">La diferencia se abre a partir de los 5.000 habitantes. Entre las ciudades de más de 100.000 habitantes, las que más bajan en las municipales frente a las generales son {BAJA_MAS[0]}, {BAJA_MAS[1]} y {BAJA_MAS[2]}. Los datos no dicen por qué: en un pueblo el candidato es un vecino al que se conoce, y en una ciudad la elección del alcalde compite con la del Gobierno por la atención, pero eso es una explicación posible, no algo que muestren estos números.</p>
{g1m}
<p data-tipo="contexto">Un aviso sobre la comparación: el censo de las municipales incluye a los extranjeros de la Unión Europea y de los países con acuerdo que se inscribieron para votar (414.581 en 2023, según el <a href="{INE_NP23}">INE</a>), y el de las generales no. En los municipios con muchos extranjeros inscritos, como los de la costa de Alicante o el sur de Tenerife, eso hace que el censo de las municipales sea bastante mayor que el de las generales.</p>
<p data-tipo="contexto">Las encuestas de las municipales de 2027 en las capitales están en <a href="{ENC_MUN}">esta página</a>.</p>
'''
Q1 = [('¿Se vota más en las municipales o en las generales?',
       f'En conjunto, en las generales: en 2023 votó el {p1(PM_ES)} % en las municipales de mayo y el {p1(PG_ES)} % en las generales de julio, según los datos por mesa de Interior. En los pueblos de menos de 1.000 habitantes, en cambio, se votó más en las municipales.'),
      ('¿Cuándo son las próximas municipales?', 'El 23 de mayo de 2027, el mismo día que las autonómicas de doce comunidades y ciudades autónomas.')]
F1 = ('Ministerio del Interior: municipales del 28-5-2023, por mesa (votantes = blancos + nulos + votos a candidaturas; censo de las mesas, '
      'que incluye a los extranjeros inscritos), y generales del 23-7-2023, por mesa, sin voto exterior. Tamaño: padrón del INE a 1-1-2022. '
      'Script: actualidad/src/resumenes/municipales_23m.py.')
CIF['participacion'] = dict(DIF20=DIF20, PM20=PM20, PG20=PG20, N20=N20, PMP=PMP, PGP=PGP, N_MAS=N_MAS, N_P=N_P, PM_ES=PM_ES, PG_ES=PG_ES)

# =============================================================== 2. municipios con una sola lista o ninguna
E = M[EXISTIA]
SIN = E[E.listas == 0]
UNA = E[E.listas == 1]
N_SIN, N_UNA = len(SIN), len(UNA)
N_TOT = N_SIN + N_UNA
assert N_SIN == 44, N_SIN                # Real Decreto 758/2023, anexo I: 44 municipios sin candidatura
SIN_NAV = int((SIN.index.str[:2] == '31').sum())
UNA_F = UNA.gana_fam.value_counts()
POB_UNA = int(UNA.pob22.sum())
UNA_MAYOR = UNA.sort_values('pob22', ascending=False)
UNA_GR = [f'{nom(c)} ({n(int(r.pob22))} habitantes)' for c, r in UNA_MAYOR.head(3).iterrows()]
UNA_250 = int((UNA.pob22 <= 250).sum())
UNA_1000 = int((UNA.pob22 < 1000).sum())
PCT_MUN = 100 * N_TOT / len(E)
POP2 = {c: ['Una sola candidatura', filas_listas(c)] for c in UNA.index}
POP2.update({c: ['No se presentó ninguna candidatura: elecciones parciales el 26 de noviembre de 2023', []] for c in SIN.index})
COL2 = {c: COLF.get(r.gana_fam, 'var(--otros)') for c, r in UNA.iterrows()}
COL2.update({c: 'var(--fg)' for c in SIN.index})
D2 = {'M23': {'u': {'colores': COL2, 'pop': POP2, 'etiqueta': 'Municipios con una sola candidatura o ninguna en las municipales de 2023'}}}
orden2 = [k for k in UNA_F.index]
g2b = figura(f'De quién era la única lista en {N_UNA} municipios',
             'Municipios donde solo se presentó una candidatura en las municipales de mayo de 2023, según el partido de esa candidatura',
             barras([(NOMF[k], int(UNA_F[k]), COLF[k], n(int(UNA_F[k]))) for k in orden2], int(UNA_F.max()), 'Municipios con una sola lista, por partido', W=640, ml=230),
             FUENTE_M23, tabla=(['Partido de la única lista', 'Municipios'], [[NOMF[k], n(int(UNA_F[k]))] for k in orden2]))
g2m = figura(f'Los {N_TOT} municipios sin elección en 2023',
             'Del color del partido cuando solo hubo una lista; en negro, los municipios sin ninguna. Pasa el dedo o el ratón para ver la lista y sus votos',
             mapa23m.caja('u'), FUENTE_M23 + f' Sin candidatura: <a href="{RD_PARCIALES}">Real Decreto 758/2023</a>, anexo I.',
             leyenda=[(NOMF[k], COLF[k]) for k in orden2[:6]] + [('Ninguna lista', 'var(--fg)')])
T2 = f'En {N_TOT} municipios no hubo entre quién elegir en las municipales de 2023'
K2 = (f'En {N_UNA} solo se presentó una lista, y en {N_SIN} no se presentó nadie: allí se votó en noviembre. '
      f'Son pueblos pequeños: juntos suman menos del 0,3 % de la población.')
assert POB_UNA / M.pob22.sum() < 0.003
C2 = f'''
<p data-tipo="dato">En las municipales del 28 de mayo de 2023 hubo {n(N_TOT)} municipios, el {p1(PCT_MUN)} % de los de España, donde los vecinos no pudieron escoger entre candidaturas. En {N_UNA} solo se presentó una lista. En {N_SIN} no se presentó ninguna: {SIN_NAV} de ellos en Navarra, cuatro en Burgos, uno en Segovia y otro en Teruel, según el <a href="{RD_PARCIALES}">real decreto</a> que convocó elecciones parciales para el 26 de noviembre de 2023.</p>
<p data-tipo="dato">La mitad de esas listas únicas, {n(int(UNA_F.get('OTRO', 0)))}, eran agrupaciones de vecinos o partidos pequeños. Entre los grandes, el PP fue el que más presentó: {n(int(UNA_F.get('PP', 0)))}. Le siguen Junts ({n(int(UNA_F.get('JUNTS', 0)))}), el PSOE ({n(int(UNA_F.get('PSOE', 0)))}) y EH Bildu ({n(int(UNA_F.get('BILDU', 0)))}).</p>
{g2b}
<p data-tipo="dato">Son pueblos pequeños: {n(UNA_1000)} de los {N_UNA} con una sola lista tenían menos de 1.000 habitantes, y {n(UNA_250)}, 250 o menos. Los mayores fueron {UNA_GR[0]}, {UNA_GR[1]} y {UNA_GR[2]}.</p>
{g2m}
<p data-tipo="contexto">Con una sola lista se vota igual: la lista saca todos los concejales si supera el 5 % de los votos válidos (<a href="{LOREG}">Ley Electoral</a>, art. 180), y los electores pueden votar en blanco o nulo. Sin ninguna, la ley obliga a convocar elecciones parciales en seis meses. Las listas del 23-M se presentan del 14 al 19 de abril de 2027.</p>
'''
Q2 = [('¿Qué pasa si en un municipio no se presenta nadie a las municipales?',
       f'Se convocan elecciones parciales en los seis meses siguientes. En 2023 hubo {N_SIN} municipios así, y las parciales se celebraron el 26 de noviembre.'),
      ('¿Hay que votar si solo hay una lista?', 'Votar no es obligatorio en España en ningún caso. Con una sola lista se puede votar a esa lista, en blanco o nulo.')]
F2 = ('Ministerio del Interior: municipales del 28-5-2023, por mesa, con todas las candidaturas. Municipios sin candidatura: Real Decreto 758/2023 '
      '(BOE, 3-10-2023), anexo I. Población: INE, padrón a 1-1-2022. Script: actualidad/src/resumenes/municipales_23m.py.')
CIF['una_lista'] = dict(UNA_1000=UNA_1000, N_TOT=N_TOT, N_UNA=N_UNA, N_SIN=N_SIN, SIN_NAV=SIN_NAV, UNA_250=UNA_250, PCT_MUN=PCT_MUN, **{f'UNA_{k}': int(v) for k, v in UNA_F.items()})

# =============================================================== 3. del PSOE en las municipales al PP el 29N
g26, _, _, _ = R.ganadores(R.M26, R.M23)
C3 = M[EXISTIA & (M.listas >= 2)].copy()
C3 = C3[C3.index.isin(g26.index)]
C3['g26'] = g26.reindex(C3.index)
C3['m23'] = C3.gana_fam.where(~(C3.empate.fillna(False).astype(bool)), 'EMPATE')
C3 = C3[~C3.abiertas.fillna(False).astype(bool)]      # en listas abiertas no hay lista más votada comparable
A_PP = C3[(C3.m23 == 'PSOE') & (C3.g26 == 'PP')].sort_values('pob22', ascending=False)
A_PS = C3[(C3.m23 == 'PP') & (C3.g26 == 'PSOE')].sort_values('pob22', ascending=False)
N_A_PP, N_A_PS = len(A_PP), len(A_PS)
N_PS_M = int((C3.m23 == 'PSOE').sum())
N_PS_KEEP = int(((C3.m23 == 'PSOE') & (C3.g26 == 'PSOE')).sum())
N_PP_M = int((C3.m23 == 'PP').sum())
N_LOC = int((C3.m23 == 'OTRO').sum())
N_C3 = len(C3)
GR_PP = [nom(c) for c in A_PP.index[:6]]
GR_PS = [nom(c) for c in A_PS.index[:3]]
POP3 = {}
for c, r in pd.concat([A_PP, A_PS]).iterrows():
    v = R.M26.loc[c]
    nota = f'29N: ganó {R.nom(r.g26)} ({p1(100 * v[r.g26] / v.validos)} %). Municipales de mayo de 2023:'
    POP3[c] = [nota, filas_listas(c)]
D3 = {'M23': {'v': {'colores': {**{c: 'var(--pp)' for c in A_PP.index}, **{c: 'var(--psoe)' for c in A_PS.index}}, 'pop': POP3,
                    'etiqueta': 'Municipios donde el más votado cambió entre el PSOE y el PP de las municipales de 2023 al 29N'}}}
g3b = figura('Dos generales después, el cambio va en una dirección',
             'Municipios donde el más votado en las municipales de mayo de 2023 no ganó el 29N, entre PSOE y PP',
             barras([('Del PSOE (2023) al PP (29N)', N_A_PP, 'var(--pp)', n(N_A_PP)), ('Del PP (2023) al PSOE (29N)', N_A_PS, 'var(--psoe)', n(N_A_PS))],
                    N_A_PP, 'Municipios que cambian de ganador', W=640, ml=220),
             'Fuente: Ministerio del Interior (municipales de 2023 lista a lista, por mesa; 29N, escrutinio provisional sin voto exterior). Municipios de más de 250 habitantes con dos listas o más; sin empates. Cálculo propio.')
g3m = figura(f'Los {n(N_A_PP + N_A_PS)} municipios que cambian del PSOE al PP o del PP al PSOE',
             'En azul, municipios donde la lista del PSOE fue la más votada en mayo de 2023 y el PP ganó el 29N; en rojo, al revés. Pasa el dedo o el ratón para ver los votos y el porcentaje de cada lista en las municipales y el resultado del 29N',
             mapa23m.caja('v'), 'Fuente: Ministerio del Interior. Cálculo propio.',
             leyenda=[('Del PSOE al PP', 'var(--pp)'), ('Del PP al PSOE', 'var(--psoe)')],
             tabla=(['Municipio', 'Habitantes', 'Municipales 2023', '29N'],
                    [[nom(c), n(int(r.pob22)), 'PSOE', 'PP'] for c, r in A_PP.head(20).iterrows()]))
T3 = f'El PP ganó el 29N en {n(N_A_PP)} municipios donde el PSOE fue el más votado en las municipales'
K3 = (f'Al revés solo pasó en {n(N_A_PS)}. Entre ellos están {GR_PP[0]}, {GR_PP[1]}, {GR_PP[2]} y {GR_PP[3]}. '
      f'El voto al alcalde va por su lado, pero el mapa da la medida de lo que el PSOE se juega en mayo.')
C3t = f'''
<p data-tipo="dato">En las municipales de mayo de 2023, la lista del PSOE (con el PSC y sus federaciones) fue la más votada en {n(N_PS_M)} de los {n(N_C3)} municipios de más de 250 habitantes que tuvieron más de una lista. El 29N, el PP ganó en {n(N_A_PP)} de ellos. El cambio contrario, municipios donde la lista del PP fue la más votada en 2023 y el PSOE ganó el 29N, se dio en {n(N_A_PS)}.</p>
<p data-tipo="dato">Los mayores donde el ganador pasó del PSOE al PP son {", ".join(GR_PP[:-1])} y {GR_PP[-1]}. Del PP al PSOE, {GR_PS[0]}, {GR_PS[1]} y {GR_PS[2]}. El PSOE solo repitió como el más votado el 29N en {n(N_PS_KEEP)} de sus {n(N_PS_M)} municipios.</p>
{g3b}
<p data-tipo="contexto">Hay dos avisos. El primero: ser la lista más votada no es tener la alcaldía, que deciden los pactos; y en muchos municipios ganó en 2023 una lista local que no se presenta a las generales ({n(N_LOC)} de los {n(N_C3)}), así que no entran en esta cuenta. El segundo: las generales no son unas municipales. Un alcalde conocido saca votos que su partido no saca en unas generales, y al revés. Lo que el mapa mide es el punto de partida de cada partido, no el resultado de mayo.</p>
{g3m}
<p data-tipo="contexto">La sucesión del PSOE y el calendario del 23-M, en {L("sucesion-psoe-calendario-23m", "esta pieza")}; los cambios de ganador entre las generales de 2023 y el 29N, en {L("cambios-ganador-municipios-elecciones-generales-29n", "esta otra")}.</p>
'''
Q3 = [('¿En cuántos municipios fue el PSOE el más votado en las municipales de 2023?',
       f'En {n(N_PS_M)} de los municipios de más de 250 habitantes con más de una lista, contando lista a lista (con el PSC en Cataluña).'),
      ('¿Ganar el 29N en un municipio quiere decir ganar sus municipales?', 'No. Son elecciones distintas: el voto al alcalde depende mucho del candidato y de las listas locales, que no se presentan a las generales.')]
F3 = ('Ministerio del Interior: municipales del 28-5-2023, por mesa, lista a lista con todas las candidaturas (en los municipios de 250 habitantes '
      'o menos, con listas abiertas, no hay lista más votada comparable y se dejan fuera); 29N, escrutinio provisional sin voto exterior, con las '
      'candidaturas de cada familia sumadas (PSC con el PSOE, UPN-PP con el PP). Empates fuera. Población: INE, padrón a 1-1-2022. '
      'Script: actualidad/src/resumenes/municipales_23m.py.')
CIF['psoe_pp'] = dict(N_A_PP=N_A_PP, N_A_PS=N_A_PS, N_PS_M=N_PS_M, N_PS_KEEP=N_PS_KEEP, N_C3=N_C3, N_LOC=N_LOC)

# =============================================================== 4. listas abiertas
N26 = M[M.pob26.notna()]
AB26 = N26[N26.pob26 <= 250]
AB22 = M[M.pob22.notna() & (M.pob22 <= 250)]
N_AB, N_AB22, N_MUN26 = len(AB26), len(AB22), len(N26)
POB_AB, POB_ES = int(AB26.pob26.sum()), int(N26.pob26.sum())
PCT_AB_MUN, PCT_AB_POB = 100 * N_AB / N_MUN26, 100 * POB_AB / POB_ES
N_100 = int((AB26.pob26 <= 100).sum())
ENTRAN = AB26.index.difference(AB22.index)
SALEN = AB22.index.difference(AB26.index)
PROV_AB = AB26.groupby(AB26.index.str[:2]).size().sort_values(ascending=False)
PROV_TOP = [(R.PROV_NOMBRE[k], int(v)) for k, v in PROV_AB.head(3).items()]
AZ = '#3a5a9b'
POP4 = {c: [f'{n(int(r.pob26))} habitantes a 1-1-2026: {"hasta 3" if r.pob26 <= 100 else "hasta 5"} concejales en listas abiertas'
            + (f' (en 2023, {n(int(r.pob22))})' if r.pob22 == r.pob22 else ''), []] for c, r in AB26.iterrows()}
D4 = {'M23': {'a': {'colores': {**{c: AZ for c in AB26.index}, **{c: f'color-mix(in srgb,{AZ} 45%,var(--bg))' for c in AB26.index if M.at[c, 'pob26'] > 100}},
                    'pop': POP4, 'etiqueta': 'Municipios de 250 habitantes o menos a 1 de enero de 2026'}}}
g4m = figura(f'Los {n(N_AB)} municipios de listas abiertas',
             'Municipios con 250 habitantes o menos en el padrón a 1 de enero de 2026. Más oscuros, los de 100 o menos, que eligen tres concejales; más claros, los de 101 a 250, que eligen cinco. Pasa el dedo o el ratón para ver la población',
             mapa23m.caja('a'), f'Fuente: INE, cifras oficiales del padrón a 1-1-2026 (<a href="{RD_PADRON}">Real Decreto 1089/2026</a>), y Ley Electoral, art. 184. Cálculo propio.',
             leyenda=[('100 habitantes o menos', AZ), ('De 101 a 250', f'color-mix(in srgb,{AZ} 45%,var(--bg))')])
g4b = figura('Dónde están', 'Provincias con más municipios de 250 habitantes o menos',
             barras([(R.PROV_NOMBRE[k], int(v), AZ, n(int(v))) for k, v in PROV_AB.head(10).items()], int(PROV_AB.max()), 'Municipios de listas abiertas por provincia', W=640, ml=150),
             f'Fuente: INE, padrón a 1-1-2026. Cálculo propio.',
             tabla=(['Provincia', 'Municipios'], [[R.PROV_NOMBRE[k], n(int(v))] for k, v in PROV_AB.items()]))
T4 = f'{n(N_AB)} municipios votarán con listas abiertas el 23-M'
K4 = (f'Son el {p1(PCT_AB_MUN)} % de los ayuntamientos de España, pero solo el {n(PCT_AB_POB, 2)} % de la población. En ellos no se vota a una lista '
      f'cerrada: cada elector marca a los candidatos que quiere, sean del partido que sean.')
C4 = f'''
<p data-tipo="dato">Según las cifras oficiales del padrón a 1 de enero de 2026, aprobadas por el Gobierno el 2 de diciembre (<a href="{RD_PADRON}">BOE</a>), {n(N_AB)} de los {n(N_MUN26)} municipios de España tienen 250 habitantes o menos. Juntos suman {n(POB_AB)} habitantes, el {n(PCT_AB_POB, 2)} % de la población. En ellos, el 23 de mayo no se vota con listas cerradas.</p>
<p data-tipo="contexto">La <a href="{LOREG}">Ley Electoral</a> (art. 184) prevé otro sistema en esos municipios, salvo en los que funcionan en concejo abierto. Cada candidatura lleva como máximo tres nombres donde hay hasta 100 vecinos y cinco donde hay de 101 a 250. Cada elector puede marcar a dos candidatos en los primeros y a cuatro en los segundos, de cualquier lista. Salen elegidos los más votados, uno a uno, hasta completar los tres o cinco concejales que corresponden (art. 179). El alcalde lo eligen después los concejales.</p>
{g4m}
<p data-tipo="dato">De ellos, {n(N_100)} tienen 100 habitantes o menos. Las provincias con más son {PROV_TOP[0][0]} ({n(PROV_TOP[0][1])}), {PROV_TOP[1][0]} ({n(PROV_TOP[1][1])}) y {PROV_TOP[2][0]} ({n(PROV_TOP[2][1])}). Respecto a las municipales de 2023, que se hicieron con el padrón de 2022, {n(len(ENTRAN))} municipios bajan de los 250 habitantes y {n(len(SALEN))} los superan: en 2023 eran {n(N_AB22)}.</p>
{g4b}
<p data-tipo="contexto">En los municipios que funcionan en concejo abierto no se eligen concejales: los vecinos eligen directamente al alcalde (art. 179.2). Las estadísticas de población no dicen cuáles son; dependen de la legislación de cada comunidad.</p>
'''
Q4 = [('¿Qué municipios votan con listas abiertas en las municipales?',
       'Los de 250 habitantes o menos, salvo los que funcionan en concejo abierto. Para el 23-M cuenta el padrón oficial a 1 de enero de 2026.'),
      ('¿A cuántos candidatos se puede votar con listas abiertas?', 'A dos en los municipios de hasta 100 habitantes y a cuatro en los de 101 a 250, de la lista que se quiera.')]
F4 = ('INE: cifras oficiales de población de los municipios a 1-1-2026 (Real Decreto 1089/2026, BOE 3-12-2026) y a 1-1-2022 (las de las municipales de 2023), '
      'tablas de INEbase por provincia. Ley Orgánica 5/1985, del Régimen Electoral General, arts. 179 y 184. Script: actualidad/src/resumenes/municipales_23m.py.')
CIF['listas_abiertas'] = dict(P1=PROV_TOP[0][1], P2=PROV_TOP[1][1], P3=PROV_TOP[2][1], N_AB=N_AB, N_AB22=N_AB22, N_MUN26=N_MUN26, POB_AB=POB_AB, PCT_AB_MUN=PCT_AB_MUN, PCT_AB_POB=PCT_AB_POB, N_100=N_100, ENTRAN=len(ENTRAN), SALEN=len(SALEN))

# =============================================================== 5. las doce del 23-M: quién ganó el 29N
VOTAN = ['asturias', 'baleares', 'canarias', 'cantabria', 'castilla-la-mancha', 'comunidad-valenciana', 'madrid', 'murcia', 'navarra',
         'la-rioja', 'ceuta', 'melilla']
GOB = {'asturias': 'PSOE', 'castilla-la-mancha': 'PSOE', 'navarra': 'PSOE', 'canarias': 'CC'}   # el resto, PP
CC = R.CC26.loc[VOTAN].copy()
FAMS = [k for k in R.P26 if k in CC.columns]
CC['g'] = CC[FAMS].idxmax(axis=1)
CC['pp'] = 100 * CC.PP / CC.validos
CC['psoe'] = 100 * CC.PSOE / CC.validos
N_PP12 = int((CC.g == 'PP').sum())
PSOE_GANA = [R.CCAA[k][0] for k in CC.index if CC.at[k, 'g'] == 'PSOE']
assert N_PP12 == 9 and set(CC.g) == {'PP', 'PSOE'}
nombre_cc = lambda k: {'comunidad-valenciana': 'Comunitat Valenciana', 'baleares': 'Illes Balears', 'madrid': 'Comunidad de Madrid', 'murcia': 'Región de Murcia'}.get(k, R.CCAA[k][0])
ORD5 = CC.assign(d=CC.pp - CC.psoe).sort_values('d', ascending=False)
g5b = figura('PP y PSOE el 29N en las doce que votan el 23-M',
             'Porcentaje de voto válido del PP y del PSOE en las generales del 29N, en las diez comunidades y las dos ciudades autónomas que eligen parlamento el 23 de mayo de 2027',
             barras(sum([[(f'{nombre_cc(k)}, PP', r.pp, 'var(--pp)', f'{p1(r.pp)} %'), (f'{nombre_cc(k)}, PSOE', r.psoe, 'var(--psoe)', f'{p1(r.psoe)} %')] for k, r in ORD5.iterrows()], []),
                    60, 'Voto del PP y del PSOE el 29N por comunidad', W=640, ml=230, alto=22),
             'Fuente: Ministerio del Interior, escrutinio provisional del 29N, sin voto exterior. En Navarra, la lista conjunta UPN-PP. Cálculo propio.',
             tabla=(['Comunidad', 'PP', 'PSOE', 'Ganó'], [[nombre_cc(k), p1(r.pp) + ' %', p1(r.psoe) + ' %', R.nom(r.g)] for k, r in ORD5.iterrows()]))
PROVS12 = sorted({p for p, k in R.PROV_CCAA.items() if k in VOTAN})
D5 = {'M29': {'g': {'modo': 'ganador', 'solo': PROVS12, 'etiqueta': 'Ganador del 29N en cada municipio de las doce comunidades y ciudades que votan el 23-M'}}}
g5m = figura('El 29N, municipio a municipio, en las doce del 23-M',
             'Partido más votado el 29N en cada municipio. Pasa el dedo o el ratón para ver los votos y el porcentaje de cada candidatura',
             mapa29n.caja('g'), 'Fuente: Ministerio del Interior, escrutinio provisional sin voto exterior. En gris, empates. Cálculo propio.',
             leyenda=[('PP', 'var(--pp)'), ('PSOE', 'var(--psoe)'), ('Vox', 'var(--vox)'), ('EH Bildu', 'var(--bildu)'), ('Coalición Canaria', 'var(--cc)'), ('Empate', EMPATE)])
AST, CLM = CC.loc['asturias'], CC.loc['castilla-la-mancha']
T5 = f'El PP ganó el 29N en {N_PP12} de las 12 comunidades y ciudades que votan el 23-M'
K5 = (f'El PSOE solo fue el más votado en {PSOE_GANA[0]}, {PSOE_GANA[1]} y {PSOE_GANA[2]}. En Asturias y Castilla-La Mancha, que gobiernan '
      f'Adrián Barbón y Emiliano García-Page, ganó el PP.')
C5 = f'''
<p data-tipo="contexto">El 23 de mayo de 2027 votan sus parlamentos las diez comunidades que no adelantan sus elecciones (Asturias, Illes Balears, Canarias, Cantabria, Castilla-La Mancha, Comunitat Valenciana, Comunidad de Madrid, Región de Murcia, Navarra y La Rioja) y las asambleas de Ceuta y Melilla. Andalucía, Aragón, Castilla y León, Cataluña, Extremadura, Galicia y el País Vasco tienen su propio calendario.</p>
<p data-tipo="dato">En las generales del 29N, el PP fue el partido más votado en {N_PP12} de esas doce. El PSOE ganó en {PSOE_GANA[0]}, {PSOE_GANA[1]} y {PSOE_GANA[2]}. En Asturias, que preside el socialista Adrián Barbón, el PP sacó el {p1(AST.pp)} % de los votos válidos y el PSOE el {p1(AST.psoe)} %; en Castilla-La Mancha, la de Emiliano García-Page, el {p1(CLM.pp)} % frente al {p1(CLM.psoe)} %.</p>
{g5b}
<p data-tipo="contexto">Las generales no anticipan las autonómicas. En 2023, por ejemplo, el PSOE ganó las autonómicas de Castilla-La Mancha con mayoría absoluta en mayo, y el PP fue el más votado allí en las generales de julio. Los presidentes autonómicos tienen voto propio, y en Navarra o Canarias los partidos de ámbito regional pesan mucho más que en unas generales. Las encuestas de las autonómicas de 2027 están en <a href="{ENC_AUT}">esta página</a>.</p>
{g5m}
'''
Q5 = [('¿Qué comunidades votan el 23 de mayo de 2027?',
       'Asturias, Illes Balears, Canarias, Cantabria, Castilla-La Mancha, Comunitat Valenciana, Comunidad de Madrid, Región de Murcia, Navarra y La Rioja, además de Ceuta y Melilla. El resto vota en otras fechas.'),
      ('¿Quién ganó el 29N en esas comunidades?', f'El PP fue el más votado en {N_PP12} de las doce; el PSOE, en {PSOE_GANA[0]}, {PSOE_GANA[1]} y {PSOE_GANA[2]}.')]
F5 = ('Ministerio del Interior: escrutinio provisional de las generales del 29-11-2026, sin voto exterior, con las candidaturas de cada familia sumadas '
      '(UPN-PP con el PP en Navarra). Porcentajes sobre voto válido (candidaturas y blancos). Script: actualidad/src/resumenes/municipales_23m.py.')
CIF['comunidades'] = {'N_PP12': N_PP12, **{f'pp_{k}': float(r.pp) for k, r in CC.iterrows()}, **{f'psoe_{k}': float(r.psoe) for k, r in CC.iterrows()}}
# El dato de 2023 de Castilla-La Mancha (mayoría absoluta del PSOE en mayo y PP primero en julio): comprobado en las piezas de la serie
# «Las comunidades en las urnas» y en generales-2026 (2023_07 por provincia).
_cl = R.PR23.loc[['02', '13', '16', '19', '45']].sum()
assert _cl.PP > _cl.PSOE

# =============================================================== 6. Asamblea de Madrid: de 135 a 143
PH = pd.read_csv(DATOS / 'padron_madrid_ca.csv') if (DATOS / 'padron_madrid_ca.csv').exists() else None


def escanos_madrid(p):
    return int(p // 50000 + (1 if p % 50000 > 25000 else 0))


MAD = {int(r.anyo): int(r.poblacion) for r in PH.itertuples()}
ELEC = [(2011, 2010, 129), (2015, 2014, 129), (2019, 2018, 132), (2021, 2020, 136), (2023, 2022, 135)]   # (elección, padrón a 1-1, escaños que tuvo)
for e, a, real in ELEC:
    assert escanos_madrid(MAD[a]) == real, (e, MAD[a], escanos_madrid(MAD[a]), real)
E27 = escanos_madrid(MAD[2026])
assert E27 == 143
MAY23, MAY27 = 135 // 2 + 1, E27 // 2 + 1
CRECE = MAD[2026] - MAD[2022]
g6b = figura('La Asamblea crece con la población',
             'Diputados de la Asamblea de Madrid en cada elección desde 2011, con la población oficial del padrón que se usó',
             barras([(f'{e} (padrón de {a})', escanos_madrid(MAD[a]), 'var(--fg)', f'{escanos_madrid(MAD[a])} diputados') for e, a, _ in ELEC]
                    + [('2027 (padrón de 2026)', E27, 'var(--acc)', f'{E27} diputados')], 150, 'Diputados de la Asamblea de Madrid por elección', W=640, ml=190),
             f'Fuente: INE, cifras oficiales de población a 1 de enero de cada año, y Estatuto de Autonomía de la Comunidad de Madrid, art. 10.2. Cálculo propio, que reproduce los diputados de cada elección desde 2011.',
             tabla=(['Elección', 'Población oficial', 'Diputados'], [[str(e), n(MAD[a]), str(escanos_madrid(MAD[a]))] for e, a, _ in ELEC] + [['2027', n(MAD[2026]), str(E27)]]))
T6 = f'La Asamblea de Madrid pasará de 135 a {E27} diputados el 23-M'
K6 = (f'La Comunidad de Madrid tiene {n(MAD[2026])} habitantes según el padrón oficial de 2026, {n(CRECE)} más que en el de 2022, con el que se '
      f'votó en 2023. El Estatuto da un diputado por cada 50.000. La mayoría absoluta sube de {MAY23} a {MAY27} escaños.')
C6 = f'''
<p data-tipo="contexto">La Asamblea de Madrid es el único parlamento autonómico cuyo tamaño cambia con la población. El <a href="{ESTATUTO_M}">Estatuto de Autonomía</a> (art. 10.2) dice que estará compuesta «por un Diputado por cada 50.000 habitantes o fracción superior a 25.000, de acuerdo con los datos actualizados del censo de población». La mayoría de los estatutos fijan un número o una horquilla.</p>
<p data-tipo="dato">El Gobierno aprobó el 2 de diciembre las cifras oficiales de población a 1 de enero de 2026 (<a href="{RD_PADRON}">Real Decreto 1089/2026</a>). Según el <a href="{INE_PADRON}">INE</a>, la Comunidad de Madrid tiene {n(MAD[2026])} habitantes. Divididos entre 50.000, salen {E27} diputados: ocho más que los 135 de 2023, que se calcularon con el padrón de 2022 ({n(MAD[2022])} habitantes). La mayoría absoluta pasa de {MAY23} a {MAY27} escaños.</p>
{g6b}
<p data-tipo="contexto">El presidente de la Asamblea, Enrique Ossorio, ya había adelantado en julio esa cifra de 143 y que el hemiciclo se ampliaría con diez escaños nuevos, según <a href="{ELESPANOL_ASAMBLEA}">El Español</a>. El número exacto lo fijará el decreto de convocatoria que la presidenta de la Comunidad firmará a finales de marzo, con estas cifras de población.</p>
<p data-tipo="contexto">Con 135 diputados, el PP de Isabel Díaz Ayuso sacó 70 en 2023, dos por encima de la mayoría absoluta (<a href="{W_MAD23}">resultados de 2023</a>). Las encuestas de las autonómicas madrileñas de 2027 están en <a href="{ENC_AUT}comunidad-de-madrid/">esta página</a>.</p>

<p data-tipo="dato"><b>Corrección del 21 de diciembre.</b> La primera versión de esta pieza decía que el PP sacó 71 diputados en 2023, cuatro por encima de la mayoría absoluta. Fueron 70, dos por encima de los 68 que la marcaban, según los <a href="https://www.bocm.es/boletin/CM_Orden_BOCM/2023/06/09/BOCM-20230609-72.PDF">resultados oficiales publicados en el BOCM</a>.</p>'''
Q6 = [('¿Cuántos diputados tendrá la Asamblea de Madrid en 2027?',
       f'{E27}, según las cifras oficiales de población a 1 de enero de 2026 ({n(MAD[2026])} habitantes) y la regla del Estatuto: un diputado por cada 50.000 habitantes o fracción superior a 25.000.'),
      ('¿Cuál será la mayoría absoluta en la Asamblea de Madrid?', f'{MAY27} diputados, frente a los {MAY23} de la legislatura que empezó en 2023.')]
F6 = ('INE: cifras oficiales de población de los municipios de la Comunidad de Madrid a 1 de enero de cada año (padrón municipal; 2026, Real Decreto 1089/2026). '
      'Estatuto de Autonomía de la Comunidad de Madrid (Ley Orgánica 3/1983), art. 10.2. Script: actualidad/src/resumenes/municipales_23m.py.')
CIF['madrid'] = dict(E23=escanos_madrid(MAD[2022]), MAS=E27 - escanos_madrid(MAD[2022]), E27=E27, MAD2026=MAD[2026], MAD2022=MAD[2022], CRECE=CRECE, MAY23=MAY23, MAY27=MAY27)

# =============================================================== 7. calendario
ELECCION = date(2027, 5, 23)
CONVOCA = ELECCION - timedelta(days=54)
HITOS7 = [(CONVOCA - timedelta(days=1), 'Se firman los decretos de convocatoria de las municipales y de las autonómicas.', 'LOREG, art. 42.3'),
          (CONVOCA, 'Se publican en el BOE y en los boletines autonómicos: empieza el proceso electoral.', 'art. 42.3'),
          (CONVOCA + timedelta(days=15), 'Se abre la presentación de candidaturas.', 'art. 45'),
          (CONVOCA + timedelta(days=20), 'Último día para presentar las listas.', 'art. 45'),
          (date(2027, 4, 27), 'Se publican las candidaturas proclamadas.', 'art. 47'),
          (date(2027, 4, 24), 'Empieza el plazo del sorteo de los miembros de las mesas electorales (del 24 al 28 de abril).', 'art. 26'),
          (CONVOCA + timedelta(days=38), 'Empieza la campaña electoral.', 'art. 51'),
          (ELECCION - timedelta(days=2), 'Último día de campaña.', 'art. 51'),
          (ELECCION - timedelta(days=1), 'Jornada de reflexión.', 'art. 53'),
          (ELECCION, 'Municipales en los 8.132 municipios y autonómicas en doce comunidades y ciudades.', ''),
          (ELECCION + timedelta(days=20), 'Se constituyen los ayuntamientos y se eligen los alcaldes.', 'art. 195')]
HITOS7.sort(key=lambda h: h[0])
DIAS7 = (date(2027, 6, 12) - CONVOCA).days
assert CONVOCA == date(2027, 3, 30) and DIAS7 == 74 and HITOS7[-1][0] == date(2027, 6, 12)
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
DSEM = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']
fl = lambda d: f'{d.day} de {MESES[d.month - 1]}'
ESTILO7 = '''<style>
.crono{list-style:none;margin:.6rem 0 0;padding:0;font-family:var(--ui);border-left:2px solid var(--rule);margin-left:.45rem}
.crono li{position:relative;padding:.15rem 0 .7rem 1.1rem;line-height:1.35}
.crono li::before{content:"";position:absolute;left:-.5rem;top:.45rem;width:.8rem;height:.8rem;border-radius:50%;background:var(--fg);border:2px solid var(--bg)}
.crono time{display:block;font-weight:600;font-size:1rem} .crono span{color:var(--muted);font-size:.98rem}
</style>
'''
crono7 = '<ol class="crono">' + ''.join(
    f'<li><time datetime="{d.isoformat()}">{esc((DSEM[d.weekday()] + " " + fl(d) + " de " + str(d.year)).capitalize())}</time><span>{esc(t)}{" (" + esc(a) + ")" if a else ""}</span></li>'
    for d, t, a in HITOS7) + '</ol>'
g7 = figura('Las fechas del 23-M', 'Calendario de las municipales y autonómicas del 23 de mayo de 2027, contado desde la convocatoria como manda la Ley Electoral',
            crono7, f'Fuente: <a href="{LOREG}">Ley Orgánica del Régimen Electoral General</a>, con los plazos contados desde la publicación de la convocatoria, como en 2023 (decreto publicado el 4 de abril para votar el 28 de mayo). Cálculo propio.')
T7 = f'Del 30 de marzo al 12 de junio: los {DIAS7} días de las elecciones del 23-M'
K7 = ('La fecha la pone la ley, no un Gobierno: el cuarto domingo de mayo. Las listas se presentan del 14 al 19 de abril, la campaña va del 7 al 21 '
      'de mayo y los alcaldes se eligen el 12 de junio.')
C7 = f'''
<p data-tipo="contexto">Las municipales y las autonómicas de las comunidades que no adelantan se celebran «el cuarto domingo de mayo del año que corresponda», según el artículo 42.3 de la <a href="{LOREG}">Ley Electoral</a>. En 2027 es el 23 de mayo. A partir de ahí la ley fija cada plazo: los decretos de convocatoria se firman 55 días antes y se publican al día siguiente, el {fl(CONVOCA)}, y desde esa fecha se cuentan los demás.</p>
{g7}
<p data-tipo="contexto">Son {DIAS7} días desde la convocatoria hasta que se constituyen los ayuntamientos. La fecha clave para los partidos es el 19 de abril: una lista presentada solo puede cambiarse por fallecimiento o renuncia de un candidato o para corregir errores (art. 48). Ese mismo día votan también los cabildos canarios, los consejos insulares de Baleares y, en el País Vasco, las juntas generales de los tres territorios, como en 2023 (<a href="{INE_NP23}">INE</a>).</p>
<p data-tipo="contexto">Los ayuntamientos se constituyen el vigésimo día después de las elecciones (art. 195): el sábado 12 de junio. Ese día se elige al alcalde: si ningún concejal cabeza de lista tiene la mayoría absoluta de los votos de la corporación, es alcalde el que encabeza la lista más votada (art. 196). Los parlamentos autonómicos se constituyen e invisten a sus presidentes según el calendario de cada estatuto.</p>
<p data-tipo="contexto">Cómo afecta este calendario a la sucesión del PSOE, en {L("sucesion-psoe-calendario-23m", "esta pieza")}. Las encuestas, en <a href="{ENC_AUT}">autonómicas</a> y <a href="{ENC_MUN}">municipales</a>.</p>
'''
Q7 = [('¿Cuándo se convocan las elecciones del 23 de mayo de 2027?', 'Los decretos se firman el 29 de marzo y se publican el 30 de marzo de 2027.'),
      ('¿Cuándo empieza la campaña de las municipales de 2027?', 'El viernes 7 de mayo, y termina el viernes 21. El sábado 22 es jornada de reflexión.'),
      ('¿Cuándo se eligen los alcaldes?', 'El sábado 12 de junio de 2027, el día en que se constituyen los ayuntamientos.')]
F7 = 'Ley Orgánica 5/1985, del Régimen Electoral General, texto consolidado del BOE (arts. 26, 42.3, 45, 47, 48, 51, 53, 195 y 196). Script: actualidad/src/resumenes/municipales_23m.py.'
CIF['calendario'] = dict(DIAS7=DIAS7)

# =============================================================== 8. concejales: quién gana y quién pierde
K8 = M[M.c22.notna() & M.c26.notna()].copy()
K8['d'] = K8.c26 - K8.c22
CAMB = K8[K8.d != 0].sort_values('pob26', ascending=False)
N_CAMB, N_SUB, N_BAJ = len(CAMB), int((CAMB.d > 0).sum()), int((CAMB.d < 0).sum())
SALDO = int(K8.d.sum())
GRAN8 = CAMB[CAMB.pob26 > 100000]
GRAN8_T = [f'{nom(c)} ({int(r.c22)} a {int(r.c26)})' for c, r in GRAN8.iterrows()]
N_NUEVOS = int((M.pob22.isna() & M.pob26.notna()).sum())
assert K8.at['28079', 'c26'] == 59 and K8.at['08019', 'c26'] == 43
POP8 = {c: [f'Padrón: {n(int(r.pob22))} habitantes en 2022 y {n(int(r.pob26))} en 2026. Concejales: {int(r.c22)} en 2023 y {int(r.c26)} en 2027', []] for c, r in CAMB.iterrows()}
D8 = {'M23': {'k': {'colores': {c: (DIF_ES if r.d > 0 else DIF_MENOS) for c, r in CAMB.iterrows()}, 'pop': POP8,
                    'etiqueta': 'Municipios que cambian de número de concejales entre 2023 y 2027'}}}
g8m = figura(f'Los {n(N_CAMB)} ayuntamientos que cambian de tamaño',
             'En azul, municipios que eligen más concejales el 23-M que en 2023; en naranja, menos. Pasa el dedo o el ratón para ver la población y los concejales',
             mapa23m.caja('k'), f'Fuente: INE, cifras oficiales del padrón a 1-1-2022 y a 1-1-2026, y Ley Electoral, art. 179. Cálculo propio.',
             leyenda=[('Más concejales', DIF_ES), ('Menos concejales', DIF_MENOS)],
             tabla=(['Municipio', 'Habitantes en 2026', 'Concejales en 2023', 'En 2027'], [[nom(c), n(int(r.pob26)), str(int(r.c22)), str(int(r.c26))] for c, r in CAMB.head(40).iterrows()]))
TR = K8[K8.d != 0].groupby(['c22', 'c26']).size().sort_values(ascending=False)
g8b = figura('Los saltos más frecuentes', 'Cambios en el número de concejales entre 2023 y 2027, por tramo de la escala legal',
             barras([(f'De {int(a)} a {int(b)}', int(v), DIF_ES if b > a else DIF_MENOS, n(int(v))) for (a, b), v in TR.head(10).items()], int(TR.max()), 'Cambios de tramo', W=640, ml=130),
             'Fuente: INE y Ley Electoral, art. 179. Cálculo propio.')
T8 = f'{n(N_CAMB)} ayuntamientos elegirán otro número de concejales el 23-M'
K8t = (f'{n(N_SUB)} tendrán más y {n(N_BAJ)} menos, porque su población ha cruzado un tramo de la ley desde 2022. Madrid pasa de 57 a 59, '
       f'y Barcelona, de 41 a 43.')
C8 = f'''
<p data-tipo="contexto">El número de concejales de cada ayuntamiento no lo decide el ayuntamiento: sale de una escala de la <a href="{LOREG}">Ley Electoral</a> (art. 179) según su población. Va de 3 concejales en los municipios de hasta 100 habitantes a 25 en los de 50.001 a 100.000; a partir de ahí, uno más por cada 100.000 habitantes o fracción, y otro si sale un número par. Para el 23-M cuenta el padrón oficial a 1 de enero de 2026 (<a href="{RD_PADRON}">Real Decreto 1089/2026</a>); en 2023 contó el de 2022.</p>
<p data-tipo="dato">Con las dos cifras, {n(N_CAMB)} municipios cambian de tramo: {n(N_SUB)} elegirán más concejales y {n(N_BAJ)} menos. En total, son {n(SALDO)} concejales más en toda España. Entre las ciudades de más de 100.000 habitantes cambian {", ".join(GRAN8_T[:-1])} y {GRAN8_T[-1]}.</p>
{g8m}
<p data-tipo="patron">Los municipios que ganan concejales son sobre todo ciudades y pueblos que crecen en el entorno de las grandes ciudades y en la costa; los que pierden, pueblos que han bajado de los 1.000, 250 o 100 habitantes. Más concejales también cambian la cuenta de la mayoría absoluta: en Madrid pasa de 29 a 30.</p>
{g8b}
<p data-tipo="contexto">La cifra definitiva de cada municipio la recoge el decreto de convocatoria del 30 de marzo. {'Hay un municipio que no existía' if N_NUEVOS == 1 else f'Hay {N_NUEVOS} municipios que no existían'} en 2023. En los que funcionan en concejo abierto no se aplica la escala: los vecinos eligen al alcalde directamente.</p>
'''
Q8 = [('¿Cuántos concejales tendrá el Ayuntamiento de Madrid en 2027?', '59, dos más que en 2023, porque su población oficial a 1 de enero de 2026 supera los 3,4 millones de habitantes.'),
      ('¿Cómo se calcula el número de concejales de un municipio?', 'Con la escala del artículo 179 de la Ley Electoral y la población oficial del padrón: de 3 concejales en los municipios de hasta 100 habitantes a 25 en los de 100.000, y uno más por cada 100.000 o fracción.')]
F8 = ('INE: cifras oficiales de población de los municipios a 1-1-2022 y 1-1-2026 (Real Decreto 1089/2026). Concejales: escala de la Ley Orgánica 5/1985, art. 179.1. '
      'Script: actualidad/src/resumenes/municipales_23m.py.')
CIF['concejales'] = dict(MAY_MAD22=int(K8.at['28079', 'c22']) // 2 + 1, MAY_MAD26=int(K8.at['28079', 'c26']) // 2 + 1, N_CAMB=N_CAMB, N_SUB=N_SUB, N_BAJ=N_BAJ, SALDO=SALDO, N_NUEVOS=N_NUEVOS)

# =============================================================== 9. mayorías absolutas en 2023
MA = M[M.absoluta.notna()].copy()
MA['absoluta'] = MA.absoluta.astype(str) == 'True'
N_MA, N_MA_ABS = len(MA), int(MA.absoluta.sum())
PCT_MA = 100 * N_MA_ABS / N_MA
TRA = [(250, 1000, 'De 251 a 1.000'), (1000, 5000, 'De 1.000 a 5.000'), (5000, 20000, 'De 5.000 a 20.000'), (20000, 100000, 'De 20.000 a 100.000'), (100000, 10 ** 8, 'Más de 100.000')]
TA = [(et, len(g), 100 * g.absoluta.mean()) for lo, hi, et in TRA for g in [MA[(MA.pob22 > lo) & (MA.pob22 <= hi)]]]
G20A = MA[MA.pob22 > 20000]
PCT20A = 100 * G20A.absoluta.mean()
FA = MA[MA.absoluta].mayor_fam.value_counts()
CAPS = [c for c in R.CAPITALES if c in MA.index]
CAP_ABS = [nom(c) for c in CAPS if MA.at[c, 'absoluta']]
N_EMP_R = int(MA.empate_reparto.astype(str).eq('True').sum())
# Empates en el último concejal según el fichero oficial de Interior (04202305_MUNI, ficheros 05 y 06), contados el 14-12-2026:
# 18 empates de cociente, que la ley resuelve a favor de la lista con más votos (art. 163.1.d), y 9 empates a votos, que se sortean.
EMP_OF_VOTOS, EMP_OF_SORTEO = 18, 9
POP9 = {c: ['Mayoría absoluta' if r.absoluta else 'Sin mayoría absoluta', filas_listas(c)] for c, r in MA.iterrows()}
D9 = {'M23': {'m': {'colores': {c: COLF.get(r.mayor_fam, 'var(--otros)') for c, r in MA[MA.absoluta].iterrows()}, 'pop': POP9,
                    'etiqueta': 'Ayuntamientos con mayoría absoluta de una lista tras las municipales de 2023'}}}
g9b = figura('Cuanto más pequeño, más mayorías absolutas', 'Porcentaje de ayuntamientos donde una lista sacó más de la mitad de los concejales en 2023, por tamaño del municipio',
             barras([(et, pc, 'var(--fg)', f'{p1(pc)} %') for et, k, pc in TA], 100, 'Mayorías absolutas por tamaño', W=640, ml=190),
             FUENTE_M23 + ' Reparto con la ley D\'Hondt y la barrera del 5 %. Municipios de más de 250 habitantes.',
             tabla=(['Habitantes', 'Ayuntamientos', 'Con mayoría absoluta'], [[et, n(k), p1(pc) + ' %'] for et, k, pc in TA]))
g9m = figura('Quién tiene la mayoría absoluta', 'Del color de la lista que sacó más de la mitad de los concejales en mayo de 2023; en gris claro, ayuntamientos sin mayoría absoluta y municipios de listas abiertas. Pasa el dedo o el ratón para ver los votos, el porcentaje y los concejales de cada lista',
             mapa23m.caja('m'), FUENTE_M23,
             leyenda=[(NOMF[k], COLF[k]) for k in FA.index[:7]],
             tabla=(['Partido', 'Ayuntamientos con mayoría absoluta'], [[NOMF[k], n(int(v))] for k, v in FA.items()]))
T9 = f'Tres de cada cuatro ayuntamientos tienen una lista con mayoría absoluta'
assert 72 <= PCT_MA <= 78
K9 = (f'Fue el resultado de las municipales de 2023 en el {p1(PCT_MA)} % de los municipios de más de 250 habitantes. En los de más de 20.000, '
      f'solo en el {p1(PCT20A)} %: en las ciudades, el alcalde suele depender de un pacto.')
C9 = f'''
<p data-tipo="dato">En las municipales de mayo de 2023, una sola lista sacó más de la mitad de los concejales en {n(N_MA_ABS)} de los {n(N_MA)} municipios de más de 250 habitantes, el {p1(PCT_MA)} %. Allí el alcalde no dependió de ningún pacto. Es el reparto que sale de aplicar a los votos de cada lista la ley D'Hondt con la barrera del 5 %, como manda la <a href="{LOREG}">Ley Electoral</a> (arts. 163 y 180).</p>
<p data-tipo="dato">La proporción baja con el tamaño. En los municipios de 251 a 1.000 habitantes, que eligen siete concejales, hubo mayoría absoluta en el {p1(TA[0][2])} %. En los de más de 20.000, en el {p1(PCT20A)} %.</p>
{g9b}
<p data-tipo="dato">El PP sumó {n(int(FA.get('PP', 0)))} mayorías absolutas y el PSOE, {n(int(FA.get('PSOE', 0)))}. Entre las capitales de provincia, hubo una lista con mayoría absoluta en {len(CAP_ABS)}: {", ".join(CAP_ABS[:-1])} y {CAP_ABS[-1]}.</p>
{g9m}
<p data-tipo="contexto">Una mayoría absoluta en mayo no garantiza toda la legislatura: hay mociones de censura, tránsfugas y concejales que dejan el grupo. Esta pieza cuenta el reparto del día de las elecciones, calculado con los votos por mesa de Interior; según el fichero oficial, en {EMP_OF_VOTOS + EMP_OF_SORTEO} municipios el último concejal quedó empatado en el cociente. En {EMP_OF_VOTOS} fue para la lista con más votos, como manda la ley, y en {EMP_OF_SORTEO} se sorteó entre dos listas con los mismos votos. En esos nueve, nuestro reparto puede no coincidir con el oficial. En los municipios de 250 habitantes o menos se vota a personas, con listas abiertas, y no entran.</p>
'''
Q9 = [('¿Cuántos ayuntamientos tienen mayoría absoluta?',
       f'Tras las municipales de 2023, {n(N_MA_ABS)} de los {n(N_MA)} municipios de más de 250 habitantes, el {p1(PCT_MA)} %, tuvieron una lista con más de la mitad de los concejales.'),
      ('¿Qué pasa si nadie tiene mayoría absoluta en un ayuntamiento?', 'Los concejales votan al alcalde entre los cabezas de lista. Si ninguno tiene la mayoría absoluta, es alcalde el cabeza de la lista más votada.')]
F9 = ('Ministerio del Interior: municipales del 28-5-2023, por mesa, con todas las candidaturas. Concejales por municipio: escala del art. 179 de la Ley Electoral con el padrón '
      'del INE a 1-1-2022. Reparto: ley D\'Hondt entre las listas con al menos el 5 % de los votos válidos (candidaturas y blancos). Script: actualidad/src/resumenes/municipales_23m.py.')
CIF['mayorias'] = dict(TA0=TA[0][2], N_MA=N_MA, N_MA_ABS=N_MA_ABS, PCT_MA=PCT_MA, PCT20A=PCT20A, N_EMP_R=N_EMP_R, EMP_OF=EMP_OF_VOTOS + EMP_OF_SORTEO, EMP_OF_VOTOS=EMP_OF_VOTOS, EMP_OF_SORTEO=EMP_OF_SORTEO, CAP_ABS=len(CAP_ABS), **{f'FA_{k}': int(v) for k, v in FA.items()})

# =============================================================== escribir
PIEZAS = [
    ('participacion-municipales-pueblos-ciudades-23m', 'Municipales y generales', T1, K1, C1, Q1, F1, js(D1), mapa23m.ESTILO),
    ('municipios-una-sola-lista-23m', 'Municipios sin elección', T2, K2, C2, Q2, F2, js(D2), mapa23m.ESTILO),
    ('municipios-psoe-municipales-pp-29n-23m', 'Del PSOE al PP', T3, K3, C3t, Q3, F3, js(D3), mapa23m.ESTILO),
    ('listas-abiertas-pueblos-23m', 'Listas abiertas', T4, K4, C4, Q4, F4, js(D4), mapa23m.ESTILO),
    ('comunidades-quien-gano-29n-23m', 'Las doce del 23-M', T5, K5, C5, Q5, F5, js29(D5), mapa29n.ESTILO),
    ('asamblea-madrid-143-diputados-23m', 'La Asamblea de Madrid', T6, K6, C6, Q6, F6, '', ''),
    ('calendario-elecciones-mayo-2027-23m', 'El calendario del 23-M', T7, K7, C7, Q7, F7, '', ESTILO7),
    ('mas-concejales-madrid-ayuntamientos-23m', 'Concejales', T8, K8t, C8, Q8, F8, js(D8), mapa23m.ESTILO),
    ('mayorias-absolutas-ayuntamientos-23m', 'Mayorías absolutas', T9, K9, C9, Q9, F9, js(D9), mapa23m.ESTILO),
]
ENL = (f'{L("sucesion-psoe-calendario-23m", "El calendario y la sucesión del PSOE")} · <a href="{ENC_AUT}">Encuestas de las autonómicas</a> · '
       f'<a href="{ENC_MUN}">Encuestas de las municipales</a>')
for slug, corto, t, k, c, q, f, sc, est in PIEZAS:
    pieza(slug, corto, t, k, FECHA, est + c, q, ENL, f, scripts=sc)
(DATOS / 'municipales_23m.json').write_text(json.dumps({'variables': CIF, 'titulos': {s: [t, k] for s, _, t, k, *_ in PIEZAS}}, ensure_ascii=False, indent=1, default=float), encoding='utf-8')
for s, _, t, k, *_ in PIEZAS:
    print(f'\n{s}\n  {t}\n  {k}')
print(json.dumps(CIF, ensure_ascii=False, default=float, indent=0)[:3000])
