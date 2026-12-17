"""Genera /encuestas/municipales-2027/: las encuestas de las elecciones municipales del 23 de mayo de 2027 en las capitales.

Una página general y una por cada capital con alguna encuesta publicada desde las elecciones de 2023, con su fuente
original, la mediana de las del último año y el resultado de 2023 como referencia.

Lee previsiones/datos/encuestas/municipales_2027.json, que descarga previsiones/src/municipales_2027.py desde
Electográfica. El workflow «Encuestas municipales 2027» ejecuta los dos cada semana y publica solo si cambia algo.

Título, H1 y descripción de cada página son fijos (no dependen de las cifras), como en /encuestas/autonomicas-2027/.
Reutiliza la mediana, los gráficos y los estilos de encuestas/src/autonomicas.py.

Uso, desde la raíz:  python3 encuestas/src/municipales.py
"""
import html, importlib.util, json, pathlib, re, statistics, sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

sys.dont_write_bytecode = True
RAIZ = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location('encuestas_autonomicas', RAIZ / 'encuestas/src/autonomicas.py')
a = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a)   # mediana, gráficos, estilos y cabecera comunes con las autonómicas
c = a.c

DATOS = RAIZ / 'previsiones/datos/encuestas/municipales_2027.json'
RUTA = 'municipales-2027'
SALIDA = RAIZ / 'encuestas' / RUTA
URL = f'{c.BASE}/encuestas/{RUTA}/'
PUBLICADO = '2026-12-05'
VENTANA = 365
e = html.escape
pc, num, dia = a.pc, a.num, a.dia

