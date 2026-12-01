"""Sánchez se va con 116 diputados: los resultados del PSOE el 29N frente a su historia (Nacho, 1-12-2026 8:14: «De la 1 a la 3,
con citas, mapa, doblemente chequeado todo»).

Datos:
- 2026: escrutinio provisional de Interior (resultados_29n), sin el voto exterior, que se cuenta el 4 de diciembre.
- 2023 por provincia: resultados_29n.PR23 (sin el voto exterior, como 2026) para votos y %; diputados por provincia de 2023 con
  el reparto de src/voto_util.py sobre agregados.json (con el voto exterior), que da los 121 oficiales (se comprueba abajo).
- Votos y % nacionales de 1982 a 2023: agregados.json (microdatos de Interior, con el voto exterior), comprobados contra la tabla
  de resultados de la Wikipedia en español e inglés (1-12-2026).
- Diputados de 1977 a 2011: tabla de resultados del PSOE de la Wikipedia en español y en inglés (las dos dan lo mismo, 1-12-2026);
  de 2015 a 2023, voto_util.OFICIALES (Interior).
Uso, desde la raíz: python3 actualidad/src/resumenes/sanchez_116_diputados_29n.py
"""
import collections
import json
import sys

import resultados_29n as R
import mapa29n
from comun import BASE, POP_ESTILO, POP_JS, RAIZ, barras, figura, mapa_provincias, n, pieza

sys.path.insert(0, str(RAIZ / 'src'))
import voto_util as V  # noqa: E402

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
SLUG = 'sanchez-116-diputados-psoe-29n'
NP = R.PROV_NOMBRE

U_LIBERAL = 'https://www.elliberal.cat/2026/11/30/dimision-de-pedro-sanchez-discurso-integro-de-dimision-de-pedro-sanchez-illa-se-descarta-como-presidente-de-la-gestora/'
U_ES = 'https://www.elespanol.com/espana/politica/20261130/pedro-sanchez-dimite-secretario-general-psoe-perder-elecciones/1003744477699_0.html'
U_WIKI = 'https://es.wikipedia.org/wiki/Partido_Socialista_Obrero_Espa%C3%B1ol#Resultados_electorales'

# ---------------------------------------------------------------- historia
DIP_ANTES = {'1977': 118, '1979': 121, '1982': 202, '1986': 184, '1989': 175, '1993': 159, '1996': 141, '2000': 125,
             '2004': 164, '2008': 169, '2011': 110}
CLAVE = {'2015_12': '2015', '2016_06': '2016', '2019_04': 'abr. 2019', '2019_11': 'nov. 2019', '2023_07': '2023'}
DIP = dict(DIP_ANTES)
for k, e in CLAVE.items():
    DIP[e] = V.OFICIALES[k]['PSOE']
assert [DIP[e] for e in CLAVE.values()] == [90, 85, 123, 120, 121]

AG = json.load(open(RAIZ / 'generales-2026/data/agregados.json'))
VOT, PCT = {}, {}
for y, e in AG.items():
    ps = val = 0
    for r in e['PR'].values():
        val += r['bl'] + sum(x[1] for x in r['c'])
        ps += sum(x[1] for x in r['c'] if x[3] == 'PSOE')
    VOT[y], PCT[y] = ps, 100 * ps / val
# Cifras oficiales de Interior (tabla de la Wikipedia en inglés y español): las que se publican. Los microdatos por mesa de
# agregados.json difieren en unos pocos votos (2015, 2008, 2023); se comprueba que la diferencia es menor de 100 y se usan las oficiales.
VOT_OFICIAL = {'2008_03': 11289335, '2011_11': 7003511, '2015_12': 5545315, '2016_06': 5443846, '2019_04': 7513142, '2019_11': 6792199, '2023_07': 7821718}
for k, v in VOT_OFICIAL.items():
    assert abs(VOT[k] - v) < 100, (k, VOT[k], v)
    VOT[k] = v
assert abs(VOT['2008_03'] - 11289335) < 5 and VOT['2011_11'] == 7003511 and abs(VOT['2023_07'] - 7821718) < 100
assert round(PCT['2011_11'], 2) == 28.76 and round(PCT['2023_07'], 2) == 31.68

