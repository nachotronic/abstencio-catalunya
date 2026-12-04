"""Encuestas de las municipales del 23-5-2027 en las capitales, desde Electográfica.

Lee el feed de Blogger por la etiqueta «Municipales» y guarda en previsiones/datos/encuestas/municipales_2027.json las
encuestas de las capitales de provincia (y Santiago y Mérida, capitales autonómicas) publicadas desde las elecciones del
28-5-2023: voto y concejales de cada partido y, cuando Electográfica lo pone al lado, el resultado de 2023.

Electográfica usa tres formatos para las municipales: el nuevo (barras con data-w y fichas de concejales), uno intermedio
sin pestañas y el antiguo (una línea «🟦 PP 37,1% (14/15) · …»). Algunas solo dan concejales (Sigma Dos en Madrid).

    python3 previsiones/src/municipales_2027.py
"""
import html, json, pathlib, re, sys, time, unicodedata, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from autonomicas_2027 import casa_de_url

FEED = 'https://www.electografica.com/feeds/posts/default/-/Municipales?alt=json&max-results=150&start-index={}'
UA = 'mapaelectoral.es (descarga semanal de encuestas; https://mapaelectoral.es)'
SALIDA = pathlib.Path(__file__).resolve().parents[1] / 'datos' / 'encuestas' / 'municipales_2027.json'
DESDE = '2023-05-29'

# slug de la página -> (nombre, provincia). Las 50 capitales de provincia, más Santiago y Mérida. Ceuta y Melilla eligen
# asamblea, que va con las autonómicas.
CAPITALES = {
    'a-coruna': 'A Coruña', 'albacete': 'Albacete', 'alicante': 'Alicante', 'almeria': 'Almería', 'avila': 'Ávila',
    'badajoz': 'Badajoz', 'barcelona': 'Barcelona', 'bilbao': 'Bilbao', 'burgos': 'Burgos', 'caceres': 'Cáceres', 'cadiz': 'Cádiz',
    'castellon': 'Castelló de la Plana', 'ciudad-real': 'Ciudad Real', 'cordoba': 'Córdoba', 'cuenca': 'Cuenca',
    'donostia-san-sebastian': 'Donostia / San Sebastián', 'girona': 'Girona', 'granada': 'Granada', 'guadalajara': 'Guadalajara',
    'huelva': 'Huelva', 'huesca': 'Huesca', 'jaen': 'Jaén', 'las-palmas-de-gran-canaria': 'Las Palmas de Gran Canaria',
    'leon': 'León', 'lleida': 'Lleida', 'logrono': 'Logroño', 'lugo': 'Lugo', 'madrid': 'Madrid', 'malaga': 'Málaga',
    'merida': 'Mérida', 'murcia': 'Murcia', 'ourense': 'Ourense', 'oviedo': 'Oviedo', 'palencia': 'Palencia', 'palma': 'Palma',
    'pamplona': 'Pamplona / Iruña', 'pontevedra': 'Pontevedra', 'salamanca': 'Salamanca', 'santa-cruz-de-tenerife': 'Santa Cruz de Tenerife',
    'santander': 'Santander', 'santiago-de-compostela': 'Santiago de Compostela', 'segovia': 'Segovia', 'sevilla': 'Sevilla',
    'soria': 'Soria', 'tarragona': 'Tarragona', 'teruel': 'Teruel', 'toledo': 'Toledo', 'valencia': 'València', 'valladolid': 'Valladolid',
    'vitoria-gasteiz': 'Vitoria-Gasteiz', 'zamora': 'Zamora', 'zaragoza': 'Zaragoza',
}
# cómo escribe Electográfica la ciudad en la URL, cuando no es el slug de arriba
ALIAS = {'alicante-alacant': 'alicante', 'castello-de-la-plana': 'castellon', 'castello': 'castellon', 'santa-cruz-tenerife': 'santa-cruz-de-tenerife',
         'ourebnse': 'ourense', 'pamplona-iruna': 'pamplona', 'madrid-elecciones-municipales': 'madrid', 'donostia': 'donostia-san-sebastian',
         'san-sebastian': 'donostia-san-sebastian', 'gasteiz': 'vitoria-gasteiz', 'vitoria': 'vitoria-gasteiz', 'palma-de-mallorca': 'palma',
         'oviedo-uviéu': 'oviedo'}