# Resultado de 2023 (28-5-2023): porcentaje sobre voto válido y concejales. Es la referencia que Electográfica pone al lado
# de cada encuesta (igual en todas las de cada ciudad); cotejado el 4-12-2026 contra los votos de 2023 por municipio del
# mapa (PP, PSOE y Vox difieren solo por el voto en blanco) y, en concejales, contra el total del pleno y Wikipedia
# (Palma, Bilbao y Las Palmas, donde la tabla de Electográfica era dudosa). Bilbao y Las Palmas añaden el partido que
# Electográfica no pone: Elkarrekin Podemos (7,97 %, 2) y Unidas Sí Podemos (5,36 %, 1).
RES_2023 = {
    'a-coruna': {'PP': (36.5, 12), 'PSdeG-PSOE': (31.4, 11), 'BNG': (13.7, 4), 'MAREA': (4.9, 0), 'POR CORUÑA': (4.2, 0), 'VOX': (3.9, 0)},
    'alicante': {'PP': (40.7, 14), 'PSOE': (25.9, 8), 'VOX': (14.3, 4), 'COMPROMÍS': (7.4, 2), 'PODEM-EUPV': (5.0, 1), 'CS': (3.2, 0)},
    'badajoz': {'PP': (44.4, 14), 'PSOE': (31.6, 10), 'VOX': (10.2, 3), 'PODEMOS-IU-AV': (4.1, 0)},
    'barcelona': {'JUNTS': (22.5, 11), 'PSC-CP': (19.8, 10), 'BCOMÚ-C': (19.8, 9), 'ERC-AM': (11.2, 5), 'PP': (9.2, 4), 'VOX': (5.7, 2), 'CUP-AMUNT': (3.8, 0)},
    'bilbao': {'EAJ-PNV': (36.6, 12), 'EH BILDU': (18.9, 6), 'PSE-EE': (16.4, 5), 'PP': (12.1, 4), 'PODEMOS-AV': (8.0, 2), 'VOX': (3.4, 0)},
    'cadiz': {'PP': (40.1, 14), 'PSOE': (20.0, 7), 'AIG': (19.6, 6), 'VOX': (4.6, 0), 'AHORA CÁDIZ': (3.8, 0)},
    'castellon': {'PP': (35.9, 11), 'PSOE': (28.3, 9), 'VOX': (13.4, 4), 'COMPROMÍS': (11.9, 3), 'PODEM-EUPV': (3.4, 0), 'SOM CS': (2.6, 0)},
    'ciudad-real': {'PP': (39.7, 11), 'PSOE': (34.5, 9), 'VOX': (14.4, 4), 'CS': (5.0, 1), 'UNIDAS-IU-PODEMOS': (4.9, 0)},
    'cuenca': {'PSOE': (35.0, 10), 'PP': (31.7, 9), 'CNU': (8.4, 2), 'VOX': (8.0, 2), 'PODEMOS-IU-EQUO': (8.0, 2), '+CU-EV': (3.6, 0)},
    'guadalajara': {'PSOE': (40.4, 11), 'PP': (31.5, 9), 'VOX': (15.8, 4), 'AIKE': (5.2, 1), 'UNIDAS-PODEMOS-IU-AV': (3.4, 0)},
    'huesca': {'PP': (36.1, 12), 'PSOE': (28.3, 10), 'VOX': (10.5, 3), 'PODEMOS-AV': (4.7, 0), 'CH': (4.5, 0), 'CHA': (4.4, 0)},
    'las-palmas-de-gran-canaria': {'PSOE': (33.1, 12), 'PP': (27.2, 9), 'VOX': (11.3, 4), 'NC-FAC': (6.1, 2), 'USP': (5.4, 1), 'CCa': (5.2, 1)},
    'leon': {'PSOE': (35.3, 11), 'PP': (29.0, 9), 'UPL': (19.1, 5), 'VOX': (8.9, 2), 'PODEMOS-IU': (3.4, 0)},
    'logrono': {'PP': (43.7, 14), 'PSOE': (31.1, 9), 'VOX': (7.8, 2), 'PODEMOS-IU': (5.1, 1), 'PR+EV': (5.1, 1)},
    'lugo': {'PP': (43.6, 12), 'PSdeG-PSOE': (27.7, 8), 'BNG': (19.9, 5), 'CS': (2.7, 0), 'VOX': (2.3, 0)},
    'madrid': {'PP': (44.5, 29), 'MM-VQ': (19.1, 12), 'PSOE': (16.8, 11), 'VOX': (9.1, 5), 'PODEMOS-IU-AV': (4.9, 0), 'CS': (2.9, 0)},
    'ourense': {'DO': (33.7, 10), 'PP': (25.0, 7), 'PSdeG-PSOE': (19.3, 6), 'BNG': (15.7, 4), 'VOX': (1.8, 0)},
    'palma': {'PP': (32.2, 11), 'PSOE': (24.9, 8), 'VOX': (20.5, 6), 'MÉS': (9.3, 3), 'PODEM-EUIB': (5.1, 1), 'EL PI': (2.3, 0)},
    'pamplona': {'UPN': (30.3, 9), 'EH BILDU': (27.4, 8), 'PSOE': (15.6, 5), 'PP': (8.4, 2), 'GBAI': (7.6, 2), 'CONTIGO-ZUREKIN': (5.2, 1), 'VOX': (2.9, 0)},
    'pontevedra': {'PP': (38.9, 11), 'BNG': (31.4, 9), 'PSdeG-PSOE': (17.7, 5)},
    'santa-cruz-de-tenerife': {'PSOE': (30.2, 10), 'CCa': (28.9, 9), 'PP': (16.1, 5), 'VOX': (8.8, 3), 'USP': (4.5, 0), 'DVC': (3.6, 0)},
    'santiago-de-compostela': {'PP': (37.7, 11), 'BNG': (23.6, 6), 'PSdeG-PSOE': (21.7, 6), 'CA': (9.2, 2)},
    'sevilla': {'PP': (41.2, 14), 'PSOE': (34.2, 12), 'VOX': (8.9, 3), 'PODEMOS-IU': (7.1, 2), 'ADELANTE ANDALUCÍA': (3.7, 0)},
    'teruel': {'PP': (41.9, 11), 'EXISTE': (20.4, 5), 'PSOE': (13.3, 3), 'VOX': (10.7, 2), 'GANAR': (4.6, 0), 'CHA': (2.5, 0)},
    'toledo': {'PSOE': (38.8, 11), 'PP': (31.9, 9), 'VOX': (13.7, 4), 'UNIDAS-IU-PODEMOS': (6.3, 1), 'PRIMERO TOLEDO': (4.6, 0)},
    'valencia': {'PP': (36.6, 13), 'COMPROMÍS': (24.0, 9), 'PSOE': (19.0, 7), 'VOX': (12.7, 4), 'PODEM-EUPV': (2.3, 0), 'CS': (2.3, 0)},
    'valladolid': {'PSOE': (36.7, 11), 'PP': (36.2, 11), 'VOX': (11.7, 3), 'VTLP': (9.0, 2)},
    'vitoria-gasteiz': {'EH BILDU': (22.8, 7), 'PSE-EE': (21.9, 6), 'PP': (20.1, 6), 'EAJ-PNV': (19.7, 6), 'ELKARREKIN': (7.1, 2), 'VOX': (3.9, 0)},
    'zaragoza': {'PP': (37.9, 15), 'PSOE': (26.4, 10), 'VOX': (12.4, 4), 'ZGZ': (5.8, 2), 'CHA': (4.7, 0), 'PODEMOS-AV': (4.5, 0)},
}
# Concejales en 2027 cuando cambian: el pleno crece con la población (art. 179 de la LOREG). Lo indica Electográfica en
# sus fichas; se comprobará con las cifras de población que fije la convocatoria.
CRECE = {'barcelona': (43, 22), 'lugo': (27, 14), 'madrid': (59, 30), 'santiago-de-compostela': (27, 14), 'sevilla': (33, 17), 'valladolid': (29, 15), 'zaragoza': (33, 17)}
# Siglas que son la misma candidatura con otro nombre según la encuesta
EQUIV = {
    'barcelona': {'CAT-JUNTS+': 'JUNTS', 'PSC': 'PSC-CP', 'BCOMÚ': 'BCOMÚ-C', 'ERC': 'ERC-AM', 'CUP': 'CUP-AMUNT'},
    'valencia': {'UP-EUPV': 'PODEM-EUPV'},
    'palma': {'EUIB-UNIDAS PODEMOS': 'PODEM-EUIB', 'PODEM-EUIB': 'PODEM-EUIB'},
    'sevilla': {'ADELANTE': 'ADELANTE ANDALUCÍA'},
    'las-palmas-de-gran-canaria': {'NC-BC': 'NC-FAC'},
    'santa-cruz-de-tenerife': {'CC': 'CCa'},
}
NOMBRE = dict(a.NOMBRE)
NOMBRE.update({
    'PSdeG-PSOE': 'PSOE', 'PSC-CP': 'PSC', 'PSE-EE': 'PSE-EE (PSOE)', 'BNG': 'BNG', 'MAREA': 'Marea Atlántica', 'POR CORUÑA': 'Por Coruña',
    'COMPROMÍS': 'Compromís', 'PODEM-EUPV': 'Podem-EUPV', 'PODEMOS-IU-AV': 'Podemos-IU', 'JUNTS': 'Junts', 'BCOMÚ-C': 'Barcelona en Comú',
    'ERC-AM': 'ERC', 'CUP-AMUNT': 'CUP', 'ALIANÇA.CAT': 'Aliança Catalana', 'EAJ-PNV': 'PNV', 'EH BILDU': 'EH Bildu',
    'PODEMOS-AV': 'Podemos', 'AIG': 'Adelante Izquierda Gaditana', 'AHORA CÁDIZ': 'Ahora Cádiz', 'SOM CS': 'Som Castelló',
    'UNIDAS-IU-PODEMOS': 'IU-Podemos', 'CNU': 'Cuenca Nos Une', 'PODEMOS-IU-EQUO': 'Cuenca en Marcha (IU-Podemos)', '+CU-EV': '+Cuenca Ahora',
    'AIKE': 'Aike', 'UNIDAS-PODEMOS-IU-AV': 'Podemos-IU', 'CH': 'Cambiar Huesca', 'CHA': 'CHA', 'NC-FAC': 'Nueva Canarias',
    'USP': 'Unidas Sí Podemos', 'CCa': 'Coalición Canaria', '1ºCAN': 'Primero Canarias', 'UPL': 'UPL', 'PODEMOS-IU': 'Podemos-IU',
    'PR+EV': 'Partido Riojano', 'DO': 'Democracia Ourensana', 'MÉS': 'Més per Palma', 'PODEM-EUIB': 'Podemos-EUIB', 'EL PI': 'El Pi',
    'GBAI': 'Geroa Bai', 'DVC': 'Drago Canarias', 'CA': 'Compostela Aberta', 'ADELANTE ANDALUCÍA': 'Adelante Andalucía',
    'EXISTE': 'Teruel Existe', 'GANAR': 'Ganar Teruel (IU)', 'PRIMERO TOLEDO': 'Primero Toledo', 'VTLP': 'Valladolid Toma la Palabra',
    'ELKARREKIN': 'Elkarrekin Podemos', 'ZGZ': 'Zaragoza en Común', 'MM-VQ': 'Más Madrid', 'SMR': 'Sumar', 'PAR': 'PAR',
})
COLOR = dict(a.COLOR)
COLOR.update({'PSdeG-PSOE': '#e30613', 'PSC-CP': '#e30613', 'PSE-EE': '#e30613', 'BNG': '#76b3dd', 'JUNTS': '#20c0b2',
              'ERC-AM': '#ffb232', 'BCOMÚ-C': '#c3113b', 'CUP-AMUNT': '#ffed00', 'ALIANÇA.CAT': '#0a4a7a', 'EAJ-PNV': '#008000',
              'EH BILDU': '#a5c400', 'PODEM-EUPV': '#6b2c87', 'PODEM-EUIB': '#6b2c87', 'PODEMOS-AV': '#6b2c87', 'PODEMOS-IU': '#6b2c87',
              'UNIDAS-IU-PODEMOS': '#6b2c87', 'UNIDAS-PODEMOS-IU-AV': '#6b2c87', 'ELKARREKIN': '#6b2c87', 'ZGZ': '#c6262e',
              'CHA': '#e3a100', 'DO': '#ffcc00', 'UPL': '#c8102e', 'EXISTE': '#1e7b3c', 'AIG': '#6ca439', 'VTLP': '#00ab91'})
