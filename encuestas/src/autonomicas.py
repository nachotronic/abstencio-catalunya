"""Genera /encuestas/autonomicas-2027/: las encuestas de las elecciones autonómicas del 23 de mayo de 2027.

Una página general y una por cada comunidad que vota ese día (diez, más las asambleas de Ceuta y Melilla), con todas
las encuestas publicadas desde las elecciones de 2023, su fuente original, la mediana de las encuestas recientes y el
resultado de 2023 como referencia.

Lee previsiones/datos/encuestas/autonomicas_2027.json, que descarga previsiones/src/autonomicas_2027.py desde
Electográfica. El workflow «Encuestas autonómicas 2027» ejecuta los dos cada día y publica solo si cambia algo.

Título, H1 y descripción de cada página son fijos (no dependen de las cifras): pasado el 29N, Nacho no quiere que una
actualización automática cambie las cabeceras de una página publicada. Las cifras van en el cuerpo.

Uso, desde la raíz:  python3 encuestas/src/autonomicas.py
"""
import html, importlib.util, json, pathlib, re, statistics, sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

sys.dont_write_bytecode = True
RAIZ = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location('encuestas_construir', RAIZ / 'encuestas/src/construir.py')
c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c)   # cabecera, nav, estilos y fechas comunes de /encuestas/

DATOS = RAIZ / 'previsiones/datos/encuestas/autonomicas_2027.json'
RUTA = 'autonomicas-2027'
SALIDA = RAIZ / 'encuestas' / RUTA
URL = f'{c.BASE}/encuestas/{RUTA}/'
FECHA = date(2027, 5, 23)
PUBLICADO = '2026-12-01'
VENTANA = 365     # una encuesta cuenta para la mediana si se publicó en el último año
e = html.escape

# Resultado de 2023 (28-5-2023), porcentaje sobre voto válido y escaños. Cotejado el 1-12-2026 entre Electográfica (barra
# de referencia de cada encuesta) y Wikipedia (es); en Castilla-La Mancha Wikipedia escribe 35,65 para el PP, pero sus
# propios votos (366.312 de 1.087.598 válidos... 33,65 %) y Electográfica dan 33,7: se usa 33,65.
RES_2023 = {
    'asturias': {'PSOE': (36.49, 19), 'PP': (32.61, 17), 'VOX': (10.10, 4), 'IU-MP-IAS': (7.59, 3), 'PODEMOS': (3.92, 1), 'FORO': (3.65, 1)},
    'illes-balears': {'PP': (35.79, 25), 'PSOE': (26.53, 18), 'VOX': (13.90, 8), 'MÉS': (8.35, 4), 'EUIB-PODEMOS': (4.43, 1),
                      'EL PI': (3.9, 0), 'MxME': (1.44, 2), 'SA UNIÓ': (0.39, 1)},
    'canarias': {'PSOE': (27.17, 23), 'CCa': (22.08, 19), 'PP': (19.33, 15), 'NC-BC': (7.93, 5), 'VOX': (7.86, 4), 'USP': (3.9, 0),
                 'ASG': (0.74, 3), 'AHI': (0.18, 1)},
    'cantabria': {'PP': (35.78, 15), 'PRC': (20.79, 8), 'PSOE': (20.61, 8), 'VOX': (11.08, 4), 'PODEMOS-IU': (4.1, 0)},
    'castilla-la-mancha': {'PSOE': (45.04, 17), 'PP': (33.65, 12), 'VOX': (12.83, 4), 'PODEMOS': (4.2, 0)},
    'comunitat-valenciana': {'PP': (35.75, 40), 'PSOE': (28.70, 31), 'COMPROMÍS': (14.51, 15), 'VOX': (12.57, 13), 'UP-EUPV': (3.57, 0)},
    'comunidad-de-madrid': {'PP': (47.32, 70), 'MM-VQ': (18.36, 27), 'PSOE': (18.17, 27), 'VOX': (7.38, 11), 'PODEMOS-IU-AV': (4.76, 0)},
    'region-de-murcia': {'PP': (42.79, 21), 'PSOE': (25.63, 13), 'VOX': (17.72, 9), 'PODEMOS-IU-AV': (4.70, 2)},
    'navarra': {'UPN': (28.01, 15), 'PSOE': (20.69, 11), 'EH BILDU': (17.14, 9), 'GBAI': (13.24, 7), 'PP': (7.28, 3),
                'CONTIGO-ZUREKIN': (6.09, 3), 'VOX': (4.30, 2)},
    'la-rioja': {'PP': (45.38, 17), 'PSOE': (31.90, 12), 'VOX': (7.61, 2), 'PODEMOS-IU': (5.09, 2)},
    'ceuta': {'PP': (34.37, 9), 'PSOE': (20.96, 6), 'VOX': (20.64, 5), 'MDyC': (11.24, 3), 'CY!': (10.03, 2)},
    'melilla': {'PP': (52.67, 14), 'CPM': (18.81, 5), 'PSOE': (10.66, 3), 'VOX': (9.94, 2), 'SML': (5.10, 1)},
}
# Siglas de Electográfica que son la misma candidatura con otro nombre según la encuesta
EQUIV = {
    'asturias': {'IU-MÁS PAÍS-IAS': 'IU-MP-IAS'},
    'illes-balears': {'PODEM-EUIB': 'EUIB-PODEMOS', 'GxF+PSIB': 'GxF', 'ARA EIVISSA': 'ARA EIVISSA'},
    'canarias': {'1ºCAN': '1º CANARIAS'},
    'castilla-la-mancha': {'PODEMOS-IU-AV': 'PODEMOS'},   # en 2023, Podemos-IU-AV; las encuestas recientes miden Podemos aparte de Sumar
    'comunitat-valenciana': {'COMPROMÍS-SUMAR': 'COMPROMÍS', 'COMPROMÍS-SUMAR-PODEMOS': 'COMPROMÍS'},
    'comunidad-de-madrid': {'PODEMOS': 'PODEMOS-IU-AV'},
}
NOMBRE = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'IU-MP-IAS': 'Convocatoria por Asturias (IU)', 'PODEMOS': 'Podemos', 'FORO': 'Foro',
          'MÉS': 'Més per Mallorca', 'EUIB-PODEMOS': 'Podemos-EUIB', 'EL PI': 'El Pi', 'MxME': 'Més per Menorca', 'SA UNIÓ': 'Sa Unió',
          'GxF': 'Gent per Formentera', 'CCa': 'Coalición Canaria', 'NC-BC': 'Nueva Canarias', 'USP': 'Unidas Sí Podemos', 'ASG': 'ASG',
          'AHI': 'AHI', 'DVC': 'Drago Verdes Canarias', '1º CANARIAS': 'Primero Canarias', 'PRC': 'PRC', 'PODEMOS-IU': 'Podemos-IU',
          'CANTABRISTAS': 'Cantabristas', 'SUMAR': 'Sumar', 'SUMAR-IU': 'Sumar-IU', 'COMPROMÍS': 'Compromís', 'UP-EUPV': 'Podem-EUPV',
          'MM-VQ': 'Más Madrid', 'PODEMOS-IU-AV': 'Podemos-IU', 'UPN': 'UPN', 'EH BILDU': 'EH Bildu', 'GBAI': 'Geroa Bai',
          'CONTIGO-ZUREKIN': 'Contigo-Zurekin', 'MDyC': 'MDyC', 'CY!': 'Ceuta Ya!', 'CPM': 'Coalición por Melilla', 'SML': 'Somos Melilla',
          'SALF': 'SALF', 'CS': 'Ciudadanos', 'PACMA': 'PACMA', 'MCR': 'MC Región', 'PR+': 'Partido Riojano', 'EUPV': 'EUPV'}
