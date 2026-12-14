"""Genera girona.html (castellano) y girona-ca.html (catalán), la pieza de la provincia de Girona.

Parte de abstencion.html, la pieza de toda Cataluña, para compartir su diseño y su código (mapa 3D, vuelos de
cámara, gráficos, buscador de calles), y le cambia:
  - el texto visible: src/girona/es_body.html y src/girona/ca_body.html;
  - los datos incrustados: secciones, evolución, municipales y fotos de las 536 secciones de la provincia 17,
    y el resumen de src/girona/resumen.json (que escribe src/girona/datos.py);
  - las escenas de la cámara, los encuadres y la cabecera SEO.
Los textos del JavaScript se traducen con la misma lista que usa src/build_ca.py.

La elección principal es la general del 29 de noviembre de 2026 (src/girona/resumen_29n.json, de datos_29n.py):
el mapa, la ficha de cada sección y los gráficos parten del 29N, y 2023 y 2019 quedan como comparación.

Uso: python3 src/girona/construir.py   (después de src/build_ca.py si ha cambiado la pieza catalana)
"""
import base64, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
HERE = ROOT / 'src' / 'girona'
BASE = 'https://mapaelectoral.es/'
PUBLISHED, MODIFIED = '2026-10-13', '2026-12-14T12:17:00+01:00'
START, END = '<div class="wide">\n<header class="col">', '<script src="https://unpkg.com/deck.gl'

R = json.load(open(HERE / 'resumen.json', encoding='utf-8'))
# generales del 29N de 2026 (src/girona/datos_29n.py)
R29 = json.load(open(HERE / 'resumen_29n.json', encoding='utf-8'))
FOTOS = json.load(open(HERE / 'fotos.json', encoding='utf-8'))

# ---- escenas: vista de la provincia y vuelos a cada lugar
PROV = 'longitude:2.62, latitude:42.10, zoom:8.7'
PROV3D = 'longitude:2.62, latitude:42.0, zoom:8.7'
SCENES = f"""const SCENES = {{
  cat:     {{view:{{{PROV}, pitch:0, bearing:0}}, c:'abst', h:'none', es:1}},
  cat3d:   {{view:{{{PROV3D}, pitch:52, bearing:-14}}, c:'abst', h:'novota', es:1}},
  sin:     {{view:{{{PROV3D}, pitch:52, bearing:-14}}, c:'sin', h:'sin', es:1}},
  salt:    {{view:at('Salt',12.6,45,-20), c:'sin', h:'novota', es:1, focus:'Salt'}},
  lloret:  {{view:at('Lloret de Mar',12.0,45,-25), c:'sin', h:'novota', es:1, focus:'Lloret de Mar'}},
  figueres:{{view:at('Figueres',12.4,45,-15), c:'abst', h:'novota', es:1, focus:'Figueres', mark:'1706601005'}},
  girona:  {{view:at('Girona',12.1,48,-25), c:'inc', h:'abst', es:1, focus:'Girona', mark:'1707901005'}},
  eu:      {{view:{{longitude:3.02, latitude:42.08, zoom:9.6, pitch:48, bearing:-18}}, c:'sinm', h:'sinm', es:1}},
  rural:   {{view:{{{PROV3D}, pitch:48, bearing:-10}}, c:'mvsg', h:'mgap', es:1}},
  edu:     {{view:{{{PROV3D}, pitch:48, bearing:-20}}, c:'edu', h:'abst', es:1}},
  drop:    {{view:{{{PROV3D}, pitch:48, bearing:12}}, c:'ind', h:'drop', es:1}},
  vuelta:  {{view:{{{PROV3D}, pitch:48, bearing:-24}}, c:'ind', h:'dt29', es:1}},
  evol:    {{view:{{{PROV3D}, pitch:50, bearing:-8}}, c:'evo', h:'evo', es:1}},
  explore: {{view:{{{PROV}, pitch:0, bearing:0}}, c:'abst', h:'none', es:1}}
}};"""
# foto de cada paso: «paso:lugar», para que ningún lugar repita foto
STEP_PLACE = {'sin': "Castelló d'Empúries", 'salt': 'Salt', 'lloret': 'Lloret de Mar', 'figueres': 'Figueres', 'girona': 'Girona', 'rural': 'Olot'}