# nombre de la ciudad como se busca (título) y con el que se escribe en el texto
EN_TITULO = {'valencia': 'Valencia', 'castellon': 'Castellón', 'alicante': 'Alicante', 'pamplona': 'Pamplona',
             'vitoria-gasteiz': 'Vitoria', 'las-palmas-de-gran-canaria': 'Las Palmas de Gran Canaria'}
FICHA = {'a-coruna': 'a-coruna/a-coruna', 'alicante': 'alicante/alacant-alicante', 'badajoz': 'badajoz/badajoz',
         'barcelona': 'barcelona/barcelona', 'bilbao': 'bizkaia/bilbao', 'cadiz': 'cadiz/cadiz', 'castellon': 'castellon/castello-de-la-plana',
         'ciudad-real': 'ciudad-real/ciudad-real', 'cuenca': 'cuenca/cuenca', 'guadalajara': 'guadalajara/guadalajara',
         'huesca': 'huesca/huesca', 'las-palmas-de-gran-canaria': 'las-palmas/las-palmas-de-gran-canaria', 'leon': 'leon/leon',
         'logrono': 'la-rioja/logrono', 'lugo': 'lugo/lugo', 'madrid': 'madrid/madrid', 'ourense': 'ourense/ourense',
         'palma': 'illes-balears/palma', 'pamplona': 'navarra/pamplona-iruna', 'pontevedra': 'pontevedra/pontevedra',
         'santa-cruz-de-tenerife': 'santa-cruz-de-tenerife/santa-cruz-de-tenerife', 'santiago-de-compostela': 'a-coruna/santiago-de-compostela',
         'sevilla': 'sevilla/sevilla', 'teruel': 'teruel/teruel', 'toledo': 'toledo/toledo', 'valencia': 'valencia/valencia',
         'valladolid': 'valladolid/valladolid', 'vitoria-gasteiz': 'alava/vitoria-gasteiz', 'zaragoza': 'zaragoza/zaragoza'}
