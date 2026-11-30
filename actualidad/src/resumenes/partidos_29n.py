"""«Los partidos del 29N» (pieza de domingo, 29-11-2026, día de las elecciones generales y de la jornada 14 de LaLiga).

Las cuatro ciudades que juegan en casa el domingo 29 (Valencia, A Coruña, Vigo y Donostia), según el horario oficial de LaLiga.
Cifras: municipio (generales-2026/descargas/municipios.csv) y secciones (generales-2026/descargas/secciones.csv, más votado de
cada sección lista a lista) de las generales de noviembre de 2019 y julio de 2023; barrios de data/barrios/secciones_barrio.csv
(OpenStreetMap). Mestalla está en la sección 4625006008 (Mestalla, el Pla del Real), Riazor en la 1503005014 (Riazor) y el
estadio de la Real Sociedad en la 2006906016, que OpenStreetMap sitúa en Aiete, por sus coordenadas sobre los polígonos de
data/barrios/geo. Vigo no tiene barrios en nuestro mapa. Sin cifras de encuestas: rige la veda hasta que cierren los colegios (LOREG 69.7).
Uso, desde la raíz: python3 actualidad/src/resumenes/partidos_29n.py
"""
import json

import pandas as pd

from comun import BASE, COLOR, RAIZ, barras, figura, n, pieza

A = BASE + 'actualidad/'
E, E0 = '2023_07', '2019_11'
p = lambda v: n(v, 1)
P = ['PP', 'PSOE', 'SUMAR', 'VOX', 'BNG', 'BILDU', 'PNV']
ETQ = {'PP': 'PP', 'PSOE': 'PSOE', 'SUMAR': 'Sumar', 'VOX': 'Vox', 'BNG': 'BNG', 'BILDU': 'EH Bildu', 'PNV': 'PNV', 'EMPATE': 'empate'}
ETQ0 = dict(ETQ, SUMAR='Unidas Podemos')  # Sumar no existía en 2019
COLP = {'PP': COLOR['PP'], 'PSOE': COLOR['PSOE'], 'SUMAR': COLOR['Sumar'], 'VOX': COLOR['Vox'], 'BNG': COLOR['BNG'], 'BILDU': COLOR['EH Bildu'], 'PNV': COLOR['PNV']}
CIUDADES = [('46250', 'Valencia', 'valencia/valencia', 'Valencia-Osasuna', '14.00', 'Osasuna', '31201', 'Pamplona'),
            ('15030', 'A Coruña', 'a-coruna/a-coruna', 'Deportivo-Barcelona', '16.15', 'Barcelona', '08019', 'Barcelona'),
            ('36057', 'Vigo', 'pontevedra/vigo', 'Celta-Villarreal', '18.30', 'Villarreal', '12135', 'Vila-real'),
            ('20069', 'Donostia-San Sebastián', 'gipuzkoa/donostia-san-sebastian', 'Real Sociedad-Sevilla', '21.00', 'Sevilla', '41091', 'Sevilla')]

mu = pd.read_csv(RAIZ / 'generales-2026/descargas/municipios.csv', dtype={'mun_code': str})
d = pd.read_csv(RAIZ / 'generales-2026/descargas/secciones.csv', dtype={'tract_code': str, 'mun_code': str})
d = d[d[f'{E}_PP'].notna()]
bar = pd.read_csv(RAIZ / 'data/barrios/secciones_barrio.csv', dtype=str)[['tract_code', 'barrio', 'distrito']]
d = d.merge(bar, on='tract_code', how='left')


def cuota(s, k, e=E):
    return (s[f'{e}_{k}'] * s[f'{e}_votantes']).sum() / s[f'{e}_votantes'].sum() * 100


def ciudad(cod):
    r = mu[mu.mun_code == cod].iloc[0]
    s = d[d.mun_code == cod]
    out = {'pob': int(r['poblacion']), 'nsec': len(s)}
    for e in (E0, E):
        out[e] = {**{k: float(r[f'{e}_{k}']) * 100 for k in P}, 'gana': r[f'{e}_gana'], 'part': float(r[f'{e}_part']) * 100,
                  'vPP': int(r[f'{e}_vPP']), 'vPSOE': int(r[f'{e}_vPSOE']), 'secc': {k: int(c) for k, c in s[f'{e}_gana'].value_counts().items()}}
    return out


