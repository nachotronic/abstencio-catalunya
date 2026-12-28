"""Siete piezas de contexto para las municipales del 23 de mayo de 2027, en reportaje, con gráficos y mapas interactivos.

Nacho, 28-12-2026, sobre los siete titulares propuestos (con su demanda de Search Console y Trends): «Hazas todas. Alargadas.
Reportaje y con gráficos dinámicos y mapas».

Datos: datos/contexto_23m.json (contexto_23m_datos.py: ficheros oficiales de Interior de 2019 y 2023 y retribuciones ISPA 2025),
datos/municipales_23m.csv y municipales_23m_listas.json (municipales_23m_datos.py), las piezas de las ciudades
(datos/ciudades_23m/*.json y la lista de alcaldes de ciudades_23m_textos.py) y las de historia de las comunidades
(actualidad/src/comunidades/piezas/*.py, lista de presidentes).
Salida: actualidad/src/<slug>.html, datos/contexto_23m/<slug>.json (para construir.py) y datos/cifras_contexto_23m/<slug>.json.
Uso, desde la raíz: python3 actualidad/src/resumenes/contexto_23m.py
"""
import ast
import json
import re
import sys

import pandas as pd

import comun
import mapa23m
from comun import BASE, RAIZ, SRC, barras, esc, figura, mapa_provincias, n

sys.path.insert(0, str(SRC))
from ciudades_23m_textos import TEXTOS as TX_CIUDADES   # noqa: E402

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p1 = lambda v: n(v, 1)
FECHA, FECHA_ISO = '28 de diciembre de 2026', '2026-12-28'
DATOS = SRC / 'resumenes' / 'datos'
O = json.load(open(DATOS / 'contexto_23m.json', encoding='utf-8'))
M = pd.read_csv(DATOS / 'municipales_23m.csv', dtype={'cod': str}).set_index('cod')
LI = json.load(open(DATOS / 'municipales_23m_listas.json', encoding='utf-8'))
SALIDA_META = DATOS / 'contexto_23m'
SALIDA_META.mkdir(exist_ok=True)
SALIDA_CIFRAS = DATOS / 'cifras_contexto_23m'
SALIDA_CIFRAS.mkdir(exist_ok=True)

INTERIOR = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/'
LOREG = 'https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672'
LBRL = 'https://www.boe.es/buscar/act.php?id=BOE-A-1985-5392'
PGE23 = 'https://www.boe.es/buscar/act.php?id=BOE-A-2022-22128'
TC_134 = 'https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-14587'
RD_PADRON = 'https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-25458'
ISPA = 'https://digital.gob.es/funcion-publica/dgfp/espacio-ispa/estadisticas/informac_estad_2024'
ISPA_XLS = 'https://digital.gob.es/content/dam/portal-mtdfp/funcion-publica/dgfp/ispa/ispa2025/retrib_2024/retribuciones_alcaldes.xlsx'
ISPA_NOTA = 'https://digital.gob.es/content/dam/portal-mtdfp/funcion-publica/dgfp/ispa/ispa2025/retrib_2024/nota_explicativa.pdf'
ISPA_SIN = 'https://digital.gob.es/content/dam/portal-mtdfp/funcion-publica/dgfp/ispa/ispa2025/retrib_2024/ayuntamientos_sin_remitir.xlsx'
INE_UE = 'https://www.ine.es/dyngs/Prensa/EM2027CEREUE.htm'
INE_ARV = 'https://www.ine.es/dyngs/Prensa/EM2027CEREARV.htm'
INE_CEL = 'https://www.ine.es/dyngs/CEL/index.htm?cid=383'
INE_NP23 = 'https://www.ine.es/prensa/elec_mayo_2023.pdf'
SEDE_UE = 'https://sede.ine.gob.es/tramite/manifestacion_voluntad_voto/'
VOZ_HORAS = 'https://www.vozpopuli.com/espana/elecciones-municipales-2023/resultados-provisionale-28-m-sabran-22-30-habra-cifras-participacion-14-00-18-00.html'
HIST_EL = 'https://www.historiaelectoral.com/'
ENC_AUT = f'{BASE}encuestas/autonomicas-2027/'
ENC_MUN = f'{BASE}encuestas/municipales-2027/'
EL27 = f'{BASE}elecciones/autonomicas-2027/'

F_INT = [INTERIOR, 'Ministerio del Interior, resultados electorales (área de descargas): municipales de 1979 a 2023']
F_LOREG = [LOREG, 'BOE, Ley Orgánica 5/1985, del Régimen Electoral General (texto consolidado)']
COLF = {'PP': 'var(--pp)', 'PSOE': 'var(--psoe)', 'VOX': 'var(--vox)', 'BILDU': 'var(--bildu)', 'PNV': 'var(--pnv)', 'ERC': 'var(--erc)',
        'JUNTS': 'var(--junts)', 'BNG': 'var(--bng)', 'CC': 'var(--cc)', 'CS': '#eb6109', 'IZQ': 'var(--sumar)', 'IU': '#b3001b',
        'UCD': '#e8862a', 'CDS': '#3f9e55', 'EA': '#4f9d2d', 'UPN': '#0f4c8a', 'PRC': '#a8b400', 'FORO': '#0b5c8f',
        'GB': '#c5003e', 'CPM': '#00897b', 'PFC': '#6d6d9e', 'GIL': '#c27c0e', 'URAS': '#5b7fa6', 'IND': '#8c6d4f',
        'OTRO': 'var(--otros)', 'LOCAL': '#8c6d4f'}
NOMF = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'BILDU': 'EH Bildu', 'PNV': 'PNV', 'ERC': 'ERC', 'JUNTS': 'Junts', 'BNG': 'BNG',
        'CC': 'Coalición Canaria', 'CS': 'Ciudadanos', 'IZQ': 'IU, Podemos, Compromís, Más Madrid y confluencias', 'OTRO': 'Listas locales y otras'}
CIF = {}
PIEZAS = []
ESTILO = mapa23m.ESTILO + '''<style>
.rej text{font-family:var(--ui);font-size:12px;fill:var(--fg)}.rej .lab{fill:var(--muted)}
.rej rect:hover{stroke:var(--fg);stroke-width:1.5}
</style>
'''


def nom_mun(c):
    s = str(M.at[c, 'municipio'])
    s = {'València': 'Valencia', 'Elx/Elche': 'Elche', 'Castelló de la Plana': 'Castellón de la Plana', 'Alacant/Alicante': 'Alicante',
         'Donostia/San Sebastián': 'San Sebastián', 'Palma': 'Palma', 'Vitoria-Gasteiz': 'Vitoria'}.get(s, s)
    if '/' in s:
        s = s.split('/')[0]
    m = re.match(r'^(.*), (l\'|el|la|les|los|las|o|a|as|os|els|es|sa|ses)$', s, re.I)
    if m:
        art = m.group(2)
        s = art.capitalize() + ('' if art.endswith("'") else ' ') + m.group(1)
    return s


