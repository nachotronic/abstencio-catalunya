"""Páginas «Elecciones <comunidad> 2027»: /elecciones/autonomicas-2027/<comunidad>/.

Una página por cada comunidad que vota el 23 de mayo de 2027 con lo que busca quien escribe «elecciones madrid 2027»:
cuándo se vota, qué se elige y dónde está la mayoría, quién gobierna, quién se presenta (solo lo anunciado, con la
fuente y su fecha), qué dicen las encuestas (la misma mediana que /encuestas/autonomicas-2027/) y el resultado de 2023.
Las páginas de territorio (/elecciones/<comunidad>/) se quedan como están: hablan de las generales.

Decisión de Nacho del 17-12-2026 (plan «SEO y GEO para el 23-M»). Primero, muestra con Madrid y Asturias.

Las cifras de 2023 son las oficiales de cada comunidad; donde la web oficial no se puede abrir desde la nube se cotejan
dos fuentes y se dice en FUENTES_2023. Cada candidatura lleva la noticia que la anuncia: si no hay anuncio, no se pone.

Uso, desde la raíz:  python3 src/elecciones_2027.py
Escribe las páginas, las añade a elecciones/sitemap.xml y les pone iconos y tipografía de titulares (iconos.py y
titulares.py). territorios.py, que reescribe ese sitemap, también las incluye.
"""
import html, importlib.util, json, pathlib, re, sys
from datetime import date

sys.dont_write_bytecode = True
RAIZ = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('encuestas_autonomicas', RAIZ / 'encuestas/src/autonomicas.py')
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)   # mediana de las encuestas, colores y nombres de partido
c = A.c                       # cabecera, nav, estilos y fechas de /encuestas/
e = html.escape

RUTA = 'elecciones/autonomicas-2027'
URL = f'{c.BASE}/{RUTA}/'
PUBLICADO = '2026-12-21'
ACTUALIZADO = '2026-12-21'
pc = lambda v, d=1: f'{v:.{d}f}'.replace('.', ',') + ' %'
num = lambda n: f'{n:,}'.replace(',', '.')