C = {cod: ciudad(cod) for cod, *_ in CIUDADES}
V, CO, VI, DO = C['46250'], C['15030'], C['36057'], C['20069']
GAN = {cod: (C[cod][E0]['gana'], C[cod][E]['gana']) for cod in C}
assert GAN == {'46250': ('PSOE', 'PP'), '15030': ('PSOE', 'PP'), '36057': ('PSOE', 'PSOE'), '20069': ('PNV', 'PSOE')}
CAMBIAN = sum(a != b for a, b in GAN.values())
assert CAMBIAN == 3
assert V[E0]['secc'] == {'PSOE': 350, 'PP': 222, 'SUMAR': 8, 'VOX': 3, 'EMPATE': 2} and V[E]['secc'] == {'PP': 332, 'PSOE': 241, 'SUMAR': 15, 'EMPATE': 3}
assert CO[E0]['secc'] == {'PSOE': 142, 'PP': 43, 'EMPATE': 1} and CO[E]['secc'] == {'PP': 129, 'PSOE': 54, 'EMPATE': 3}
assert VI[E0]['secc'] == {'PSOE': 213, 'PP': 27, 'SUMAR': 1} and VI[E]['secc'] == {'PSOE': 181, 'PP': 59, 'EMPATE': 1}
assert DO[E0]['secc'] == {'PNV': 99, 'PSOE': 24, 'BILDU': 14, 'SUMAR': 5, 'EMPATE': 1} and DO[E]['secc'] == {'PSOE': 61, 'BILDU': 39, 'PNV': 29, 'PP': 12, 'EMPATE': 3}
assert round(V[E0]['PP'], 1) == 24.4 and round(V[E0]['PSOE'], 1) == 24.8 and round(V[E]['PP'], 1) == 36.5 and round(V[E]['PSOE'], 1) == 29.5
assert (V[E0]['vPSOE'] - V[E0]['vPP']) == 1583
assert round(CO[E]['PP'], 1) == 39.9 and round(CO[E]['PSOE'], 1) == 31.0 and round(CO[E0]['PP'], 1) == 27.4
assert round(VI[E]['PSOE'], 1) == 37.3 and round(VI[E]['PP'], 1) == 31.4 and round(VI[E0]['PP'], 1) == 22.4
assert round(DO[E0]['PNV'], 1) == 30.3 and round(DO[E]['PNV'], 1) == 21.3 and round(DO[E]['PSOE'], 1) == 25.0 and round(DO[E]['BILDU'], 1) == 21.8

# Estadios
EST = {'46250': '4625006008', '15030': '1503005014', '20069': '2006906016'}
for cod, sec, bb in (('46250', EST['46250'], 'Mestalla'), ('15030', EST['15030'], 'Riazor'), ('20069', EST['20069'], 'Aiete')):
    assert d.loc[d.tract_code == sec, 'barrio'].item() == bb


def barrio(cod, b):
    s = d[(d.mun_code == cod) & (d.barrio == b)]
    return {**{k: cuota(s, k) for k in P}, 'n': len(s), 'gana': {k: int(c) for k, c in s[f'{E}_gana'].value_counts().items()},
            'gana0': {k: int(c) for k, c in s[f'{E0}_gana'].value_counts().items()}}


ME, RI, AI = barrio('46250', 'Mestalla'), barrio('15030', 'Riazor'), barrio('20069', 'Aiete')
assert ME['n'] == 10 and ME['gana'] == {'PP': 10} and round(ME['PP'], 1) == 49.9
assert RI['n'] == 2 and RI['gana'] == {'PP': 2} and RI['gana0'] == {'PP': 2} and round(RI['PP'], 1) == 53.7
assert AI['n'] == 10 and AI['gana0'] == {'PNV': 10} and AI['gana'] == {'PNV': 4, 'PSOE': 3, 'BILDU': 1, 'PP': 1, 'EMPATE': 1} and round(AI['PNV'], 1) == 24.8

# Los visitantes
VIS = {}
for *_, vcod, vnom in CIUDADES:
    r = mu[mu.mun_code == vcod].iloc[0]
    VIS[vcod] = {'gana': r[f'{E}_gana'], 'PP': float(r[f'{E}_PP']) * 100, 'PSOE': float(r[f'{E}_PSOE']) * 100}
assert {k: v['gana'] for k, v in VIS.items()} == {'31201': 'PSOE', '08019': 'PSOE', '12135': 'PSOE', '41091': 'PP'}
assert round(VIS['12135']['PSOE'], 1) == 33.4 and round(VIS['12135']['PP'], 1) == 32.3