# ---------------------------------------------------------------- 2026
PRW = R.W['ambitos']['PR']
D26 = {c: sum(x[2] for x in v['c'] if R.familia(x[0]) == 'PSOE') for c, v in PRW.items()}
PSOE = sum(D26.values())
assert PSOE == 116
D23 = {}
for c, r in AG['2023_07']['PR'].items():
    vot = {x[0]: x[1] for x in r['c']}
    esc, _ = V.reparto(vot, r['bl'] + sum(vot.values()), V.ESC_HIST['2023_07'][c])
    D23[c] = sum(k for l, k in esc.items() if any(x[0] == l and x[3] == 'PSOE' for x in r['c']))
assert sum(D23.values()) == DIP['2023'] == 121

V26, VAL26 = int(R.PR26['PSOE'].sum()), int(R.PR26['validos'].sum())
V23, VAL23 = int(R.PR23['PSOE'].sum()), int(R.PR23['validos'].sum())
P26, P23 = 100 * V26 / VAL26, 100 * V23 / VAL23
assert V26 == 8168941 and V23 == 7762316
PART26 = 100 * R.PR26['votantes'].sum() / R.PR26['censo'].sum()
PART23 = 100 * R.PR23['votantes'].sum() / R.PR23['censo'].sum()
# votos: el mejor del PSOE desde 2008 (2026 sin el voto exterior; aun así, más que todos los de 2011 a 2023 con él)
assert V26 > max(VOT[k] for k in ('2011_11', '2015_12', '2016_06', '2019_04', '2019_11', '2023_07')) and V26 < VOT['2008_03']
# porcentaje: Sánchez, 22,0 / 22,6 / 28,7 / 28,0 / 31,7 / 28,9: el segundo mejor de sus seis generales
SAN_PCT = {CLAVE[k]: PCT[k] for k in CLAVE} | {'2026': P26}
assert sorted(SAN_PCT, key=lambda e: -SAN_PCT[e])[:2] == ['2023', '2026']
SAN_DIP = {e: DIP[e] for e in CLAVE.values()} | {'2026': PSOE}
assert sorted(SAN_DIP.values(), reverse=True).index(PSOE) == 3   # cuarto de seis: 123, 121, 120, 116, 90, 85

DP = {c: 100 * R.PR26.at[c, 'PSOE'] / R.PR26.at[c, 'validos'] - 100 * R.PR23.at[c, 'PSOE'] / R.PR23.at[c, 'validos'] for c in D26}
SUBE = sorted([c for c in DP if DP[c] > 0], key=lambda c: -DP[c])
BAJA = sorted([c for c in DP if DP[c] < 0], key=lambda c: DP[c])
MAS_VOTOS = [c for c in D26 if R.PR26.at[c, 'PSOE'] > R.PR23.at[c, 'PSOE']]
PIERDE = {c: D23[c] - D26[c] for c in D26 if D26[c] < D23[c]}
GANA = {c: D26[c] - D23[c] for c in D26 if D26[c] > D23[c]}
assert sum(GANA.values()) - sum(PIERDE.values()) == PSOE - 121
assert PIERDE == {'02': 1, '03': 1, '07': 1, '08': 3, '11': 1, '25': 1, '41': 1} and GANA == {'01': 1, '33': 1, '48': 1, '52': 1}
assert len(SUBE) == 19 and len(MAS_VOTOS) == 44 and SUBE[0] == '52' and BAJA[:3] == ['41', '11', '29']
# Melilla: 25,3 % en 2023 y 50,0 % en 2026
assert round(100 * R.PR26.at['52', 'PSOE'] / R.PR26.at['52', 'validos'], 1) == 50.0

lista = lambda cs, f: ', '.join(f(c) for c in cs[:-1]) + ' y ' + f(cs[-1]) if len(cs) > 1 else f(cs[0])
pts = lambda v: p(abs(v))
PP19, PP26 = V.OFICIALES['2019_04']['PP'], sum(x[2] for v in PRW.values() for x in v['c'] if R.familia(x[0]) == 'PP')
assert (PP19, PP26) == (68, 134)