NOMBRE_CASA = dict(a.NOMBRE_CASA, **{'celestetel': 'Celeste-Tel', 'ncreport': 'NC Report', 'gabinetecanariodeestudiosdemercadoyopiniónpública': 'Gabinete Canario',
                                     'data10-demoscopiayservicios': 'Data10', 'quadernasconsultoría': 'Quadernas'})
CON_EL = a.CON_EL | {'BNG', 'PNV', 'EAJ-PNV', 'PSdeG-PSOE', 'PSC-CP', 'PSE-EE', 'UPL', 'CHA', 'PAR'}
el = lambda p: ('el ' if p in CON_EL else '') + NOMBRE.get(p, p)
al = lambda p: ('al ' if p in CON_EL else 'a ') + NOMBRE.get(p, p)


def limpia(slug, enc):
    eq = EQUIV.get(slug, {})
    voto, esc = {}, {}
    for k, v in enc['voto'].items():
        voto[eq.get(k, k)] = voto.get(eq.get(k, k), 0) + v
    for k, v in enc['escanos'].items():
        esc[eq.get(k, k)] = v
    rangos = {eq.get(k, k): v.replace(' ', '') for k, v in enc.get('voto_texto', {}).items()}
    casa = NOMBRE_CASA.get(re.sub(r'\s+', '', enc['encuestadora']).lower(), enc['encuestadora'])
    return dict(enc, encuestadora=casa, voto=voto, escanos=esc, rangos=rangos, parcial='')