# --- Gráficos ---
claro = lambda c: f'color-mix(in srgb, {c} 45%, var(--bg))'
NOMC = {cod: nom for cod, nom, *_ in CIUDADES}
CORTO = {'46250': 'Valencia', '15030': 'A Coruña', '36057': 'Vigo', '20069': 'Donostia'}


def filas_sec(cod):
    out = []
    for e, t, f in ((E0, '2019', claro), (E, '2023', lambda x: x)):
        g = C[cod][e]['gana']
        out.append((f'{CORTO[cod]} · {t}', C[cod][e]['secc'][g] / C[cod]['nsec'] * 100, f(COLP[g]),
                    f'{ETQ[g]} {C[cod][e]["secc"][g]}/{C[cod]["nsec"]}'))
    return out


g_sec = figura(f'{CAMBIAN} de las 4 ciudades que juegan en casa cambiaron de ganador entre 2019 y 2023',
               'Secciones censales que ganó el partido más votado de cada ciudad, en % del total, en noviembre de 2019 y en julio de 2023',
               barras([f for cod in C for f in filas_sec(cod)], 100, 'Secciones ganadas por el partido más votado de cada ciudad', W=420, ml=110),
               'Fuente: Ministerio del Interior, generales por sección censal; más votado de cada sección lista a lista. El color es el del partido más votado en la ciudad ese año.',
               [('PSOE', COLOR['PSOE']), ('PP', COLOR['PP']), ('PNV', COLOR['PNV'])],
               (['Ciudad', 'Secciones', 'Más votado en 2019', 'Secciones por partido en 2019', 'Más votado en 2023', 'Secciones por partido en 2023'],
                [[NOMC[cod], str(C[cod]['nsec']), ETQ[C[cod][E0]['gana']], ', '.join(f'{ETQ0[k]} {v}' for k, v in C[cod][E0]['secc'].items()),
                  ETQ[C[cod][E]['gana']], ', '.join(f'{ETQ[k]} {v}' for k, v in C[cod][E]['secc'].items())] for cod in C]))

g_don = figura(f'En Donostia, el PNV pasó de ganar en {DO[E0]["secc"]["PNV"]} secciones a ganar en {DO[E]["secc"]["PNV"]}',
               f'Secciones censales de Donostia-San Sebastián según el partido más votado, en noviembre de 2019 y en julio de 2023 (de {DO["nsec"]})',
               barras([(f'{(ETQ0 if e == E0 else ETQ)[k]} · {t}', DO[e]['secc'].get(k, 0), f(COLP[k]), str(DO[e]['secc'].get(k, 0)))
                       for k in ('PNV', 'PSOE', 'BILDU', 'PP', 'SUMAR') for e, t, f in ((E0, '2019', claro), (E, '2023', lambda x: x))],
                      100, 'Secciones ganadas por cada partido en Donostia', W=420, ml=150),
               'Fuente: Ministerio del Interior, más votado de cada sección lista a lista. En 2019, Unidas Podemos; en 2023, Sumar. Hubo además un empate en 2019 y tres en 2023.',
               [('2019', claro(COLOR['PNV'])), ('2023', COLOR['PNV'])])

L = lambda slug, t: f'<a href="{A}{slug}/">{t}</a>'
M = lambda ruta, t: f'<a href="{BASE}municipio/{ruta}/">{t}</a>'
LALIGA = 'https://www.laliga.com/noticias/horarios-de-la-decimocuarta-jornada-de-laliga-ea-sports-2026-27'
RES = f'{BASE}elecciones/resultados-elecciones-generales-2026/'

