"""Veinte piezas cortas de rarezas de barrios, localidades y comunidades, de cara al 23-M de 2027.

Nacho, 14-12-2026: «¿Buscamos más piezas para rarezas? Cosas concretas de barrios y localidades? Y de las CCAA? Preséntame 20
titulares»; 17-12-2026: «Todas». Una pieza por titular, con los slugs que se le pasaron para las ilustraciones
(/mnt/project-files/actualidad/slugs/rarezas-23m-veinte-piezas.md).

Datos:
- Barrios y localidades: datos/rarezas2_23m.json (rarezas2_23m_datos.py): municipales de 2023 por mesa y fichero oficial por
  municipio de Interior; generales de 2023 y del 29N por sección.
- Comunidades: las actas oficiales de cada Junta Electoral, en los boletines enlazados en OFICIAL (más abajo). Los escaños se
  recalculan con D'Hondt y la barrera de cada ley para comprobar que cuadran, y para medir cuántos votos decidieron el último.
Salida: actualidad/src/<slug>.html y datos/rarezas2_23m/<slug>.json (título, entradilla y fuentes, para construir.py).
Uso, desde la raíz: python3 actualidad/src/resumenes/rarezas2_23m.py
"""
import json

import mapa23m
import comun
from comun import BASE, SRC, barras, esc, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p1 = lambda v: n(v, 1)
FECHA, FECHA_ISO = '17 de diciembre de 2026', '2026-12-17'
DATOS = SRC / 'resumenes' / 'datos'
D = json.load(open(DATOS / 'rarezas2_23m.json', encoding='utf-8'))
NS, MU = D['nombre_sec'], D['municipio']
SALIDA_META = DATOS / 'rarezas2_23m'
SALIDA_META.mkdir(exist_ok=True)

COLF = {'PP': 'var(--pp)', 'PSOE': 'var(--psoe)', 'VOX': 'var(--vox)', 'BILDU': 'var(--bildu)', 'PNV': 'var(--pnv)', 'ERC': 'var(--erc)',
        'JUNTS': 'var(--junts)', 'BNG': 'var(--bng)', 'CC': 'var(--cc)', 'CS': '#eb6109', 'IZQ': 'var(--sumar)', 'OTRO': '#8c6d4f',
        'SUMAR': 'var(--sumar)', 'PODEMOS': '#6b2c91', 'SALF': '#7a7a7a', 'AA': '#3aa655', 'CUP': '#e8c400', 'UPN': '#0f4c8a', 'OTROS': 'var(--otros)',
        'LOCAL': '#8c6d4f', 'PRC': '#a0c42d', 'MM': '#a2275f', 'GB': '#e2651f', 'CONTIGO': '#6b2c91', 'CPM': '#2f8f5b', 'IUMP': '#b3001b',
        'FORO': '#1b4f8a', 'SML': '#c27c0e'}
NOMG = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'SUMAR': 'Sumar', 'IZQ': 'Sumar', 'PODEMOS': 'Podemos', 'SALF': 'SALF', 'ERC': 'ERC', 'JUNTS': 'Junts',
        'CUP': 'CUP', 'PNV': 'PNV', 'BILDU': 'EH Bildu', 'BNG': 'BNG', 'CC': 'Coalición Canaria', 'AA': 'Adelante Andalucía', 'OTROS': 'Otros'}
SIGLAS = {'PSC-CP': 'PSC', 'PSOE-A': 'PSOE', 'ERC - AM': 'ERC', 'ERC-AM': 'ERC', 'CM': 'Junts', 'BCOMÚP - C': 'Badalona en Comú', 'GBEC-MCAT': 'Guanyem Badalona',
          'VOX': 'Vox', 'VALENTS': 'Valents', 'PSDEG-PSOE': 'PSdeG-PSOE', 'B.N.G.': 'BNG', 'CS': 'Ciudadanos', 'PODEMOS-EU-AV': 'Podemos-EU',
          'LL100X100': 'La Línea 100x100', 'IU ANDALUCÍA': 'IU', 'PODEMOS': 'Podemos', 'TXT': 'Tot per Terrassa', 'TECP - C': 'Terrassa en Comú',
          'CUP-AMUNT': 'CUP', 'CUP - AMUNT': 'CUP', 'MM-VQ': 'Más Madrid', 'PODEMOS-IU-AV': 'Podemos-IU', 'PC-LV': 'PC-LV', 'ILUSIONA': 'Ilusiona Almonte',
          'MESA': 'MESA', 'IXA': 'IxA', 'CON ANDALUCÍA': 'Con Andalucía', 'EH BILDU': 'EH Bildu', 'UNION DEL PUEBLO NAVARRO': 'UPN', 'CCA': 'Coalición Canaria',
          'EAJ-PNV': 'PNV', 'TRIASXBCN-CM': 'Trias per Barcelona', 'PSIB-PSOE': 'PSIB-PSOE', 'XAV': 'XAV', 'LLIBERTAT LLUCMAJOR': 'Llibertat Llucmajor',
          'ARA VIC - ARA PL': 'Ara Vic', 'CIUCA': 'CIUCA', 'SCECP - C': 'Sant Cugat en Comú', 'FNC': 'Front Nacional de Catalunya', 'ARA PL': 'Ara Manresa',
          'FEM MANRESA - ALTERNATIVA MUNICIPALISTA (FEM - AMU': 'Fem Manresa', 'U.P.L.': 'UPL', 'ENS UNEIX': 'Ens Uneix', 'OLEP': 'OLEP'}
sg = lambda s: SIGLAS.get(s, s)
INTERIOR = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/'
LOREG = 'https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672'
F_MESA = 'Fuente: Ministerio del Interior, municipales del 28 de mayo de 2023 por mesa electoral, agregadas por sección censal. Cálculo propio.'
F_MUN = 'Fuente: Ministerio del Interior, municipales del 28 de mayo de 2023 (fichero oficial por municipio). Cálculo propio.'
F_GEN = ('Fuente: Ministerio del Interior: municipales del 28 de mayo de 2023 (fichero oficial por municipio), generales del 23 de julio de 2023 y '
         'escrutinio del 29N, por mesa y sin voto exterior. Cálculo propio.')
ESTILO_SEC = '<style>.mapa-sec .m-bot{display:none}</style>\n'
JS_SEC = '\n<script src="../datos-secciones-29n/mapa-secciones.js" defer></script>\n'


def msec(ciudad, f='mapa-m23'):
    return f'<figure class="mapa-sec" data-src="../datos-ciudades-23m/{ciudad}/{f}.json"></figure>'


def nsec(s):
    """Nombre de la sección como lo enseña el mapa de su ciudad: «Barrio · secc. 06-003» o «Sección 02-010»."""
    return NS[s][0] if s in NS else f'Sección {s[5:7]}-{s[7:]}'


def nm(c):
    return MU[c][0].split('/')[0] if c in MU else c


def js(datos):
    for o in datos['M23'].values():
        mapa23m.compacta(o)
    return '<script>const D=' + json.dumps(datos, ensure_ascii=False, separators=(',', ':')) + ';' + mapa23m.JS + '</script>\n'


def filas_pop(filas):
    """Filas del fichero oficial [siglas, familia, votos, %, concejales] -> filas de la ventana del mapa municipal."""
    return [[esc(sg(s)), COLF.get(f, '#8c6d4f'), v, round(10 * p), c] for s, f, v, p, c in filas]


def bar_partidos(filas, maximo=None, et='Voto', fam=1, ml=200):
    """filas: [nombre, familia/color, valor %]."""
    mx = maximo or max(v for _, _, v in filas)
    return barras([(nom, v, COLF.get(f, f), p1(v) + ' %') for nom, f, v in filas], mx, et, W=640, ml=ml)


PIEZAS, CIF = [], {}


SALIDA_CIFRAS = SRC / 'resumenes' / 'datos' / 'cifras_rarezas2_23m'
SALIDA_CIFRAS.mkdir(exist_ok=True)