TXT_ES = {'cat': 'Provincia de Girona', 'frank': 'El 29N votó más que el {n}% de las secciones de la provincia de Girona.',
          'faria': 'Participación de la sección y de la provincia en cada elección', 'fpart': 'Participación el 29 de noviembre de 2026',
          'fevo': 'Participación en las trece elecciones de 2015 a 2026', 'qaria': 'Participación por quinto de renta en las trece elecciones de 2015 a 2026'}
TXT_CA = {'cat': 'Província de Girona', 'frank': 'El 29N va votar més que el {n}% de les seccions de la província de Girona.',
          'faria': 'Participació de la secció i de la província a cada elecció', 'fpart': 'Participació el 29 de novembre de 2026',
          'fevo': 'Participació a les tretze eleccions del 2015 al 2026', 'qaria': 'Participació per cinquena part de renda a les tretze eleccions del 2015 al 2026'}

TEXTS = {
    'es': dict(title='Girona, la provincia catalana con más adultos sin derecho a voto · Abstención por sección censal',
               headline='Girona, la provincia catalana con más adultos sin derecho a voto',
               desc='De cada 100 adultos de la provincia de Girona, 60 votaron el 29N de 2026, 19 no tenían derecho a voto y 21 se abstuvieron. Mapa 3D de las 536 secciones censales cruzado con renta, estudios, paro y población extranjera: Salt, Lloret, Castelló d\'Empúries, Figueres y Girona.',
               url='girona.html', locale='es_ES', place='Provincia de Girona',
               kw=['abstención', 'participación electoral', 'provincia de Girona', 'sección censal', 'renta', 'población extranjera', 'Salt', 'Lloret de Mar', "Castelló d'Empúries", 'Figueres']),
    'ca': dict(title='Girona, la província catalana amb més adults sense dret a vot · Abstenció per secció censal',
               headline='Girona, la província catalana amb més adults sense dret a vot',
               desc='De cada 100 adults de la província de Girona, 60 van votar el 29N de 2026, 19 no tenien dret a vot i 21 es van abstenir. Mapa 3D de les 536 seccions censals creuat amb renda, estudis, atur i població estrangera: Salt, Lloret, Castelló d\'Empúries, Figueres i Girona.',
               url='girona-ca.html', locale='ca_ES', place='Província de Girona',
               kw=['abstenció', 'participació electoral', 'província de Girona', 'secció censal', 'renda', 'població estrangera', 'Salt', 'Lloret de Mar', "Castelló d'Empúries", 'Figueres']),
}


def const_line(s, name):
    """Posición de la línea «const NAME = ...;» (una sola línea en la pieza)."""
    i = s.index(f'const {name} = '); j = s.index('\n', i)
    return i, j


def get_const(s, name):
    i, j = const_line(s, name)
    return json.loads(s[i + len(f'const {name} = '):j].rstrip().rstrip(';'))


def set_const(s, name, value, **kw):
    i, j = const_line(s, name)
    return s[:i] + f'const {name} = ' + json.dumps(value, **kw) + ';' + s[j:]


def sub_once(s, pattern, repl, flags=re.S):
    out, n = re.subn(pattern, lambda m: repl, s, count=1, flags=flags)
    if n != 1:
        sys.exit(f'No encuentro en la pieza: {pattern[:60]}')
    return out


def replace_once(s, old, new):
    if s.count(old) != 1:
        sys.exit(f'{s.count(old)} apariciones (esperaba 1): {old[:70]}')
    return s.replace(old, new)