# colores del sitio (generales-2026/src/partidos.py y «Las comunidades en las urnas»); el resto, el de Electográfica
COLOR = {'PP': '#1d84ce', 'PSOE': '#e30613', 'VOX': '#5ac035', 'SUMAR': '#a2275f', 'SUMAR-IU': '#a2275f', 'PODEMOS': '#6b2c87',
         'PODEMOS-IU': '#6b2c87', 'PODEMOS-IU-AV': '#6b2c87', 'UP-EUPV': '#6b2c87', 'EUIB-PODEMOS': '#6b2c87', 'USP': '#6b2c87',
         'CS': '#eb6109', 'MM-VQ': '#2bb38d', 'COMPROMÍS': '#f28c28', 'UPN': '#0f4c8a', 'EH BILDU': '#a5c400', 'GBAI': '#e05b2b',
         'CONTIGO-ZUREKIN': '#89588c', 'PRC': '#a8c11c', 'CCa': '#f7d417', 'NC-BC': '#7cad2d', 'ASG': '#9b2d30', 'FORO': '#00467f',
         'IU-MP-IAS': '#178b93', 'MÉS': '#d6a21c', 'MxME': '#0b6e6e', 'CPM': '#3f9a5a', 'SALF': '#785a46', 'MDyC': '#227606', 'CY!': '#d9a800'}
# piezas de la serie «Las comunidades en las urnas» y del mapa del 29N
PIEZAS = {'asturias': ('asturias', 'asturias'), 'illes-balears': ('baleares', 'baleares'), 'canarias': ('canarias', 'canarias'),
          'cantabria': ('cantabria', 'cantabria'), 'castilla-la-mancha': ('castilla-la-mancha', 'castilla-la-mancha'),
          'comunitat-valenciana': ('comunidad-valenciana', 'comunitat-valenciana'), 'comunidad-de-madrid': ('madrid', 'madrid'),
          'region-de-murcia': ('murcia', 'murcia'), 'navarra': ('navarra', 'navarra'), 'la-rioja': ('la-rioja', 'la-rioja'),
          'ceuta': ('ceuta', 'ceuta-melilla'), 'melilla': ('melilla', 'ceuta-melilla')}
PARLAMENTO = {'asturias': 'la Junta General del Principado', 'illes-balears': 'el Parlament balear', 'canarias': 'el Parlamento de Canarias',
              'cantabria': 'el Parlamento de Cantabria', 'castilla-la-mancha': 'las Cortes de Castilla-La Mancha',
              'comunitat-valenciana': 'las Corts Valencianes', 'comunidad-de-madrid': 'la Asamblea de Madrid',
              'region-de-murcia': 'la Asamblea Regional de Murcia', 'navarra': 'el Parlamento de Navarra', 'la-rioja': 'el Parlamento de La Rioja',
              'ceuta': 'la Asamblea de Ceuta', 'melilla': 'la Asamblea de Melilla'}
# nombre con artículo, para las frases («de la Comunitat Valenciana», «las Illes Balears»)
ART = {'illes-balears': 'las ', 'comunitat-valenciana': 'la ', 'comunidad-de-madrid': 'la ', 'region-de-murcia': 'la '}
con_art = lambda slug, nombre: ART.get(slug, '') + nombre
de = lambda slug, nombre: 'de ' + con_art(slug, nombre)
# cómo se escribe cada casa (Electográfica no siempre la escribe igual; en las entradas antiguas sale de la URL)
NOMBRE_CASA = {'sigmados': 'Sigma Dos', 'symconsulting': 'SyM Consulting', 'cemop': 'CEMOP', 'idus3': 'Idus3', 'asturiasgijongad3': 'GAD3',
               'obedeucam': 'OBEDE-UCAM', 'oceiuned': 'OCEI-UNED'}