def alta(slug, corto, h1, dek, cuerpo, preguntas, foot, fuentes, compara, limites, calculo, figura_i=0, scripts='', lugar='España', secciones=False, **extra):
    if secciones:
        cuerpo, scripts = ESTILO_SEC + cuerpo, scripts + JS_SEC
    PIEZAS.append(slug)
    ENL = (f'{L("rarezas-municipales-autonomicas-2023-23m", "Las rarezas de 2023")} · {L("sorteos-empates-concejales-alcaldes-23m", "Sorteos y empates")} · '
           f'{L("calendario-elecciones-mayo-2027-23m", "El calendario del 23-M")}')
    pieza(slug, corto, h1, dek, FECHA, mapa23m.ESTILO + cuerpo if 'data-m23' in cuerpo else cuerpo, preguntas, ENL, foot, scripts=scripts)
    meta = dict(slug=slug, fecha=FECHA_ISO, titulo=h1, entradilla=dek, antetitulo=corto, figura=figura_i, lugar=lugar,
                compara=compara, limites=limites, calculo=calculo + ' Script: actualidad/src/resumenes/rarezas2_23m.py (datos de rarezas2_23m_datos.py).',
                fuentes=fuentes, **extra)
    (SALIDA_META / f'{slug}.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    # registro de cifras para la verificación: cada número que formateó n() desde la pieza anterior, con su valor sin redondear
    vistos = {}
    for t_, v_ in comun.CIFRAS:
        vistos.setdefault(t_, v_)
    comun.CIFRAS.clear()
    (SALIDA_CIFRAS / f'{slug}.json').write_text(json.dumps({'texto': vistos}, ensure_ascii=False, indent=0), encoding='utf-8')


F_INT = [INTERIOR, 'Ministerio del Interior, resultados electorales (área de descargas): municipales de 2023, generales de 2023 y 29N']
LIM_SEC = ('Las secciones son las de 2023; su censo, el de las mesas, incluye a los europeos inscritos. Las secciones describen barrios, no personas. '
           'Los municipios de hasta 250 habitantes votan con listas abiertas y no entran. Sin voto exterior.')
CAL_SEC = 'Porcentajes sobre votos válidos (candidaturas y blancos) de cada sección, con todas las candidaturas. Participación: votantes / censo de las mesas.'

# ================================================================================ 1. Villa de Vallecas
V1 = D['vallecas']
assert V1['vot'] == 100 and V1['censo'] == 1323 and V1['ranking'][0][0] == '2807918045'
pg23 = 100 * V1['g23'][1] / V1['g23'][0]
pg26 = 100 * V1['g26'][1] / V1['g26'][0]
R1 = V1['ranking'][:10]
g1a = figura('La participación más baja de las grandes ciudades', f'Las diez secciones censales con menos participación en las municipales de 2023, entre las {n(V1["n_big"])} de las {V1["ciudades_big"]} ciudades de más de 100.000 habitantes',
             barras([(f'{c} · {nsec(s).split(" · ")[0] if s in NS and "·" in nsec(s) else nsec(s)}', p, 'var(--muted)', p1(p) + ' %') for s, c, ce, vo, p in R1], 30, 'Participación', W=640, ml=290),
             F_MESA, tabla=(['Sección', 'Ciudad', 'Censo', 'Votantes', 'Participación'], [[nsec(s), c, n(ce), n(vo), p1(p) + ' %'] for s, c, ce, vo, p in R1]))
g1b = figura('Tres elecciones en la misma sección', 'Participación en la sección 18-045 de Madrid (Villa de Vallecas) y en toda la ciudad',
             barras([('Municipales, mayo de 2023', V1['part'], 'var(--muted)', p1(V1['part']) + ' %'), ('Generales, julio de 2023', pg23, 'var(--muted)', p1(pg23) + ' %'),
                     ('Generales del 29N', pg26, 'var(--muted)', p1(pg26) + ' %'), ('Madrid, municipales de 2023', V1['madrid_part'], '#bbbbbb', p1(V1['madrid_part']) + ' %')],
                    100, 'Participación', W=640, ml=230),
             F_GEN.replace('fichero oficial por municipio', 'por mesa') + ' Ciudad: participación de todas sus mesas.')
F1 = V1['filas']
CANADA = 'https://www.ultimahora.es/noticias/comunidades/2023/08/09/1991821/comunidad-plantea-lineas-alta-tension-sectores-canada-real-luz-desde-hace-mas-dos-anos.html'
C1 = f'''
<p data-tipo="dato">En la sección 18-045 de Madrid, en el sur del distrito de Villa de Vallecas, había {n(V1['censo'])} electores en las municipales del 28 de mayo de 2023 y fueron a votar {V1['vot']}: el {p1(V1['part'])} %. Es la participación más baja de las {n(V1['n_big'])} secciones de las {V1['ciudades_big']} ciudades de más de 100.000 habitantes. En todo Madrid votó el {p1(V1['madrid_part'])} %.</p>
<p data-tipo="contexto">Es una sección enorme y casi vacía de calles: en el mapa ocupa el sureste del distrito, con la parte de la Cañada Real Galiana que cruza Villa de Vallecas y el entorno de Valdemingómez. Los sectores 5 y 6 de la Cañada Real llevaban sin luz desde octubre de 2020, según <a href="{CANADA}">Europa Press</a>.</p>
{g1a}
<h2>Cien votos</h2>
<p data-tipo="dato">De esos {V1['vot']} votos, {F1[0][2]} fueron al {sg(F1[0][0])}, {F1[1][2]} a {sg(F1[1][0])}, {F1[2][2]} al {sg(F1[2][0])}, {F1[3][2]} a {sg(F1[3][0])} y {F1[4][2]} a {sg(F1[4][0])}. Votaron en {V1['mesas']} mesas.</p>
<p data-tipo="dato">No es un accidente de un día. En las generales de julio de 2023 votaron {V1['g23'][1]} de {n(V1['g23'][0])} electores ({p1(pg23)} %), y el 29N, {V1['g26'][1]} de {n(V1['g26'][0])} ({p1(pg26)} %): la participación casi se triplicó desde las municipales, pero sigue a mucha distancia del resto de la ciudad.</p>
{g1b}
<h2>Las siguientes</h2>
<p data-tipo="dato">Detrás, a mucha distancia, vienen una sección del Polígono Sur de Sevilla ({p1(R1[1][4])} %) y una de Málaga ({p1(R1[2][4])} %). En el otro extremo, una sección de Aravaca, también en Madrid, llegó al {p1(V1['max'][0][4])} %.</p>
{msec('madrid')}
<p data-tipo="contexto">El mapa enseña la lista más votada en cada sección de Madrid en las municipales de 2023; toca una sección para ver sus votos y su participación. La lista de los barrios que menos votan, en {L('barrios-donde-vota-menos-de-la-mitad', 'los barrios donde vota menos de la mitad')}.</p>
'''
Q1 = [('¿Dónde se vota menos en Madrid?', f'En la sección 18-045 de Villa de Vallecas, que incluye la Cañada Real: en las municipales de 2023 votó el {p1(V1["part"])} % ({V1["vot"]} de {n(V1["censo"])} electores), y el 29N, el {p1(pg26)} %.'),
      ('¿Cuál fue la participación en las municipales de 2023 en Madrid?', f'El {p1(V1["madrid_part"])} % de los electores de sus mesas.')]
alta('villa-de-vallecas-seccion-menos-vota-23m', 'Rarezas del 23-M',
     f'En una sección de Villa de Vallecas votó el {p1(V1["part"])} %: la participación más baja de una gran ciudad en las municipales',
     f'De {n(V1["censo"])} electores, fueron a votar {V1["vot"]}. Es la sección de la Cañada Real, y en las generales tampoco llegó al 25 %.',
     C1, Q1, F_GEN, [F_INT, [CANADA, 'Europa Press (Última Hora), los sectores 5 y 6 de la Cañada Real, sin luz desde octubre de 2020']],
     'La participación de cada sección censal de las ciudades de más de 100.000 habitantes en las municipales de 2023, y la de la sección 18-045 de Madrid en las generales de 2023 y del 29N.',
     LIM_SEC, CAL_SEC, figura_i=0, lugar='Madrid', secciones=True)

# ================================================================================ 2. Badalona, PP
B = D['badalona']
ppm = next(f for f in B['oficial'] if f[0] == 'PP')
ppg = next(f for f in B['g23']['partidos'] if f[0] == 'PP')
ppn = next(f for f in B['g26']['partidos'] if f[0] == 'PP')
assert ppm[3] == 55.7 and ppg[2] == 16.6
ej_m, ej_g = 100 * B['sec_ej_m'][0] / B['sec_ej_m'][1], 100 * B['sec_ej_g'][0] / B['sec_ej_g'][1]
g2a = figura('El mismo PP, dos elecciones', 'Voto al PP en Badalona, en porcentaje de los votos válidos',
             barras([('Municipales, 28 de mayo de 2023', ppm[3], 'var(--pp)', p1(ppm[3]) + ' %'), ('Generales, 23 de julio de 2023', ppg[2], 'var(--pp)', p1(ppg[2]) + ' %'),
                     ('Generales del 29N', ppn[2], 'var(--pp)', p1(ppn[2]) + ' %')], 60, 'Voto al PP', W=640, ml=230),
             F_GEN, tabla=(['Elección', 'Votos del PP', '% de válidos'], [['Municipales 2023', n(ppm[2]), p1(ppm[3]) + ' %'], ['Generales 2023', n(ppg[1]), p1(ppg[2]) + ' %'], ['29N', n(ppn[1]), p1(ppn[2]) + ' %']]))
g2b = figura('Las secciones donde más cayó', 'Voto al PP en mayo (municipales) y julio de 2023 (generales), en las cinco secciones de Badalona con la mayor diferencia',
             barras([(nsec(s) + ' · mayo', m, 'var(--pp)', p1(m) + ' %') for s, m, g, d in B['top_caida'][:3]] + [(nsec(s) + ' · julio', g, '#9cc4e8', p1(g) + ' %') for s, m, g, d in B['top_caida'][:3]],
                    80, 'Voto al PP por sección', W=640, ml=270),
             F_MESA + ' Generales de julio de 2023 por sección, sin voto exterior.',
             tabla=(['Sección', 'Municipales', 'Generales', 'Diferencia (puntos)'], [[nsec(s), p1(m) + ' %', p1(g) + ' %', p1(d)] for s, m, g, d in B['top_caida']]))
ALB = A + 'albiol-badalona-pp-29n/'
C2 = f'''
<p data-tipo="dato">En las municipales del 28 de mayo de 2023, el PP de Xavier García Albiol sacó en Badalona {n(ppm[2])} votos, el {p1(ppm[3])} %, y {ppm[4]} de los 27 concejales: la mayoría absoluta. Dos meses después, en las generales del 23 de julio, el PP sacó en la misma ciudad {n(ppg[1])} votos, el {p1(ppg[2])} %. Ganó el PSOE, con el {p1(B['g23']['partidos'][0][2])} %.</p>
{g2a}
<h2>Sección a sección</h2>
<p data-tipo="dato">El PP fue la lista más votada en {B['pp_gana']} de las {B['secciones']} secciones de Badalona en las municipales, y pasó del 50 % en {B['pp_mas50']}. En todas sacó menos en las generales: la caída va de {p1(B['caida_min'])} a {p1(B['caida_max'])} puntos, con una mediana de {p1(B['caida_mediana'])}.</p>
<p data-tipo="dato">En la sección 06-003, en el barrio de Pomar, el PP sacó en mayo {B['sec_ej_m'][0]} de {B['sec_ej_m'][1]} votos válidos ({p1(ej_m)} %), y en julio, {B['sec_ej_g'][0]} de {B['sec_ej_g'][1]} ({p1(ej_g)} %).</p>
{g2b}
{msec('badalona')}
<p data-tipo="contexto">Las municipales premian al alcalde y las generales, a los partidos. Badalona es el caso más claro de esa diferencia en una gran ciudad catalana. El 29N el PP subió al {p1(ppn[2])} %, todavía lejos de su resultado municipal: lo contamos en {L('albiol-badalona-pp-29n', 'la pieza sobre Albiol y el 29N')} y en {L('badalona-municipales-23m', 'la historia electoral de Badalona')}.</p>
'''
Q2 = [('¿Cuánto sacó el PP en Badalona en las municipales de 2023?', f'{n(ppm[2])} votos, el {p1(ppm[3])} %, y {ppm[4]} de 27 concejales.'),
      ('¿Y en las generales?', f'El {p1(ppg[2])} % en julio de 2023 y el {p1(ppn[2])} % el 29N.')]
alta('badalona-albiol-municipales-generales-23m', 'Rarezas del 23-M',
     f'El PP de Albiol sacó el {p1(ppm[3])} % en las municipales de Badalona y el {p1(ppg[2])} % dos meses después, en las generales',
     f'En una sección pasó del {p1(ej_m)} % al {p1(ej_g)} %. Ganó en {B["pp_gana"]} de las {B["secciones"]} secciones en mayo, y en julio sacó menos en todas.',
     C2, Q2, F_GEN, [F_INT, [ALB, 'Mapa Electoral, Albiol y el PP en Badalona el 29N']],
     'El voto al PP en Badalona en las municipales de mayo de 2023, en las generales de julio de 2023 y el 29N, por ciudad y por sección.',
     LIM_SEC + ' Municipales y generales no son comparables uno a uno: en las municipales se vota a candidatos a alcalde.', CAL_SEC, figura_i=0, lugar='Badalona', secciones=True)

# ================================================================================ 3. Vox gana 29 secciones (reportaje: alcaldías y pueblos)
VX = D['vox']
assert VX['gana'] == 29 and VX['con_lista'] == 26867 and VX['gana_g26'] == 455 and VX['mun_g26'] == 78
PM = VX['por_municipio']
AV = VX['abiertas']   # municipios de listas abiertas: mayoría de concejales de Vox
CE = VX['cerradas']
UNA = [x for x in VX['municipios_gana'] if x[3] == 1]   # pueblos de una sola sección donde Vox fue la más votada
MG = VX['municipios_gana']
FG = VX['filas_gana']
GANA = len(MG) + len(AV['mayoria'])
assert GANA == 31
NUM = {4: 'cuatro', 7: 'siete', 8: 'ocho', 9: 'nueve'}
PUB = 'https://www.publico.es/politica/radiografia-33-alcaldias-vox-tres-mujeres-12-exediles-pp-gobiernan-espana-vaciada.html'
TOB = 'https://theobjective.com/espana/politica/2023-06-17/vox-140-ciudades-capitales-provincia/'
fv = lambda i, s: [f for f in FG[i]['filas'] if f[0] == s][0]          # fila de una lista en un municipio de listas cerradas
TO, PU = VX['pactos']['19280'], VX['pactos']['13068']
tv = lambda F, s: [f for f in F if f[0] == s][0]
MAY = VX['mayores_g26']
g3c = figura('De mayo a noviembre', 'Secciones censales donde Vox fue el partido más votado, sin empates en cabeza',
             barras([('Municipales, mayo de 2023', VX['gana'], 'var(--vox)', n(VX['gana'])),
                     ('Generales, julio de 2023', VX['gana_g23'], 'var(--vox)', n(VX['gana_g23'])),
                     ('Generales, 29N de 2026', VX['gana_g26'], 'var(--vox)', n(VX['gana_g26']))],
                    VX['gana_g26'], 'Secciones ganadas por Vox en tres elecciones', W=640, ml=210),
             F_GEN + ' En las municipales, solo los municipios de listas cerradas, los de más de 250 habitantes.',
             tabla=(['Elección', 'Secciones', 'Municipios'],
                    [['Municipales, mayo de 2023', n(VX['gana']), n(len(MG))], ['Generales, julio de 2023', n(VX['gana_g23']), n(VX['mun_g23'])],
                     ['Generales, 29N de 2026', n(VX['gana_g26']), n(VX['mun_g26'])]]))
FILAS_P = ([[c, n(p), f'{fv(i, "VOX")[4]} de {FG[i]["esc"]}', p1(fv(i, 'VOX')[3]) + ' %', 'Cerrada: lista más votada'] for i, c, p, _ in MG]
           + [[c, n(p), f'{k} de {t}', '', 'Abierta: mayoría de concejales'] for _, c, p, k, t in sorted(AV['mayoria'], key=lambda r: -r[2])]
           + [[c, n(p), f'{k} de {t}', '', 'Abierta: empate en cabeza'] for _, c, p, k, t in AV['empate']])
g3p = figura('Los pueblos donde ganó Vox', f'Voto a Vox en los {len(MG)} municipios de listas cerradas donde fue la lista más votada en las municipales de 2023. En la tabla, también los {len(AV["mayoria"])} de listas abiertas donde se llevó la mayoría de los concejales y los {len(AV["empate"])} donde empató',
             barras([(c, fv(i, 'VOX')[3], 'var(--vox)', p1(fv(i, 'VOX')[3]) + ' %') for i, c, *_ in MG], 60, '% de Vox en los pueblos donde fue la lista más votada', W=640, ml=190),
             F_MUN + ' Población: padrón de 2022, la del fichero oficial.',
             tabla=(['Municipio', 'Habitantes', 'Concejales de Vox', '% de Vox', 'Lista'], FILAS_P))
g3a = figura('Las secciones de mayo', f'Secciones censales donde Vox fue la lista más votada en las municipales de 2023, por municipio ({VX["gana"]} en total)',
             barras([(c, k, 'var(--vox)', str(k)) for _, c, k in PM[:10]], max(k for *_, k in PM), 'Secciones ganadas por Vox', W=640, ml=200),
             F_MESA + ' Sin las secciones con empate en cabeza.',
             tabla=(['Sección', 'Municipio', 'Votos de Vox', '% de Vox', 'Segunda lista'],
                    [[nsec(s), c, n(v), p1(p) + ' %', f'{sg(f[1][0])} ({n(f[1][2])})'] for s, c, v, p, f in VX['lista']]))
CAP = [x for x in VX['lista'] if x[0][:5] in ('07040', '30030')]
C3 = f'''
<p data-tipo="contexto">Valdelageve tiene {n(66)} habitantes, olivos y cerezos, y queda en Salamanca, cerca ya de la provincia de Cáceres. Su alcalde, Crescencio Martín Matas, revalidó el cargo en mayo de 2023 con Vox. Antes había gobernado el pueblo con el PP, en 2019, y con el PSOE, en 2015 y en 2007, <a href="{PUB}">según contó a Público</a>. Es uno de los 33 alcaldes que sacó Vox en las municipales de 2023, frente a los siete que tenía.</p>
<p data-tipo="contexto">El recuento es de Público, que en julio de 2023 hizo la <a href="{PUB}">radiografía de esas 33 alcaldías</a>: ninguno de los municipios supera los {n(7800)} habitantes, 16 tienen menos de 100 y solo cinco pasan de {n(1000)}: Náquera (Valencia), La Puebla de Don Rodrigo (Ciudad Real), Torrejón del Rey (Guadalajara), Rascafría (Madrid) y Puente de Génave (Jaén). La mayoría están en Castilla y León y Castilla-La Mancha. Solo tres los gobierna una mujer: Belén Manzano en Torrejón del Rey, María Luisa López en La Puebla de Don Rodrigo y Lourdes García Montes en Becedillas (Ávila). Y muchos de los alcaldes ya lo habían sido con otras siglas: «la mayoría de estas conquistas han supuesto cambios de chaqueta», resume el diario.</p>
{g3c}
<h2>Ganar el pueblo y ganar la alcaldía</h2>
<p data-tipo="dato">Los datos del Ministerio del Interior cuentan otra cosa, que se parece pero no es lo mismo: dónde fue Vox la lista más votada. En los municipios de más de 250 habitantes, que votan con listas cerradas, ganó en {len(MG)}, el mayor de ellos Náquera, con {n(MG[0][2])} habitantes, donde sacó {fv(MG[0][0], 'VOX')[4]} de los {FG[MG[0][0]]['esc']} concejales. Solo en dos tuvo mayoría absoluta: Puente de Génave, con {fv('23071', 'VOX')[4]} de {FG['23071']['esc']} concejales y el {p1(fv('23071', 'VOX')[3])} % de los votos, y Roales (Zamora), con {fv('49178', 'VOX')[4]} de {FG['49178']['esc']} y el {p1(fv('49178', 'VOX')[3])} %. En el otro extremo, en El Hornillo (Ávila) le bastó el {p1(fv('05100', 'VOX')[3])} % para quedar primero, dos votos por delante de la segunda lista.</p>
<p data-tipo="dato">Los municipios más pequeños votan con listas abiertas, a personas y no a partidos. En {len(AV['mayoria'])} de ellos, la mayoría de los concejales elegidos iban en las candidaturas de Vox: Valdelageve, Sequeros y Madroñal (Salamanca), Cardeñuela Riopico y Berzosa de Bureba (Burgos), Barruelo del Valle y La Mudarra (Valladolid), Santa María de las Hoyas y Villasayas (Soria), entre otros. En otros {len(AV['empate'])}, Becedillas entre ellos, empató en cabeza. Suman {GANA} municipios ganados, todos por debajo de los {n(8000)} habitantes.</p>
<p data-tipo="dato">Los dos recuentos no casan uno a uno porque el alcalde lo elige el pleno. En Torrejón del Rey ganó el PSOE, con {tv(TO, 'PSOE')[4]} de los 13 concejales; Vox y el PP sacaron {tv(TO, 'VOX')[4]} cada uno, con {n(tv(TO, 'VOX')[2])} y {n(tv(TO, 'PP')[2])} votos, y fue el concejal de Contigo el que <a href="{PUB}">decidió que la alcaldesa fuera la candidata de Vox</a> y no el del PP. En La Puebla de Don Rodrigo, el PSOE ganó con el {p1(tv(PU, 'PSOE')[3])} % y Vox, segundo con el {p1(tv(PU, 'VOX')[3])} %, se quedó con la alcaldía.</p>
{g3p}
<h2>Cambios de chaqueta</h2>
<p data-tipo="contexto">En los pueblos se vota a la persona más que al partido, y Vox ganó muchos de ellos con candidatos que ya mandaban allí. Mauricio Ángulo gobernó Sequeros durante doce años con el PP; en mayo de 2023 se presentó con todo su equipo en las listas de Vox y revalidó sus cuatro concejales, <a href="{PUB}">según Público</a>. En Santa María de las Hoyas, la lista del PP fue sustituida por la de Vox, con un alcalde, Paul Emmanuel Michel, que ya había ganado en 2011 con los populares. En Villasayas, Miguel Contreras, que gobernó con el PP en 2007, se llevó 24 votos de los 58 vecinos del pueblo. Algunos de estos pueblos ya conocían a Vox: Cardeñuela Riopico y Barruelo del Valle estuvieron entre las tres primeras alcaldías del partido, en 2015, y Roales y Hontecillas llegaron en 2019.</p>
<h2>Las secciones de mayo</h2>
<p data-tipo="dato">En las ciudades, Vox apenas fue primero en ningún barrio. Presentó {n(CE['listas'])} listas en los municipios de listas cerradas y sacó {n(CE['votos'])} votos, el {p1(CE['pct'])} % de los válidos, y {n(CE['concejales'])} concejales en {n(CE['mun_concejales'])} municipios; en los de listas abiertas, sus candidaturas lograron otros {n(AV['electos'])} concejales en {n(AV['con_electos'])} pueblos. Pero solo fue la lista más votada en {VX['gana']} de las {n(VX['con_lista'])} secciones censales donde se presentó: el {n(100 * VX['gana'] / VX['con_lista'], 2)} %.</p>
<p data-tipo="dato">La ciudad donde más secciones ganó fue Palma, con {PM[0][2]}, seguida de Murcia, con {PM[1][2]}, y Náquera, con {PM[2][2]}. En el resto, una o dos: en Llucmajor, Orihuela, El Ejido, Lorca o Terrassa, y en {NUM[len(UNA)]} pueblos de una sola sección, donde ganar la sección es ganar el municipio. En Palma, el PP ganó la alcaldía con mayoría relativa y Vox quedó tercero con el {p1([f[3] for f in VX['palma'] if f[0] == 'VOX'][0])} %, pero fue primero en seis secciones, todas del distrito 04. En Murcia, el PP sacó mayoría absoluta y Vox ganó cinco secciones de los barrios de Era Alta y Guadalupe, con hasta el {p1(max(x[3] for x in CAP if x[0][:5] == '30030'))} %.</p>
{g3a}
{msec('palma')}
{msec('murcia')}
<h2>Del pueblo a las generales</h2>
<p data-tipo="dato">Dos meses después de las municipales, en las generales de julio de 2023, Vox fue el partido más votado en {VX['gana_g23']} secciones y {VX['mun_g23']} municipios, todos pequeños: los mayores, Pioz (Guadalajara) y Ontígola (Toledo), no llegan a {n(5100)} habitantes. El 29N ganó en {n(VX['gana_g26'])} secciones y {VX['mun_g26']} municipios, y entre ellos ya había dos de más de {n(25000)} habitantes: {L('vicar-municipales-23m', 'Vícar')} (Almería), con el {p1(MAY[0][3])} %, y {L('almonte-tres-elecciones-tres-ganadores-23m', 'Almonte')} (Huelva), con el {p1(MAY[1][3])} %.</p>
<p data-tipo="contexto">Ganar no lo es todo en unas municipales. Tras las de 2023, Vox entró a gobernar con el PP en 140 municipios, <a href="{TOB}">según el recuento de The Objective</a> de junio de 2023, entre ellos cinco capitales: Burgos, Toledo, Guadalajara, Valladolid y Ciudad Real. El 23 de mayo de 2027 se verá si el voto que sacó el 29N le alcanza para ganar también alcaldías propias fuera de los pueblos. En las municipales pesan los candidatos locales, y Vox tenía pocos conocidos: lo contamos en {L('rarezas-municipales-autonomicas-2023-23m', 'la cara menos conocida de Vox')}. En una sección de Terrassa ganó por tres votos: {L('terrassa-seccion-tres-votos-vox-23m', 'la sección de los tres empates')}.</p>
'''
Q3 = [('¿Cuántos alcaldes sacó Vox en las municipales de 2023?', f'33, según el recuento de Público de julio de 2023, frente a siete antes de las elecciones. Ninguno en un municipio de más de {n(7800)} habitantes; el mayor es Náquera (Valencia).'),
      ('¿En qué pueblos ganó Vox las municipales de 2023?', f'En {GANA}. Entre los municipios con listas cerradas, fue la lista más votada en {len(MG)}: ' + ', '.join(c for _, c, *_ in MG[:-1]) + ' y ' + MG[-1][1] + f'. En los de hasta 250 habitantes, que votan con listas abiertas, se llevó la mayoría de los concejales en {len(AV["mayoria"])}, y empató en cabeza en otros {len(AV["empate"])}.'),
      ('¿En cuántas secciones ganó Vox?', f'En las municipales de 2023, en {VX["gana"]} de las {n(VX["con_lista"])} donde se presentó: {PM[0][2]} en Palma, {PM[1][2]} en Murcia y {PM[2][2]} en Náquera. En las generales de julio de 2023, en {VX["gana_g23"]}, y el 29N, en {n(VX["gana_g26"])}.')]
alta('vox-gana-secciones-municipales-23m', 'Rarezas del 23-M',
     f'Vox sacó 33 alcaldes en 2023, todos en pueblos de menos de {n(8000)} habitantes',
     f'Ganó en {GANA} municipios y fue la lista más votada en {VX["gana"]} de las {n(VX["con_lista"])} secciones donde se presentó. El 29N, en las generales, ganó en {n(VX["gana_g26"])} secciones y {VX["mun_g26"]} municipios.',
     C3, Q3, F_GEN, [F_INT, [PUB, 'Público, «Radiografía de las 33 alcaldías de Vox», 12-7-2023'], [TOB, 'The Objective, Vox gobernará con el PP en 140 municipios, 17-6-2023']],
     'Los municipios y las secciones censales donde Vox fue la lista más votada en las municipales de 2023, y sus alcaldías.', LIM_SEC, CAL_SEC + ' Municipios de listas abiertas: concejales elegidos de cada candidatura (fichero 12 de Interior).', figura_i=0, secciones=True,
     actualizado='2026-12-18 08:00', correcciones=f'18-12-2026: la pieza se reescribe. La primera versión solo contaba los {len(MG)} municipios de listas cerradas donde ganó Vox; con los de listas abiertas son {GANA}, y Vox sacó 33 alcaldes, según Público. Cambian el título y la entradilla.')

# ================================================================================ 4. Una lista gana todas las secciones
BA = D['barridas']
assert len(BA['lista']) == 23 and BA['n50'] == 151 and BA['lista'][0][1] == 'Fuenlabrada'
nl = lambda f: f if f in ('PP', 'PSOE') else 'OTRO'
g4a = figura('Las ciudades de una sola lista', f'Las {len(BA["lista"])} ciudades de más de 50.000 habitantes donde la misma lista ganó en todas las secciones en las municipales de 2023, por número de secciones',
             barras([(c, k, COLF[nl(f)], f'{k} · {sg(s)}') for _, c, _, s, f, k, _ in BA['lista']], BA['lista'][0][5], 'Secciones', W=640, ml=210),
             F_MESA, tabla=(['Ciudad', 'Habitantes', 'Lista', 'Secciones', '% de la lista en la ciudad'],
                            [[c, n(pb), sg(s), str(k), p1(p) + ' %'] for _, c, pb, s, f, k, p in BA['lista']]))
M4 = {'colores': {i: COLF[nl(f)] for i, *_, f, k, p in [(x[0], x[4], x[5], x[6]) for x in BA['lista']]},
      'pop': {x[0]: [f'{sg(x[3])} ganó las {x[5]} secciones, con el {p1(x[6])} % en la ciudad', []] for x in BA['lista']}, 'etiqueta': 'Ciudades de una sola lista'}
FU = BA['lista'][0]
C4 = f'''
<p data-tipo="dato">En las municipales de 2023, en {len(BA['lista'])} de las {BA['n50']} ciudades de más de 50.000 habitantes con listas cerradas la misma candidatura fue la más votada en todas las secciones censales. La mayor es Fuenlabrada (Madrid): el PSOE ganó las {FU[5]}, con el {p1(FU[6])} % en toda la ciudad. Le siguen Torrejón de Ardoz, con el PP en sus {BA['lista'][1][5]} secciones, y Santa Coloma de Gramenet, con el PSC en las {BA['lista'][2][5]}.</p>
{g4a}
<p data-tipo="dato">De las {len(BA['lista'])}, {BA['por_fam'].get('PP', 0)} son del PP, {BA['por_fam'].get('PSOE', 0)} del PSOE o el PSC y una de una lista local: La Línea de la Concepción, donde La Línea 100x100 ganó las 49 secciones con el 75,2 % ({L('la-linea-100x100-todas-secciones-23m', 'su pieza')}). Ganar todas las secciones no siempre es ganar la alcaldía: en Lugo, el PP ganó las 74 y no gobernó hasta 2026 ({L('lugo-pp-gana-todas-secciones-no-gobierna-23m', 'su pieza')}).</p>
<p data-tipo="patrón">El PP barre en ciudades de la periferia rica de Madrid (Las Rozas, Majadahonda, Boadilla, Tres Cantos) y de la costa (Benidorm, Torrevieja, Estepona, Fuengirola); el PSC, en el cinturón de Barcelona (Santa Coloma, Cornellà, Sant Boi, Mollet).</p>
<figure><figcaption><strong>Las {len(BA['lista'])} ciudades</strong> Del color de la lista que ganó todas sus secciones. Pasa el dedo o el ratón por una ciudad</figcaption>{mapa23m.caja('b')}<p class="src">{F_MESA}</p></figure>
{msec('fuenlabrada')}
'''
Q4 = [('¿En qué ciudades ganó un solo partido en todas las secciones?', 'En las municipales de 2023, en ' + ', '.join(x[1] for x in BA['lista'][:8]) + ' y otras quince ciudades de más de 50.000 habitantes.')]
alta('ciudades-una-lista-gana-todas-secciones-23m', 'Rarezas del 23-M',
     f'En {len(BA["lista"])} ciudades de más de 50.000 habitantes una sola lista ganó en todas las secciones; en Fuenlabrada, el PSOE en las {FU[5]}',
     f'El PP lo hizo en {BA["por_fam"].get("PP", 0)} ciudades, el PSOE o el PSC en {BA["por_fam"].get("PSOE", 0)} y una lista local en La Línea de la Concepción. Son las municipales de 2023, sección a sección.',
     C4, Q4, F_MESA, [F_INT], 'La lista más votada en cada sección censal de las ciudades de más de 50.000 habitantes en las municipales de 2023.',
     LIM_SEC + ' Las secciones con empate en cabeza no tienen ganador.', CAL_SEC, figura_i=0, scripts=js({'M23': {'b': M4}}), secciones=True)

# ================================================================================ 5. Lugo
LU = D['lugo']
lp = LU['oficial']
assert LU['pp_gana'] == 74 == LU['secciones'] and lp[0][4] == 12
ESP_LUGO = 'https://www.elespanol.com/quincemil/actualidad/provincia-de-lugo/20260507/pp-hace-alcaldia-lugo-prosperar-mocion-censura/1003744236893_0.html'
g5a = figura('Ganar sin gobernar', 'Concejales de Lugo tras las municipales de 2023 (25 en total; la mayoría absoluta, 13)',
             barras([(sg(s), c, COLF.get(f), f'{c} · {p1(p)} %') for s, f, v, p, c in lp if c], 13, 'Concejales', W=640, ml=150, linea=(13, 'Mayoría absoluta: 13'), separar=True),
             F_MUN, tabla=(['Lista', 'Votos', '%', 'Concejales'], [[sg(s), n(v), p1(p) + ' %', str(c)] for s, f, v, p, c in lp]))
C5 = f'''
<p data-tipo="dato">En las municipales de 2023, el PP fue la lista más votada en las {LU['secciones']} secciones censales de Lugo, con entre el {p1(LU['pp_min'])} % y el {p1(LU['pp_max'])} % de los votos. En toda la ciudad sacó {n(lp[0][2])} votos, el {p1(lp[0][3])} %, y {lp[0][4]} de los 25 concejales. Le faltó uno para la mayoría absoluta.</p>
<p data-tipo="dato">El PSdeG-PSOE ({lp[1][4]} concejales) y el BNG ({lp[2][4]}) sumaron {lp[1][4] + lp[2][4]} y siguieron gobernando, como desde 1999.</p>
{g5a}
<h2>La moción de censura de 2026</h2>
<p data-tipo="contexto">En el mandato pasaron tres alcaldes socialistas: Lara Méndez, elegida en 2023, que dejó el cargo para ir en las listas autonómicas; Paula Alvarellos, que murió de forma repentina en marzo de 2025, y Miguel Fernández. El 7 de mayo de 2026, una moción de censura dio la alcaldía a la popular Elena Candia, con los 12 concejales del PP y el voto de María Reigosa, una concejala que había llegado al pleno en la lista socialista, según <a href="{ESP_LUGO}">El Español</a>, con datos de Europa Press.</p>
<p data-tipo="dato">El PP también ganó en Lugo las generales de 2023 ({p1(LU['g23']['partidos'][0][2])} %) y las del 29N ({p1(LU['g26']['partidos'][0][2])} %).</p>
{msec('lugo')}
<p data-tipo="contexto">Más ciudades donde una lista ganó todas las secciones, en {L('ciudades-una-lista-gana-todas-secciones-23m', 'la pieza de las 23 ciudades')}, y la historia electoral de la ciudad, en {L('lugo-municipales-23m', 'Lugo ante el 23-M')}.</p>
'''
Q5 = [('¿Quién gobierna en Lugo?', f'El PP, desde la moción de censura del 7 de mayo de 2026: la alcaldesa es Elena Candia. En 2023 el PP ganó con {lp[0][4]} concejales, pero gobernaron PSOE y BNG.'),
      ('¿Cuántos concejales tiene cada partido en Lugo?', f'PP {lp[0][4]}, PSdeG-PSOE {lp[1][4]} y BNG {lp[2][4]}, de 25.')]
alta('lugo-pp-gana-todas-secciones-no-gobierna-23m', 'Rarezas del 23-M',
     f'El PP ganó las {LU["secciones"]} secciones de Lugo y no logró la alcaldía en 2023: con {lp[0][4]} de 25 concejales, PSOE y BNG sumaron {lp[1][4] + lp[2][4]}',
     'Llegó a la alcaldía en mayo de 2026, con una moción de censura y el voto de una concejala que había entrado en la lista socialista.',
     C5, Q5, F_MUN, [F_INT, [ESP_LUGO, 'El Español (con Europa Press), el PP se hace con la alcaldía de Lugo con una moción de censura, 7-5-2026']],
     'El voto de cada sección de Lugo en las municipales de 2023, los concejales de cada lista y la moción de censura de 2026.',
     LIM_SEC, CAL_SEC + ' Concejales: los oficiales.', figura_i=0, lugar='Lugo', secciones=True)

# ================================================================================ 6. La Línea
LL = D['la_linea']
lo = LL['oficial']
assert LL['gana'] == 49 == LL['secciones'] and lo[0][3] == 75.2
ppps = lo[1][3] + lo[2][3]
gll = LL['g23']['partidos']
g6a = figura('Una ciudad, dos mapas', 'Voto en La Línea de la Concepción, en porcentaje de los votos válidos',
             barras([('La Línea 100x100, municipales 2023', lo[0][3], '#8c6d4f', p1(lo[0][3]) + ' %'), ('PSOE, municipales 2023', lo[1][3], 'var(--psoe)', p1(lo[1][3]) + ' %'),
                     ('PP, municipales 2023', lo[2][3], 'var(--pp)', p1(lo[2][3]) + ' %'), ('PP, generales 2023', gll[0][2], 'var(--pp)', p1(gll[0][2]) + ' %'),
                     ('PSOE, generales 2023', gll[1][2], 'var(--psoe)', p1(gll[1][2]) + ' %'), ('Vox, generales 2023', gll[2][2], 'var(--vox)', p1(gll[2][2]) + ' %')],
                    80, 'Voto', W=640, ml=250), F_GEN)
C6 = f'''
<p data-tipo="dato">En las municipales de 2023, La Línea 100x100, la lista local del alcalde Juan Franco, sacó en La Línea de la Concepción (Cádiz) {n(lo[0][2])} votos, el {p1(lo[0][3])} %, y {lo[0][4]} de los 25 concejales. Fue la más votada en las {LL['secciones']} secciones de la ciudad, con entre el {p1(LL['min'])} % y el {p1(LL['max'])} % de los votos.</p>
<p data-tipo="dato">El PSOE sacó el {p1(lo[1][3])} % ({lo[1][4]} concejales) y el PP, el {p1(lo[2][3])} % ({lo[2][4]}): juntos, el {p1(ppps)} %. Es el porcentaje más bajo de los dos grandes partidos en una ciudad de más de 50.000 habitantes ({L('manresa-sant-cugat-pp-psoe-23m', 'la lista completa')}).</p>
{g6a}
<h2>Dos meses después</h2>
<p data-tipo="dato">En las generales de julio de 2023, sin la lista local en la papeleta, ganó el PP con el {p1(gll[0][2])} %, seguido del PSOE ({p1(gll[1][2])} %) y Vox ({p1(gll[2][2])} %). Votó el {p1(100 * LL['g23']['votantes'] / LL['g23']['censo'])} % del censo, frente al {p1(LL['part'])} % de las municipales.</p>
{msec('la-linea')}
<p data-tipo="contexto">La historia electoral de la ciudad, en {L('la-linea-municipales-23m', 'La Línea ante el 23-M')}.</p>
'''
Q6 = [('¿Quién ganó las municipales de 2023 en La Línea de la Concepción?', f'La Línea 100x100, la lista de Juan Franco: {n(lo[0][2])} votos, el {p1(lo[0][3])} %, y {lo[0][4]} de 25 concejales. Ganó en las {LL["secciones"]} secciones.')]
alta('la-linea-100x100-todas-secciones-23m', 'Rarezas del 23-M',
     f'Una lista local, La Línea 100x100, ganó las {LL["secciones"]} secciones de La Línea con el {p1(lo[0][3])} %; el PP y el PSOE juntos sacaron el {p1(ppps)} %',
     f'Es el peor resultado de los dos grandes partidos en una ciudad de más de 50.000 habitantes. Dos meses después, en las generales, ganó el PP.',
     C6, Q6, F_GEN, [F_INT], 'El voto de La Línea de la Concepción en las municipales de 2023, sección a sección, y en las generales de 2023.',
     LIM_SEC, CAL_SEC + ' Concejales: los oficiales.', figura_i=0, lugar='La Línea de la Concepción', secciones=True)

# ================================================================================ 7. Terrassa
TE = D['terrassa']
tf = TE['filas']
assert [f[2] for f in tf[:3]] == [106, 103, 100]
VIC = TE['tri_lista'][0]
assert VIC[2] == [53, 53, 53]
g7a = figura('Tres votos', 'Votos de cada lista en la sección 06-029 de Terrassa (les Arenes, la Grípia i Can Montllor), municipales de 2023',
             barras([(sg(s), v, COLF.get(f), f'{v} · {p1(p)} %') for s, f, v, p in tf], 120, 'Votos', W=640, ml=190), F_MESA,
             tabla=(['Lista', 'Votos', '% de válidos'], [[sg(s), str(v), p1(p) + ' %'] for s, f, v, p in tf]))
TRI = TE['tri_lista']
C7 = f'''
<p data-tipo="dato">En la sección 06-029 de Terrassa, en los barrios de les Arenes, la Grípia i Can Montllor, votaron {TE['vot']} de {TE['censo']} electores en las municipales de 2023. Ganó Vox, con {tf[0][2]} votos, por delante de Tot per Terrassa, la lista de Jordi Ballart ({tf[1][2]}), y del PSC ({tf[2][2]}). Tres partidos en seis votos. Es la única sección de Terrassa, de las {TE['secciones']}, donde ganó Vox.</p>
{g7a}
<p data-tipo="dato">En toda la ciudad ganó Tot per Terrassa con el {p1(TE['oficial'][0][3])} % y {TE['oficial'][0][4]} concejales; Vox fue tercero, con el {p1(TE['oficial'][2][3])} %. En las generales de julio de 2023, en la misma sección, el PSOE sacó {TE['g23'][1]} votos, Vox {TE['g23'][3]} y el PP {TE['g23'][2]}.</p>
<h2>En Vic, un triple empate</h2>
<p data-tipo="dato">Hubo {TE['tri10']} secciones en España donde las tres listas más votadas quedaron a diez votos o menos. La más extrema está en Vic (Barcelona): en la sección 03-011, ERC, Junts y el PSC sacaron {VIC[2][0]} votos cada uno. En Córdoba, en la sección 05-016, Con Andalucía ganó con {TRI[1][2][0]} votos y el PSOE y el PP empataron con {TRI[1][2][1]}; en La Laguna, el PP, Coalición Canaria y el PSOE quedaron en {TRI[2][2][0]}, {TRI[2][2][1]} y {TRI[2][2][2]}.</p>
{msec('terrassa')}
'''
Q7 = [('¿Dónde ganó Vox en Terrassa?', f'En una sola sección de las {TE["secciones"]}, la 06-029 (les Arenes, la Grípia i Can Montllor), con {tf[0][2]} votos frente a {tf[1][2]} de Tot per Terrassa y {tf[2][2]} del PSC.')]
alta('terrassa-seccion-tres-votos-vox-23m', 'Rarezas del 23-M',
     f'Seis votos entre tres partidos: en una sección de Terrassa ganó Vox con {tf[0][2]}, por delante de Tot per Terrassa ({tf[1][2]}) y el PSC ({tf[2][2]})',
     f'Fue la única sección de Terrassa que ganó Vox en las municipales de 2023. En Vic hubo algo más raro: tres partidos empatados a {VIC[2][0]} votos.',
     C7, Q7, F_MESA, [F_INT], 'Los votos de cada lista en las secciones censales de las municipales de 2023 donde las tres primeras quedaron a diez votos o menos.',
     LIM_SEC, CAL_SEC, figura_i=0, lugar='Terrassa', secciones=True)

# ================================================================================ 8. Secciones volcadas con un partido
UP = D['un_partido']
MA, VA = UP['2906702010'], UP['4718604011']
assert UP['top'][0][5] == 84.1 and UP['top'][1][5] == 83.7
g8a = figura('Las secciones más volcadas', f'Las diez secciones de las ciudades de más de 100.000 habitantes donde más votos se llevó una sola lista en las municipales de 2023 (con 200 votos válidos o más)',
             barras([(f'{c} · {nsec(s)}', p, COLF.get(f), p1(p) + ' %') for s, c, a, f, v, p, val in UP['top']], 100, '% de la lista', W=640, ml=330), F_MESA,
             tabla=(['Ciudad', 'Sección', 'Lista', 'Votos', '% de válidos'], [[c, nsec(s), sg(a), n(v), p1(p) + ' %'] for s, c, a, f, v, p, val in UP['top']]))
g8b = figura('El récord de cada partido', 'La sección de una ciudad de más de 100.000 habitantes donde cada partido sacó su mejor porcentaje en las municipales de 2023',
             barras([(f'{sg(a)} · {c}', p, COLF.get(f), p1(p) + ' %') for s, c, a, f, v, p, val in UP['por_fam']], 100, '% de la lista', W=640, ml=260), F_MESA)
mp = lambda r, i: 100 * r['g23'][i] / r['g23'][0]
C8 = f'''
<p data-tipo="dato">En la sección 02-010 de Málaga, el PP sacó en las municipales de 2023 {MA['filas'][0][2]} de {MA['val']} votos válidos: el {p1(MA['filas'][0][3])} %. Vox fue segundo con {MA['filas'][1][2]} y el PSOE sacó {MA['filas'][4][2]}. Es el porcentaje más alto de una lista en una sección de las ciudades de más de 100.000 habitantes.</p>
<p data-tipo="dato">El récord del PSOE está en Valladolid: en la sección 04-011, en Delicias, sacó {VA['filas'][0][2]} de {VA['val']} votos ({p1(VA['filas'][0][3])} %). El PP se quedó en {VA['filas'][1][2]}.</p>
{g8a}
<h2>También en las generales</h2>
<p data-tipo="dato">No fue solo cosa del alcalde: en las generales de julio de 2023, el PP sacó en la sección malagueña el {p1(mp(MA, 1))} % y el PSOE, en la vallisoletana, el {p1(mp(VA, 2))} %.</p>
<p data-tipo="dato">De las secciones de gran ciudad con más de 200 votos válidos, {UP['mas80']} dieron el 80 % o más a una sola lista: {UP['mas80_fam'].get('PP', 0)} al PP y {UP['mas80_fam'].get('PSOE', 0)} al PSOE. Fuera de los dos grandes, el mejor porcentaje fue el de EH Bildu en una sección de Pamplona ({p1(UP['por_fam'][2][5])} %).</p>
{g8b}
{msec('malaga')}
{msec('valladolid')}
'''
Q8 = [('¿Cuál es la sección donde más vota al PP?', f'Entre las de ciudades de más de 100.000 habitantes, la 02-010 de Málaga: el {p1(MA["filas"][0][3])} % en las municipales de 2023.'),
      ('¿Y al PSOE?', f'La 04-011 de Valladolid, en Delicias: el {p1(VA["filas"][0][3])} %.')]
alta('secciones-mas-un-partido-grandes-ciudades-23m', 'Rarezas del 23-M',
     f'Las secciones de gran ciudad que más votaron a un solo partido: una de Málaga, con el {p1(MA["filas"][0][3])} % al PP, y otra de Valladolid, con el {p1(VA["filas"][0][3])} % al PSOE',
     f'Solo {UP["mas80"]} secciones de las ciudades de más de 100.000 habitantes dieron el 80 % o más a una lista en las municipales de 2023, y todas al PP o al PSOE.',
     C8, Q8, F_MESA, [F_INT], 'El porcentaje de cada lista en las secciones censales de las ciudades de más de 100.000 habitantes en las municipales de 2023 y en las generales de 2023.',
     LIM_SEC + ' Solo secciones con 200 votos válidos o más.', CAL_SEC, figura_i=0, secciones=True)

# ================================================================================ 9. Badalona, Vox a cero
vb, vg, vn = B['vox_votos'], next(f for f in B['g23']['partidos'] if f[0] == 'VOX'), next(f for f in B['g26']['partidos'] if f[0] == 'VOX')
assert vb == 1210 and len(B['vox_cero']) == 3 and B['vox_secciones'] == 149
g9a = figura('Vox en Badalona', 'Votos de Vox en Badalona',
             barras([('Municipales, mayo de 2023', vb, 'var(--vox)', n(vb)), ('Generales, julio de 2023', vg[1], 'var(--vox)', n(vg[1])), ('Generales del 29N', vn[1], 'var(--vox)', n(vn[1]))],
                    vn[1], 'Votos de Vox', W=640, ml=230), F_GEN,
             tabla=(['Sección', 'Votos válidos (municipales)', 'Vox, municipales', 'Vox, generales de 2023', 'Vox, 29N'],
                    [[nsec(s), n(B['vox_cero_vot'][s][2]), '0', n(B['vox_cero_g23'][s][0]), n(B['vox_cero_g26'][s][0])] for s in B['vox_cero']]))
C9 = f'''
<p data-tipo="dato">En las municipales de 2023, Vox sacó en Badalona {n(vb)} votos, el {p1(B['vox_m23_pct'])} %, y se quedó sin concejal. En tres de las {B['vox_secciones']} secciones de la ciudad no lo votó nadie: {', '.join(nsec(s) for s in B['vox_cero'])}. En cada una votaron entre {min(v[1] for v in B['vox_cero_vot'].values())} y {max(v[1] for v in B['vox_cero_vot'].values())} personas.</p>
<p data-tipo="dato">Dos meses después, en las generales, Vox sacó en Badalona {n(vg[1])} votos ({p1(vg[2])} %), y el 29N, {n(vn[1])} ({p1(vn[2])} %). En las tres secciones donde no tuvo ni un voto en mayo, en julio sacó {', '.join(str(B['vox_cero_g23'][s][0]) for s in B['vox_cero'])} votos.</p>
{g9a}
<p data-tipo="contexto">Fueron unas municipales muy concentradas: el PP de Albiol sacó el 55,7 % y se quedó con buena parte del voto de la derecha. Lo contamos en {L('badalona-albiol-municipales-generales-23m', 'la pieza del 55,7 % al 16,6 %')}. Su mejor sección fue una de Sant Roc, con {B['vox_max'][1]} votos ({p1(B['vox_max'][2])} %).</p>
{msec('badalona')}
'''
Q9 = [('¿Cuántos votos sacó Vox en Badalona?', f'{n(vb)} en las municipales de 2023 ({p1(B["vox_m23_pct"])} %), {n(vg[1])} en las generales de 2023 y {n(vn[1])} el 29N.')]
alta('badalona-vox-cero-votos-secciones-23m', 'Rarezas del 23-M',
     f'Vox sacó {n(vb)} votos en Badalona en las municipales y ninguno en 3 de sus {B["vox_secciones"]} secciones',
     f'Dos meses después, en las generales, sacó {n(vg[1])}. En las municipales, el PP de Albiol sacó el {p1(B["oficial"][0][3])} %.',
     C9, Q9, F_GEN, [F_INT], 'Los votos de Vox en Badalona en las municipales de 2023, por sección, y en las generales de 2023 y del 29N.',
     LIM_SEC, CAL_SEC, figura_i=0, lugar='Badalona', secciones=True)

# ================================================================================ 10. Almonte
AM = D['almonte']
ao, a23, a26 = AM['oficial'], AM['g23']['partidos'], AM['g26']['partidos']
assert ao[0][0] == 'ILUSIONA' and a23[0][0] == 'PP' and a26[0][0] == 'VOX'
g10 = figura('Almonte: tres elecciones, tres ganadores', 'Las tres listas más votadas en Almonte (Huelva), en porcentaje de los votos válidos',
             barras([(f'Municipales 2023 · {sg(s)}', p, COLF.get(f), p1(p) + ' %') for s, f, v, p, c in ao[:3]]
                    + [(f'Generales 2023 · {NOMG[k]}', p, COLF[k], p1(p) + ' %') for k, v, p in a23[:3]]
                    + [(f'29N · {NOMG[k]}', p, COLF[k], p1(p) + ' %') for k, v, p in a26[:3]], 50, 'Voto', W=640, ml=270), F_GEN)
C10 = f'''
<p data-tipo="dato">En las municipales de mayo de 2023, Ilusiona Almonte, una lista local, sacó en Almonte (Huelva) {n(ao[0][2])} votos, el {p1(ao[0][3])} %, y {ao[0][4]} de los {AM['esc']} concejales. El PSOE quedó segundo ({p1(ao[1][3])} %) y el PP, tercero ({p1(ao[2][3])} %).</p>
<p data-tipo="dato">En las generales de julio de 2023 ganó el PP, con {n(a23[0][1])} votos, solo {a23[0][1] - a23[1][1]} más que el PSOE. Y el 29N ganó Vox, con {n(a26[0][1])} votos, {a26[0][1] - a26[1][1]} más que el PP y {a26[0][1] - a26[2][1]} más que el PSOE: tres partidos en menos de 250 votos.</p>
{g10}
<p data-tipo="contexto">Almonte, el municipio de Doñana y de la aldea de El Rocío, es uno de los {D['tres']['n']} municipios de España que tuvieron un ganador distinto en cada una de las tres últimas elecciones ({L('municipios-tres-ganadores-distintos-23m', 'la lista completa')}).</p>
{msec('almonte')}
{msec('almonte', 'mapa-g26')}
'''
Q10 = [('¿Quién ganó en Almonte?', f'En las municipales de 2023, Ilusiona Almonte ({p1(ao[0][3])} %); en las generales de 2023, el PP ({p1(a23[0][2])} %), y el 29N, Vox ({p1(a26[0][2])} %).')]
alta('almonte-tres-elecciones-tres-ganadores-23m', 'Rarezas del 23-M',
     'Almonte, tres elecciones y tres ganadores: una lista local en las municipales, el PP en las generales de julio y Vox el 29N',
     f'El 29N, Vox, el PP y el PSOE quedaron a menos de 250 votos. En las municipales, Ilusiona Almonte sacó el {p1(ao[0][3])} % y {ao[0][4]} de {AM["esc"]} concejales.',
     C10, Q10, F_GEN, [F_INT], 'El voto de Almonte en las municipales de 2023, las generales de 2023 y el 29N.',
     'Municipales y generales no son comparables uno a uno. Sin voto exterior.', 'Porcentajes sobre votos válidos. Concejales: los oficiales.', figura_i=0, lugar='Almonte', secciones=True)

# ================================================================================ 11. Tres ganadores distintos
TR = D['tres']
assert TR['lista'][0][1].startswith('Donostia') and TR['n'] == 226
nomw = lambda w, sig=None: (sg(sig) if sig else 'Lista local') if w.startswith('LOCAL') else ('Ciudadanos' if w == 'CS' else NOMG.get(w, w))
colw = lambda w: COLF['OTRO'] if w.startswith('LOCAL') else COLF.get(w, '#999')
M11 = {'colores': {i: colw(m) for i, _, _, s, m, g, x in TR['lista']},
       'pop': {i: [f'Municipales 2023: {esc(nomw(m, s))} · Generales 2023: {nomw(g)} · 29N: {nomw(x)}', filas_pop(TR['filas'][i])] for i, _, _, s, m, g, x in TR['lista']},
       'etiqueta': 'Municipios con tres ganadores distintos'}
PAT = sorted(TR['patrones'].items(), key=lambda t: -t[1])
npat = lambda p: ' → '.join('Lista local' if x == 'LOCAL' else NOMG.get(x, x) for x in p.split('>'))
g11a = figura('Las combinaciones más repetidas', 'Ganador en las municipales de 2023, las generales de 2023 y el 29N, en los municipios con tres ganadores distintos',
              barras([(npat(p), k, '#8c6d4f' if p.startswith('LOCAL') else COLF.get(p.split('>')[0], '#999'), str(k)) for p, k in PAT[:8]], PAT[0][1], 'Municipios', W=640, ml=300),
              F_GEN, tabla=(['Municipio', 'Habitantes', 'Municipales 2023', 'Generales 2023', '29N'],
                            [[c, n(pb), nomw(m, s), nomw(g), nomw(x)] for i, c, pb, s, m, g, x in TR['lista'][:40]]))
DO = TR['gen']['20069']
C11 = f'''
<p data-tipo="dato">De los {n(TR['comparables'])} municipios con listas cerradas y más de una lista en las municipales donde las tres últimas elecciones tuvieron un ganador claro, {TR['n']} eligieron a uno distinto en cada una: un partido en las municipales de mayo de 2023, otro en las generales de julio de 2023 y un tercero el 29N.</p>
<p data-tipo="dato">El mayor es Donostia/San Sebastián: el PNV ganó las municipales, el PSOE las generales de 2023 ({p1(DO['g23']['partidos'][0][2])} %, por delante de EH Bildu y el PNV) y EH Bildu el 29N ({p1(DO['g26']['partidos'][0][2])} %). Le siguen Telde (una lista local, el PSOE y el PP), Sant Cugat del Vallès (Junts, el PSOE y el PP), Puerto del Rosario (Coalición Canaria, el PSOE y el PP), Ontinyent, San Andrés del Rabanedo, Vícar y Almonte.</p>
{g11a}
<p data-tipo="patrón">Casi siempre, la primera es una lista local o de un partido que no se presenta igual a las generales: en {sum(k for p, k in PAT if p.startswith('LOCAL'))} de los {TR['n']}, la ganadora de las municipales fue una lista local. Cataluña aporta muchos: Junts o una lista local en las municipales, el PSC en 2023 y ERC el 29N.</p>
<figure><figcaption><strong>Los {TR['n']} municipios con tres ganadores</strong> Del color de la lista que ganó las municipales de 2023. Pasa el dedo o el ratón para ver los tres ganadores y los votos de las municipales</figcaption>{mapa23m.caja('t')}<p class="src">{F_GEN}</p></figure>
<p data-tipo="contexto">El caso de Almonte, en {L('almonte-tres-elecciones-tres-ganadores-23m', 'su pieza')}.</p>
'''
Q11 = [('¿Qué municipios cambiaron de ganador en cada elección?', f'{TR["n"]} municipios tuvieron un ganador distinto en las municipales de 2023, las generales de 2023 y el 29N. El mayor es Donostia: PNV, PSOE y EH Bildu.')]
alta('municipios-tres-ganadores-distintos-23m', 'Rarezas del 23-M',
     f'{TR["n"]} municipios tuvieron un ganador distinto en cada una de las tres últimas elecciones; el mayor, Donostia: PNV, PSOE y EH Bildu',
     'Un partido en las municipales de mayo de 2023, otro en las generales de julio y un tercero el 29N. Les siguen Telde, Sant Cugat y Puerto del Rosario.',
     C11, Q11, F_GEN, [F_INT], 'El ganador de cada municipio en las municipales de 2023, las generales de 2023 y el 29N.',
     ('Solo municipios con listas cerradas (más de 250 habitantes) y sin empate en cabeza. En las municipales cuenta la lista más votada; una lista local o '
      'de Ciudadanos nunca coincide con el ganador de unas generales. En las generales, Sumar y Podemos cuentan como un mismo espacio, y se excluyen los '
      'municipios donde ganó «otros» (la suma de los partidos pequeños). Sin voto exterior.'),
     'Ganador: la lista o el partido con más votos.', figura_i=0, scripts=js({'M23': {'t': M11}}))

# ================================================================================ 12. PP + PSOE
PS = D['ppsoe']
lst = [x for x in PS['lista'] if x[0] != '11022']
ma, sc = PS['lista'][1], PS['lista'][2]
assert ma[1] == 'Manresa' and ma[3] == 19.1 and sc[3] == 21.8 and PS['lista'][0][1].startswith('La Línea')
g12a = figura('Donde menos suman los dos grandes', f'PP y PSOE juntos en las municipales de 2023: las quince ciudades de más de 50.000 habitantes donde menos sacaron, de {PS["n"]}',
              barras([(c.split('/')[0], v, 'var(--psoe)', p1(v) + ' %') for i, c, pb, v, pp, ps in PS['lista']], 40, 'PP + PSOE', W=640, ml=220,
                     linea=(PS['media'], f'Media de las {PS["n"]}: {p1(PS["media"])} %'), separar=True),
              F_MUN, tabla=(['Ciudad', 'PP + PSOE', 'PP', 'PSOE (o PSC)'], [[c, p1(v) + ' %', p1(pp) + ' %', p1(ps) + ' %'] for i, c, pb, v, pp, ps in PS['lista']]))
Gm, Gs = PS['gen']['08113'], PS['gen']['08205']
sm = lambda g: sum(p for k, v, p in g['partidos'] if k in ('PP', 'PSOE'))
col12 = lambda v: '#3b3b3b' if v < 30 else '#8a8a8a' if v < 45 else '#c4c4c4' if v < 60 else '#9cc4e8' if v < 75 else '#1d84ce'
M12 = {'colores': {}, 'pop': {}, 'etiqueta': 'PP y PSOE juntos en las ciudades de más de 50.000 habitantes'}
C12 = f'''
<p data-tipo="dato">En las municipales de 2023, el PP y el PSOE juntos sacaron en Manresa (Barcelona) el {p1(ma[3])} % de los votos: el PSC, el {p1(ma[5])} %, y el PP, el {p1(ma[4])} %. Ganó ERC, seguida de Junts. En Sant Cugat del Vallès, los dos grandes sumaron el {p1(sc[3])} %, en una ciudad donde ganó Junts.</p>
<p data-tipo="dato">Entre las {PS['n']} ciudades de más de 50.000 habitantes con listas cerradas, solo La Línea de la Concepción, con una lista local que se llevó el 75,2 %, tuvo una cifra más baja ({p1(PS['lista'][0][3])} %). La media de esas ciudades fue el {p1(PS['media'])} %; en Benidorm, Torrejón de Ardoz y Utrera pasó del 80 %.</p>
{g12a}
<h2>En las generales, otra cosa</h2>
<p data-tipo="dato">Dos meses después, en las generales de julio de 2023, el PP y el PSOE sumaron en Manresa el {p1(sm(Gm['g23']))} % y en Sant Cugat, el {p1(sm(Gs['g23']))} %. El 29N, el {p1(sm(Gm['g26']))} % y el {p1(sm(Gs['g26']))} %. En las dos ciudades, los dos grandes partidos sacaron en las generales el doble, o casi, que en las municipales.</p>
<p data-tipo="patrón">La lista la llenan ciudades catalanas, vascas, navarras y canarias, donde las municipales las ganan partidos de ámbito propio o listas locales: Pamplona (UPN), Bilbao (PNV), Telde, Barcelona, Girona o Donostia.</p>
'''
Q12 = [('¿Dónde sacan menos votos el PP y el PSOE?', f'En las municipales de 2023, entre las ciudades de más de 50.000 habitantes: La Línea de la Concepción ({p1(PS["lista"][0][3])} %), Manresa ({p1(ma[3])} %) y Sant Cugat ({p1(sc[3])} %).')]
alta('manresa-sant-cugat-pp-psoe-23m', 'Rarezas del 23-M',
     f'En Manresa, el PP y el PSOE juntos sacaron el {p1(ma[3])} % en las municipales; en Sant Cugat, el {p1(sc[3])} %',
     f'Son, tras La Línea de la Concepción, las ciudades de más de 50.000 habitantes donde menos sumaron los dos grandes partidos en 2023. En las generales de julio, el doble o casi: el {p1(sm(Gm["g23"]))} % y el {p1(sm(Gs["g23"]))} %.',
     C12, Q12, F_GEN, [F_INT], 'El voto conjunto del PP y el PSOE (con el PSC) en las municipales de 2023 en las ciudades de más de 50.000 habitantes, y en las generales de 2023 y del 29N.',
     'Solo ciudades con listas cerradas. Las coaliciones en las que va el PSOE con otro nombre (PSC) cuentan como PSOE. Sin voto exterior.',
     'Porcentajes sobre votos válidos (candidaturas y blancos).', figura_i=0)

# ================================================================================ 13. Una sola lista: nulos y blancos
UL = D['una_lista']
VF, LZ, UZ = UL['detalle']['44251'], UL['detalle']['31248'], UL['detalle']['31236']
assert UL['nulos'][0][0] == '44251' and UL['blancos'][0][0] == '31248' and UL['n'] == 184
col13 = lambda v: '#3b3b3b' if v >= 25 else '#6b6b6b' if v >= 15 else '#a3a3a3' if v >= 8 else '#d4d4d4'
M13 = {'colores': {}, 'pop': {}, 'etiqueta': 'Municipios con una sola lista'}
for i, d in UL['detalle'].items():
    v = 100 * (d['nu'] + d['bl']) / d['vot'] if d['vot'] else 0
    M13['colores'][i] = col13(v)
    M13['pop'][i] = [f'Una sola lista. Nulos: {d["nu"]} ({p1(100 * d["nu"] / d["vot"])} %) · en blanco: {d["bl"]} ({p1(100 * d["bl"] / d["vot"])} %), de {d["vot"]} votantes', filas_pop(d['lista'])]
g13a = figura('Más votos nulos', f'Porcentaje de votos nulos en los municipios con una sola lista, de {UL["n"]} con listas cerradas',
              barras([(c.split('/')[0], p, '#555555', p1(p) + ' %') for i, c, pb, k, vt, p in UL['nulos']], 40, 'Nulos', W=640, ml=210), F_MUN,
              tabla=(['Municipio', 'Habitantes', 'Nulos', 'Votantes', '% nulos'], [[c, n(pb), str(k), str(vt), p1(p) + ' %'] for i, c, pb, k, vt, p in UL['nulos']]))
g13b = figura('Más votos en blanco', f'Porcentaje de votos en blanco en los municipios con una sola lista, de {UL["n"]} con listas cerradas',
              barras([(c.split('/')[0], p, '#9a9a9a', p1(p) + ' %') for i, c, pb, k, vt, p in UL['blancos']], 40, 'En blanco', W=640, ml=210), F_MUN,
              tabla=(['Municipio', 'Habitantes', 'En blanco', 'Votantes', '% en blanco'], [[c, n(pb), str(k), str(vt), p1(p) + ' %'] for i, c, pb, k, vt, p in UL['blancos']]))
C13 = f'''
<p data-tipo="dato">En Villafranca del Campo (Teruel), con {VF['pob']} habitantes, solo se presentó el PP a las municipales de 2023. Votaron {VF['vot']} de {VF['censo']} electores, y {VF['nu']} votos fueron nulos: el {p1(100 * VF['nu'] / VF['vot'])} %. Otros {VF['bl']} fueron en blanco. El PP sacó {VF['lista'][0][2]} votos y los siete concejales.</p>
<p data-tipo="dato">Es el récord de los {UL['n']} municipios de más de 250 habitantes donde solo hubo una lista. Le siguen Berbegal (Huesca), con el {p1(UL['nulos'][1][5])} %, y Bertizarana (Navarra), con el {p1(UL['nulos'][2][5])} %. En Talayuelas (Cuenca), con una sola lista del PSOE, fueron nulos {UL['detalle']['16202']['nu']} de {UL['detalle']['16202']['vot']} votos.</p>
{g13a}
<h2>Y en blanco</h2>
<p data-tipo="dato">El voto en blanco tiene su propio récord en Luzaide/Valcarlos (Navarra): {LZ['bl']} de {LZ['vot']} votos ({p1(100 * LZ['bl'] / LZ['vot'])} %), con otros {LZ['nu']} nulos. La única lista, una agrupación independiente, sacó {LZ['lista'][0][2]}: menos votos que los blancos y nulos juntos. En Ultzama (Navarra), con {n(UZ['pob'])} habitantes, la única lista era la de EH Bildu y el {p1(100 * UZ['bl'] / UZ['vot'])} % votó en blanco.</p>
{g13b}
<p data-tipo="patrón">En estos {UL['n']} municipios, los blancos y nulos fueron el {p1(UL['media_nb'])} % de los votos, frente al {p1(UL['espana_nb'])} % del conjunto de municipios con listas cerradas. Y se votó menos: el {p1(UL['part_una'])} %, frente al {p1(UL['part_resto'])} %. Muchos están en Navarra, donde la única lista era a menudo de EH Bildu o de una agrupación local.</p>
<figure><figcaption><strong>Los {UL['n']} municipios de más de 250 habitantes con una sola lista</strong> Cuanto más oscuro, más votos nulos y en blanco. Pasa el dedo o el ratón por un municipio</figcaption>{mapa23m.caja('u')}<p class="src">{F_MUN}</p></figure>
<p data-tipo="contexto">Cuántos municipios tuvieron una sola lista, o ninguna, y de qué partido era, en {L('municipios-una-sola-lista-23m', 'los municipios sin elección')}.</p>
'''
Q13 = [('¿Qué pasa si solo se presenta una lista a las municipales?', 'Se vota igual: la lista saca todos los concejales si supera el 5 % de los votos válidos. Los vecinos pueden votar en blanco o nulo, y en algunos pueblos lo hicieron muchos.'),
       ('¿Dónde hubo más votos nulos?', f'Entre los {UL["n"]} municipios de más de 250 habitantes con una sola lista, en Villafranca del Campo (Teruel): el {p1(100 * VF["nu"] / VF["vot"])} %.')]
alta('una-sola-lista-nulos-blancos-23m', 'Rarezas del 23-M',
     f'En Villafranca del Campo solo se presentó una lista y el {p1(100 * VF["nu"] / VF["vot"])} % de los votos fueron nulos; en Luzaide, el {p1(100 * LZ["bl"] / LZ["vot"])} % fue en blanco',
     f'En los {UL["n"]} municipios de más de 250 habitantes con una sola lista en las municipales de 2023, los votos nulos y en blanco fueron el {p1(UL["media_nb"])} %, siete veces más que en el resto.',
     C13, Q13, F_MUN, [F_INT], 'Los votos nulos y en blanco en los municipios donde solo se presentó una candidatura en las municipales de 2023.',
     'Solo municipios de más de 250 habitantes (listas cerradas). En los de listas abiertas cada elector vota a varias personas.',
     'Nulos y blancos: porcentaje de los votantes. Participación: votantes / censo.', figura_i=0, scripts=js({'M23': {'u': M13}}),
     actualizado='2026-12-18 01:30', correcciones=f'18-12-2026: se precisa que los {UL["n"]} municipios con una sola lista son los de más de 250 habitantes, los de listas cerradas. Contando los de listas abiertas, hubo 299.')

# ================================================================================ comunidades: actas oficiales


def dhondt(v, n_esc, val, barrera):
    ok = {k: x for k, x in v.items() if x >= barrera * val}
    q = sorted(((x / d, x, k) for k, x in ok.items() for d in range(1, n_esc + 1)), reverse=True)[:n_esc]
    s = {k: 0 for k in v}
    for _, _, k in q:
        s[k] += 1
    return s


def margen(v, n_esc, val, barrera, k, signo):
    """Votos que tendría que perder (signo=-1) o ganar (+1) la lista k para cambiar su número de escaños (los votos van o vienen de la abstención)."""
    base = dhondt(v, n_esc, val, barrera)[k]
    lo, hi = 0, 10 ** 7
    while lo < hi:
        m = (lo + hi) // 2
        w = dict(v)
        w[k] += signo * m
        if (dhondt(w, n_esc, val + signo * m, barrera)[k] - base) * signo > 0:
            hi = m
        else:
            lo = m + 1
    return lo


BOCM = 'https://www.bocm.es/boletin/CM_Orden_BOCM/2023/06/09/BOCM-20230609-72.PDF'
CANT_W = 'https://www.cantabria.es/historico-resultados-elecciones'
DOCM = 'https://docm.jccm.es/docm/descargarArchivo.do?ruta=2023/06/16/pdf/2023_5411.pdf&tipo=rutaDocm'
BOR = 'https://ias1.larioja.org/boletin/Bor_Boletin_visor_Servlet?referencia=25595069-1-PDF-554640-X'
PARL_RIOJA = 'https://www.parlamento-larioja.org/junta-electoral-car/proceso-electoral-2023/resultados-electorales'
BORM = 'https://www.juntaelectoralcentral.es/cs/jec/documentos/Resultados%20definitivos.pdf'
BOE_MEL = 'https://www.boe.es/boe/dias/2023/11/01/pdfs/BOE-A-2023-22387.pdf'
BOE_IMB = 'https://www.boe.es/boe/dias/2023/07/08/pdfs/BOE-A-2023-15836.pdf'
BOE_BARBON = 'https://www.boe.es/boe/dias/2023/07/20/pdfs/BOE-A-2023-16738.pdf'
IDP = lambda c: f'https://www.idpbarcelona.net/docs/public/iccaa/2023/{c}_2023.pdf'
EP_BURUAGA = 'https://www.ondavasca.com/maria-jose-saenz-de-buruaga-nueva-presidenta-de-cantabria-gracias-a-la-abstencion-del-prc/'
EP_CHIVITE = 'https://www.ultimahora.es/noticias/elecciones-23j/2023/08/15/1995081/maria-chivite-investida-presidenta-navarra.html'
IND_MURCIA = 'https://www.elindependiente.com/espana/2023/07/10/vox-vuelve-a-votar-en-contra-y-hace-fracasar-la-investidura-de-lopez-miras-en-murcia/'
TO_MURCIA = 'https://theobjective.com/espana/politica/2023-09-07/lopez-miras-reelegido-presidente-murcia/'
RTVC_MURCIA = 'https://rtvc.es/lopez-miras-reelegido-presidente-de-murcia-con-los-votos-de-vox/'
TO_MEL_VOTOS = 'https://theobjective.com/espana/2023-05-23/policia-detiene-personas-melilla/'
UH_MEL19 = 'https://www.ultimahora.es/noticias/elecciones-2019/2019/05/27/1082493/gana-melilla.html'
UH_IMBRODA = 'https://www.ultimahora.es/noticias/nacional/2023/07/15/1976905/melilla-imbroda-afirma-nada-justifica-apetencia-anexionista-marruecos.html'

CANT = dict(PP=116198, PRC=67523, PSOE=66917, VOX=35982, PODIU=13395, CS=7527, CANTABRISTAS=5522, PACMA=1837, EQUO=1548, OLA=1125, PCTE=757, CD=588)
CANT_VAL = 324728
MAD = dict(PP=1599186, MM=620631, PSOE=614296, VOX=248379, PODIU=161032, CS=52925, PACMA=23451, PUM=7219, PFE=5376, PCTE=4148, FE=2779, UL=2544, PH=2404)
MAD_VAL = 3379477
RIO = dict(PP=76205, PSOE=53562, VOX=12773, PODIU=8543, PRE=6016, PLR=4349, CS=1473, PACMA=1065, VINEA=954, EB=619)
RIO_VAL = 167919
CLM = {'Albacete': (7, dict(PSOE=89054, PP=74179, VOX=25915, UP=9721, CS=3371, PACMA=2470, PG=718), 208942),
       'Ciudad Real': (7, dict(PSOE=125306, PP=92873, VOX=32247, UP=9706, CS=2431, PACMA=2553), 268970),
       'Cuenca': (5, dict(PSOE=53531, PP=37884, VOX=11816, UP=3624, CS=771, PACMA=645, PG=136, CUEV=1984, PCAS=155, TU=585), 112904),
       'Guadalajara': (5, dict(PSOE=55105, PP=39528, VOX=21007, UP=7800, CS=1650, PACMA=2083, PG=432, PCAS=681, FE=299), 130570),
       'Toledo': (9, dict(PSOE=167292, PP=121848, VOX=48622, UP=14466, CS=2662, PACMA=2976, PG=865, EV=1670, PCAS=509, PCPE=989, AQ=724), 367067)}
CLM_VAL, CLM_PSOE, CLM_PP, CLM_VOX = 1088453, 490288, 366312, 139607
MEL = dict(PP=15640, CPM=5590, PSOE=3206, VOX=2957, SML=1524, PODEMOS=290, ADEME=78, CREAME=74)
MEL_VAL = 29753
# comprobación: el reparto oficial sale de los votos oficiales
assert dhondt(CANT, 35, CANT_VAL, .05) == dict(PP=15, PRC=8, PSOE=8, VOX=4, PODIU=0, CS=0, CANTABRISTAS=0, PACMA=0, EQUO=0, OLA=0, PCTE=0, CD=0)
assert {k: v for k, v in dhondt(MAD, 135, MAD_VAL, .05).items() if v} == dict(PP=70, MM=27, PSOE=27, VOX=11)
assert {k: v for k, v in dhondt(RIO, 33, RIO_VAL, .05).items() if v} == dict(PP=17, PSOE=12, VOX=2, PODIU=2)
_clm = {}
for _p, (_n, _v, _val) in CLM.items():
    for _k, _x in dhondt(_v, _n, _val, .03).items():
        _clm[_k] = _clm.get(_k, 0) + _x
assert {k: v for k, v in _clm.items() if v} == dict(PSOE=17, PP=12, VOX=4)
assert {k: v for k, v in dhondt(MEL, 25, MEL_VAL, .05).items() if v} == dict(PP=14, CPM=5, PSOE=3, VOX=2, SML=1)
assert sum(MEL.values()) + 394 == MEL_VAL and sum(CLM[p][1]['PSOE'] for p in CLM) == CLM_PSOE


def escanos_fig(titulo, sub, filas, mayoria, fuente, total):
    return figura(titulo, sub, barras([(nom, e, COLF.get(c, c), f'{e} · {n(v)} votos') for nom, c, e, v, *_ in filas], max(mayoria, filas[0][2]) + 2, 'Escaños', W=640, ml=150,
                                     linea=(mayoria, f'Mayoría absoluta: {mayoria} de {total}'), separar=True), fuente,
                  tabla=(['Candidatura', 'Votos', '% de válidos', 'Escaños'], [[nom, n(v), p1(100 * v / filas[0][4]), str(e)] for nom, c, e, v, *_ in filas]))


LIM_CCAA = 'Votos y escaños de las actas oficiales de la Junta Electoral publicadas en el boletín enlazado; los márgenes son cálculo propio con D\'Hondt y la barrera de su ley electoral, suponiendo que los votos van o vienen de la abstención.'
CAL_CCAA = "Porcentajes sobre votos válidos (candidaturas y blancos). Márgenes: el menor número de votos que cambia el reparto, con la ley D'Hondt y la barrera de la comunidad."

# ================================================================================ 14. Cantabria
pso_9 = margen(CANT, 35, CANT_VAL, .05, 'PSOE', 1)
prc_9 = margen(CANT, 35, CANT_VAL, .05, 'PRC', 1)
dif14 = CANT['PRC'] - CANT['PSOE']
assert dif14 == 606
f14 = [('PP', 'PP', 15, CANT['PP'], CANT_VAL), ('PRC', 'PRC', 8, CANT['PRC'], CANT_VAL), ('PSOE', 'PSOE', 8, CANT['PSOE'], CANT_VAL), ('Vox', 'VOX', 4, CANT['VOX'], CANT_VAL)]
g14 = escanos_fig('El Parlamento de Cantabria', 'Escaños tras las autonómicas del 28 de mayo de 2023 (35 en total)', f14, 18,
                  f'Fuente: Gobierno de Cantabria, resultados definitivos de las elecciones al Parlamento de Cantabria de 2023. Cálculo propio de los porcentajes.', 35)
C14 = f'''
<p data-tipo="dato">En las autonómicas del 28 de mayo de 2023 en Cantabria, el PRC de Miguel Ángel Revilla sacó {n(CANT['PRC'])} votos y el PSOE, {n(CANT['PSOE'])}: {dif14} votos de diferencia, el {n(100 * dif14 / CANT_VAL, 2)} % de los votos válidos. Los dos se quedaron con 8 escaños. Ganó el PP, con {n(CANT['PP'])} votos y 15 de los 35 escaños, a tres de la mayoría absoluta.</p>
<p data-tipo="dato">Con nuestro cálculo, al PSOE le habrían hecho falta {n(pso_9)} votos más para sacar el noveno escaño, y al PRC, {n(prc_9)}. Podemos-IU, con {n(CANT['PODIU'])} votos (el {p1(100 * CANT['PODIU'] / CANT_VAL)} %), se quedó fuera por la barrera del 5 %.</p>
{g14}
<h2>Presidenta con la abstención del PRC</h2>
<p data-tipo="contexto">María José Sáenz de Buruaga (PP) fue investida presidenta el 3 de julio de 2023 en segunda votación, con 15 votos a favor, 12 en contra (PSOE y Vox) y las 8 abstenciones del PRC, que había firmado con el PP un acuerdo para evitar la entrada de Vox en el Gobierno, según <a href="{EP_BURUAGA}">Europa Press</a>.</p>
<p data-tipo="contexto">Cantabria vuelve a votar el 23 de mayo de 2027. Las encuestas, en {L('calendario-elecciones-mayo-2027-23m', 'el calendario del 23-M')} y en la página de encuestas autonómicas.</p>
'''
Q14 = [('¿Cuántos votos separaron al PRC y al PSOE en Cantabria?', f'{dif14}: {n(CANT["PRC"])} frente a {n(CANT["PSOE"])} en las autonómicas de 2023. Los dos sacaron 8 escaños.'),
       ('¿Quién gobierna en Cantabria?', 'El PP, con María José Sáenz de Buruaga, investida en julio de 2023 con la abstención del PRC.')]
alta('cantabria-prc-psoe-606-votos-23m', 'Rarezas del 23-M',
     f'Cantabria: {dif14} votos separaron al PRC del PSOE, y empataron a 8 escaños ({n(CANT["PRC"])} frente a {n(CANT["PSOE"])})',
     f'Ganó el PP con 15 de 35 escaños, y Buruaga fue presidenta con la abstención del PRC. Al PSOE le faltaron {n(pso_9)} votos para un noveno escaño.',
     C14, Q14, 'Fuente: Gobierno de Cantabria (resultados definitivos de las autonómicas de 2023) y Europa Press. Cálculo propio de los márgenes.',
     [[CANT_W, 'Gobierno de Cantabria, resultados de las elecciones al Parlamento de Cantabria (2023, definitivos)'], [EP_BURUAGA, 'Europa Press (Onda Vasca), investidura de Sáenz de Buruaga, 3-7-2023'],
      [LOREG, 'BOE, Ley Orgánica 5/1985, del Régimen Electoral General']],
     'Los votos y escaños de las elecciones al Parlamento de Cantabria de 2023 y la investidura de la presidenta.', LIM_CCAA, CAL_CCAA, figura_i=0, lugar='Cantabria')

# ================================================================================ 15. Madrid
dif15 = MAD['MM'] - MAD['PSOE']
assert dif15 == 6335
mm28 = margen(MAD, 135, MAD_VAL, .05, 'MM', 1)
ps28 = margen(MAD, 135, MAD_VAL, .05, 'PSOE', 1)
pp69 = margen(MAD, 135, MAD_VAL, .05, 'PP', -1)
pod5 = round(.05 * MAD_VAL - MAD['PODIU'])
f15 = [('PP', 'PP', 70, MAD['PP'], MAD_VAL), ('Más Madrid', 'MM', 27, MAD['MM'], MAD_VAL), ('PSOE', 'PSOE', 27, MAD['PSOE'], MAD_VAL), ('Vox', 'VOX', 11, MAD['VOX'], MAD_VAL)]
g15 = escanos_fig('La Asamblea de Madrid', 'Escaños tras las autonómicas del 28 de mayo de 2023 (135 en total)', f15, 68,
                  'Fuente: Junta Electoral Provincial de Madrid, acta de proclamación (BOCM núm. 136, 9-6-2023). Cálculo propio de los porcentajes.', 135)
C15 = f'''
<p data-tipo="dato">En las autonómicas de 2023 en Madrid, Más Madrid sacó {n(MAD['MM'])} votos y el PSOE, {n(MAD['PSOE'])}: {n(dif15)} votos más, y los mismos escaños, 27 cada uno, según el acta de la Junta Electoral publicada en el <a href="{BOCM}">BOCM</a>. Más Madrid fue segunda fuerza por segunda vez seguida.</p>
<p data-tipo="dato">Con nuestro cálculo, a Más Madrid le habrían hecho falta {n(mm28)} votos más para el escaño 28, y al PSOE, {n(ps28)}. El PP de Isabel Díaz Ayuso sacó {n(MAD['PP'])} votos y 70 escaños: dos más que la mayoría absoluta. Con {n(pp69)} votos menos se habría quedado en 69.</p>
{g15}
<h2>Podemos, fuera por {n(pod5)} votos</h2>
<p data-tipo="dato">Podemos-IU-Alianza Verde sacó {n(MAD['PODIU'])} votos, el {n(100 * MAD['PODIU'] / MAD_VAL, 2)} %. La barrera en Madrid es el 5 % de los votos válidos: le faltaron unos {n(pod5)} votos para entrar en la Asamblea, donde tenía 10 diputados.</p>
<p data-tipo="contexto">Madrid vuelve a votar el 23 de mayo de 2027, con una Asamblea de 143 diputados: lo contamos en {L('asamblea-madrid-143-diputados-23m', 'la pieza de los 143')}.</p>
'''
Q15 = [('¿Cuántos votos sacaron Más Madrid y el PSOE en 2023?', f'Más Madrid, {n(MAD["MM"])}, y el PSOE, {n(MAD["PSOE"])}: {n(dif15)} de diferencia y 27 escaños cada uno.'),
       ('¿Por qué Podemos se quedó fuera de la Asamblea de Madrid?', f'Sacó el {n(100 * MAD["PODIU"] / MAD_VAL, 2)} % y la barrera es el 5 %: le faltaron unos {n(pod5)} votos.')]
alta('madrid-mas-madrid-psoe-empate-27-23m', 'Rarezas del 23-M',
     f'Más Madrid sacó {n(dif15)} votos más que el PSOE en la Comunidad de Madrid y empataron a 27 escaños',
     f'A Más Madrid le faltaron {n(mm28)} votos para el escaño 28. Podemos se quedó fuera de la Asamblea por unos {n(pod5)} votos.',
     C15, Q15, 'Fuente: Junta Electoral Provincial de Madrid, acta de proclamación de las elecciones a la Asamblea de Madrid (BOCM, 9-6-2023). Cálculo propio de los márgenes.',
     [[BOCM, 'BOCM núm. 136, 9-6-2023: acta de proclamación de la Junta Electoral Provincial de Madrid'], [LOREG, 'BOE, Ley Orgánica 5/1985, del Régimen Electoral General']],
     'Los votos y escaños de las elecciones a la Asamblea de Madrid de 2023.', LIM_CCAA, CAL_CCAA, figura_i=0, lugar='Comunidad de Madrid')

# ================================================================================ 16. CLM y La Rioja
m16 = {p: margen(v, nn, val, .03, 'PSOE', -1) for p, (nn, v, val) in CLM.items()}
p_min = min(m16, key=m16.get)
pp_cr = margen(CLM[p_min][1], CLM[p_min][0], CLM[p_min][2], .03, 'PP', 1)
rio_pp = margen(RIO, 33, RIO_VAL, .05, 'PP', -1)
rio_pod = margen(RIO, 33, RIO_VAL, .05, 'PODIU', -1)
rio_vox = margen(RIO, 33, RIO_VAL, .05, 'VOX', 1)
assert p_min == 'Ciudad Real' and m16[p_min] == 1476 and rio_pp == 3825 and rio_pod == 28
g16 = figura('Dos mayorías por un escaño', 'Escaños del partido ganador en las autonómicas de 2023 (33 en cada parlamento; la mayoría absoluta, 17)',
             barras([('PSOE, Castilla-La Mancha', 17, 'var(--psoe)', f'17 · {p1(100 * CLM_PSOE / CLM_VAL)} %'), ('PP, La Rioja', 17, 'var(--pp)', f'17 · {p1(100 * RIO["PP"] / RIO_VAL)} %')],
                    20, 'Escaños', W=640, ml=230, linea=(17, 'Mayoría absoluta: 17'), separar=True),
             'Fuente: Junta Electoral de Castilla-La Mancha (DOCM núm. 114, 16-6-2023) y Junta Electoral de La Rioja (BOR núm. 125, 20-6-2023). Cálculo propio.',
             tabla=(['Provincia de Castilla-La Mancha', 'Escaños', 'Votos del PSOE', 'Votos que habrían costado un escaño al PSOE'],
                    [[p, str(nn), n(v['PSOE']), n(m16[p])] for p, (nn, v, val) in CLM.items()]))
C16 = f'''
<p data-tipo="dato">En las autonómicas de 2023 hubo dos mayorías absolutas por la mínima: el PSOE de Emiliano García-Page en Castilla-La Mancha y el PP de Gonzalo Capellán en La Rioja sacaron 17 de 33 escaños, uno más de la mitad.</p>
<h2>Castilla-La Mancha: se decidió en Ciudad Real</h2>
<p data-tipo="dato">El PSOE sacó {n(CLM_PSOE)} votos, el {n(100 * CLM_PSOE / CLM_VAL, 2)} %, y 17 escaños; el PP, {n(CLM_PP)} y 12, y Vox, {n(CLM_VOX)} y 4, según el acta publicada en el <a href="{DOCM}">DOCM</a>. Los escaños se reparten por provincias, y el que daba la mayoría estuvo en Ciudad Real: con nuestro cálculo, con {n(m16[p_min])} votos menos allí el PSOE habría sacado 3 escaños en vez de 4, y 16 en total. Al PP le bastaban {n(pp_cr)} votos más en Ciudad Real para quitárselo.</p>
{g16}
<h2>La Rioja: el último escaño, por 28 votos</h2>
<p data-tipo="dato">El PP sacó {n(RIO['PP'])} votos, el {p1(100 * RIO['PP'] / RIO_VAL)} %, y 17 escaños; el PSOE, {n(RIO['PSOE'])} y 12; Vox, {n(RIO['VOX'])} y 2, y Podemos-IU, {n(RIO['PODIU'])} y 2, según el acta publicada en el <a href="{BOR}">BOR</a>. Con {n(rio_pp)} votos menos, el PP se habría quedado en 16.</p>
<p data-tipo="dato">Hay otra rareza: el último de los 33 escaños fue para Podemos-IU, su segundo, por {rio_pod} votos. Con {rio_pod} votos menos de Podemos-IU, o con {rio_vox} más de Vox, ese escaño habría sido el tercero de Vox. El Partido Riojano + España Vaciada, con {n(RIO['PRE'])} votos ({p1(100 * RIO['PRE'] / RIO_VAL)} %), se quedó fuera por la barrera del 5 %.</p>
'''
Q16 = [('¿Cuántos escaños sacó el PSOE en Castilla-La Mancha en 2023?', f'17 de 33, la mayoría absoluta justa, con el {n(100 * CLM_PSOE / CLM_VAL, 2)} % de los votos.'),
       ('¿Cuántos escaños tiene el PP en La Rioja?', f'17 de 33, con {n(RIO["PP"])} votos ({p1(100 * RIO["PP"] / RIO_VAL)} %).')]
alta('mayorias-absolutas-un-escano-clm-la-rioja-23m', 'Rarezas del 23-M',
     'Dos mayorías absolutas por un escaño: el PSOE en Castilla-La Mancha y el PP en La Rioja, cada uno con 17 de 33',
     f'La de Page dependió de {n(m16[p_min])} votos en Ciudad Real. En La Rioja, el último escaño fue para Podemos-IU por {rio_pod} votos.',
     C16, Q16, 'Fuente: actas de las Juntas Electorales de Castilla-La Mancha (DOCM, 16-6-2023) y de La Rioja (BOR, 20-6-2023). Cálculo propio de los márgenes.',
     [[DOCM, 'DOCM núm. 114, 16-6-2023: resultados de las elecciones a las Cortes de Castilla-La Mancha'], [BOR, 'BOR núm. 125, 20-6-2023: escrutinio general de las elecciones al Parlamento de La Rioja'],
      [PARL_RIOJA, 'Parlamento de La Rioja, resultados electorales de 2023']],
     'Los votos y escaños de las autonómicas de 2023 en Castilla-La Mancha, por provincia, y en La Rioja.', LIM_CCAA + ' En Castilla-La Mancha, barrera del 3 % por provincia; en La Rioja, del 5 %.',
     CAL_CCAA, figura_i=0)

# ================================================================================ 17. Navarra
NAV = [('UPN', 'UPN', 15), ('PSN-PSOE', 'PSOE', 11), ('EH Bildu', 'BILDU', 9), ('Geroa Bai', 'GB', 7), ('PP', 'PP', 3), ('Contigo Zurekin', 'CONTIGO', 3), ('Vox', 'VOX', 2)]
assert sum(e for *_, e in NAV) == 50
g17 = figura('El Parlamento de Navarra', 'Escaños tras las elecciones del 28 de mayo de 2023 (50 en total; la mayoría absoluta, 26)',
             barras([(a, e, COLF[c], str(e)) for a, c, e in NAV], 26, 'Escaños', W=640, ml=150, linea=(26, 'Mayoría absoluta: 26'), separar=True),
             'Fuente: Informe Comunidades Autónomas 2023 (Instituto de Derecho Público), con los datos del Gobierno de Navarra.',
             tabla=(['Votación de investidura (15-8-2023)', 'Diputados', 'Grupos'], [['Sí', '21', 'PSN-PSOE, Geroa Bai, Contigo Zurekin'], ['No', '20', 'UPN, PP, Vox'], ['Abstención', '9', 'EH Bildu']]))
C17 = f'''
<p data-tipo="dato">UPN ganó las elecciones al Parlamento de Navarra de 2023 con 15 de los 50 escaños, ya sin la coalición Navarra Suma: el PP se presentó por separado y sacó 3. El PSN-PSOE de María Chivite quedó segundo con 11, por delante de EH Bildu (9), Geroa Bai (7), Contigo Zurekin (3) y Vox (2), según el <a href="{IDP('navarra')}">Informe Comunidades Autónomas</a> del Instituto de Derecho Público.</p>
{g17}
<h2>Investida en segunda votación</h2>
<p data-tipo="contexto">Chivite fue investida el 15 de agosto de 2023, en segunda votación, con 21 votos a favor (PSN, Geroa Bai y Contigo Zurekin), 20 en contra (UPN, PP y Vox) y las 9 abstenciones de EH Bildu. El día anterior no había alcanzado la mayoría absoluta, según el mismo informe y <a href="{EP_CHIVITE}">Europa Press</a>. Su Gobierno suma 21 de 50 escaños.</p>
<p data-tipo="patrón">La primera fuerza no gobierna en Navarra desde 2015: entonces ganó UPN y gobernó Uxue Barkos (Geroa Bai); desde 2019, Chivite, segunda las dos veces.</p>
<p data-tipo="contexto">Navarra vuelve a votar el 23 de mayo de 2027, salvo adelanto. UPN y el PP se presentan por separado otra vez; el 29N fueron en una sola lista al Congreso ({L('feijoo-pamplona-upn-pp-secciones-29n', 'el voto de Pamplona')}).</p>
'''
Q17 = [('¿Quién ganó las elecciones en Navarra en 2023?', 'UPN, con 15 de 50 escaños. Gobierna María Chivite (PSN-PSOE), segunda con 11, investida con la abstención de EH Bildu.')]
alta('navarra-upn-gana-gobierna-chivite-23m', 'Rarezas del 23-M',
     'Navarra: UPN ganó con 15 de 50 escaños y gobierna Chivite, la segunda, con 11 y la abstención de EH Bildu',
     'Fue investida en segunda votación por 21 votos a 20. La primera fuerza no gobierna en Navarra desde 2015.',
     C17, Q17, 'Fuente: Informe Comunidades Autónomas 2023 (IDP) y Europa Press.',
     [[IDP('navarra'), 'Instituto de Derecho Público, Informe Comunidades Autónomas 2023: Navarra'], [EP_CHIVITE, 'Europa Press (Última Hora), Chivite investida presidenta de Navarra, 15-8-2023']],
     'Los escaños de las elecciones al Parlamento de Navarra de 2023 y la votación de investidura.',
     'Escaños y votación de investidura, de las fuentes enlazadas: no hemos podido abrir el acta de la Junta Electoral de Navarra.', 'Escaños: los proclamados.', figura_i=0, lugar='Navarra')

# ================================================================================ 18. Murcia
MUR = dict(PP=293051, PSOE=175505, VOX=121321)
g18 = figura('La Asamblea Regional de Murcia', 'Escaños tras las autonómicas del 28 de mayo de 2023 (45 en total; la mayoría absoluta, 23)',
             barras([('PP', 21, 'var(--pp)', '21'), ('PSOE', 13, 'var(--psoe)', '13'), ('Vox', 9, 'var(--vox)', '9'), ('Podemos-IU-AV', 2, '#6b2c91', '2')], 23, 'Escaños', W=640, ml=150,
                    linea=(23, 'Mayoría absoluta: 23'), separar=True),
             'Fuente: Junta Electoral de la Región de Murcia, resultados definitivos (BORM núm. 135, 14-6-2023), e Informe Comunidades Autónomas 2023 (IDP).',
             tabla=(['Fecha', 'Votación', 'Sí', 'No'], [['7-7-2023', 'Primera votación (mayoría absoluta)', '21 (PP)', '24'], ['10-7-2023', 'Segunda votación (mayoría simple)', '21 (PP)', '24 (PSOE, Vox, Podemos)'],
                                                        ['7-9-2023', 'Tras el acuerdo PP-Vox', '30 (PP y Vox)', '15']]))
C18 = f'''
<p data-tipo="dato">El PP de Fernando López Miras ganó las autonómicas de 2023 en la Región de Murcia con {n(MUR['PP'])} votos y 21 de los 45 escaños, a dos de la mayoría absoluta. El PSOE sacó 13 y Vox, 9, según los resultados definitivos de la Junta Electoral publicados en el <a href="{BORM}">BORM</a>. Murcia tiene una sola circunscripción y una barrera del 3 %: la agrupación cartagenera MC-REG se quedó fuera con el 2,94 %.</p>
{g18}
<h2>Dos investiduras fallidas</h2>
<p data-tipo="contexto">López Miras quiso gobernar solo. El 7 de julio, en primera votación, sacó los 21 votos del PP, dos menos de los necesarios. El 10 de julio, en segunda, le bastaba con la abstención de Vox, pero Vox votó en contra: 21 a 24, según <a href="{IND_MURCIA}">El Independiente</a>. Vox exigía entrar en el Gobierno, como en otras comunidades.</p>
<p data-tipo="contexto">Tras las generales de julio, el PP cedió. El acuerdo con Vox, anunciado el 1 de septiembre, le dio dos consejerías (Fomento y la vicepresidencia de Seguridad, Interior y Emergencias), y López Miras fue investido el 7 de septiembre con 30 votos, los del PP y Vox, el mismo día en que expiraba el plazo para evitar la repetición electoral, según <a href="{RTVC_MURCIA}">RTVC</a>, <a href="{TO_MURCIA}">The Objective</a> y el <a href="{IDP('murcia')}">Informe Comunidades Autónomas</a>.</p>
<p data-tipo="contexto">Murcia vuelve a votar el 23 de mayo de 2027.</p>
'''
Q18 = [('¿Cuántas investiduras perdió López Miras?', 'Dos, el 7 y el 10 de julio de 2023, porque Vox votó en contra. Fue investido el 7 de septiembre, con 30 votos del PP y Vox.')]
alta('murcia-lopez-miras-investiduras-vox-23m', 'Rarezas del 23-M',
     'Murcia: López Miras ganó con 21 escaños, a 2 de la mayoría, y perdió dos investiduras en julio antes de pactar con Vox en septiembre',
     'Vox votó en contra el 7 y el 10 de julio de 2023. La investidura llegó el 7 de septiembre, el día en que expiraba el plazo, con dos consejerías para Vox.',
     C18, Q18, 'Fuente: Junta Electoral de la Región de Murcia (BORM, 14-6-2023), Informe Comunidades Autónomas 2023 (IDP) y prensa enlazada.',
     [[BORM, 'BORM núm. 135, 14-6-2023: resultados definitivos de las elecciones a la Asamblea Regional de Murcia'], [IDP('murcia'), 'Instituto de Derecho Público, Informe Comunidades Autónomas 2023: Región de Murcia'],
      [IND_MURCIA, 'El Independiente, Vox vuelve a votar en contra de López Miras, 10-7-2023'], [TO_MURCIA, 'The Objective, López Miras reelegido presidente de Murcia, 7-9-2023']],
     'Los escaños de las autonómicas de 2023 en Murcia y las tres votaciones de investidura.', 'Escaños y votaciones, de las fuentes enlazadas.', 'Escaños: los proclamados.', figura_i=0, lugar='Región de Murcia')

# ================================================================================ 19. Asturias
AST = [('PSOE', 'PSOE', 19), ('PP', 'PP', 17), ('Vox', 'VOX', 4), ('Convocatoria por Asturies (IU-Más País-IAS)', 'IUMP', 3), ('Podemos', 'PODEMOS', 1), ('Foro', 'FORO', 1)]
assert sum(e for *_, e in AST) == 45
g19 = figura('La Junta General del Principado', 'Escaños tras las autonómicas del 28 de mayo de 2023 (45 en total; la mayoría absoluta, 23)',
             barras([(a, e, COLF[c], str(e)) for a, c, e in AST], 23, 'Escaños', W=640, ml=300, linea=(23, 'Mayoría absoluta: 23'), separar=True),
             'Fuente: Informe Comunidades Autónomas 2023 (Instituto de Derecho Público).')
C19 = f'''
<p data-tipo="dato">El PSOE de Adrián Barbón ganó las autonómicas de 2023 en Asturias con 19 de los 45 escaños, uno menos que en 2019. Con los 3 de Convocatoria por Asturies (IU, Más País e Izquierda Asturiana) sumaba 22, uno menos que la mayoría absoluta. El escaño que faltaba era el único de Podemos, que había sacado 4 en 2019, según el <a href="{IDP('asturias')}">Informe Comunidades Autónomas</a> del Instituto de Derecho Público.</p>
{g19}
<h2>Sin votos en contra</h2>
<p data-tipo="contexto">Barbón fue investido el 19 de julio de 2023 en primera votación, por mayoría absoluta, con los 23 votos del PSOE, Convocatoria por Asturies y Podemos, cuya diputada no decidió su voto hasta el último momento. El PP, Vox y Foro se abstuvieron: en la Junta General no se puede votar en contra de un candidato, solo a favor o abstenerse, según el mismo informe. El nombramiento se publicó en el <a href="{BOE_BARBON}">BOE</a>.</p>
<p data-tipo="contexto">Asturias vuelve a votar el 23 de mayo de 2027.</p>
'''
Q19 = [('¿Cuántos escaños tiene el PSOE en Asturias?', '19 de 45 desde las autonómicas de 2023. Gobierna con Convocatoria por Asturies (3) y llegó a la mayoría absoluta con el escaño de Podemos.'),
       ('¿Se puede votar en contra en una investidura en Asturias?', 'No: en la Junta General los diputados solo pueden votar a favor de un candidato o abstenerse.')]
alta('asturias-barbon-mayoria-escano-podemos-23m', 'Rarezas del 23-M',
     'Asturias: Barbón llegó justo a la mayoría, 23 de 45, gracias al único escaño de Podemos',
     'Fue investido en primera votación, sin un solo voto en contra: en la Junta General no se puede votar «no».',
     C19, Q19, 'Fuente: Informe Comunidades Autónomas 2023 (IDP) y BOE.',
     [[IDP('asturias'), 'Instituto de Derecho Público, Informe Comunidades Autónomas 2023: Principado de Asturias'], [BOE_BARBON, 'BOE, Real Decreto de nombramiento del presidente del Principado de Asturias, 20-7-2023']],
     'Los escaños de las autonómicas de 2023 en Asturias y la votación de investidura.',
     'Escaños y votación, de las fuentes enlazadas: no hemos podido abrir el acta de la Junta Electoral de Asturias.', 'Escaños: los proclamados.', figura_i=0, lugar='Asturias')

# ================================================================================ 20. Melilla
f20 = [('PP', 'PP', 14, MEL['PP'], MEL_VAL), ('Coalición por Melilla', 'CPM', 5, MEL['CPM'], MEL_VAL), ('PSOE', 'PSOE', 3, MEL['PSOE'], MEL_VAL), ('Vox', 'VOX', 2, MEL['VOX'], MEL_VAL), ('Somos Melilla', 'SML', 1, MEL['SML'], MEL_VAL)]
g20 = escanos_fig('La Asamblea de Melilla', 'Escaños tras las elecciones del 28 de mayo de 2023 (25 en total)', f20, 13,
                  'Fuente: Junta Electoral Central, resultados de las elecciones locales de 2023 (BOE-A-2023-22387). Cálculo propio de los porcentajes.', 25)
mel_pp = margen(MEL, 25, MEL_VAL, .05, 'PP', -1)
C20 = f'''
<p data-tipo="dato">En las elecciones del 28 de mayo de 2023, el PP sacó en Melilla {n(MEL['PP'])} votos, el {p1(100 * MEL['PP'] / MEL_VAL)} % de los válidos, y 14 de los 25 escaños de la Asamblea, según el resumen oficial de la Junta Electoral Central publicado en el <a href="{BOE_MEL}">BOE</a>. Coalición por Melilla, que gobernaba con el PSOE, bajó a 5. Con nuestro cálculo, el PP habría seguido con mayoría absoluta aunque hubiera tenido {n(mel_pp - 1)} votos menos.</p>
{g20}
<h2>Presidente por sexta vez</h2>
<p data-tipo="contexto">Juan José Imbroda fue elegido presidente en la sesión constitutiva de la Asamblea del 7 de julio de 2023, con los votos de los 14 diputados del PP, y nombrado por el Gobierno ese mismo día (<a href="{BOE_IMB}">BOE</a>). Ya había sido presidente entre 2000 y 2019: fue su sexta investidura, según la crónica de su toma de posesión (<a href="{UH_IMBRODA}">EFE</a>).</p>
<p data-tipo="contexto">La campaña estuvo marcada por la investigación de una presunta compra de votos por correo: la Policía detuvo a nueve personas (<a href="{TO_MEL_VOTOS}">The Objective</a>). En 2019, Coalición por Melilla había sacado 8 escaños (<a href="{UH_MEL19}">Última Hora</a>). El voto de Melilla en las generales, y las sospechas del 29N, en {L('ceuta-melilla-participacion-mesa-a-mesa-29n', 'Ceuta y Melilla, mesa a mesa')}; su historia en las municipales, en {L('melilla-municipales-23m', 'Melilla ante el 23-M')}.</p>
{msec('melilla')}
'''
Q20 = [('¿Cuántos escaños tiene el PP en Melilla?', f'14 de 25 desde mayo de 2023, con {n(MEL["PP"])} votos ({p1(100 * MEL["PP"] / MEL_VAL)} %). El presidente es Juan José Imbroda.')]
alta('melilla-imbroda-sexta-vez-23m', 'Rarezas del 23-M',
     f'Melilla: el PP sacó el {p1(100 * MEL["PP"] / MEL_VAL)} % y 14 de 25 escaños, e Imbroda fue elegido presidente por sexta vez',
     'Había presidido la ciudad de 2000 a 2019. Coalición por Melilla, que gobernaba con el PSOE, bajó de 8 a 5 escaños.',
     C20, Q20, 'Fuente: Junta Electoral Central (BOE, 1-11-2023), BOE y EFE.',
     [[BOE_MEL, 'BOE-A-2023-22387: resumen de los resultados de las elecciones locales de 2023 (Ceuta y Melilla)'], [BOE_IMB, 'BOE, Real Decreto 605/2023, nombramiento del presidente de la Ciudad de Melilla'],
      [UH_IMBRODA, 'EFE (Última Hora), toma de posesión de Imbroda, 15-7-2023']],
     'Los votos y escaños de las elecciones a la Asamblea de Melilla de 2023 y la elección del presidente.', LIM_CCAA.replace("su ley electoral", "la Ley Electoral (5 %)"),
     CAL_CCAA, figura_i=0, lugar='Melilla', secciones=True)

print(len(PIEZAS), 'piezas')
for s in PIEZAS:
    m = json.loads((SALIDA_META / f'{s}.json').read_text(encoding='utf-8'))
    print(f'\n{s}\n  {m["titulo"]}\n  {m["entradilla"]}')