def filter_geo(s):
    G = get_const(s, 'G')
    tc = G['cols']['tract_code']
    keep = [i for i, c in enumerate(tc) if c.startswith('17')]
    newi = {o: n for n, o in enumerate(keep)}
    names = sorted({G['names'][G['cols']['mun_name'][i]] for i in keep if G['cols']['mun_name'][i] >= 0})
    ni = {n: k for k, n in enumerate(names)}
    cols = {k: [v[i] for i in keep] for k, v in G['cols'].items()}
    # El 29N es la elección del mapa: censo, votantes, adultos y participación de 2026 en los campos que usa la pieza
    # (turnout, electorate, voters, adults, pct_ad_vota, pct_ad_sinderecho). 2023 queda en t2023_07, *23.
    # Las secciones que cambiaron de límites llevan los datos conjuntos de las secciones de 2026 que las sustituyen.
    S29 = R29['secciones']
    tcs = cols['tract_code']
    assert all(t in S29 for t in tcs), 'faltan secciones del 29N'
    cols['adults23'], cols['electorate23'], cols['voters23'] = cols['adults'], cols['electorate'], cols['voters']
    cols['electorate'] = [S29[t][0] for t in tcs]
    cols['voters'] = [S29[t][1] for t in tcs]
    cols['turnout'] = [S29[t][2] for t in tcs]
    cols['adults'] = [S29[t][5] for t in tcs]
    cols['pct_ad_vota'] = [round(S29[t][1] / S29[t][5], 3) for t in tcs]
    cols['pct_ad_sinderecho'] = [round(max(S29[t][5] - S29[t][0], 0) / S29[t][5], 3) for t in tcs]
    cols['dt29'] = [S29[t][3] for t in tcs]
    cols['k29'] = [S29[t][4] for t in tcs]
    cols['mun_name'] = [ni.get(G['names'][x], -1) if x >= 0 else -1 for x in cols['mun_name']]
    polys = [[newi[i], f] for i, f in G['polys'] if i in newi]
    cent = {n: c for n, c in G['cent'].items() if n in ni}
    G2 = {'S': G['S'], 'names': names, 'cols': cols, 'polys': polys, 'cent': cent}
    EVO = get_const(s, 'EVO')
    # evolución: las doce elecciones de 2015 a 2024 y, al final, el 29N
    EVO2 = {'el': EVO['el'] + ['G20261'], 'cat': R['evo_prov'] + [round(R29['prov']['t29'], 4)], 'q': R['evo_q'] + [R29['evo_q29']],
            't': [EVO['t'][i] + [round(S29[tc[i]][2] * 1000)] for i in keep]}
    ELM = get_const(s, 'ELM')
    km = [i for i, c in enumerate(ELM['code']) if c.startswith('17')]

    def cut(v):
        if isinstance(v, list) and len(v) == len(ELM['code']):
            return [v[i] for i in km]
        if isinstance(v, dict):
            return {k: cut(x) for k, x in v.items()}
        return v
    ELM2 = {k: cut(v) for k, v in ELM.items()}
    return G2, EVO2, ELM2, len(keep)


def photos(lang):
    out = {}
    for place, f in FOTOS.items():
        step = [k for k, v in STEP_PLACE.items() if v == place][0]
        b64 = base64.b64encode((ROOT / f['img']).read_bytes()).decode()
        out[f'{step}:{place}'] = {'src': 'data:image/webp;base64,' + b64, 'alt': f['alt'] if lang == 'es' else f['alt_ca'], 'a': f['a'], 'l': f['l'], 'u': f['u']}
    return out


def summary():
    """Datos de los gráficos, con el 29N como elección principal."""
    P = R29['prov']
    totals = dict(adults=P['ad29'], electorate=P['cens29'], voters=P['vot29'], sin=P['sin29'] * P['ad29'])
    src = {**R29['towns'], 'rural': R29['rural'], 'prov': R29['prov'], 'cat': R29['cat']}
    keys = [c['name'] for c in R['compare'][:-3]] + ['rural', 'prov', 'cat']
    compare = []
    for c, k in zip(R['compare'], keys):
        z = src[k]
        compare.append(dict(c, turnout=z['t29'], vota=z['vota29'], sin=z['sin29'], hist=c['hist'] + [z['t29']]))
    quint = {k: [dict(lo=d['lo'], hi=d['hi'], turnout=d['t29'], vota=d['vota29'], sin=d['sin29'], n=d['n']) for d in v] for k, v in R29['quint'].items()}
    low = [dict(tract_code=r['tract_code'], mun_name=r['mun_name'], turnout=r['t29'], pct_ad_vota=r['vot29'] / r['ad29'], pct_ad_sinderecho=r['sin29'] / r['ad29'],
                net_income_equiv=r['net_income_equiv'], pct_foreign=r['pct_foreign'], pct_higher_ed_completed=r['pct_higher_ed_completed'],
                unemployment_rate=r['unemployment_rate'], electorate=r['cens29']) for r in R29['low29']]
    size_hist = {k: h + [R29['size'][k]['t29']] for k, h in R['size_hist'].items()}
    return dict(quint=quint, compare=compare, size_hist=size_hist, indep=R29['indep'], reg=R29['reg29'], corr=R29['corr29'], low=low, totals=totals)