# encuestas de una sola isla o circunscripción: no entran en la mediana de la comunidad
PARCIALES = {'https://www.electografica.com/2026/04/encuesta-opinometre-260402.html': 'Solo Mallorca (33 escaños)'}


def pc(v, dec=1):
    return '–' if v is None else f'{v:.{dec}f}'.replace('.', ',') + ' %'


def num(v):
    return f'{v:.1f}'.replace('.', ',')


def dia(iso, anio=True):
    d = date.fromisoformat(iso)
    return f'{d.day} {c.MESES[d.month - 1]}' + (f' {d.year}' if anio else '')


def limpia(slug, enc):
    """Una encuesta con las siglas unificadas; None si el voto no se pudo leer."""
    if any('\n' in k or len(k) > 30 for k in enc['voto']):
        return None
    eq = EQUIV.get(slug, {})
    voto, esc = {}, {}
    for k, v in enc['voto'].items():
        if k == 'Participación':
            continue
        voto[eq.get(k, k)] = voto.get(eq.get(k, k), 0) + v
    for k, v in enc['escanos'].items():
        if '\n' in k or len(k) > 30:
            continue
        esc[eq.get(k, k)] = v
    casa = NOMBRE_CASA.get(re.sub(r'\s+', '', enc['encuestadora']).lower(), enc['encuestadora'])
    return dict(enc, encuestadora=casa, voto=voto, escanos=esc, parcial=PARCIALES.get(enc['url'], ''))


def resumen(slug, cc, hoy):
    encs = [x for x in (limpia(slug, x) for x in cc['encuestas']) if x]
    encs.sort(key=lambda x: (x['publicado'], x['url']))
    desde = (hoy - timedelta(days=VENTANA)).isoformat()
    # para la mediana: el último año, sin sondeos internos de partido ni encuestas de una sola isla, y la última de cada casa
    validas = [x for x in encs if x['publicado'] >= desde and not x['interna'] and not x['parcial']]
    ultima_casa = {}
    for x in validas:
        ultima_casa[(x['encuestadora'] or x['url']).lower().replace(' ', '')] = x
    base = sorted(ultima_casa.values(), key=lambda x: x['publicado'])
    res = RES_2023[slug]
    partidos = list(res)
    for x in encs[-6:]:
        for k, v in sorted(x['voto'].items(), key=lambda kv: -kv[1]):
            if k not in partidos and v >= 3:
                partidos.append(k)
    med = {}
    for p in partidos:
        vals = [x['voto'][p] for x in base if p in x['voto']]
        if vals and len(vals) * 2 >= len(base):   # el partido aparece en al menos la mitad de las encuestas
            med[p] = round(statistics.median(vals), 1)
    orden = sorted(partidos, key=lambda p: -(med.get(p) if med.get(p) is not None else res.get(p, (0, 0))[0] / 100))
    # escaños: cuántas encuestas de la base dan mayoría absoluta al primero, y el intervalo de cada partido
    rango = {}
    for p in orden:
        vs = [x['escanos'][p] for x in base if p in x['escanos'] and sum(a for a, _ in x['escanos'].values()) <= cc['escanos'] <= sum(b for _, b in x['escanos'].values())]
        if vs:
            rango[p] = (min(a for a, _ in vs), max(b for _, b in vs), len(vs))
    return {'encs': encs, 'base': base, 'med': med, 'orden': orden, 'rango': rango, 'res': res}


def color(p, encs):
    if p in COLOR:
        return COLOR[p]
    for x in reversed(encs):
        if p in x.get('color', {}):
            return x['color'][p]
    return '#9a9a9a'


# Parlamentos que cambian de tamaño en 2027: la Asamblea de Madrid tiene un diputado por cada 50.000 habitantes (Estatuto,
# art. 10.2) y con el padrón de 2026 pasa de 135 a 143 (pieza asamblea-madrid-143-diputados-23m). Las encuestas publicadas
# siguen repartiendo los 135 de 2023, así que cc['escanos'] (con el que se filtran) se queda; esto es lo que se elige en 2027.
ESCANOS_2027 = {'comunidad-de-madrid': (143, 72)}
CON_EL = {'PP', 'PSOE', 'PRC', 'FORO'}
el = lambda p: ('el ' if p in CON_EL else '') + NOMBRE.get(p, p)
al = lambda p: ('al ' if p in CON_EL else 'a ') + NOMBRE.get(p, p)