# cifras sueltas del texto, para la verificación
N_PIERDE, N_GANA, N_BCN, N_MENOS, N_SAN, N_PROV = sum(PIERDE.values()), sum(GANA.values()), PIERDE['08'], 121 - PSOE, 6, len(D26)
assert (N_PIERDE, N_GANA, N_BCN, N_MENOS, N_PROV) == (9, 4, 3, 5, 52)
MILLONES = V26 / 1e6
OCHO_MILLONES = 8e6   # cita de Sánchez, «más de 8 millones»
# votos nuevos que faltan (como en voto_exterior_viernes_29n.py): al Frente Amplio para quitarle al PSOE el 7.º de Asturias y al PSOE
# para quitarle al BNG el 8.º de A Coruña
_NOL = {'censo', 'votantes', 'validos', 'candidaturas', 'blancos', 'nulos', 'PP_NAV'}
_vot = lambda c: {k: int(R.PR26.at[c, k]) for k in R.PR26.columns if k not in _NOL and R.PR26.at[c, k] > 0}
FALTA_AST = V.votos_nuevos(_vot('33'), int(R.PR26.at['33', 'validos']), V.ESC_2026['33'], 'FA')
FALTA_COR = V.votos_nuevos(_vot('15'), int(R.PR26.at['15', 'validos']), V.ESC_2026['15'], 'PSOE')
assert (FALTA_AST, FALTA_COR) == (122, 1619)
CON_COR = PSOE + 1
# ---------------------------------------------------------------- gráficos
ORDEN = list(DIP_ANTES) + list(CLAVE.values()) + ['2026']
DIP['2026'] = PSOE
assert sorted(DIP, key=lambda e: DIP[e])[:4] == ['2016', '2015', '2011', '2026']
SANCHEZ = set(CLAVE.values()) | {'2026'}
g_hist = figura(f'{PSOE} diputados: más que en 2011, 2015 y 2016, menos que en las otras {len(ORDEN) - 4} generales',
                'Diputados del PSOE en el Congreso en cada elección general. En color, las seis con Pedro Sánchez de candidato',
                barras([(e, DIP[e], R.col('PSOE') if e in SANCHEZ else 'color-mix(in srgb,var(--psoe) 35%,var(--bg))', None) for e in ORDEN],
                       210, 'Diputados del PSOE en cada elección general desde 1977', W=400, ml=62, alto=22, linea=(176, 'Mayoría absoluta, 176'), separar=True),
                f'Fuente: Ministerio del Interior; de 1977 a 2011, tabla de resultados del PSOE de la <a href="{U_WIKI}">Wikipedia</a>. 2026, escrutinio provisional, sin el voto exterior.',
                leyenda=[('Con Sánchez de candidato', R.col('PSOE')), ('Con otros candidatos', 'color-mix(in srgb,var(--psoe) 35%,var(--bg))')],
                tabla=(['Elección', 'Diputados'], [[e, str(DIP[e])] for e in ORDEN]))

FILS = [(e, SAN_DIP[e], SAN_PCT[e]) for e in list(CLAVE.values()) + ['2026']]
VOTS = {CLAVE[k]: VOT[k] for k in CLAVE} | {'2026': V26}
g_san = figura('Más votos que nunca con Sánchez, menos porcentaje que en 2023',
               'Votos del PSOE en las seis elecciones generales con Pedro Sánchez de candidato, en millones, y su porcentaje de los votos válidos',
               barras([(e, VOTS[e] / 1e6, R.col('PSOE') if e == '2026' else 'color-mix(in srgb,var(--psoe) 45%,var(--bg))',
                        f'{n(VOTS[e] / 1e6, 2)} M · {p(SAN_PCT[e])} %') for e in VOTS],
                      9, 'Votos del PSOE con Sánchez de candidato', ml=62, W=400, alto=26),
               'Fuente: Ministerio del Interior. De 2015 a 2023, con el voto exterior; 2026, escrutinio provisional, sin él.',
               tabla=(['Elección', 'Votos', '% de los válidos', 'Diputados'], [[e, n(VOTS[e]), p(SAN_PCT[e]), str(SAN_DIP[e])] for e in VOTS]))


def tono(c):
    d = DP[c]; t = [2, 4, 6, 8]
    return .2 + .8 * sum(abs(d) >= x for x in t) / len(t)


POPP = {}
for c in D26:
    cab = f'<b>{NP[c]}</b><br>Diputados del PSOE: {D23[c]} en 2023, {D26[c]} el 29N'
    POPP[c] = R.pop_prov(c, cab, filas=6)