cuerpo = f'''<div style="margin-top:1.4rem"></div>
<p data-tipo="contexto">Hoy se vota en las elecciones generales del 29N, y también se juega al fútbol. La jornada 14 de LaLiga tiene cuatro partidos este domingo, según el horario oficial de <a href="{LALIGA}">LaLiga</a>: el Valencia-Osasuna a las 14.00, el Deportivo-Barcelona a las 16.15, el Celta-Villarreal a las 18.30 y el Real Sociedad-Sevilla a las 21.00, cuando cierran los últimos colegios, los de Canarias. Las cuatro ciudades que juegan en casa votaron así en las dos últimas generales.</p>
<p data-tipo="dato">De las cuatro, <strong>tres cambiaron de ganador entre 2019 y 2023</strong>. {M('valencia/valencia', 'Valencia')} y {M('a-coruna/a-coruna', 'A Coruña')} pasaron del PSOE al PP, y {M('gipuzkoa/donostia-san-sebastian', 'Donostia')}, del PNV al PSOE. Solo {M('pontevedra/vigo', 'Vigo')} siguió con el mismo, el PSOE. Son datos de las elecciones pasadas: hoy rige la veda hasta que cierren los colegios y esta pieza no lleva ninguna encuesta.</p>
{g_sec}

<h2>Valencia y A Coruña, del PSOE al PP</h2>
<p data-tipo="dato">En Valencia, en noviembre de 2019, el PSOE ganó al PP por {n(V[E0]['vPSOE'] - V[E0]['vPP'])} votos: {p(V[E0]['PSOE'])} % frente a {p(V[E0]['PP'])} %. En 2023, el PP sacó el {p(V[E]['PP'])} % y el PSOE, el {p(V[E]['PSOE'])} %. Sección a sección, el PSOE pasó de ganar en {V[E0]['secc']['PSOE']} de las {V['nsec']} a ganar en {V[E]['secc']['PSOE']}, y el PP, de {V[E0]['secc']['PP']} a {V[E]['secc']['PP']}. En el barrio de Mestalla, el del estadio, el PP ganó las {ME['n']} secciones en las dos elecciones, con el {p(ME['PP'])} % en 2023, como contamos en {L('valencia-madrid-mestalla-barrios-29n', 'Mestalla y el Bernabéu en las urnas')}.</p>
<p data-tipo="dato">En A Coruña, el PP subió del {p(CO[E0]['PP'])} % al {p(CO[E]['PP'])} %, y el PSOE se quedó en el {p(CO[E]['PSOE'])} %. El PSOE había ganado en {CO[E0]['secc']['PSOE']} de las {CO['nsec']} secciones en 2019; en 2023, en {CO[E]['secc']['PSOE']}. El PP pasó de {CO[E0]['secc']['PP']} a {CO[E]['secc']['PP']}. Riazor está en un barrio de solo {RI['n']} secciones, y el PP ganó las dos en 2019 y en 2023, con el {p(RI['PP'])} % la última vez. El Barcelona, el visitante, viene de una ciudad donde el PSOE fue el más votado en 2023, con el {p(VIS['08019']['PSOE'])} %.</p>

<h2>Vigo, el que no cambió</h2>
<p data-tipo="dato">Vigo es la única de las cuatro donde ganó el mismo partido en 2019 y en 2023: el PSOE, con el {p(VI[E]['PSOE'])} % la última vez. Pero el PP también subió allí, del {p(VI[E0]['PP'])} % al {p(VI[E]['PP'])} %, y pasó de ganar en {VI[E0]['secc']['PP']} de las {VI['nsec']} secciones a ganar en {VI[E]['secc']['PP']}. El PSOE, en {VI[E]['secc']['PSOE']}. El Villarreal llega de Vila-real, donde el PSOE ganó al PP por poco en 2023: {p(VIS['12135']['PSOE'])} % frente a {p(VIS['12135']['PP'])} %.</p>

<h2>Donostia, del PNV al PSOE</h2>
<p data-tipo="dato">El cambio más grande, sección a sección, fue el de Donostia. En noviembre de 2019, el PNV fue el más votado en la ciudad, con el {p(DO[E0]['PNV'])} %, y en {DO[E0]['secc']['PNV']} de sus {DO['nsec']} secciones. En 2023 bajó al {p(DO[E]['PNV'])} % y ganó en {DO[E]['secc']['PNV']}. El más votado fue el PSOE, con el {p(DO[E]['PSOE'])} % y {DO[E]['secc']['PSOE']} secciones, y EH Bildu sacó el {p(DO[E]['BILDU'])} % y ganó en {DO[E]['secc']['BILDU']}. Cómo se repartió el voto entre Bilbao y Donostia lo contamos en {L('derbi-vasco-bilbao-donostia-29n', 'el derbi vasco en las urnas')}.</p>
{g_don}
<p data-tipo="dato">El estadio de la Real Sociedad está en una sección que OpenStreetMap sitúa en Aiete. Allí se ve el mismo cambio: en 2019, el PNV ganó las {AI['n']} secciones del barrio; en 2023, {AI['gana']['PNV']}, y el PSOE, {AI['gana']['PSOE']}.</p>

<h2>Lo que estos datos no dicen</h2>
<p data-tipo="contexto">Las cifras son de las generales de 2019 y de 2023. Hoy no hay encuestas que mirar: la veda dura hasta que cierren los colegios. Unidas Podemos en 2019 y Sumar en 2023 no son la misma candidatura. Y el fútbol no vota: la afición de cada equipo no vive solo junto a su estadio, y nada de esto dice cómo vota cada una.</p>
<p data-tipo="contexto">Los colegios cierran a las 20.00, hora local, y los resultados de cada municipio, también de estas cuatro ciudades, estarán en <a href="{RES}">los resultados de las elecciones generales 2026</a> en cuanto Interior empiece a darlos. Lo que hay que saber para votar está en {L('como-votar-elecciones-generales-29n', 'cómo votar el 29N')}, y la hora de los primeros datos, en {L('a-que-hora-resultados-elecciones-generales-29n', 'a qué hora se sabrán los resultados')}.</p>
'''