# Erratas de Electográfica comprobadas contra la publicación original (url de Electográfica -> cambios). Cotejo del 4-12-2026.
CORRECCIONES = {
    # SyM Consulting, Castelló: El Periódico de Aquí da solo concejales (PP 11-12, PSOE 7-8, Compromís 4, Vox 3, Podem-EU 1) y
    # votos en intención directa; Electográfica le puso los porcentajes de la encuesta de Demoscopia y Servicios del 27-5
    'https://www.electografica.com/2026/08/castellon-encuesta-sym-consulting-260806.html': {'voto': None},
    # IMOP, Madrid (2024): la tabla de concejales de Electográfica da los 13 de Más Madrid a Podemos-IU-AV
    'https://www.electografica.com/2024/05/madrid-encuesta-imop-insights-240514.html':
        {'escanos': {'PP': [29, 29], 'MM-VQ': [13, 13], 'PSOE': [11, 11], 'VOX': [4, 4]}},
    # SyM Consulting, León: IU-Podemos «se movería entre uno y dos concejales»; de Ciudadanos solo dice que «volvería a
    # quedarse sin representación», sin porcentaje (La Nueva Crónica)
    'https://www.electografica.com/2026/07/leon-encuesta-sym-consulting-260713.html':
        {'escanos': {'PSOE': [9, 9], 'PP': [9, 9], 'UPL': [5, 5], 'VOX': [2, 2], 'PODEMOS-IU': [1, 2]}, 'quita_voto': ['CS']},
    # Idus3, Guadalajara: el PSOE pasaría «a una estimación de 12 o 13»; Vox «mantendría sus cuatro ediles o subiría a cinco»;
    # Aike, «uno o ningún concejal» (Nueva Alcarria)
    'https://www.electografica.com/2026/05/guadalajara-encuesta-idus3-260529.html':
        {'escanos': {'PSOE': [12, 13], 'PP': [7, 8], 'VOX': [4, 5], 'AIKE': [0, 1]}},
}


def corrige(enc):
    cr = CORRECCIONES.get(enc['url'])
    if not cr:
        return enc
    if 'voto' in cr:
        enc['voto'] = {} if cr['voto'] is None else {**enc['voto'], **cr['voto']}
    for k in cr.get('quita_voto', []):
        enc['voto'].pop(k, None)
    if 'escanos' in cr:
        enc['escanos'] = dict(cr['escanos'])
    enc['corregida'] = True
    return enc