g_mapa = figura(f'El PSOE sube en {len(SUBE)} provincias y baja en {len(BAJA)}',
                'Cambio del porcentaje del PSOE entre 2023 y el 29N en cada provincia, en puntos. Pasa el dedo o el ratón por cada provincia para ver sus diputados y los votos, el porcentaje y el cambio de cada candidatura',
                '<div data-pop="prov">' + mapa_provincias({c: R.col('PSOE') if DP[c] > 0 else '#6b6b6b' for c in D26}, {}, 'Cambio del voto al PSOE por provincia',
                                                          opacidad={c: round(tono(c), 2) for c in D26}, claves=True) + '</div>',
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, los dos sin el voto exterior. Tramos: 2, 4, 6 y 8 puntos.',
                leyenda=[('Sube', R.col('PSOE')), ('Baja', '#6b6b6b')],
                tabla=(['Provincia', '% 2023', '% 29N', 'Cambio (puntos)', 'Diputados 2023', 'Diputados 29N'],
                       [[NP[c], p(100 * R.PR23.at[c, 'PSOE'] / R.PR23.at[c, 'validos']), p(100 * R.PR26.at[c, 'PSOE'] / R.PR26.at[c, 'validos']),
                         f'{DP[c]:+.1f}'.replace('.', ',').replace('-', '−'), str(D23[c]), str(D26[c])] for c in sorted(D26, key=lambda c: DP[c])]))
g_mun = figura('El cambio del PSOE, municipio a municipio',
               'Cambio del porcentaje del PSOE entre 2023 y el 29N en cada municipio. Pasa el dedo o el ratón para ver los votos, el porcentaje y el cambio de cada candidatura',
               mapa29n.caja('dpsoe'), 'Fuente: Ministerio del Interior, escrutinio provisional del 29N. Tramos: 2, 4, 6, 8 y 10 puntos; en color, donde sube; en gris, donde baja.')
D = {'POP': {'prov': POPP}, 'M29': {'dpsoe': {'modo': 'dif:PSOE', 'tramos': [2, 4, 6, 8, 10], 'etiqueta': 'Cambio del voto al PSOE por municipio'}}}

# ---------------------------------------------------------------- texto
nomp = lambda c: NP[c]
TITULO = f'Sánchez se va con {PSOE} diputados y la mayor cifra de votos del PSOE desde 2008, pero con menos porcentaje que en 2023'
DEK = (f'El PSOE saca {n(V26)} votos sin contar el exterior, {n(V26 - V23)} más que en 2023, y baja del {p(P23)} al {p(P26)} %. '
       f'Pierde {sum(PIERDE.values())} escaños, tres de ellos en Barcelona, y gana {sum(GANA.values())}.')