def resumen(slug, cc, hoy):
    encs = sorted((limpia(slug, x) for x in cc['encuestas']), key=lambda x: (x['publicado'], x['url']))
    desde = (hoy - timedelta(days=VENTANA)).isoformat()
    validas = [x for x in encs if x['publicado'] >= desde and not x['interna']]
    ultima_casa = {}
    for x in validas:
        ultima_casa[(x['encuestadora'] or x['url']).lower().replace(' ', '')] = x
    base = sorted(ultima_casa.values(), key=lambda x: x['publicado'])
    base_voto = [x for x in base if x['voto']]
    res = RES_2023[slug]
    partidos = list(res)
    for x in encs[-6:]:
        for k, v in sorted(x['voto'].items(), key=lambda kv: -kv[1]):
            if k not in partidos and v >= 3:
                partidos.append(k)
    med = {}
    for p in partidos:
        vals = [x['voto'][p] for x in base_voto if p in x['voto']]
        if vals and len(vals) * 2 >= len(base_voto):
            med[p] = round(statistics.median(vals), 1)
    orden = sorted(partidos, key=lambda p: -(med.get(p) if med.get(p) is not None else res.get(p, (0, 0))[0] / 100))
    total, mayoria = CRECE.get(slug, (sum(v[1] for v in res.values()), sum(v[1] for v in res.values()) // 2 + 1))
    rango = {}
    for p in orden:
        vs = [x['escanos'][p] for x in base if p in x['escanos']
              and sum(q for q, _ in x['escanos'].values()) <= total <= sum(r for _, r in x['escanos'].values())]
        if vs:
            rango[p] = (min(q for q, _ in vs), max(r for _, r in vs), len(vs))
    return {'encs': encs, 'base': base, 'base_voto': base_voto, 'med': med, 'orden': orden, 'rango': rango, 'res': res,
            'total': total, 'mayoria': mayoria}


def frase(cc, r):
    """Párrafo descriptivo: qué dicen las encuestas, sin causas."""
    nombre, base, med, res = cc['nombre'], r['base_voto'], r['med'], r['res']
    n = len(base)
    if not r['base']:
        ult = r['encs'][-1]
        return (f'En el último año no se ha publicado ninguna encuesta independiente de las municipales de {nombre}. La más reciente es de '
                f'{dia(ult["publicado"])} ({e(ult["encuestadora"] or "sin firma")}{", encargada por un partido" if ult["interna"] else ""}).')
    if not n:
        x = r['base'][-1]
        top = sorted(x['escanos'], key=lambda p: -x['escanos'][p][1])[0]
        q, s = x['escanos'][top]
        return (f'La única encuesta del último año, de {e(x["encuestadora"])} ({dia(x["publicado"])}), no da porcentajes: '
                f'reparte los concejales y da {al(top)} {q if q == s else f"entre {q} y {s}"} de {r["total"]}; la mayoría absoluta está en {r["mayoria"]}.')
    top = [p for p in r['orden'] if med.get(p) is not None][:2]
    p1, p2 = top[0], top[1] if len(top) > 1 else None
    quien = (f'{"La encuesta" if n == 1 else f"La mediana de las {n} encuestas"} publicada{"" if n == 1 else "s"} en el último año '
             f'(la más reciente de cada empresa, sin sondeos de partido)')
    if p2 and med[p1] == med[p2]:   # empate (Las Palmas: las dos con 26-27 %)
        rg = base[-1]['rangos'].get(p1) if n == 1 else None
        t = (f'{quien} deja empatados {al(p1)[2:] if al(p1).startswith("a ") else el(p1)} y {el(p2)}, con '
             f'{"entre " + rg.replace("/", " y ") + " %" if rg else "el " + pc(med[p1])} del voto cada uno. En 2023 ')
        t += ', '.join(f'{el(p)} sacó el {pc(res[p][0])}' for p in (p1, p2) if p in res) + '.'
        if n < 3:
            t += f' Con {"una sola encuesta" if n == 1 else "dos encuestas"}, es poco más que un dato aislado.'
        return t
    t = f'{quien} da {al(p1)} el {pc(med[p1])} del voto'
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
        q, s, k = rg
        t += (f' En concejales, {el(p1)} saca {q if q == s else f"entre {q} y {s}"} en '
              f'{"la encuesta que los publica" if k == 1 else f"las {k} encuestas que los publican"}; la mayoría absoluta está en {r["mayoria"]} de {r["total"]}.')
    if n < 3:
        t += f' Con {"una sola encuesta" if n == 1 else "dos encuestas"}, es poco más que un dato aislado.'
    return t


def fila(x, partidos):
    casa = e(x['encuestadora'] or 'Sin firma')
    cli = e(x['cliente']) if x['cliente'] and x['cliente'] not in ('No publicado', 'el') else ''
    fuente = x['fuente_original'] or x['url']
    marca = ' <small class="int">sondeo de partido</small>' if x['interna'] else ''
    celdas = ''
    for p in partidos:
        v, es = x['voto'].get(p), x['escanos'].get(p)
        es_t = '' if not es else (f'<small>{es[0]}</small>' if es[0] == es[1] else f'<small>{es[0]}-{es[1]}</small>')
        vt = x['rangos'].get(p, '').replace('/', '-') if p in x['rangos'] else (num(v) if v is not None else '–')
        celdas += f'<td class="n">{vt}{es_t}</td>'
    return (f'<tr><td class="fecha">{dia(x["publicado"])}</td><td><a href="{e(fuente)}" rel="noopener">{casa}</a>'
            f'{f"<span class=medio>{cli}</span>" if cli else ""}{marca}</td>{celdas}</tr>')


def color(p, encs):
    if p in COLOR:
        return COLOR[p]
    for x in reversed(encs):
        if p in x.get('color', {}):
            return x['color'][p]
    return '#9a9a9a'


def barras(r, encs):
    out = '<div class="barras">'
    top = max([v for v in r['med'].values() if v] + [r['res'][p][0] for p in r['res']] + [1])
    for p in r['orden']:
        m, rs = r['med'].get(p), r['res'].get(p)
        if (m or 0) < 1 and (not rs or rs[0] < 1):
            continue
        marca = f'<s style="left:{rs[0] / top * 100:.1f}%" title="2023: {pc(rs[0])}"></s>' if rs else ''
        out += (f'<div class="f"><span>{e(NOMBRE.get(p, p))}</span><span class="b"><i style="width:{(m or 0) / top * 100:.1f}%;background:{color(p, encs)}"></i>{marca}</span>'
                f'<span class="v">{pc(m) if m is not None else "–"}<small>{"2023: " + pc(rs[0]) if rs else "no se presentó"}</small></span></div>')
    return out + '</div>'


def svg_evolucion(r, encs):
    a.COLOR, a.NOMBRE = COLOR, NOMBRE     # los puntos usan los colores y nombres municipales
    encs_v = [x for x in encs if x['voto']]
    return a.svg_evolucion(r, encs_v) if encs_v else ('', '')


PIEZA_23M = {'castellon': 'castello'}   # slug de la pieza del 23-M cuando no coincide con el de la encuesta


def pieza_23m(slug):
    """<li> de «Sigue leyendo» con la pieza del 23-M (resultados de 2023) de la ciudad, si está publicada."""
    ruta = f'{PIEZA_23M.get(slug, slug)}-municipales-23m'
    tit = a.titular_pieza(ruta)
    return (f'<li><a href="../../../actualidad/{ruta}/"><span class="kicker">Municipales 2023</span><b>{e(tit)}</b></a></li>'
            if tit else '')


def pagina_ciudad(slug, cc, r, actual, momento, vecinas):
    nombre = cc['nombre']
    busca = EN_TITULO.get(slug, nombre)
    url = f'{URL}{slug}/'
    titulo = f'Encuestas elecciones municipales {busca} 2027'
    h1 = f'Encuestas de las elecciones municipales de {busca} de 2027'
    desc = (f'Todas las encuestas de las elecciones municipales de {busca} del 23 de mayo de 2027, con su fuente original, '
            f'la mediana de las recientes y el resultado de 2023.')
    encs = r['encs']
    p1 = frase(cc, r)
    partidos_tabla = [p for p in r['orden'] if (r['med'].get(p) or 0) >= 1 or (p in r['res'] and r['res'][p][0] >= 3)
                      or any(p in x['escanos'] and x['escanos'][p][1] > 0 for x in encs[-4:])][:8]
    filas = ''.join(fila(x, partidos_tabla) for x in reversed(encs))
    cab = ''.join(f'<th class="n"><i class="pt" style="background:{color(p, encs)}"></i>{e(NOMBRE.get(p, p))}</th>' for p in partidos_tabla)
    fila23 = ('<tr class="mayoria"><td class="fecha">28 may 2023</td><td><b>Resultado</b></td>'
              + ''.join(f'<td class="n"><b>{num(r["res"][p][0]) if p in r["res"] else "–"}</b>{f"<small>{r["res"][p][1]}</small>" if p in r["res"] else ""}</td>' for p in partidos_tabla) + '</tr>')
    svg, ley = svg_evolucion(r, encs)
    n_int = sum(1 for x in encs if x['interna'])
    ganador = max(r['res'], key=lambda p: r['res'][p][0])
    crece = (f' El pleno pasa de {sum(v[1] for v in r["res"].values())} a {r["total"]} concejales por el aumento de población, '
             f'así que la mayoría absoluta sube a {r["mayoria"]}.') if slug in CRECE else ''
    faq = [(f'¿Cuándo son las elecciones municipales en {busca}?',
            f'El 23 de mayo de 2027, cuarto domingo de mayo, el mismo día en toda España. Se eligen {r["total"]} concejales; '
            f'la mayoría absoluta está en {r["mayoria"]}.{crece}'),
           (f'¿Quién ganaría las elecciones municipales en {busca} según las encuestas?', p1),
           ('¿Qué encuestas entran en la mediana?',
            f'La más reciente de cada empresa publicada en los últimos doce meses, sin los sondeos encargados por un partido '
            f'({n_int} de las {len(encs)} encuestas de esta página lo son). Aparecen en la tabla, marcados, pero no cuentan. '
            'Cuando una encuesta da una horquilla de voto, cuenta su punto medio.'),
           ('¿De dónde salen las encuestas?',
            'Las localiza Electográfica, que recoge las encuestas publicadas en prensa con su ficha técnica. Cada fila enlaza a la '
            'publicación original. La página se revisa cada semana.'),
           (f'¿Qué votó {busca} en las municipales de 2023?',
            f'Ganó {el(ganador)}. ' + '; '.join(f'{NOMBRE.get(p, p)}, {pc(v[0])} y {v[1]} concejal{"es" if v[1] != 1 else ""}'
                                                for p, v in r['res'].items()) + '.')]
    jsonld = [{'@context': 'https://schema.org', '@type': 'AnalysisNewsArticle', '@id': url + '#articulo', 'headline': h1, 'description': desc,
               'url': url, 'mainEntityOfPage': url, 'inLanguage': 'es', 'datePublished': PUBLICADO, 'dateModified': momento,
               'image': [f'{c.BASE}/img/compartir/encuestas.jpg'],
               'about': [{'@type': 'Thing', 'name': f'Elecciones municipales de {busca} de 2027'}, {'@type': 'City', 'name': nombre}],
               'author': {'@type': 'Person', 'name': c.AUTOR, 'url': c.BASE + '/sobre-mi.html'}, 'publisher': c.MEDIO, 'isAccessibleForFree': True},
              {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                  {'@type': 'ListItem', 'position': 1, 'name': 'Encuestas', 'item': f'{c.BASE}/encuestas/'},
                  {'@type': 'ListItem', 'position': 2, 'name': 'Municipales 2027', 'item': URL},
                  {'@type': 'ListItem', 'position': 3, 'name': busca, 'item': url}]},
              {'@context': 'https://schema.org', '@type': 'FAQPage', '@id': url + '#preguntas', 'inLanguage': 'es',
               'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': t}} for q, t in faq]}]
    figura_barras = ('<figure><figcaption><span class="t">Mediana de las encuestas del último año y resultado de 2023</span>'
                     '<span class="s">La barra es la mediana; la raya vertical, el resultado de 2023.</span></figcaption>'
                     f'{barras(r, encs)}</figure>') if r['med'] else ''
    cuerpo = f"""<main>
<p class="kicker"><a href="../../">Encuestas</a> · <a href="../">Municipales 2027</a></p>
<h1 data-miga="{e(busca)}">{e(h1)}</h1>
<p class="dek">Las encuestas publicadas desde las elecciones de 2023, cada una con su fuente, frente al resultado de entonces. {e(nombre)} elige ayuntamiento el 23 de mayo de 2027.</p>
<p class="firma">Por <a href="../../../sobre-mi.html">{c.AUTOR}</a> · Actualizado el <time datetime="{momento}">{actual}</time></p>
<p data-tipo="dato">{e(p1)}</p>
{figura_barras}
{f'<figure><figcaption><span class="t">Cada encuesta desde 2023</span><span class="s">Un punto por partido y encuesta; el cuadrado de la izquierda es el resultado de 2023. Los sondeos de partido, más claros.</span></figcaption><div class="chart">{svg}</div><div class="legend">{ley}</div></figure>' if svg else ''}
<h2>Todas las encuestas de las municipales de {e(busca)} desde 2023</h2>
<p class="src">Voto en %; debajo, concejales. Pulsa en la encuestadora para ir a la publicación original.</p>
<div class="tbl"><table><thead><tr><th>Publicada</th><th>Encuestadora y medio</th>{cab}</tr></thead><tbody>{filas}{fila23}</tbody></table></div>
<p class="src">Fuente: <a href="https://www.electografica.com">Electográfica</a> y la publicación original de cada encuesta. Resultado de 2023: porcentaje sobre voto válido.</p>
<h2>Preguntas frecuentes</h2>
<div class="faq">{''.join(f'<details><summary><h3>{e(q)}</h3></summary><p>{e(t)}</p></details>' for q, t in faq)}</div>
<h2>Las otras capitales con encuestas</h2>
<ul class="casas">{''.join(f'<li><a href="../{s}/">{e(n)}</a></li>' for s, n in vecinas)}</ul>
<h2>Sigue leyendo</h2><ul class="sigue">{pieza_23m(slug)}<li><a href="../../../municipio/{FICHA[slug]}/"><span class="kicker">Tu municipio</span><b>{e(nombre)}: resultados de todas las elecciones y dónde votar</b></a></li><li><a href="../"><span class="kicker">Municipales 2027</span><b>Las encuestas de las capitales, ciudad a ciudad</b></a></li><li><a href="../../autonomicas-2027/"><span class="kicker">Autonómicas 2027</span><b>Las encuestas de las doce elecciones autonómicas del mismo día</b></a></li></ul>
<footer>Mapa Electoral · Datos con licencia <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> · <a href="../../../atlas/politica-editorial/">Política editorial</a></footer>
</main>"""
    estilos = c.ESTILOS + a.CSS + '<style>.casas{columns:2;font-family:var(--ui);font-size:.95rem;padding-left:1.1rem}@media (max-width:520px){.casas{columns:1}}</style>'
    pag = (c.cabecera(titulo, desc, url, f'{c.BASE}/img/compartir/encuestas.jpg', jsonld)
           .replace('<title>' + e(titulo) + '</title>', '<title>' + e(titulo + ' · Mapa Electoral') + '</title>', 1)
           + estilos + c.CSS_SITIO + '\n</head>\n<body>\n' + c.nav('../../../', 'Encuestas') + '\n' + cuerpo + '\n</body>\n</html>\n')
    return c.fechas_meta(pag, PUBLICADO, momento)