def seo(lang, analytics, verif):
    t = TEXTS[lang]; other = TEXTS['ca' if lang == 'es' else 'es']
    url = BASE + t['url']
    ld = {'@context': 'https://schema.org', '@graph': [{
        '@type': 'AnalysisNewsArticle', '@id': url + '#article', 'headline': t['headline'], 'description': t['desc'], 'inLanguage': lang,
        'url': url, 'mainEntityOfPage': url, 'image': BASE + 'img/compartir/girona.jpg', 'datePublished': PUBLISHED, 'dateModified': MODIFIED,
        'author': {'@type': 'Person', '@id': BASE + 'sobre-mi.html#person', 'name': 'Nacho G. del Álamo', 'url': BASE + 'sobre-mi.html'},
        'publisher': {'@type': 'NewsMediaOrganization', '@id': BASE + '#medio', 'name': 'Mapa Electoral', 'url': BASE,
                      'publishingPrinciples': BASE + 'atlas/politica-editorial/', 'correctionsPolicy': BASE + 'atlas/correcciones/'},
        'license': 'https://creativecommons.org/licenses/by/4.0/', 'isAccessibleForFree': True, 'keywords': t['kw'],
        'contentLocation': {'@type': 'Place', 'name': t['place']},
        'citation': ['https://github.com/dadosdelaplace/pollspain', 'https://github.com/pablogguz/ineAtlas.data', 'https://analisi.transparenciacatalunya.cat/d/irrv-2mfc',
                     'https://www.ciemen.cat/wp-content/uploads/2026/10/El-dret-de-vot-de-les-persones-immigrades-a-Catalunya.pdf'],
        'isPartOf': {'@id': BASE + ('abstencion.html' if lang == 'es' else 'ca.html') + '#article'},
        'workTranslation' if lang == 'es' else 'translationOfWork': {'@id': BASE + other['url'] + '#article'}}]}
    e = lambda x: x.replace('&', '&amp;').replace('"', '&quot;')
    return '\n'.join([
        '<!-- seo -->',
        f'<meta name="description" content="{e(t["desc"])}">',
        '<meta name="author" content="Nacho G. del Álamo">',
        '<meta name="robots" content="index, follow, max-image-preview:large">',
        f'<link rel="canonical" href="{url}">', *verif,
        f'<link rel="alternate" hreflang="es" href="{BASE}girona.html">',
        f'<link rel="alternate" hreflang="ca" href="{BASE}girona-ca.html">',
        f'<link rel="alternate" hreflang="x-default" href="{BASE}girona.html">',
        '<meta property="og:type" content="article">',
        f'<meta property="og:title" content="{e(t["headline"])}">',
        f'<meta property="og:description" content="{e(t["desc"])}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{BASE}img/compartir/girona.jpg">',
        f'<meta property="og:locale" content="{t["locale"]}">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<link rel="license" href="https://creativecommons.org/licenses/by/4.0/">',
        '<script type="application/ld+json">', json.dumps(ld, ensure_ascii=False, indent=1), '</script>',
        analytics, '<!-- /seo -->'])