cuerpo = f'''<p data-tipo="contexto">Pedro Sánchez anunció el lunes que deja la secretaría general del PSOE, la presidencia de la Internacional Socialista y su escaño por Madrid. «Evidentemente el resultado de las urnas ayer fue inequívoco. Lo dije en mi comparecencia: la izquierda no suma y ha ganado otra mayoría alternativa, y por tanto ignorarlo no es una opción», dijo ante la Ejecutiva, según el discurso íntegro que publicó <a href="{U_LIBERAL}">El Liberal</a>. Seguirá como presidente en funciones hasta la investidura de Alberto Núñez Feijóo, recoge <a href="{U_ES}">El Español</a>.</p>
<p data-tipo="dato">Se va con {PSOE} diputados, cinco menos que en 2023, según el escrutinio provisional de Interior. Es su cuarto resultado de seis generales como candidato: por debajo de los {SAN_DIP["abr. 2019"]} de abril de 2019, los {SAN_DIP["2023"]} de 2023 y los {SAN_DIP["nov. 2019"]} de noviembre de 2019, y por encima de los {SAN_DIP["2015"]} de 2015 y los {SAN_DIP["2016"]} de 2016. En toda la serie desde 1977, el PSOE solo había sacado menos en 2011, 2015 y 2016.</p>
{g_hist}
<h2>Más votos, menos porcentaje</h2>
<p data-tipo="dato">El PSOE tiene {n(V26)} votos sin contar el voto exterior, que se escruta el viernes 4 de diciembre. Son {n(V26 - V23)} más que en 2023 sin el exterior y su mejor cifra desde 2008, cuando sacó {n(VOT["2008_03"])}. Sánchez lo dijo en su despedida: dio las gracias «a los más de 8 millones de españoles y españolas que ayer confiaron en estas siglas».</p>
<p data-tipo="dato">Pero votó mucha más gente. La participación sube del {p(PART23)} al {p(PART26)} % sin el voto exterior, y el PSOE pasa del {p(P23)} al {p(P26)} % de los votos válidos. Con un {p(SAN_PCT["abr. 2019"])} % en abril de 2019 sacó {SAN_DIP["abr. 2019"]} diputados; ahora, con un {p(P26)} %, saca {PSOE}. La diferencia está en el PP: entonces se quedó en {PP19} escaños con los de Navarra Suma, y ahora tiene {PP26} con los de UPN.</p>
{g_san}
<h2>Dónde pierde y dónde gana escaños</h2>
<p data-tipo="dato">El PSOE pierde {sum(PIERDE.values())} diputados: {PIERDE["08"]} en Barcelona y uno en {lista([c for c in sorted(PIERDE, key=nomp) if c != "08"], nomp)}. Gana {sum(GANA.values())}: uno en {lista(sorted(GANA, key=nomp), nomp)}. Cádiz reparte este año un escaño menos que en 2023, que ha pasado a Madrid.</p>
<p data-tipo="dato">Sube en porcentaje en {len(SUBE)} de las 52 provincias y baja en {len(BAJA)}, aunque gana votos en {len(MAS_VOTOS)}. Las mayores caídas: {lista(BAJA[:5], lambda c: f"{NP[c]} ({pts(DP[c])} puntos)")}. La mayor subida es la de Melilla, donde pasa del {p(100 * R.PR23.at["52", "PSOE"] / R.PR23.at["52", "validos"])} al {p(100 * R.PR26.at["52", "PSOE"] / R.PR26.at["52", "validos"])} % y gana el escaño; después vienen {lista(SUBE[1:4], lambda c: f"{NP[c]} ({pts(DP[c])} puntos)")}.</p>
{g_mapa}
{g_mun}
<h2>Lo que queda por contar</h2>
<p data-tipo="contexto">Los {PSOE} diputados aún pueden moverse. El viernes se cuentan los votos del exterior y el PSOE se juega dos escaños: el séptimo de Asturias, que el Frente Amplio tiene a {n(FALTA_AST)} votos, y el último de A Coruña, para el que le faltan {n(FALTA_COR)} votos para quitarle al BNG. Si el exterior votara como en 2023, el PSOE ganaría el de A Coruña y acabaría con {CON_COR}; lo explicamos en {L("voto-exterior-escanos-viernes-29n", "los escaños que se juegan el viernes")}.</p>
<p data-tipo="contexto">El partido queda en manos de una gestora hasta un congreso extraordinario que se celebrará después de las autonómicas y municipales de mayo y antes del verano, según <a href="{U_ES}">El Español</a>. Esa gestora decidirá qué hace el PSOE en la investidura de Feijóo: {L("abstencion-psoe-investidura-feijoo-29n", "con su abstención, Feijóo saldría elegido aunque Vox votara en contra")}. «Desde hoy soy uno más, un militante más que trabajará con lealtad donde sea requerido y sin pedir nada a cambio», cerró Sánchez, según <a href="{U_LIBERAL}">El Liberal</a>.</p>
'''
preguntas = [('¿Cuántos diputados ha sacado el PSOE el 29N?',
              f'{PSOE}, cinco menos que en 2023, según el escrutinio provisional de Interior, sin el voto exterior, que se cuenta el 4 de diciembre y puede mover algún escaño.'),
             ('¿Ha perdido votos el PSOE?',
              f'No: tiene {n(V26)} votos sin el exterior, {n(V26 - V23)} más que en 2023. Pero votó mucha más gente y su porcentaje baja del {p(P23)} al {p(P26)} %.'),
             ('¿Cuál es el peor resultado del PSOE en unas generales?',
              f'Desde 1977, el de 2016, con {DIP["2016"]} diputados; después, 2015 ({DIP["2015"]}) y 2011 ({DIP["2011"]}). Los {PSOE} del 29N son el cuarto peor.')]
enlaces = f'{L("abstencion-psoe-investidura-feijoo-29n", "La abstención del PSOE y la investidura")} · {L("voto-exterior-escanos-viernes-29n", "Los escaños que mueve el voto exterior")}'
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N (sin el voto exterior) y resultados de 2015 a 2023; diputados de 1977 a 2011, Wikipedia, '
        'comprobados en sus versiones en español e inglés. Las comparaciones por provincia con 2023 son sin el voto exterior en los dos años. '
        'Cálculo: sanchez_116_diputados_29n.py, en actualidad/src/resumenes.')
pieza(SLUG, 'Sánchez y los 116 diputados', TITULO, DEK, '1 de diciembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS + '</script>\n')
print(TITULO); print(DEK)