# ---------- datos de cada comunidad ----------
# r2023: votos de cada candidatura (y escaños); 'otros' = resto de candidaturas sin escaño; válidos incluye el voto en blanco.
CCAA = {
    'comunidad-de-madrid': dict(
        nombre='Comunidad de Madrid', corto='Madrid', territorio='madrid', capital='madrid',
        titulo='Elecciones Comunidad de Madrid 2027: candidatos y encuestas',
        h1='Elecciones a la Asamblea de Madrid del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 la Comunidad de Madrid elige 143 diputados; la mayoría absoluta está en 72. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='la Asamblea de Madrid', escanos=143, mayoria=72, escanos_23=135, mayoria_23=68,
        reparto='Toda la comunidad es una sola circunscripción, y solo reparten escaños las listas que pasan del 5 % de los votos válidos. '
                'La Asamblea tiene un diputado por cada 50.000 habitantes: con el padrón de 2026 pasa de 135 a 143.',
        gobierno=('Isabel Díaz Ayuso (PP), presidenta desde 2019. Gobierna sola: el PP sacó 70 de los 135 escaños en 2023, '
                  'dos por encima de la mayoría absoluta.'),
        r2023=dict(votantes=3413819, participacion=65.49, nulos=34342, blancos=35107, validos=3379477,
                   listas=[('PP', 'PP', 1599186, 70), ('MM-VQ', 'Más Madrid', 620631, 27), ('PSOE', 'PSOE', 614296, 27),
                           ('VOX', 'Vox', 248379, 11), ('PODEMOS-IU-AV', 'Podemos-IU-Alianza Verde', 161032, 0),
                           ('CS', 'Ciudadanos', 52925, 0), ('PACMA', 'PACMA', 23451, 0)]),
        fuentes_2023=[('https://es.wikipedia.org/wiki/Elecciones_a_la_Asamblea_de_Madrid_de_2023',
                       'Wikipedia, elecciones a la Asamblea de Madrid de 2023 (cita el escrutinio de la Comunidad de Madrid)'),
                      ('https://www.bocm.es/boletin/CM_Orden_BOCM/2023/06/09/BOCM-20230609-72.PDF',
                       'BOCM, 9-6-2023: resultados oficiales de la Junta Electoral')],
        candidatos=[
            ('PP', 'Isabel Díaz Ayuso', 'Presidenta desde 2019. En mayo de 2025, preguntada por 2027, dijo que «no tiene previsto dejarlo».',
             'https://www.ultimahora.es/noticias/comunidades/2025/05/31/2398777/reivindica-gestion-madrid-centrada-gobernar-horizonte-puesto-continuidad-ayuso-2027.html',
             'Europa Press, 31-5-2025'),
            ('PSOE', 'Óscar López', 'Proclamado candidato el 11 de julio de 2026, sin votación: la otra aspirante no reunió los avales.',
             'https://www.elindependiente.com/espana/2026/07/11/oscar-lopez-sera-el-candidato-del-psoe-a-la-comunidad-de-madrid-tras-no-lograr-avales-su-rival-en-las-primarias/',
             'El Independiente, 11-7-2026'),
            ('MM-VQ', 'Mónica García', 'Encabeza la candidatura «En Madrid hay partido» que la dirección de Más Madrid presentó a sus primarias el 19 de junio de 2026.',
             'https://www.eldiario.es/politica/ultima-hora-actualidad-politica-directo_6_13316688_1123661.html', 'elDiario.es, 19-6-2026'),
            ('PODEMOS', 'Ione Belarra', 'Anunció el 13 de junio de 2026 que será la candidata de Podemos a la Comunidad.',
             'https://www.eldiario.es/politica/ione-belarra-sera-candidata-comunidad-madrid_1_13299542.html', 'elDiario.es, 13-6-2026')],
        sin_candidato='De Vox no hemos encontrado ningún anuncio de candidatura.',
        piezas=[('asamblea-madrid-143-diputados-23m', 'La Asamblea'), ('madrid-mas-madrid-psoe-empate-27-23m', 'Rarezas del 23-M')],
    ),
    'asturias': dict(
        nombre='Asturias', corto='Asturias', territorio='asturias', capital='oviedo',
        titulo='Elecciones Asturias 2027: candidatos y encuestas',
        h1='Elecciones a la Junta General de Asturias del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 Asturias elige los 45 diputados de la Junta General; la mayoría absoluta está en 23. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='la Junta General del Principado', escanos=45, mayoria=23, escanos_23=45, mayoria_23=23,
        reparto='Se vota en tres circunscripciones. En 2023 la central eligió 34 diputados; la occidental, 6, y la oriental, 5.',
        gobierno=('Adrián Barbón (PSOE), presidente desde 2019. Gobierna en coalición con Convocatoria por Asturies (IU, Más País e '
                  'Izquierda Asturiana); fue investido en 2023 con 23 votos, los justos, gracias al escaño de Podemos.'),
        r2023=dict(votantes=545002, participacion=56.85, nulos=7979, blancos=9523, validos=537023,
                   listas=[('PSOE', 'PSOE', 195999, 19), ('PP', 'PP', 175131, 17), ('VOX', 'Vox', 54273, 4),
                           ('IU-MP-IAS', 'Convocatoria por Asturies', 40774, 3), ('PODEMOS', 'Podemos', 21052, 1),
                           ('FORO', 'Foro', 19652, 1)]),
        fuentes_2023=[('https://es.wikipedia.org/wiki/Elecciones_a_la_Junta_General_del_Principado_de_Asturias_de_2023',
                       'Wikipedia, elecciones a la Junta General de 2023 (cita el escrutinio del Principado)'),
                      ('https://www.idpbarcelona.net/docs/public/iccaa/2023/asturias_2023.pdf',
                       'Instituto de Derecho Público, Informe Comunidades Autónomas 2023: Asturias')],
        candidatos=[
            ('PSOE', 'Adrián Barbón', 'Presidente desde 2019. Confirmó el 12 de septiembre de 2026 que se presenta a la reelección.',
             'https://www.diariodeleon.es/nacional/260912/2097148/adrian-barbon-confirma-presentara-elecciones-autonomicas-2027.html',
             'EFE, 12-9-2026')],
        sin_candidato='Del PP, Vox, Convocatoria por Asturies, Podemos y Foro no hemos encontrado un anuncio formal de candidatura.',
        piezas=[('asturias-barbon-mayoria-escano-podemos-23m', 'Rarezas del 23-M')],
    ),
}