def frase(cc, r):
    """Párrafo descriptivo de lo que dicen las encuestas (sin causas: solo cifras)."""
    nombre, base, med, res = con_art(cc['slug'], cc['nombre']), r['base'], r['med'], r['res']
    n = len(base)
    if not n:
        ult = r['encs'][-1] if r['encs'] else None
        if not ult:
            return f'Todavía no hay encuestas publicadas de las autonómicas de {nombre} desde las elecciones de 2023.'
        return (f'En el último año no se ha publicado ninguna encuesta independiente de {nombre}. La más reciente es de '
                f'{dia(ult["publicado"])} ({e(ult["encuestadora"] or "sin firma")}{", sondeo interno de partido" if ult["interna"] else ""}).')
    top = [p for p in r['orden'] if med.get(p) is not None][:2]
    p1, p2 = top[0], top[1] if len(top) > 1 else None
    t = (f'{"La encuesta" if n == 1 else f"La mediana de las {n} encuestas"} publicada{"" if n == 1 else "s"} en el último año '
         f'(la más reciente de cada empresa, sin sondeos de partido) da {al(p1)} el {pc(med[p1])} del voto')
    if p1 in res:
        d = med[p1] - res[p1][0]
        t += f', {num(abs(d))} puntos {"más" if d >= 0 else "menos"} que en 2023' if abs(d) >= 0.05 else ', lo mismo que en 2023'
    if p2:
        t += f'; {el(p2)} tendría el {pc(med[p2])}'
        if p2 in res:
            d = med[p2] - res[p2][0]
            t += f' ({num(abs(d))} puntos {"más" if d >= 0 else "menos"} que en 2023)' if abs(d) >= 0.05 else ' (igual que en 2023)'
    t += '.'
    rg = r['rango'].get(p1)
    if rg:
        a, b, k = rg
        t += (f' En escaños, {el(p1)} saca entre {a} y {b} en {"la encuesta que los publica" if k == 1 else f"las {k} encuestas que los publican"}; '
              f'la mayoría absoluta está en {cc["mayoria"]} de {cc["escanos"]}.') if a != b else (
              f' En escaños, {el(p1)} saca {a}; la mayoría absoluta está en {cc["mayoria"]} de {cc["escanos"]}.')
    if rg and cc['slug'] in ESCANOS_2027:
        e27, m27 = ESCANOS_2027[cc['slug']]
        t += f' Las encuestas reparten los {cc["escanos"]} escaños de 2023: en 2027 serán {e27} y la mayoría absoluta estará en {m27}.'
    if n < 3:
        t += f' Con {"una sola encuesta" if n == 1 else "dos encuestas"}, esta cifra es poco más que un dato aislado: la mediana tendrá sentido cuando se publiquen más.'
    return t


def svg_evolucion(r, encs):
    """Puntos de cada encuesta (voto) desde mayo de 2023, con el resultado de 2023 a la izquierda."""
    W, H, I, D, A, B = 680, 300, 34, 12, 14, 26
    ini, fin = date(2023, 5, 28), max(date.fromisoformat(encs[-1]['publicado']) if encs else date.today(), date.today())
    partidos = [p for p in r['orden'] if (r['med'].get(p) or r['res'].get(p, (0,))[0]) >= 3][:7]
    top = max([v for x in encs for k, v in x['voto'].items() if k in partidos] + [r['res'][p][0] for p in partidos if p in r['res']] + [10])
    top = (int(top / 10) + 1) * 10
    X = lambda d: I + (W - I - D) * ((d - ini).days / max(1, (fin - ini).days))
    Y = lambda v: A + (H - A - B) * (1 - v / top)
    s = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Voto de cada partido en cada encuesta desde 2023">'
    for v in range(0, top + 1, 10):
        s += f'<line x1="{I}" x2="{W - D}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--grid)"/><text x="{I - 6}" y="{Y(v) + 4:.1f}" text-anchor="end">{v}</text>'
    for a in range(2024, fin.year + 1):
        x = X(date(a, 1, 1))
        s += f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{A}" y2="{H - B}" stroke="var(--grid)"/><text x="{x:.1f}" y="{H - 8}" text-anchor="middle">{a}</text>'
    s += f'<text x="{I}" y="{H - 8}" text-anchor="start">2023</text>'
    for p in partidos:
        col = color(p, encs)
        if p in r['res']:
            s += f'<rect x="{I - 4}" y="{Y(r["res"][p][0]) - 4:.1f}" width="8" height="8" fill="{col}"><title>{e(NOMBRE.get(p, p))} en 2023: {pc(r["res"][p][0])}</title></rect>'
        for x in encs:
            if p in x['voto']:
                op = '.35' if x['interna'] or x['parcial'] else '.9'
                s += (f'<circle cx="{X(date.fromisoformat(x["publicado"])):.1f}" cy="{Y(x["voto"][p]):.1f}" r="4" fill="{col}" fill-opacity="{op}">'
                      f'<title>{e(NOMBRE.get(p, p))} {pc(x["voto"][p])} · {e(x["encuestadora"] or "sin firma")}, {dia(x["publicado"])}</title></circle>')
    s += '</svg>'
    ley = ''.join(f'<span><i class="sw" style="background:{color(p, encs)}"></i>{e(NOMBRE.get(p, p))}</span>' for p in partidos)
    return s, ley


def fila(x, partidos, slug):
    casa = e(x['encuestadora'] or 'Sin firma')
    cli = e(x['cliente']) if x['cliente'] else ''
    fuente = x['fuente_original'] or x['url']
    marca = ' <small class="int">sondeo de partido</small>' if x['interna'] else (f' <small class="int">{e(x["parcial"])}</small>' if x['parcial'] else '')
    celdas = ''
    for p in partidos:
        v = x['voto'].get(p)
        es = x['escanos'].get(p)
        es_t = '' if not es else (f'<small>{es[0]}</small>' if es[0] == es[1] else f'<small>{es[0]}-{es[1]}</small>')
        celdas += f'<td class="n">{num(v) if v is not None else "–"}{es_t}</td>'
    return (f'<tr><td class="fecha">{dia(x["publicado"])}</td><td><a href="{e(fuente)}" rel="noopener">{casa}</a>'
            f'{f"<span class=medio>{cli}</span>" if cli else ""}{marca}</td>{celdas}</tr>')