def build(lang, base, geo):
    G2, EVO2, ELM2, n = geo
    s = base
    # cabecera
    i, j = s.index('<!-- seo -->'), s.index('<!-- /seo -->') + len('<!-- /seo -->')
    old = s[i:j]
    analytics = next(l for l in old.split('\n') if 'Cloudflare Web Analytics' in l)
    verif = [l for l in old.split('\n') if 'site-verification' in l or 'msvalidate' in l]
    s = s[:i] + seo(lang, analytics, verif) + s[j:]
    s = sub_once(s, r'<title>.*?</title>', f'<title>{TEXTS[lang]["title"]}</title>')
    # texto
    i = s.index(START); j = s.index(END, i)
    s = s[:i] + (HERE / f'{lang}_body.html').read_text(encoding='utf-8') + '\n' + s[j:]
    # datos
    s = set_const(s, 'S', summary(), default=float)
    s = set_const(s, 'G', G2, separators=(',', ':'))
    s = set_const(s, 'EVO', EVO2, separators=(',', ':'))
    s = set_const(s, 'ELM', ELM2, separators=(',', ':'))
    s = set_const(s, 'PHOTOS', photos(lang), ensure_ascii=False, separators=(',', ':'))
    txt = json.loads((ROOT / 'src' / 'i18n' / f'txt_{lang}.js').read_text(encoding='utf-8').strip()[len('const TXT = '):].rstrip(';'))
    txt.update(TXT_ES if lang == 'es' else TXT_CA)
    for k, v in zip(['el', 'ab', 'ty', 'yr'], [L29[lang]['el'], 'C26', 'Cong.', '2026']):
        txt[k] = txt[k] + [v]
    s = set_const(s, 'TXT', txt, ensure_ascii=False, separators=(',', ':'))
    # cámara y encuadres
    s = sub_once(s, r'const SCENES = \{.*?\n\};', SCENES)
    s = sub_once(s, r'const PLACES = \{.*?\n\};', 'const PLACES = {};')
    s = sub_once(s, r'const STEP_PLACE = \{[^\n]*\};', 'const STEP_PLACE = ' + json.dumps(STEP_PLACE, ensure_ascii=False) + ';')
    s = replace_once(s, 'const HMAX = 14000;', 'const HMAX = 6000;')
    s = replace_once(s, 'let baseZoom = 7.15;', 'let baseZoom = 8.7;')
    s = replace_once(s, '{ longitude:1.72, latitude:41.72, zoom:7.15, pitch:0, bearing:0 }', '{ ' + PROV + ', pitch:0, bearing:0 }')
    s = replace_once(s, "fetch('calles.json')", "fetch('calles-girona.json')")
    s = sub_once(s, r'const D = \[.*?\];', 'const D = ' + json.dumps([dict({k: d[k] for k in ['d', 'lo', 'hi', 'g', 'm', 'p']}, n=z['t29'])
                                                                    for d, z in zip(R['deciles'], R29['deciles29'])]) + ';')
    if lang == 'ca':
        src = (ROOT / 'src' / 'build_ca.py').read_text(encoding='utf-8')
        pairs = {}
        exec(src[src.index('JS = ['):src.index('\n]\n', src.index('JS = [')) + 3], {'I18N': ROOT / 'src' / 'i18n', 'open': open}, pairs)
        for old, new, _ in pairs['JS']:
            if old.startswith('<title>') or old.startswith('const TXT'):
                continue
            s = s.replace(old, new)
        s = s.replace('"name": "Provincia de Girona"', '"name": "Prov\\u00edncia de Girona"')
    s = con_29n(s, lang)
    out = ROOT / TEXTS[lang]['url']
    out.write_text(s, encoding='utf-8')
    print(out.name, len(s), 'bytes,', n, 'secciones')


L29 = {
    'es': dict(el='Congreso 2026', dt29='Cambio de participación 23J → 29N', hdt29='Subida de la participación desde 2023', more='más subida', pts='puntos',
               abst='Abstención el 29N entre quienes pueden votar', sin='Adultos sin derecho a voto el 29N', novota='Adultos residentes que no votaron el 29N',
               habst='Abstención el 29N (sobre censo)', hsin='Adultos sin derecho a voto el 29N', hnovota='Adultos que no votaron el 29N',
               adultos='Adultos que viven aquí, en personas (29N)', part='Participación 29N', de='de', el_='electores', vs='vs. 23J', p23='Participación 23J',
               div='sección dividida en 2026: datos conjuntos de {n} secciones', div1='la sección cambió de límites o de censo en 2026: sin comparación con 2023', th29='Partic. 29N', th_hist='2015 → 2026', quint='unas 104',
               nov19='noviembre 2019', jul23='julio 2023', nov26='noviembre 2026', cong23='Congreso 2023', cong26='Congreso 2026',
               indep_aria='Participación en 2019, 2023 y 2026 por cuartil de voto independentista', indep_leg='Secciones que mantienen sus límites, agrupadas en cuartos según el voto a ERC, Junts y la CUP en noviembre de 2019',
               size_h='generales 2015–2026', indep_lab='indep.'),
    'ca': dict(el='Congrés 2026', dt29='Canvi de participació 23J → 29N', hdt29='Pujada de la participació des del 2023', more='més pujada', pts='punts',
               abst='Abstenció el 29N entre els qui poden votar', sin='Adults sense dret a vot el 29N', novota='Adults residents que no van votar el 29N',
               habst='Abstenció el 29N (sobre el cens)', hsin='Adults sense dret a vot el 29N', hnovota='Adults que no van votar el 29N',
               adultos='Adults que hi viuen, en persones (29N)', part='Participació 29N', de='de', el_='electors', vs='vs. 23J', p23='Participació 23J',
               div='secció dividida el 2026: dades conjuntes de {n} seccions', div1='la secció va canviar de límits o de cens el 2026: sense comparació amb el 2023', th29='Partic. 29N', th_hist='2015 → 2026', quint='unes 104',
               nov19='novembre 2019', jul23='juliol 2023', nov26='novembre 2026', cong23='Congrés 2023', cong26='Congrés 2026',
               indep_aria='Participació el 2019, el 2023 i el 2026 per quart de vot independentista', indep_leg='Seccions que mantenen els límits, agrupades en quarts segons el vot a ERC, Junts i la CUP el novembre de 2019',
               size_h='generals 2015–2026', indep_lab='indep.'),
}