CSS = """<style>
.claves{display:grid;grid-template-columns:repeat(auto-fill,minmax(12.5rem,1fr));gap:.7rem;margin:1.2rem 0 1.6rem;font-family:var(--ui)}
.claves div{border:1px solid var(--rule);border-radius:8px;padding:.7rem .85rem;background:var(--surface)}
.claves b{display:block;font-size:1.35rem;line-height:1.15}
.claves span{display:block;color:var(--muted);font-size:.88rem;line-height:1.3;margin-top:.2rem}
.cand{font-family:var(--ui);list-style:none;padding:0;margin:1rem 0}
.cand li{display:grid;grid-template-columns:6px 1fr;gap:.75rem;padding:.65rem 0;border-top:1px solid var(--rule)}
.cand li i{border-radius:3px}
.cand b{font-size:1.05rem}
.cand small{display:block;color:var(--muted);font-size:.9rem;line-height:1.4;margin-top:.15rem}
.res{font-family:var(--ui);margin:1rem 0}
.res .f{display:grid;grid-template-columns:11rem 1fr 7.2rem;align-items:center;gap:.5rem;margin:.35rem 0;font-size:.93rem}
.res .b{position:relative;height:18px;background:var(--grid);border-radius:3px}
.res .b i{position:absolute;left:0;top:0;bottom:0;border-radius:3px}
.res .v{text-align:right;font-variant-numeric:tabular-nums}
.res .v small{display:block;color:var(--muted);font-size:.78rem}
@media (max-width:520px){.res .f{grid-template-columns:7.4rem 1fr 6rem}}
</style>"""


def color(sigla):
    return A.COLOR.get(sigla, '#9a9396')


def barras_2023(cc):
    r = cc['r2023']
    top = max(v for _, _, v, _ in r['listas'])
    out = '<div class="res">'
    for sigla, nombre, votos, esc in r['listas']:
        p = votos / r['validos'] * 100
        out += (f'<div class="f"><span>{e(nombre)}</span><span class="b"><i style="width:{votos / top * 100:.1f}%;background:{color(sigla)}"></i></span>'
                f'<span class="v">{pc(p)}<small>{esc} escaño{"s" if esc != 1 else ""}</small></span></div>')
    return out + '</div>'


def tabla_2023(cc):
    r = cc['r2023']
    suma = sum(v for _, _, v, _ in r['listas'])
    otros = r['validos'] - r['blancos'] - suma
    filas = ''.join(f'<tr><td><i class="pt" style="background:{color(s)}"></i>{e(n)}</td><td class="n">{num(v)}</td>'
                    f'<td class="n">{pc(v / r["validos"] * 100, 2)}</td><td class="n">{esc}</td></tr>' for s, n, v, esc in r['listas'])
    filas += (f'<tr><td>Otras candidaturas</td><td class="n">{num(otros)}</td><td class="n">{pc(otros / r["validos"] * 100, 2)}</td><td class="n">0</td></tr>'
              f'<tr><td>En blanco</td><td class="n">{num(r["blancos"])}</td><td class="n">{pc(r["blancos"] / r["validos"] * 100, 2)}</td><td class="n">–</td></tr>'
              f'<tr class="mayoria"><td><b>Votos válidos</b></td><td class="n"><b>{num(r["validos"])}</b></td><td class="n">100 %</td><td class="n"><b>{cc["escanos_23"]}</b></td></tr>')
    return ('<div class="tbl"><table><thead><tr><th>Candidatura</th><th class="n">Votos</th><th class="n">% válidos</th><th class="n">Escaños</th></tr></thead>'
            f'<tbody>{filas}</tbody></table></div>')