def sin_tildes(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


def clave(t):
    """«Partido dos Socialistas de Galicia – PSOE» y «… - PSOE» son el mismo título."""
    return re.sub(r'[^a-z0-9]', '', sin_tildes(html.unescape(t)))


def ciudad(url, titulo):
    m = re.search(r'/\d{4}/\d\d/(.+?)-(?:encuesta|elecciones-municipales)', url)
    s = m.group(1) if m else ''
    s = ALIAS.get(s, s)
    if s in CAPITALES:
        return s
    # «València», «[M] MADRID · …»: por el título
    t = sin_tildes(re.sub(r'^\[[^]]*\]\s*', '', titulo.split('·')[0])).strip()
    t = re.sub(r'[^a-z]+', '-', t).strip('-')
    t = ALIAS.get(t, t)
    return t if t in CAPITALES else None


def descarga():
    ents, i = {}, 1
    while True:
        for intento in range(4):
            try:
                req = urllib.request.Request(FEED.format(i), headers={'User-Agent': UA})
                lote = json.load(urllib.request.urlopen(req, timeout=60))['feed'].get('entry', [])
                break
            except Exception as ex:
                if intento == 3:
                    raise
                print('reintento', i, ex); time.sleep(2 ** (intento + 1))
        if not lote:
            break
        for e in lote:
            ents[e['id']['$t']] = e
        i += len(lote)
        if lote[-1]['published']['$t'][:10] < DESDE:
            break
        time.sleep(0.5)
    return [e for e in ents.values() if e['published']['$t'][:10] >= DESDE]


def num(s):
    s = (s or '').strip().replace(',', '.')
    try:
        return float(s)
    except ValueError:
        return None


def rango(s):
    """«7/8», «12», «11 / 12» -> [7, 8], [12, 12]; None si no es un número."""
    m = re.fullmatch(r'\s*(\d+)\s*(?:[/-]\s*(\d+))?\s*', s or '')
    return [int(m.group(1)), int(m.group(2) or m.group(1))] if m else None


def ficha(c):
    f = {}
    for k, v in re.findall(r'<td[^>]*>\s*(Encuestadora|Cliente|Fecha realizaci[^<]*|M[^<]*todo|Muestra|Margen de error)\s*</td>\s*<td[^>]*>(.*?)</td>', c, re.S):
        f[html.unescape(k).strip()] = re.sub(r'<[^>]+>|\s+', ' ', html.unescape(v)).strip()
    for k, v in re.findall(r'field-label">([^<]+)</span><span class="field-value">(.*?)</span></div>', c, re.S):
        f[html.unescape(k).strip()] = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', v))).strip()
    m = re.search(r'realizada por (?:<a[^>]*>)?([^<]+?)(?:</a>)?\s+para (?:<a[^>]*>)?([^<.]+)', c)
    if m and 'Encuestadora' not in f:
        f['Encuestadora'], f['Cliente'] = html.unescape(m.group(1)).strip(), html.unescape(m.group(2)).strip()
    m = re.search(r'Fuente:\s*<a href="([^"]+)"', c)
    if m:
        f['Fuente original'] = m.group(1)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', c))
    for k in ('Próxima elección', 'Última elección'):
        m = re.search(k + r'\s*:?\s*([\d/]+)', t)
        if m and k not in f:
            f[k] = m.group(1)
    return f


def lee(e):
    """Una entrada del feed -> voto, voto de 2023, concejales de la encuesta y de 2023, colores, total y mayoría."""
    titulo = html.unescape(e['title']['$t'])
    c = re.sub(r'<style.*?</style>|<script.*?</script>', '', e['content']['$t'], flags=re.S)
    voto, ref, texto, color = {}, {}, {}, {}
    # formato nuevo e intermedio: un bloque <!-- PARTIDO --> por partido, con la barra de la encuesta y la de 2023
    # (cada bloque, desde el nombre del partido hasta el siguiente: los comentarios «<!-- Sin grupo europeo -->» cortan
    # el bloque si se parte por comentarios)
    nombres = list(re.finditer(r'font-weight:500;[^>]*>([^<]+)</div>', c))
    for i, p in enumerate(nombres):
        bloque = c[p.start():nombres[i + 1].start() if i + 1 < len(nombres) else len(c)]
        f = re.search(r'bar-fill-anim" data-w="([\d.]+)" style="[^"]*background:(#[0-9A-Fa-f]{3,6})[^>]*></div></div><span[^>]*>([^<]*)</span>', bloque)
        if not (p and f):
            continue
        k = html.unescape(p.group(1)).strip()
        if k == 'Participación' or k in voto:
            continue
        voto[k], color[k], texto[k] = float(f.group(1)), f.group(2), html.unescape(f.group(3)).strip()
        r = re.search(r'bar-ref-anim" data-w="([\d.]+)"', bloque)
        if r:
            ref[k] = float(r.group(1))
    # formato intermedio (2024-2026): <div class="partido">SIGLA … dato_encuesta … res_elec, y una tabla de concejales
    titulos = {}
    if not voto:
        for m in re.finditer(r'<div class="partido"[^>]*>(?:<img[^>]*title="([^"]*)"[^>]*>)?([^<]*)<(.*?)(?=<div class="partido"|<!-- ESCAÑOS|$)', c, re.S):
            k = html.unescape(m.group(2)).strip()
            if not k:   # «<b>Partido Popular (PP)</b>»
                b = re.search(r'<b>[^<]*\(([^)<]+)\)</b>', m.group(3))
                k = html.unescape(b.group(1)).strip() if b else ''
            v = re.search(r'class="dato_encuesta">([^<]*)<', m.group(3))
            r = re.search(r'class="res_elec">([^<]*)<', m.group(3))
            col = re.search(r'barra_encuesta" style="background-color:\s*(#[0-9A-Fa-f]{3,6})', m.group(3))
            if not k or k == 'Participación' or not v or num(v.group(1)) is None:
                continue
            voto[k] = num(v.group(1))
            if r and num(r.group(1)) is not None:
                ref[k] = num(r.group(1))
            if col:
                color[k] = col.group(1)
            if m.group(1):
                titulos[clave(m.group(1))] = k
    esc, esc_ref = {}, {}
    tabla = re.search(r'<table class="tabla_escanos">(.*?)</table>', c, re.S)
    if tabla:
        logos = [html.unescape(t).strip() for t in re.findall(r'title="([^"]*)"', tabla.group(1))]
        ids = re.findall(r'<tr class="escanos_encuesta">(.*?)</tr>', tabla.group(1), re.S)
        refs = re.findall(r'<tr class="escanos_elecciones">(.*?)</tr>', tabla.group(1), re.S)
        celdas = lambda fila: re.findall(r'<td[^>]*>([^<]*)</td>', fila)
        siglas = {sin_tildes(k).replace(' ', '').replace('-', ''): k for k in voto}
        for i, n in enumerate(celdas(ids[0]) if ids else []):
            k = titulos.get(clave(logos[i])) if i < len(logos) else None
            if not k:   # por el id de la celda («psoe», «vtlp»)
                cid = re.findall(r'<td id="([^"]*)"', ids[0])
                k = siglas.get(sin_tildes(cid[i]).replace('-', '')) if i < len(cid) else None
            k = k or (logos[i] if i < len(logos) else str(i))
            if rango(n):
                esc[k] = rango(n)
            rr = celdas(refs[0]) if refs else []
            if i < len(rr) and rango(rr[i]):
                esc_ref[k] = rango(rr[i])[0]
    for alt, n, rf in re.findall(r'alt="([^"]+)"(?:(?!alt=").)*?seats-num"[^>]*>([^<]*)</div>\s*(?:<div class="seats-ref"[^>]*>([^<]*)</div>)?', c, re.S):
        k = html.unescape(alt).strip()
        if rango(n):
            esc[k] = rango(n)
        if rango(rf):
            esc_ref[k] = rango(rf)[0]
    # formato antiguo: «🟦 PP 37,1% (14/15) · 🟥 PSOE 30,2% (11/12)» o solo concejales («🟦 PP 28/29 · …»)
    solo_tabla = not voto   # sin voto en las barras: manda la línea de resumen (la tabla trae los nombres largos)
    if solo_tabla:
        esc, esc_ref = {}, {}
    m = re.search(r'<div class="extra">(.*?)</div>', c, re.S)
    linea = html.unescape(m.group(1)) if m and not voto else ''
    if not linea and not voto:
        linea = titulo.split(':', 1)[-1] if ':' in titulo else ''
    for trozo in re.split(r'[\n·|]|[\U0001F7E0-\U0001F7EB\u2B1B\u2B1C]', linea):
        t = re.sub(r'<[^>]+>', '', trozo).strip()
        mm = re.match(r'(.+?)\s+(?:(\d+(?:,\d+)?)\s*%\s*)?\(?(\d+(?:\s*[/-]\s*\d+)?)?\)?$', t)
        if not mm or len(mm.group(1)) > 25:
            continue
        k = mm.group(1).strip()
        if mm.group(2):
            voto.setdefault(k, num(mm.group(2)))
        if mm.group(3) and k not in esc:
            esc[k] = rango(mm.group(3))
    # misma candidatura con otra caja («Vox» en la tabla de concejales, «VOX» en el voto)
    may = {k.upper(): k for k in voto}
    esc = {may.get(k.upper(), k): v for k, v in esc.items()}
    esc_ref = {may.get(k.upper(), k): v for k, v in esc_ref.items()}
    t = html.unescape(re.sub(r'<[^>]+>', ' ', c))
    # «Total: 25 → 27 · Mayoría: 13 → 14»: el pleno crece en 2027 porque la ciudad ha pasado de un tramo de población
    m = (re.search(r'Total:\s*(\d+)(?:\s*→\s*(\d+))?\s*·\s*Mayoría:\s*(\d+)(?:\s*→\s*(\d+))?', t)
         or re.search(r'Escaños:\s*(\d+)(?:\s*→\s*(\d+))?\s*·\s*Mayoría:\s*(\d+)(?:\s*→\s*(\d+))?', t))
    total = [int(m.group(1)), int(m.group(2) or m.group(1))] if m else None
    mayoria = [int(m.group(3)), int(m.group(4) or m.group(3))] if m else None
    return voto, ref, texto, esc, esc_ref, color, total, mayoria


def main():
    out = {'fuente': 'https://www.electografica.com', 'ciudades': {}}
    encs = {s: [] for s in CAPITALES}
    for e in descarga():
        titulo = html.unescape(e['title']['$t'])
        url = next(l['href'] for l in e['link'] if l['rel'] == 'alternate')
        s = ciudad(url, titulo)
        if not s:
            continue
        voto, ref, texto, esc, esc_ref, color, total, mayoria = lee(e)
        f = ficha(e['content']['$t'])
        casa = f.get('Encuestadora') or casa_de_url(url)
        suma = sum(voto.values())
        motivo = ('la URL no es de una encuesta' if not re.search(r'[/-]encuesta', url) else
                  'sin encuestadora' if not casa else
                  'sin voto ni concejales' if not voto and not esc else
                  f'el voto suma {suma:.1f} %' if voto and not 60 <= suma <= 105 else '')
        if motivo:
            print(f'AVISO: descartada ({motivo}): {url}')
            continue
        interna = 'interna' in titulo.lower() or any(x['term'] == 'Sondeos internos' for x in e.get('category', []))
        encs[s].append({'publicado': e['published']['$t'][:10], 'encuestadora': casa, 'cliente': f.get('Cliente', ''),
                        'campo': f.get('Fecha realización', ''), 'muestra': f.get('Muestra', ''), 'interna': interna,
                        'voto': voto, 'voto_texto': {k: v for k, v in texto.items() if '/' in v}, 'escanos': esc,
                        'ref_voto': ref, 'ref_escanos': esc_ref, 'color': color, 'total': total, 'mayoria': mayoria,
                        'url': url, 'fuente_original': f.get('Fuente original', ''), 'proxima': f.get('Próxima elección', '')})
    vistas = {x['url'] for lista in encs.values() for x in lista}
    for u in set(CORRECCIONES) - vistas:
        print('AVISO: corrección sin encuesta (¿ha cambiado la URL?):', u)
    for s, lista in encs.items():
        lista[:] = [corrige(x) for x in lista]
        if not lista:
            continue
        lista.sort(key=lambda x: (x['publicado'], x['url']))
        out['ciudades'][s] = {'nombre': CAPITALES[s], 'encuestas': lista}
        print(s, len(lista), 'encuestas; concejales', {tuple(x['total']) for x in lista if x['total']})
    SALIDA.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