def js(datos):
    for o in datos['M23'].values():
        mapa23m.compacta(o)
    return '<script>const D=' + json.dumps(datos, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa23m.JS + '</script>\n'


def escala(v, lo, hi, base='#2f6db5'):
    """Color secuencial (claro a oscuro) de un mismo tono, para datos que no son de partido."""
    if v is None or v != v:
        return 'var(--grid)'
    t = max(0.0, min(1.0, (v - lo) / (hi - lo)))
    return f'color-mix(in srgb,{base} {round(18 + 82 * t)}%,var(--bg))'


def alta(slug, corto, h1, dek, cuerpo, preguntas, foot, fuentes, compara, limites, calculo, scripts='', figura_i=0, lugar='España'):
    PIEZAS.append(slug)
    ENL = (f'{L("calendario-elecciones-mayo-2027-23m", "El calendario del 23-M")} · {L("mayorias-absolutas-ayuntamientos-23m", "Las mayorías absolutas de 2023")} · '
           f'<a href="{ENC_MUN}">Encuestas de las municipales</a>')
    comun.pieza(slug, corto, h1, dek, FECHA, ESTILO + cuerpo, preguntas, ENL, foot, scripts=scripts)
    meta = dict(slug=slug, fecha=FECHA_ISO, titulo=re.sub(r'<[^>]+>', '', h1), entradilla=re.sub(r'<[^>]+>', '', dek), antetitulo=corto,
                figura=figura_i, lugar=lugar, compara=compara, limites=limites, calculo=calculo, fuentes=fuentes)
    (SALIDA_META / f'{slug}.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    vistos = {}
    for t_, v_ in comun.CIFRAS:
        vistos.setdefault(t_, v_)
    comun.CIFRAS.clear()
    (SALIDA_CIFRAS / f'{slug}.json').write_text(json.dumps({'texto': vistos}, ensure_ascii=False, indent=0), encoding='utf-8')


def filas_listas(c):
    return [[esc(a), COLF.get(f, 'var(--otros)'), v, pc, e] for a, f, v, pc, e in LI.get(c, [])]


# ================================================================================ capitales: ganadores y alcaldes
CAPS = {'15030': 'A Coruña', '02003': 'Albacete', '03014': 'Alicante', '04013': 'Almería', '05019': 'Ávila', '06015': 'Badajoz', '08019': 'Barcelona',
        '48020': 'Bilbao', '09059': 'Burgos', '10037': 'Cáceres', '11012': 'Cádiz', '12040': 'Castellón', '51001': 'Ceuta', '13034': 'Ciudad Real',
        '14021': 'Córdoba', '16078': 'Cuenca', '20069': 'San Sebastián', '17079': 'Girona', '18087': 'Granada', '19130': 'Guadalajara',
        '21041': 'Huelva', '22125': 'Huesca', '23050': 'Jaén', '35016': 'Las Palmas de Gran Canaria', '24089': 'León', '25120': 'Lleida',
        '26089': 'Logroño', '27028': 'Lugo', '28079': 'Madrid', '29067': 'Málaga', '52001': 'Melilla', '30030': 'Murcia', '32054': 'Ourense',
        '33044': 'Oviedo', '34120': 'Palencia', '07040': 'Palma', '31201': 'Pamplona', '36038': 'Pontevedra', '37274': 'Salamanca',
        '38038': 'Santa Cruz de Tenerife', '39075': 'Santander', '40194': 'Segovia', '41091': 'Sevilla', '42173': 'Soria', '43148': 'Tarragona',
        '44216': 'Teruel', '45168': 'Toledo', '46250': 'Valencia', '47186': 'Valladolid', '01059': 'Vitoria', '49275': 'Zamora', '50297': 'Zaragoza'}
SLUG_CAP = {c: TX_CIUDADES[c]['slug'] for c in CAPS}
ANIOS = ['1979', '1983', '1987', '1991', '1995', '1999', '2003', '2007', '2011', '2015', '2019', '2023']
GANA = {c: json.load(open(DATOS / 'ciudades_23m' / f'{SLUG_CAP[c]}.json', encoding='utf-8'))['variables']['gana_mun'] for c in CAPS}
HIST = {c: json.load(open(DATOS / 'ciudades_23m' / f'{SLUG_CAP[c]}.json', encoding='utf-8'))['variables']['hist'] for c in CAPS}
# siglas propias de las piezas de ciudad -> familia (color) y nombre para el lector
SIG = {'MAREA': ('IZQ', 'Marea Atlántica'), 'BEC': ('IZQ', 'Barcelona en Comú'), 'COMP': ('IZQ', 'Compromís'), 'MM': ('IZQ', 'Más Madrid'),
       'AI': ('IZQ', 'Adelante Izquierda Gaditana'), 'XAV': ('LOCAL', 'Por Ávila'), 'GIL': ('GIL', 'GIL'), 'AEC': ('LOCAL', 'Agrupación Electoral Ceutí'),
       'PFC-1': ('PFC', 'Progreso y Futuro de Ceuta'), 'SI': ('LOCAL', 'Solución Independiente'), 'AICR': ('LOCAL', 'Agrupación Independiente'),
       'IND': ('LOCAL', 'candidatura independiente'), 'IG': ('LOCAL', 'Independientes de Galicia'), 'DO': ('LOCAL', 'Democracia Ourensana'),
       'NA+': ('UPN', 'Navarra Suma'), 'EA': ('EA', 'Eusko Alkartasuna'), 'CDS': ('CDS', 'CDS')}
NOM_P = {'PP': 'PP', 'PSOE': 'PSOE', 'UCD': 'UCD', 'PNV': 'PNV', 'IU': 'IU', 'CC': 'CC', 'BILDU': 'EH Bildu', 'JUNTS': 'CiU / Junts', 'ERC': 'ERC',
         'BNG': 'BNG', 'UPN': 'UPN'}


def fam_cap(s):
    return SIG[s][0] if s in SIG else s


def nom_cap(s, anio=None):
    if s in SIG:
        return SIG[s][1]
    if s == 'PP' and anio in ('1983', '1987'):
        return 'AP (hoy PP)'
    if s == 'PSOE':
        return 'PSOE (PSC en Cataluña)'
    if s == 'CC' and anio and int(anio) < 1993:
        return 'ATI-AIC (hoy CC)'
    return NOM_P.get(s, s)


def alcalde_2023(c):
    """Alcalde elegido en la constitución de junio de 2023: el primero de la lista que empieza en 2023; si nadie empieza en 2023, el que sigue."""
    a = TX_CIUDADES[c].get('alcaldes')
    if not a:
        return None
    for nm, part, fam, ini, fin in a:
        if ini == '2023':
            return nm, part, fam
    for nm, part, fam, ini, fin in a:
        if int(ini) < 2023 and (fin == 'en el cargo' or int(fin) > 2023):
            return nm, part, fam
    return None


ALC_EXTRA = {'05019': ('Jesús Manuel Sánchez Cabrera', 'Por Ávila', 'LOCAL'), '49275': ('Francisco Guarido', 'IU', 'IU')}   # sin tabla de alcaldes en su pieza
ALC23 = {c: (alcalde_2023(c) or ALC_EXTRA[c]) for c in CAPS}
FAM23 = {c: fam_cap(GANA[c]['2023']) for c in CAPS}
FAM_IGUAL = {('IZQ', 'IU'), ('IU', 'IZQ'), ('LOCAL', 'LOCAL')}


def mismo(fa, fb):
    return fa == fb or (fa, fb) in FAM_IGUAL


NO_MAS_VOTADA = [c for c in CAPS if not mismo(FAM23[c], 'IU' if ALC23[c][2] == 'IU' else ALC23[c][2])]
assert len(NO_MAS_VOTADA) == 12, NO_MAS_VOTADA

# ================================================================================ 1. Cómo se elige al alcalde
CE = M[M.absoluta.notna()].copy()
CE['abs'] = CE.absoluta.astype(str) == 'True'
N_CE, N_ABS = len(CE), int(CE['abs'].sum())
SIN = CE[~CE['abs']]
N_SIN = len(SIN)
POB_SIN = SIN.pob22.sum() / CE.pob22.sum() * 100
assert (CE.c22 % 2 == 1).all()   # siempre impar: no hay empates a mitades
TRS = [(250, 1000, 'De 251 a 1.000'), (1000, 5000, 'De 1.001 a 5.000'), (5000, 20000, 'De 5.001 a 20.000'),
       (20000, 100000, 'De 20.001 a 100.000'), (100000, 10 ** 8, 'Más de 100.000')]
TS = []
for lo, hi, et in TRS:
    g = CE[(CE.pob22 > lo) & (CE.pob22 <= hi)]
    TS.append((et, len(g), int((~g['abs']).sum()), 100 * (~g['abs']).mean()))
FAM_SIN = SIN.gana_fam.value_counts()
G100 = CE[CE.pob22 > 100000]
N_G100, N_G100_SIN = len(G100), int((~G100['abs']).sum())
CIF['alcalde'] = dict(N_CE=N_CE, N_ABS=N_ABS, N_SIN=N_SIN, POB_SIN=POB_SIN, N_G100=N_G100, N_G100_SIN=N_G100_SIN,
                      **{f'FAM_SIN_{k}': int(v) for k, v in FAM_SIN.items()}, **{f'TS_{i}': v[3] for i, v in enumerate(TS)})

POP1 = {c: [f'{int(r.c22)} concejales; mayoría absoluta: {int(r.c22) // 2 + 1}. Ninguna lista la tuvo', filas_listas(c)] for c, r in SIN.iterrows()}
D1 = {'M23': {'s': {'colores': {c: COLF.get(f, 'var(--otros)') for c, f in SIN.gana_fam.items()}, 'pop': POP1,
                    'etiqueta': 'Municipios donde ninguna lista tuvo mayoría absoluta en las municipales de 2023, con el color de la más votada'}}}
g1m = figura(f'Los {n(N_SIN)} ayuntamientos donde decidió el pleno',
             'Municipios de listas cerradas donde ninguna lista sacó la mayoría absoluta en mayo de 2023, con el color de la más votada. Pasa el dedo o el ratón para ver el reparto',
             mapa23m.caja('s'), 'Fuente: Ministerio del Interior, municipales de 2023 por mesa, con todas las candidaturas. Concejales: Ley Electoral, art. 179. Cálculo propio.',
             leyenda=[(NOMF[f], COLF[f]) for f in ('PP', 'PSOE', 'JUNTS', 'IZQ', 'ERC', 'PNV', 'BILDU', 'OTRO')])
g1b = figura('Cuanto más grande, más pactos', 'Porcentaje de los ayuntamientos de listas cerradas donde ninguna lista tuvo mayoría absoluta en 2023, por habitantes',
             barras([(et + ' hab.', pc, '#8a5a9e', p1(pc) + ' %') for et, k, s, pc in TS], 100, 'Ayuntamientos sin mayoría absoluta por tamaño', W=640, ml=180),
             'Fuente: Ministerio del Interior (municipales de 2023) e INE (padrón a 1-1-2022). Cálculo propio.',
             tabla=(['Habitantes', 'Ayuntamientos', 'Sin mayoría absoluta', '%'], [[et, n(k), n(s), p1(pc) + ' %'] for et, k, s, pc in TS]))


def rejilla_alcaldes():
    filas = sorted(CAPS, key=lambda c: (mismo(FAM23[c], ALC23[c][2]), CAPS[c]))
    W, ml, h = 640, 190, 18
    out = [f'<svg class="rej" viewBox="0 0 {W} {len(filas) * h + 30}" role="img" aria-label="Lista más votada y alcalde elegido en 2023 en las 52 capitales">',
           f'<text x="{ml + 60}" y="12" text-anchor="middle" class="lab">Más votada</text><text x="{ml + 200}" y="12" text-anchor="middle" class="lab">Alcalde en junio de 2023</text>']
    for i, c in enumerate(filas):
        y = 20 + i * h
        f1, (anm, apar, af) = FAM23[c], ALC23[c]
        n1 = nom_cap(GANA[c]['2023'], '2023')
        dif = not mismo(f1, af)
        out.append(f'<text x="{ml - 8}" y="{y + 12}" text-anchor="end"{" font-weight=\"700\"" if dif else ""}>{esc(CAPS[c])}</text>')
        out.append(f'<rect x="{ml}" y="{y + 2}" width="120" height="{h - 4}" rx="2" fill="{COLF.get(f1, "var(--otros)")}"><title>{esc(CAPS[c])}. Lista más votada en 2023: {esc(n1)}</title></rect>')
        out.append(f'<rect x="{ml + 140}" y="{y + 2}" width="120" height="{h - 4}" rx="2" fill="{COLF.get(af, "var(--otros)")}"><title>{esc(CAPS[c])}. Alcalde elegido en 2023: {esc(anm)} ({esc(apar)})</title></rect>')
        if dif:
            out.append(f'<text x="{ml + 272}" y="{y + 12}" class="lab">{esc(apar)}</text>')
    out.append('</svg>')
    return ''.join(out)


g1c = figura('Doce capitales, otro alcalde', 'Color de la lista más votada en mayo de 2023 y del alcalde que eligió el pleno en junio, en las 50 capitales de provincia, Ceuta y Melilla. En negrita, las doce en las que no coinciden',
             rejilla_alcaldes(), 'Fuente: Ministerio del Interior (municipales de 2023). Alcaldes: las piezas de cada ciudad, con Wikipedia y la web de cada ayuntamiento. Toca una barra para ver el nombre.',
             tabla=(['Capital', 'Lista más votada en 2023', 'Alcalde elegido en 2023'], [[CAPS[c], nom_cap(GANA[c]['2023'], '2023'), f'{ALC23[c][0]} ({ALC23[c][1]})'] for c in sorted(NO_MAS_VOTADA, key=lambda c: CAPS[c])]))
NMV = sorted(NO_MAS_VOTADA, key=lambda c: -M.at[c, 'pob22'])
lk_cap = lambda c, t=None: L(SLUG_CAP[c], t or CAPS[c])
ANTIG = {c: TX_CIUDADES[c].get('alcaldes') for c in ('31201', '23050', '27028')}
C1 = f'''
<p data-tipo="contexto">La noche del 23 de mayo de 2027 se sabrá cuántos concejales saca cada lista. Quién será alcalde se sabrá veinte días después. La <a href="{LOREG}">Ley Electoral</a> lo dice así: «Las Corporaciones municipales se constituyen en sesión pública el vigésimo día posterior a la celebración de las elecciones» (art. 195). En 2027 ese día cae en sábado, el 12 de junio, salvo en los municipios donde alguien recurra la proclamación de los concejales: allí la constitución se va al cuadragésimo día.</p>
<p data-tipo="contexto">La sesión empieza con una Mesa de Edad, formada por el concejal electo de más edad y el más joven, que comprueba las credenciales de los electos. Acto seguido se vota al alcalde, y la regla cabe en tres líneas del artículo 196: pueden ser candidatos «todos los Concejales que encabecen sus correspondientes listas»; si uno obtiene «la mayoría absoluta de los votos de los Concejales», es alcalde; y si ninguno la obtiene, «es proclamado Alcalde el Concejal que encabece la lista que haya obtenido mayor número de votos populares». Si dos listas empatan a votos, se sortea.</p>
<p data-tipo="contexto">Esa última frase decide muchas alcaldías. No hace falta una mayoría para gobernar contra la lista más votada: hace falta reunirla. Si las demás listas no se ponen de acuerdo en un nombre, el cabeza de la más votada es alcalde aunque tenga muchos menos concejales que la suma del resto.</p>
<h2>Uno de cada cuatro ayuntamientos lo decidió el pleno</h2>
<p data-tipo="dato">En las municipales de mayo de 2023 hubo {n(N_CE)} ayuntamientos con listas cerradas, los de más de 250 habitantes. En {n(N_ABS)} una lista tuvo la mayoría absoluta y la alcaldía quedó resuelta la misma noche electoral. En los otros {n(N_SIN)} no la tuvo nadie, y en ellos vive el {p1(POB_SIN)} % de la población de esos municipios: la alcaldía se decidió en el pleno, con pactos o sin ellos.</p>
<p data-tipo="dato">El tamaño cuenta. Entre los municipios de 251 a 1.000 habitantes, solo el {p1(TS[0][3])} % se quedó sin mayoría absoluta; en los de más de 100.000, el {p1(TS[-1][3])} %: {N_G100_SIN} de {N_G100}. En los ayuntamientos sin mayoría, la lista más votada fue del PP en {n(FAM_SIN['PP'])} y del PSOE en {n(FAM_SIN['PSOE'])}; en {n(FAM_SIN['OTRO'])} fue una lista local o de otro partido sin color propio en el mapa.</p>
{g1b}
<p data-tipo="contexto">Los empates de concejales a la mitad no existen: la escala de la ley da siempre un número impar de concejales (3, 5, 7… hasta 25, y en las ciudades de más de 100.000 habitantes se añade uno cuando sale par). Así que siempre hay una mayoría absoluta posible, aunque haga falta sumar a tres o cuatro listas.</p>
{g1m}
<h2>Doce capitales con otro alcalde</h2>
<p data-tipo="dato">En las 50 capitales de provincia, Ceuta y Melilla, el pleno de junio de 2023 eligió a un alcalde que no era de la lista más votada en doce. Las más pobladas son {lk_cap('08019')}, donde la más votada fue la de Junts y el alcalde es del PSC; {lk_cap('47186')}, donde ganó el PSOE y gobierna el PP; y {lk_cap('01059')}, donde la más votada fue EH Bildu y el alcalde es del PSE-EE.</p>
<p data-tipo="dato">El PSOE fue la lista más votada en siete de esas doce y se quedó sin la alcaldía: {lk_cap('47186')}, {lk_cap('09059')}, {lk_cap('45168')}, {lk_cap('19130')} y {lk_cap('23050')}, donde gobierna el PP; {lk_cap('38038')}, donde el alcalde es de Coalición Canaria, y {lk_cap('17079')}, donde la lista más votada fue la del PSC y el alcalde es Lluc Salellas, de Guanyem Girona. En tres capitales gallegas pasó al revés: el PP fue la lista más votada y se quedó en la oposición. En {lk_cap('15030')} siguió Inés Rey, del PSdeG; en {lk_cap('27028')}, Lara Méndez, también socialista, y en {lk_cap('36038')}, Miguel Anxo Fernández Lores, del BNG.</p>
{g1c}
<h2>Lo que pasa después: la moción de censura</h2>
<p data-tipo="contexto">El alcalde elegido el 12 de junio no tiene asegurados los cuatro años. El artículo 197 permite destituirlo con una moción de censura, que tiene que proponer «al menos, la mayoría absoluta del número legal de miembros de la Corporación» e incluir un candidato a la alcaldía. Se vota en un pleno que queda convocado «para las doce horas del décimo día hábil siguiente» al de su registro. La ley pedía una mayoría todavía mayor si algún firmante venía del grupo del alcalde censurado, pero el Tribunal Constitucional anuló ese párrafo en su <a href="{TC_134}">sentencia 134/2025</a>.</p>
<p data-tipo="dato">Tres capitales cambiaron así de alcalde en este mandato, según las piezas de cada ciudad: {lk_cap('31201')}, donde Cristina Ibarrola, de UPN, la lista más votada, fue sustituida en diciembre de 2023 por Joseba Asiron, de EH Bildu; {lk_cap('23050')}, donde Julio Millán, del PSOE, volvió a la alcaldía en enero de 2025; y {lk_cap('27028')}, donde Elena Candia, del PP, logró en 2026 la alcaldía que su lista, la más votada, no consiguió en el pleno de 2023.</p>
<h2>En los pueblos se vota a personas</h2>
<p data-tipo="contexto">En los municipios de 100 a 250 habitantes la regla cambia, porque allí no se vota a listas cerradas sino a candidatos. Según el mismo artículo 196, «pueden ser candidatos a Alcalde todos los Concejales»; si ninguno saca la mayoría absoluta, es alcalde el concejal «que hubiere obtenido más votos populares». Y en los de concejo abierto ni siquiera hay concejales: «los electores eligen directamente al Alcalde por sistema mayoritario» (art. 179). Las listas abiertas de 2023, en {L('listas-abiertas-pueblos-23m', 'esta pieza')}.</p>
<p data-tipo="contexto">El 23-M habrá además autonómicas en diez comunidades y en Ceuta y Melilla, donde el presidente lo elige el parlamento con sus propias reglas: en {L('comunidades-desde-cuando-gobierna-23m', 'esta pieza')} contamos quién gobierna cada una y desde cuándo, y en {L('capitales-mismo-partido-municipales-1979-23m', 'esta otra')}, quién ha ganado cada capital desde 1979.</p>
'''
Q1 = [('¿Cuándo se elige a los alcaldes después del 23-M?', 'El sábado 12 de junio de 2027, veinte días después de las elecciones, en el pleno en que se constituye cada ayuntamiento (Ley Electoral, art. 195). Si hay recurso contra la proclamación de los concejales, a los cuarenta días.'),
      ('¿Qué pasa si ninguna lista tiene mayoría absoluta?', 'Los cabezas de lista se votan en el pleno. Si ninguno saca la mayoría absoluta de los concejales, es alcalde el cabeza de la lista más votada (art. 196). Si empatan a votos, se sortea.'),
      ('¿Cuántos ayuntamientos se quedaron sin mayoría absoluta en 2023?', f'{n(N_SIN)} de los {n(N_CE)} de más de 250 habitantes, los que votan con listas cerradas, según los datos oficiales de Interior. En los más pequeños se vota a candidatos y el alcalde se elige con otra regla.')]
alta('despues-municipales-23m-constitucion-alcalde', 'Cómo se elige al alcalde',
     'Del 23-M al 12 de junio: cómo se elige al alcalde si nadie tiene mayoría',
     f'En 2023, ninguna lista tuvo la mayoría absoluta en {n(N_SIN)} de los {n(N_CE)} ayuntamientos de más de 250 habitantes, y el alcalde lo decidió el pleno. En doce capitales, el elegido no era de la lista más votada.',
     C1, Q1, 'Ley Orgánica 5/1985, del Régimen Electoral General, arts. 179, 195, 196 y 197, texto consolidado del BOE. Ministerio del Interior, municipales de 2023. Script: actualidad/src/resumenes/contexto_23m.py.',
     [F_LOREG, [TC_134, 'BOE, sentencia del Tribunal Constitucional 134/2025, de 10 de junio'], F_INT],
     'La regla de elección del alcalde y el resultado de 2023: ayuntamientos con y sin mayoría absoluta, y lista más votada frente a alcalde en las 52 capitales.',
     'Mayoría absoluta: la de concejales de una lista en el reparto oficial. Los alcaldes de las capitales salen de las piezas de cada ciudad (Wikipedia y webs municipales); no hay un registro oficial de alcaldes al día para todos los municipios.',
     'Concejales y listas de cada municipio: fichero oficial de Interior de 2023 (municipales_23m_datos.py). Lista más votada en cada capital: la de más votos; alcalde de 2023: el elegido en la constitución de junio.',
     scripts=js(D1))

# ================================================================================ 2. Capitales desde 1979
SEQ = {c: [GANA[c].get(y) for y in ANIOS] for c in CAPS}
DIST = {c: len({fam_cap(s) for s in v if s}) for c, v in SEQ.items()}
CAMB = {c: sum(1 for a, b in zip([s for s in v if s], [s for s in v if s][1:]) if fam_cap(a) != fam_cap(b)) for c, v in SEQ.items()}
UNICO = [c for c in CAPS if DIST[c] == 1]
assert UNICO == ['48020']


def racha(c):
    """Elecciones seguidas que ha ganado la última lista ganadora, hasta 2023, y desde qué año."""
    v = [(y, fam_cap(GANA[c][y])) for y in ANIOS if GANA[c].get(y)]
    k = 1
    while k < len(v) and v[-k - 1][1] == v[-1][1]:
        k += 1
    return k, v[-k][0], v[-1][1]


RACHA = {c: racha(c) for c in CAPS}
TOP_R = sorted((c for c in CAPS if c != '48020'), key=lambda c: (-RACHA[c][0], CAPS[c]))
CUENTA = {y: pd.Series([fam_cap(GANA[c][y]) for c in CAPS if GANA[c].get(y)]).value_counts().to_dict() for y in ANIOS}
PP_MAX = max(ANIOS, key=lambda y: CUENTA[y].get('PP', 0))
PS_MAX = max(ANIOS, key=lambda y: CUENTA[y].get('PSOE', 0))
MAS_CAMBIOS = sorted(CAPS, key=lambda c: (-CAMB[c], CAPS[c]))
BIL = HIST['48020']
BIL_MIN = min(BIL, key=lambda y: BIL[y]['l1_pct'])
BIL_MAX = max(BIL, key=lambda y: BIL[y]['l1_pct'])
CIF['capitales'] = dict(CAMB_CUENCA=CAMB['16078'], RACHA_SAL=RACHA['37274'][0], BIL_MIN=BIL[BIL_MIN]['l1_pct'], BIL_MAX=BIL[BIL_MAX]['l1_pct'],
                        PP_2023=CUENTA['2023'].get('PP', 0), PSOE_2023=CUENTA['2023'].get('PSOE', 0), PP_MAX=CUENTA[PP_MAX]['PP'], PS_MAX=CUENTA[PS_MAX]['PSOE'],
                        UCD_1979=CUENTA['1979'].get('UCD', 0), PSOE_1983=CUENTA['1983'].get('PSOE', 0))


def rejilla_capitales():
    filas = sorted(CAPS, key=lambda c: (DIST[c], CAMB[c], CAPS[c]))
    W, ml, cw, h = 640, 170, 38, 15
    out = [f'<svg class="rej" viewBox="0 0 {W} {len(filas) * h + 24}" role="img" aria-label="Lista más votada en cada capital en las doce municipales desde 1979">']
    for j, y in enumerate(ANIOS):
        out.append(f'<text x="{ml + j * cw + cw / 2 - 1}" y="11" text-anchor="middle" class="lab">{"’" + y[2:] if j else y}</text>')
    for i, c in enumerate(filas):
        yy = 16 + i * h
        out.append(f'<text x="{ml - 8}" y="{yy + 11}" text-anchor="end">{esc(CAPS[c])}</text>')
        for j, y in enumerate(ANIOS):
            s = GANA[c].get(y)
            if not s:
                out.append(f'<rect x="{ml + j * cw}" y="{yy + 1}" width="{cw - 3}" height="{h - 3}" fill="none" stroke="var(--rule)"><title>{esc(CAPS[c])}, {y}: sin dato en Interior</title></rect>')
                continue
            pct = HIST[c].get(y, {}).get('l1_pct')
            t = f'{CAPS[c]}, {y}: {nom_cap(s, y)}' + (f', {p1(pct)} %' if pct else '')
            out.append(f'<rect x="{ml + j * cw}" y="{yy + 1}" width="{cw - 3}" height="{h - 3}" rx="2" fill="{COLF.get(fam_cap(s), "var(--otros)")}"><title>{esc(t)}</title></rect>')
    out.append('</svg>')
    return ''.join(out)


g2a = figura('Doce elecciones, 52 capitales', 'Lista más votada en cada capital de provincia, Ceuta y Melilla en las municipales de 1979 a 2023. Arriba, las que menos han cambiado. Toca una casilla para ver el partido y su porcentaje',
             rejilla_capitales(), 'Fuente: Ministerio del Interior (municipales de 1979 a 2023; de 2011 a 2023, por mesa) e INE. AP en 1983 y 1987, con el color del PP; CiU y Junts, juntos. En Oviedo, Interior no tiene los datos de 1983. Cálculo propio.',
             leyenda=[('PP (AP)', COLF['PP']), ('PSOE', COLF['PSOE']), ('UCD', COLF['UCD']), ('PNV', COLF['PNV']), ('IU', COLF['IU']), ('Confluencias de izquierda', COLF['IZQ']),
                      ('CiU / Junts', COLF['JUNTS']), ('Coalición Canaria (antes ATI-AIC)', COLF['CC']), ('Listas locales', COLF['LOCAL'])])
PART_SERIE = ['PP', 'PSOE', 'UCD', 'IZQ']
g2b = figura('El vuelco de 1995', 'Capitales donde cada partido fue la lista más votada en cada municipal',
             barras(sum([[(f'{y} · PP', CUENTA[y].get('PP', 0), COLF['PP'], str(CUENTA[y].get('PP', 0))), (f'{y} · PSOE', CUENTA[y].get('PSOE', 0), COLF['PSOE'], str(CUENTA[y].get('PSOE', 0)))]
                         for y in ANIOS], []), 40, 'Capitales ganadas por PP y PSOE', W=640, ml=110, alto=20),
             'Fuente: Ministerio del Interior. AP en 1983 y 1987, con el PP; el PSC, con el PSOE. En 1983 suman 51 porque Interior no tiene los datos de Oviedo. Cálculo propio.',
             tabla=(['Año', 'PP (AP)', 'PSOE', 'UCD', 'Otras'], [[y, str(CUENTA[y].get('PP', 0)), str(CUENTA[y].get('PSOE', 0)), str(CUENTA[y].get('UCD', 0)),
                                                                 str(sum(v for k, v in CUENTA[y].items() if k not in ('PP', 'PSOE', 'UCD')))] for y in ANIOS]))
PROV_CAP = {c[:2]: c for c in CAPS}


def mas_ganada(c):
    v = pd.Series([fam_cap(s) for s in SEQ[c] if s]).value_counts()
    return v.index[0], int(v.iloc[0])


g2c = figura('Quién ha ganado más veces cada capital', 'Partido que ha sido la lista más votada más veces en la capital de cada provincia desde 1979; más oscuro, más veces. Toca una provincia para ver la serie',
             mapa_provincias({k: COLF.get(mas_ganada(c)[0], 'var(--otros)') for k, c in PROV_CAP.items()},
                             {k: f'{CAPS[c]}: ' + ' · '.join(f"{y} {nom_cap(GANA[c][y], y)}" for y in ANIOS if GANA[c].get(y)) for k, c in PROV_CAP.items()},
                             'Partido más veces ganador en cada capital', opacidad={k: .35 + .65 * (mas_ganada(c)[1] / 12) for k, c in PROV_CAP.items()}),
             'Fuente: Ministerio del Interior. Cálculo propio.', leyenda=[('PP (AP)', COLF['PP']), ('PSOE', COLF['PSOE']), ('PNV', COLF['PNV']), ('IU', COLF['IU']), ('CiU / Junts', COLF['JUNTS']), ('Coalición Canaria', COLF['CC']), ('UPN', COLF['UPN'])])
r_s, r_m = RACHA['37274'], RACHA['30030']
C2 = f'''
<p data-tipo="dato">En 1979, en las primeras municipales de la democracia, el PNV fue la lista más votada en {lk_cap('48020')} con el {p1(BIL['1979']['l1_pct'])} % de los votos. Desde entonces se han celebrado once municipales más y el resultado ha sido siempre el mismo. Es la única de las 50 capitales de provincia, más Ceuta y Melilla, que ha votado lo mismo en las doce. Su peor resultado fue el de {BIL_MIN}, con el {p1(BIL[BIL_MIN]['l1_pct'])} %, y el mejor, el de {BIL_MAX}, con el {p1(BIL[BIL_MAX]['l1_pct'])} %. Todos los alcaldes de Bilbao desde 1979 han sido del PNV, según la lista de {lk_cap('48020', 'nuestra pieza de Bilbao')}.</p>
<p data-tipo="dato">Ninguna otra capital se le acerca. Las que más tiempo llevan con el mismo ganador son {lk_cap('31201')} y {lk_cap('37274')}: UPN (en 2019, dentro de Navarra Suma) y el PP han sido la lista más votada en {r_s[0]} municipales seguidas, desde {r_s[1]}. Les siguen {lk_cap('30030')} y {lk_cap('33044')}, con {r_m[0]} victorias seguidas del PP desde {r_m[1]}.</p>
{g2a}
<h2>De la UCD al PSOE, y del PSOE al PP</h2>
<p data-tipo="dato">El mapa de las capitales ha cambiado de color dos veces. En 1979, la UCD fue la lista más votada en {CUENTA['1979'].get('UCD', 0)} de las 52. Cuatro años después, con Felipe González ya en el Gobierno, el PSOE ganó en {CUENTA['1983'].get('PSOE', 0)}. Su máximo fue ese año. El del PP llegó en {PP_MAX}, con {CUENTA[PP_MAX]['PP']} capitales, y en 2023 fue la lista más votada en {CUENTA['2023'].get('PP', 0)}, frente a {CUENTA['2023'].get('PSOE', 0)} del PSOE.</p>
{g2b}
<p data-tipo="patron">El vuelco de 1995 fue el más grande: el PP pasó a ser la lista más votada en ciudades que el PSOE había ganado desde 1983, como {lk_cap('29067')}, {lk_cap('03014')} o {lk_cap('04013')}. En las tres sigue siéndolo: no han cambiado de ganador desde entonces.</p>
<h2>Las que cambian siempre</h2>
<p data-tipo="dato">En el otro extremo está {lk_cap(MAS_CAMBIOS[0])}, que ha cambiado de ganador {CAMB[MAS_CAMBIOS[0]]} veces en once relevos posibles. {lk_cap(MAS_CAMBIOS[1])} y {lk_cap(MAS_CAMBIOS[2])} lo han hecho {CAMB[MAS_CAMBIOS[1]]} veces. En {lk_cap('20069')}, {lk_cap('01059')} y {lk_cap('51001')} han ganado cinco listas distintas, el récord de las 52: en San Sebastián y en Vitoria, PNV, Eusko Alkartasuna, PP, PSE-EE y EH Bildu; en Ceuta, la Agrupación Electoral Ceutí, el PSOE, Progreso y Futuro de Ceuta, el PP y el GIL.</p>
<p data-tipo="dato">Otras capitales las han ganado partidos que ya no existen o que solo se presentan allí: Por Ávila en {lk_cap('05019')} (2019 y 2023), Democracia Ourensana en {lk_cap('32054')} (2023), el GIL en {lk_cap('51001')} y {lk_cap('52001')} (1999) o Solución Independiente en {lk_cap('09059')} (1987).</p>
{g2c}
<p data-tipo="contexto">Ganar no es gobernar. La lista más votada solo tiene asegurada la alcaldía si saca la mayoría absoluta o si las demás no se ponen de acuerdo: en 2023, en doce capitales el alcalde no salió de la lista más votada, como contamos en {L('despues-municipales-23m-constitucion-alcalde', 'la pieza sobre cómo se elige al alcalde')}. Cada capital tiene su propia pieza, con todos sus alcaldes desde 1979 y el resultado de 2023 por barrios: la de {lk_cap('28079')}, la de {lk_cap('08019')} o la de {lk_cap('48020')}, por ejemplo.</p>
'''
Q2 = [('¿Qué capital ha votado siempre al mismo partido en las municipales?', f'Bilbao: el PNV ha sido la lista más votada en las doce municipales desde 1979. Es la única de las 52 capitales.'),
      ('¿Cuántas capitales ganó el PP en las municipales de 2023?', f'Fue la lista más votada en {CUENTA["2023"].get("PP", 0)} de las 52 capitales, y el PSOE, en {CUENTA["2023"].get("PSOE", 0)}.')]
alta('capitales-mismo-partido-municipales-1979-23m', 'Las capitales desde 1979',
     'Bilbao, la única capital que ha votado lo mismo en las doce municipales',
     f'El PNV ha sido la lista más votada en todas desde 1979. Pamplona y Salamanca llevan {r_s[0]} seguidas con el mismo ganador; Cuenca ha cambiado {CAMB["16078"]} veces.',
     C2, Q2, 'Fuente: Ministerio del Interior (municipales de 1979 a 2023). Las series de cada ciudad, en las piezas de las municipales del 23-M. Script: actualidad/src/resumenes/contexto_23m.py.',
     [F_INT, [f'{A}bilbao-municipales-23m/', 'Mapa Electoral, piezas de las municipales de cada ciudad (alcaldes y resultados desde 1979)']],
     'La lista más votada en cada una de las 52 capitales en las doce municipales de 1979 a 2023.',
     'Lista más votada no es alcaldía. En 1983 y 1987, AP cuenta como PP; CiU y Junts, juntos; el PSC, con el PSOE. En Oviedo falta 1983 en los ficheros de Interior.',
     'Ganador de cada municipal: el de las piezas de cada ciudad (ciudades_23m_datos.py), de los ficheros de Interior por municipio (1979-2007) y por mesa (2011-2023).')

# ================================================================================ 3. Desde cuándo gobierna cada partido en las 12 comunidades
PIEZAS_CCAA = [('comunidad-de-madrid', 'Comunidad de Madrid', 'madrid', ['28']), ('asturias', 'Asturias', 'asturias', ['33']),
               ('cantabria', 'Cantabria', 'cantabria', ['39']), ('castilla-la-mancha', 'Castilla-La Mancha', 'castilla_la_mancha', ['02', '13', '16', '19', '45']),
               ('la-rioja', 'La Rioja', 'la_rioja', ['26']), ('region-de-murcia', 'Región de Murcia', 'murcia', ['30']),
               ('comunitat-valenciana', 'Comunitat Valenciana', 'comunidad_valenciana', ['03', '12', '46']), ('illes-balears', 'Illes Balears', 'baleares', ['07']),
               ('canarias', 'Canarias', 'canarias', ['35', '38']), ('navarra', 'Navarra', 'navarra', ['31']), ('ceuta', 'Ceuta', 'ceuta', ['51']), ('melilla', 'Melilla', 'melilla', ['52'])]
HIST_PIEZA = {'madrid': 'madrid', 'asturias': 'asturias', 'cantabria': 'cantabria', 'castilla_la_mancha': 'castilla-la-mancha', 'la_rioja': 'la-rioja',
              'murcia': 'murcia', 'comunidad_valenciana': 'comunidad-valenciana', 'baleares': 'baleares', 'canarias': 'canarias', 'navarra': 'navarra',
              'ceuta': 'ceuta', 'melilla': 'melilla'}


def presidentes(fichero):
    t = (SRC / 'comunidades' / 'piezas' / f'{fichero}.py').read_text(encoding='utf-8')
    i = t.find('presidentes([') + len('presidentes(')
    d = 0
    for k in range(i, len(t)):
        d += t[k] == '['
        d -= t[k] == ']'
        if d == 0:
            break
    return ast.literal_eval(t[i:k + 1])


def fam_pres(p):
    p = p.upper()
    for k, f in (('PSN', 'PSOE'), ('PSOE', 'PSOE'), ('UPN', 'UPN'), ('GEROA', 'GB'), ('PRC', 'PRC'), ('FORO', 'FORO'), ('UCD', 'UCD'), ('CDS', 'CDS'),
                 ('AIC', 'CC'), ('CC', 'CC'), ('CPM', 'CPM'), ('PFC', 'PFC'), ('GIL', 'GIL'), ('UPCA', 'IND'), ('INDEPENDIENTE', 'IND'), ('CS', 'CS'),
                 ('UPM', 'PP'), ('AP', 'PP'), ('PP', 'PP')):
        if k in p:
            return f
    return 'IND'


NOM_FAM = {'PSOE': 'PSOE', 'PP': 'PP (AP)', 'UPN': 'UPN', 'GB': 'Geroa Bai', 'PRC': 'PRC', 'FORO': 'Foro', 'UCD': 'UCD', 'CDS': 'CDS', 'CC': 'Coalición Canaria',
           'CPM': 'Coalición por Melilla', 'PFC': 'PFC', 'GIL': 'GIL', 'IND': 'Independientes', 'CS': 'Ciudadanos'}
PRES = {k: presidentes(f) for k, _, f, _ in PIEZAS_CCAA}
FIN = 2027.4   # mayo de 2027
TRAMOS3 = {}
for k, lst in PRES.items():
    TRAMOS3[k] = [(int(a), FIN if b == 'hoy' else int(b), nm, part, fam_pres(part)) for a, b, nm, part in lst]
ANIOS_P = {k: {} for k in PRES}
for k, tr in TRAMOS3.items():
    for a, b, nm, part, f in tr:
        ANIOS_P[k][f] = ANIOS_P[k].get(f, 0) + (b - a)
HOY = {k: tr[-1] for k, tr in TRAMOS3.items()}


def desde(k):
    """Año desde el que gobierna sin interrupción el partido actual."""
    tr = TRAMOS3[k]
    f = tr[-1][4]
    i = len(tr) - 1
    while i > 0 and tr[i - 1][4] == f:
        i -= 1
    return tr[i][0], f


DESDE = {k: desde(k) for k in PRES}
NOMBRE3 = {k: nm for k, nm, _, _ in PIEZAS_CCAA}
ORDEN3 = sorted(PRES, key=lambda k: DESDE[k][0])
AN = lambda k: 2027 - DESDE[k][0]
assert DESDE['comunidad-de-madrid'] == (1995, 'PP') and DESDE['region-de-murcia'] == (1995, 'PP')
N_PRES = {k: len(tr) for k, tr in TRAMOS3.items()}
PSOE_CLM = ANIOS_P['castilla-la-mancha']['PSOE']
CIF['comunidades'] = dict(PSOE_CLM=PSOE_CLM, **{f'AN_{k}': AN(k) for k in PRES}, **{f'NPRES_{k}': v for k, v in N_PRES.items()})


def linea_tiempo():
    W, ml, h, x0, x1 = 640, 150, 26, 1979, 2027.4
    X = lambda a: ml + (a - x0) / (x1 - x0) * (W - ml - 8)
    filas = ORDEN3
    out = [f'<svg class="rej" viewBox="0 0 {W} {len(filas) * h + 30}" role="img" aria-label="Partido del presidente de cada comunidad desde su primer gobierno">']
    for a in range(1980, 2030, 5):
        out.append(f'<line x1="{X(a):.1f}" x2="{X(a):.1f}" y1="14" y2="{len(filas) * h + 18}" stroke="var(--grid)"/><text x="{X(a):.1f}" y="10" text-anchor="middle" class="lab">{a}</text>')
    for i, k in enumerate(filas):
        y = 18 + i * h
        out.append(f'<text x="{ml - 8}" y="{y + 16}" text-anchor="end">{esc(NOMBRE3[k])}</text>')
        for a, b, nm, part, f in TRAMOS3[k]:
            hasta = 'hoy' if b == FIN else str(b)
            out.append(f'<rect x="{X(a):.1f}" y="{y + 3}" width="{max(1.5, X(b) - X(a) - .8):.1f}" height="{h - 8}" rx="2" fill="{COLF.get(f, "var(--otros)")}">'
                       f'<title>{esc(NOMBRE3[k])}: {esc(nm)} ({esc(part)}), {a}-{hasta}</title></rect>')
    out.append('</svg>')
    return ''.join(out)


g3a = figura('Cuarenta años de presidentes', 'Partido del presidente de cada comunidad y ciudad autónoma que vota el 23-M, desde su primer gobierno. Arriba, las que llevan más tiempo con el mismo partido. Toca una barra para ver el presidente',
             linea_tiempo(), f'Fuente: las piezas de historia electoral de cada comunidad en Mapa Electoral, con <a href="{HIST_EL}">Historia Electoral</a>, Wikipedia y los parlamentos. Años de toma de posesión. Hasta mayo de 2027.',
             leyenda=[('PSOE', COLF['PSOE']), ('PP (AP)', COLF['PP']), ('Coalición Canaria', COLF['CC']), ('PRC', COLF['PRC']), ('UPN', COLF['UPN']), ('Geroa Bai', COLF['GB']),
                      ('UCD', COLF['UCD']), ('CDS', COLF['CDS']), ('Otros', COLF['IND'])],
             tabla=(['Comunidad', 'Gobierna', 'Desde', 'Años seguidos en 2027', 'Presidentes desde el primero'],
                    [[NOMBRE3[k], NOM_FAM[DESDE[k][1]], str(DESDE[k][0]), str(AN(k)), str(N_PRES[k])] for k in ORDEN3]))
PROV3 = {p: k for k, _, _, ps in PIEZAS_CCAA for p in ps}
g3b = figura('Quién gobierna hoy', 'Partido del presidente de cada comunidad que vota el 23-M; más oscuro, más años seguidos. Toca una provincia para ver quién preside y desde cuándo',
             mapa_provincias({p: COLF.get(HOY[k][4], 'var(--otros)') for p, k in PROV3.items()},
                             {p: f'{NOMBRE3[k]}: {HOY[k][2]} ({HOY[k][3]}). Su partido gobierna desde {DESDE[k][0]}' for p, k in PROV3.items()},
                             'Partido que gobierna cada comunidad del 23-M', opacidad={p: .35 + .65 * min(AN(k), 32) / 32 for p, k in PROV3.items()}),
             'Fuente: piezas de historia electoral de cada comunidad y páginas de las elecciones de 2027 en Mapa Electoral. En gris, las comunidades que no votan el 23-M.',
             leyenda=[('PP', COLF['PP']), ('PSOE', COLF['PSOE']), ('Coalición Canaria', COLF['CC'])])
lkh = lambda k, t: L(f'{HIST_PIEZA[[f for kk, _, f, _ in PIEZAS_CCAA if kk == k][0]]}-historia-electoral', t)
lk27 = lambda k, t: f'<a href="{EL27}{k}/">{t}</a>'
C3 = f'''
<p data-tipo="dato">El 23 de mayo de 2027 votan sus parlamentos diez comunidades autónomas y las asambleas de Ceuta y Melilla. En tres de ellas gobierna el mismo partido desde hace más de veinte años. Los dos casos más largos son {lkh('comunidad-de-madrid', 'Madrid')} y la {lkh('region-de-murcia', 'Región de Murcia')}: el PP llegó a las dos en 1995 y, si nada cambia, en mayo cumplirá {AN('comunidad-de-madrid')} años seguidos en el gobierno. En Madrid han presidido desde entonces Alberto Ruiz-Gallardón, Esperanza Aguirre, Ignacio González, Cristina Cifuentes, Ángel Garrido e Isabel Díaz Ayuso; en Murcia, Ramón Luis Valcárcel, Alberto Garre, Pedro Antonio Sánchez y Fernando López Miras.</p>
<p data-tipo="dato">Les sigue {lkh('ceuta', 'Ceuta')}, donde Juan Jesús Vivas preside desde 2001: {AN('ceuta')} años en mayo, el mismo presidente todo el tiempo. Y después, {lkh('castilla-la-mancha', 'Castilla-La Mancha')}, donde Emiliano García-Page lleva desde 2015, aunque allí la historia del PSOE es más larga: ha gobernado desde el primer gobierno preautonómico, en 1982, con la única pausa de María Dolores de Cospedal (PP) entre 2011 y 2015.</p>
{g3a}
<h2>Las que cambian</h2>
<p data-tipo="dato">En el otro extremo están las comunidades donde el gobierno cambió en las últimas elecciones. En 2023 el PP recuperó {lkh('illes-balears', 'Baleares')} con Marga Prohens, {lkh('comunitat-valenciana', 'la Comunitat Valenciana')} con Carlos Mazón, {lkh('la-rioja', 'La Rioja')} con Gonzalo Capellán y {lkh('cantabria', 'Cantabria')} con María José Sáenz de Buruaga, y en {lkh('canarias', 'Canarias')} volvió Fernando Clavijo, de Coalición Canaria. En {lkh('melilla', 'Melilla')}, Juan José Imbroda regresó con mayoría absoluta tras cuatro años de Eduardo de Castro, de Ciudadanos. En la Comunitat Valenciana, además, el presidente cambió sin elecciones: Mazón dimitió tras la dana y desde noviembre de 2025 preside Juanfran Pérez Llorca.</p>
<p data-tipo="dato">{lkh('asturias', 'Asturias')} es la comunidad más fiel al PSOE: socialistas han sido siete de sus nueve presidentes, y las dos excepciones duraron poco. Sergio Marqués, del PP, gobernó de 1995 a 1999 y terminó la legislatura fuera de su partido; Francisco Álvarez-Cascos, de Foro, de 2011 a 2012. Adrián Barbón preside desde 2019.</p>
<p data-tipo="dato">{lkh('navarra', 'Navarra')} tiene la historia más enrevesada. UPN gobernó de 1991 a 2015, salvo un año de Javier Otano (PSN-PSOE) entre 1995 y 1996, pero desde entonces presiden Uxue Barkos (Geroa Bai) y María Chivite (PSN-PSOE), con mayorías de varios partidos. Allí ningún partido ha tenido nunca la mayoría absoluta del Parlamento.</p>
{g3b}
<h2>El presidente no lo elige la lista más votada</h2>
<p data-tipo="contexto">En las autonomías no hay una regla como la de los ayuntamientos. El presidente lo elige el parlamento en una investidura, con las mayorías que fija cada estatuto: si el candidato no la logra, se intenta con otro, y si pasan los plazos sin presidente, se repiten las elecciones. Por eso ha habido presidentes de la tercera fuerza, como Miguel Ángel Revilla en Cantabria en 2003, y de la cuarta, como Eduardo de Castro en Melilla en 2019, con un solo diputado de 25.</p>
<p data-tipo="contexto">Cada una de las doce tiene su página de las elecciones de 2027, con los candidatos confirmados, las encuestas y los resultados de 2023: {lk27('comunidad-de-madrid', 'Madrid')}, {lk27('asturias', 'Asturias')}, {lk27('cantabria', 'Cantabria')}, {lk27('castilla-la-mancha', 'Castilla-La Mancha')}, {lk27('la-rioja', 'La Rioja')}, {lk27('region-de-murcia', 'Murcia')}, {lk27('comunitat-valenciana', 'Comunitat Valenciana')}, {lk27('illes-balears', 'Baleares')}, {lk27('canarias', 'Canarias')}, {lk27('navarra', 'Navarra')}, {lk27('ceuta', 'Ceuta')} y {lk27('melilla', 'Melilla')}.</p>
'''
Q3 = [('¿Desde cuándo gobierna el PP en la Comunidad de Madrid?', f'Desde 1995, con Alberto Ruiz-Gallardón. En mayo de 2027 serán {AN("comunidad-de-madrid")} años seguidos. Isabel Díaz Ayuso preside desde 2019.'),
      ('¿Quién gobierna en Navarra?', 'María Chivite (PSN-PSOE), presidenta desde 2019, en coalición con Geroa Bai y Contigo-Zurekin.'),
      ('¿Qué comunidades votan el 23 de mayo de 2027?', 'Asturias, Cantabria, Castilla-La Mancha, La Rioja, Madrid, Murcia, la Comunitat Valenciana, Baleares, Canarias y Navarra, además de Ceuta y Melilla.')]
alta('comunidades-desde-cuando-gobierna-23m', 'Las doce del 23-M',
     'Desde cuándo gobierna cada partido en las 12 comunidades del 23-M',
     f'El PP lleva desde 1995 en Madrid y en Murcia: en mayo serán {AN("comunidad-de-madrid")} años. En seis de las doce, el gobierno cambió de partido en 2023.',
     C3, Q3, 'Presidentes: piezas de historia electoral de cada comunidad en Mapa Electoral (Historia Electoral, Wikipedia y parlamentos). Gobiernos actuales: páginas de las elecciones de 2027. Script: actualidad/src/resumenes/contexto_23m.py.',
     [[HIST_EL, 'Historia Electoral (historiaelectoral.com)'], [f'{A}madrid-historia-electoral/', 'Mapa Electoral, historia electoral de cada comunidad'], [f'{EL27}comunidad-de-madrid/', 'Mapa Electoral, elecciones autonómicas de 2027 (una página por comunidad)']],
     'Partido del presidente de cada una de las doce comunidades y ciudades que votan el 23-M, desde su primer gobierno.',
     'Años contados por año de toma de posesión, hasta mayo de 2027. Los presidentes que cambiaron de partido durante el mandato cuentan con el partido con el que fueron elegidos.',
     'Lista de presidentes de cada pieza de historia (actualidad/src/comunidades/piezas/*.py). Años seguidos: desde la primera toma de posesión del partido actual sin interrupción.',
     figura_i=0)

# ================================================================================ 4. Cuántos concejales
K = M[M.c26.notna() & M.pob26.notna()].copy()
ESCALA = [(0, 100, 3, 'Hasta 100'), (100, 250, 5, 'De 101 a 250'), (250, 1000, 7, 'De 251 a 1.000'), (1000, 2000, 9, 'De 1.001 a 2.000'),
          (2000, 5000, 11, 'De 2.001 a 5.000'), (5000, 10000, 13, 'De 5.001 a 10.000'), (10000, 20000, 17, 'De 10.001 a 20.000'),
          (20000, 50000, 21, 'De 20.001 a 50.000'), (50000, 100000, 25, 'De 50.001 a 100.000'), (100000, 10 ** 8, None, 'Más de 100.000')]
ESC = []
for lo, hi, cc, et in ESCALA:
    g = K[(K.pob26 > lo) & (K.pob26 <= hi)]
    ESC.append(dict(et=et, conc=cc, mun=len(g), total=int(g.c26.sum()), pob=float(g.pob26.sum()), hab_conc=float(g.pob26.sum() / g.c26.sum())))
T_C26, T_C22 = int(K.c26.sum()), int(M.c22.sum())
K['hpc'] = K.pob26 / K.c26
MAD = K.loc['28079']
HPC_MAD = MAD.pob26 / MAD.c26
MENOR = K.sort_values('pob26').iloc[0]
PEQ = K[K.pob26 <= 1000]
PCT_MUN_PEQ = 100 * len(PEQ) / len(K)
PCT_CONC_PEQ = 100 * PEQ.c26.sum() / K.c26.sum()
PCT_POB_PEQ = 100 * PEQ.pob26.sum() / K.pob26.sum()
G100K = K[K.pob26 > 100000]
PCT_CONC_G = 100 * G100K.c26.sum() / K.c26.sum()
PCT_POB_G = 100 * G100K.pob26.sum() / K.pob26.sum()
UMB = [100, 250, 1000, 2000, 5000, 10000, 20000, 50000, 100000]
CERCA = K[[any(u - 50 < p <= u + 50 for u in UMB) for p in K.pob26]]
N_CERCA = len(CERCA)
N_TRAMO = int(((K.c22 != K.c26) & K.c22.notna()).sum())
CIF['concejales'] = dict(T_C26=T_C26, T_C22=T_C22, HPC_MAD=HPC_MAD, PCT_MUN_PEQ=PCT_MUN_PEQ, PCT_CONC_PEQ=PCT_CONC_PEQ, PCT_POB_PEQ=PCT_POB_PEQ,
                         PCT_CONC_G=PCT_CONC_G, PCT_POB_G=PCT_POB_G, N_CERCA=N_CERCA, **{f'ESC_{i}': e['mun'] for i, e in enumerate(ESC)})
PAL4 = {3: '#dbe8f5', 5: '#c3d8ee', 7: '#a8c6e6', 9: '#8bb3dd', 11: '#6d9fd3', 13: '#4f8ac7', 17: '#3a77b8', 21: '#2a64a3', 25: '#1d518c'}
col4 = lambda c: PAL4.get(int(c), '#0e3866')
POP4 = {c: [f'{n(int(r.pob26))} habitantes (padrón a 1-1-2026). Concejales: {int(r.c26)} en 2027' + (f' ({int(r.c22)} en 2023)' if r.c22 == r.c22 and int(r.c22) != int(r.c26) else '') + f'. Un concejal por cada {n(r.hpc)} habitantes', []]
        for c, r in K.iterrows()}
D4 = {'M23': {'c': {'colores': {c: col4(v) for c, v in K.c26.items()}, 'pop': POP4, 'etiqueta': 'Concejales que elige cada municipio el 23-M'}}}
g4m = figura('Busca tu ayuntamiento', 'Concejales que elegirá cada municipio el 23 de mayo de 2027, según su población oficial a 1 de enero de 2026. Más oscuro, más concejales. Pasa el dedo o el ratón para ver la cifra',
             mapa23m.caja('c'), f'Fuente: INE, cifras oficiales del padrón a 1-1-2026 (<a href="{RD_PADRON}">Real Decreto 1089/2026</a>), y Ley Electoral, art. 179. Cálculo propio.',
             leyenda=[(f'{k} concejales', v) for k, v in PAL4.items() if k in (3, 7, 11, 17, 25)] + [('Más de 25', '#0e3866')])
g4a = figura('La escala de la ley', 'Municipios en cada tramo de la escala de concejales del artículo 179 de la Ley Electoral, con la población oficial a 1-1-2026',
             barras([(e['et'] + (f' · {e["conc"]}' if e['conc'] else ' · 27 o más'), e['mun'], '#3a77b8', n(e['mun'])) for e in ESC], 2400, 'Municipios por tramo', W=640, ml=230),
             'Fuente: INE (padrón a 1-1-2026) y Ley Electoral, art. 179. Cálculo propio.',
             tabla=(['Habitantes', 'Concejales', 'Municipios', 'Concejales en total', 'Habitantes por concejal'],
                    [[e['et'], str(e['conc']) if e['conc'] else '27 o más', n(e['mun']), n(e['total']), n(e['hab_conc'])] for e in ESC]))
g4b = figura('Lo que pesa cada concejal', 'Habitantes por cada concejal, en cada tramo de la escala (población oficial a 1-1-2026 y concejales de 2027)',
             barras([(e['et'], e['hab_conc'], '#8a5a9e', n(e['hab_conc'])) for e in ESC], 62000, 'Habitantes por concejal', W=640, ml=170),
             'Fuente: INE y Ley Electoral, art. 179. Cálculo propio.')
GR = K.sort_values('pob26', ascending=False).head(8)
C4 = f'''
<p data-tipo="contexto">Ningún ayuntamiento decide cuántos concejales tiene. Lo fija una tabla de la <a href="{LOREG}">Ley Electoral</a>: «Hasta 100 residentes, 3; de 101 a 250, 5; de 251 a 1.000, 7…», y así hasta los 25 concejales de los municipios de 50.001 a 100.000 habitantes. A partir de ahí, «un Concejal más por cada 100.000 residentes o fracción, añadiéndose uno más cuando el resultado sea un número par» (art. 179). Para el 23-M cuenta el padrón oficial a 1 de enero de 2026.</p>
<p data-tipo="dato">Aplicada a todos los municipios de España con el padrón de 2026, la escala da {n(T_C26)} concejales. En 2023 la misma cuenta daba {n(T_C22)} y el escrutinio dejó 66.976 concejales elegidos: la cuenta es un máximo, porque la escala no se aplica en los municipios de concejo abierto. Madrid elegirá 59, la cifra más alta; Barcelona, 43, y Valencia, 33. En el otro extremo, {n(ESC[0]['mun'])} municipios de 100 habitantes o menos eligen 3, y {n(ESC[1]['mun'])}, de 101 a 250, eligen 5.</p>
{g4m}
<h2>Un concejal por cada 59.095 vecinos, o por cada 19</h2>
<p data-tipo="dato">La tabla reparte los concejales de forma muy desigual. En Madrid habrá un concejal por cada {n(HPC_MAD)} habitantes. En los pueblos de 101 a 250 habitantes, uno por cada {n(ESC[1]['hab_conc'])}; en los de 100 o menos, uno por cada {n(ESC[0]['hab_conc'])}. Los municipios de 1.000 habitantes o menos son el {p1(PCT_MUN_PEQ)} % de todos y eligen el {p1(PCT_CONC_PEQ)} % de los concejales, aunque en ellos vive el {p1(PCT_POB_PEQ)} % de la población. Las ciudades de más de 100.000 habitantes, con el {p1(PCT_POB_G)} % de la población, eligen el {p1(PCT_CONC_G)} % de los concejales.</p>
{g4b}
<p data-tipo="contexto">No es un descuido. Un pleno necesita un mínimo de personas para funcionar y para que haya oposición, y en un pueblo de 80 vecinos tres concejales ya son muchos. El efecto es que casi cuatro de cada diez concejales se eligen en pueblos de 1.000 habitantes o menos: la mayoría de los municipios son pequeños, y cada uno elige al menos tres.</p>
{g4a}
<h2>Los que están en la raya</h2>
<p data-tipo="dato">Un vecino más o menos puede cambiar el tamaño del pleno. Entre el padrón de 2022, que fijó los concejales de 2023, y el de 2026, {n(N_TRAMO)} ayuntamientos han cambiado de tramo: lo contamos en {L('mas-concejales-madrid-ayuntamientos-23m', 'esta pieza')}.</p>
<p data-tipo="contexto">La escala «no se aplica a los municipios que, de acuerdo con la legislación sobre régimen local, funcionan en régimen de concejo abierto»: allí «los electores eligen directamente al Alcalde por sistema mayoritario» (art. 179.2). Y el número de concejales también decide la mayoría absoluta: la mitad más uno. En Madrid pasa de 29 a 30. Cómo se elige al alcalde cuando nadie la tiene, en {L('despues-municipales-23m-constitucion-alcalde', 'esta pieza')}.</p>
'''
Q4 = [('¿Cuántos concejales tiene mi ayuntamiento?', 'Depende de su población oficial: 3 hasta 100 habitantes, 5 hasta 250, 7 hasta 1.000, 9 hasta 2.000, 11 hasta 5.000, 13 hasta 10.000, 17 hasta 20.000, 21 hasta 50.000 y 25 hasta 100.000. En el mapa de esta pieza está la cifra de cada municipio para 2027.'),
      ('¿Cuántos concejales se eligen en España el 23-M?', f'Como máximo, {n(T_C26)}: es lo que da la escala de la Ley Electoral con el padrón a 1-1-2026, aunque no se aplica en los municipios de concejo abierto. En 2023 se eligieron 66.976.')]
alta('cuantos-concejales-ayuntamiento-23m', 'Cuántos concejales',
     'Cuántos concejales elige tu ayuntamiento: de 3 a 59',
     f'Madrid tendrá un concejal por cada {n(HPC_MAD)} vecinos. Los municipios de 1.000 habitantes o menos eligen el {p1(PCT_CONC_PEQ)} % de los concejales con el {p1(PCT_POB_PEQ)} % de la población.',
     C4, Q4, f'INE: cifras oficiales de población de los municipios a 1-1-2026 (Real Decreto 1089/2026). Concejales: escala de la Ley Orgánica 5/1985, art. 179. Script: actualidad/src/resumenes/contexto_23m.py.',
     [F_LOREG, [RD_PADRON, 'BOE, Real Decreto 1089/2026, cifras oficiales de población a 1-1-2026']],
     'Concejales que elige cada municipio el 23-M según su población oficial, y habitantes por concejal en cada tramo de la escala.',
     'Escala legal aplicada a todos los municipios: en los de concejo abierto no se eligen concejales. La cifra definitiva de cada municipio la publica el decreto de convocatoria.',
     'Concejales de 2027: art. 179 con el padrón a 1-1-2026 (municipales_23m_datos.py).', scripts=js(D4), figura_i=1)

# ================================================================================ 5. Avances de participación
from territorios_rutas import PROV_CCAA   # noqa: E402
AV = {}
for y in ('m23', 'm19'):
    a = pd.DataFrame(O[y]).T
    a = a[a.peq == False].astype({'censo': float, 'a1': float, 'a2': float, 'votantes': float})  # noqa: E712
    AV[y] = a
NOM_CCAA = {'andalucia': 'Andalucía', 'aragon': 'Aragón', 'asturias': 'Asturias', 'baleares': 'Baleares', 'canarias': 'Canarias', 'cantabria': 'Cantabria',
            'castilla-la-mancha': 'Castilla-La Mancha', 'castilla-y-leon': 'Castilla y León', 'cataluna': 'Cataluña', 'ceuta': 'Ceuta',
            'comunidad-valenciana': 'Comunitat Valenciana', 'extremadura': 'Extremadura', 'galicia': 'Galicia', 'la-rioja': 'La Rioja', 'madrid': 'Madrid',
            'melilla': 'Melilla', 'murcia': 'Murcia', 'navarra': 'Navarra', 'pais-vasco': 'País Vasco'}


def tot(a):
    s = a[['censo', 'a1', 'a2', 'votantes']].sum()
    return dict(p14=100 * s.a1 / s.censo, p18=100 * s.a2 / s.censo, fin=100 * s.votantes / s.censo, sh14=100 * s.a1 / s.votantes, sh18=100 * s.a2 / s.votantes)


T23, T19 = tot(AV['m23']), tot(AV['m19'])
CC5 = {}
for y in ('m23', 'm19'):
    a = AV[y].copy()
    a['ccaa'] = [PROV_CCAA.get(c[:2]) for c in a.index]
    CC5[y] = {k: tot(g) for k, g in a.groupby('ccaa')}
ORD5 = sorted(CC5['m23'], key=lambda k: -CC5['m23'][k]['p14'])
a = AV['m23'].copy()
a['pob'] = M.pob22.reindex(a.index)
TR5 = []
for lo, hi, et in [(250, 1000, 'De 251 a 1.000'), (1000, 5000, 'De 1.001 a 5.000'), (5000, 20000, 'De 5.001 a 20.000'), (20000, 100000, 'De 20.001 a 100.000'), (100000, 10 ** 8, 'Más de 100.000')]:
    TR5.append((et, tot(a[(a.pob > lo) & (a.pob <= hi)])))
CIF['avances'] = dict(**{f'T23_{k}': v for k, v in T23.items()}, **{f'T19_{k}': v for k, v in T19.items()})
b19 = AV['m19']
POP5 = {}
for c, r in AV['m23'].iterrows():
    if r.censo <= 0:
        continue
    t = f'Participación en 2023: {p1(100 * r.a1 / r.censo)} % a las 14:00, {p1(100 * r.a2 / r.censo)} % a las 18:00 y {p1(100 * r.votantes / r.censo)} % al cierre'
    if c in b19.index and b19.at[c, 'censo'] > 0:
        t += f'. En 2019: {p1(100 * b19.at[c, "a1"] / b19.at[c, "censo"])} % a las 14:00 y {p1(100 * b19.at[c, "votantes"] / b19.at[c, "censo"])} % al cierre'
    POP5[c] = [t, []]
VAL5 = {c: 100 * r.a1 / r.censo for c, r in AV['m23'].iterrows() if r.censo > 0 and r.a1 <= r.votantes}
D5 = {'M23': {'h': {'colores': {c: escala(v, 20, 60, '#2a9d8f') for c, v in VAL5.items()}, 'pop': POP5, 'etiqueta': 'Participación a las 14:00 en las municipales de 2023, por municipio'}}}
g5m = figura('Quién vota antes de comer', 'Participación a las 14:00 en las municipales de mayo de 2023, en porcentaje del censo, en los municipios de más de 250 habitantes. Más oscuro, más participación. Pasa el dedo o el ratón para ver las tres horas y 2019',
             mapa23m.caja('h'), 'Fuente: Ministerio del Interior, ficheros oficiales de las municipales de 2019 y 2023 (votantes del primer y del segundo avance, por municipio). Cálculo propio.',
             leyenda=[('20 % o menos', escala(20, 20, 60, '#2a9d8f')), ('40 %', escala(40, 20, 60, '#2a9d8f')), ('60 % o más', escala(60, 20, 60, '#2a9d8f'))])
g5a = figura('Las tres horas de la jornada', 'Participación a las 14:00, a las 18:00 y al cierre en las municipales de 2019 y de 2023, en los municipios de más de 250 habitantes',
             barras([('14:00 · 2019', T19['p14'], '#9fd3cc', p1(T19['p14']) + ' %'), ('14:00 · 2023', T23['p14'], '#2a9d8f', p1(T23['p14']) + ' %'),
                     ('18:00 · 2019', T19['p18'], '#9fd3cc', p1(T19['p18']) + ' %'), ('18:00 · 2023', T23['p18'], '#2a9d8f', p1(T23['p18']) + ' %'),
                     ('Cierre · 2019', T19['fin'], '#9fd3cc', p1(T19['fin']) + ' %'), ('Cierre · 2023', T23['fin'], '#2a9d8f', p1(T23['fin']) + ' %')], 100, 'Participación por hora', W=640, ml=130),
             'Fuente: Ministerio del Interior, ficheros oficiales de las municipales (votantes de cada avance y del escrutinio, sobre el censo de escrutinio). Cálculo propio.',
             tabla=(['Hora', '2019', '2023'], [['14:00', p1(T19['p14']) + ' %', p1(T23['p14']) + ' %'], ['18:00', p1(T19['p18']) + ' %', p1(T23['p18']) + ' %'], ['Cierre', p1(T19['fin']) + ' %', p1(T23['fin']) + ' %']]))
g5b = figura('Comunidad a comunidad', 'Participación a las 14:00 en las municipales de 2023, por comunidad, en los municipios de más de 250 habitantes',
             barras([(NOM_CCAA[k], CC5['m23'][k]['p14'], '#2a9d8f', p1(CC5['m23'][k]['p14']) + ' %') for k in ORD5], 50, 'Participación a las 14:00 por comunidad', W=640, ml=180, alto=22),
             'Fuente: Ministerio del Interior. Cálculo propio.',
             tabla=(['Comunidad', '14:00', '18:00', 'Cierre', '14:00 en 2019'], [[NOM_CCAA[k], p1(CC5['m23'][k]['p14']) + ' %', p1(CC5['m23'][k]['p18']) + ' %', p1(CC5['m23'][k]['fin']) + ' %',
                                                                               p1(CC5['m19'][k]['p14']) + ' %'] for k in ORD5]))
g5c = figura('Los pueblos madrugan', 'Participación a las 14:00, a las 18:00 y al cierre en las municipales de 2023, por tamaño del municipio',
             barras(sum([[(f'{et} · 14:00', t['p14'], '#9fd3cc', p1(t['p14']) + ' %'), (f'{et} · cierre', t['fin'], '#2a9d8f', p1(t['fin']) + ' %')] for et, t in TR5], []), 100,
                    'Participación por tamaño', W=640, ml=220, alto=22),
             'Fuente: Ministerio del Interior (municipales de 2023) e INE (padrón a 1-1-2022). Cálculo propio.',
             tabla=(['Habitantes', '14:00', '18:00', 'Cierre', 'Votantes finales que ya habían votado a las 14:00'], [[et, p1(t['p14']) + ' %', p1(t['p18']) + ' %', p1(t['fin']) + ' %', p1(t['sh14']) + ' %'] for et, t in TR5]))
k_max, k_min = ORD5[0], ORD5[-1]
C5 = f'''
<p data-tipo="contexto">El 23 de mayo de 2027 los colegios abrirán a las nueve de la mañana y cerrarán a las ocho de la tarde. Es lo que manda la <a href="{LOREG}">Ley Electoral</a>: la votación «se iniciará a las nueve horas» y «continuará sin interrupción hasta las veinte horas» (art. 84). Entre medias, el Ministerio del Interior va contando cuánta gente ha votado. En las municipales de 2023 dio dos avances, a las 14:00 y a las 18:00, según anunció el Gobierno la víspera (<a href="{VOZ_HORAS}">Vozpópuli</a>).</p>
<p data-tipo="dato">Los ficheros oficiales de Interior guardan esos avances, municipio a municipio. En los de más de 250 habitantes, a las 14:00 de 2023 ya había votado el {p1(T23['p14'])} % del censo; a las 18:00, el {p1(T23['p18'])} %, y al cierre, el {p1(T23['fin'])} %. Dicho de otra forma: a la hora de comer había votado el equivalente al {p1(T23['sh14'])} % de todos los que votaron ese día.</p>
{g5a}
<h2>Más temprano que en 2019</h2>
<p data-tipo="dato">En 2023 se votó antes. A las 14:00 de 2019 había votado el {p1(T19['p14'])} % del censo, {p1(T23['p14'] - T19['p14'])} puntos menos que en 2023, y a las 18:00, el {p1(T19['p18'])} %. Pero al final de la jornada la participación de 2023 fue más baja: el {p1(T23['fin'])} %, frente al {p1(T19['fin'])} % de 2019. Los avances adelantaron una participación que luego no llegó. A las 14:00 de 2019 se había votado el equivalente al {p1(T19['sh14'])} % de los votantes finales.</p>
<p data-tipo="patron">Por eso el avance de las 14:00 sirve para saber cómo va la mañana, pero no para adivinar la cifra final: en 2023 subió frente a 2019 y la participación final bajó.</p>
{g5b}
<p data-tipo="dato">A las 14:00 de 2023, la comunidad con más participación era {NOM_CCAA[k_max]}, con el {p1(CC5['m23'][k_max]['p14'])} %, y la que menos, {NOM_CCAA[k_min]}, con el {p1(CC5['m23'][k_min]['p14'])} %.</p>
{g5m}
<h2>En los pueblos se vota antes</h2>
<p data-tipo="dato">Cuanto más pequeño es el municipio, antes se vota. En los de 251 a 1.000 habitantes, a las 14:00 había votado el {p1(TR5[0][1]['p14'])} % del censo y al cierre, el {p1(TR5[0][1]['fin'])} %. En las ciudades de más de 100.000, el {p1(TR5[-1][1]['p14'])} % a las 14:00 y el {p1(TR5[-1][1]['fin'])} % al cierre.</p>
{g5c}
<p data-tipo="contexto">Cómo cambia la participación de las municipales entre pueblos y ciudades, en {L('participacion-municipales-pueblos-ciudades-23m', 'esta pieza')}. La noche del 23-M, el recuento de cada municipio estará en su ficha y en la pieza de cada ciudad.</p>
'''
Q5 = [('¿A qué hora se conoce la participación en las municipales?', 'En las de 2023, Interior dio dos avances, a las 14:00 y a las 18:00, y la participación final con el escrutinio. Los colegios abren a las 9:00 y cierran a las 20:00 (Ley Electoral, art. 84).'),
      ('¿Cuál fue la participación en las municipales de 2023 a las 14:00?', f'El {p1(T23["p14"])} % del censo en los municipios de más de 250 habitantes, según el fichero oficial de Interior. A las 18:00, el {p1(T23["p18"])} %, y al cierre, el {p1(T23["fin"])} %.')]
alta('participacion-avances-horas-municipales-23m', 'La participación, hora a hora',
     'A qué hora se conoce la participación el 23-M y cómo iba en 2023',
     f'A las 14:00 de 2023 había votado el {p1(T23["p14"])} % del censo; a las 18:00, el {p1(T23["p18"])} %, y al cierre, el {p1(T23["fin"])} %. Se votó más temprano que en 2019, pero al final votó menos gente.',
     C5, Q5, 'Ministerio del Interior: ficheros oficiales de las municipales de 2019 y 2023 (fichero 05, votantes del primer y del segundo avance y del escrutinio por municipio). Ley Electoral, art. 84. Script: actualidad/src/resumenes/contexto_23m.py.',
     [F_INT, F_LOREG, [VOZ_HORAS, 'Vozpópuli, 27-5-2023: datos de participación a las 14:00 y a las 18:00']],
     'Participación a las 14:00, a las 18:00 y al cierre de las municipales de 2019 y 2023, por comunidad, tamaño y municipio.',
     'Solo municipios de más de 250 habitantes: en el fichero de los pequeños hay avances incoherentes. Los porcentajes van sobre el censo de escrutinio, el que usa Interior.',
     'Fichero 05 de Interior: votantes del primer avance (cols. 174-181), del segundo (182-189) y votantes finales (blancos, nulos y votos a candidaturas), sobre el censo de escrutinio (150-157).',
     scripts=js(D5))

# ================================================================================ 6. Cuánto cobra un alcalde
IS = O['ispa']
AL = pd.DataFrame(IS['alcaldes']).T
AL['pob'] = M.pob26.reindex(AL.index)
AL = AL[AL.pob.notna()].copy()
AL['total'] = AL.total.astype(float)
TR6 = [(0, 1000, 'Menos de 1.000'), (1000, 5000, 'De 1.000 a 5.000'), (5000, 10000, 'De 5.001 a 10.000'), (10000, 20000, 'De 10.001 a 20.000'),
       (20000, 50000, 'De 20.001 a 50.000'), (50000, 100000, 'De 50.001 a 100.000'), (100000, 300000, 'De 100.001 a 300.000'), (300000, 10 ** 8, 'Más de 300.000')]
T6 = []
for lo, hi, et in TR6:
    g = AL[(AL.pob > lo) & (AL.pob <= hi)] if lo else AL[AL.pob < hi]
    T6.append(dict(et=et, n=len(g), med=float(g.total.median()), cero=100 * (g.total == 0).mean(), excl=100 * (g.ded == 'Exclusiva').mean()))
TOP6 = AL.sort_values('total', ascending=False).head(15)
N_AL, N_CERO, N_SIN_REM = len(AL), int((AL.total == 0).sum()), IS['sin_remitir']
N_CERO_PEQ = int(((AL.total == 0) & (AL.pob < 1000)).sum())
PCT_EXCL = 100 * (AL.ded == 'Exclusiva').mean()
CAP6 = AL.reindex([c for c in CAPS if c in AL.index])
CAP_MIN = CAP6.total.idxmin()
VASCO = AL[AL.index.str[:2].isin(['01', '20', '48'])]
TOP_VASCO = [c for c in TOP6.index if c[:2] in ('01', '20', '48')]
assert len(TOP_VASCO) == 4
TOT6 = float(AL.total.sum())
CIF['sueldos'] = dict(N_AL=N_AL, N_CERO=N_CERO, N_SIN_REM=N_SIN_REM, PCT_EXCL=PCT_EXCL, TOT6=TOT6, **{f'MED_{i}': t['med'] for i, t in enumerate(T6)},
                      **{f'CERO_{i}': t['cero'] for i, t in enumerate(T6)}, MAD=AL.at['28079', 'total'], BCN=AL.at['08019', 'total'], BIL=AL.at['48020', 'total'])
POP6 = {c: [f'{esc(r.nombre)}: {n(r.total, 0)} euros en 2024 ({r.ded.lower()}). {n(int(r.pob))} habitantes', []] for c, r in AL.iterrows()}
D6 = {'M23': {'r': {'colores': {c: ('var(--grid)' if v == 0 else escala(v, 0, 90000, '#b5651d')) for c, v in AL.total.items()}, 'pop': POP6,
                    'etiqueta': 'Lo que cobró el alcalde de cada municipio en 2024'}}}
g6m = figura('El sueldo del alcalde, municipio a municipio', 'Lo que cobró el alcalde en 2024, por todos los conceptos, en los ayuntamientos que lo comunicaron al ministerio. Más oscuro, más dinero; en gris claro, nada o sin dato. Pasa el dedo o el ratón para ver la cifra',
             mapa23m.caja('r'), f'Fuente: Secretaría de Estado de Función Pública, <a href="{ISPA}">ISPA 2025</a> (retribuciones de 2024), con lo que comunica cada ayuntamiento. Población: INE, padrón a 1-1-2026.',
             leyenda=[('Nada o sin dato', 'var(--grid)'), ('30.000 euros', escala(30000, 0, 90000, '#b5651d')), ('60.000', escala(60000, 0, 90000, '#b5651d')), ('90.000 o más', escala(90000, 0, 90000, '#b5651d'))])
g6a = figura('Cuanto más grande, más cobra', 'Mediana de lo que cobraron los alcaldes en 2024, por tamaño del municipio',
             barras([(t['et'], t['med'], '#b5651d', n(t['med']) + ' €') for t in T6], 100000, 'Sueldo mediano del alcalde por tamaño', W=640, ml=170),
             f'Fuente: ISPA 2025 (retribuciones de 2024). Mediana: la mitad de los alcaldes de cada tramo cobra más y la otra mitad, menos. Cálculo propio.',
             tabla=(['Habitantes', 'Ayuntamientos con dato', 'Mediana (€)', 'No cobran nada', 'Dedicación exclusiva'],
                    [[t['et'], n(t['n']), n(t['med']), p1(t['cero']) + ' %', p1(t['excl']) + ' %'] for t in T6]))
g6b = figura('Los quince sueldos más altos', 'Lo que cobraron en 2024 los alcaldes mejor pagados, en euros',
             barras([(nom_mun(c), r.total, '#b5651d', n(r.total) + ' €') for c, r in TOP6.iterrows()], 120000, 'Alcaldes mejor pagados', W=640, ml=200, alto=22),
             'Fuente: ISPA 2025 (retribuciones de 2024). Por todos los conceptos, sin descontar impuestos.',
             tabla=(['Municipio', 'Habitantes', 'Dedicación', 'Euros en 2024'], [[nom_mun(c), n(int(r.pob)), r.ded, n(r.total)] for c, r in TOP6.iterrows()]))
LIM = [('Más de 500.000', 116160.05), ('300.001 a 500.000', 104544.03), ('150.001 a 300.000', 92928.03), ('75.001 a 150.000', 87120.59), ('50.001 a 75.000', 75504.62),
       ('20.001 a 50.000', 63888.61), ('10.001 a 20.000', 58080.05), ('5.001 a 10.000', 52272.61), ('1.000 a 5.000', 46464.02)]
g6c = figura('El techo de la ley', 'Límite máximo de lo que puede cobrar un cargo electo local por todos los conceptos, según la población, en la última ley de presupuestos (2023)',
             barras([(et, v, '#7d7d7d', n(v, 2) + ' €') for et, v in LIM], 120000, 'Límite legal por población', W=640, ml=170, alto=22),
             f'Fuente: <a href="{PGE23}">Ley 31/2022, de Presupuestos Generales del Estado para 2023</a>, disposición adicional 27.ª.')
m6 = [t['med'] for t in T6]
C6 = f'''
<p data-tipo="dato">El alcalde de Madrid cobró {n(AL.at['28079', 'total'])} euros en 2024. Es el sueldo más alto de los {n(N_AL)} alcaldes de los que el ministerio tiene el dato. En el otro extremo, {n(N_CERO)} alcaldes no cobraron nada del ayuntamiento; {n(N_CERO_PEQ)} de ellos, en pueblos de menos de 1.000 habitantes. Son las cifras que cada ayuntamiento comunica a la Secretaría de Estado de Función Pública, que las publica cada año en su sistema <a href="{ISPA}">ISPA</a>; las últimas son las de 2024.</p>
<p data-tipo="dato">Incluyen «tanto las retribuciones propiamente dichas como las cantidades percibidas en concepto de asistencias a las reuniones de la corporación», según la <a href="{ISPA_NOTA}">nota del propio ministerio</a>, y son cifras brutas anuales. {n(N_SIN_REM)} ayuntamientos no enviaron la información, y los listados «no tienen carácter definitivo».</p>
{g6m}
<h2>Del pueblo a la capital</h2>
<p data-tipo="dato">El sueldo depende sobre todo del tamaño. La mitad de los alcaldes de municipios de menos de 1.000 habitantes no cobró nada en 2024, y la mediana de ese tramo es cero. En los de 1.000 a 5.000 habitantes, la mediana fue de {n(m6[1])} euros; en los de 20.001 a 50.000, de {n(m6[4])}, y en las ciudades de más de 300.000, de {n(m6[7])}. En total, los ayuntamientos con dato pagaron {p1(TOT6 / 1e6)} millones de euros a sus alcaldes.</p>
{g6a}
<p data-tipo="contexto">La diferencia tiene una explicación legal. Siguiendo el artículo 75 de la <a href="{LBRL}">Ley de Bases del Régimen Local</a>, el ISPA distingue tres regímenes: dedicación exclusiva, dedicación parcial y sin dedicación, en el que, según la nota del ministerio, no se cobra sueldo y se perciben «únicamente asistencias». Solo el {p1(PCT_EXCL)} % de los alcaldes con dato tenía dedicación exclusiva en 2024. Y la ley de presupuestos pone un techo según la población del municipio. La de 2023 lo fijó en 116.160,05 euros para los de más de 500.000 habitantes y en 46.464,02 para los de 1.000 a 5.000; en los de menos de 1.000, solo prevé sueldos por dedicación parcial, de 17.424,64 a 34.848,05 euros.</p>
{g6c}
<h2>Los mejor pagados</h2>
<p data-tipo="dato">Detrás de Madrid van {nom_mun(TOP6.index[1])}, con {n(TOP6.iloc[1].total)} euros, y {nom_mun(TOP6.index[2])}, con {n(TOP6.iloc[2].total)}. El alcalde de Bilbao, una ciudad de {n(int(AL.at['48020', 'pob']))} habitantes, cobró más que el de Barcelona, que tiene casi cinco veces más. Entre los quince sueldos más altos hay cuatro ayuntamientos vascos, entre ellos {nom_mun('48044')}, con {n(int(AL.at['48044', 'pob']))} habitantes y {n(AL.at['48044', 'total'])} euros, más que el alcalde de Zaragoza.</p>
{g6b}
<p data-tipo="contexto">Los ayuntamientos que salgan del 23-M se constituyen el 12 de junio de 2027: cómo se elige al alcalde ese día, en {L('despues-municipales-23m-constitucion-alcalde', 'esta pieza')}.</p>
'''
Q6 = [('¿Cuánto cobra el alcalde de Madrid?', f'{n(AL.at["28079", "total"])} euros brutos en 2024, según los datos que el ayuntamiento comunicó a la Secretaría de Estado de Función Pública (ISPA 2025). Es el sueldo de alcalde más alto de España.'),
      ('¿Cuánto cobra un alcalde de un pueblo?', f'En los municipios de menos de 1.000 habitantes, la mitad de los alcaldes no cobró nada en 2024. En los de 1.000 a 5.000, la mediana fue de {n(m6[1])} euros al año.'),
      ('¿Cuál es el sueldo máximo de un alcalde?', 'Lo fija la ley de presupuestos según la población. En la de 2023, de 46.464,02 euros en los municipios de 1.000 a 5.000 habitantes a 116.160,05 en los de más de 500.000.')]
alta('sueldo-alcaldes-23m', 'Cuánto cobra un alcalde',
     'Cuánto cobra un alcalde',
     f'El de Madrid, {n(AL.at["28079", "total"])} euros en 2024; la mitad de los de pueblos de menos de 1.000 habitantes, nada. El de Bilbao cobró más que el de Barcelona, y entre los quince sueldos más altos hay cuatro vascos.',
     C6, Q6, 'Secretaría de Estado de Función Pública, ISPA 2025: retribuciones de los alcaldes en 2024 (retribuciones_alcaldes.xlsx y ayuntamientos_sin_remitir.xlsx). Ley 31/2022, DA 27.ª. INE, padrón a 1-1-2026. Script: actualidad/src/resumenes/contexto_23m.py.',
     [[ISPA, 'Secretaría de Estado de Función Pública, ISPA 2025 (retribuciones de 2024)'], [ISPA_XLS, 'ISPA 2025, retribuciones de los alcaldes (hoja de cálculo)'],
      [PGE23, 'BOE, Ley 31/2022, de Presupuestos Generales del Estado para 2023'], [LBRL, 'BOE, Ley 7/1985, reguladora de las Bases del Régimen Local']],
     'Lo que cobró el alcalde de cada ayuntamiento en 2024, por tamaño del municipio, y el límite legal por población.',
     f'Datos comunicados por cada ayuntamiento, sin comprobar por el ministerio: {n(N_SIN_REM)} no los enviaron y la lista no es definitiva. Incluye asistencias; son cifras brutas anuales. Dos municipios del fichero no existían en 2023 y no salen en el mapa.',
     'Cada fila del ISPA se casa con su código INE por nombre y provincia (contexto_23m_datos.py). Tamaño: padrón a 1-1-2026.',
     scripts=js(D6), figura_i=1)

# ================================================================================ 7. Extranjeros que votan
E23 = pd.DataFrame(O['m23']).T.astype({'censo': float, 'cere': float})
E19 = pd.DataFrame(O['m19']).T.astype({'censo': float, 'cere': float})
E23['pct'] = 100 * E23.cere / E23.censo
CERE23, CERE19 = int(E23.cere.sum()), int(E19.cere.sum())
PCT_ES = 100 * CERE23 / E23.censo.sum()
G1000 = E23[E23.censo >= 1000].sort_values('pct', ascending=False)
TOP7 = G1000.head(15)
N_ALI7 = int((TOP7.index.str[:2] == '03').sum())
N20 = int((E23.pct > 20).sum())
N10 = int((E23.pct > 10).sum())
N20_1000 = int((G1000.pct > 20).sum())
EP = E23.groupby(E23.index.str[:2])[['cere', 'censo']].sum()
EP['pct'] = 100 * EP.cere / EP.censo
EP19 = E19.groupby(E19.index.str[:2])[['cere', 'censo']].sum()
PROVN = {c[:2]: M.at[c, 'provincia'] for c in M.index if isinstance(M.at[c, 'provincia'], str)}
PROVN.update({'03': 'Alicante', '12': 'Castellón', '46': 'Valencia', '01': 'Álava'})
TOPP = EP.sort_values('pct', ascending=False).head(10)
J7 = E23[['cere']].join(E19[['cere']], rsuffix='19', how='outer').fillna(0)
J7['d'] = J7.cere - J7.cere19
BAJA7 = J7.sort_values('d').head(6)
ARV = [('Reino Unido', 233871), ('Colombia', 61408), ('Ecuador', 55404), ('Perú', 27844), ('Bolivia', 26529), ('Paraguay', 26369), ('Chile', 9511),
       ('Noruega', 7873), ('Corea', 1929), ('Cabo Verde', 1510), ('Islandia', 841), ('Nueva Zelanda', 354), ('Trinidad y Tobago', 41)]
assert sum(v for _, v in ARV) == 453484
CIF['extranjeros'] = dict(CERE23=CERE23, CERE19=CERE19, PCT_ES=PCT_ES, N20=N20, N10=N10, N20_1000=N20_1000)
POP7 = {c: [f'Extranjeros en el censo de 2023: {n(int(r.cere))} de {n(int(r.censo))} electores ({p1(r.pct)} %)', []] for c, r in E23.iterrows() if r.censo > 0 and r.cere > 0}
D7 = {'M23': {'e': {'colores': {c: escala(v, 0, 25, '#6a4c93') for c, v in E23.pct.items() if v > 0}, 'pop': POP7,
                    'etiqueta': 'Extranjeros en el censo de las municipales de 2023, en porcentaje del censo'}}}
g7m = figura('Dónde votan los extranjeros', 'Electores extranjeros (de la UE y de países con acuerdo) en el censo de las municipales de 2023, en porcentaje del censo de cada municipio. Más oscuro, más peso. Pasa el dedo o el ratón para ver la cifra',
             mapa23m.caja('e'), 'Fuente: Ministerio del Interior, ficheros oficiales de las municipales de 2023 (censo de extranjeros residentes, CERE, por municipio). Cálculo propio.',
             leyenda=[('Ninguno', 'var(--grid)'), ('5 %', escala(5, 0, 25, '#6a4c93')), ('15 %', escala(15, 0, 25, '#6a4c93')), ('25 % o más', escala(25, 0, 25, '#6a4c93'))])
g7a = figura('Los municipios donde más pesan', 'Electores extranjeros en el censo de las municipales de 2023, en porcentaje, en los municipios de 1.000 electores o más',
             barras([(nom_mun(c), r.pct, '#6a4c93', p1(r.pct) + ' %') for c, r in TOP7.iterrows()], 45, 'Peso de los extranjeros en el censo', W=640, ml=200, alto=22),
             'Fuente: Ministerio del Interior (municipales de 2023). Cálculo propio.',
             tabla=(['Municipio', 'Provincia', 'Electores extranjeros', 'Censo', '%'], [[nom_mun(c), PROVN.get(c[:2], ''), n(int(r.cere)), n(int(r.censo)), p1(r.pct) + ' %'] for c, r in TOP7.iterrows()]))
g7b = figura('Los que vienen de fuera de la UE', 'Residentes de los trece países con acuerdo de voto a los que el INE ha escrito para que se inscriban en el censo del 23-M',
             barras([(p, v, '#6a4c93', n(v)) for p, v in ARV], 250000, 'Cartas del INE por nacionalidad', W=640, ml=170, alto=22),
             f'Fuente: <a href="{INE_ARV}">INE, nota de prensa del 30-11-2026</a>. No son electores: son los residentes a los que se envía la comunicación; vota quien se inscribe.')
g7c = figura('Antes y después del Brexit', 'Electores extranjeros en el censo de las municipales de 2019 y de 2023 en las provincias donde más pesan',
             barras(sum([[(f'{PROVN.get(k, k)} · 2019', EP19.at[k, 'cere'], '#c9b6e0', n(int(EP19.at[k, 'cere']))), (f'{PROVN.get(k, k)} · 2023', EP.at[k, 'cere'], '#6a4c93', n(int(EP.at[k, 'cere'])))]
                         for k in TOPP.index[:6]], []), 50000, 'Extranjeros en el censo por provincia', W=640, ml=230, alto=20),
             'Fuente: Ministerio del Interior, ficheros oficiales de las municipales de 2019 y 2023. Cálculo propio.',
             tabla=(['Provincia', '2019', '2023', '% del censo en 2023'], [[PROVN.get(k, k), n(int(EP19.at[k, 'cere'])), n(int(EP.at[k, 'cere'])), p1(EP.at[k, 'pct']) + ' %'] for k in TOPP.index]))
c1, c2, c3 = TOP7.index[:3]
C7 = f'''
<p data-tipo="contexto">Los extranjeros no votan en las generales ni en las autonómicas, pero sí pueden hacerlo en las municipales. Los de los otros 26 países de la Unión Europea, y los de trece países que tienen un acuerdo con España: Bolivia, Cabo Verde, Chile, Colombia, Corea, Ecuador, Islandia, Noruega, Nueva Zelanda, Paraguay, Perú, Reino Unido y Trinidad y Tobago, según el <a href="{INE_ARV}">INE</a>. No basta con vivir aquí: hay que estar empadronado e inscrito en un censo especial, el de extranjeros residentes (CERE).</p>
<p data-tipo="contexto">Los plazos para el 23-M ya corren. Para los ciudadanos de la UE, «el plazo para manifestar la voluntad de votar en las próximas elecciones municipales finaliza el 30 de diciembre de 2026», según el <a href="{INE_UE}">INE</a>; el trámite se hace en el ayuntamiento o en la sede electrónica del INE. Quien ya lo hizo antes mantiene su condición de elector «sin necesidad de cumplimentar una nueva declaración»: a 30 de septiembre había {n(345312)} electores de la UE inscritos para las municipales. Los nacionales de los trece países con acuerdo tienen que solicitar la inscripción del 1 de diciembre de 2026 al 15 de enero de 2027, y haber residido en España «legal e ininterrumpidamente» al menos los cinco años anteriores, o tres en el caso del Reino Unido y más de tres en el de Noruega (<a href="{INE_ARV}">INE</a>).</p>
<h2>Cuatro de cada diez en San Fulgencio</h2>
<p data-tipo="dato">En las municipales de 2023 hubo {n(CERE23)} electores extranjeros en el censo de los municipios, según los ficheros oficiales de Interior: el {p1(PCT_ES)} % de todo el censo. Pesan poco en el total y mucho en algunos sitios. En {nom_mun(c1)} ({PROVN[c1[:2]]}), los extranjeros eran el {p1(TOP7.at[c1, 'pct'])} % del censo; en {nom_mun(c2)} ({PROVN[c2[:2]]}), el {p1(TOP7.at[c2, 'pct'])} %, y en {nom_mun(c3)} ({PROVN[c3[:2]]}), el {p1(TOP7.at[c3, 'pct'])} %. En {N20} municipios pasaban del 20 % del censo, y en {N10}, del 10 %.</p>
{g7a}
<p data-tipo="patron">{["Ninguno","Uno","Dos","Tres","Cuatro","Cinco","Seis","Siete","Ocho","Nueve","Diez","Once","Doce","Trece","Catorce","Quince"][N_ALI7]} de los quince municipios de la lista están en la provincia de Alicante; los demás, en Almería, en la Axarquía malagueña y en el sur de Tenerife. Por provincias, el peso más alto es el de Santa Cruz de Tenerife, con el {p1(EP.at['38', 'pct'])} % del censo, seguida de Alicante, con el {p1(EP.at['03', 'pct'])} %.</p>
{g7m}
<h2>El Brexit se nota en el censo</h2>
<p data-tipo="dato">En 2019 había {n(CERE19)} extranjeros en el censo de las municipales; en 2023, {n(CERE23)}: {n(CERE19 - CERE23)} menos. La caída coincide con el Brexit, y es mayor en municipios de la costa mediterránea como {nom_mun(BAJA7.index[0])}, que pasó de {n(int(BAJA7.iloc[0].cere19))} a {n(int(BAJA7.iloc[0].cere))}, o {nom_mun(BAJA7.index[1])}, de {n(int(BAJA7.iloc[1].cere19))} a {n(int(BAJA7.iloc[1].cere))}. Desde la salida del Reino Unido de la UE, los británicos votan por el acuerdo bilateral, con el mismo trámite que los otros doce países: pedir la inscripción en el plazo de cada elección.</p>
{g7c}
<p data-tipo="dato">Para el 23-M, el INE ha escrito a {n(453484)} residentes de los trece países con acuerdo para que se inscriban. {n(233871)} son británicos, más de la mitad. Les siguen los colombianos ({n(61408)}) y los ecuatorianos ({n(55404)}). A los ciudadanos de la UE que no se habían inscrito antes les envió {n(515363)} cartas en septiembre.</p>
{g7b}
<p data-tipo="contexto">En los municipios donde los extranjeros son una parte grande del censo, cuántos se inscriban puede pesar en el reparto de concejales. Cómo votaron los barrios con más población de origen extranjero el 29N, en {L('inmigracion-voto-secciones-29n', 'esta pieza')}.</p>
'''
Q7 = [('¿Pueden votar los extranjeros en las elecciones municipales?', 'Sí, los ciudadanos de la Unión Europea y los de trece países con acuerdo de reciprocidad (entre ellos Reino Unido, Colombia, Ecuador y Perú), si están empadronados e inscritos en el censo de extranjeros residentes.'),
      ('¿Hasta cuándo pueden inscribirse los extranjeros para votar el 23-M?', 'Los ciudadanos de la UE, hasta el 30 de diciembre de 2026. Los de los trece países con acuerdo, del 1 de diciembre de 2026 al 15 de enero de 2027 (INE).'),
      ('¿Cuántos extranjeros votaron en las municipales de 2023?', f'Había {n(CERE23)} electores extranjeros en el censo, el {p1(PCT_ES)} %, según los ficheros oficiales de Interior.')]
alta('extranjeros-votan-municipales-23m', 'Los extranjeros en el censo',
     'Los extranjeros que votan el 23-M: dónde pesan más',
     f'En San Fulgencio eran cuatro de cada diez electores en 2023; en toda España, {n(CERE23)}, el {p1(PCT_ES)} %. Los de la UE tienen hasta el 30 de diciembre para inscribirse para el 23-M; los de otros trece países, hasta el 15 de enero.',
     C7, Q7, 'Ministerio del Interior: ficheros oficiales de las municipales de 2019 y 2023 (censo de extranjeros residentes por municipio, ficheros 05 y 11). INE: notas de prensa del 30-9-2026 y del 30-11-2026. Script: actualidad/src/resumenes/contexto_23m.py.',
     [F_INT, [INE_UE, 'INE, nota de prensa: ciudadanos de la UE en las municipales de 2027 (30-9-2026)'], [INE_ARV, 'INE, nota de prensa: acuerdos de reciprocidad de voto (30-11-2026)'],
      ],
     'Electores extranjeros en el censo de cada municipio en las municipales de 2019 y 2023, y residentes de países con acuerdo a los que escribe el INE para 2027.',
     f'Censo de extranjeros del escrutinio de Interior ({n(CERE23)} en 2023); el INE dio {n(414581)} antes de las elecciones. Las cartas del INE no son electores: votará quien se inscriba.',
     'Fichero 05 (cols. 158-165) y 11 (137-139) de Interior: censo de extranjeros residentes en el escrutinio, por municipio, sobre el censo de escrutinio.',
     scripts=js(D7))

CIF['extra'] = dict(
    N_NOMAS=len(NO_MAS_VOTADA), N_PSOE_PIERDE=sum(1 for c in NO_MAS_VOTADA if FAM23[c] == 'PSOE'), N_PP_PIERDE=sum(1 for c in NO_MAS_VOTADA if FAM23[c] == 'PP'),
    RACHA_PAMPLONA=RACHA['31201'][0], RACHA_MURCIA=RACHA['30030'][0], RACHA_OVIEDO=RACHA['33044'][0], CAMB_PONTEVEDRA=CAMB['36038'], CAMB_VITORIA=CAMB['01059'],
    DIST_MAX=max(DIST.values()), N_DIST_MAX=sum(1 for v in DIST.values() if v == max(DIST.values())), N_CAPS=len(CAPS),
    N_CAMBIO_2023=sum(1 for k in PRES if DESDE[k][0] == 2023), N_MAS20=sum(1 for k in PRES if AN(k) > 20), N_CCAA=len(PRES),
    ASTURIAS_PSOE=sum(1 for t_ in TRAMOS3['asturias'] if t_[4] == 'PSOE'), ASTURIAS_N=len(TRAMOS3['asturias']),
    C26_MAD=float(K.at['28079', 'c26']), C26_BCN=float(K.at['08019', 'c26']), C26_VAL=float(K.at['46250', 'c26']),
    MAY_MAD_22=float(K.at['28079', 'c22']) // 2 + 1, MAY_MAD_26=float(K.at['28079', 'c26']) // 2 + 1,
    HPC_100=ESC[0]['hab_conc'], HPC_250=ESC[1]['hab_conc'], N_TRAMO=N_TRAMO, N_ALI7=N_ALI7, N_VASCOS15=len(TOP_VASCO),
    BCN_BIL=float(AL.at['08019', 'pob'] / AL.at['48020', 'pob']), TOT6_M=TOT6 / 1e6, N_CERO_PEQ=N_CERO_PEQ)
(DATOS / 'contexto_23m_variables.json').write_text(json.dumps(CIF, ensure_ascii=False, indent=1, default=float), encoding='utf-8')
print(len(PIEZAS), 'piezas:', ', '.join(PIEZAS))
print(json.dumps(CIF, ensure_ascii=False, default=float, indent=0)[:4000])