preguntas = [
    ('¿Qué partidos de LaLiga se juegan el día de las elecciones del 29N?', 'Valencia-Osasuna (14.00), Deportivo-Barcelona (16.15), Celta-Villarreal (18.30) y Real Sociedad-Sevilla (21.00), según el horario oficial de LaLiga.'),
    ('¿Quién ganó las generales de 2023 en Valencia, A Coruña, Vigo y Donostia?',
     f'El PP en Valencia ({p(V[E]["PP"])} %) y en A Coruña ({p(CO[E]["PP"])} %), y el PSOE en Vigo ({p(VI[E]["PSOE"])} %) y en Donostia ({p(DO[E]["PSOE"])} %).'),
    ('¿Cuántas secciones ganó el PNV en Donostia?', f'En noviembre de 2019, {DO[E0]["secc"]["PNV"]} de {DO["nsec"]}; en julio de 2023, {DO[E]["secc"]["PNV"]}.'),
]
enlaces = (f'<a href="{RES}">Resultados de las elecciones generales 2026</a> · {L("valencia-madrid-mestalla-barrios-29n", "Mestalla y el Bernabéu en las urnas")} · '
           f'{L("derbi-vasco-bilbao-donostia-29n", "El derbi vasco en las urnas")} · {L("real-madrid-alaves-chamartin-vitoria-29n", "Real Madrid-Alavés en las urnas")}')
foot = ('Datos: Ministerio del Interior, generales de noviembre de 2019 y julio de 2023 por municipio y por sección censal; INE, padrón municipal de 2023; barrios de OpenStreetMap. '
        'Cálculo: actualidad/src/resumenes/partidos_29n.py.')

TIT = (f'Fútbol el 29N: {CAMBIAN} de las 4 ciudades que juegan hoy en casa cambiaron de ganador entre 2019 y 2023, y en Donostia el PNV pasó de '
       f'{DO[E0]["secc"]["PNV"]} secciones a {DO[E]["secc"]["PNV"]}')
DEK = ('Valencia, A Coruña, Vigo y Donostia juegan en casa el día de las elecciones generales. Valencia y A Coruña pasaron del PSOE al PP, Donostia del PNV al PSOE '
       'y Vigo siguió con el PSOE.')
r1 = lambda x: round(float(x), 4)
DATOS = {'C': {cod: {'nsec': c['nsec'], 'pob': c['pob'], **{e: {k: (r1(x) if isinstance(x, float) else x) for k, x in c[e].items()} for e in (E0, E)}} for cod, c in C.items()},
         'CAMBIAN': CAMBIAN, 'ME': {k: (r1(x) if isinstance(x, float) else x) for k, x in ME.items()}, 'RI': {k: (r1(x) if isinstance(x, float) else x) for k, x in RI.items()},
         'AI': {k: (r1(x) if isinstance(x, float) else x) for k, x in AI.items()}, 'VIS': {k: {kk: (r1(x) if isinstance(x, float) else x) for kk, x in v.items()} for k, v in VIS.items()}}
datos_js = '<script>const D=' + json.dumps(DATOS, ensure_ascii=False, separators=(',', ':')) + ';</script>\n'
if __name__ == '__main__':
    print(TIT)
    print(DEK)
    pieza('partidos-29n-valencia-coruna-vigo-donostia', 'Los partidos del 29N', TIT, DEK, '29 de noviembre de 2026', cuerpo, preguntas, enlaces, foot, datos_js)
