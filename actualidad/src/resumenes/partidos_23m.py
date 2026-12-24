"""Once piezas cortas sobre los partidos nacionales en las municipales de 2023, de cara al 23-M de 2027.

Nacho, 22-12-2026: «Y algo general de los partidos nacionales?» (para un periodista que prepara una pieza de fin de semana
sobre cómo se perfila la campaña municipal); 23-12-2026, sobre los once titulares: «Hazlos todos».

Datos: datos/partidos_23m.json (partidos_23m_datos.py), de los ficheros oficiales de Interior de las municipales de 2019 y
2023 (concejales, listas, votos y concejales elegidos con su sexo) y del 29N (resultados_29n.py). El partido de cada lista es
el código de acumulación nacional que le pone Interior.
Salida: actualidad/src/<slug>.html y datos/partidos_23m/<slug>.json (título, entradilla y fuentes, para construir.py).
Uso, desde la raíz: python3 actualidad/src/resumenes/partidos_23m.py
"""
import json
import re
import unicodedata

import comun
import mapa29n
import resultados_29n as R
from comun import BASE, SRC, barras, esc, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p1 = lambda v: n(v, 1)
pc = lambda a, b: 100 * a / b
FECHA, FECHA_ISO = '23 de diciembre de 2026', '2026-12-23'
DATOS = SRC / 'resumenes' / 'datos'
O = json.load(open(DATOS / 'partidos_23m.json', encoding='utf-8'))
S23, S19 = O['2023'], O['2019']
SALIDA_META = DATOS / 'partidos_23m'
SALIDA_META.mkdir(exist_ok=True)
SALIDA_CIFRAS = DATOS / 'cifras_partidos_23m'
SALIDA_CIFRAS.mkdir(exist_ok=True)

COL = {'PP': 'var(--pp)', 'PSOE': 'var(--psoe)', 'VOX': 'var(--vox)', 'CS': '#eb6109', 'PODEM': '#6b2c91', 'OTRA': '#8c6d4f', 'EMPATE': '#8a8486'}
CLARO = {'PP': '#9cc4e8', 'PSOE': '#f0a3a0', 'VOX': '#a9d08e', 'CS': '#f5b98a', 'PODEM': '#c1a3d6'}
NOM = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'CS': 'Ciudadanos', 'PODEM': 'Podemos y sus coaliciones', 'OTRA': 'Otras listas'}
INTERIOR = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/'
LOREG = 'https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672'
LO_2024 = 'https://www.boe.es/diario_boe/txt.php?id=BOE-A-2024-15936'
LO_2007 = 'https://www.boe.es/buscar/act.php?id=BOE-A-2007-6115'
TOBJ = 'https://theobjective.com/espana/politica/2023-06-17/vox-140-ciudades-capitales-provincia/'
PUBLICO = 'https://www.publico.es/politica/pp-vox-resisten-mano-97-municipios-censura-cultural-mociones-antiaborto-criminalizacion-burka.html'
PUBLICO_ROT = 'https://www.publico.es/politica/alcaldias-vox-ano-despues-28m-pasado-municipios-gobierna-extrema-derecha.html'
CS_23J = 'https://valenciaplaza.com/valenciaplaza/cs-renuncia-a-presentarse-a-las-elecciones-generales-tras-el-fracaso-de-las-municipales-y-autonomicas'
F_INT = [INTERIOR, 'Ministerio del Interior, resultados electorales (área de descargas): municipales de 2019 y 2023 y generales del 29N']
F_LOREG = [LOREG, 'BOE, Ley Orgánica 5/1985, del Régimen Electoral General (texto consolidado)']
F_M = ('Fuente: Ministerio del Interior, ficheros oficiales de las municipales del 26 de mayo de 2019 y del 28 de mayo de 2023 '
       '(candidaturas, votos y concejales de cada municipio). Partido de cada lista según el código nacional de Interior. Cálculo propio.')
F_M23 = F_M.replace('del 26 de mayo de 2019 y ', '')
F_29 = ('Fuente: Ministerio del Interior: municipales del 28 de mayo de 2023 (fichero oficial por municipio) y escrutinio del 29N, '
        'sin voto exterior. Cálculo propio.')
CAL = ('Concejales, listas y votos de cada candidatura en el fichero oficial de Interior por municipio (06 para las listas cerradas y '
       '12, candidato a candidato, para los municipios de 250 habitantes o menos). Partido de cada lista: su código de acumulación '
       'nacional en Interior, que incluye al PSC y a las federaciones del PSOE. Script: actualidad/src/resumenes/partidos_23m.py '
       '(datos de partidos_23m_datos.py).')
LIM = ('El código nacional deja fuera las coaliciones que Interior cuenta aparte (UPN, Ciudadanos-Tú Aragón y otras); en 2019, el PP '
       'de Navarra fue dentro de Navarra Suma. En los municipios de 250 habitantes o menos se vota a personas, no a listas: allí no hay '
       'votos de lista, solo concejales.')
PIEZAS = []


