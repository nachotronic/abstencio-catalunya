"""Encuestas de las autonómicas de mayo de 2027 (y las asambleas de Ceuta y Melilla), desde Electográfica.

Lee el feed de Blogger por la etiqueta de cada comunidad (A_Mad, A_Val...) y guarda todas las encuestas publicadas
desde las elecciones del 28-5-2023 en previsiones/datos/encuestas/autonomicas_2027.json:
  - voto y escaños de cada partido en la encuesta;
  - el resultado de 2023 que Electográfica pone al lado (barra gris y escaños de referencia), que se usa como base.

Las comunidades que votan en 2027 son las que Electográfica marca con «Próxima elección: 2027» en la ficha
(comprobado el 1-12-2026): Aragón y Extremadura adelantaron y ya van a 2030 y 2029; Andalucía y Castilla y León
votaron en 2026.

    python3 previsiones/src/autonomicas_2027.py
"""
import html, json, pathlib, re, sys, time, urllib.request
from datetime import date

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from extraer_electografica import parsea   # ficha técnica y voto (formato nuevo y antiguo)


def casa_de_url(url):
    """«…/encuesta-sym-consulting-250612.html» -> «Sym Consulting», para las entradas antiguas sin ficha."""
    m = re.search(r'encuesta-(.+?)-\d{6}', url)
    return m.group(1).replace('-', ' ').title() if m else ''

FEED = 'https://www.electografica.com/feeds/posts/default/-/{}?alt=json&max-results=150&start-index={}'
UA = 'mapaelectoral.es (descarga diaria de encuestas; https://mapaelectoral.es)'
SALIDA = pathlib.Path(__file__).resolve().parents[1] / 'datos' / 'encuestas' / 'autonomicas_2027.json'
DESDE = '2023-05-29'
# etiqueta de Electográfica -> (slug, nombre, escaños, mayoría)
CCAA = {
    'A_Ast': ('asturias', 'Asturias', 45, 23),
    'A_Bal': ('illes-balears', 'Illes Balears', 59, 30),
    'A_Can': ('canarias', 'Canarias', 70, 36),
    'A_Ctb': ('cantabria', 'Cantabria', 35, 18),
    'A_CLM': ('castilla-la-mancha', 'Castilla-La Mancha', 33, 17),
    'A_Val': ('comunitat-valenciana', 'Comunitat Valenciana', 99, 50),
    'A_Mad': ('comunidad-de-madrid', 'Comunidad de Madrid', 135, 68),
    'A_Mur': ('region-de-murcia', 'Región de Murcia', 45, 23),
    'A_Nav': ('navarra', 'Navarra', 50, 26),
    'A_Rio': ('la-rioja', 'La Rioja', 33, 17),
    'A_Ceu': ('ceuta', 'Ceuta', 25, 13),
    'A_Mel': ('melilla', 'Melilla', 25, 13),
}

# Erratas de Electográfica comprobadas contra la publicación original (url de Electográfica -> cambios). Cotejo del 1-12-2026.
CORRECCIONES = {
    # SyM Consulting, C. Valenciana: «el PP volvería a ser la fuerza más votada, con el 36,55%» (El Periódico de Aquí)
    'https://www.electografica.com/2026/11/comunitat-valenciana-encuesta-sym-consulting-261121.html': {'voto': {'PP': 36.6}},
    # IBES, Baleares: el PSOE «con 14 diputados»; PP (28) y Vox «suman 38»; Podemos, con el 3,2 %, sin escaño (Última Hora)
    'https://www.electografica.com/2026/06/illes-balears-encuesta-ibes-260614.html':
        {'escanos': {'PP': [28, 28], 'PSOE': [14, 14], 'VOX': [10, 10], 'MÉS': [4, 4], 'MxME': [3, 3]}, 'reemplaza_escanos': True},
    # OCEI-UNED, Canarias: Coalición Canaria «lograría entre 18 y 20» (Canarias Ahora)
    'https://www.electografica.com/2026/01/canarias-encuesta-ocei-uned-260113.html': {'escanos': {'CCa': [18, 20]}},
    # SocioMétrica, Castilla-La Mancha: Vox pasaría «de cuatro a cinco diputados» (El Español)
    'https://www.electografica.com/2026/09/castilla-la-mancha-encuesta-sociometrica-260921.html': {'escanos': {'VOX': [5, 5]}},
    # SocioMétrica, C. Valenciana: escaños que Electográfica no recoge: PP 38, PSOE 27, Compromís 17, Vox 17 (El Español)
    'https://www.electografica.com/2026/10/comunitat-valenciana-encuesta-sociometrica-261008.html':
        {'escanos': {'PP': [38, 38], 'PSOE': [27, 27], 'COMPROMÍS': [17, 17], 'VOX': [17, 17]}, 'reemplaza_escanos': True},
}


def corrige(enc):
    c = CORRECCIONES.get(enc['url'])
    if not c:
        return enc
    enc['voto'].update(c.get('voto', {}))
    enc['escanos'] = dict(c['escanos']) if c.get('reemplaza_escanos') else {**enc['escanos'], **c.get('escanos', {})}
    enc['corregida'] = True
    return enc