CSS = """<style>
.int{display:inline-block;font-family:var(--ui);font-size:.75rem;color:var(--muted);border:1px solid var(--rule);border-radius:4px;padding:0 .3rem;margin-left:.3rem}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(14rem,1fr));gap:.8rem;margin:1.2rem 0 2rem;font-family:var(--ui)}
.cards a{display:block;border:1px solid var(--rule);border-radius:8px;padding:.8rem .9rem;text-decoration:none;color:inherit;background:var(--surface)}
.cards a:hover{border-color:var(--acc)}
.cards b{display:block;font-size:1.05rem;margin-bottom:.3rem}
.cards .lid{display:flex;flex-wrap:wrap;align-items:center;gap:.3rem;font-size:.95rem}
.cards .lid i{width:12px;height:12px;border-radius:50%;display:inline-block;margin-left:.15rem}
.cards small{display:block;color:var(--muted);font-size:.82rem;margin-top:.3rem;line-height:1.35}
.barras{font-family:var(--ui);margin:1rem 0}
.barras .f{display:grid;grid-template-columns:9.5rem 1fr 6.4rem;align-items:center;gap:.5rem;margin:.35rem 0;font-size:.93rem}
.barras .b{position:relative;height:18px;background:var(--grid);border-radius:3px}
.barras .b i{position:absolute;left:0;top:0;bottom:0;border-radius:3px}
.barras .b s{position:absolute;top:-3px;bottom:-3px;width:2px;background:var(--fg);opacity:.55}
.barras .v{text-align:right;font-variant-numeric:tabular-nums}
.barras .v small{display:block;color:var(--muted);font-size:.78rem}
@media (max-width:520px){.barras .f{grid-template-columns:6.8rem 1fr 5.6rem}}
.no-vota{font-family:var(--ui);font-size:.95rem}
</style>"""


def barras(r, encs):
    out = '<div class="barras">'
    top = max([v for v in r['med'].values() if v] + [r['res'][p][0] for p in r['res']] + [1])
    for p in r['orden']:
        m, rs = r['med'].get(p), r['res'].get(p)
        if (m or 0) < 1 and (not rs or rs[0] < 1):
            continue
        ancho = (m or 0) / top * 100
        marca = f'<s style="left:{rs[0] / top * 100:.1f}%" title="2023: {pc(rs[0])}"></s>' if rs else ''
        out += (f'<div class="f"><span>{e(NOMBRE.get(p, p))}</span><span class="b"><i style="width:{ancho:.1f}%;background:{color(p, encs)}"></i>{marca}</span>'
                f'<span class="v">{pc(m) if m is not None else "–"}<small>{"2023: " + pc(rs[0]) if rs else "no se presentó"}</small></span></div>')
    return out + '</div>'


# Piezas del 23-M (resultados de las municipales de 2023) que se enlazan desde cada comunidad:
# las de provincia donde hay diputación de régimen común; si no, la de la capital (o las dos de Canarias).
PIEZAS_23M = {'asturias': ['oviedo'], 'illes-balears': ['palma'], 'canarias': ['las-palmas-de-gran-canaria', 'santa-cruz-de-tenerife'],
              'cantabria': ['santander'], 'castilla-la-mancha': ['provincia-albacete', 'provincia-ciudad-real', 'provincia-cuenca',
              'provincia-guadalajara', 'provincia-toledo'], 'comunitat-valenciana': ['provincia-alicante', 'provincia-castellon',
              'provincia-valencia'], 'comunidad-de-madrid': ['madrid'], 'region-de-murcia': ['murcia'], 'navarra': ['pamplona'],
              'la-rioja': ['logrono'], 'ceuta': ['ceuta'], 'melilla': ['melilla']}


def titular_pieza(ruta):
    """Titular (H1) de una pieza de Actualidad ya publicada, o None si no existe."""
    f = RAIZ / 'actualidad' / ruta / 'index.html'
    if not f.exists():
        return None
    m = re.search(r'<h1[^>]*>(.*?)</h1>', f.read_text(encoding='utf-8'), re.S)
    return html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else None


def enlaces_23m(slug, prefijo):
    """<li> de «Sigue leyendo» con las piezas del 23-M de la comunidad."""
    out = []
    if (RAIZ / 'elecciones/autonomicas-2027' / slug / 'index.html').exists():   # página «Elecciones <comunidad> 2027»
        out.append(f'<li><a href="{prefijo}elecciones/autonomicas-2027/{slug}/"><span class="kicker">Elecciones de 2027</span>'
                   f'<b>Quién se presenta, encuestas y resultado de 2023</b></a></li>')
    for s in PIEZAS_23M.get(slug, []):
        ruta = f'{s}-municipales-23m'
        tit = titular_pieza(ruta)
        if tit:
            out.append(f'<li><a href="{prefijo}actualidad/{ruta}/"><span class="kicker">Municipales 2023</span><b>{e(tit)}</b></a></li>')
    return ''.join(out)