def frase_2023(cc):
    r = cc['r2023']
    l = r['listas']
    g, s = l[0], l[1]
    t = (f'En las autonómicas del 28 de mayo de 2023 ganó el {g[1]} con el {pc(g[2] / r["validos"] * 100)} de los votos válidos y {g[3]} '
         f'de los {cc["escanos_23"]} escaños; ')
    t += ('mayoría absoluta, que estaba en ' + str(cc['mayoria_23'])) if g[3] >= cc['mayoria_23'] else f'la mayoría absoluta estaba en {cc["mayoria_23"]}'
    t += f'. Segundo fue el {s[1]} ({pc(s[2] / r["validos"] * 100)}, {s[3]} escaños). Votó el {pc(r["participacion"], 2)} del censo.'
    return t.replace('el Más Madrid', 'Más Madrid').replace('el Vox', 'Vox')


def pagina(slug, cc, res, vecinas):
    url = f'{URL}{slug}/'
    pre = '../../../'
    r = res[slug]
    encuestas = A.frase(dict(cc, slug=slug, escanos=cc['escanos_23'], mayoria=cc['mayoria_23']), r)
    n_enc = len(r['encs'])
    claves = [(f'{cc["escanos"]}', f'diputados de {cc["camara"]}' + (f' ({cc["escanos_23"]} en 2023)' if cc['escanos'] != cc['escanos_23'] else '')),
              (f'{cc["mayoria"]}', 'escaños para la mayoría absoluta'),
              ('23 de mayo', f'de 2027, el mismo día que las municipales'),
              (pc(cc['r2023']['participacion']), 'votó en 2023')]
    cand = ''.join(f'<li><i style="background:{color(s)}"></i><div><b>{e(nombre)}</b> · {e(A.NOMBRE.get(s, s))}<small>{e(texto)} '
                   f'<a href="{u}">{e(fu)}</a></small></div></li>' for s, nombre, texto, u, fu in cc['candidatos'])
    sigue = ''.join(f'<li><a href="{pre}actualidad/{p}/"><span class="kicker">{e(k)}</span><b>{e(A.titular_pieza(p) or p)}</b></a></li>'
                    for p, k in cc['piezas'] if A.titular_pieza(p))
    hist = A.PIEZAS[slug][0]
    sigue += (f'<li><a href="{pre}actualidad/{cc["capital"]}-municipales-23m/"><span class="kicker">Municipales 2023</span><b>{e(A.titular_pieza(cc["capital"] + "-municipales-23m"))}</b></a></li>'
              f'<li><a href="{pre}actualidad/calendario-elecciones-mayo-2027-23m/"><span class="kicker">Calendario</span><b>{e(A.titular_pieza("calendario-elecciones-mayo-2027-23m"))}</b></a></li>'
              f'<li><a href="{pre}actualidad/{hist}-historia-electoral/"><span class="kicker">Las comunidades en las urnas</span><b>Toda la historia electoral {e(A.de(slug, cc["nombre"]))}</b></a></li>'
              f'<li><a href="{pre}elecciones/{cc["territorio"]}/"><span class="kicker">Por territorio</span><b>{e(cc["nombre"])} en las elecciones generales del 29N</b></a></li>')
    nom = A.con_art(slug, cc['nombre'])
    faq = [(f'¿Cuándo son las próximas elecciones {A.de(slug, cc["nombre"])}?',
            f'El domingo 23 de mayo de 2027, el mismo día que las municipales en toda España. Se eligen los {cc["escanos"]} diputados de {cc["camara"]}.'),
           (f'¿Cuántos escaños hacen falta para la mayoría absoluta en {cc["camara"]}?',
            f'{cc["mayoria"]} de {cc["escanos"]}.' + (f' En 2023, con {cc["escanos_23"]} diputados, eran {cc["mayoria_23"]}.' if cc['escanos'] != cc['escanos_23'] else '')),
           (f'¿Quién se presenta a las elecciones {A.de(slug, cc["nombre"])} de 2027?',
            ' '.join(f'{A.NOMBRE.get(s, s)}: {n}.' for s, n, *_ in cc['candidatos']) + ' ' + cc['sin_candidato']),
           (f'¿Quién gobierna en {nom}?', cc['gobierno']),
           (f'¿Quién ganó las elecciones de 2023 en {nom}?', frase_2023(cc)),
           ('¿Qué dicen las encuestas?', encuestas)]
    jsonld = [{'@context': 'https://schema.org', '@type': 'Article', '@id': url + '#articulo', 'headline': cc['h1'], 'description': cc['desc'],
               'url': url, 'mainEntityOfPage': url, 'inLanguage': 'es', 'datePublished': PUBLICADO, 'dateModified': ACTUALIZADO,
               'image': [f'{c.BASE}/img/compartir/encuestas.jpg'],
               'about': [{'@type': 'Thing', 'name': f'Elecciones autonómicas {A.de(slug, cc["nombre"])} de 2027'},
                         {'@type': 'AdministrativeArea', 'name': cc['nombre']}],
               'author': {'@type': 'Person', 'name': c.AUTOR, 'url': c.BASE + '/sobre-mi.html'}, 'publisher': c.MEDIO, 'isAccessibleForFree': True},
              {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                  {'@type': 'ListItem', 'position': 1, 'name': 'Por territorio', 'item': f'{c.BASE}/elecciones/'},
                  {'@type': 'ListItem', 'position': 2, 'name': cc['nombre'], 'item': f'{c.BASE}/elecciones/{cc["territorio"]}/'},
                  {'@type': 'ListItem', 'position': 3, 'name': 'Elecciones de 2027', 'item': url}]},
              {'@context': 'https://schema.org', '@type': 'FAQPage', '@id': url + '#preguntas', 'inLanguage': 'es',
               'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]
    fuentes = ' · '.join(f'<a href="{u}">{e(t)}</a>' for u, t in cc['fuentes_2023'])
    actual = c.fecha_larga(ACTUALIZADO)
    cuerpo = f"""<main>
<p class="kicker"><a href="{pre}elecciones/">Por territorio</a> · <a href="{pre}elecciones/{cc['territorio']}/">{e(cc['nombre'])}</a> · Elecciones de 2027</p>
<h1 data-miga="{e(cc['corto'])} 2027">{e(cc['h1'])}</h1>
<p class="dek">{e(nom[0].upper() + nom[1:])} vota el domingo 23 de mayo de 2027. Lo que se sabe hoy: quién se presenta, qué dicen las encuestas y qué pasó en 2023.</p>
<p class="firma">Por <a href="{pre}sobre-mi.html">{c.AUTOR}</a> · Actualizado el <time datetime="{ACTUALIZADO}">{actual}</time></p>
<div class="claves">{''.join(f'<div><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in claves)}</div>
<p>{e(cc['reparto'])}</p>
<h2>Quién gobierna</h2>
<p>{e(cc['gobierno'])}</p>
<h2>Quién se presenta</h2>
<p class="src">Solo las candidaturas anunciadas, con la noticia que lo cuenta. Las listas oficiales se proclaman a finales de abril de 2027.</p>
<ul class="cand">{cand}</ul>
<p>{e(cc['sin_candidato'])}</p>
<h2>Qué dicen las encuestas</h2>
<p>{e(encuestas)}</p>
<figure><figcaption><span class="t">Mediana de las encuestas del último año y resultado de 2023</span><span class="s">La barra es la mediana; la raya vertical, el resultado de 2023.</span></figcaption>
{A.barras(r, r['encs'])}</figure>
<p><a href="{pre}encuestas/autonomicas-2027/{slug}/">Las {n_enc} encuestas publicadas desde 2023, una a una y con su fuente</a></p>
<h2>El resultado de 2023</h2>
<p>{e(frase_2023(cc))}</p>
<figure><figcaption><span class="t">Autonómicas del 28 de mayo de 2023 {e(A.de(slug, cc['nombre']))}</span><span class="s">Porcentaje sobre votos válidos y escaños de cada candidatura.</span></figcaption>
{barras_2023(cc)}</figure>
{tabla_2023(cc)}
<p class="src">Fuentes: {fuentes}. Votos válidos = votos a candidaturas + votos en blanco.</p>
<h2>Preguntas frecuentes</h2>
<div class="faq">{''.join(f'<details><summary><h3>{e(q)}</h3></summary><p>{e(a)}</p></details>' for q, a in faq)}</div>
<h2>Las otras elecciones autonómicas del 23 de mayo</h2>
<ul class="casas">{''.join(f'<li><a href="{pre}encuestas/autonomicas-2027/{s}/">{e(n)}</a></li>' for s, n in vecinas)}</ul>
<h2>Sigue leyendo</h2><ul class="sigue">{sigue}</ul>
<footer>Mapa Electoral · Datos con licencia <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> · <a href="{pre}atlas/politica-editorial/">Política editorial</a></footer>
</main>"""
    estilos = c.ESTILOS + A.CSS + CSS + '<style>.casas{columns:2;font-family:var(--ui);font-size:.95rem;padding-left:1.1rem}@media (max-width:520px){.casas{columns:1}}</style>'
    pag = (c.cabecera(cc['titulo'], cc['desc'], url, f'{c.BASE}/img/compartir/encuestas.jpg', jsonld)
           .replace('<title>' + e(cc['titulo']) + '</title>', '<title>' + e(cc['titulo'] + ' · Mapa Electoral') + '</title>', 1)
           + estilos + c.CSS_SITIO + '\n</head>\n<body>\n' + c.nav(pre, 'Por territorio') + '\n' + cuerpo + '\n</body>\n</html>\n')
    return c.fechas_meta(pag, PUBLICADO, ACTUALIZADO)


def rutas():
    """Rutas (relativas a la raíz) de las páginas escritas, para el sitemap de elecciones/."""
    return sorted(f'{RUTA}/{p.parent.name}/' for p in (RAIZ / RUTA).glob('*/index.html'))


def sitemap():
    f = RAIZ / 'elecciones/sitemap.xml'
    t = f.read_text(encoding='utf-8')
    t = re.sub(rf'  <url><loc>{re.escape(URL)}[^<]*</loc>(<lastmod>[^<]*</lastmod>)?</url>\n', '', t)
    nuevas = ''.join(f'  <url><loc>{c.BASE}/{r}</loc><lastmod>{ACTUALIZADO}</lastmod></url>\n' for r in rutas())
    f.write_text(t.replace('</urlset>', nuevas + '</urlset>'), encoding='utf-8')


def main():
    datos = json.loads(A.DATOS.read_text(encoding='utf-8'))
    hoy = date.fromisoformat(ACTUALIZADO)
    res = {}
    for slug in CCAA:
        cc = dict(datos['ccaa'][slug], slug=slug)
        res[slug] = A.resumen(slug, cc, hoy)
    nombres = [(s, x['nombre']) for s, x in datos['ccaa'].items()]
    sys.path.insert(0, str(RAIZ / 'src'))
    import iconos, titulares
    for slug, cc in CCAA.items():
        f = RAIZ / RUTA / slug / 'index.html'
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(pagina(slug, cc, res, [x for x in nombres if x[0] != slug]), encoding='utf-8')
        iconos.procesa(f)
        titulares.procesa(f)
        print(f.relative_to(RAIZ))
    sitemap()


if __name__ == '__main__':
    main()