def descarga(etiqueta):
    ents, i = {}, 1
    while True:
        for intento in range(4):
            try:
                req = urllib.request.Request(FEED.format(etiqueta, i), headers={'User-Agent': UA})
                lote = json.load(urllib.request.urlopen(req, timeout=60))['feed'].get('entry', [])
                break
            except Exception as ex:
                if intento == 3:
                    raise
                print('reintento', etiqueta, i, ex); time.sleep(2 ** (intento + 1))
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


def detalle(c):
    """Del formato nuevo: {partido: voto} de 2023 (barra gris), escaños de la encuesta y de 2023, y colores."""
    c = re.sub(r'<style.*?</style>|<script.*?</script>', '', c, flags=re.S)
    ref, color = {}, {}
    i = c.find('tab-panel'); j = c.find('tab-panel', i + 20)
    panel = c[i:j] if i > 0 else c
    for bloque in re.split(r'<!-- ', panel)[1:]:
        p = re.search(r'font-weight:500;[^>]*>([^<]+)</div>', bloque)
        f = re.search(r'bar-fill-anim" data-w="([\d.]+)" style="[^"]*background:(#[0-9A-Fa-f]{3,6})', bloque)
        r = re.search(r'bar-ref-anim" data-w="([\d.]+)"', bloque)
        if p and f:
            k = html.unescape(p.group(1)).strip()
            color[k] = f.group(2)
            if r:
                ref[k] = float(r.group(1))
    esc_ref = {}
    for alt, rf in re.findall(r'alt="([^"]+)"(?:(?!alt=").)*?seats-ref"[^>]*>([^<]*)</div>', c, re.S):
        if num(rf) is not None:
            esc_ref[html.unescape(alt).strip()] = num(rf)
    # escaños de la encuesta: la línea de resumen («🟦 PP 50,3% (73) · 🟥 PSOE 18,4% (26/27)»), en el formato nuevo y el antiguo
    esc = {}
    m = re.search(r'<div class="extra">(.*?)</div>', c, re.S)
    txt = html.unescape(m.group(1)) if m else ''
    for trozo in re.split(r'[\n·|]|[\U0001F7E0-\U0001F7EB\u2B1B\u2B1C]', txt):
        t = trozo.strip()
        mm = re.match(r'(.+?)\s+(?:(\d+(?:,\d+)?)\s*%\s*)?\(?(\d+)(?:\s*[/-]\s*(\d+))?\)?$', t)
        if not mm or (mm.group(2) is None and '(' in t):
            continue
        if mm.group(2) is None and not re.search(r'\d+\s*[/-]\s*\d+$|\(\d+\)$', t):
            continue
        a, b = int(mm.group(3)), mm.group(4)
        esc[mm.group(1).strip()] = [a, int(b)] if b else [a, a]
    return ref, esc, esc_ref, color


def main():
    out = {'fuente': 'https://www.electografica.com', 'ccaa': {}}
    for etq, (slug, nombre, total, mayoria) in CCAA.items():
        encs = []
        for e in descarga(etq):
            r = parsea(e)
            if not r:
                continue
            titulo = r['titulo']
            if 'Municipales' in titulo or 'Generales' in titulo or 'Congreso' in titulo:
                continue
            ref, esc, esc_ref, color = detalle(e['content']['$t'] + ' ' + e['title']['$t'])
            f = r['ficha']
            # solo encuestas: el 30-11-2026 /encuestas/ cargó una entrada de resultados de Electográfica como si lo fuera
            casa = f.get('Encuestadora') or casa_de_url(r['url'])
            suma = sum(v for k, v in r['voto'].items() if v is not None and k != 'Participación')
            motivo = ('la URL no es de una encuesta' if not re.search(r'[/-]encuesta-', r['url']) else
                      'sin encuestadora' if not casa else
                      f'el voto suma {suma:.1f} %' if not 60 <= suma <= 105 else '')
            if motivo:
                print(f'AVISO: descartada ({motivo}): {r["url"]}')
                continue
            interna = 'interna' in titulo.lower() or any(c['term'] == 'Sondeos internos' for c in e.get('category', []))
            encs.append({'publicado': r['publicado'], 'encuestadora': casa, 'cliente': f.get('Cliente', ''),
                         'campo': f.get('Fecha realización', ''), 'muestra': f.get('Muestra', ''), 'interna': interna,
                         'voto': {k: v for k, v in r['voto'].items() if v is not None}, 'escanos': esc,
                         'ref_voto': ref, 'ref_escanos': esc_ref, 'color': color,
                         'url': r['url'], 'fuente_original': f.get('Fuente original', ''),
                         'proxima': f.get('Próxima elección', ''), 'ultima': f.get('Última elección', '')})
        encs = [corrige(x) for x in encs]
        encs.sort(key=lambda x: (x['publicado'], x['url']))
        out['ccaa'][slug] = {'etiqueta': etq, 'nombre': nombre, 'escanos': total, 'mayoria': mayoria, 'encuestas': encs}
        print(etq, nombre, len(encs), 'encuestas;', 'próxima', {x['proxima'] for x in encs if x['proxima']})
    vistas = {x['url'] for cc in out['ccaa'].values() for x in cc['encuestas']}
    for u in set(CORRECCIONES) - vistas:
        print('AVISO: corrección sin encuesta (¿ha cambiado la URL?):', u)
    SALIDA.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