def pagina_ccaa(slug, cc, r, hoy, actual, momento, vecinas):
    nombre = cc['nombre']
    url = f'{URL}{slug}/'
    titulo = f'Encuestas elecciones {nombre} 2027'
    h1 = f'Encuestas de las elecciones autonómicas {de(slug, nombre)} de 2027'
    desc = (f'Todas las encuestas de las elecciones a {PARLAMENTO[slug]} del 23 de mayo de 2027, con su fuente original, '
            f'la mediana de las recientes y el resultado de 2023.')
    encs = r['encs']
    p1 = frase(cc, r)
    partidos_tabla = [p for p in r['orden'] if (r['med'].get(p) or 0) >= 1 or (p in r['res'] and r['res'][p][0] >= 3)][:8]
    filas = ''.join(fila(x, partidos_tabla, slug) for x in reversed(encs))
    cab = ''.join(f'<th class="n"><i class="pt" style="background:{color(p, encs)}"></i>{e(NOMBRE.get(p, p))}</th>' for p in partidos_tabla)
    fila23 = ('<tr class="mayoria"><td class="fecha">28 may 2023</td><td><b>Resultado</b></td>'
              + ''.join(f'<td class="n"><b>{num(r["res"][p][0]) if p in r["res"] else "–"}</b>{f"<small>{r["res"][p][1]}</small>" if p in r["res"] else ""}</td>' for p in partidos_tabla) + '</tr>')
    svg, ley = svg_evolucion(r, encs) if encs else ('', '')
    n_int = sum(1 for x in encs if x['interna'])
    hist, mapa = PIEZAS[slug]
    faq = [(f'¿Cuándo son las elecciones autonómicas {de(slug, nombre)}?',
            f'El 23 de mayo de 2027, cuarto domingo de mayo, el mismo día que las municipales en toda España. Se eligen los {ESCANOS_2027.get(slug, (cc["escanos"], cc["mayoria"]))[0]} escaños de {PARLAMENTO[slug]}; la mayoría absoluta está en {ESCANOS_2027.get(slug, (cc["escanos"], cc["mayoria"]))[1]}.'),
           (f'¿Quién ganaría las elecciones en {con_art(slug, nombre)} según las encuestas?', p1),
           ('¿Qué encuestas entran en la mediana?',
            f'La más reciente de cada empresa publicada en los últimos doce meses. No entran los sondeos encargados por un partido ({n_int} de las {len(encs)} encuestas de esta página lo son) '
            'ni las que miden una sola isla o circunscripción. Aparecen en la tabla, marcados, pero no cuentan.'),
           ('¿De dónde salen las encuestas?',
            'Las localiza Electográfica, que recoge las encuestas publicadas en prensa con su ficha técnica. Cada fila enlaza a la publicación original. La página se revisa cada día.'),
           (f'¿Cuántos votos y escaños sacó cada partido en {con_art(slug, nombre)} en 2023?',
            '; '.join(f'{NOMBRE.get(p, p)}, {pc(v[0], 2)} y {v[1]} escaño{"s" if v[1] != 1 else ""}' for p, v in r['res'].items()) + '.')]
    jsonld = [{'@context': 'https://schema.org', '@type': 'AnalysisNewsArticle', '@id': url + '#articulo', 'headline': h1, 'description': desc,
               'url': url, 'mainEntityOfPage': url, 'inLanguage': 'es', 'datePublished': PUBLICADO, 'dateModified': momento,
               'image': [f'{c.BASE}/img/compartir/encuestas.jpg'],
               'about': [{'@type': 'Thing', 'name': f'Elecciones autonómicas de {nombre} de 2027'}, {'@type': 'AdministrativeArea', 'name': nombre}],
               'author': {'@type': 'Person', 'name': c.AUTOR, 'url': c.BASE + '/sobre-mi.html'}, 'publisher': c.MEDIO, 'isAccessibleForFree': True},
              {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                  {'@type': 'ListItem', 'position': 1, 'name': 'Encuestas', 'item': f'{c.BASE}/encuestas/'},
                  {'@type': 'ListItem', 'position': 2, 'name': 'Autonómicas 2027', 'item': URL},
                  {'@type': 'ListItem', 'position': 3, 'name': nombre, 'item': url}]},
              {'@context': 'https://schema.org', '@type': 'FAQPage', '@id': url + '#preguntas', 'inLanguage': 'es',
               'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]
    cuerpo = f"""<main>
<p class="kicker"><a href="../../">Encuestas</a> · <a href="../">Autonómicas 2027</a></p>
<h1 data-miga="{e(nombre)}">{e(h1)}</h1>
<p class="dek">Las encuestas publicadas desde las elecciones de 2023, cada una con su fuente, frente al resultado de entonces. {e(con_art(slug, nombre)[0].upper() + con_art(slug, nombre)[1:])} vota el 23 de mayo de 2027.</p>
<p class="firma">Por <a href="../../../sobre-mi.html">{c.AUTOR}</a> · Actualizado el <time datetime="{momento}">{actual}</time></p>
<p data-tipo="dato">{e(p1)}</p>
<figure><figcaption><span class="t">Mediana de las encuestas del último año y resultado de 2023</span><span class="s">La barra es la mediana; la raya vertical, el resultado de 2023.</span></figcaption>
{barras(r, encs)}</figure>
{f'<figure><figcaption><span class="t">Cada encuesta desde 2023</span><span class="s">Un punto por partido y encuesta; el cuadrado de la izquierda es el resultado de 2023. Los sondeos de partido, más claros.</span></figcaption><div class="chart">{svg}</div><div class="legend">{ley}</div></figure>' if svg else ''}
<h2>Todas las encuestas {e(de(slug, nombre))} desde 2023</h2>
<p class="src">Voto en %; debajo, escaños. Pulsa en la encuestadora para ir a la publicación original.</p>
<div class="tbl"><table><thead><tr><th>Publicada</th><th>Encuestadora y medio</th>{cab}</tr></thead><tbody>{filas}{fila23}</tbody></table></div>
<p class="src">Fuente: <a href="https://www.electografica.com">Electográfica</a> y la publicación original de cada encuesta. Resultado de 2023: porcentaje sobre voto válido.</p>
<h2>Preguntas frecuentes</h2>
<div class="faq">{''.join(f'<details><summary><h3>{e(q)}</h3></summary><p>{e(a)}</p></details>' for q, a in faq)}</div>
<h2>Las otras comunidades que votan en mayo de 2027</h2>
<ul class="casas">{''.join(f'<li><a href="../{s}/">{e(n)}</a></li>' for s, n in vecinas)}</ul>
<h2>Sigue leyendo</h2><ul class="sigue">{enlaces_23m(slug, "../../../")}<li><a href="../../../actualidad/{hist}-historia-electoral/"><span class="kicker">Las comunidades en las urnas</span><b>Toda la historia electoral {e(de(slug, nombre))}</b></a></li><li><a href="../../../actualidad/mapa-electoral-{mapa}-29n/"><span class="kicker">29N</span><b>El mapa electoral {e(de(slug, nombre) if mapa != "ceuta-melilla" else "de Ceuta y Melilla")} en las generales de 2026</b></a></li><li><a href="../"><span class="kicker">Autonómicas 2027</span><b>Las encuestas de las doce elecciones del 23 de mayo</b></a></li></ul>
<footer>Mapa Electoral · Datos con licencia <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> · <a href="../../../atlas/politica-editorial/">Política editorial</a></footer>
</main>"""
    estilos = c.ESTILOS + CSS + '<style>.casas{columns:2;font-family:var(--ui);font-size:.95rem;padding-left:1.1rem}@media (max-width:520px){.casas{columns:1}}</style>'
    pag = (c.cabecera(titulo, desc, url, f'{c.BASE}/img/compartir/encuestas.jpg', jsonld)
           .replace('<title>' + e(titulo) + '</title>', '<title>' + e(titulo + ' · Mapa Electoral') + '</title>', 1)
           + estilos + c.CSS_SITIO + '\n</head>\n<body>\n' + c.nav('../../../', 'Encuestas') + '\n' + cuerpo + '\n</body>\n</html>\n')
    return c.fechas_meta(pag, PUBLICADO, momento)


NO_VOTAN = [('Andalucía', 'votó el 17 de mayo de 2026'), ('Aragón', 'adelantó al 8 de febrero de 2026 y su legislatura dura cuatro años'),
            ('Castilla y León', 'votó en marzo de 2026'), ('Extremadura', 'adelantó al 21 de diciembre de 2025; vuelve a votar en 2029'),
            ('Cataluña', 'votó en 2024'), ('Galicia', 'votó en 2024'), ('País Vasco', 'votó en 2024')]


def pagina_general(datos, res, hoy, actual, momento):
    titulo = 'Encuestas elecciones autonómicas 2027'
    h1 = 'Encuestas de las elecciones autonómicas de 2027, comunidad a comunidad'
    desc = ('Todas las encuestas de las autonómicas del 23 de mayo de 2027 en las diez comunidades que votan, Ceuta y Melilla: '
            'quién va primero en cada una, con la fuente original.')
    tarjetas = ''
    total = sum(len(r['encs']) for r in res.values())
    for slug, cc in datos['ccaa'].items():
        r = res[slug]
        lider = next((p for p in r['orden'] if r['med'].get(p) is not None), None)
        if lider:
            dos = [p for p in r['orden'] if r['med'].get(p) is not None][:2]
            l = ('<span class="lid">' + ' · '.join(f'<i style="background:{color(p, r["encs"])}"></i>{e(NOMBRE.get(p, p))} {pc(r["med"][p])}' for p in dos) + '</span>'
                 f'<small>Mediana de {len(r["base"])} encuesta{"s" if len(r["base"]) != 1 else ""} del último año. En 2023, '
                 + ', '.join(f'{e(NOMBRE.get(p, p))} {pc(r["res"][p][0])}' for p in dos if p in r['res']) + '.</small>')
        else:
            g = max(r['res'], key=lambda p: r['res'][p][0])
            l = (f'<small>Ninguna encuesta independiente en el último año. En 2023 ganó {e(NOMBRE.get(g, g))} con el {pc(r["res"][g][0])}.</small>')
        ult = r['encs'][-1]['publicado'] if r['encs'] else ''
        tarjetas += (f'<a href="{slug}/"><b>{e(cc["nombre"])}</b>{l}<small>{len(r["encs"])} encuestas desde 2023'
                     f'{", la última del " + dia(ult) if ult else ""}.</small></a>')
    faq = [('¿Cuándo son las próximas elecciones autonómicas?',
            'El 23 de mayo de 2027, cuarto domingo de mayo, junto con las municipales. Votan diez comunidades: Asturias, Illes Balears, Canarias, Cantabria, '
            'Castilla-La Mancha, Comunitat Valenciana, Comunidad de Madrid, Región de Murcia, Navarra y La Rioja, además de las asambleas de Ceuta y Melilla.'),
           ('¿Por qué no votan todas las comunidades?',
            'Siete comunidades tienen ya su propio calendario: ' + '; '.join(f'{n} {t}' for n, t in NO_VOTAN) + '.'),
           ('¿Qué encuestas entran en la mediana de cada comunidad?',
            'La más reciente de cada empresa publicada en los últimos doce meses, sin los sondeos encargados por un partido. Con pocas encuestas, la mediana es casi un dato aislado: cada página dice cuántas hay.'),
           ('¿De dónde salen las encuestas?', 'Las localiza Electográfica, con su ficha técnica; cada encuesta enlaza a la publicación original. La página se revisa cada día.')]
    jsonld = [{'@context': 'https://schema.org', '@type': 'AnalysisNewsArticle', '@id': URL + '#articulo', 'headline': h1, 'description': desc,
               'url': URL, 'mainEntityOfPage': URL, 'inLanguage': 'es', 'datePublished': PUBLICADO, 'dateModified': momento,
               'image': [f'{c.BASE}/img/compartir/encuestas.jpg'], 'about': [{'@type': 'Thing', 'name': 'Elecciones autonómicas de España de 2027'}],
               'author': {'@type': 'Person', 'name': c.AUTOR, 'url': c.BASE + '/sobre-mi.html'}, 'publisher': c.MEDIO, 'isAccessibleForFree': True},
              {'@context': 'https://schema.org', '@type': 'FAQPage', '@id': URL + '#preguntas', 'inLanguage': 'es',
               'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]
    cuerpo = f"""<main>
<p class="kicker"><a href="../">Encuestas</a> · Autonómicas 2027</p>
<h1 data-miga="Autonómicas 2027">{e(h1)}</h1>
<p class="dek">Diez comunidades, Ceuta y Melilla eligen parlamento el 23 de mayo de 2027, el mismo día que todos los ayuntamientos. Estas son las {total} encuestas publicadas desde las elecciones de 2023, comunidad a comunidad.</p>
<p class="firma">Por <a href="../../sobre-mi.html">{c.AUTOR}</a> · Actualizado el <time datetime="{momento}">{actual}</time></p>
<p data-tipo="contexto">Cada tarjeta da el partido que va primero en la mediana de las encuestas del último año (la más reciente de cada empresa, sin los sondeos que encarga un partido) y su resultado de 2023. Hay comunidades con muchas encuestas, como la Comunitat Valenciana o Murcia, y otras con una o dos en todo el año: la página de cada una lo dice.</p>
<div class="cards">{tarjetas}</div>
<h2>Las que no votan en mayo</h2>
<ul class="no-vota">{''.join(f'<li><b>{e(n)}</b>: {e(t)}.</li>' for n, t in NO_VOTAN)}</ul>
<h2>Preguntas frecuentes</h2>
<div class="faq">{''.join(f'<details><summary><h3>{e(q)}</h3></summary><p>{e(a)}</p></details>' for q, a in faq)}</div>
<h2>Sigue leyendo</h2><ul class="sigue"><li><a href="../"><span class="kicker">Encuestas</span><b>Las encuestas de las elecciones generales</b></a></li><li><a href="../../actualidad/#comunidades"><span class="kicker">Historia</span><b>Las comunidades en las urnas: la historia electoral de cada una</b></a></li></ul>
<footer>Mapa Electoral · Datos con licencia <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> · <a href="../../atlas/politica-editorial/">Política editorial</a></footer>
</main>"""
    pag = (c.cabecera(titulo, desc, URL, f'{c.BASE}/img/compartir/encuestas.jpg', jsonld)
           .replace('<title>' + e(titulo) + '</title>', '<title>' + e(titulo + ' · Mapa Electoral') + '</title>', 1)
           + c.ESTILOS + CSS + c.CSS_SITIO + '\n</head>\n<body>\n' + c.nav('../../', 'Encuestas') + '\n' + cuerpo + '\n</body>\n</html>\n')
    return c.fechas_meta(pag, PUBLICADO, momento)


def sitemap(rutas, momento):
    """Añade las páginas a encuestas/sitemap.xml (lo escribe construir.py; aquí se quitan las viejas y se ponen las nuevas)."""
    f = RAIZ / 'encuestas/sitemap.xml'
    t = f.read_text(encoding='utf-8')
    t = re.sub(rf'  <url><loc>{re.escape(URL)}[^<]*</loc>(<lastmod>[^<]*</lastmod>)?</url>\n', '', t)
    nuevas = ''.join(f'  <url><loc>{URL}{r}</loc><lastmod>{momento[:10]}</lastmod></url>\n' for r in rutas)
    f.write_text(t.replace('</urlset>', nuevas + '</urlset>'), encoding='utf-8')


def main():
    datos = json.loads(DATOS.read_text(encoding='utf-8'))
    hoy = datetime.now(ZoneInfo('Europe/Madrid')).date()
    for slug, cc in datos['ccaa'].items():
        cc['slug'] = slug
    res = {slug: resumen(slug, cc, hoy) for slug, cc in datos['ccaa'].items()}
    # «Actualizado»: la fecha de la encuesta más reciente (no cambia la página si no hay encuesta nueva)
    ultima = max(x['publicado'] for r in res.values() for x in r['encs'])
    momento, actual = ultima, c.fecha_larga(ultima)
    SALIDA.mkdir(parents=True, exist_ok=True)
    nombres = [(s, cc['nombre']) for s, cc in datos['ccaa'].items()]
    for slug, cc in datos['ccaa'].items():
        mom = max([x['publicado'] for x in res[slug]['encs']] + [PUBLICADO])
        (SALIDA / slug).mkdir(exist_ok=True)
        (SALIDA / slug / 'index.html').write_text(
            pagina_ccaa(slug, cc, res[slug], hoy, c.fecha_larga(mom), mom, [x for x in nombres if x[0] != slug]), encoding='utf-8')
    momento = max(momento, PUBLICADO)
    (SALIDA / 'index.html').write_text(pagina_general(datos, res, hoy, c.fecha_larga(momento), momento), encoding='utf-8')
    sitemap([''] + [f'{s}/' for s, _ in nombres], momento)
    for slug, r in res.items():
        lider = next((p for p in r['orden'] if r['med'].get(p) is not None), '-')
        print(f'{slug}: {len(r["encs"])} encuestas, {len(r["base"])} en la mediana; primero {lider} {r["med"].get(lider, "")}')


if __name__ == '__main__':
    main()