def pagina_general(datos, res, actual, momento):
    titulo = 'Encuestas elecciones municipales 2027'
    h1 = 'Encuestas de las elecciones municipales de 2027, capital a capital'
    desc = ('Todas las encuestas de las municipales del 23 de mayo de 2027 en las capitales: quién va primero en cada ciudad, '
            'con la fuente original y el resultado de 2023.')
    total = sum(len(r['encs']) for r in res.values())
    orden = sorted(datos['ciudades'], key=lambda s: (-len(res[s]['encs']), datos['ciudades'][s]['nombre']))
    tarjetas = ''
    for slug in orden:
        cc, r = datos['ciudades'][slug], res[slug]
        dos = [p for p in r['orden'] if r['med'].get(p) is not None][:2]
        if dos:
            n = len(r['base_voto'])
            l = (''.join(f'<span class="lid"><i style="background:{color(p, r["encs"])}"></i>{e(NOMBRE.get(p, p))} {pc(r["med"][p])}</span>' for p in dos)
                 + (f'<small>Mediana de {n} encuestas del último año. En 2023, ' if n > 1 else '<small>Una sola encuesta en el último año. En 2023, ')
                 + ', '.join(f'{e(NOMBRE.get(p, p))} {pc(r["res"][p][0])}' for p in dos if p in r['res']) + '.</small>')
        else:
            g = max(r['res'], key=lambda p: r['res'][p][0])
            l = (f'<small>{"Ninguna encuesta independiente con porcentajes" if r["base"] else "Ninguna encuesta independiente"} en el último año. '
                 f'En 2023 ganó {e(NOMBRE.get(g, g))} con el {pc(r["res"][g][0])}.</small>')
        ult = r['encs'][-1]['publicado']
        tarjetas += (f'<a href="{slug}/"><b>{e(EN_TITULO.get(slug, cc["nombre"]))}</b>{l}<small>{len(r["encs"])} encuesta{"s" if len(r["encs"]) != 1 else ""} desde 2023, '
                     f'la última del {dia(ult)}.</small></a>')
    sin = [n for s, n in sorted(((s, n) for s, n in datos['capitales'].items() if s not in datos['ciudades']), key=lambda x: x[1])]
    faq = [('¿Cuándo son las próximas elecciones municipales?',
            'El 23 de mayo de 2027, cuarto domingo de mayo. Votan todos los ayuntamientos de España y, el mismo día, diez comunidades autónomas, Ceuta y Melilla.'),
           ('¿Qué capitales tienen encuestas?',
            f'{len(res)} de las 52 capitales (las 50 de provincia, más Santiago y Mérida) tienen al menos una encuesta publicada desde 2023. '
            f'Del resto no se ha publicado ninguna: {", ".join(sin)}.'),
           ('¿Qué encuestas entran en la mediana de cada ciudad?',
            'La más reciente de cada empresa publicada en los últimos doce meses, sin los sondeos encargados por un partido. En la mayoría de las capitales hay una o dos: cada página dice cuántas.'),
           ('¿De dónde salen las encuestas?', 'Las localiza Electográfica, con su ficha técnica; cada encuesta enlaza a la publicación original. La página se revisa cada semana.')]
    jsonld = [{'@context': 'https://schema.org', '@type': 'AnalysisNewsArticle', '@id': URL + '#articulo', 'headline': h1, 'description': desc,
               'url': URL, 'mainEntityOfPage': URL, 'inLanguage': 'es', 'datePublished': PUBLICADO, 'dateModified': momento,
               'image': [f'{c.BASE}/img/compartir/encuestas.jpg'], 'about': [{'@type': 'Thing', 'name': 'Elecciones municipales de España de 2027'}],
               'author': {'@type': 'Person', 'name': c.AUTOR, 'url': c.BASE + '/sobre-mi.html'}, 'publisher': c.MEDIO, 'isAccessibleForFree': True},
              {'@context': 'https://schema.org', '@type': 'FAQPage', '@id': URL + '#preguntas', 'inLanguage': 'es',
               'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': t}} for q, t in faq]}]
    cuerpo = f"""<main>
<p class="kicker"><a href="../">Encuestas</a> · Municipales 2027</p>
<h1 data-miga="Municipales 2027">{e(h1)}</h1>
<p class="dek">Todos los ayuntamientos de España se eligen el 23 de mayo de 2027. Estas son las {total} encuestas publicadas desde las elecciones de 2023 en {len(res)} capitales, ciudad a ciudad.</p>
<p class="firma">Por <a href="../../sobre-mi.html">{c.AUTOR}</a> · Actualizado el <time datetime="{momento}">{actual}</time></p>
<p data-tipo="contexto">Cada tarjeta da los dos partidos que van primero en la mediana de las encuestas del último año (la más reciente de cada empresa, sin los sondeos que encarga un partido) y su resultado de 2023. Madrid y València acumulan una docena de encuestas cada una; la mayoría de las capitales tiene una o dos, y muchas, ninguna.</p>
<div class="cards">{tarjetas}</div>
<h2>Preguntas frecuentes</h2>
<div class="faq">{''.join(f'<details><summary><h3>{e(q)}</h3></summary><p>{e(t)}</p></details>' for q, t in faq)}</div>
<h2>Sigue leyendo</h2><ul class="sigue"><li><a href="../autonomicas-2027/"><span class="kicker">Autonómicas 2027</span><b>Las encuestas de las autonómicas del mismo día, comunidad a comunidad</b></a></li><li><a href="../"><span class="kicker">Encuestas</span><b>Las encuestas de las elecciones generales</b></a></li></ul>
<footer>Mapa Electoral · Datos con licencia <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> · <a href="../../atlas/politica-editorial/">Política editorial</a></footer>
</main>"""
    pag = (c.cabecera(titulo, desc, URL, f'{c.BASE}/img/compartir/encuestas.jpg', jsonld)
           .replace('<title>' + e(titulo) + '</title>', '<title>' + e(titulo + ' · Mapa Electoral') + '</title>', 1)
           + c.ESTILOS + a.CSS + c.CSS_SITIO + '\n</head>\n<body>\n' + c.nav('../../', 'Encuestas') + '\n' + cuerpo + '\n</body>\n</html>\n')
    return c.fechas_meta(pag, PUBLICADO, momento)