def alta(slug, corto, h1, dek, cuerpo, preguntas, foot, fuentes, compara, limites, calculo, figura_i=0, scripts='', lugar='España'):
    PIEZAS.append(slug)
    ENL = (f'{L("rarezas-municipales-autonomicas-2023-23m", "Las rarezas de 2023")} · {L("calendario-elecciones-mayo-2027-23m", "El calendario del 23-M")} · '
           f'{L("municipios-psoe-municipales-pp-29n-23m", "Del PSOE al PP, municipio a municipio")}')
    pieza(slug, corto, h1, dek, FECHA, cuerpo, preguntas, ENL, foot, scripts=scripts)
    meta = dict(slug=slug, fecha=FECHA_ISO, titulo=re.sub(r'<[^>]+>', '', h1), entradilla=re.sub(r'<[^>]+>', '', dek), antetitulo=corto,
                figura=figura_i, lugar=lugar, compara=compara, limites=limites, calculo=calculo, fuentes=fuentes)
    (SALIDA_META / f'{slug}.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    vistos = {}
    for t_, v_ in comun.CIFRAS:
        vistos.setdefault(t_, v_)
    comun.CIFRAS.clear()
    (SALIDA_CIFRAS / f'{slug}.json').write_text(json.dumps({'texto': vistos}, ensure_ascii=False, indent=0), encoding='utf-8')


def js29(datos):
    return '<script>const D=' + json.dumps(datos, ensure_ascii=False, separators=(',', ':')) + ';' + mapa29n.JS + '</script>\n'


def pares(filas, mx, et, ml=170, fmt=n):
    """Barras de 2019 (claras) y 2023 (color) por partido. filas: [(partido, v19, v23)]."""
    b = []
    for p, a, c in filas:
        b += [(f'{NOM[p]} · 2019', a, CLARO[p], fmt(a)), (f'{NOM[p]} · 2023', c, COL[p], fmt(c))]
    return barras(b, mx, et, W=640, ml=ml)


def nz(s):
    s = unicodedata.normalize('NFKD', str(s).lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z]', '', re.sub(r'\b(el|la|las|los|de|del|l)\b', '', s))


def nm(s):
    """Nombre del municipio para el texto: «València» -> «Valencia», «Alacant/Alicante» -> «Alicante», «Alcúdia, l'» -> «L'Alcúdia»."""
    s = {'València': 'Valencia', 'Elx/Elche': 'Elche', 'Castelló de la Plana': 'Castellón de la Plana'}.get(s, s)
    if '/' in s:
        s = s.split('/')[-1]
    m = re.match(r'^(.*), (l\'|el|la|les|los|las|o|a|as|os)$', s, re.I)
    if m:
        art = m.group(2)
        s = (art.capitalize() + ('' if art.endswith("'") else ' ') + m.group(1))
    return s


T23, T19 = S23['total_concejales'], S19['total_concejales']
C23, C19 = S23['concejales'], S19['concejales']

# ================================================================================ 1. PP y PSOE: concejales
dif23, dif19 = C23['PP'] - C23['PSOE'], C19['PSOE'] - C19['PP']
assert dif23 == 2634 and dif19 == 1977
CAP, CAP19 = O['capitales_concejales'], O['capitales_concejales_2019']
g1a = figura('El PP pasa delante en concejales', 'Concejales elegidos en las municipales de 2019 y de 2023, por partido',
             pares([('PP', C19['PP'], C23['PP']), ('PSOE', C19['PSOE'], C23['PSOE']), ('VOX', C19['VOX'], C23['VOX']), ('CS', C19['CS'], C23['CS'])],
                   24000, 'Concejales por partido'), F_M,
             tabla=(['Partido', '2019', '2023', 'Diferencia'], [[NOM[p], n(C19[p]), n(C23[p]), ('+' if C23[p] > C19[p] else '') + n(C23[p] - C19[p])]
                                                                for p in ('PP', 'PSOE', 'VOX', 'CS')]))
g1b = figura('En las 52 capitales', 'Concejales en las capitales de provincia, Ceuta y Melilla, en 2019 y 2023',
             pares([('PP', CAP19['PP'], CAP['PP']), ('PSOE', CAP19['PSOE'], CAP['PSOE']), ('VOX', CAP19['VOX'], CAP['VOX']), ('CS', CAP19['CS'], CAP['CS'])],
                   600, 'Concejales en las capitales'), F_M,
             tabla=(['Partido', '2019', '2023'], [[NOM[p], n(CAP19[p]), n(CAP[p])] for p in ('PP', 'PSOE', 'VOX', 'CS')]))
L23, L19 = S23['listas'], S19['listas']
CC23, CC19 = S23['con_concejal'], S19['con_concejal']
C1 = f'''
<p data-tipo="dato">En las municipales del 28 de mayo de 2023 se eligieron {n(T23)} concejales en toda España. El PP sacó {n(C23['PP'])} y el PSOE, {n(C23['PSOE'])}: {n(dif23)} más para el PP. Cuatro años antes era al revés. En las de 2019, el PSOE tuvo {n(C19['PSOE'])} concejales y el PP, {n(C19['PP'])}: {n(dif19)} más para el PSOE.</p>
<p data-tipo="dato">El PP ganó {n(C23['PP'] - C19['PP'])} concejales y el PSOE perdió {n(C19['PSOE'] - C23['PSOE'])}. En esos cuatro años, los cambios más grandes fueron los de otros dos partidos: Ciudadanos bajó de {n(C19['CS'])} concejales a {n(C23['CS'])}, y Vox subió de {n(C19['VOX'])} a {n(C23['VOX'])}.</p>
{g1a}
<h2>Dónde está la diferencia</h2>
<p data-tipo="dato">El PP tiene al menos un concejal en {n(CC23['PP'])} municipios y el PSOE, en {n(CC23['PSOE'])}. En 2019 estaban casi empatados: {n(CC19['PP'])} y {n(CC19['PSOE'])}. El PSOE presentó más listas en las dos elecciones: {n(L23['PSOE'])} en 2023, frente a {n(L23['PP'])} del PP.</p>
<p data-tipo="dato">En las capitales, el cambio es aún mayor. El PP pasó de {n(CAP19['PP'])} a {n(CAP['PP'])} concejales en las 50 capitales de provincia, Ceuta y Melilla; el PSOE, de {n(CAP19['PSOE'])} a {n(CAP['PSOE'])}. Ciudadanos tenía {n(CAP19['CS'])} concejales en las capitales y se quedó con {n(CAP['CS'])}.</p>
{g1b}
<p data-tipo="contexto">Un concejal no es un alcalde: la alcaldía la decide la votación del pleno, y ahí cuentan los pactos. Pero los concejales dicen cuánta gente tiene cada partido en los ayuntamientos, y con ellos se reparten los diputados provinciales: según los concejales de cada partido en cada partido judicial (Ley Electoral, arts. 204 a 206). Las próximas municipales son el 23 de mayo de 2027: {L('calendario-elecciones-mayo-2027-23m', 'el calendario, aquí')}.</p>
'''
Q1 = [('¿Cuántos concejales tiene el PP?', f'{n(C23["PP"])}, de los {n(T23)} que se eligieron en las municipales de 2023, según el fichero oficial de Interior.'),
      ('¿Y el PSOE?', f'{n(C23["PSOE"])}. En 2019 tenía {n(C19["PSOE"])} y era el partido con más concejales.')]
alta('pp-mas-concejales-que-psoe-23m', 'Los partidos en los ayuntamientos',
     f'El PP tiene {n(dif23)} concejales más que el PSOE; en 2019 era el PSOE el que le sacaba {n(dif19)}',
     f'En las municipales de 2023, el PP sacó {n(C23["PP"])} concejales y el PSOE, {n(C23["PSOE"])}. En las de 2019, el PSOE tuvo {n(C19["PSOE"])} y el PP, {n(C19["PP"])}.',
     C1, Q1, F_M, [F_INT, F_LOREG],
     'Los concejales de cada partido nacional en las municipales de 2019 y de 2023, en toda España y en las 52 capitales.',
     LIM, CAL)

# ================================================================================ 2. Vox: votos y concejales
CE = O['cerradas']
vpct = pc(CE['votos']['VOX'], CE['validos'])
vcpct = pc(C23['VOX'], T23)
vccpct = pc(CE['concejales_p']['VOX'], CE['concejales'])   # mismo universo que el voto: listas cerradas
vpc = {p: CE['validos'] * CE['votos'][p] / CE['validos'] / CE['concejales_p'][p] for p in ('PP', 'PSOE', 'VOX')}
TR = O['tramos']
VP = O['vox_puesto']
g2a = figura('Lo que cuesta un concejal', 'Votos por cada concejal elegido en los municipios de listas cerradas (más de 250 habitantes), municipales de 2023',
             barras([(NOM[p], vpc[p], COL[p], n(vpc[p])) for p in ('VOX', 'PP', 'PSOE')], 1100, 'Votos por concejal', W=640, ml=110), F_M23,
             tabla=(['Partido', 'Votos', 'Concejales', 'Votos por concejal'], [[NOM[p], n(CE['votos'][p]), n(CE['concejales_p'][p]), n(vpc[p])] for p in ('VOX', 'PP', 'PSOE')]))
g2b = figura('Dónde se presentó Vox', 'Porcentaje de los municipios de cada tamaño donde hubo lista de Vox en 2023, y votos válidos por concejal en ellos',
             barras([(t['tramo'] + ' hab.', pc(t['VOX']['listas'], t['municipios']), COL['VOX'], p1(pc(t['VOX']['listas'], t['municipios'])) + ' %') for t in TR],
                    100, 'Municipios con lista de Vox por tamaño', W=640, ml=190), F_M23 + ' Tamaño: padrón a 1-1-2022.',
             tabla=(['Habitantes', 'Municipios', 'Con lista de Vox', 'Votos válidos por concejal'],
                    [[t['tramo'], n(t['municipios']), n(t['VOX']['listas']), n(t['votos_por_concejal'])] for t in TR]))
t0, t4 = TR[0], TR[-1]
C2 = f'''
<p data-tipo="dato">En las municipales de 2023, Vox sacó {n(CE['votos']['VOX'])} votos en los municipios de más de 250 habitantes, los que votan con listas cerradas: el {p1(vpct)} % de los votos válidos. En esos mismos municipios sacó {n(CE['concejales_p']['VOX'])} de los {n(CE['concejales'])} concejales: el {p1(vccpct)} %.</p>
<p data-tipo="dato">Sumando los pueblos más pequeños, que votan a personas, Vox tiene {n(C23['VOX'])} concejales de los {n(T23)} de toda España: el {p1(vcpct)} %.</p>
<p data-tipo="dato">Cada concejal de Vox le costó {n(vpc['VOX'])} votos. Al PP, {n(vpc['PP'])}, y al PSOE, {n(vpc['PSOE'])}. Es la cuenta en los municipios de listas cerradas: votos del partido entre concejales del partido.</p>
{g2a}
<h2>Por qué le cuesta más</h2>
<p data-tipo="dato">Un concejal cuesta muy distinto según el municipio. En los de 251 a 1.000 habitantes, que eligen siete, hubo de media {n(t0['votos_por_concejal'])} votos válidos por concejal; en las ciudades de más de 100.000, {n(t4['votos_por_concejal'])}. Vox se presentó en todas las ciudades de más de 100.000 habitantes y solo en el {p1(pc(t0['VOX']['listas'], t0['municipios']))} % de los municipios de 251 a 1.000. Sus votos están, sobre todo, donde los concejales son caros. Además, la ley D'Hondt y la barrera del 5 % de cada ayuntamiento (Ley Electoral, arts. 163 y 180) dan algo más de concejales por voto a las listas más votadas, y Vox fue la tercera o la cuarta lista en {n(VP['3'] + VP['4'])} de los {n(sum(VP.values()))} municipios de listas cerradas donde se presentó.</p>
{g2b}
<p data-tipo="dato">Aun así, Vox triplicó sus concejales. En 2019 sacó {n(C19['VOX'])} concejales con {n(L19['VOX'])} listas; en 2023, {n(C23['VOX'])} con {n(L23['VOX'])}. En los pueblos de 250 habitantes o menos presentó candidatos en {n(O['abiertas']['vox_listas'])} y sacó {n(O['abiertas']['vox_concejales'])} concejales.</p>
<p data-tipo="contexto">Vox no ha publicado cuántas listas quiere presentar en mayo de 2027. El 29N, en las generales, sacó votos en casi todos los municipios de España, incluidos más de seis mil donde no tuvo lista en 2023: lo contamos en {L('vox-sin-lista-municipios-29n-23m', 'la pieza sobre esos municipios')}.</p>
'''
Q2 = [('¿Cuántos concejales tiene Vox?', f'{n(C23["VOX"])}, el {p1(vcpct)} % de los {n(T23)} de las municipales de 2023. En 2019 tenía {n(C19["VOX"])}.'),
      ('¿Qué porcentaje de voto sacó Vox en las municipales de 2023?', f'El {p1(vpct)} % de los votos válidos en los municipios de listas cerradas, con {n(CE["votos"]["VOX"])} votos. En esos municipios sacó el {p1(vccpct)} % de los concejales.')]
alta('vox-votos-concejales-23m', 'Los partidos en los ayuntamientos',
     f'Vox sacó el {p1(vpct)} % de los votos y el {p1(vccpct)} % de los concejales en los municipios de listas cerradas',
     f'Cada concejal le costó {n(vpc["VOX"])} votos, casi el triple que al PP ({n(vpc["PP"])}) y al PSOE ({n(vpc["PSOE"])}). Vox se presentó sobre todo en las ciudades, donde los concejales son caros.',
     C2, Q2, F_M23, [F_INT, F_LOREG],
     'Votos y concejales de Vox, el PP y el PSOE en las municipales de 2023, por tamaño del municipio; listas y concejales de Vox en 2019 y 2023.',
     LIM + ' Votos por concejal: solo en los municipios de listas cerradas.', CAL + ' Votos válidos = candidaturas y blancos.')

# ================================================================================ 3. Vox: donde no tuvo lista
V = O['vox29']
psin = pc(V['votos_sin_lista'], V['votos'])
gan_cods = V['gana_sin_lista_cods']
todos_vox = [c for c, g in zip(*[R.M26.index, R.ganador(R.M26, [k for k in R.P26 if k in R.M26])[0]]) if g == 'VOX']
assert len(todos_vox) == V['gana'] == 78
EXTRA3 = {c: ('Municipales de 2023: sin lista de Vox' if c in gan_cods else 'Municipales de 2023: con lista de Vox') for c in todos_vox}
D3 = {'M29': {'v': {'modo': 'lista', 'cods': todos_vox, 'colores': {c: ('var(--vox)' if c in gan_cods else '#a9d08e') for c in todos_vox},
                    'extra': EXTRA3, 'etiqueta': 'Municipios donde Vox ganó el 29N, con y sin lista de Vox en las municipales de 2023'}}}
g3a = figura('Con lista y sin lista', 'Voto a Vox el 29N, en porcentaje de los votos válidos, según tuviera o no lista en las municipales de 2023',
             barras([('Municipios con lista de Vox en 2023', V['pct_con'], COL['VOX'], p1(V['pct_con']) + ' %'),
                     ('Municipios sin lista de Vox en 2023', V['pct_sin'], CLARO['VOX'], p1(V['pct_sin']) + ' %')], 20, 'Voto a Vox el 29N', W=640, ml=270),
             F_29, tabla=(['Municipios', 'Número', 'Votos a Vox el 29N', '% de válidos'],
                          [['Con lista de Vox en 2023', n(O['implantacion']['VOX']['listas']), n(V['votos'] - V['votos_sin_lista'] - V['votos_fuera_8087']), p1(V['pct_con']) + ' %'],
                           ['Sin lista de Vox en 2023', n(V['municipios_sin_lista']), n(V['votos_sin_lista']), p1(V['pct_sin']) + ' %']]))
g3b = figura('Los 78 municipios que ganó Vox el 29N', 'En verde oscuro, los que no tuvieron lista de Vox en las municipales de 2023; en verde claro, los que sí',
             mapa29n.caja('v'), F_29 + ' Toca un municipio para ver sus votos del 29N.',
             leyenda=[('Sin lista de Vox en 2023', 'var(--vox)'), ('Con lista de Vox en 2023', '#a9d08e')])
MS = V['mayores_sin']
C3 = mapa29n.ESTILO + f'''
<p data-tipo="dato">En las municipales de 2023, Vox presentó lista en {n(O['implantacion']['VOX']['listas'])} de los {n(S23['municipios'])} municipios que eligieron concejales. En los otros {n(V['municipios_sin_lista'])} no se le pudo votar. El 29N, en las generales, sacó allí {n(V['votos_sin_lista'])} votos: el {p1(psin)} % de los {n(V['votos'])} que tuvo en España sin contar el voto exterior.</p>
<p data-tipo="dato">Donde tuvo lista en 2023, Vox sacó el 29N el {p1(V['pct_con'])} % de los votos válidos. Donde no la tuvo, el {p1(V['pct_sin'])} %: menos, pero no muy lejos.</p>
{g3a}
<h2>Ganó donde no se presentó</h2>
<p data-tipo="dato">Vox fue el partido más votado el 29N en {V['gana']} municipios. En {V['gana_sin_lista']} de ellos no tuvo lista en las municipales de 2023.</p>
{g3b}
<p data-tipo="dato">Los municipios más grandes donde Vox no se presentó en 2023 están en varias comunidades. En {nm(MS[0][1])} ({n(MS[0][2])} habitantes) sacó el 29N {n(MS[0][3])} votos, el {p1(MS[0][4])} %; en {nm(MS[1][1])} ({n(MS[1][2])}), {n(MS[1][3])}, el {p1(MS[1][4])} %; en {nm(MS[2][1])} ({n(MS[2][2])}), {n(MS[2][3])}, el {p1(MS[2][4])} %.</p>
<p data-tipo="contexto">Un voto en unas generales no es un voto en unas municipales: en mayo se vota a vecinos con nombre y apellidos, y en muchos pueblos pequeños el que manda es el candidato. Pero el mapa dice dónde tiene Vox votantes y no tiene concejales. Para presentar lista hace falta reunir candidatos: en un municipio de 1.000 habitantes, siete titulares y sus suplentes (Ley Electoral, arts. 179 y 187).</p>
'''
Q3 = [('¿En cuántos municipios no se presentó Vox en las municipales de 2023?', f'En {n(V["municipios_sin_lista"])} de los {n(S23["municipios"])} que eligieron concejales. Presentó lista en {n(O["implantacion"]["VOX"]["listas"])}.'),
      ('¿Cuántos votos sacó Vox el 29N en esos municipios?', f'{n(V["votos_sin_lista"])}, el {p1(psin)} % de su voto sin contar el exterior.')]
alta('vox-sin-lista-municipios-29n-23m', 'Los partidos en los ayuntamientos',
     f'Vox no tuvo lista en {n(V["municipios_sin_lista"])} municipios en 2023 y allí sacó {n(V["votos_sin_lista"])} votos el 29N',
     f'Es el {p1(psin)} % de su voto en las generales. De los {V["gana"]} municipios donde Vox fue el más votado el 29N, en {V["gana_sin_lista"]} no se presentó a las municipales.',
     C3, Q3, F_29, [F_INT, F_LOREG],
     'El voto a Vox del 29N en los municipios donde tuvo lista en las municipales de 2023 y en los que no.',
     LIM + ' 29N sin voto exterior. Los municipios de concejo abierto y los creados después de 2023 no entran.', CAL, figura_i=0, scripts=js29(D3))

# ================================================================================ 4. Implantación: dónde no se pudo votar al PP
IM = O['implantacion']
P4 = IM['PP']
ORD = ['PSOE', 'PP', 'VOX', 'PODEM', 'CS']
g4a = figura('Quién se presenta en todas partes', 'Municipios con lista de cada partido en las municipales de 2023, de los 8.087 que eligieron concejales',
             barras([(NOM[p], IM[p]['listas'], COL[p], n(IM[p]['listas'])) for p in ORD], 8087, 'Municipios con lista', W=640, ml=210), F_M23,
             tabla=(['Partido', 'Municipios con lista', '% del censo', 'Municipios sin lista', 'Con lista en 2019'],
                    [[NOM[p], n(IM[p]['listas']), p1(IM[p]['censo_cubierto']) + ' %', n(IM[p]['sin_lista']), n(IM[p]['listas_2019'])] for p in ORD]))
SC = P4['sin_por_ccaa']
SCp = IM['PSOE']['sin_por_ccaa']
cc4 = list(SC.items())[:6]
g4b = figura('Dónde falta el PP', 'Municipios sin lista del PP en las municipales de 2023, por comunidad',
             barras([(k, v, COL['PP'], n(v)) for k, v in cc4], 750, 'Municipios sin lista del PP', W=640, ml=170), F_M23,
             tabla=(['Comunidad', 'Sin lista del PP', 'Sin lista del PSOE'], [[k, n(v), n(SCp.get(k, 0))] for k, v in SC.items()]))
MP = P4['mayores_sin']
C4 = f'''
<p data-tipo="dato">En las municipales de 2023, el PSOE presentó lista en {n(IM['PSOE']['listas'])} de los {n(S23['municipios'])} municipios que eligieron concejales, donde vive el {p1(IM['PSOE']['censo_cubierto'])} % del censo. El PP, en {n(P4['listas'])}, con el {p1(P4['censo_cubierto'])} %. En {n(P4['sin_lista'])} municipios no se pudo votar al PP, ni con sus siglas ni en coalición; al PSOE, en {n(IM['PSOE']['sin_lista'])}.</p>
<p data-tipo="dato">De los municipios sin lista del PP, {n(SC['Cataluña'])} están en Cataluña, de sus {n(O['mas_votada_ccaa']['total']['Cataluña'])} municipios, y {n(SC['Navarra'])} en Navarra, donde la derecha se presenta sobre todo como UPN. Hay {n(P4['sin_mas_5000'])} municipios de más de 5.000 habitantes sin lista del PP y {n(IM['PSOE']['sin_mas_5000'])} sin lista del PSOE. El mayor sin el PP es {nm(MP[0][1])}, con {n(MP[0][2])} habitantes.</p>
{g4a}
<h2>Los demás</h2>
<p data-tipo="dato">Vox tuvo lista en {n(IM['VOX']['listas'])} municipios, frente a {n(IM['VOX']['listas_2019'])} en 2019: pocos, pero en los grandes, donde vive el {p1(IM['VOX']['censo_cubierto'])} % del censo. Ciudadanos bajó de {n(IM['CS']['listas_2019'])} listas en 2019 a {n(IM['CS']['listas'])}. Las listas con Podemos en las siglas o en el nombre llegaron a {n(IM['PODEM']['listas'])} municipios, con el {p1(IM['PODEM']['censo_cubierto'])} % del censo.</p>
{g4b}
<p data-tipo="contexto">Presentar lista es el primer paso para tener concejales, y en los pueblos pequeños no siempre es fácil reunir candidatos. Las listas para el 23-M se presentan entre el 14 y el 19 de abril de 2027 (Ley Electoral, art. 45), según {L('calendario-elecciones-mayo-2027-23m', 'el calendario')}.</p>
'''
Q4 = [('¿En cuántos municipios se presentó el PP en 2023?', f'En {n(P4["listas"])} de los {n(S23["municipios"])} que eligieron concejales. El PSOE, en {n(IM["PSOE"]["listas"])}.'),
      ('¿Dónde no se presentó el PP?', f'En {n(P4["sin_lista"])} municipios, {n(SC["Cataluña"])} de ellos en Cataluña.')]
alta('psoe-pp-listas-municipios-23m', 'Los partidos en los ayuntamientos',
     f'En {n(P4["sin_lista"])} municipios no se pudo votar al PP en las municipales de 2023; {n(SC["Cataluña"])} están en Cataluña',
     f'El PSOE presentó lista en {n(IM["PSOE"]["listas"])} municipios y el PP, en {n(P4["listas"])}. Vox, en {n(IM["VOX"]["listas"])}, pero en los grandes: allí vive el {p1(IM["VOX"]["censo_cubierto"])} % del censo.',
     C4, Q4, F_M23, [F_INT, F_LOREG],
     'Los municipios donde cada partido nacional presentó lista en las municipales de 2023 y en las de 2019, y el censo que cubren.',
     LIM, CAL + ' Presencia: la lista con el código nacional del partido o una coalición con sus siglas (AV-SLT-PP en Santa Lucía de Tirajana, PSIB-PSOE-EUIB…). Censo: el de las mesas de Interior en 2023.')

# ================================================================================ 5. PP y Vox, llave
LL = O['llave']
src = (SRC / 'resumenes' / 'vox_gobierna_29n.py').read_text(encoding='utf-8')
lista_txt = lambda k: re.search(k + r' = """(.*?)"""', src, re.S).group(1)
COAL = {nz(x.split('|')[0]) for x in lista_txt('COALICION').split(';')}
ROT = {nz(x.split('|')[0]) for x in lista_txt('ROTOS').split(';')}
partes = lambda x: {nz(y) for y in str(x).split('/')}   # «Elx/Elche», «Castelló de la Plana»…
en_coal = [r for r in LL['lista'] if partes(r[1]) & COAL]
en_rot = [r for r in LL['lista'] if partes(r[1]) & ROT]
(DATOS / 'partidos_23m_prensa.json').write_text(json.dumps({'nota': f'Municipios de los {LL["n"]} que aparecen en las listas de gobiernos PP-Vox (COALICION) y de gobiernos rotos (ROTOS) de vox_gobierna_29n.py (Público y Newtral)',
                                                            'coalicion': [r[1] for r in en_coal], 'rotos': [r[1] for r in en_rot]}, ensure_ascii=False, indent=1), encoding='utf-8')
TOP = LL['lista'][:25]


def apiladas(filas, W=640, ml=150, alto=28):
    """Concejales del PP y de Vox apilados sobre el total del pleno, con la línea de la mayoría absoluta."""
    H = alto * len(filas) + 30
    x = lambda f: ml + f * (W - ml - 150)
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Concejales del PP y de Vox sobre el total del pleno">']
    for i, (nom, a, b, t) in enumerate(filas):
        y = 6 + i * alto
        o.append(f'<text x="{ml - 8}" y="{y + alto / 2 + 3:.1f}" text-anchor="end" class="lab">{esc(nom)}</text>')
        o.append(f'<rect x="{ml}" y="{y + 4}" width="{x(1) - ml:.1f}" height="{alto - 10}" fill="var(--grid)" rx="2"/>')
        o.append(f'<rect x="{ml}" y="{y + 4}" width="{x(a / t) - ml:.1f}" height="{alto - 10}" fill="var(--pp)"><title>{esc(nom)}: PP {a} de {t}</title></rect>')
        o.append(f'<rect x="{x(a / t):.1f}" y="{y + 4}" width="{x((a + b) / t) - x(a / t):.1f}" height="{alto - 10}" fill="var(--vox)"><title>{esc(nom)}: Vox {b} de {t}</title></rect>')
        o.append(f'<text x="{x(1) + 6:.1f}" y="{y + alto / 2 + 3:.1f}">PP {a} + Vox {b} de {t}</text>')
    xm = x(.5)
    o.append(f'<line x1="{xm:.1f}" x2="{xm:.1f}" y1="0" y2="{H - 16}" stroke="var(--fg)" stroke-dasharray="3 3"/>'
             f'<text x="{xm:.1f}" y="{H - 3}" text-anchor="middle" class="lab">Mitad del pleno</text></svg>')
    return ''.join(o)


g5 = figura(f'Los mayores de los {LL["n"]}', 'Concejales del PP (azul) y de Vox (verde) sobre el total del pleno en 2023, en los 12 municipios más poblados donde se necesitaban',
            apiladas([(nm(r[1]), r[3], r[4], r[5]) for r in LL['lista'][:12]]),
            F_M23, tabla=(['Municipio', 'Habitantes', 'PP', 'Vox', 'PSOE', 'Concejales', 'Mayoría'], [[nm(r[1]), n(r[2]), r[3], r[4], r[6], r[5], r[5] // 2 + 1] for r in TOP]))
C5 = f'''
<p data-tipo="dato">En las municipales de 2023, en {LL['n']} ayuntamientos ni el PP ni Vox sacaron solos la mayoría absoluta y entre los dos sí la tenían. En esos municipios viven {p1(LL['pob'] / 1e6)} millones de personas. {LL['mas_20000']} tienen más de 20.000 habitantes y {len(LL['capitales'])} son capitales: {', '.join(nm(x) for x in LL['capitales'][:-1])} y {nm(LL['capitales'][-1])}.</p>
<p data-tipo="dato">En {LL['falta_uno']} de los {LL['n']}, al PP le faltó un solo concejal para gobernar sin depender de nadie. El PP sacó la mayoría absoluta sola en {n(LL['pp_solo_absoluta'])} municipios.</p>
<p data-tipo="dato">La cuenta incluye los pueblos de 250 habitantes o menos, que votan con listas abiertas: {len(LL['abiertas'])} de los {LL['n']} son de esos.</p>
{g5}
<h2>Sumar no es gobernar</h2>
<p data-tipo="contexto">Que los números den no quiere decir que gobernaran juntos. Para ser alcalde basta la mayoría absoluta del pleno en la primera votación; si nadie la tiene, lo es el cabeza de la lista más votada (Ley Electoral, art. 196). En esos municipios, el resto del pleno no llegaba a la mayoría: Vox podía hacer alcalde al PP votándolo en la investidura, sin entrar en el gobierno.</p>
<p data-tipo="contexto">No hay una lista oficial de los gobiernos de PP y Vox. En junio de 2023, <a href="{TOBJ}">The Objective</a> contó que Vox entraba en 140 equipos de gobierno municipal, cinco de ellos en capitales (Valladolid, Burgos, Guadalajara, Toledo y Ciudad Real). En abril de 2026, <a href="{PUBLICO}">Público</a> cifró en 97 los municipios donde PP y Vox seguían gobernando juntos, y en 2024 recogió <a href="{PUBLICO_ROT}">los gobiernos que se habían roto</a>, como los de Burgos y Ciudad Real.</p>
<p data-tipo="dato">De los municipios con nombre en esas listas, {len(en_coal)} están entre los {LL['n']} de esta pieza y {len(en_rot)}, entre los que rompieron.</p>
<p data-tipo="contexto">El 29N, PP y Vox sumaron 184 de los 350 diputados del Congreso. Cómo cambió su voto municipio a municipio, en {L('pp-vox-mitad-voto-municipios-29n-23m', 'la pieza sobre los municipios donde pasaron de la mitad')}.</p>
'''
Q5 = [('¿En cuántos ayuntamientos PP y Vox se necesitaban para la mayoría absoluta?', f'En {LL["n"]}, con {p1(LL["pob"] / 1e6)} millones de habitantes, según los concejales de las municipales de 2023.'),
      ('¿En cuántos gobiernos municipales entró Vox?', 'En 140, según contó The Objective en junio de 2023; en abril de 2026, Público cifró en 97 los municipios donde seguían gobernando juntos.')]
alta('pp-vox-llave-ayuntamientos-23m', 'Los partidos en los ayuntamientos',
     f'PP y Vox se necesitaban para la mayoría absoluta en {LL["n"]} ayuntamientos, con {p1(LL["pob"] / 1e6)} millones de vecinos',
     f'Entre ellos, {len(LL["capitales"])} capitales, de Valencia y Sevilla a Zaragoza. En {LL["falta_uno"]}, al PP le faltó un solo concejal. Sumar no fue siempre gobernar juntos.',
     C5, Q5, F_M23, [F_INT, F_LOREG, [TOBJ, 'The Objective, Vox entra en 140 gobiernos municipales (17-6-2023)'],
                     [PUBLICO, 'Público, PP y Vox gobiernan juntos en 97 municipios (4-4-2026)'], [PUBLICO_ROT, 'Público, las alcaldías de Vox un año después del 28M']],
     'Los municipios donde, con los concejales de 2023, PP y Vox sumaban la mayoría absoluta y ninguno la tenía solo.',
     LIM + ' La cuenta es aritmética: no dice quién gobernó. Las listas de gobiernos PP-Vox de la prensa no son completas.',
     CAL + ' Mayoría absoluta: la mitad más uno de los concejales del pleno. Cruce con las listas de prensa por el nombre del municipio.')

# ================================================================================ 6. PP y Vox, la mitad del voto
MI = O['mitad']
MN = MI['mayores_nuevos']
D6 = {'M29': {'m': {'modo': 'lista', 'cods': MI['nuevos_cods'], 'etiqueta': 'Municipios donde PP y Vox pasaron de la mitad del voto el 29N y no en las municipales de 2023'}}}
g6a = figura('De 1.515 a 3.115', 'Municipios de listas cerradas donde PP y Vox sumaron más de la mitad de los votos válidos',
             barras([('Municipales, mayo de 2023', MI['m23'], COL['PP'], n(MI['m23'])), ('Generales del 29N', MI['g26'], COL['PP'], n(MI['g26']))],
                    MI['municipios'], 'PP y Vox, más de la mitad', W=640, ml=200), F_29 + f' De los {n(MI["municipios"])} municipios de más de 250 habitantes.',
             tabla=(['Elección', 'Municipios', 'Habitantes'], [['Municipales 2023', n(MI['m23']), n(MI['pob_m23'])], ['29N', n(MI['g26']), n(MI['pob_g26'])]]))
g6b = figura(f'Los {n(MI["nuevos"])} municipios que se suman', 'Municipios donde PP y Vox pasaron de la mitad del voto el 29N y no en las municipales de 2023, con el color del ganador del 29N',
             mapa29n.caja('m'), F_29 + ' Toca un municipio para ver sus votos del 29N.')
NG = MI['nuevos_ganador23']
C6 = mapa29n.ESTILO + f'''
<p data-tipo="dato">En las municipales de mayo de 2023, el PP y Vox sumaron más de la mitad de los votos válidos en {n(MI['m23'])} de los {n(MI['municipios'])} municipios de más de 250 habitantes. El 29N, en las generales, lo hicieron en {n(MI['g26'])}. En esos municipios viven {p1(MI['pob_g26'] / 1e6)} millones de personas; en los de 2023, {p1(MI['pob_m23'] / 1e6)} millones.</p>
{g6a}
<p data-tipo="dato">Son {n(MI['nuevos'])} municipios que se suman. Entre los más grandes, {nm(MN[0][1])} (del {p1(MN[0][3])} % en las municipales al {p1(MN[0][4])} % el 29N), {nm(MN[1][1])} (del {p1(MN[1][3])} al {p1(MN[1][4])} %), {nm(MN[2][1])} (del {p1(MN[2][3])} al {p1(MN[2][4])} %) y {nm(MN[3][1])} (del {p1(MN[3][3])} al {p1(MN[3][4])} %). Solo en {n(MI['perdidos'])} pasó lo contrario.</p>
{g6b}
<h2>Por qué no es una previsión</h2>
<p data-tipo="dato">En {n(NG['PSOE'])} de esos {n(MI['nuevos'])} municipios, la lista más votada en las municipales de 2023 fue la del PSOE, y en {n(NG['OTRA'])}, una lista local o de otro partido. Las listas locales sacaron allí de media el {p1(MI['local_media_nuevos'])} % de los votos en las municipales, y no se presentan a las generales.</p>
<p data-tipo="contexto">Unas generales no son unas municipales. En mayo se vota a un alcalde y a un equipo con nombre y apellidos, y muchos votantes cambian de papeleta. Lo que dice el mapa es el punto de partida: donde la suma de PP y Vox pasó de la mitad del voto en las últimas elecciones. El caso contrario, municipio a municipio, en {L('municipios-psoe-municipales-pp-29n-23m', 'la pieza de los municipios que pasaron del PSOE al PP')}.</p>
'''
Q6 = [('¿En cuántos municipios PP y Vox sumaron más de la mitad del voto el 29N?', f'En {n(MI["g26"])} de los {n(MI["municipios"])} municipios de más de 250 habitantes. En las municipales de 2023, en {n(MI["m23"])}.'),
      ('¿Quiere decir que ganarán las municipales?', 'No. En las municipales se vota a candidatos a alcalde y se presentan listas locales que no van a las generales.')]
alta('pp-vox-mitad-voto-municipios-29n-23m', 'Los partidos en los ayuntamientos',
     f'PP y Vox pasaron de la mitad del voto en {n(MI["g26"])} municipios el 29N; en las municipales de 2023, en {n(MI["m23"])}',
     f'Se suman {n(MI["nuevos"])}, entre ellos Valencia, Valladolid, Gijón y Elche. En {n(NG["PSOE"])} de ellos, el más votado en las municipales fue el PSOE.',
     C6, Q6, F_29, [F_INT],
     'La suma del voto de PP y Vox en cada municipio de listas cerradas en las municipales de 2023 y en las generales del 29N.',
     'Municipales y generales no son comparables uno a uno: en las municipales hay listas locales y se vota a candidatos a alcalde. 29N sin voto exterior. Solo municipios de más de 250 habitantes.',
     CAL + ' Porcentajes sobre votos válidos (candidaturas y blancos). 29N: PP con UPN-PP en Navarra.', figura_i=0, scripts=js29(D6))

# ================================================================================ 7. Vox, más del 20 % sin lista
U20 = V['umbral']['20']
PB = V['sin20_pob']
small = PB['hasta 250'] + PB['251-1.000']
RC = V['record_sin']
D7 = {'M29': {'s': {'modo': 'lista', 'cods': V['sin20_cods'], 'c': 'var(--vox)', 'etiqueta': 'Municipios donde Vox sacó más del 20 % el 29N y no tuvo lista en las municipales de 2023'}}}
pv7 = list(V['sin20_prov'].items())[:8]
g7a = figura('Dónde están', f'Los {n(U20["sin_lista"])} municipios donde Vox sacó el 20 % o más el 29N y no tuvo lista en las municipales de 2023',
             mapa29n.caja('s'), F_29 + ' Toca un municipio para ver sus votos del 29N.')
g7b = figura('Por provincia', 'Las ocho provincias con más municipios así',
             barras([(k.split('/')[0], v, COL['VOX'], n(v)) for k, v in pv7], 130, 'Municipios por provincia', W=640, ml=150), F_29,
             tabla=(['Comunidad', 'Municipios'], [[k, n(v)] for k, v in V['sin20_ccaa'].items()]))
cyl = V['sin20_ccaa']['Castilla y León']
C7 = mapa29n.ESTILO + f'''
<p data-tipo="dato">El 29N, Vox sacó el 20 % de los votos válidos o más en {n(U20['total'])} municipios. En {n(U20['sin_lista'])} de ellos no tuvo lista en las municipales de 2023: allí tiene votantes y no tiene concejales. Con el 25 % o más hay {n(V['umbral']['25']['sin_lista'])} municipios sin lista de Vox, y con el 30 % o más, {n(V['umbral']['30']['sin_lista'])}.</p>
{g7a}
<p data-tipo="dato">Casi todos son pueblos pequeños: {n(small)} tienen 1.000 habitantes o menos, y {n(PB['hasta 250'])} de ellos, 250 o menos, donde se vota a personas y no a listas. Solo {n(PB['más de 5.000'])} pasan de 5.000. {n(cyl)} están en Castilla y León, y la provincia con más es Salamanca, con {n(V['sin20_prov']['Salamanca'])}.</p>
{g7b}
<h2>Donde más</h2>
<p data-tipo="dato">El porcentaje más alto está en {nm(RC[0][1])} (Burgos), con {RC[0][2]} habitantes: Vox sacó el 29N {RC[0][3]} de {RC[0][5]} votos válidos, el {p1(RC[0][4])} %. En pueblos así, unos pocos votos mueven mucho el porcentaje.</p>
<p data-tipo="contexto">En un pueblo de menos de 250 habitantes basta con una candidatura de pocos vecinos; en uno de 1.000, la lista tiene siete titulares y suplentes (Ley Electoral, arts. 179, 184 y 187). Que Vox tenga votos en unas generales no garantiza que encuentre candidatos ni que sus votantes elijan su lista para el ayuntamiento, donde suele mandar el candidato conocido. Más datos de Vox en {L('vox-sin-lista-municipios-29n-23m', 'los municipios donde no tuvo lista')}.</p>
'''
Q7 = [('¿En cuántos municipios sin lista de Vox en 2023 sacó Vox más del 20 % el 29N?', f'En {n(U20["sin_lista"])}. {n(small)} tienen 1.000 habitantes o menos.'),
      ('¿Dónde están?', f'Sobre todo en Castilla y León ({n(cyl)}), Castilla-La Mancha ({n(V["sin20_ccaa"]["Castilla-La Mancha"])}) y Aragón ({n(V["sin20_ccaa"]["Aragón"])}).')]
alta('vox-20-por-ciento-sin-lista-23m', 'Los partidos en los ayuntamientos',
     f'En {n(U20["sin_lista"])} municipios Vox sacó el 20 % o más el 29N y no tuvo lista en las municipales',
     f'Son pueblos pequeños: {n(small)} tienen 1.000 habitantes o menos. {n(cyl)} están en Castilla y León. Allí Vox tiene votantes y no tiene concejales.',
     C7, Q7, F_29, [F_INT, F_LOREG],
     'El voto a Vox del 29N en los municipios donde no presentó lista en las municipales de 2023.',
     LIM + ' 29N sin voto exterior. En los pueblos muy pequeños, unos pocos votos mueven mucho el porcentaje.', CAL + ' Porcentajes sobre votos válidos (candidaturas y blancos).', figura_i=1, scripts=js29(D7))

# ================================================================================ 8. Ciudadanos
CS = O['cs']
MV23, MV19 = S23['mas_votada'], S19['mas_votada']
AB23, AB19 = S23['absolutas'], S19['absolutas']
g8 = figura('Cuatro años', 'Ciudadanos en las municipales de 2019 y de 2023',
            barras([('Concejales · 2019', C19['CS'], CLARO['CS'], n(C19['CS'])), ('Concejales · 2023', C23['CS'], COL['CS'], n(C23['CS'])),
                    ('Listas · 2019', L19['CS'], CLARO['CS'], n(L19['CS'])), ('Listas · 2023', L23['CS'], COL['CS'], n(L23['CS']))], 3000, 'Ciudadanos', W=640, ml=170),
            F_M, tabla=(['', '2019', '2023'], [['Concejales', n(C19['CS']), n(C23['CS'])], ['Listas', n(L19['CS']), n(L23['CS'])],
                                               ['Municipios con concejal', n(CC19['CS']), n(CC23['CS'])], ['Votos (listas cerradas)', n(CS['votos_2019']), n(CS['votos_2023'])],
                                               ['Capitales con concejal', n(CS['capitales_concejal_2019']), n(len(CS['capitales_concejal']))],
                                               ['Municipios donde fue la más votada', n(MV19['CS']), n(MV23['CS'])]]))
M8 = CS['mayores'][0]
C8 = f'''
<p data-tipo="dato">En las municipales de 2019, Ciudadanos sacó {n(C19['CS'])} concejales con {n(L19['CS'])} listas. En las de 2023, {n(C23['CS'])} con {n(L23['CS'])}. Sus votos en los municipios de listas cerradas bajaron de {n(CS['votos_2019'])} a {n(CS['votos_2023'])}.</p>
<p data-tipo="dato">En 2019 tenía concejales en {CS['capitales_concejal_2019']} de las 52 capitales. En 2023 se presentó en {CS['capitales_lista']} y solo los sacó en dos, {CS['capitales_concejal'][0]} y {CS['capitales_concejal'][1]}, con uno en cada una.</p>
{g8}
<h2>Dónde aguantó</h2>
<p data-tipo="dato">Ciudadanos fue la lista más votada en {MV23['CS']} municipios en 2023, frente a {MV19['CS']} en 2019, y sacó la mayoría absoluta en {AB23['CS']}. El mayor es {M8[1]} (Cantabria), donde sacó {M8[3]} de sus {M8[4]} concejales.</p>
<p data-tipo="dato">Estas cifras son las de la lista con el código nacional de Ciudadanos en Interior. Aparte, Interior cuenta la coalición Ciudadanos-Tú Aragón, con {CS['tu_aragon']['listas']} listas y {CS['tu_aragon']['concejales']} concejales.</p>
<p data-tipo="contexto">Días después de las municipales, Ciudadanos decidió no presentarse a las generales de julio de 2023, como contó <a href="{CS_23J}">Valencia Plaza</a>.</p>
'''
Q8 = [('¿Cuántos concejales tiene Ciudadanos?', f'{n(C23["CS"])} con sus siglas desde las municipales de 2023, frente a {n(C19["CS"])} en 2019.'),
      ('¿En qué capitales tiene concejal Ciudadanos?', f'En {CS["capitales_concejal"][0]} y {CS["capitales_concejal"][1]}, uno en cada una.')]
alta('ciudadanos-concejales-2019-2023-23m', 'Los partidos en los ayuntamientos',
     f'Ciudadanos pasó de {n(C19["CS"])} concejales a {n(C23["CS"])} en cuatro años',
     f'En 2019 tenía concejales en {CS["capitales_concejal_2019"]} capitales; en 2023, en dos: {CS["capitales_concejal"][0]} y {CS["capitales_concejal"][1]}. Su mayor plaza es {M8[1]}, con {M8[3]} de {M8[4]} concejales. Las cifras no incluyen los {CS["tu_aragon"]["concejales"]} concejales de la coalición Ciudadanos-Tú Aragón.',
     C8, Q8, F_M, [F_INT, [CS_23J, 'Valencia Plaza, Cs renuncia a presentarse a las elecciones generales (30-5-2023)']],
     'Concejales, listas, votos y alcaldías de Ciudadanos en las municipales de 2019 y de 2023.',
     LIM, CAL)

# ================================================================================ 9. Podemos
PO = O['podemos']
FU = PO['fuera']
cerca = [r for r in FU if r[4] >= 4]
capf = [r for r in FU if r[0] in R.CAPITALES]
sin_cap = PO['capitales_lista'] - PO['capitales_concejal']
mad, zar, val = (next(r for r in FU if r[0] == c) for c in ('28079', '50297', '46250'))
g9 = figura('A las puertas', 'Voto de las listas de Podemos en las capitales donde no sacaron concejal, en porcentaje de los votos válidos (barrera del 5 %)',
            barras([(nm(r[1]), r[4], COL['PODEM'], p1(r[4]) + ' %') for r in capf[:12]], 6, 'Podemos sin concejal', W=640, ml=190, linea=(5, 'Barrera del 5 %')),
            F_M23, tabla=(['Municipio', 'Lista', 'Votos', '% de válidos'], [[nm(r[1]), r[2], n(r[3]), p1(r[4]) + ' %'] for r in capf]))
C9 = f'''
<p data-tipo="dato">En las municipales de 2023, las listas con Podemos en las siglas o en el nombre se presentaron en {PO['capitales_lista']} de las 52 capitales y se quedaron sin concejales en {sin_cap}. En 2019 tenían concejales en {PO['capitales_concejal_2019']} capitales; en 2023, en {PO['capitales_concejal']}. En las capitales pasaron de {PO['capitales_concejales_2019']} concejales a {PO['capitales_concejales']}.</p>
<p data-tipo="dato">En Madrid, Podemos-IU sacó {n(mad[3])} votos, el {p1(mad[4])} % de los válidos: a {p1(5 - mad[4])} puntos de la barrera del 5 % que hace falta para entrar en un ayuntamiento (Ley Electoral, art. 180). En Zaragoza se quedó en el {p1(zar[4])} % y en Valencia, en el {p1(val[4])} %. En {len(cerca)} municipios grandes se quedaron entre el 4 % y el 5 %.</p>
{g9}
<h2>Las cuentas de toda España</h2>
<p data-tipo="dato">Sumando todos los municipios, las listas con Podemos sacaron {n(C23['PODEM'])} concejales con {n(L23['PODEM'])} listas en 2023, frente a {n(C19['PODEM'])} con {n(L19['PODEM'])} en 2019.</p>
<p data-tipo="contexto">La cuenta de Podemos es la más difícil de hacer: casi nunca se presentó solo, y sus coaliciones cambian de nombre y de socios de una elección a otra (con IU, con Alianza Verde, dentro de Con Andalucía o de los Comuns). Por eso esta pieza cuenta las listas que llevan «Podemos» o «Podem» en las siglas o en el nombre oficial, y deja fuera a Más Madrid, Compromís y las listas de IU sin Podemos. En 2019, en el Ayuntamiento de Madrid, no hubo ninguna lista con Podemos en el nombre.</p>
<p data-tipo="contexto">En el Ayuntamiento de Madrid, la salida de Podemos-IU dejó la mayoría absoluta al PP de José Luis Martínez-Almeida, con 29 de los 57 concejales.</p>
'''
Q9 = [('¿Cuántos votos sacó Podemos en Madrid en las municipales de 2023?', f'{n(mad[3])}, el {p1(mad[4])} % de los válidos, por debajo de la barrera del 5 %.'),
      ('¿En cuántas capitales tiene concejales Podemos?', f'En {PO["capitales_concejal"]} de las 52, contando las listas que llevan Podemos en el nombre. En 2019, en {PO["capitales_concejal_2019"]}.')]
alta('podemos-sin-concejales-capitales-23m', 'Los partidos en los ayuntamientos',
     f'Las listas de Podemos se quedaron sin concejales en {sin_cap} de las {PO["capitales_lista"]} capitales donde se presentaron',
     f'En Madrid sacó el {p1(mad[4])} %, a {p1(5 - mad[4])} puntos de la barrera; en Zaragoza, el {p1(zar[4])} %. En 2019 tenía concejales en {PO["capitales_concejal_2019"]} capitales; en 2023, en {PO["capitales_concejal"]}.',
     C9, Q9, F_M, [F_INT, F_LOREG],
     'Concejales y votos de las listas con Podemos en el nombre en las municipales de 2019 y de 2023, sobre todo en las capitales.',
     LIM + ' Podemos: listas con «PODEM» en las siglas o en el nombre oficial; las coaliciones cambian de una elección a otra.', CAL + ' Barrera: 5 % de los votos válidos (candidaturas y blancos).')

# ================================================================================ 10. Concejalas
W23, W19 = S23['mujeres'], S19['mujeres']
mw = {p: pc(W23[p], C23[p]) for p in ('PSOE', 'PP', 'VOX')}
mw19 = {p: pc(W19[p], C19[p]) for p in ('PSOE', 'PP', 'VOX')}
tw, tw19 = pc(S23['total_mujeres'], T23), pc(S19['total_mujeres'], T19)
LEY = {(r['tramo'], r['anio']): r for r in O['mujeres_ley']}
lw = lambda t, p, a='2023': pc(*LEY[(t, a)][p])
g10a = figura('Concejalas por partido', 'Porcentaje de mujeres entre los concejales elegidos, en 2019 y 2023',
              barras([b for p in ('PSOE', 'PP', 'VOX') for b in ((f'{NOM[p]} · 2019', mw19[p], CLARO[p], p1(mw19[p]) + ' %'), (f'{NOM[p]} · 2023', mw[p], COL[p], p1(mw[p]) + ' %'))]
                     + [('Total · 2019', tw19, '#bbbbbb', p1(tw19) + ' %'), ('Total · 2023', tw, 'var(--muted)', p1(tw) + ' %')], 50, 'Mujeres concejales', W=640, ml=150),
              F_M + ' Sexo de cada concejal, del fichero de candidatos.',
              tabla=(['Partido', 'Concejalas 2023', 'Concejales 2023', '% mujeres 2023', '% mujeres 2019'],
                     [[NOM[p], n(W23[p]), n(C23[p]), p1(mw[p]) + ' %', p1(mw19[p]) + ' %'] for p in ('PSOE', 'PP', 'VOX')] + [['Todos los partidos', n(S23['total_mujeres']), n(T23), p1(tw) + ' %', p1(tw19) + ' %']]))
TRL = ['Hasta 3.000', 'De 3.001 a 5.000', 'Más de 5.000']
g10b = figura('Donde la ley obliga y donde no', 'Porcentaje de mujeres entre los concejales elegidos en 2023, por tamaño del municipio',
              barras([(f'{t} hab. · {NOM[p]}', lw(t, p), COL[p], p1(lw(t, p)) + ' %') for t in TRL for p in ('PSOE', 'PP', 'VOX')], 50, 'Mujeres por tamaño', W=640, ml=230),
              F_M23 + ' Tamaño: padrón a 1-1-2022.',
              tabla=(['Habitantes', 'PSOE', 'PP', 'Vox', 'Todos'], [[t] + [p1(lw(t, p)) + ' %' for p in ('PSOE', 'PP', 'VOX', 'total')] for t in TRL]))
C10 = f'''
<p data-tipo="dato">De los {n(T23)} concejales elegidos en las municipales de 2023, {n(S23['total_mujeres'])} son mujeres: el {p1(tw)} %. En el PSOE son el {p1(mw['PSOE'])} % de sus concejales; en el PP, el {p1(mw['PP'])} %, y en Vox, el {p1(mw['VOX'])} %. Los tres tienen más concejalas que en 2019, cuando eran el {p1(mw19['PSOE'])} %, el {p1(mw19['PP'])} % y el {p1(mw19['VOX'])} %.</p>
{g10a}
<h2>La diferencia está en los pueblos</h2>
<p data-tipo="dato">En los municipios de más de 5.000 habitantes, las mujeres son el {p1(lw('Más de 5.000', 'total'))} % de los concejales; en los de 3.000 o menos, el {p1(lw('Hasta 3.000', 'total'))} %. En los grandes, el PP ({p1(lw('Más de 5.000', 'PP'))} %) está cerca del PSOE ({p1(lw('Más de 5.000', 'PSOE'))} %). En los pequeños, el PP baja al {p1(lw('Hasta 3.000', 'PP'))} % y el PSOE, al {p1(lw('Hasta 3.000', 'PSOE'))} %. El PP tiene {n(LEY[('Hasta 3.000', '2023')]['PP'][1])} concejales en esos municipios, casi dos de cada tres de los suyos.</p>
{g10b}
<p data-tipo="contexto">En 2023, la ley obligaba a que cada lista tuviera al menos un 40 % de cada sexo, salvo en los municipios de 3.000 habitantes o menos (<a href="{LO_2007}">Ley Orgánica 3/2007</a>). Para el 23-M de 2027 cambia: la <a href="{LO_2024}">Ley Orgánica 2/2024</a> obliga a listas paritarias, con mujeres y hombres alternados, en los municipios de más de 5.000 habitantes; en los de 3.000 a 5.000 sigue la regla del 40 %, y en los de 3.000 o menos sigue sin exigirse nada.</p>
'''
Q10 = [('¿Qué porcentaje de concejales son mujeres?', f'El {p1(tw)} % de los elegidos en 2023: {n(S23["total_mujeres"])} de {n(T23)}.'),
       ('¿Qué cambia en las listas de 2027?', 'En los municipios de más de 5.000 habitantes, las listas tendrán que alternar mujeres y hombres (Ley Orgánica 2/2024).')]
alta('concejalas-psoe-pp-vox-23m', 'Los partidos en los ayuntamientos',
     f'El {p1(mw["PSOE"])} % de los concejales del PSOE son mujeres; en el PP, el {p1(mw["PP"])} %, y en Vox, el {p1(mw["VOX"])} %',
     f'La diferencia está en los pueblos de 3.000 habitantes o menos, donde la ley no obliga a la paridad: allí las mujeres son el {p1(lw("Hasta 3.000", "total"))} % de los concejales.',
     C10, Q10, F_M, [F_INT, [LO_2007, 'BOE, Ley Orgánica 3/2007, para la igualdad efectiva de mujeres y hombres'], [LO_2024, 'BOE, Ley Orgánica 2/2024, de representación paritaria']],
     'El porcentaje de mujeres entre los concejales de cada partido en las municipales de 2019 y de 2023, por tamaño del municipio.',
     LIM + ' Mide a los concejales elegidos el día de la elección, no a los que se sientan hoy en el pleno tras renuncias y sustituciones.',
     CAL + ' Sexo: el del fichero de candidatos de Interior.')

# ================================================================================ 11. Lista más votada
CM, CM19 = O['capitales_mas_votada'], O['capitales_mas_votada_2019']
MP29 = O['mas_votada_29n']
POB = O['mas_votada_pob']
g11a = figura('Las capitales', 'Capitales de provincia, Ceuta y Melilla donde cada partido fue la lista más votada en las municipales',
              pares([('PP', CM19.get('PP', 0), CM['PP']), ('PSOE', CM19.get('PSOE', 0), CM['PSOE'])], 52, 'Capitales por partido'), F_M,
              tabla=(['Lista más votada', '2019', '2023'], [['PP', n(CM19.get('PP', 0)), n(CM['PP'])], ['PSOE', n(CM19.get('PSOE', 0)), n(CM['PSOE'])],
                                                            ['Podemos y sus coaliciones', n(CM19.get('PODEM', 0)), n(CM.get('PODEM', 0))], ['Otras', n(CM19.get('OTRA', 0)), n(CM.get('OTRA', 0))]]))
g11b = figura('Todos los municipios', 'Municipios donde cada partido fue la lista más votada (en los de listas abiertas, la de más concejales)',
              pares([('PP', MV19['PP'], MV23['PP']), ('PSOE', MV19['PSOE'], MV23['PSOE'])], 3500, 'Municipios por partido'), F_M,
              tabla=(['Lista más votada', '2019', '2023', '29N (generales)'], [['PP', n(MV19['PP']), n(MV23['PP']), n(MP29.get('PP', 0))], ['PSOE', n(MV19['PSOE']), n(MV23['PSOE']), n(MP29.get('PSOE', 0))],
                                                                               ['Vox', n(MV19['VOX']), n(MV23['VOX']), n(MP29.get('VOX', 0))], ['Ciudadanos', n(MV19['CS']), n(MV23['CS']), '–']]))
C11 = f'''
<p data-tipo="dato">En las municipales de 2023, el PP fue la lista más votada en {CM['PP']} de las 52 capitales de provincia, Ceuta y Melilla, y el PSOE, en {CM['PSOE']}. En 2019 era al revés: el PSOE ganó en {CM19['PSOE']} y el PP, en {CM19['PP']}. En las demás ganaron listas de otros partidos, como el PNV en Bilbao o EH Bildu en Vitoria.</p>
{g11a}
<h2>En todos los municipios</h2>
<p data-tipo="dato">Contando todos los municipios, el PP fue la lista más votada en {n(MV23['PP'])} y el PSOE, en {n(MV23['PSOE'])}: {n(MV23['PP'] - MV23['PSOE'])} más para el PP. En 2019 ya iba delante, pero por menos: {n(MV19['PP'])} frente a {n(MV19['PSOE'])}. En los municipios donde ganó el PP viven {p1(POB['PP'] / 1e6)} millones de personas; donde ganó el PSOE, {p1(POB['PSOE'] / 1e6)} millones.</p>
<p data-tipo="dato">El 29N, en las generales, el PP fue el más votado en {n(MP29['PP'])} municipios y el PSOE, en {n(MP29['PSOE'])}. Vox, en {MP29['VOX']}; en las municipales de 2023, en {MV23['VOX']}.</p>
{g11b}
<p data-tipo="contexto">Ser la lista más votada no es tener la alcaldía. Si ninguna lista tiene la mayoría absoluta, el alcalde sale de los pactos del pleno, y solo si nadie suma la mitad más uno lo es el cabeza de la lista más votada (Ley Electoral, art. 196). Las mayorías absolutas de 2023, en {L('mayorias-absolutas-ayuntamientos-23m', 'esta pieza')}.</p>
'''
Q11 = [('¿En cuántas capitales ganó el PP las municipales de 2023?', f'Fue la lista más votada en {CM["PP"]} de las 52. El PSOE, en {CM["PSOE"]}.'),
       ('¿En cuántos municipios fue el PP la lista más votada?', f'En {n(MV23["PP"])}, frente a {n(MV23["PSOE"])} del PSOE.')]
alta('pp-lista-mas-votada-capitales-23m', 'Los partidos en los ayuntamientos',
     f'El PP fue la lista más votada en {CM["PP"]} capitales en 2023; en 2019, el PSOE lo fue en {CM19["PSOE"]}',
     f'En todos los municipios, el PP fue la más votada en {n(MV23["PP"])} y el PSOE, en {n(MV23["PSOE"])}. Allí donde ganó el PP viven {p1(POB["PP"] / 1e6)} millones de personas.',
     C11, Q11, F_M, [F_INT, F_LOREG],
     'La lista más votada en cada municipio y en cada capital en las municipales de 2019 y de 2023, y en las generales del 29N.',
     LIM + ' En los municipios de listas abiertas cuenta la lista con más concejales; los empates no cuentan. Más votada no es alcaldía.',
     CAL + ' Empates: los municipios donde las dos primeras listas sacan los mismos votos (o concejales, en listas abiertas) no se asignan.')

print(len(PIEZAS), 'piezas:', ', '.join(PIEZAS))