def con_29n(s, lang):
    """Pone el 29N como elección del mapa, la ficha y los gráficos, con 2023 y 2019 como comparación."""
    t = L29[lang]
    q = lambda x: json.dumps(x, ensure_ascii=False)

    def rsub(s, pattern, repl):  # como sub_once, pero con \\1, \\2 del patrón en el reemplazo
        out, n = re.subn(pattern, repl, s, count=1)
        if n != 1:
            sys.exit(f'No encuentro en la pieza: {pattern[:60]}')
        return out
    # capas: la abstención, los adultos que no votan y los sin derecho son del 29N; las comparaciones con las municipales, de 2023
    s = rsub(s, r"(\n  abst: \{name:)'[^']*'(, f:p=>p\.turnout==null\?null:1-p\.turnout, dom:)\[\.2,\.5\]", r"\1" + q(t['abst']) + r"\2[.12,.42]")
    s = rsub(s, r"(\n  sin:  \{name:)'[^']*'", r"\1" + q(t['sin']))
    s = rsub(s, r"(\n  novota:\{name:)'[^']*'(, f:p=>p\.pct_ad_vota==null\?null:1-p\.pct_ad_vota, dom:)\[\.25,\.75\]", r"\1" + q(t['novota']) + r"\2[.15,.65]")
    s = rsub(s, r"(\n  novota:\{name:)'[^']*'(, f:CV\.novota\.f, dom:)\[\.2,\.8\]", r"\1" + q(t['hnovota']) + r"\2[.15,.7]")
    s = rsub(s, r"(\n  abst:  \{name:)'[^']*'(, f:CV\.abst\.f, dom:)\[\.15,\.6\]", r"\1" + q(t['habst']) + r"\2[.1,.5]")
    s = rsub(s, r"(\n  sin:   \{name:)'[^']*'", r"\1" + q(t['hsin']))
    s = replace_once(s, "p.part_m23==null||p.turnout==null?null:p.part_m23-p.turnout", "p.part_m23==null||p.t2023_07==null?null:p.part_m23-p.t2023_07")
    s = replace_once(s, "p.part_m23==null||p.turnout==null?null:p.turnout-p.part_m23", "p.part_m23==null||p.t2023_07==null?null:p.t2023_07-p.part_m23")
    s = replace_once(s, "p.sin_m23 = c != null && p.adults ? Math.max(0, p.adults - c) / p.adults : null;",
                     "p.sin_m23 = c != null && p.adults23 ? Math.max(0, p.adults23 - c) / p.adults23 : null;")
    # cambio 2023 → 29N
    s = replace_once(s, "\nconst HV = {", "\n" + f"""CV.dt29 = {{name:{q(t['dt29'])}, f:p=>p.dt29, dom:[.04,.2], fmt:v=>v==null?'–':(v>0?'+':'−')+pp(Math.abs(v))+' {t['pts']}', ramp:'plum', hi:{q(t['more'])}}};
const HV = {{""")
    s = replace_once(s, "\nconst narrow = () =>", "\n" + f"""HV.dt29 = {{name:{q(t['hdt29'])}, f:p=>p.dt29==null?null:Math.max(0,p.dt29), dom:[0,.22]}};
const narrow = () =>""")
    # ficha de la sección: 29N con votos, y 2023 debajo
    n = lambda x: "Math.round(" + x + ").toLocaleString('es-ES')"
    i = s.index('function tooltip({ object })')
    j = s.index('\n', s.index('<div class="muted">', i)) + 1
    k = s.index('\n', s.index('<div>Particip', j)) + 1
    s = s[:i] + s[i:j].replace(s[i:j][s[i:j].index('<div class="muted">'):].split('</div>')[0] + '</div>', '<div class="muted">' + t['adultos'] + '</div>') + (
        "    <div>" + t['part'] + ": <b>${pct(p.turnout,1)}</b> <span class=\"muted\">(${" + n('p.voters') + "} " + t['de'] + " ${" + n('p.electorate') + "} " + t['el_'] + ")</span>"
        "${p.k29?` · <b>${p.dt29>0?'+':'−'}${pp(Math.abs(p.dt29))}</b> " + t['pts'] + " " + t['vs'] + "`:`<div class=\"muted\">${GRP29[p.tract_code]>1?" + q(t['div']).replace('{n}', '"+GRP29[p.tract_code]+"') + ":" + q(t['div1']) + "}</div>`}</div>\n"
        "    <div class=\"muted\">" + t['p23'] + ": ${pct(p.t2023_07,1)}</div>\n") + s[k:]
    grp = {k_: v['secciones'] for k_, v in R29['grupos'].items()}
    s = replace_once(s, 'function tooltip({ object })', 'const GRP29 = ' + json.dumps(grp) + ';\nfunction tooltip({ object })')
    # tabla de municipios y minigráficos: cinco generales de 2015 a 2023 y el 29N
    s = replace_once(s, "<th>Partic. 23J</th>", f"<th>{t['th29']}</th>")
    s = replace_once(s, "<th>2015 → 2023</th>", f"<th>{t['th_hist']}</th>")
    s = replace_once(s, "const X=i=>18+i*(w-36)/4,", "const X=i=>18+i*(w-36)/(h.length-1),")
    s = replace_once(s, "const lab=['2015','2016','A19','N19','2023'];", "const lab=['2015','2016','A19','N19','2023','2026']; const L=h.length-1;")
    s = replace_once(s, 'r="${i==4?3.5:2.2}"', 'r="${i==L?3.5:2.2}"')
    s = replace_once(s, "${ys[4]!=null?`<text class=\"lab\" x=\"${X(4)}\" y=\"${Y(ys[4])+14}\" text-anchor=\"middle\">${pct(ys[4])}</text>`:''}",
                     "${ys[L]!=null?`<text class=\"lab\" x=\"${X(L)}\" y=\"${Y(ys[L])+14}\" text-anchor=\"middle\">${pct(ys[L])}</text>`:''}")
    s = sub_once(s, r"\(un[ae]s 107\)", f"({t['quint']})")
    s = replace_once(s, "(c[0].sd*100).toFixed(0)", "(c.find(d=>d.var==='pct_higher_ed_completed').sd*100).toFixed(0)")
    s = replace_once(s, "(c[2].sd).toFixed(0)", "(c.find(d=>d.var==='mean_age').sd).toFixed(0)")
    # voto independentista: participación de 2019, 2023 y 2026 por cuartil
    i = s.index("(function(){ const q=S.indep;"); j = s.index("})();", i) + len("})();")
    s = s[:i] + """(function(){ const q=S.indep;
  const W=620,H=250, x0=150, X=v=>x0+(v-.5)*(W-x0-30)/.35;
  $('#indep').innerHTML=`<div class="tbl"><svg viewBox="0 0 ${W} ${H}" width="100%" style="min-width:460px" role="img" aria-label=""" + q(t['indep_aria']) + """>
  ${[.5,.6,.7,.8].map(t=>`<line x1="${X(t)}" x2="${X(t)}" y1="0" y2="${H-26}" stroke="var(--rule)"/><text x="${X(t)}" y="${H-10}" text-anchor="middle">${t*100}%</text>`).join('')}
  ${q.map((d,i)=>{const y=16+i*54; return `<text class="lab" x="${x0-12}" y="${y+10}" text-anchor="end">${Math.round(d.lo*100)}–${Math.round(d.hi*100)}% """ + t['indep_lab'] + """</text>
   <line x1="${X(d.t23)}" x2="${X(d.t19)}" y1="${y}" y2="${y}" stroke="var(--abst)" stroke-width="3"/>
   <line x1="${X(d.t23)}" x2="${X(d.t29)}" y1="${y+18}" y2="${y+18}" stroke="var(--fg)" stroke-width="2"/>
   <circle cx="${X(d.t19)}" cy="${y}" r="6" fill="var(--vote)"/><circle cx="${X(d.t23)}" cy="${y}" r="6" fill="var(--abst)"/>
   <circle cx="${X(d.t23)}" cy="${y+18}" r="4" fill="var(--abst)" fill-opacity=".45"/><circle cx="${X(d.t29)}" cy="${y+18}" r="6" fill="var(--fg)"/>
   <text x="${X(d.t19)+10}" y="${y+4}">${pct(d.t19)}</text><text x="${X(d.t23)-10}" y="${y+4}" text-anchor="end">${pct(d.t23)}</text>
   <text class="lab" x="${X(d.t29)+10}" y="${y+22}">${pct(d.t29)}</text>`;}).join('')}
  </svg></div><div class="legend3"><span><b style="background:var(--vote)"></b>""" + t['nov19'] + """</span><span><b style="background:var(--abst)"></b>""" + t['jul23'] + """</span><span><b style="background:var(--fg)"></b>""" + t['nov26'] + """</span><span>""" + t['indep_leg'] + """</span></div>`;})();""" + s[j:]
    # deciles de renta: el 29N junto a las tres elecciones de 2023 y 2024
    s = replace_once(s, "X=v=>x0+(v-.40)*(W-x0-32)/.36", "X=v=>x0+(v-.40)*(W-x0-32)/.44")
    s = replace_once(s, "const lo=Math.min(d.g,d.m,d.p), hi=Math.max(d.g,d.m,d.p);", "const lo=Math.min(d.g,d.m,d.p,d.n), hi=Math.max(d.g,d.m,d.p,d.n);")
    s = replace_once(s, '<circle cx="${X(d.g)}" cy="${y}" r="5" fill="${C.g}"/>', '<circle cx="${X(d.g)}" cy="${y}" r="5" fill="${C.g}"/><circle cx="${X(d.n)}" cy="${y}" r="5.5" fill="var(--fg)"/>')
    s = replace_once(s, "${[.45,.55,.65,.75].map(t=>`<line x1=\"${X(t)}\" x2=\"${X(t)}\" y1=\"14\"", "${[.45,.55,.65,.75,.8].map(t=>`<line x1=\"${X(t)}\" x2=\"${X(t)}\" y1=\"14\"")
    s = replace_once(s, f"<b style=\"background:var(--vote)\"></b>{t['cong23']}</span>", f"<b style=\"background:var(--fg)\"></b>{t['cong26']}</span><span><b style=\"background:var(--vote)\"></b>{t['cong23']}</span>")
    # tamaño de municipio: seis generales
    s = replace_once(s, "X=i=>60+i*(W-200)/4, Y=v=>H-30-(v-.55)*(H-50)/.3;", "X=i=>60+i*(W-200)/5, Y=v=>H-30-(v-.55)*(H-50)/.3;")
    s = sub_once(s, r"const lab=\['2015','2016','abr\. 2019','nov\. 2019','2023'\];", "const lab=['2015','2016','abr. 2019','nov. 2019','2023','2026'];")
    s = replace_once(s, "const LY=keys.map(k=>Y(h[k][4])+4);", "const LY=keys.map(k=>Y(h[k][5])+4);")
    s = replace_once(s, '<text class="lab" x="${X(4)+10}" y="${LY[j]}">', '<text class="lab" x="${X(5)+10}" y="${LY[j]}">')
    s = sub_once(s, r"generale?s 2015–2023</h3>", t['size_h'] + "</h3>")
    return s


def calles(base):
    """calles-girona.json: el índice del buscador (calles.json, de toda Cataluña) solo con los municipios de la
    provincia y con los índices de sección renumerados a las 536 secciones de la pieza."""
    tc = get_const(base, 'G')['cols']['tract_code']
    newi = {o: n for n, o in enumerate(i for i, c in enumerate(tc) if c.startswith('17'))}
    d = json.load(open(ROOT / 'calles.json', encoding='utf-8'))
    tr = lambda t: newi[t] if isinstance(t, int) else [[newi[x[0]]] + x[1:] for x in t]
    m = {k: [[n, t, tr(x)] for n, t, x in v] for k, v in d['m'].items() if k.startswith('17')}
    (ROOT / 'calles-girona.json').write_text(json.dumps({'t': d['t'], 'm': m}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


def main():
    base = (ROOT / 'abstencion.html').read_text(encoding='utf-8')
    geo = filter_geo(base)
    calles(base)
    for lang in sys.argv[1:] or ('es', 'ca'):
        build(lang, base, geo)


main()