def sitemap(rutas, momento):
    f = RAIZ / 'encuestas/sitemap.xml'
    t = f.read_text(encoding='utf-8')
    t = re.sub(rf'  <url><loc>{re.escape(URL)}[^<]*</loc>(<lastmod>[^<]*</lastmod>)?</url>\n', '', t)
    nuevas = ''.join(f'  <url><loc>{URL}{r}</loc><lastmod>{momento[:10]}</lastmod></url>\n' for r in rutas)
    f.write_text(t.replace('</urlset>', nuevas + '</urlset>'), encoding='utf-8')


def main():
    sys.path.insert(0, str(RAIZ / 'previsiones/src'))
    from municipales_2027 import CAPITALES
    datos = json.loads(DATOS.read_text(encoding='utf-8'))
    datos['capitales'] = CAPITALES
    hoy = datetime.now(ZoneInfo('Europe/Madrid')).date()
    res = {s: resumen(s, cc, hoy) for s, cc in datos['ciudades'].items()}
    for s, r in res.items():   # el resultado de 2023 debe sumar el pleno de 2023 de la ficha de Electográfica
        plenos = {x['total'][0] for x in datos['ciudades'][s]['encuestas'] if x.get('total')}
        if plenos and sum(v[1] for v in r['res'].values()) not in plenos:
            sys.exit(f'{s}: los concejales de 2023 suman {sum(v[1] for v in r["res"].values())}, el pleno es {plenos}')
    SALIDA.mkdir(parents=True, exist_ok=True)
    nombres = sorted(((s, EN_TITULO.get(s, cc['nombre'])) for s, cc in datos['ciudades'].items()), key=lambda x: x[1])
    for s, cc in datos['ciudades'].items():
        mom = max([x['publicado'] for x in res[s]['encs']] + [PUBLICADO])
        (SALIDA / s).mkdir(exist_ok=True)
        (SALIDA / s / 'index.html').write_text(
            pagina_ciudad(s, cc, res[s], c.fecha_larga(mom), mom, [x for x in nombres if x[0] != s]), encoding='utf-8')
    momento = max([x['publicado'] for r in res.values() for x in r['encs']] + [PUBLICADO])
    (SALIDA / 'index.html').write_text(pagina_general(datos, res, c.fecha_larga(momento), momento), encoding='utf-8')
    sitemap([''] + [f'{s}/' for s, _ in nombres], momento)
    for s, r in res.items():
        lider = next((p for p in r['orden'] if r['med'].get(p) is not None), '-')
        print(f'{s}: {len(r["encs"])} encuestas, {len(r["base"])} en la base ({len(r["base_voto"])} con voto); primero {lider} {r["med"].get(lider, "")}')


if __name__ == '__main__':
    main()
