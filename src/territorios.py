"""Páginas de entrada por territorio y por tema en /elecciones/.

- /elecciones/: índice de comunidades y provincias.
- /elecciones/<comunidad>/ y /elecciones/<comunidad>/<provincia>/: resultado del 23J, serie de las 16 generales
  desde 1977, voto por renta de sus secciones censales, municipios principales y enlaces a las piezas del sitio
  sobre ese territorio. Las comunidades de una sola provincia no tienen página de provincia.
- /elecciones/mapa-electoral-seccion-censal/ y /elecciones/voto-y-renta-por-barrios/: páginas temáticas.

- /municipio/<provincia>/<municipio>/: una página por municipio de más de 1.000 habitantes (y cada capital), con índices
  en /municipio/ y /municipio/<provincia>/. Hasta octubre de 2026 estaban en /elecciones/<comunidad>/<provincia>/<municipio>/;
  ahí queda una redirección (meta refresh inmediato + canonical, lo más parecido a un 301 que permite GitHub Pages).
- /temas/<tema>/: páginas nodales que reúnen las piezas de Actualidad y del Atlas de cada tema, las páginas de datos
  y los municipios que esas piezas citan (src/territorios_rutas.py, TEMAS).
Ninguna cifra se escribe a mano: salen de las descargas públicas del mapa (src/territorios_datos.py).
Cada frase con cifras va marcada como dato o patrón, como en el resto del sitio.

Uso (después de regenerar el mapa y el Atlas):  python3 src/territorios.py && python3 src/seo.py
"""
import datetime, json, pathlib, re, sys, unicodedata
import pandas as pd
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'atlas' / 'src'))
import territorios_datos as T  # noqa: E402
import mapas_svg as MS  # noqa: E402
import territorios_barrios as TB  # noqa: E402
import esquema  # noqa: E402
import insertar_municipio as INS  # noqa: E402
import paginas as atlas  # noqa: E402  (estilos, piezas y titulares del Atlas)
from piezas import piezas  # noqa: E402
from piezas2 import piezas2  # noqa: E402
from piezas3 import piezas3  # noqa: E402

BASE = esquema.BASE
OUT = ROOT / 'elecciones'
PUBLICADO = '2026-10-13'
ACTUALIZADO = '2026-11-09'   # cámbiala a mano cuando cambien los datos o el texto
ACT_29N = '2026-12-14'   # comunidades, provincias y fichas escritas con el 29N como resultado principal (Nacho, 14-12)
ACT_MUN = '2026-11-30'   # fichas de municipio y de barrio: 30-11, fuera dónde votar, mesas, voto por correo y encuesta (Nacho)
LASTMOD = {}   # fecha propia en el sitemap de las páginas que cambian más a menudo que ACTUALIZADO
BARRIOS_PUBLICADO = '2026-10-22'   # fichas de barrio
# Noche del 29N: con True, el título, la descripción y la cabecera de cada ficha de municipio pasan a «Resultados del 29N en X».
# Se cambia a True (y se reconstruye) cuando Interior publique los primeros datos; el escrutinio en directo de la ficha
# (generales-2026/directo-municipio.js) se enciende solo con la URL de directo.url en generales-2026/data/meta.json.
NOCHE_29N = False
SITIO = 'Mapa Electoral'
LICENCIA = 'https://creativecommons.org/licenses/by/4.0/'

from territorios_rutas import PROV_SLUG, CCAA, PROV_CCAA, PROV_NOMBRE, ruta_provincia, ACTUALIDAD_LUGAR, ACTUALIDAD_MUNICIPIO, TEMA_RENTA, TEMA_SECCION, \
    TEMA_PARTICIPACION, TEMA_MUNICIPIOS, ESCANOS_2023, ESCANOS_2026, es_29n, TEMAS, slug, ruta_municipio, ruta_municipio_antigua  # noqa: E402

# ---------- formato ----------
def pct(x, d=1):
    return '—' if x is None else f'{x * 100:.{d}f}'.replace('.', ',') + ' %'


def num(x):
    return f'{int(round(x)):,}'.replace(',', '.')


def euros(x):
    return num(x) + ' €'


def h1_de(ruta):
    f = ROOT / ruta / 'index.html'
    if not f.exists():
        return None
    m = re.search(r'<h1[^>]*>(.*?)</h1>', f.read_text(encoding='utf-8'), re.S)
    return ' '.join(re.sub(r'<[^>]+>', '', m.group(1)).split()) if m else None


def tipo(t):
    return f'<span class="tipo {"t-patron" if t == "Patrón" else "t-dato"}">{t}</span>'


def p_(t, texto):
    return f'<p>{tipo(t)}{texto}</p>'


# ---------- piezas relacionadas ----------
def piezas_atlas():
    C = json.loads((ROOT / 'atlas' / 'src' / 'cifras.json').read_text())
    todas = [q for q in piezas(C) + piezas2(C) + piezas3(C) if q['revisado']]
    for q in todas:
        q['_provs'] = set(atlas.provincias(q))
        q['_muns'] = set(atlas.municipios(q))   # se consulta en cada una de las 3.133 páginas de municipio
    return todas


ATLAS = piezas_atlas()


def publicada(slug):
    """Fecha de publicación (ISO) de una pieza de Actualidad, leída de su JSON-LD."""
    f = ROOT / 'actualidad' / slug / 'index.html'
    m = re.search(r'"datePublished": *"([0-9-]{10})', f.read_text(encoding='utf-8')) if f.exists() else None
    return m.group(1) if m else ''


def actualidad_de(slugs, raiz):
    """Piezas de Actualidad, la más reciente primero y con su fecha: (url relativa, titular, sección)."""
    out = [(publicada(s), s, t) for s in slugs if (t := h1_de(f'actualidad/{s}'))]
    out.sort(reverse=True)
    return [(f'{raiz}actualidad/{s}/', t, f'Actualidad · {fecha(d)}' if d else 'Actualidad') for d, s, t in out]


def relacionadas(provs, nivel):
    """Piezas de Actualidad (las nuevas primero) y del Atlas sobre alguna de esas provincias: (url relativa, titular, sección)."""
    raiz = '../' * nivel
    out = actualidad_de([s for s, ps in ACTUALIDAD_LUGAR.items() if set(ps) & set(provs)], raiz)
    out += [(f'{raiz}atlas/{atlas.ruta_pieza(q).replace("index.html", "")}', atlas.titular(q), 'Atlas') for q in ATLAS if q['_provs'] & set(provs)]
    return out


# ---------- gráficos SVG (sin JavaScript), siempre con el color de cada partido ----------
def blancos(r):
    """Votos en blanco y su porcentaje sobre voto válido: lo que queda del voto válido tras las candidaturas."""
    if not r.get('validos'):
        return None, None
    b = max(0, round(r['validos'] - sum(v or 0 for v in r['votos'].values())))
    return b, b / r['validos']


def fila_blancos(r, ref):
    nb, pb = blancos(r)
    return [] if nb is None else [['En blanco', pct(pb), num(nb), pct(blancos(ref)[1])]]


def barras(r, ref=None, nombres=None):
    nombres = nombres or {}
    fams = [c for c in T.FAM if c != 'OTROS' and (r['pct'][c] or 0) >= 0.01]
    fams.sort(key=lambda c: -r['pct'][c])
    fams.append('OTROS')
    if blancos(r)[0] is not None:
        fams.append('BLANCO')   # el voto válido incluye los blancos: sin esta barra no suma 100
    val = lambda x, c: (blancos(x)[1] if c == 'BLANCO' else x['pct'][c])
    alto, w0, w = 30, 150, 560
    mx = max(val(r, c) or 0 for c in fams)
    filas = []
    for i, c in enumerate(fams):
        v = val(r, c) or 0
        y = i * alto
        ancho = (w - w0 - 70) * v / mx
        filas.append(f'<text x="{w0 - 8}" y="{y + 19}" text-anchor="end" class="et">{"En blanco" if c == "BLANCO" else escape(nombres.get(c, T.NOMBRE[c]))}</text>'
                     f'<rect x="{w0}" y="{y + 6}" width="{ancho:.1f}" height="18" rx="2" fill="{"#c8c8c8" if c == "BLANCO" else T.COLOR[c]}"/>'
                     f'<text x="{w0 + ancho + 6:.1f}" y="{y + 19}" class="va">{pct(v)}</text>')
        if ref is not None and val(ref, c) is not None:
            xr = w0 + (w - w0 - 70) * val(ref, c) / mx
            if xr <= w - 70:
                filas.append(f'<line x1="{xr:.1f}" x2="{xr:.1f}" y1="{y + 3}" y2="{y + 27}" class="ref"/>')
    h = len(fams) * alto + 4
    return (f'<svg class="graf" viewBox="0 0 {w} {h}" role="img" aria-label="Voto por partido">'
            f'<style>.et,.va{{font:13px var(--sans);fill:var(--fg)}}.va{{fill:var(--muted)}}.ref{{stroke:var(--fg);stroke-width:2;stroke-dasharray:3 2}}</style>'
            + ''.join(filas) + '</svg>')


def lineas(serie):
    """Voto de las familias que alguna vez pasan del 10 % en el territorio, en todas las generales desde 1977 (y el 29N si lo hay)."""
    ys = anios(serie)
    fams = [c for c in T.FAM if c != 'OTROS' and max((serie[y]['pct'][c] or 0) for y in ys) >= 0.10]
    w, h, x0, x1, y0, y1 = 640, 300, 36, 560, 14, 270
    mx = max(max((serie[y]['pct'][c] or 0) for y in ys) for c in fams)
    tope = min(1, (int(mx * 10) + 1) / 10)
    X = lambda i: x0 + (x1 - x0) * i / (len(ys) - 1)
    Y = lambda v: y1 - (y1 - y0) * v / tope
    g = []
    for k in range(0, int(round(tope * 100)) + 1, 10):
        g.append(f'<line x1="{x0}" x2="{x1}" y1="{Y(k / 100):.1f}" y2="{Y(k / 100):.1f}" class="rej"/><text x="{x0 - 6}" y="{Y(k / 100) + 4:.1f}" text-anchor="end" class="ej">{k}</text>')
    for i, y in enumerate(ys):
        if i % 3 == 0 or i == len(ys) - 1:
            g.append(f'<text x="{X(i):.1f}" y="{y1 + 18}" text-anchor="middle" class="ej">{y[:4]}</text>')
    finales = []
    for c in fams:
        pts = [(X(i), Y(serie[y]['pct'][c])) for i, y in enumerate(ys) if serie[y]['pct'][c]]
        tramos, actual = [], []
        for i, y in enumerate(ys):   # sin línea donde la familia no se presentó
            v = serie[y]['pct'][c]
            if v:
                actual.append(f'{X(i):.1f},{Y(v):.1f}')
            elif actual:
                tramos.append(actual); actual = []
        if actual:
            tramos.append(actual)
        for t in tramos:
            g.append(f'<polyline points="{" ".join(t)}" fill="none" stroke="{T.COLOR[c]}" stroke-width="2.5" stroke-linejoin="round"/>')
        if pts:
            ult = serie[ys[-1]]['pct'][c]
            if ult:
                finales.append([Y(ult), c])
            else:   # partido desaparecido (UCD, CDS, Cs...): etiqueta donde acaba su línea
                xa, ya = pts[-1]
                g.append(f'<text x="{xa:.1f}" y="{ya - 6:.1f}" text-anchor="middle" class="lb" fill="{T.COLOR[c]}">{escape(T.NOMBRE[c].split(" /")[0])}</text>')
    finales.sort()
    for i in range(1, len(finales)):   # que no se monten las etiquetas
        finales[i][0] = max(finales[i][0], finales[i - 1][0] + 14)
    for yy, c in finales:
        g.append(f'<text x="{x1 + 6}" y="{yy + 4:.1f}" class="lb" fill="{T.COLOR[c]}">{escape(T.NOMBRE[c].split(" /")[0])}</text>')
    return (f'<svg class="graf" viewBox="0 0 {w} {h}" role="img" aria-label="Voto por partido en las generales de 1977 a ' + T.etiqueta(ys[-1])[-4:] + '">'
            '<style>.ej{font:12px var(--sans);fill:var(--muted)}.rej{stroke:var(--rule)}.lb{font:600 12px var(--sans)}</style>'
            + ''.join(g) + '</svg>')


def anios(serie):
    """Las elecciones de la serie: de 1977 al 29N de 2026 si el territorio tiene resultado del 29N; si no, hasta 2023."""
    return T.GENERALES29 if serie.get(T.Y29N) and serie[T.Y29N].get('validos') else T.GENERALES


def ultima(serie):
    return anios(serie)[-1]


# ---------- bloques de texto y tablas ----------
def tabla(caption, cab, filas, num_desde=1):
    th = ''.join(f'<th scope="col"{" class=\"n\"" if i >= num_desde else ""}>{c}</th>' for i, c in enumerate(cab))
    tr = ''.join('<tr><th scope="row">' + f[0] + '</th>' + ''.join(f'<td class="n">{x}</td>' for x in f[1:]) + '</tr>' for f in filas)
    return f'<div class="tbl"><table><caption>{caption}</caption><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


# Nombre propio de la familia en la comunidad, para el texto (las tablas usan el de la familia)
REGIONAL = {'cataluna': {'PSOE': 'PSC', 'JUNTS': 'Junts'}}


def entradilla(nombre, en, r, serie, ccaa=None):
    """Resumen de arriba: la última elección del territorio (el 29N si tiene resultado) frente a la anterior, y desde 1977.
    `r` se ignora si hay 29N: se usa el de la serie."""
    ys = anios(serie)
    y = ys[-1]
    r = serie[y]
    r0 = serie[T.ULTIMA] if y == T.Y29N else None
    esp = T.ESPANA29 if y == T.Y29N else T.ESPANA
    g = T.ganador(r)
    resto = sorted((c for c in T.FAM if c not in (g, 'OTROS') and r['pct'][c]), key=lambda c: -r['pct'][c])
    seg = resto[0] if resto else None   # en algún pueblo solo puntúa una familia (más «otros»)
    veces = {}
    for yy in ys:
        gg = T.ganador(serie[yy])
        if gg:   # municipios sin datos en alguna elección (creados después o huecos de 1982)
            gg = 'EMPATE' if T.empate(serie[yy]) else gg   # empate a votos: no cuenta para ninguno
            veces[gg] = veces.get(gg, 0) + 1
    top = max((c for c in veces if c != 'EMPATE'), key=veces.get)
    reg = REGIONAL.get(ccaa, {})
    art = lambda c: reg[c] if c in reg and ' ' in reg[c] else ('el ' if c in ('PP', 'PSOE', 'PNV', 'BNG', 'CDS', 'PSC') or reg.get(c) == 'PSC' else '') + reg.get(c, T.NOMBRE[c].split(' /')[0])
    nom_top = {'SUMAR': 'el espacio a la izquierda del PSOE', 'BILDU': 'la izquierda abertzale', 'JUNTS': 'CiU y después Junts'}.get(top, art(top))
    comp = 'más que' if r['part'] > esp['part'] + 0.0005 else ('menos que' if r['part'] < esp['part'] - 0.0005 else 'lo mismo que')
    cuando = 'En las elecciones generales del 29 de noviembre de 2026' if y == T.Y29N else 'En las elecciones generales del 23 de julio de 2023'
    antes = lambda c: (f' ({pct(r0["pct"][c])} en 2023)' if r0 and r0['pct'].get(c) else '')
    if r0 and r0['part']:
        d = round(r['part'] * 1000) - round(r0['part'] * 1000)
        part = (f'Votó el {pct(r["part"])} del censo, {puntos(d / 1000)} puntos {"más" if d > 0 else "menos"} que en 2023 y {comp} en el conjunto de España ({pct(esp["part"])}). ' if d
                else f'Votó el {pct(r["part"])} del censo, lo mismo que en 2023 y {comp} en el conjunto de España ({pct(esp["part"])}). ')
    else:
        part = f'Votó el {pct(r["part"])} del censo, {comp} en el conjunto de España ({pct(esp["part"])}). '
    pie = ('Sin el voto desde el extranjero, escrutinio provisional del Ministerio del Interior. ' if y == T.Y29N else '')
    e = T.empate(r)
    if e:
        return (f'{cuando}, {art(e[0])} y {art(e[1])} empataron a votos como fuerza más votada {en}, '
                f'con el {pct(T.pct_listas(r)[e[0]])} del voto válido cada uno. ' + part + desde_1977(veces, nom_top, art, ys) + (' ' + pie if pie else ''))
    if seg is None:
        return (f'{cuando}, {art(g)} fue la fuerza más votada {en}, con el {pct(r["pct"][g])} del voto válido{antes(g)}. '
                + part + desde_1977(veces, nom_top, art, ys) + (' ' + pie if pie else ''))
    return (f'{cuando}, {art(g)} fue la fuerza más votada {en}, con el {pct(r["pct"][g])} del voto válido{antes(g)}, '
            f'seguido {"del " + art(seg)[3:] if art(seg).startswith("el ") else "de " + art(seg)} ({pct(r["pct"][seg])}{", " + pct(r0["pct"][seg]) + " en 2023" if r0 and r0["pct"].get(seg) else ""}). '
            + part + desde_1977(veces, nom_top, art, ys) + (' ' + pie if pie else ''))


def desde_1977(veces, nom_top, art, ys=None):
    ys = ys or T.GENERALES
    total = sum(veces.values())
    veces = {c: v for c, v in veces.items() if c != 'EMPATE'}
    n = max(veces.values())
    de = f'de las {len(ys)} elecciones generales' if total == len(ys) else f'de las {total} elecciones generales con datos del municipio'
    empate = [c for c, v in veces.items() if v == n]
    if len(empate) > 1:
        nombres = ' y '.join(art(c) for c in empate)
        return f'Desde 1977, {nombres} han sido los más votados en {n} {de} cada uno.'
    return f'Desde 1977, {nom_top} ha sido el partido más votado en {n} {de}.'


def bloque_resultado(nombre, r, grafico=True, r0=None, ancla=False, h2=None, provs=(), enlace=True):
    """Voto por partido de la última elección. Con `r0` (el 29N frente a 2023): columna de cambio en puntos y España del 29N."""
    if r0 is None:
        filas = [[escape(T.NOMBRE[c]), pct(r['pct'][c]), num(r['votos'][c]), pct(T.ESPANA['pct'][c])]
                 for c in sorted(T.FAM, key=lambda c: -(r['pct'][c] or 0)) if (r['pct'][c] or 0) >= 0.005 or c == 'OTROS']
        return ('<h2>Resultado de las generales de 2023</h2>'
                + p_('Dato', f'Voto por partido sobre voto válido (candidaturas más blancos) en {escape(nombre)}. '
                     + ('La línea discontinua marca el resultado del conjunto de España. ' if grafico else '')
                     + f'Votaron {num(r["votantes"])} de {num(r["censo"])} electores residentes.')
                + (f'<figure>{barras(r, T.ESPANA)}<figcaption>Elecciones generales del 23 de julio de 2023, sin voto desde el extranjero (CERA). Fuente: Ministerio del Interior.</figcaption></figure>' if grafico else '')
                + tabla(f'Voto por partido en {escape(nombre)}, 23J 2023', ['Partido', 'Voto', 'Votos', 'España'], filas + fila_blancos(r, T.ESPANA)))
    esp = T.ESPANA29
    cambio = lambda c: cambio_puntos(r['pct'].get(c), r0['pct'].get(c))
    n_sumar, nombres = nombres_29n(r, provs)
    filas = [[escape(nombres.get(c, T.NOMBRE[c])), pct(r['pct'][c]), num(r['votos'][c]), cambio(c), pct(esp['pct'][c]) if esp['pct'].get(c) else '—']
             for c in sorted(T.FAM, key=lambda c: -(r['pct'][c] or 0)) if (r['pct'][c] or 0) >= 0.005 or c == 'OTROS']
    fb = fila_blancos(r, esp)
    if fb:
        nb0, pb0 = blancos(r0)
        fb[0].insert(3, cambio_pct(fb, pb0, r))
    d = round(r['part'] * 1000) - round(r0['part'] * 1000) if r0.get('part') else None
    nota_sumar = (f'«{n_sumar}» suma las dos listas, que el 29N se presentaron por separado.' if r.get('sumar_b')
                  else f'{n_sumar} se compara con Sumar, que en 2023 incluía a Podemos.')
    return (f'<h2{" id=\"resultados-29n\"" if ancla else ""}>{h2 or "Resultados de las elecciones generales 2026 en " + escape(nombre)}</h2>'
            + p_('Dato', f'Voto por partido sobre voto válido (candidaturas más blancos) en {escape(nombre)} el 29 de noviembre de 2026, y cambio en puntos frente a las generales de 2023. '
                 + ('La línea discontinua marca el resultado del conjunto de España. ' if grafico else '')
                 + f'Votaron {num(r["votantes"])} de {num(r["censo"])} electores residentes, el {pct(r["part"])}'
                 + (f' ({"+" if d > 0 else "−" if d < 0 else ""}{puntos(d / 1000)} puntos frente a 2023)' if d is not None else '') + '.')
            + (f'<figure>{barras(r, esp, nombres)}<figcaption>Elecciones generales del 29 de noviembre de 2026: escrutinio provisional, sin voto desde el extranjero (CERA). Fuente: Ministerio del Interior.</figcaption></figure>' if grafico else '')
            + tabla(f'Voto por partido en {escape(nombre)}, 29N 2026', ['Partido', 'Voto', 'Votos', 'Cambio frente a 2023 (puntos)', 'España'], filas + fb)
            + (f'<p class="leyenda">{escape(nota_sumar)}' + (' El cambio de esa fila es frente a Sumar en 2023.' if r.get('sumar_b') else '') + '</p>' if (r['pct'].get('SUMAR') or 0) >= 0.005 else '')
            + (f'<p><a href="{RAIZ_REL}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026 en toda España</a></p>' if enlace else ''))


def cambio_puntos(a, b):
    """Cambio en puntos entre dos porcentajes, con los porcentajes ya redondeados, para que la resta cuadre a la vista."""
    if not a or not b:
        return '—'
    d = round(a * 1000) - round(b * 1000)
    return ('+' if d > 0 else '−' if d < 0 else '') + puntos(d / 1000)


def nombres_29n(r, provs=()):
    """Nombres del 29N en tablas y gráficos: la familia Sumar / Podemos / IU lleva el nombre de la lista de ese año
    (Frente Amplio, Comuns, Compromís...) y «y Podemos» si fue aparte; en Cataluña, PSC y Junts."""
    grupos = {T._por_prov(T.LISTA_SUMAR, T.Y29N, p) for p in provs} if provs else {T.LISTA_SUMAR[T.Y29N][0]}
    n_sumar = (grupos.pop() if len(grupos) == 1 else T.LISTA_SUMAR[T.Y29N][0]) + (' y Podemos' if r.get('sumar_b') else '')
    nombres = {'SUMAR': n_sumar}
    if provs and all(p in T._CAT for p in provs):   # como en el mapa elección a elección
        nombres.update({'PSOE': 'PSC', 'JUNTS': 'Junts'})
    return n_sumar, nombres


def cambio_pct(fb, pb0, r):
    pb = blancos(r)[1]
    if pb is None or pb0 is None:
        return '—'
    d = round(pb * 1000) - round(pb0 * 1000)
    return ('+' if d > 0 else '−' if d < 0 else '') + puntos(d / 1000)


DIRECTO_CSS = ('.directo29n{border:1px solid var(--line,#ddd);border-left:4px solid var(--fg);padding:.6em 1em;margin:1.2em 0}'
               '.directo29n h2{margin-top:.2em}.d-fila{display:grid;grid-template-columns:9.5em 1fr 4.5em;gap:.5em;align-items:center;margin:.25em 0;font:14px var(--sans)}'
               '.d-bar{height:16px}.d-bar i{display:block;height:100%;border-radius:2px}.d-va{color:var(--muted)}.d-estado{font:13px var(--sans);color:var(--muted)}')


def bloque_directo(nombre, cod, r):
    """Recuadro «Resultados del 29N en <municipio>»: hasta la noche electoral, un aviso con el enlace al mapa en directo;
    esa noche, el escrutinio del municipio, que pinta generales-2026/directo-municipio.js con el JSON del directo."""
    raiz = RAIZ_REL
    n = escape(nombre)
    r23 = json.dumps({'part': round(r['part'], 6) if r['part'] else None}, separators=(',', ':'))
    # 30-11 (Nacho, «quitar lo que ha quedado obsoleto»): pasado el 29N, sin «Enlazaremos aquí…» ni los avances de 2023
    aviso = f'El escrutinio del 29N en {n}, con los datos del Ministerio del Interior; debajo, el resultado de 2023 para compararlos. '
    return (f'<style>{DIRECTO_CSS}</style><section class="directo29n" id="directo-mun" data-mun="{cod}" data-raiz="{raiz or "./"}" data-r23=\'{escape(r23)}\' aria-labelledby="resultados-29n">'
            f'<h2 id="resultados-29n">Resultados del 29N en {n}</h2>'
            f'<p class="d-aviso">{aviso}<a href="{raiz}elecciones/resultados-elecciones-generales-2026/">Resultados del 29N en toda España</a> · '
            f'<a href="{raiz}?m={cod}">{n} en el mapa</a></p>' + '<div class="d-cuerpo" aria-live="polite"></div>'
            f'<script src="{raiz}generales-2026/directo-municipio.js" defer></script></section>')


def prov_lista(provs):
    """La provincia que da nombre a las listas de Sumar / Podemos / IU (En Comú Podem, En Marea...) si todas las del
    territorio comparten esos nombres; None (nombre estatal) si se mezclan, como en España entera."""
    nombres = {tuple(T.nombre_ganador({'pct': {'SUMAR': 1}}, y, p) for y in T.LISTA_SUMAR) for p in provs}
    return provs[0] if provs and len(nombres) == 1 else None


def bloque_serie(nombre, serie, provs=(), grafico=True):
    ys = anios(serie)
    fams = [c for c in T.FAM if c != 'OTROS' and max((serie[y]['pct'][c] or 0) for y in ys) >= 0.05]
    pl = prov_lista(list(provs))
    filas = []
    for y in ys:
        r = serie[y]
        g = T.ganador(r)
        filas.append([T.etiqueta(y), pct(r['part']), escape(T.nombre_ganador(r, y, pl)) if g else '—'] + [pct(r['pct'][c]) if r['pct'][c] else '—' for c in fams])
    falta = [T.etiqueta(y) for y in ys if serie[y]['sin_dato']]
    nota = (f' En {", ".join(falta)} faltan en los ficheros de Interior los resultados de algún municipio de {escape(nombre)}; se calcula con los que hay.' if falta else '')
    return (f'<h2>De 1977 a {T.etiqueta(ys[-1])}: las {len(ys)} elecciones generales</h2>'
            + p_('Dato', f'Voto de los partidos que han pasado alguna vez del 10 % en {escape(nombre)}. Las familias agrupan a cada partido con sus antecesores y coaliciones: '
                 'el PP incluye a AP (hasta 1986) y a UPN cuando fue en coalición con él (en 2023, UPN y el PP fueron por separado y cuentan aparte; en 2026 volvieron a ir juntos); las listas provinciales que ganaron algún municipio en noviembre de 2019 o en 2023 (¡Teruel Existe!, PRC, CUP, Soria ¡Ya!, Por Ávila…) cuentan aparte en esas dos elecciones; «Sumar / Podemos / IU», al PCE y el PSUC, IU y Unidas Podemos; «Junts / CiU», a CiU. '
                 'Cuando una familia reúne listas que se presentaron por separado (Podemos e IU en 2015, Unidas Podemos y Más País en noviembre de 2019, Compromís y EUPV o Unides Podem en la Comunitat Valenciana en 2011 y abril de 2019, el Frente Amplio y Podemos en 2026), su porcentaje es la suma de las dos; '
                 'el más votado, en cambio, se calcula con cada lista por separado y lleva el nombre de la candidatura de ese año. '
                 f'Detalle en la <a href="{RAIZ_REL}generales-2026/metodologia.html">metodología del mapa</a>.{nota}')
            + (f'<figure>{lineas(serie)}<figcaption>Porcentaje de voto válido en las elecciones al Congreso. Sin voto desde el extranjero (CERA)' + ('; el 29N de 2026, escrutinio provisional' if ys[-1] == T.Y29N else '') + '.</figcaption></figure>' if grafico else '')
            + tabla(f'Participación, partido más votado y voto por partido en {escape(nombre)}', ['Elección', 'Participación', 'Más votado'] + [escape(T.NOMBRE[c]) for c in fams], filas, num_desde=1)
            + (f'<p class="leyenda">{escape(T.nota_separadas(serie, ys, pl))}</p>' if 'SUMAR' in fams and T.nota_separadas(serie, ys, pl) else ''))


def bloque_renta(nombre, en, sec, ciudad=False):
    q = T.por_renta(sec)
    if not q and ciudad:   # ciudades con pocas secciones: tres grupos en vez de cinco
        q = T.por_renta(sec, 3, 6)
    if not q:
        return ''
    partes = len(q)
    cuota = {5: '20 %', 3: 'tercio'}[partes]
    grupo = lambda extremo: f'el {cuota} del censo'
    r1, r5 = q[0], q[-1]
    # 2023 con los mismos grupos de renta, para el cambio de participación
    q23 = T.por_renta(T.SEC23[T.SEC23.tract_code.isin(sec.tract_code)], partes, 8 if partes == 5 else 6)
    a23 = lambda i: f' ({pct(q23[i]["part"])} en 2023)' if q23 and len(q23) == partes else ''
    _, nombres = nombres_29n({}, tuple(sorted(sec.prov.dropna().unique())))
    nom = lambda c: nombres.get(c, T.NOMBRE[c])
    fams = [c for c in T.FAM if c != 'OTROS' and max(x['pct'][c] for x in q) >= 0.05]
    fams.sort(key=lambda c: -sum(x['pct'][c] for x in q))
    principales = fams[:2]
    frases = '; '.join(f'{nom(c)}, {pct(r5["pct"][c])} frente a {pct(r1["pct"][c])}' for c in principales)
    filas = [[f'{x["q"]}.º' + (' (menos renta)' if x['q'] == 1 else ' (más renta)' if x['q'] == len(q) else ''),
              f'{euros(x["desde"])} – {euros(x["hasta"])}', num(x['secciones']), pct(x['part'])] + [pct(x['pct'][c]) for c in fams] for x in q]
    return ('<h2 id="renta">Voto y renta por barrios</h2>'
            + p_('Patrón', f'El 29N, en {grupo(1)} que vive en las secciones censales con más renta {en} (más de {euros(r5["desde"])} por unidad de consumo) votó el {pct(r5["part"])}{a23(-1)}; '
                 f'en {grupo(0)} con menos renta (menos de {euros(r1["hasta"])}), el {pct(r1["part"])}{a23(0)}.')
            + p_('Patrón', f'Voto el 29N en las secciones con más renta frente a las de menos: {frases}.')
            + '<p class="leyenda">Es una relación entre barrios, no entre personas: no dice cómo vota cada vecino. '
              f'Más sobre cómo se cruza el voto con la renta en <a href="{RAIZ_REL}elecciones/voto-y-renta-por-barrios/">voto y renta por barrios en toda España</a>.</p>'
            + tabla(f'Generales del 29N de 2026 {en}: secciones censales ordenadas por renta neta por unidad de consumo (INE, 2023) y agrupadas en {"cinco" if partes == 5 else "tres"} grupos con el mismo censo',
                    ['Grupo', 'Renta', 'Secciones', 'Participación'] + [escape(nom(c)) for c in fams], filas))


def bloque_municipios(nombre, df, nivel, n=15):
    y = T.Y29N if df[f'{T.Y29N}_part'].notna().any() else T.ULTIMA
    raiz = '../' * nivel
    d = df[df.poblacion.notna()].sort_values('poblacion', ascending=False).head(n)
    filas = []
    for _, m in d.iterrows():
        r = T.resultado(m.to_frame().T, y)
        g = T.ganador(r)
        nom = (f'<a href="{raiz}{CIUDADES[m.mun_code]}">{escape(m.municipio)}</a> · <a href="{raiz}?m={m.mun_code}">mapa</a>' if m.mun_code in CIUDADES
               else f'<a href="{raiz}?m={m.mun_code}">{escape(m.municipio)}</a>')
        filas.append([nom, num(m.poblacion), pct(m[f"{y}_part"]),
                      mas_votado_celda(r)])
    out = ('<h2>Municipios</h2>'
           + p_('Dato', f'Los {len(d)} municipios con más habitantes de {escape(nombre)} en las generales {"del 29N de 2026" if y == T.Y29N else "de 2023"}. Los municipios de más de 1.000 habitantes y las capitales tienen página propia; '
                f'«mapa» abre el municipio en el <a href="{raiz}">mapa de resultados por sección censal</a>, donde se ve barrio a barrio y en cualquier elección desde 1977.')
           + tabla(f'Municipios más poblados de {escape(nombre)}, generales {"del 29N de 2026" if y == T.Y29N else "de 2023"}', ['Municipio', 'Habitantes', 'Participación', 'Más votado'], filas))
    grandes = df[df[f'{y}_censo'] >= 1000].dropna(subset=[f'{y}_part'])
    if len(grandes) >= 10:
        alto, bajo = grandes.nlargest(3, f'{y}_part'), grandes.nsmallest(3, f'{y}_part')
        lista = lambda g: ', '.join(f'<a href="{raiz}{CIUDADES[m.mun_code] if m.mun_code in CIUDADES else "?m=" + m.mun_code}">{escape(m.municipio)}</a> ({pct(m[f"{y}_part"])})' for _, m in g.iterrows())
        out += p_('Dato', f'Entre los municipios con al menos 1.000 electores, donde más se votó fue en {lista(alto)}, y donde menos, en {lista(bajo)}.')
    return out


def bloque_relacionadas(provs, nivel, extra=()):
    rel = list(extra) + relacionadas(provs, nivel)
    if not rel:
        return ''
    vistos, li = set(), []
    for u, t, s in rel:
        if u not in vistos:
            vistos.add(u)
            li.append(f'<li><a href="{u}"><span class="kicker">{s}</span><b>{escape(t)}</b></a></li>')
    return '<h2>Piezas sobre este territorio</h2><ul class="sigue">' + ''.join(li) + '</ul>'


def bloque_metodo(act=None):
    return (f'<h2>Método y fuentes</h2><dl class="ficha">'
            '<dt>Datos</dt><dd>Resultados oficiales por mesa y por municipio del Ministerio del Interior (Infoelectoral) para las elecciones al Congreso de 1977 a 2023 y escrutinio provisional del 29 de noviembre de 2026, '
            'sin el voto de los residentes en el extranjero (CERA), que no se asigna a ningún municipio. Renta neta por unidad de consumo de cada sección censal: '
            'Atlas de Distribución de Renta de los Hogares del INE (2023). Habitantes de cada municipio: padrón municipal del INE a 1 de enero de 2023.</dd>'
            '<dt>Cómo se calcula</dt><dd>Porcentajes sobre voto válido (candidaturas más votos en blanco), sumando votos, no promediando porcentajes. '
            'Participación: votantes entre censo. Los grupos de renta reúnen secciones con el mismo censo electoral cada uno. '
            f'Agrupación de partidos y límites: <a href="{RAIZ_REL}generales-2026/metodologia.html">metodología del mapa</a>.</dd>'
            f'<dt>Datos abiertos</dt><dd>Todas las cifras de esta página salen de las <a href="{RAIZ_REL}generales-2026/metodologia.html#descargas">descargas del mapa</a> '
            f'(CSV, licencia <a href="{LICENCIA}">CC BY 4.0</a>).</dd>'
            f'<dt>Autoría y revisión</dt><dd><a href="{RAIZ_REL}sobre-mi.html">{esquema.FIRMA}</a>. Publicado el {fecha(PUBLICADO)}; actualizado el {fecha(act or ACTUALIZADO)}. '
            f'<a href="{RAIZ_REL}atlas/politica-editorial/">Política editorial</a> · <a href="{RAIZ_REL}atlas/correcciones/">Correcciones</a></dd></dl>')


def fecha(iso):
    d = datetime.date.fromisoformat(iso)
    return f'{d.day} de {atlas.MESES[d.month - 1]} de {d.year}'


RAIZ_REL = ''   # se fija en cada página (ruta relativa a la raíz del sitio)


# ---------- cabecera y pie ----------
def cabeza(titulo, desc, ruta, ld, nivel, miga, imagen=None):
    global RAIZ_REL
    RAIZ_REL = '../' * nivel
    raiz = RAIZ_REL
    menu = [('', 'Mapa de resultados'), ('elecciones/', 'Por territorio'), ('municipio/', 'Municipios'), ('municipio/barrios/', 'Barrios'), ('temas/', 'Temas'), ('encuestas/', 'Encuestas'), ('listas-electorales-29n/', 'Listas 29N'),
            ('atlas/', 'Atlas'), ('actualidad/', 'Actualidad'), ('actualidad/#comunidades', 'Comunidades'), ('actualidad/#historia', 'Historia electoral'), ('internacional/', 'Internacional'),
            ('sobre-mi.html', 'Sobre mí')]
    actual = ruta.split('/')[0] + '/'
    nav = (f'<nav class="site" aria-label="Secciones del sitio"><a class="marca" href="{raiz or "./"}">{SITIO}</a>'
           + ''.join(f'<a href="{raiz}{h}"{" aria-current=\"page\"" if h == actual else ""}>{t}</a>' for h, t in menu) + '</nav>')
    url = BASE + ruta
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(titulo)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="author" content="{esquema.FIRMA}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITIO}">
<meta property="og:title" content="{escape(titulo)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}{imagen or "img/compartir/portada.jpg"}">
<meta property="og:image:width" content="{1280 if imagen else 1200}">
<meta property="og:image:height" content="{720 if imagen else 630}">
<meta property="og:locale" content="es_ES">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@_mapaelectoral">
<meta name="twitter:creator" content="@nachotronic">
<link rel="license" href="{LICENCIA}">
<link rel="alternate" type="text/plain" title="llms.txt" href="{BASE}elecciones/llms.txt">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1).replace('</', '<\\/')}
</script>
{atlas.CF}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500&family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>{atlas.CSS}
.migas{{font-family:var(--sans);font-size:.85rem;color:var(--muted);margin:0 0 .4rem}}.migas a{{color:inherit}}
.cols{{columns:2 14rem;column-gap:2rem}}td.n{{white-space:nowrap}}.cols li{{break-inside:avoid}}
{MS.CSS}
.faq h3{{font-size:1.05rem;margin:1.2rem 0 .3rem}}.sigue .d{{display:block;color:var(--muted);font-weight:400;font-size:.95rem;margin-top:4px}}.foto img{{width:100%;height:auto}}
</style>
</head>
<body>
{nav}
<main>
"""


def migas_html(pasos):
    return '<p class="migas">' + ' › '.join(f'<a href="{u}">{escape(n)}</a>' for u, n in pasos) + '</p>'


PIE = f"""<footer>{SITIO} · Datos con licencia <a href="{LICENCIA}">CC BY 4.0</a> · <a href="{atlas.REPO}">Código y datos</a> · Por {esquema.FIRMA}</footer>
</main>
</body>
</html>
"""


# Páginas publicadas después que el resto
PUBLICADA = {'elecciones/elecciones-29n-2026/': '2026-10-15', 'elecciones/participacion-electoral-por-barrio/': '2026-10-15',
             'elecciones/resultados-elecciones-por-municipio/': '2026-10-15', 'elecciones/censo-electoral-2026/': '2026-10-20', 'elecciones/como-se-vota/': '2026-10-20', 'elecciones/resultados-elecciones-generales-2026/': '2026-10-21', 'elecciones/votar-29n/': '2026-10-26',
             'elecciones/mesa-electoral-29n/': '2026-10-31', 'elecciones/voto-por-correo-29n/': '2026-10-31',
             'elecciones/que-voto-tu-calle/': '2026-11-02', 'elecciones/tarjeta-censal-29n/': '2026-11-04'}


GUIAS_29N = {'elecciones/', 'municipio/', 'elecciones/voto-y-renta-por-barrios/', 'elecciones/mapa-electoral-seccion-censal/', 'elecciones/que-voto-tu-calle/', 'municipio/barrios/', 'elecciones/resultados-elecciones-por-municipio/', 'elecciones/participacion-electoral-por-barrio/', 'elecciones/censo-electoral-2026/', 'elecciones/votar-29n/', 'elecciones/tarjeta-censal-29n/', 'elecciones/mesa-electoral-29n/', 'elecciones/voto-por-correo-29n/'}


def aviso_29n(raiz):
    return ('<p class="nota-29n" style="border-left:4px solid #888;padding:.5em .8em;background:#f4f4f4">'
            'Las elecciones generales del 29 de noviembre de 2026 ya se celebraron. Esta guía explica cómo fue la votación y sirve de referencia para las próximas. '
            f'Los resultados, en <a href="{raiz}elecciones/resultados-elecciones-generales-2026/">el escrutinio del 29N</a>.</p>')


def ld_pagina(titulo, desc, ruta, about=None, partes=None):
    o = {'@context': 'https://schema.org', '@type': 'WebPage', '@id': BASE + ruta + '#pagina', 'name': titulo, 'description': desc, 'url': BASE + ruta,
         'inLanguage': 'es', 'datePublished': PUBLICADA.get(ruta, PUBLICADO), 'dateModified': ACT_29N if ruta in GUIAS_29N else ACTUALIZADO, 'author': esquema.AUTOR, 'publisher': {'@id': BASE + '#medio'},
         'isPartOf': {'@id': BASE + '#website'}, 'license': LICENCIA, 'isAccessibleForFree': True,
         'isBasedOn': dict(esquema.DATASET_REF),
         'primaryImageOfPage': BASE + 'img/compartir/portada.jpg'}
    if ruta in GUIAS_29N:
        LASTMOD[ruta] = ACT_29N
    if about:
        o['about'] = about
    if partes:
        o['hasPart'] = partes
    return o


def lugar(nombre, dentro=None):
    o = {'@type': 'AdministrativeArea', 'name': nombre}
    if dentro:
        o['containedInPlace'] = dentro
    return o


ESPANA = {'@type': 'Country', 'name': 'España'}


# ---------- páginas de territorio ----------
# Nombre en castellano que mucha gente usa al buscar, cuando el oficial es otro (se añade entre paréntesis en título y texto).
ALIAS_PROV = {'48': 'Vizcaya', '20': 'Guipúzcoa'}
ALIAS_CCAA = {'pais-vasco': 'Euskadi'}
# Provincias cuyas páginas de municipio enlazan las piezas de Actualidad de la provincia (cuántas, las más recientes primero).
PIEZAS_EN_MUNICIPIOS = {'28': 8, '31': 8}


_VECINOS = {}


VECINOS_WD = json.loads((ROOT / 'src' / 'vecinos_madrid.json').read_text(encoding='utf-8'))['vecinos']


def vecinos(cod, eps=0.004, n=16):
    """Municipios con los que limita `cod`. Hacen falta dos fuentes: la frontera común en Wikidata (P47, en
    vecinos_madrid.json) y el contorno del mapa (algún vértice a menos de `eps` grados, unos 400 m). La segunda
    sola da falsos vecinos (Alcobendas para Tres Cantos), así que solo ordena: más vértices cerca, más frontera."""
    import collections, math
    if not _VECINOS:
        for c, rs in MS.geometria('mun').items():
            for r in rs:
                for x, y in r:
                    _VECINOS.setdefault((math.floor(x / eps), math.floor(y / eps)), set()).add(c)
    cuenta = collections.Counter()
    for r in MS.geometria('mun').get(cod, []):
        for x, y in r:
            i, j = math.floor(x / eps), math.floor(y / eps)
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    cuenta.update(_VECINOS.get((i + a, j + b), ()))
    cuenta.pop(cod, None)
    wd = set(VECINOS_WD.get(cod, ()))
    return [c for c, _ in cuenta.most_common() if c in wd][:n]


def bloque_vecinos(nombre, cod, raiz):
    """Tabla «Municipios de alrededor» de la ficha de un municipio: quién ganó el 29N en cada vecino y su participación."""
    y = T.Y29N
    filas = []
    for c in vecinos(cod):
        m = T.MUN[T.MUN.mun_code == c]
        if m.empty:
            continue
        r = T.resultado(m, y)
        g = T.ganador(r)
        nom = escape(m.iloc[0].municipio)
        ruta_c = CIUDADES.get(c) or PUEBLOS.get(c)
        enl = f'<a href="{raiz}{ruta_c}">{nom}</a>' if ruta_c else f'<a href="{raiz}?m={c}">{nom}</a>'
        filas.append([enl, mas_votado_celda(r), pct(r['part'])])
    if not filas:
        return ''
    return ('<h2 id="alrededor">Cómo votaron los municipios de alrededor</h2>'
            + p_('Dato', f'Los municipios vecinos de {escape(nombre)}, con el partido más votado y la participación en las generales del 29N de 2026.')
            + tabla(f'Municipios de alrededor de {escape(nombre)}, generales del 29N de 2026', ['Municipio', 'Más votado', 'Participación'], filas)
            + '<p class="leyenda">Fuentes: Ministerio del Interior (resultados) y Wikidata (municipios que comparten límite), comprobado con el contorno del mapa.</p>')


def con_alias(nombre, alias):
    return f'{nombre} ({alias})' if alias else nombre


def enlace_listas(provs, raiz, encuesta=True):
    """Enlace a las listas del 29N (BOE) de cada circunscripción: listas-electorales-29n/<provincia>/.
    encuesta=False (fichas de municipio desde el 30-11): sin el enlace a la encuesta, que ya no tiene sentido tras el 29N."""
    if len(provs) == 1:
        p = provs[0]
        return (f'<p class="listas29"><a href="{raiz}listas-electorales-29n/{PROV_SLUG[p]}/">Candidatos del 29N por {escape(PROV_NOMBRE[p])}: '
                'las listas al Congreso y al Senado, puesto a puesto →</a></p>'
                + ('' if not encuesta else f'<p class="listas29"><a href="{raiz}encuestas/{PROV_SLUG[p]}/">Encuesta del 29N en {escape(PROV_NOMBRE[p])}: '
                'los escaños según la media de encuestas →</a></p>'))
    orden = sorted(provs, key=lambda p: PROV_NOMBRE[p])
    return ('<p class="listas29">Candidatos del 29N, las listas al Congreso y al Senado de cada provincia: '
            + ' · '.join(f'<a href="{raiz}listas-electorales-29n/{PROV_SLUG[p]}/">listas por {escape(PROV_NOMBRE[p])}</a>' for p in orden) + '.</p>'
            + ('' if not encuesta else '<p class="listas29">Escaños de cada provincia según la media de encuestas: '
               + ' · '.join(f'<a href="{raiz}encuestas/{PROV_SLUG[p]}/">encuesta de {escape(PROV_NOMBRE[p])}</a>' for p in orden) + '.</p>'))


def bloque_29n_territorio(nombre, en):
    """Comunidades y provincias: qué se publica la noche del 29N y a qué hora, con el enlace a la página de resultados de toda España
    (24-11-2026, para las búsquedas «resultados elecciones generales 2026 <territorio>»). Solo HTML: el escrutinio de cada territorio
    lo pinta esa noche el recuadro del mapa (bloque_mapa)."""
    raiz = RAIZ_REL
    n, e = escape(nombre), escape(en)
    return (f'<h2 id="resultados-29n">Resultados de las elecciones generales 2026 en {n}</h2>'
            + p_('Dato', 'El domingo 29 de noviembre el Ministerio del Interior publica dos avances de participación, a las 14.00 y a las 18.00. '
                 'Los colegios cierran a las 20.00 y el escrutinio empieza a publicarse a las 21.00, hora peninsular, cuando cierran los de Canarias. '
                 f'Desde ese momento, el recuento {e} se puede seguir municipio a municipio en el <a href="{raiz}">mapa de resultados</a>. '
                 f'Hasta entonces, debajo está el resultado de 2023 {e}.')
            + f'<p><a href="{raiz}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026 en toda España</a> · '
              f'<a href="{raiz}elecciones/participacion-29n-hora-a-hora/">participación del 29N hora a hora</a></p>')


# comunidades con el código de Interior -> provincias (INE), como CMPR de generales-2026/app.js: el mapa de ?t=c<código>
CMPR_INTERIOR = {'01': ['04', '11', '14', '18', '21', '23', '29', '41'], '02': ['22', '44', '50'], '03': ['33'], '04': ['07'], '05': ['35', '38'],
                 '06': ['39'], '07': ['02', '13', '16', '19', '45'], '08': ['05', '09', '24', '34', '37', '40', '42', '47', '49'],
                 '09': ['08', '17', '25', '43'], '10': ['06', '10'], '11': ['15', '27', '32', '36'], '12': ['28'], '13': ['31'],
                 '14': ['01', '20', '48'], '15': ['30'], '16': ['26'], '17': ['03', '12', '46'], '18': ['51'], '19': ['52']}


# comunidades que votan el 23-5-2027 -> su página «Elecciones <comunidad> 2027» (src/elecciones_2027.py); clave = t de bloque_mapa
AUTONOMICAS_2027 = {'c03': 'asturias', 'c04': 'illes-balears', 'c05': 'canarias', 'c06': 'cantabria', 'c07': 'castilla-la-mancha',
                    'c12': 'comunidad-de-madrid', 'c13': 'navarra', 'c15': 'region-de-murcia', 'c16': 'la-rioja', 'c17': 'comunitat-valenciana',
                    'c18': 'ceuta', 'c19': 'melilla', '51': 'ceuta', '52': 'melilla'}


def enlace_2027(t, nombre, raiz):
    s = AUTONOMICAS_2027.get(t)
    if not s or not (ROOT / 'elecciones/autonomicas-2027' / s / 'index.html').exists():
        return ''
    return (f'<p class="ccaa-2027"><b>Próximas elecciones, el 23 de mayo de 2027.</b> '
            f'<a href="{raiz}elecciones/autonomicas-2027/{s}/">Elecciones autonómicas en {escape(nombre)}: quién se presenta, encuestas y resultado de 2023</a>'
            f' · <a href="{raiz}encuestas/autonomicas-2027/{s}/">Encuestas</a></p>')


def bloque_mapa(nombre, provs, raiz, comunidad):
    """Mapa solo de esta comunidad o provincia, sin nada alrededor, con sus municipios y secciones (insertar/?t=, Nacho 24-11).
    Se carga al bajar hasta él (loading=lazy): la página no pesa más al abrirse."""
    if comunidad:
        t = 'c' + next(c for c, L in CMPR_INTERIOR.items() if sorted(L) == sorted(provs))
    else:
        t = provs[0]
    # participación en directo del 29N (generales-2026/participacion-directo.js; Nacho, 29-11 18:48): avances y, desde las 21:00, escrutinio
    attr = f'data-cm="{t[1:]}"' if t.startswith('c') else f'data-pr="{t}"'
    directo = (f'<div id="part-directo" {attr} hidden style="border:1px solid var(--rule,#ddd);border-left:4px solid #c0392b;border-radius:6px;padding:12px 14px;margin:1.2rem 0 1.6rem" aria-live="polite"></div>'
               f'<script src="{raiz}generales-2026/participacion-directo.js" defer></script>')
    directo = ''   # 14-12-2026: tras el 29N el resultado y la participación ya van arriba, en el bloque del 29N
    directo += enlace_2027(t, nombre, raiz)
    return (directo + '<h2 id="mapa-territorio">Mapa por municipios y secciones</h2>'
            f'<p>El partido más votado en cada municipio de {escape(nombre)} y, al acercarte, en cada sección censal. '
            'Pulsa en un municipio para ver su resultado y cambia de elección en el desplegable.</p>'
            '<div class="chart"><div style="position:relative;min-height:720px;background:color-mix(in srgb, var(--muted) 10%, var(--bg));border-radius:6px">'
            f'<a href="{raiz}" style="position:absolute;top:50%;left:0;right:0;text-align:center;transform:translateY(-50%)">Abrir el mapa electoral</a>'
            f'<iframe src="{raiz}insertar/?t={t}" width="100%" height="720" style="position:relative;border:0;max-width:100%;display:block" loading="lazy" '
            f'title="Mapa electoral de {escape(nombre)} por municipio y sección censal"></iframe></div></div>')


def pagina_territorio(nombre, en, provs, ruta, nivel, pasos, hijos=(), extra=(), tipo_txt='Comunidad', contenido=None, ccaa=None):
    df = T.MUN[T.MUN.prov.isin(provs)]
    sec = T.SEC[T.SEC.prov.isin(provs)]
    serie = T.serie(df)
    r = serie[T.ULTIMA]   # 2023: solo para la descripción (no se cambia sin Nacho)
    g = T.ganador(r)
    r29 = serie[T.Y29N]
    nombre_t = con_alias(nombre, ALIAS_PROV.get(provs[0]) if tipo_txt == 'Provincia' else ALIAS_CCAA.get(ccaa))
    titulo = f'Elecciones 29N 2026 en {nombre_t}: censo y cómo votó cada municipio'   # 16-11-2026: más corto, sin perder «2026» ni «censo»
    ambito = 'la ciudad' if provs[0] in ('51', '52') else ('la comunidad' if tipo_txt == 'Comunidad' else 'la provincia')
    cods = CENSO.index[CENSO.index.str[:2].isin(provs)]   # del INE, con los municipios nuevos que aún no tienen resultados
    b_censo, q_censo = bloque_censo(nombre, cods, ambito,
                                    [(p, f'<a href="{"../" * nivel}{ruta_provincia(p)}">{escape(PROV_NOMBRE[p])}</a>') for p in provs] if len(provs) > 1 else (), en)
    g29 = T.ganador(r29)   # 14-12-2026 (Nacho, tarjeta: «Sí, todas las propuestas»): descripción con el 29N
    desc = (f'Consulta cómo votó cada municipio {en} en las generales desde 1977. El 29N ganó {art_partido(g29, ccaa)} con el {pct(r29["pct"][g29])}'
            + (f' ({pct(r["pct"][g29])} en 2023)' if r['pct'].get(g29) else '') + f' y votó el {pct(r29["part"])}.')
    if len(desc) <= 125:
        desc += ' Con el voto por renta de los barrios.'
    about = lugar(nombre, contenido or ESPANA)
    faq_html, faq_ld = faq([q_censo]) if q_censo else ('', None)
    ld = ld_pagina(titulo, desc, ruta, about)
    act = ld['dateModified'] = LASTMOD[ruta] = max(ACTUALIZADO, ACT_29N)   # el 29N como resultado principal
    h = [cabeza(titulo, desc, ruta, [ld, faq_ld] if faq_ld else ld, nivel, nombre)]
    raiz = RAIZ_REL
    h.append(migas_html(pasos))
    h.append(f'<p class="kicker">{tipo_txt} · Elecciones generales 1977-2026</p><h1 data-miga="{escape(nombre)}">Elecciones en {escape(nombre)}</h1>')
    h.append(f'<p class="subtitulo">Resultados del 29N de 2026 por municipio, las {len(T.GENERALES29)} generales desde 1977 y el voto por renta de los barrios</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{act}">{fecha(act)}</time></p>')
    h.append(f'<p class="resumen">{tipo("Dato")}{entradilla(nombre, en, r, serie, ccaa)}</p>')
    mayor = df.sort_values('poblacion', ascending=False).iloc[0]
    h.append(f'<p><a class="vermapa" href="{raiz}?m={mayor.mun_code}">Ver {escape(mayor.municipio)} y el resto de {escape(nombre)} en el mapa por sección censal</a></p>')
    h.append(enlace_listas(provs, raiz, encuesta=False))
    h.append(bloque_resultado(nombre, r29, r0=r, ancla=True, provs=provs))
    if hijos:
        h.append('<h2>Provincias</h2>' + tabla(f'Generales del 29N de 2026 {en}, por provincia', ['Provincia', 'Participación', 'Más votado', 'Segundo'],
                                                [hijo for hijo in hijos]))
    h.append(bloque_mapa(nombre, provs, raiz, tipo_txt == 'Comunidad'))
    h.append(b_censo)
    h.append(bloque_serie(nombre, serie, provs))
    if len(provs) == 1 and provs[0] in MAPA_EVOLUCION:
        h.append(bloque_evolucion(nombre, provs))
    h.append(bloque_renta(nombre, en, sec))
    h.append(bloque_municipios(nombre, df, nivel))
    pob = T.MUN.set_index('mun_code').poblacion
    cs = sorted((c for c in CIUDADES if c[:2] in provs), key=lambda c: slug(T.MUN.loc[T.MUN.mun_code == c, 'municipio'].iloc[0]))
    if len(provs) > 1:   # en las comunidades, solo las ciudades; el resto de municipios, en su provincia
        cs = [c for c in cs if c in CAPITALES or pob[c] >= GRANDE]
        intro = 'Capitales y municipios de más de 50.000 habitantes; los de más de 1.000 están en la página de cada provincia'
    else:
        intro = f'Los {num(len(cs))} municipios de más de 1.000 habitantes{" y la capital" if any(c in CAPITALES and pob[c] < UMBRAL for c in cs) else ""}'
    if cs:
        h.append(f'<h2>Municipios con página propia</h2><p>{intro}, con el voto por sección censal y desde 1977: '
                 + ' · '.join(f'<a href="{raiz}{CIUDADES[c]}">elecciones en {escape(T.MUN.loc[T.MUN.mun_code == c, "municipio"].iloc[0])}</a>' for c in cs) + '.</p>')
    h.append(faq_html)
    h.append(bloque_relacionadas(provs, nivel, extra))
    vu = (f'<li><a href="{raiz}{ruta_provincia(provs[0])}voto-util-29n/">Voto útil en {escape(nombre)}: a cuántos votos quedó cada escaño en 2023</a></li>' if len(provs) == 1
          else f'<li><a href="{raiz}elecciones/voto-util-29n/">Voto útil el 29N: qué escaños estaban en juego en cada provincia</a></li>')
    h.append(f'<h2>Más datos</h2><ul>{vu}<li><a href="{raiz}elecciones/resultados-elecciones-por-municipio/">Resultados por pueblos y municipios desde 1977</a></li><li><a href="{raiz}elecciones/elecciones-29n-2026/">Elecciones generales del 29N de 2026: diputados por provincia</a></li>'
             f'<li><a href="{raiz}elecciones/censo-electoral-2026/">Censo electoral de 2026 en toda España</a></li>'
             f'<li><a href="{raiz}elecciones/">Elecciones por comunidad autónoma y provincia</a></li>'
             f'<li><a href="{raiz}elecciones/participacion-electoral-por-barrio/">Participación electoral por barrio</a></li>'
             f'<li><a href="{raiz}elecciones/mapa-electoral-seccion-censal/">Mapa electoral de España por sección censal</a></li>'
             f'<li><a href="{raiz}elecciones/voto-y-renta-por-barrios/">Voto y renta por barrios en toda España</a></li>'
             f'<li><a href="{raiz}atlas/">Atlas de las anomalías electorales</a></li></ul>')
    h.append(bloque_metodo())
    h.append(PIE)
    return ruta, ''.join(h), {'nombre': nombre, 'ganador': g, 'r': r, 'r29': r29, 'ganador29': T.ganador(r29)}


# ---------- mapa que cambia de elección con botones (provincias de MAPA_EVOLUCION) ----------
MAPA_EVOLUCION = {'17'}   # provincias con el mapa animado; para extenderlo, añade su código

EVOL_CSS = ('.evol-bot{display:flex;flex-wrap:wrap;gap:.3rem;margin:.2rem 0 .6rem}.evol-bot button{font-family:var(--sans);font-size:.8rem;padding:.3rem .55rem;'
            'border:1px solid #bbb;border-radius:3px;background:var(--bg,#fff);color:inherit;cursor:pointer}'
            '.evol-bot button[aria-pressed=true]{background:#111;color:#fff;border-color:#111}'
            '.evol-tit{font-family:var(--sans);font-weight:600;margin:.2rem 0}.evol-info{font-family:var(--sans);font-size:.85rem;min-height:1.3em;margin:.3rem 0 0}'
            '.evol-svg path{transition:fill .5s;cursor:pointer}.evol-svg path:hover{opacity:.75}')

EVOL_JS = """
var fig=document.currentScript.parentNode,ps=fig.querySelectorAll('.evol-svg path'),bs=fig.querySelectorAll('.evol-bot button[data-i]'),
play=fig.querySelector('.evol-play'),tit=fig.querySelector('.evol-tit'),info=fig.querySelector('.evol-info'),ley=fig.querySelector('.evol-ley'),
cur=D.y.length-1,sel=-1,t=null;
function pc(x){return (x/10).toFixed(1).replace('.',',')+' %'}
function es(x){return String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;')}
function nv(x){return String(x).replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.')}
function dp(x){return x==null?'':', '+(x>0?'+':x<0?'\u2212':'')+(Math.abs(x)/10).toFixed(1).replace('.',',')+' puntos'}
function txt(k){var v=D.d[cur][k],h='<b>'+es(D.mun[k])+'</b> · '+es(D.et[cur])+': ';
if(!v){info.innerHTML=h+'sin datos';return}
h+=D.nom[cur][v[0]]=='Empate'?'empate a votos entre los dos primeros':'ganó '+es(D.nom[cur][v[0]]);
info.innerHTML=h+'<br>'+v[2].map(function(t){return es(D.nom[cur][t[0]])+': <b>'+nv(t[1])+'</b> votos ('+pc(t[2])+dp(t[3])+')'}).join('<br>')}
function pinta(i){cur=i;var n={},d=D.d[i],k;for(k=0;k<ps.length;k++){var v=d[k];ps[k].setAttribute('fill',v?D.col[v[0]]:'#e4e4e4');if(v)n[v[0]]=(n[v[0]]||0)+1}
for(k=0;k<bs.length;k++)bs[k].setAttribute('aria-pressed',k==i?'true':'false');
tit.textContent='Generales del '+D.f[i];
ley.innerHTML=Object.keys(n).sort(function(a,b){return n[b]-n[a]}).map(function(c){return '<span><i style="background:'+D.col[c]+'"></i>'+D.nom[i][c]+' ('+n[c]+')</span>'}).join(' ');
if(sel>=0)txt(sel)}
function para(){clearInterval(t);t=null;play.textContent='\\u25B6';play.setAttribute('aria-label','Reproducir')}
for(var k=0;k<bs.length;k++)bs[k].addEventListener('click',function(){para();pinta(+this.dataset.i)});
play.addEventListener('click',function(){if(t){para();return}play.textContent='\\u275A\\u275A';play.setAttribute('aria-label','Pausa');if(cur==D.y.length-1)pinta(0);
t=setInterval(function(){if(cur>=D.y.length-1){para();return}pinta(cur+1)},1400)});
for(k=0;k<ps.length;k++)(function(k){ps[k].addEventListener('click',function(){sel=k;txt(k)});ps[k].addEventListener('mouseenter',function(){txt(k)})})(k);
pinta(cur)})();"""


def bloque_evolucion(nombre, provs):
    """Mapa de municipios con un botón por elección general (1977 al 29N de 2026): cada municipio, del color del más votado.
    Al tocar un municipio: los tres primeros con votos y porcentaje (y, el 29N, el cambio en puntos frente a 2023)."""
    trazos, alto = MS.municipios_zona(provs)
    df = T.MUN.set_index('mun_code')
    trazos = [(c, d) for c, d in trazos if c in df.index]
    cods = [c for c, _ in trazos]
    ANIOS = T.GENERALES29
    reg = REGIONAL.get(PROV_CCAA.get(provs[0]), {}) if len(provs) == 1 else {}
    et = lambda y: '29N 2026' if y == T.Y29N else T.etiqueta(y)
    # en Cataluña, el PSC con su nombre, y Junts desde 2019 (antes, CiU con el de la familia)
    nomf = lambda c, y: reg[c] if c in reg and (c != 'JUNTS' or y >= '2019') else T.nombre_familia(c, y)

    def filas(c, y):
        """[(familia, votos, % sobre válido)] de los tres primeros."""
        r = [(k, df.at[c, f'{y}_v{k}'], df.at[c, f'{y}_{k}']) for k in T.FAM
             if k != 'OTROS' and f'{y}_v{k}' in df and pd.notna(df.at[c, f'{y}_v{k}']) and df.at[c, f'{y}_v{k}'] > 0]
        return sorted(r, key=lambda x: -x[1])[:3]

    gana = {y: df.loc[cods, f'{y}_gana'].dropna().to_dict() for y in ANIOS}
    usadas = {g for y in ANIOS for g in gana[y].values()} | {k for y in ANIOS for c in gana[y] for k, _, _ in filas(c, y)}
    fams = sorted(usadas, key=lambda g: T.FAM.index(g) if g in T.FAM else len(T.FAM))
    datos = []
    for y in ANIOS:
        fila = []
        for c in cods:
            g = gana[y].get(c)
            if not isinstance(g, str):
                fila.append(None)
                continue
            fs = filas(c, y)
            top = [[fams.index(k), int(n), round(float(x) * 1000)] for k, n, x in fs]
            if y == T.Y29N:   # cambio frente a 2023, en décimas de punto (familia sin voto en 2023: sin cambio)
                for t, (k, _, x) in zip(top, fs):
                    a = df.at[c, f'{T.ULTIMA}_{k}'] if f'{T.ULTIMA}_{k}' in df else None
                    t.append(round(float(x) * 1000) - round(float(a) * 1000) if a is not None and pd.notna(a) and a > 0 else None)
            fila.append([fams.index(g), top[0][2] if top else 0, top])
        datos.append(fila)

    def frase(y, tres=False):
        n = pd.Series(gana[y]).value_counts().drop('EMPATE', errors='ignore')
        nm = lambda k: escape(nomf(k, y))
        art = lambda k: ('el ' if nm(k) in ('PP', 'PSOE', 'PSC', 'PNV', 'BNG') else '') + nm(k)
        out = f'{art(n.index[0])} fue el más votado en {num(n.iloc[0])} de los {num(len(cods))} municipios'
        if tres and len(n) > 2:
            out += f', {art(n.index[1])} en {num(n.iloc[1])} y {art(n.index[2])} en {num(n.iloc[2])}'
        return out
    primera = T.GENERALES[0]
    js = {'y': ANIOS, 'et': [et(y) for y in ANIOS], 'f': [T.FECHA[y] for y in ANIOS], 'col': [T.COLOR[c] for c in fams],
          'nom': [[nomf(c, y) for c in fams] for y in ANIOS], 'mun': [df.at[c, 'municipio'] for c in cods], 'd': datos}
    paths = ''.join(f'<path d="{d}"/>' for _, d in trazos)
    botones = ''.join(f'<button type="button" data-i="{i}" aria-pressed="{"true" if y == T.Y29N else "false"}">{et(y)}</button>'
                      for i, y in enumerate(ANIOS))
    return ('<h2 id="mapa-eleccion">El mapa, elección a elección</h2>'
            + p_('Dato', f'Cada municipio de {escape(nombre)}, del color del partido más votado en cada elección general desde 1977 hasta la del 29 de noviembre de 2026. '
                 f'El 29N, {frase(T.Y29N, True)}; en {T.etiqueta(T.ULTIMA)}, {frase(T.ULTIMA)}, y en {T.etiqueta(primera)}, {frase(primera)}. '
                 'Pulsa un año, o el botón de reproducir para verlo cambiar; toca un municipio para ver los votos de los tres primeros.')
            + '<figure class="evol"><div class="evol-bot" role="group" aria-label="Elección">'
            + '<button type="button" class="evol-play" aria-label="Reproducir">&#9654;</button>' + botones + '</div>'
            + '<p class="evol-tit" aria-live="polite"></p>'
            + f'<svg viewBox="0 0 {MS.W} {alto}" class="graf mapa evol-svg" role="img" aria-label="Partido más votado en cada municipio de {escape(nombre)}, por elección general">'
            + f'<g stroke="var(--bg, #fff)" stroke-width="0.5" stroke-linejoin="round">{paths}</g></svg>'
            + '<p class="evol-info">Toca un municipio.</p><p class="leyenda-mapa evol-ley"></p>'
            + '<figcaption>Partido más votado en cada municipio en las elecciones al Congreso de 1977 al 29 de noviembre de 2026, con las familias de partidos del resto de la página. '
              'Porcentajes sobre el voto válido. El 29N, escrutinio provisional del Ministerio del Interior, sin el voto desde el extranjero, '
              'y el cambio es en puntos frente a 2023. En gris, municipios sin datos en los ficheros de Interior. Fuente: Ministerio del Interior.</figcaption>'
            + f'<style>{EVOL_CSS}</style>'
            + '<script>(function(){var D=' + json.dumps(js, ensure_ascii=False, separators=(',', ':')) + ';' + EVOL_JS + '</script></figure>')


def fila_resumen(enlace, r):
    orden = sorted((c for c in T.FAM if c != 'OTROS' and r['pct'][c]), key=lambda c: -r['pct'][c])
    return [enlace, pct(r['part']), f'{escape(T.NOMBRE[orden[0]])} ({pct(r["pct"][orden[0]])})', f'{escape(T.NOMBRE[orden[1]])} ({pct(r["pct"][orden[1]])})']


def territorios():
    paginas, resumen = [], {}
    for slug, (nombre, en, provs) in CCAA.items():
        hist = f'actualidad/{slug}-historia-electoral'
        extra = [(f'../../{hist}/', h1_de(hist), 'Historia electoral')] if h1_de(hist) else []
        if slug == 'cataluna':
            extra.append(('../../abstencion.html', '¿Quién no vota en Cataluña? La abstención por sección censal, cruzada con renta, edad y origen', 'Reportaje'))
        hijos, contenido = [], lugar(nombre, ESPANA)
        if len(provs) > 1:
            for p in provs:
                pn = PROV_NOMBRE[p]
                ruta = f'elecciones/{slug}/{PROV_SLUG[p]}/'
                pasos = [('../../../', 'Inicio'), ('../../', 'Elecciones'), ('../', nombre)]
                ex = ([(f'../../../{hist}/', h1_de(hist), 'Historia electoral')] if h1_de(hist) else [])
                if slug == 'cataluna':
                    ex.append(('../../../abstencion.html', '¿Quién no vota en Cataluña? La abstención por sección censal, cruzada con renta, edad y origen', 'Reportaje'))
                ruta, html, info = pagina_territorio(pn, f'en la provincia de {pn}', [p], ruta, 3, pasos, extra=ex, tipo_txt='Provincia', contenido=contenido, ccaa=slug)
                paginas.append((ruta, html))
                hijos.append(fila_resumen(f'<a href="{PROV_SLUG[p]}/">{escape(pn)}</a>', info['r29']))
        ruta = f'elecciones/{slug}/'
        ruta, html, info = pagina_territorio(nombre, en, provs, ruta, 2, [('../../', 'Inicio'), ('../', 'Elecciones')], hijos=hijos, extra=extra, ccaa=slug)
        paginas.append((ruta, html))
        resumen[slug] = info
    return paginas, resumen


# ---------- ciudades: capitales de provincia y municipios de más de 1.000 habitantes ----------
CAPITALES = {'01059', '02003', '03014', '04013', '05019', '06015', '07040', '08019', '09059', '10037', '11012', '12040', '13034', '14021',
             '15030', '16078', '17079', '18087', '19130', '20069', '21041', '22125', '23050', '24089', '25120', '26089', '27028', '28079',
             '29067', '30030', '31201', '32054', '33044', '34120', '35016', '36038', '37274', '38038', '39075', '40194', '41091', '42173',
             '43148', '44216', '45168', '46250', '47186', '48020', '49275', '50297'}   # Ceuta y Melilla ya tienen su página de comunidad
UMBRAL = 1000
GRANDE = 50000   # el índice general solo lista capitales y municipios de más de 50.000; el resto, en su provincia


def nombre_visible(t):
    """'Alfàs del Pi, l'' -> 'L'Alfàs del Pi'; 'Pinós, el/Pinoso' -> 'El Pinós/Pinoso'."""
    m = re.fullmatch(r"(.+?), (l'|el|la|els|les|es|sa|ses|los|las|o|a|os|as)(/.*)?", t, re.I)
    if not m:
        return t
    art = m.group(2)[0].upper() + m.group(2)[1:]
    sep = '' if art.endswith("'") else ' '
    return f'{art}{sep}{m.group(1)}{m.group(3) or ""}'


T.MUN['municipio'] = T.MUN.municipio.map(nombre_visible)


def _ciudades():
    m = T.MUN[((T.MUN.poblacion >= UMBRAL) | T.MUN.mun_code.isin(CAPITALES)) & ~T.MUN.prov.isin(['51', '52'])]
    return {r.mun_code: ruta_municipio(r.prov, r.municipio) for r in m.itertuples()}


CIUDADES = _ciudades()
# Municipios de menos de 1.000 habitantes (Nacho, 1-12-2026, «¿Podemos hacer fichas de más municipios?»): ficha ligera
# (pagina_pueblo) con el 29N, 2023 y la serie desde 1977, y la hoja de estilos en un fichero compartido en vez de en línea.
# Van aparte de CIUDADES para que el detector de municipios citados en Actualidad no enlace topónimos cortos (Mora, Sort, Ea...).
PUEBLOS = {r.mun_code: ruta_municipio(r.prov, r.municipio) for r in T.MUN[~T.MUN.mun_code.isin(list(CIUDADES)) & ~T.MUN.prov.isin(['51', '52'])].itertuples()}
PUEBLOS_PUBLICADO = '2026-12-01'
CSS_FICHA = 'municipio/ficha.css'
BARRIOS = {c: TB.barrios(c) for c in sorted(set(TB.SB.mun_code)) if c in CIUDADES} if TB.SB is not None else {}


def y_lista(xs):
    """«a, b y c»."""
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' y ' + xs[-1]


def distrito_seccion(tc):
    return f'distrito {int(tc[5:7])}, sección {int(tc[7:10])}'


def en_x_titulo(nombre, cod, p):
    """«Paradas (Sevilla)»: sin provincia en las capitales y cuando el nombre ya contiene alguna de sus formas (Alacant/Alicante, València)."""
    formas_prov = [slug(f) for f in re.split(r'/', PROV_NOMBRE[p] + '/' + ALIAS_PROV.get(p, '')) if f.strip()]
    sin_prov = cod in CAPITALES or any(f'-{f}-' in f'-{slug(nombre)}-' for f in formas_prov)
    return nombre + ('' if sin_prov else f' ({PROV_NOMBRE[p]})')


def pagina_ciudad(cod):
    m = T.MUN[T.MUN.mun_code == cod]
    fila = m.iloc[0]
    nombre, p = fila.municipio, fila.prov
    ccaa = PROV_CCAA[p]
    ruta = CIUDADES[cod]
    nivel = ruta.count('/')
    global RAIZ_REL
    RAIZ_REL = '../' * nivel   # los bloques de abajo se escriben antes que la cabecera
    sec = T.SEC[T.SEC.mun_code == cod]
    serie = T.serie(m)
    r = serie[T.ULTIMA]
    g = T.ganador(r)
    prov_df = T.MUN[T.MUN.prov == p]
    rp = T.resultado(prov_df, T.ULTIMA)
    uni = len(CCAA[ccaa][2]) == 1
    nprov = CCAA[ccaa][0] if uni else PROV_NOMBRE[p]
    b_sec = bloque_secciones(nombre, sec)
    b_renta = bloque_renta(nombre, f'en {nombre}', sec, ciudad=True)
    b_censo, q_censo = bloque_censo(nombre, cod)
    # 30-11 (Nacho): pasado el 29N salen dónde votar, la mesa, el voto por correo y la encuesta; queda el censo
    # Lo que se busca antes y durante la noche electoral es «resultados elecciones generales 2026 <municipio>» (así titulan
    # El Español o RTVE sus fichas). El título lo dice desde ya para que Google asocie la URL a esa búsqueda antes del 29N;
    # la provincia entre paréntesis separa los homónimos (Villanueva, Castrillo...) salvo cuando coincide con el nombre.
    en_x = en_x_titulo(nombre, cod, p)
    # 16-11-2026 (Nacho, «tiene que haber algo que invite a pinchar»): en la descripción, lo que se encuentra al entrar.
    # Nacho, 16-11-2026 («¿No joderemos el SEO?»): el título conserva la búsqueda principal; el gancho va en la descripción
    titulo = f'Resultados elecciones generales 2026 en {en_x}: 29N y 2023'
    g23 = gano_txt(r, ccaa).rstrip(',')
    con_barrios = bool(bloque_secciones(nombre, T.SEC23[T.SEC23.mun_code == cod]))   # la descripción, con las secciones de 2023: no cambia sin Nacho
    desc = (f'Consulta dónde votar el 29N en {nombre} y cómo votó ' + ('cada barrio' if con_barrios else 'en cada elección desde 1977') + '. '
            + f'En 2023, {g23} y votó el {pct(r["part"])} del censo.')
    if q_censo and len(desc) + len(num(censo_29n(cod)[2])) + 12 <= 160:
        desc += f' {num(censo_29n(cod)[2])} electores.'
    # NOCHE_29N no toca title, description, H1 ni canonical: Nacho, 18-11-2026, «no cambiaremos urls ni títulos».
    about = lugar(nombre, lugar(nprov, ESPANA))
    about['@type'] = 'City'
    # 30-11 (Nacho, «¿por qué quitar preguntas? Quizás se podrían actualizar»): las del 29N, con el resultado; luego el censo
    qs_faq = preguntas_29n(nombre, cod) + ([q_censo] if q_censo else [])
    faq_html, faq_ld = faq(qs_faq) if qs_faq else ('', None)
    ld = ld_pagina(titulo, desc, ruta, about)
    ld['dateModified'] = LASTMOD[ruta] = ACT_29N
    h = [cabeza(titulo, desc, ruta, [ld, faq_ld], nivel, nombre)]
    raiz = RAIZ_REL
    h.append(migas_html([(raiz, 'Inicio'), (raiz + 'municipio/', 'Municipios'), (raiz + f'municipio/{PROV_SLUG[p]}/', PROV_NOMBRE[p])]))
    h.append(f'<p class="kicker">{"Capital de provincia" if cod in CAPITALES else "Municipio"} · Elecciones generales del 29N de 2026</p>'
             f'<h1 data-miga="{escape(nombre)}">Resultados de las elecciones generales 2026 en {escape(nombre)}</h1>')
    h.append(f'<p class="subtitulo">Resultados del 29N, {"censo, " if b_censo else ""}resultados por {"barrio y " if b_sec else ""}sección censal, {"voto por renta, " if b_renta else ""}municipales frente a generales y las {len(anios(serie))} generales desde 1977</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    h.append(f'<p class="resumen">{tipo("Dato")}{entradilla(nombre, f"en {nombre}", r, serie, ccaa)}</p>')
    if ultima(serie) == T.Y29N:   # 14-12 (Nacho): el 29N como resultado, con el cambio frente a 2023 (antes, el recuadro del directo y debajo 2023)
        r, rp = serie[T.Y29N], T.resultado(prov_df, T.Y29N)
        h.append(bloque_resultado(nombre, r, r0=serie[T.ULTIMA], ancla=True, h2='Voto por partido el 29N y cambio frente a 2023', provs=(cod[:2],)))
    else:
        h.append(bloque_directo(nombre, cod, r))
        h.append(bloque_resultado(nombre, r))
    comp = 'más' if r['part'] > rp['part'] + 0.0005 else ('menos' if r['part'] < rp['part'] - 0.0005 else 'lo mismo')
    conjunto = CCAA[ccaa][1][3:] if uni else f'la provincia de {con_alias(nprov, ALIAS_PROV.get(p))}'
    h.append(p_('Dato', f'{escape(nombre)} votó {comp} que el conjunto de {escape(conjunto)} ({pct(rp["part"])}). '
                f'Tiene {num(fila.poblacion)} habitantes (padrón municipal del INE, 2023) y {num(len(sec)) + " secciones censales" if len(sec) > 1 else "una sola sección censal"}.'))
    h.append(f'<p><a class="vermapa" href="{raiz}?m={cod}">Ver {escape(nombre)} {"calle a calle " if b_sec else ""}en el mapa por sección censal</a></p>')
    h.append(INS.bloque(cod, nombre, raiz))   # «Inserta el mapa de … en tu web»: insertar/?t=<INE> (Nacho, 30-11)
    h.append(enlace_listas([p], raiz, encuesta=False))
    h.append(b_censo)
    h.append(b_sec)
    h.append(bloque_barrios(cod, nombre, BARRIOS.get(cod, [])))
    h.append(b_renta)
    h.append(bloque_ocupacion(nombre, cod, p, PROV_NOMBRE[p], RANKING_OCUP))
    h.append(bloque_municipales(nombre, m, r))
    h.append(bloque_serie(nombre, serie, [p]))
    h.append(faq_html)
    rel = actualidad_de([s for s, (c, _) in ACTUALIDAD_MUNICIPIO.items() if c == cod], raiz)
    rel += [(f'{raiz}atlas/{atlas.ruta_pieza(q).replace("index.html", "")}', atlas.titular(q), 'Atlas') for q in ATLAS if cod in q['_muns']]
    if p in PIEZAS_EN_MUNICIPIOS:   # provincias donde cada municipio enlaza también las piezas sobre su provincia y la historia de su comunidad
        hist = f'{ccaa}-historia-electoral'
        prov_rel = actualidad_de([s for s, ps in ACTUALIDAD_LUGAR.items() if p in ps], raiz)
        prov_rel += actualidad_de([hist], raiz) if (ROOT / 'actualidad' / hist / 'index.html').exists() else []
        rel += prov_rel[:PIEZAS_EN_MUNICIPIOS[p]]
    h.append(bloque_relacionadas([], nivel, rel) if rel else '')
    if p in PIEZAS_EN_MUNICIPIOS:
        h.append(bloque_vecinos(nombre, cod, raiz))
    pob = T.MUN.set_index('mun_code').poblacion
    otras = sorted((c for c in CIUDADES if c[:2] == p and c != cod), key=lambda c: -pob[c])[:10]   # los diez más poblados; el resto, en la provincia
    otras.sort(key=lambda c: slug(T.MUN.loc[T.MUN.mun_code == c, 'municipio'].iloc[0]))
    li = [f'<li><a href="{raiz}{ruta_provincia(p)}">Elecciones en {"la provincia de " if not uni else ""}{escape(nprov)}</a></li>']
    if not uni:
        li.append(f'<li><a href="{raiz}elecciones/{ccaa}/">Elecciones en {escape(CCAA[ccaa][0])}</a></li>')
    li.append(f'<li><a href="{raiz}municipio/{PROV_SLUG[p]}/">Todos los municipios de {escape(PROV_NOMBRE[p])} con página propia</a></li>')
    li += [f'<li><a href="{raiz}{CIUDADES[c]}">Resultados en {escape(T.MUN.loc[T.MUN.mun_code == c, "municipio"].iloc[0])}</a></li>' for c in otras]
    li += [f'<li><a href="{raiz}elecciones/voto-y-renta-por-barrios/">Voto y renta por barrios en toda España</a></li>',
           f'<li><a href="{raiz}elecciones/mapa-electoral-seccion-censal/">Mapa electoral de España por sección censal</a></li>',
           f'<li><a href="{raiz}elecciones/que-voto-tu-calle/">Resultados calle a calle: qué votó tu sección censal desde 2004</a></li>']
    h.append('<h2>Más datos</h2><ul>' + ''.join(li) + '</ul>')
    h.append(bloque_metodo(ACT_29N))
    h.append(PIE)
    return ruta, ''.join(h)


# ---------- fichas de los municipios de menos de 1.000 habitantes: /municipio/<provincia>/<municipio>/ ----------
# Más ligeras que las de CIUDADES (unos 15 KB): sin secciones, renta, barrios ni gráficos, porque casi todos tienen una sola
# sección censal; el resultado del 29N va escrito en la página (no lo pinta un script) y la hoja de estilos es compartida.
PUEBLO_CSS = (':root{--pod:#6a3d9a;--otros:#5a5458;--cc:#f7d417}@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--pod:#9a72c9}}:root[data-theme="dark"]{--pod:#9a72c9}'
              '.r29 td.b{width:38%}.r29 .bar{display:block;height:14px;border-radius:2px;min-width:1px}'
              '.r29 .pt{display:inline-block;width:.7em;height:.7em;border-radius:50%;margin-right:.35em;vertical-align:baseline}'
              '.r29 td.n,.r29 th{white-space:nowrap}.aviso-pocos{font:15px var(--sans);color:var(--muted)}')
ART29 = {'PP': 'el PP', 'PSOE': 'el PSOE', 'PSC': 'el PSC', 'PNV': 'el PNV', 'BNG': 'el BNG', 'FA': 'el Frente Amplio', 'CUP': 'la CUP',
         'PRC': 'el PRC', 'PACMA': 'el PACMA'}


_SIGLA29 = {}


def nom29(k, cod):
    """Nombre corto de la candidatura del 29N: el de las piezas (resultados_29n.NOMBRE) o, en las listas pequeñas, sus siglas en Interior."""
    R = r29()
    if not _SIGLA29:
        for s_, k_ in zip(R.SIG, R.FAM26):
            _SIGLA29.setdefault(k_, s_)
    if k == 'PSOE' and cod[:2] in ('08', '17', '25', '43'):
        return 'PSC'
    return R.NOMBRE.get(k, _SIGLA29.get(k, k))


def art29(k, cod):
    n = nom29(k, cod)
    return ART29.get(n if n == 'PSC' else k, n)


def pueblo_29n(cod):
    """Cifras del 29N (escrutinio provisional, sin CERA) y de 2023 (por mesa) de un municipio, como en preguntas_29n."""
    R = r29()
    m, m23 = R.M26.loc[cod], R.M23.loc[cod]
    ps = sorted([k for k in R.P26 if m[k] > 0], key=lambda k: -m[k])
    return R, m, m23, ps


def bloque_pueblo_29n(nombre, cod):
    """«Resultados del 29N en X»: votos y porcentaje de cada candidatura, en blanco y nulos, y su porcentaje de 2023."""
    R, m, m23, ps = pueblo_29n(cod)
    raiz = RAIZ_REL
    val, val23 = m.validos, m23.validos
    filas = []
    mx = max([m[k] for k in ps] + [m.blancos, 1])
    for k in ps + ['BLANCO']:
        v = m.blancos if k == 'BLANCO' else m[k]
        color = '#c8c8c8' if k == 'BLANCO' else R.col(k)
        k23 = None if k == 'BLANCO' else R.COMP23.get(k)
        if k == 'BLANCO':
            p23 = m23.blancos / val23 if val23 else None
        else:
            p23 = m23[k23] / val23 if (k23 and k23 in m23.index and m23[k23] and val23) else None
        et = 'En blanco' if k == 'BLANCO' else escape(nom29(k, cod))
        filas.append(f'<tr><td><span class="pt" style="background:{color}"></span>{et}</td><td class="n">{num(v)}</td>'
                     f'<td class="n">{pct(v / val) if val else "—"}</td>'
                     f'<td class="b"><span class="bar" style="width:{100 * v / mx:.0f}%;background:{color}"></span></td>'
                     f'<td class="n">{pct(p23) if p23 is not None else "—"}</td></tr>')
    esc = '' if R.ESC_OK.get(cod, False) else f' Escrutado el {pct(m.censo_esc / m.censo)} del censo.'
    part = m.votantes / m.censo_esc if m.censo_esc else None
    part23 = m23.votantes / m23.censo if m23.censo else None
    return (f'<section class="r29" aria-labelledby="resultados-29n"><h2 id="resultados-29n">Resultados del 29N en {escape(nombre)}</h2>'
            + p_('Dato', f'Votaron {num(m.votantes)} de {num(m.censo_esc)} electores ({pct(part)}; en 2023, {pct(part23)}). '
                 f'Votos nulos: {num(m.nulos)}. Porcentajes sobre el voto válido (candidaturas y en blanco).{esc}')
            + f'<table><caption>Voto por candidatura en {escape(nombre)}, generales del 29 de noviembre de 2026</caption>'
              '<thead><tr><th scope="col">Candidatura</th><th scope="col">Votos</th><th scope="col">Voto</th><th scope="col"><span class="sr">Barra</span></th><th scope="col">2023</th></tr></thead>'
              f'<tbody>{"".join(filas)}</tbody></table>'
            + '<p class="leyenda">Escrutinio provisional del Ministerio del Interior, sin el voto de los residentes en el extranjero (CERA), que no se asigna a ningún municipio. '
              'La columna de 2023 compara con la misma candidatura o su equivalente (Frente Amplio con Sumar; en Navarra, UPN-PP con la suma de UPN y PP); '
              f'Podemos se presentó en 2023 dentro de Sumar. <a href="{raiz}elecciones/resultados-elecciones-generales-2026/">Resultados del 29N en toda España</a> · '
              f'<a href="{raiz}?m={cod}">{escape(nombre)} en el mapa</a></p></section>')


def entradilla_pueblo(nombre, cod):
    """Entradilla del 29N: quién ganó, por cuánto, la participación y qué cambió frente a 2023."""
    R, m, m23, ps = pueblo_29n(cod)
    val = m.validos
    g26, g23, _, marg = (x.iloc[0] for x in R.ganadores(R.M26.loc[[cod]], R.M23.loc[[cod]]))
    pc = lambda k: pct(m[k] / val)
    if g26 == 'EMPATE':
        empat = [k for k in ps if m[k] == m[ps[0]]]
        txt = (f'En las elecciones generales del 29 de noviembre de 2026 hubo empate en {escape(nombre)}: '
               + ' y '.join(escape(art29(k, cod)) for k in empat) + f' sacaron {num(m[ps[0]])} votos cada uno ({pc(ps[0])} del voto válido). ')
    else:
        seg = ps[1] if len(ps) > 1 else None
        dif_v = int(marg)
        txt = (f'{cap(escape(art29(g26, cod)))} ganó las elecciones generales del 29 de noviembre de 2026 en {escape(nombre)}, con el {pc(g26)} del voto válido '
               f'({num(m[g26])} {"voto" if m[g26] == 1 else "votos"})'
               + (f', {num(dif_v)} {"voto" if dif_v == 1 else "votos"} más que {escape(art29(seg, cod))} ({pc(seg)})' if seg else '') + '. ')
    if g23 == 'EMPATE':
        txt += 'En 2023 hubo empate en cabeza. '
    elif g23 == g26:
        txt += f'También ganó en 2023. '
    else:
        txt += f'En 2023 había ganado {escape(art29(g23, cod))}. '
    part, part23 = m.votantes / m.censo_esc, m23.votantes / m23.censo
    d = (float(f'{part * 100:.1f}') - float(f'{part23 * 100:.1f}')) / 100
    txt += (f'Votó el {pct(part)} del censo, ' + (f'{puntos(d)} puntos {"más" if d > 0 else "menos"} que en 2023.' if d else 'lo mismo que en 2023.'))
    return txt


def bloque_vecinos_29n(nombre, cod, raiz):
    """«Cómo votaron los municipios de alrededor» con el 29N: el más votado y la participación de cada vecino."""
    R = r29()
    filas = []
    for c in vecinos(cod):
        if c not in R.M26.index or c not in R.M23.index:
            continue
        m = T.MUN[T.MUN.mun_code == c]
        if m.empty:
            continue
        nom_c = escape(m.iloc[0].municipio)
        ruta_c = CIUDADES.get(c) or PUEBLOS.get(c)
        enl = f'<a href="{raiz}{ruta_c}">{nom_c}</a>' if ruta_c else nom_c
        g = R.ganadores(R.M26.loc[[c]], R.M23.loc[[c]])[0].iloc[0]
        mc = R.M26.loc[c]
        if not mc.validos:
            continue
        celda = 'Empate' if g == 'EMPATE' else f'{escape(nom29(g, c))} ({pct(mc[g] / mc.validos)})'
        filas.append([enl, celda, pct(mc.votantes / mc.censo_esc) if mc.censo_esc else '—'])
    if not filas:
        return ''
    return ('<h2 id="alrededor">Cómo votaron los municipios de alrededor</h2>'
            + tabla(f'Municipios de alrededor de {escape(nombre)}, generales del 29N', ['Municipio', 'Más votado', 'Participación'], filas)
            + '<p class="leyenda">Escrutinio provisional del Ministerio del Interior, sin CERA. Municipios que comparten límite según Wikidata, comprobado con el contorno del mapa.</p>')


def pagina_pueblo(cod):
    """Ficha ligera de un municipio de menos de 1.000 habitantes: el 29N, 2023, la serie desde 1977 y sus vecinos."""
    R = r29()
    if cod not in R.M26.index or cod not in R.M23.index:
        return None
    sin29 = not R.M26.at[cod, 'votantes']   # La Vansa i Fórnols: su mesa figura sin escrutar en el provisional de Interior
    m = T.MUN[T.MUN.mun_code == cod]
    fila = m.iloc[0]
    nombre, p = fila.municipio, fila.prov
    ccaa = PROV_CCAA[p]
    ruta = PUEBLOS[cod]
    nivel = ruta.count('/')
    global RAIZ_REL
    RAIZ_REL = '../' * nivel
    raiz = RAIZ_REL
    serie = T.serie(m)
    r = serie[T.ULTIMA]
    uni = len(CCAA[ccaa][2]) == 1
    nprov = CCAA[ccaa][0] if uni else PROV_NOMBRE[p]
    en_x = en_x_titulo(nombre, cod, p)
    titulo = f'Resultados elecciones generales 2026 en {en_x}: 29N y 2023'
    m26 = R.M26.loc[cod]
    if sin29:
        desc = f'Elecciones generales del 29N en {nombre}: su mesa figura sin escrutar en el provisional de Interior. Resultados de 2023 y desde 1977.'
    else:
        g26 = R.ganadores(R.M26.loc[[cod]], R.M23.loc[[cod]])[0].iloc[0]
        part = m26.votantes / m26.censo_esc
        gana = ('hubo empate en cabeza' if g26 == 'EMPATE' else f'ganó {art29(g26, cod)} con el {pct(m26[g26] / m26.validos)}')
        desc = f'Resultados de las elecciones generales del 29N en {nombre}: {gana} y votó el {pct(part)}. Votos de cada partido, 2023 y cada elección desde 1977.'
        if len(desc) > 160:
            desc = f'Resultados de las generales del 29N en {nombre}: {gana} y votó el {pct(part)}. Votos por partido, 2023 y desde 1977.'
    about = lugar(nombre, lugar(nprov, ESPANA))
    about['@type'] = 'City'
    ld = ld_pagina(titulo, desc, ruta, about)
    ld['datePublished'] = PUEBLOS_PUBLICADO
    ld['dateModified'] = LASTMOD[ruta] = ACT_29N   # 14-12: la serie llega al 29N
    cab = cabeza(titulo, desc, ruta, [ld], nivel, nombre)   # sin FAQ: repetiría la tabla del 29N en 5.000 páginas
    cab = re.sub(r'<style>.*?</style>', f'<link rel="stylesheet" href="{raiz}{CSS_FICHA}">', cab, count=1, flags=re.S)
    h = [cab, migas_html([(raiz, 'Inicio'), (raiz + 'municipio/', 'Municipios'), (raiz + f'municipio/{PROV_SLUG[p]}/', PROV_NOMBRE[p])])]
    h.append(f'<p class="kicker">Municipio · Elecciones generales del 29N de 2026</p>'
             f'<h1 data-miga="{escape(nombre)}">Resultados de las elecciones generales 2026 en {escape(nombre)}</h1>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Publicado el <time datetime="{PUEBLOS_PUBLICADO}">{fecha(PUEBLOS_PUBLICADO)}</time>'
             f' · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    if sin29:
        h.append(f'<p class="resumen">{tipo("Dato")}En el escrutinio provisional del 29N del Ministerio del Interior, la mesa de {escape(nombre)} '
                 f'figura sin escrutar: 0 de sus {num(m26.censo)} electores contados. {entradilla(nombre, f"en {nombre}", r, serie, ccaa)}</p>')
    else:
        h.append(f'<p class="resumen">{tipo("Dato")}{entradilla_pueblo(nombre, cod)}</p>')
    h.append(f'<p class="aviso-pocos">{escape(nombre)} tiene {num(fila.poblacion)} habitantes (padrón del INE, 2023): con tan pocos votantes, '
             'unos pocos votos mueven varios puntos los porcentajes.</p>')
    h.append('' if sin29 else bloque_pueblo_29n(nombre, cod))
    if sin29:   # con el 29N, la tabla de arriba ya lleva 2023 al lado de cada candidatura (14-12)
        h.append(bloque_resultado(nombre, r, grafico=False))
    h.append(f'<p><a class="vermapa" href="{raiz}?m={cod}">Ver {escape(nombre)} en el mapa</a></p>')
    h.append(bloque_serie(nombre, serie, [p], grafico=False))   # la tabla con las 16 generales; el gráfico de líneas pesa 4 KB por página
    h.append(bloque_vecinos_29n(nombre, cod, raiz))
    h.append('<h2>Más datos</h2><ul>'
             f'<li><a href="{raiz}municipio/{PROV_SLUG[p]}/">Resultados en todos los municipios de {escape(PROV_NOMBRE[p])}</a></li>'
             f'<li><a href="{raiz}{ruta_provincia(p)}">Elecciones en {"la provincia de " if not uni else ""}{escape(nprov)}</a></li>'
             f'<li><a href="{raiz}elecciones/resultados-elecciones-generales-2026/">Resultados del 29N en toda España</a></li></ul>')
    h.append(bloque_metodo_pueblo())
    h.append(PIE)
    return ruta, ''.join(h)


def bloque_metodo_pueblo():
    return (f'<h2>Método y fuentes</h2><dl class="ficha">'
            '<dt>Datos</dt><dd>29N: escrutinio provisional del Ministerio del Interior. 1977-2023: resultados oficiales por mesa y por municipio (Infoelectoral). '
            'Sin el voto de los residentes en el extranjero (CERA), que no se asigna a ningún municipio. Habitantes: padrón municipal del INE a 1 de enero de 2023.</dd>'
            '<dt>Cómo se calcula</dt><dd>Porcentajes sobre voto válido (candidaturas más votos en blanco), sumando votos. Participación: votantes entre censo. '
            f'Agrupación de partidos: <a href="{RAIZ_REL}generales-2026/metodologia.html">metodología del mapa</a>.</dd>'
            f'<dt>Datos abiertos</dt><dd>Las cifras de 1977 a 2023 salen de las <a href="{RAIZ_REL}generales-2026/metodologia.html#descargas">descargas del mapa</a> '
            f'(CSV, licencia <a href="{LICENCIA}">CC BY 4.0</a>).</dd>'
            f'<dt>Autoría y revisión</dt><dd><a href="{RAIZ_REL}sobre-mi.html">{esquema.FIRMA}</a>. Publicado el {fecha(PUEBLOS_PUBLICADO)}. '
            f'<a href="{RAIZ_REL}atlas/politica-editorial/">Política editorial</a> · <a href="{RAIZ_REL}atlas/correcciones/">Correcciones</a></dd></dl>')



# ---------- fichas de barrio: /municipio/<provincia>/<municipio>/<barrio>/ ----------
def ordinal(n):
    return f'{n}.º'


def puesto(valor, todos, alto=True):
    """Puesto de `valor` entre `todos` (1 = el más alto si alto)."""
    vs = sorted((v for v in todos if v is not None), reverse=alto)
    return vs.index(valor) + 1 if valor in vs else None


def gano_txt(r, ccaa):
    """«ganó el PSOE con el 34,1 %», o, si los dos primeros empataron a votos, «empataron el PSOE y ERC, con el 23,4 % cada uno»."""
    e = T.empate(r)
    if e:
        return f'empataron a votos {art_partido(e[0], ccaa)} y {art_partido(e[1], ccaa)}, con el {pct(T.pct_listas(r)[e[0]])} cada uno,'
    g = T.ganador(r)
    return f'ganó {art_partido(g, ccaa)} con el {pct(r["pct"][g])}'


def mas_votado_celda(r):
    """Celda «Más votado» de las tablas: «PSOE (34,1 %)» o «Empate: PSOE y ERC (23,4 %)»."""
    e = T.empate(r)
    if e:
        return f'Empate: {escape(T.NOMBRE[e[0]])} y {escape(T.NOMBRE[e[1]])} ({pct(T.pct_listas(r)[e[0]])})'
    g = T.ganador(r)
    return f'{escape(T.NOMBRE[g])} ({pct(r["pct"][g])})' if g else '—'


def art_partido(c, ccaa):
    reg = REGIONAL.get(ccaa, {})
    n = reg.get(c, T.NOMBRE[c].split(' /')[0])
    return ('el ' if c in ('PP', 'PSOE', 'PNV', 'BNG') or n == 'PSC' else '') + n


def cap(t):
    return t[0].upper() + t[1:]


def con_de(t):
    return 'del ' + t[3:] if t.startswith('el ') else 'de ' + t


def puntos(x):
    return f'{abs(x) * 100:.1f}'.replace('.', ',')


# Ilustración de cabecera de las fichas de barrio, una por ciudad (collages con IA de Nacho); el resto, la genérica
FOTOS_BARRIO = {
    '28079': ('barrios-madrid.jpg', 'Bloques de ladrillo de un barrio obrero frente a fachadas señoriales de Madrid, con una urna en medio y el plano de calles al fondo: un collage.'),
    '08019': ('barrios-barcelona.jpg', 'La cuadrícula del Eixample vista desde arriba, entre torres de pisos y casas con jardín, con sobres de votación volando: un collage.'),
    '46250': ('barrios-valencia.jpg', 'La catedral y los tejados de Ciutat Vella, fincas de la periferia y la huerta, con una urna en primer plano: un collage.'),
    '41091': ('barrios-sevilla.jpg', 'Una calle encalada del centro de Sevilla frente a bloques de pisos junto al Guadalquivir, con una urna: un collage.'),
    '29067': ('barrios-malaga.jpg', 'Edificios del centro de Málaga, torres de la costa y el puerto al fondo, con una urna en primer plano: un collage.'),
}
FOTO_BARRIO_GENERICA = ('barrios-generica.jpg', 'Un bloque de pisos, casas bajas y un edificio antiguo cosidos como un mosaico urbano, con una urna en el centro: un collage.')


def foto_barrio(cod, raiz):
    f, alt = FOTOS_BARRIO.get(cod, FOTO_BARRIO_GENERICA)   # cod None: la genérica (portada de barrios)
    return (f'<figure class="foto"><img src="{raiz}img/elecciones/{f}" alt="{escape(alt)}" width="1280" height="720" loading="eager">'
            f'<figcaption>{escape(alt)} Ilustración generada con IA para Mapa Electoral. <a href="{raiz}atlas/politica-editorial/#ia">Uso de IA</a>.</figcaption></figure>')


def intensidad(v):
    return 0.45 if v < 0.30 else 0.65 if v < 0.40 else 0.85 if v < 0.50 else 1


def ruta_barrio(cod, b):
    return CIUDADES[cod] + b['slug'] + '/'


def dato_demo(v, fmt):
    return '—' if v is None or v != v else fmt(v)


def pagina_barrio(cod, b, todos):
    m = T.MUN[T.MUN.mun_code == cod]
    ciudad, p = m.iloc[0].municipio, m.iloc[0].prov
    ccaa = PROV_CCAA[p]
    ruta = ruta_barrio(cod, b)
    nivel = ruta.count('/')
    global RAIZ_REL
    RAIZ_REL = '../' * nivel
    raiz = RAIZ_REL
    nombre, r, dm, cods = b['nombre'], b['r'], b['demo'], b['secciones']
    fichas = [x for x in todos if x['ficha']]
    n = len(fichas)
    tipo_b = 'barrio' if b['nivel'] == 10 else 'distrito'
    tipos = 'barrios' if b['nivel'] == 10 else 'distritos'
    # el 29N (r, rc) frente a 2023 (r23, rc23); la descripción sigue en 2023 hasta que Nacho la cambie
    r23 = b['r23']
    rc = TB.resultado(TB.LARGO[(TB.LARGO.eleccion == TB.ACTUAL) & TB.LARGO.mun_code.eq(cod)])
    rc23 = TB.resultado(TB.LARGO[(TB.LARGO.eleccion == T.ULTIMA) & TB.LARGO.mun_code.eq(cod)])
    dc = TB.demografia(TB.LARGO[(TB.LARGO.eleccion == T.ULTIMA) & TB.LARGO.mun_code.eq(cod)].tract_code)
    n_sumar, nombres = nombres_29n(r, (p,))
    lista_sumar = n_sumar.replace(' y Podemos', '')
    artp = lambda c: lista_sumar if c == 'SUMAR' else art_partido(c, ccaa)
    nomp = lambda c: nombres.get(c, T.NOMBRE[c])
    g = T.ganador(r)
    resto = sorted((c for c in T.FAM if c not in (g, 'OTROS') and r['pct'][c]), key=lambda c: -r['pct'][c])
    seg = resto[0]
    gc = T.ganador(rc)
    g23 = T.ganador(r23)
    nom_g, nom_s = artp(g), artp(seg)
    zona = ZONAS.get(b['distrito'])
    dist = (zona[0].format(ciudad=ciudad) if zona else f', en el distrito de {b["distrito"]}') if b['distrito'] and slug(b['distrito']) != slug(nombre) else ''
    p_part = puesto(r['part'], [x['r']['part'] for x in fichas])
    p_renta = puesto(dm['renta_uc'], [x['demo']['renta_uc'] for x in fichas]) if dm['renta_uc'] else None
    # el partido que más se separa de la ciudad
    dif = {c: (r['pct'][c] or 0) - (rc['pct'][c] or 0) for c in T.FAM if c != 'OTROS'}
    lejos = max(dif, key=lambda c: abs(dif[c]))

    titulo = f'Elecciones en {nombre} ({ciudad}): cómo vota el {tipo_b}, calle a calle y sección a sección'
    # 14-12-2026 (Nacho, tarjeta: «Sí, las tres»): la descripción, con el 29N y el dato de 2023 entre paréntesis
    desc = (f'{cap(nombre)}{dist} ({ciudad}): el 29N ganó {nom_g} con el {pct(r["pct"][g])}' + (f' ({pct(r23["pct"][g])} en 2023)' if r23['pct'].get(g) else '')
            + f' y votó el {pct(r["part"])} del censo. '
            f'Busca tu calle: renta, edad, población extranjera y voto de sus {num(len(cods))} secciones censales desde 2004.')
    about = {'@type': 'Place', 'name': f'{nombre} ({ciudad})', 'containedInPlace': {'@type': 'City', 'name': ciudad, 'url': BASE + CIUDADES[cod],
             'containedInPlace': lugar(PROV_NOMBRE[p], ESPANA)}}
    ld = ld_pagina(titulo, desc, ruta, about)
    ld['datePublished'] = BARRIOS_PUBLICADO
    ld['dateModified'] = max(ACTUALIZADO, BARRIOS_PUBLICADO, ACT_29N)
    pasos = [(raiz, 'Inicio'), (raiz + 'municipio/', 'Municipios'), (raiz + f'municipio/{PROV_SLUG[p]}/', PROV_NOMBRE[p]), (raiz + CIUDADES[cod], ciudad)]
    ld['primaryImageOfPage'] = BASE + 'img/elecciones/' + FOTOS_BARRIO.get(cod, FOTO_BARRIO_GENERICA)[0]
    # en las preguntas y recuadros del 29N el barrio lleva su distrito, que es lo que se busca: «mesa electoral Chamberí»
    lugar_b = f'{nombre} ({b["distrito"]})' if b['distrito'] and slug(b['distrito']) != slug(nombre) else nombre
    # 30-11 (Nacho): sin las preguntas de dónde votar, mesa y voto por correo, que caducaron con el 29N
    faq_b, faq_b_ld = '', None
    h = [cabeza(titulo, desc, ruta, [ld, faq_b_ld], nivel, nombre, imagen='img/elecciones/' + FOTOS_BARRIO.get(cod, FOTO_BARRIO_GENERICA)[0])]   # las migas de pan en JSON-LD las añade esquema.py
    h.append(migas_html(pasos))
    antetitulo = (f'Pedanía de {ciudad}' if zona and zona[1] == 'pedanía' else
                  f'{tipo_b.capitalize()} de {ciudad}' + (" · " + zona[1] if zona else dist.replace(", en el distrito de", " · distrito")))
    h.append(f'<p class="kicker">{escape(antetitulo)} · Generales 2004-2026</p>'
             f'<h1 data-miga="{escape(nombre)}">Elecciones en {escape(nombre)}</h1>')
    h.append(f'<p class="subtitulo">Cómo vota este {tipo_b} de {escape(ciudad)}, quién vive en él y en qué se separa del resto de la ciudad</p>')
    act = max(ACTUALIZADO, BARRIOS_PUBLICADO, ACT_29N)
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{act}">{fecha(act)}</time></p>')
    h.append(foto_barrio(cod, raiz))

    # entradilla
    comp_part = r['part'] - rc['part']
    t_part = (f'{puntos(comp_part)} puntos {"más" if comp_part > 0 else "menos"} que el conjunto de {escape(ciudad)} ({pct(rc["part"])})'
              if abs(comp_part) >= 0.005 else f'casi lo mismo que el conjunto de {escape(ciudad)} ({pct(rc["part"])})')
    lead = (f'En {escape(nombre)}{escape(dist)}, {escape(nom_g)} fue la fuerza más votada en las elecciones generales del 29 de noviembre de 2026, con el {pct(r["pct"][g])} del voto válido, '
            f'por delante {con_de(escape(nom_s))} ({pct(r["pct"][seg])}). Votó el {pct(r["part"])} de sus {num(r["censo"])} electores, {t_part}')
    lead += (f': es el {ordinal(p_part)} de los {num(n)} {tipos} de la ciudad con más participación.' if p_part and n >= 5 else '.')
    if g23 and r23['part']:
        dp = round(r['part'] * 1000) - round(r23['part'] * 1000)
        t_dp = (f'la participación {"subió" if dp > 0 else "bajó"} {puntos(dp / 1000)} puntos' if dp else 'la participación fue la misma')
        if T.empate(r23):
            lead += f' En las generales de 2023 hubo empate a votos entre los dos primeros; {t_dp}.'
        elif g23 == g:
            lead += f' {cap(escape(nom_g))} ya había ganado en 2023, con el {pct(r23["pct"][g])}; desde entonces, {t_dp}.'
        else:
            lead += (f' En 2023 había ganado {escape(art_partido(g23, ccaa))}, con el {pct(r23["pct"][g23])} '
                     f'({pct(r["pct"][g23])} el 29N); desde entonces, {t_dp}.')
    h.append(f'<p class="resumen">{tipo("Dato")}{lead}</p>')
    h.append(f'<p class="calle">¿Y en tu calle? <a href="{raiz}elecciones/que-voto-tu-calle/">Busca tu dirección</a> y mira qué votó tu sección censal en cada elección desde 2004.</p>')
    if g != gc:
        h.append(p_('Dato', f'El 29N, en el conjunto de la ciudad ganó {escape(artp(gc))} ({pct(rc["pct"][gc])}); aquí, {escape(nom_g)} le saca a {escape(artp(gc)) if gc != seg else "ese partido"} '
                    f'{puntos(r["pct"][g] - r["pct"][gc])} puntos.'))
    if abs(dif[lejos]) >= 0.03:
        h.append(p_('Dato', f'Donde más se separa {escape(nombre)} del resto de {escape(ciudad)} el 29N es en el voto {con_de(escape(artp(lejos)))}: '
                    f'{pct(r["pct"][lejos])}, frente al {pct(rc["pct"][lejos])} de la ciudad, {puntos(dif[lejos])} puntos {"más" if dif[lejos] > 0 else "menos"}.'))
    # quién vive
    frases = [f'Viven en {escape(nombre)} {num(dm["poblacion"])} personas (Atlas de distribución de renta de los hogares del INE, 2023)']
    if dm['edad_media']:
        frases.append(f'con una edad media de {dm["edad_media"]:.1f} años ({dc["edad_media"]:.1f} en {escape(ciudad)})'.replace('.', ','))
    txt = ', '.join(frases) + '. '
    if dm['extranjeros'] is not None:
        txt += f'El {pct(dm["extranjeros"])} tiene nacionalidad extranjera, frente al {pct(dc["extranjeros"])} de la ciudad. '
    if dm['estudios_sup_2021'] is not None:
        txt += f'Según el censo de 2021, el {pct(dm["estudios_sup_2021"])} de los adultos tiene estudios superiores ({pct(dc["estudios_sup_2021"])} en la ciudad)'
        txt += (f' y la tasa de paro era del {pct(dm["paro_2021"])} ({pct(dc["paro_2021"])}).' if dm['paro_2021'] is not None else '.')
    h.append(p_('Dato', txt))
    if dm['renta_uc']:
        h.append(p_('Dato', f'La renta neta media por unidad de consumo es de {euros(dm["renta_uc"])} al año ({euros(dc["renta_uc"])} en {escape(ciudad)})'
                    + (f': el {ordinal(p_renta)} {tipo_b} con más renta de los {num(n)} de la ciudad' if p_renta and n >= 5 else '')
                    + (f'. El {pct(dm["pobreza"])} de la población vive por debajo del umbral de pobreza relativa (menos del 60 % de la renta mediana).' if dm['pobreza'] is not None else '.')))
    h.append(f'<p><a class="vermapa" href="{raiz}?m={cod}">Ver {escape(nombre)} calle a calle en el mapa de {escape(ciudad)}</a></p>')

    # mapa
    secs = TB.secciones(cods)
    col = {s['cod']: (T.COLOR[s['gana']], intensidad(s['pct'])) for s in secs}
    svg = TB.mapa(cod, cods, col, f'Partido más votado en cada sección censal de {nombre} el 29N de 2026')
    if svg:
        cuenta = {}
        for s in secs:
            cuenta[s['gana']] = cuenta.get(s['gana'], 0) + 1
        reparto = '; '.join(f'{escape(artp(c))}, en {num(k)}' for c, k in sorted(cuenta.items(), key=lambda x: -x[1]) if c != 'EMPATE')
        if cuenta.get('EMPATE'):
            reparto += f', y en {num(cuenta["EMPATE"])} empataron a votos los dos primeros'
        h.append('<h2>Sección a sección</h2>'
                 + p_('Dato', f'{escape(cap(nombre))} tiene {num(len(cods))} secciones censales, la unidad más pequeña con resultados electorales (entre 500 y 2.500 electores cada una). '
                      f'El 29N ganó {reparto}.')
                 + figura(svg, f'Partido más votado en cada sección censal de {escape(nombre)}, generales del 29 de noviembre de 2026; el color es más intenso cuanto mayor es su voto (menos del 30 %, 30-40 %, 40-50 %, 50 % o más). En gris, las secciones vecinas. '
                          'Límites de las secciones: INE; del barrio: '
                          + (escape(TB.FUENTES[cod]['fuente']) if cod in TB.FUENTES else '© colaboradores de OpenStreetMap (ODbL)') + '.', leyenda_partidos(cuenta, {**nombres, 'SUMAR': lista_sumar})))
    con_part = [s for s in secs if s['part'] is not None and s['censo'] >= 200]
    if len(con_part) >= 4:
        a, z = max(con_part, key=lambda s: s['part']), min(con_part, key=lambda s: s['part'])
        frase = (f'Dentro del {tipo_b} también hay distancia: en la sección que más votó ({distrito_seccion(a["cod"])}) participó el {pct(a["part"])}, '
                 f'y en la que menos ({distrito_seccion(z["cod"])}), el {pct(z["part"])}')
        if a['renta'] and z['renta'] and a['renta'] == a['renta'] and z['renta'] == z['renta']:
            frase += f'. La primera tiene una renta de {euros(a["renta"])} por unidad de consumo; la segunda, de {euros(z["renta"])}'
        h.append(p_('Dato', frase + '.'))
    filas = [[distrito_seccion(s['cod']).capitalize(), num(s['censo']), pct(s['part']),
              f'<span style="color:{T.COLOR[s["gana"]]}">■</span> {escape(nomp(s["gana"]))} ({pct(s["pct"])})',
              euros(s['renta']) if s['renta'] and s['renta'] == s['renta'] else '—'] for s in secs]
    t_sec = tabla(f'Secciones censales de {escape(nombre)}: generales del 29N de 2026 y renta por unidad de consumo (INE, 2023)',
                  ['Sección', 'Censo', 'Participación', 'Más votado', 'Renta'], filas)
    h.append(t_sec if len(filas) <= 12 else f'<details><summary>Las {num(len(filas))} secciones de {escape(nombre)}, una a una</summary>{t_sec}</details>')

    # resultado
    filas = [[escape(nomp(c)), pct(r['pct'][c]), num(r['votos'][c]), cambio_puntos(r['pct'][c], r23['pct'][c]), pct(rc['pct'][c])]
             for c in sorted(T.FAM, key=lambda c: -(r['pct'][c] or 0)) if (r['pct'][c] or 0) >= 0.005 or c == 'OTROS']
    fb = fila_blancos(r, rc)
    if fb:
        fb[0].insert(3, cambio_pct(fb, blancos(r23)[1], r))
    nota_sumar = (f'«{n_sumar}» suma las dos listas, que el 29N se presentaron por separado; el cambio de esa fila es frente a Sumar en 2023.' if r.get('sumar_b')
                  else f'{n_sumar} se compara con Sumar, que en 2023 incluía a Podemos.')
    h.append('<h2>Resultado del 29N y cambio frente a 2023</h2>'
             + p_('Dato', f'Voto por partido sobre voto válido (candidaturas más blancos) en las {num(len(cods))} secciones de {escape(nombre)} el 29 de noviembre de 2026, '
                  f'y cambio en puntos frente a las generales de 2023. La línea discontinua marca el resultado del conjunto de {escape(ciudad)}.')
             + f'<figure>{barras(r, rc, nombres)}<figcaption>Elecciones generales del 29 de noviembre de 2026: escrutinio provisional, sin voto desde el extranjero (CERA). Fuente: Ministerio del Interior.</figcaption></figure>'
             + tabla(f'Voto por partido en {escape(nombre)}, 29N 2026', ['Partido', 'Voto', 'Votos', 'Cambio frente a 2023 (puntos)', escape(ciudad)], filas + fb)
             + (f'<p class="leyenda">{escape(nota_sumar)}</p>' if (r['pct'].get('SUMAR') or 0) >= 0.005 else ''))

    # serie desde 2004
    s = TB.serie(cods)
    ys = [y for y in TB.ELEC if s[y]]
    if len(ys) >= 4:
        fams = [c for c in T.FAM if c != 'OTROS' and max((s[y]['pct'][c] or 0) for y in ys) >= 0.05]
        filas = [[T.etiqueta(y), pct(s[y]['part']), escape(T.nombre_ganador(s[y], y, p))] + [pct(s[y]['pct'][c]) if s[y]['pct'][c] else '—' for c in fams] for y in ys]
        # el más votado de cada elección, por su lista de ese año (Podemos en 2015 no es el Sumar de 2023)
        ganadores = [T.nombre_ganador(s[y], y, p) for y in ys]
        art = {T.nombre_ganador(s[y], y, p): art_partido(T.ganador(s[y]), ccaa) if T.ganador(s[y]) != 'SUMAR' else T.nombre_ganador(s[y], y, p) for y in ys}
        fam_g = [T.ganador(s[y]) for y in ys]   # los cambios, por familia: de Podemos a Unidos Podemos no hay cambio
        cambios = sum(1 for i in range(1, len(fam_g)) if fam_g[i] != fam_g[i - 1])
        if cambios == 0 and len(set(ganadores)) > 1:   # la familia de Sumar, Podemos e IU, con un nombre en cada elección
            t = (f'El espacio de Sumar, Podemos e IU ha sido el más votado en {escape(nombre)} en todas las generales desde {T.etiqueta(ys[0])}: '
                 + ', '.join(f'{escape(n)} ({", ".join(T.etiqueta(y) for y in ys if T.nombre_ganador(s[y], y, p) == n)})' for n in dict.fromkeys(ganadores)) + '.')
        elif cambios == 0:
            t = f'{cap(art[ganadores[0]])} ha ganado en {escape(nombre)} todas las generales desde {T.etiqueta(ys[0])}.'
        else:
            veces = {c: ganadores.count(c) for c in dict.fromkeys(ganadores)}   # en orden de aparición: estable entre reconstrucciones
            t = (f'Desde {T.etiqueta(ys[0])}, el {tipo_b} ha cambiado de partido más votado {cambios} {"vez" if cambios == 1 else "veces"}: '
                 + ', '.join(f'{escape(art[c])} ganó en {k}' for c, k in sorted(veces.items(), key=lambda x: -x[1])) + f' de {len(ys)} elecciones.')
        dp = s[ys[-1]]['part'] - s[ys[0]]['part']
        t += f' La participación ha pasado del {pct(s[ys[0]]["part"])} en {T.etiqueta(ys[0])} al {pct(s[ys[-1]]["part"])} en {T.etiqueta(ys[-1])}.'
        falta = [T.etiqueta(y) for y in TB.ELEC if not s[y]]
        h.append(f'<h2>De {T.etiqueta(ys[0])} a {T.etiqueta(ys[-1])}</h2>' + p_('Dato', t)
                 + tabla(f'Participación, partido más votado y voto por partido en {escape(nombre)}, generales de {T.etiqueta(ys[0])} a {T.etiqueta(ys[-1])}',
                         ['Elección', 'Participación', 'Más votado'] + [escape(T.NOMBRE[c]) for c in fams], filas)
                 + '<p class="leyenda">Con las secciones censales de 2023: los resultados de cada elección son los de las secciones que ya existían con el mismo código; '
                 'los del 29N, que se votó con las secciones de 2026, se llevan a las de 2023 (ver «Método y fuentes»). '
                 + (f'No se muestran {", ".join(falta)} porque entonces faltaba más del 20 % del censo actual (secciones creadas o renumeradas después). ' if falta else '')
                 + 'Las familias agrupan a cada partido con sus antecesores y coaliciones (Podemos, IU y Sumar; Junts y CiU). '
                 + (escape(T.nota_separadas(s, ys, p)) if 'SUMAR' in fams else '') + '</p>')

    # quién vive: tabla
    filas = [['Habitantes (2023)', num(dm['poblacion']), num(dc['poblacion'])],
             ['Edad media', dato_demo(dm['edad_media'], lambda v: f'{v:.1f}'.replace('.', ',')), dato_demo(dc['edad_media'], lambda v: f'{v:.1f}'.replace('.', ','))],
             ['Menores de 18 años', dato_demo(dm['menores18'], pct), dato_demo(dc['menores18'], pct)],
             ['65 años o más', dato_demo(dm['mayores65'], pct), dato_demo(dc['mayores65'], pct)],
             ['Nacionalidad extranjera', dato_demo(dm['extranjeros'], pct), dato_demo(dc['extranjeros'], pct)],
             ['Nacidos fuera de España (2021)', dato_demo(dm['nacidos_fuera_2021'], pct), dato_demo(dc['nacidos_fuera_2021'], pct)],
             ['Con estudios superiores (2021)', dato_demo(dm['estudios_sup_2021'], pct), dato_demo(dc['estudios_sup_2021'], pct)],
             ['Tasa de paro (2021)', dato_demo(dm['paro_2021'], pct), dato_demo(dc['paro_2021'], pct)],
             ['Renta neta por unidad de consumo', dato_demo(dm['renta_uc'], euros), dato_demo(dc['renta_uc'], euros)],
             ['Renta neta por habitante', dato_demo(dm['renta_pc'], euros), dato_demo(dc['renta_pc'], euros)],
             ['Bajo el umbral de pobreza relativa', dato_demo(dm['pobreza'], pct), dato_demo(dc['pobreza'], pct)]]
    h.append('<h2>Quién vive en el ' + tipo_b + '</h2>'
             + tabla(f'Población, edad, origen, estudios y renta de {escape(nombre)} y de {escape(ciudad)}', ['', escape(nombre), escape(ciudad)], filas)
             + '<p class="leyenda">Medias de las secciones del barrio ponderadas por su población. Atlas de Distribución de Renta de los Hogares del INE (2023); '
               'estudios, paro y lugar de nacimiento, del censo de población de 2021. La relación entre estas cifras y el voto es entre barrios, no entre personas.</p>')

    # otros barrios
    mismos = [x for x in fichas if x is not b and b['distrito'] and x['distrito'] == b['distrito']]
    li = [f'<li><a href="{raiz}{ruta_barrio(cod, x)}">{escape(x["nombre"])}</a>: {escape(artp(T.ganador(x["r"])))} el 29N, participación del {pct(x["r"]["part"])}</li>' for x in mismos]
    if li:
        h.append(f'<h2>{escape(zona[2].format(ciudad=ciudad)) if zona else "Otros barrios del distrito de " + escape(b["distrito"])}</h2><ul>' + ''.join(li) + '</ul>')
    h.append(f'<h2>Más datos</h2><ul><li><a href="{raiz}{CIUDADES[cod]}#barrios">Todos los {tipos} de {escape(ciudad)}</a></li>'
             f'<li><a href="{raiz}municipio/barrios/">Barrios de las grandes ciudades de España</a></li>'
             f'<li><a href="{raiz}{CIUDADES[cod]}">Elecciones en {escape(ciudad)}, desde 1977</a></li>'
             f'<li><a href="{raiz}elecciones/participacion-electoral-por-barrio/">Participación electoral por barrio en toda España</a></li>'
             f'<li><a href="{raiz}elecciones/voto-y-renta-por-barrios/">Voto y renta por barrios en toda España</a></li></ul>')
    h.append(faq_b)
    h.append(bloque_metodo_barrio(tipo_b, cod))
    h.append(PIE)
    return ruta, ''.join(h)


# agrupaciones que no son distritos (Murcia: casco urbano y pedanías): frase, antetítulo y título de «otros barrios»
ZONAS = {'Pedanías': (', una de las pedanías de {ciudad}', 'pedanía', 'Otras pedanías de {ciudad}'),
         'Casco urbano': (', en el casco urbano', 'casco urbano', 'Otros barrios del casco urbano de {ciudad}')}


def bloque_metodo_barrio(tipo_b, cod=None):
    if cod in TB.FUENTES:
        f = TB.FUENTES[cod]
        limites = (f'Los límites de los barrios de {escape(_nom(cod))} salen de <a href="{escape(f["web"])}">{escape(f["fuente"])}</a>, '
                   'porque OpenStreetMap no tiene los barrios de esta ciudad. ')
    else:
        limites = ('Los límites de barrios y distritos son los de OpenStreetMap (© colaboradores de OpenStreetMap, '
                   '<a href="https://opendatacommons.org/licenses/odbl/">licencia ODbL</a>), que en la mayoría de ciudades copian la división oficial del ayuntamiento'
                   + (f'; en {", ".join(escape(_nom(c)) for c in sorted(TB.FUENTES, key=_nom))}, que no los tienen en OpenStreetMap, se usan los del ayuntamiento '
                      'o la mejor recopilación disponible (cada ficha lo indica)' if cod is None and TB.FUENTES else '') + '. ')
    return (f'<h2>Método y fuentes</h2><dl class="ficha">'
            f'<dt>Qué es el {tipo_b}</dt><dd>{limites}'
            'Cada sección censal del INE se asigna al barrio con el que comparte más superficie; las que caen menos de la mitad dentro de un barrio no se asignan. '
            'Como las secciones no siempre siguen los límites de los barrios, alguna manzana del borde puede quedar en el barrio vecino.</dd>'
            '<dt>Datos</dt><dd>Resultados oficiales por mesa del Ministerio del Interior (Infoelectoral) agregados por sección censal, sin el voto de los residentes en el extranjero (CERA); '
            'los del 29 de noviembre de 2026, del escrutinio provisional por sección censal de Interior. '
            'El 29N se votó con las secciones censales de 2026: las que no existían en 2023 (el 1,4 % del censo) reparten su voto entre las secciones de 2023 '
            'de las que salen, en proporción a su censo de 2023, para comparar con las elecciones anteriores; las que no tienen correspondencia clara (el 0,5 %) quedan fuera. '
            'Renta y población: Atlas de Distribución de Renta de los Hogares del INE (2023); estudios, paro y lugar de nacimiento: censo de población de 2021.</dd>'
            '<dt>Cómo se calcula</dt><dd>Porcentajes sobre voto válido (candidaturas más votos en blanco), sumando votos de las secciones, no promediando porcentajes. '
            f'Participación: votantes entre censo. Agrupación de partidos y límites: <a href="{RAIZ_REL}generales-2026/metodologia.html">metodología del mapa</a>.</dd>'
            f'<dt>Datos abiertos</dt><dd>Las cifras salen de las <a href="{RAIZ_REL}generales-2026/metodologia.html#descargas">descargas del mapa</a> (CSV, licencia <a href="{LICENCIA}">CC BY 4.0</a>); '
            f'la relación entre secciones y barrios está en <a href="{atlas.REPO}/blob/main/data/barrios/secciones_barrio.csv">data/barrios/secciones_barrio.csv</a>.</dd>'
            f'<dt>Autoría y revisión</dt><dd><a href="{RAIZ_REL}sobre-mi.html">{esquema.FIRMA}</a>. Publicado el {fecha(BARRIOS_PUBLICADO)}; actualizado el {fecha(max(ACTUALIZADO, BARRIOS_PUBLICADO))}. '
            f'<a href="{RAIZ_REL}atlas/politica-editorial/">Política editorial</a> · <a href="{RAIZ_REL}atlas/correcciones/">Correcciones</a></dd></dl>')


def bloque_barrios(cod, nombre, todos):
    """Bloque de la ficha del municipio con la tabla de sus barrios y el enlace a cada ficha."""
    fichas = [b for b in todos if b['ficha']]
    if len(fichas) < 2:
        return ''
    tipos = 'barrios' if fichas[0]['nivel'] == 10 else 'distritos'
    ccaa = PROV_CCAA[cod[:2]]
    con_d = any(b['distrito'] for b in fichas)
    orden = sorted(fichas, key=lambda b: (slug(b['distrito'] or ''), slug(b['nombre'])))
    _, nombres = nombres_29n({}, (cod[:2],))
    filas = []
    for b in orden:
        g = T.ganador(b['r'])
        filas.append([f'<a href="{b["slug"]}/">{escape(b["nombre"])}</a>'] + ([escape(b['distrito'] or '—')] if con_d else [])
                     + [pct(b['r']['part']), f'<span style="color:{T.COLOR[g]}">■</span> {escape(nombres.get(g, T.NOMBRE[g]))} ({pct(b["r"]["pct"][g])})',
                        euros(b['demo']['renta_uc']) if b['demo']['renta_uc'] else '—'])
    part = sorted(fichas, key=lambda b: -b['r']['part'])
    sin = [b['nombre'] for b in todos if not b['ficha']]
    txt = (f'{escape(nombre)} tiene ficha propia para {num(len(fichas))} {tipos}, con el voto de cada sección censal, la renta y quién vive en ellos. '
           f'El 29N el que más votó fue <a href="{part[0]["slug"]}/">{escape(part[0]["nombre"])}</a> ({pct(part[0]["r"]["part"])}) y el que menos, '
           f'<a href="{part[-1]["slug"]}/">{escape(part[-1]["nombre"])}</a> ({pct(part[-1]["r"]["part"])}). '
           f'Para bajar a tu calle, busca tu dirección en los <a href="{RAIZ_REL}elecciones/que-voto-tu-calle/">resultados calle a calle</a>.')
    return (f'<h2 id="barrios">{tipos.capitalize()} de {escape(nombre)}</h2>' + p_('Dato', txt)
            + tabla(f'Generales del 29N de 2026 en cada {tipos[:-1]} de {escape(nombre)}', ['Barrio' if tipos == 'barrios' else 'Distrito'] + (['Distrito'] if con_d else [])
                    + ['Participación', 'Más votado', 'Renta por u. c.'], filas, num_desde=2 if con_d else 1)
            + (f'<p class="leyenda">Sin ficha propia, por tener menos de {TB.MINIMO} secciones censales: {escape(", ".join(sorted(sin)))}.</p>' if sin else ''))


CENSO = pd.read_csv(ROOT / 'data' / 'censo' / 'censo_municipios_2023_2026.csv', dtype={'mun_code': str}).set_index('mun_code')
CENSO_INE = 'https://www.ine.es/oficina_censo/elecgen2026/Elecgral_2026_cc_tab4.xlsx'


def censo_29n(cods):
    """Electores para el 29N (residentes, CERA, total) y total de 2023 de uno o varios municipios, del censo de consulta del INE."""
    c = CENSO.loc[CENSO.index.intersection([cods] if isinstance(cods, str) else list(cods))]
    if c.empty:
        return None
    t23 = None if c.cer_2023.isna().all() else int(c.cer_2023.sum() + c.cera_2023.sum())
    return int(c.cer_2026.sum()), int(c.cera_2026.sum()), int(c.cer_2026.sum() + c.cera_2026.sum()), t23


def variacion(total, t23):
    v = (total - t23) / t23 * 100
    return f'{f"{v:+.{2 if abs(v) < 0.1 else 1}f}".replace(".", ",").replace("-", "−")} %'


def bloque_censo(nombre, cods, ambito='el municipio', provincias=(), en=None):
    """Bloque «Censo electoral para el 29N» y su pregunta frecuente. provincias: [(código, enlace)] para la tabla de una comunidad."""
    c = censo_29n(cods)
    if not c:
        return '', None
    cer, cera, total, t23 = c
    en = en or f'en {nombre}'
    de = re.sub(r'^de el ', 'del ', 'de ' + en[3:])
    en_el = 'en él' if ambito.startswith('el ') else 'en ella'
    txt = (f'Para las generales del 29 de noviembre de 2026, el censo electoral {escape(de)} fue de {num(total)} electores: '
           f'{num(cer)} viven en {ambito} y {num(cera)} están inscritos {en_el} pero viven en el extranjero (CERA).')
    if t23:
        d = total - t23
        txt += (f' En las generales de 2023 eran {num(t23)}, así que el censo tiene {num(abs(d))} {"elector" if abs(d) == 1 else "electores"} {"más" if d >= 0 else "menos"} ({variacion(total, t23)}).'
                if d else f' En las generales de 2023 eran los mismos, {num(t23)}.')
    tab = ''
    if provincias:
        filas = []
        for pc, enlace in provincias:
            cp = censo_29n(CENSO.index[CENSO.index.str[:2] == pc])
            filas.append([enlace, num(cp[0]), num(cp[1]), num(cp[2]), variacion(cp[2], cp[3]) if cp[3] else '—'])
        tab = tabla(f'Censo electoral de las generales de 2026 {escape(en)}, por provincia', ['Provincia', 'Residentes en España', 'En el extranjero', 'Total', 'Cambio desde 2023'], filas)
    html_ = ('<h2 id="censo">Censo electoral para el 29N</h2>' + p_('Dato', txt) + tab
             + f'<p class="leyenda">Fuente: INE, Oficina del Censo Electoral, <a href="{CENSO_INE}">censo de consulta de las generales de 2026</a> y el de 2023, por municipio. '
               'Es el censo que se expuso para consultas y reclamaciones antes de la votación; el definitivo pudo variar ligeramente. '
               'Los electores que viven en el extranjero votan desde allí y su voto se suma al de la provincia, no al resultado de cada municipio.</p>')
    q = (f'¿Cuántos electores había {en} en las elecciones del 29N?',
         f'{num(total)}, según el censo de consulta del INE: {num(cer)} residentes en {ambito} y {num(cera)} residentes en el extranjero.')
    return html_, q


OCUP = pd.read_csv(ROOT / 'data' / 'censo' / 'censo_municipios.csv', dtype={'mun_code': str}).query('anyo == 2023').set_index('mun_code')
OCUP_INE = 'https://www.ine.es/jaxiT3/Tabla.htm?t=70004'
GRUPOS = [('ocup_alta', 'Alta cualificación', 'directivos, profesionales y técnicos'),
          ('ocup_media', 'Cualificación media', 'administrativos, comercio, hostelería, agricultura, oficios y operadores'),
          ('ocup_elemental', 'Elementales', 'peones, limpieza, reparto y otras tareas sin cualificación')]


def reparto_ocup(df):
    """Reparto de los ocupados con ocupación conocida entre los tres grandes grupos del INE (fracciones)."""
    t = df[[g for g, _, _ in GRUPOS]].sum()
    return t / t.sum()


OCUP_ESP = reparto_ocup(OCUP)


def disimilitud(a, b):
    """Índice de disimilitud: parte de los ocupados que tendría que cambiar de grupo para igualar los dos repartos."""
    return float((a - b).abs().sum() / 2)


_d = {c: disimilitud(reparto_ocup(OCUP.loc[[c]]), OCUP_ESP) for c in CIUDADES if c in OCUP.index and pd.notna(OCUP.loc[c, 'ocup_alta'])}
RANKING_OCUP = {c: i + 1 for i, c in enumerate(sorted(_d, key=_d.get))}   # 1 = mezcla de ocupaciones más parecida a la de España


def bloque_ocupacion(nombre, cod, p, nprov, ranking):
    if cod not in OCUP.index or pd.isna(OCUP.loc[cod, 'ocup_alta']):
        return ''
    r = reparto_ocup(OCUP.loc[[cod]])
    rp = reparto_ocup(OCUP[OCUP.index.str[:2] == p])
    d = disimilitud(r, OCUP_ESP)
    puesto, total = ranking[cod], len(ranking)
    lejos = max(GRUPOS, key=lambda g: abs(r[g[0]] - OCUP_ESP[g[0]]))
    dif = (r[lejos[0]] - OCUP_ESP[lejos[0]]) * 100
    if puesto <= total // 10:
        frase = f'está entre el 10 % de los {num(total)} municipios con página propia cuya mezcla se parece más a la de España (puesto {num(puesto)})'
    elif puesto > total - total // 10:
        frase = f'está entre el 10 % de los {num(total)} municipios con página propia cuya mezcla se aleja más de la de España (puesto {num(puesto)})'
    else:
        frase = f'ocupa el puesto {num(puesto)} de {num(total)} municipios con página propia, ordenados de más a menos parecidos a España'
    filas = [[f'{n} <span class="leyenda">({ej})</span>', pct(r[g]), pct(rp[g]), pct(OCUP_ESP[g])] for g, n, ej in GRUPOS]
    return ('<h2 id="ocupacion">En qué trabajan sus vecinos, frente a España</h2>'
            + p_('Dato', f'De los {num(OCUP.loc[cod, "ocupados"])} vecinos de {escape(nombre)} con empleo, el {pct(r["ocup_alta"])} tiene una ocupación de alta cualificación, '
                 f'el {pct(r["ocup_media"])} una de cualificación media y el {pct(r["ocup_elemental"])} una ocupación elemental. '
                 f'En el conjunto de España son el {pct(OCUP_ESP["ocup_alta"])}, el {pct(OCUP_ESP["ocup_media"])} y el {pct(OCUP_ESP["ocup_elemental"])}.')
            + p_('Dato', f'Para tener el mismo reparto que España, el {pct(d)} de sus ocupados tendría que cambiar de grupo; {escape(nombre)} {frase}. '
                 f'La mayor diferencia está en las ocupaciones {"de " if lejos[0] != "ocup_elemental" else ""}{lejos[1].lower()}: '
                 f'{f"{abs(dif):.1f}".replace(".", ",")} puntos {"más" if dif > 0 else "menos"} que en España.')
            + tabla(f'Ocupados residentes en {escape(nombre)}, la provincia de {escape(nprov)} y España por grupo de ocupación (Censo anual del INE, 2023)',
                    ['Grupo de ocupación', escape(nombre), f'Provincia de {escape(nprov)}', 'España'], filas)
            + f'<p class="leyenda">Fuente: INE, Censo anual de población 2023, <a href="{OCUP_INE}">ocupados por grupo de ocupación</a>, por lugar de residencia '
              '(no de trabajo). Porcentajes sobre los ocupados cuya ocupación consta. Los grupos agregan la Clasificación Nacional de Ocupaciones: 1 a 3 (alta), 4 a 8 (media) y 9 (elemental).</p>')


def bloque_secciones(nombre, sec):
    s = sec[sec.censo >= 200].copy()
    if len(s) < 6:
        return ''
    s['part'] = s.votantes / s.censo
    gana = s.gana.dropna().value_counts()   # el de secciones.csv: lista a lista y con los empates (mapa_empates.py)
    alto, bajo = s.nlargest(3, 'part'), s.nsmallest(3, 'part')
    lista = lambda g: ', '.join(f'{distrito_seccion(x.tract_code)} ({pct(x.part)})' for x in g.itertuples())
    _, nombres = nombres_29n({}, tuple(sorted(s.prov.dropna().unique())))
    reparto = '; '.join(f'{nombres.get(c, T.NOMBRE[c]).split(" /")[0] if c != "EMPATE" else "empate a votos"}, en {num(n)}' for c, n in gana.items())
    return ('<h2>Barrio a barrio</h2>'
            + p_('Dato', f'En las generales del 29N de 2026, partido más votado en cada una de las {num(len(s))} secciones censales de {escape(nombre)}: {reparto}.')
            + p_('Dato', f'La participación fue más alta en {lista(alto)} y más baja en {lista(bajo)}. '
                 f'Entre la sección que más votó y la que menos hay {(alto.part.iloc[0] - bajo.part.iloc[0]) * 100:.0f} puntos.')
            + f'<p class="leyenda">Las secciones se identifican por su distrito y número del INE; en el <a href="{RAIZ_REL}?m={s.mun_code.iloc[0]}">mapa</a> se ven sobre las calles. Para ver la tuya, busca tu dirección en los <a href="{RAIZ_REL}elecciones/que-voto-tu-calle/">resultados calle a calle</a>.</p>')


def bloque_municipales(nombre, m, rg):
    y = 'M2023'
    if m[f'{y}_part'].isna().all():
        return ''
    rm = T.resultado(m, y)
    gm = max(rm['pct'], key=lambda c: rm['pct'][c] or 0)
    quien = ('las listas locales y otros partidos' if gm == 'OTROS' else
             ('el ' if gm in ('PP', 'PSOE', 'PNV', 'BNG') else '') + T.NOMBRE[gm].split(' /')[0])
    dif = (rg['part'] - rm['part']) * 100
    puntos = f'{abs(dif):.1f}'.replace('.', ',')
    return ('<h2>Municipales frente a generales</h2>'
            + p_('Dato', f'En las municipales del 28 de mayo de 2023 votó el {pct(rm["part"])} del censo de {escape(nombre)}, y en las generales de dos meses después, el {pct(rg["part"])}: '
                 f'{puntos} puntos {"más" if dif > 0 else "menos"} para elegir al Gobierno que para elegir el ayuntamiento. '
                 f'En las municipales, el voto más alto fue para {quien} ({pct(rm["pct"][gm])}).')
            + '<p class="leyenda">En las municipales también votan los residentes de la Unión Europea, así que el censo no es idéntico. Las listas locales cuentan en «Otros».</p>')


# ---------- índice y páginas temáticas ----------
def tema_como_se_vota():
    """Guía «Cómo se vota»: las reglas que convierten votos en escaños, con las dos piezas de Actualidad."""
    ruta = 'elecciones/como-se-vota/'
    titulo = 'Cómo se vota: el precio de un escaño y los votos que no eligen a nadie'
    desc = ('Cuántos votos cuesta un escaño en cada provincia en las generales de 2023 y 2019, con el simulador de reparto, '
            'y cuántos votos se pierden en la barrera del 3 % y en el reparto por provincia. Datos de Interior.')
    h = [cabeza(titulo, desc, ruta, ld_pagina(titulo, desc, ruta, ESPANA), 2, 'Cómo se vota')]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Tema · Sistema electoral</p><h1 data-miga="Cómo se vota">Cómo se vota: el precio de un escaño</h1>')
    h.append('<p class="subtitulo">Por qué el mismo número de votos da más o menos diputados según la provincia, y qué pasa con los votos que no eligen a nadie</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACTUALIZADO}">{fecha(ACTUALIZADO)}</time></p>')
    h.append('<p class="resumen">Las elecciones al Congreso no reparten escaños por voto directo: se reparten por provincia, y cada provincia tiene un número fijo de diputados. '
             'Esta guía reúne las dos piezas que explican cómo ese reparto convierte votos en escaños.</p>')
    h.append('<h2>Las piezas</h2><ul>'
             f'<li><a href="{raiz}actualidad/precio-del-escano-29n/">El precio de un escaño por provincia</a>: cuántos votos cuesta un diputado en cada provincia, con el simulador de reparto (provincia, comunidad o España entera, con o sin barrera del 3 %).</li>'
             f'<li><a href="{raiz}actualidad/votos-sin-escano-29n/">Los votos que no eligen a nadie</a>: los votos perdidos en la barrera y en el reparto por provincia, y en qué provincias se decide el último escaño.</li>'
             '</ul>')
    h.append(bloque_metodo())
    h.append(PIE)
    return ruta, ''.join(h)


LOREG = 'https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672'
JEC_EXCUSAS = 'https://www.boe.es/buscar/act.php?id=BOE-A-2011-7705'   # Instrucción 6/2011 de la JEC, texto consolidado
INE_PLAZOS = 'https://www.ine.es/oficina_censo/'
INE_SEDE = 'https://sede.ine.gob.es/'
CORREOS_29N = 'https://www.correos.com/sala-prensa/ya-se-puede-solicitar-el-voto-por-correo-para-las-elecciones-generales-del-29-de-noviembre/'
PUBLICO_MESA = 'https://www.publico.es/sociedad/tengo-votar-elecciones-generales-29n-consultar-colegio-mesa-electoral.html'
LEGALITAS_29N = 'https://www.legalitas.com/actualidad/elecciones-2026'
CLM24_MESAS = 'https://www.clm24.es/actualidad/mesas-electorales-29n-sorteos-sabado-31-octubre/20261030134318484921.html'
UH_MESA = 'https://www.ultimahora.es/noticias/elecciones-29n/2026/10/25/2732623/mesa-electoral-para-29n-cuando-sabras-tocado-cuando-recibiras-notificacion.html'
# mesas de cada municipio en las generales de 2023 (resultados por mesa de Interior, vía pollspaindata; sin las mesas CERA)
MESAS = pd.read_csv(ROOT / 'data' / 'censo' / 'mesas_congreso_2023.csv', dtype={'mun_code': str}).set_index('mun_code')
TEL_CENSO = '900 343 232'


# ---------- preguntas del 29N con el resultado (Nacho, 30-11: «¿Quién ha ganado? Porcentajes, etc.») ----------
# Sustituyen a las de dónde votar, mesa y voto por correo. Datos: el escrutinio provisional del Worker guardado al terminar
# (actualidad/src/resumenes/datos/worker_29n_final.json), con las mismas familias y la misma base de 2023 (resultados por
# mesa) que los reportajes del 30-11 (resultados_29n.py). Sin voto exterior (CERA); porcentajes sobre voto válido.
_R29 = None


def r29():
    global _R29
    if _R29 is None:
        sys.path.insert(0, str(ROOT / 'actualidad' / 'src' / 'resumenes'))
        import resultados_29n as R
        _R29 = R
    return _R29


def preguntas_29n(nombre, cod):
    R = r29()
    if cod not in R.M26.index or cod not in R.M23.index or not R.M26.at[cod, 'votantes'] or R.M26.at[cod, 'censo_esc'] < 0.99 * R.M26.at[cod, 'censo']:
        return []
    m, m23 = R.M26.loc[cod], R.M23.loc[cod]
    # Sevilla quedó con el 99,8 % escrutado en el provisional: se dice
    esc = '' if R.ESC_OK.get(cod, False) else f', con el {pct(m.censo_esc / m.censo)} del censo escrutado'
    cat = cod[:2] in ('08', '17', '25', '43')
    nm = lambda k: 'PSC' if (k == 'PSOE' and cat) else R.nom(k)
    val, val23 = m.validos, m23.validos
    ps = sorted([k for k in R.P26 if m[k] > 0], key=lambda k: -m[k])
    pc = lambda k: pct(m[k] / val)
    # 1. quién ganó
    g23 = R.ganadores(R.M26.loc[[cod]], R.M23.loc[[cod]])[1].iloc[0]
    if len(ps) > 1 and m[ps[0]] == m[ps[1]]:
        quien = f'Hubo empate: {escape(nm(ps[0]))} y {escape(nm(ps[1]))} sacaron {num(m[ps[0]])} votos cada uno ({pc(ps[0])} del voto válido). '
    else:
        sig = ps[1:3]
        quien = (f'{escape(nm(ps[0]))}, con el {pc(ps[0])} del voto válido ({num(m[ps[0]])} votos)'
                 + (', por delante de ' + ' y '.join(f'{escape(nm(k))} ({pc(k)})' for k in sig) if sig else '') + '. ')
    if g23 == 'EMPATE':
        quien += 'En 2023 hubo empate en cabeza.'
    else:
        quien += f'En 2023 también ganó {escape(nm(g23))}.' if g23 == ps[0] and not quien.startswith('Hubo') else f'En 2023 ganó {escape(nm(g23))}.'
    qs = [(f'¿Quién ganó las elecciones generales del 29N en {nombre}?',
           quien + f' Escrutinio provisional del Ministerio del Interior{esc}, sin el voto desde el extranjero; <a href="{RAIZ_REL}elecciones/resultados-elecciones-generales-2026/">resultados en toda España</a>.')]
    # 2. votos de cada candidatura
    grandes = [k for k in ps if m[k] / val >= 0.01]
    resto = sum(m[k] for k in ps if k not in grandes)
    lista = '; '.join(f'{escape(nm(k))}, {num(m[k])} ({pc(k)})' for k in grandes)
    if resto:
        lista += f'; otras candidaturas, {num(resto)} ({pct(resto / val)})'
    lista += f'; en blanco, {num(m.blancos)} ({pct(m.blancos / val)}). Nulos: {num(m.nulos)}.'
    qs.append((f'¿Cuántos votos sacó cada partido en {nombre} el 29N?', f'Votos y porcentaje sobre el voto válido: {lista}'))
    # 3. participación (censo de residentes, como en 2023)
    part, part23, esp = m.votantes / m.censo_esc, m23.votantes / m23.censo, R.T26.votantes / R.T26.censo   # municipio: sobre el censo de las mesas escrutadas (Sevilla, 99,8 %); España, 79,5 % como en las piezas
    dif = lambda a, b: (float(f'{a * 100:.1f}') - float(f'{b * 100:.1f}')) / 100   # la resta de los dos porcentajes tal como se ven   # con los porcentajes ya redondeados, para que la resta cuadre a la vista
    d = dif(part, part23)
    cmp23 = (f'{puntos(d)} puntos {"más" if d > 0 else "menos"} que en las generales de 2023 ({pct(part23)})' if d
             else f'lo mismo que en las generales de 2023 ({pct(part23)})')
    cmpes = 'más' if part > esp + 0.0005 else ('menos' if part < esp - 0.0005 else 'lo mismo')
    qs.append((f'¿Cuánta gente votó en {nombre} el 29N?',
               f'Votó el {pct(part)} del censo de residentes: {num(m.votantes)} de {num(m.censo_esc)} electores' + (' de las mesas escrutadas' if esc else '') + f'. Es {cmp23}, y {cmpes} que en el conjunto de España ({pct(esp)}).'))
    # 4. cambio frente a 2023, solo en los partidos que se pueden comparar
    cam = []
    for k in ps[:6]:
        k23 = R.COMP23.get(k)
        if not k23 or k23 not in m23.index or not m23[k23]:
            continue
        dd = dif(m[k] / val, m23[k23] / val23)
        et = 'Frente Amplio (frente a Sumar en 2023, que iba con Podemos)' if k == 'FA' else escape(nm(k))
        cam.append(f'{et}, {pc(k)}: ' + (f'{"sube" if dd > 0 else "baja"} {puntos(dd)} puntos ({pct(m23[k23] / val23)} en 2023)' if dd
                                          else f'igual que en 2023 ({pct(m23[k23] / val23)})'))
    if len(cam) >= 2:
        qs.append((f'¿Qué partidos subieron y bajaron en {nombre} respecto a 2023?', '; '.join(cam) + '.'))
    return qs


def bloque_mesas(nombre, cod):
    """Bloque «Mesas electorales» de la ficha de un municipio y sus preguntas frecuentes (mesa, dónde voto, censo)."""
    raiz = RAIZ_REL
    qs = [(f'¿Cómo sé si me ha tocado mesa electoral en {nombre}?',
           f'El ayuntamiento sortea a los miembros de las mesas entre el 31 de octubre y el 4 de noviembre, y la designación se notifica a cada persona en los tres días siguientes '
           f'(<a href="{LOREG}">artículos 26 y 27 de la LOREG</a>). Quien recibe la notificación tiene siete días para alegar una causa justificada ante la Junta Electoral de Zona. '
           f'Todo el proceso, en <a href="{raiz}elecciones/mesa-electoral-29n/">la mesa electoral del 29N</a>.'),
          (f'¿Dónde voto en {nombre} el 29N?',
           f'En el colegio y la mesa que indica la tarjeta censal, que la Oficina del Censo Electoral envía del 2 al 10 de noviembre (<a href="{INE_PLAZOS}">INE</a>). '
           f'También se puede consultar en la <a href="{INE_SEDE}">sede electrónica del INE</a> o en el teléfono gratuito {TEL_CENSO}.'),
          (f'¿Cómo consulto el censo electoral de {nombre}?',
           f'El censo de las generales se pudo consultar y reclamar en los ayuntamientos del 12 al 19 de octubre (<a href="{INE_PLAZOS}">INE</a>). '
           f'Ahora, en la <a href="{INE_SEDE}">sede electrónica del INE</a> se comprueba con Cl@ve en qué mesa y colegio estás inscrito. '
           f'Las cifras de todos los municipios, en <a href="{raiz}elecciones/censo-electoral-2026/">el censo electoral de 2026</a>.')]
    if cod not in MESAS.index:
        return '', qs
    m = MESAS.loc[cod]
    mesas = int(m.mesas)
    txt = (f'En las generales de 2023, {escape(nombre)} votó en {num(mesas)} {"mesa electoral" if mesas == 1 else "mesas electorales"}'
           + (f', repartidas en sus {num(int(m.secciones))} secciones censales' if m.secciones > 1 else '') + '. '
           f'Cada mesa la forman un presidente y dos vocales, y para cada uno se sortean dos suplentes: {"nueve personas" if mesas == 1 else f"{num(9 * mesas)} vecinos designados en total"}. '
           'El número de mesas del 29N puede variar ligeramente con los cambios del censo.')
    txt2 = (f'El sorteo se hace entre el 31 de octubre y el 4 de noviembre, entre los electores de cada mesa que saben leer y escribir y tienen menos de 70 años; '
            f'el presidente, el título de Bachiller o de FP de segundo grado o, en su defecto, el de Graduado Escolar o equivalente (artículo 26.2). La designación se notifica en tres días, y hay siete para alegar una causa justificada '
            f'ante la Junta Electoral de Zona; los mayores de 65 pueden renunciar en ese plazo (<a href="{LOREG}">artículos 26 y 27 de la LOREG</a>). '
            f'Presidentes y vocales cobran una dieta de 75 euros (<a href="{CLM24_MESAS}">CLM24</a>).')
    html_ = ('<h2 id="mesas">Mesas electorales para el 29N</h2>' + p_('Dato', txt) + p_('Dato', txt2)
             + f'<p class="leyenda">Fuente: Ministerio del Interior, resultados por mesa de las generales de 2023 (sin las mesas de residentes en el extranjero); LOREG.</p>'
             + f'<p><a href="{raiz}elecciones/mesa-electoral-29n/">Qué hacer si te toca mesa el 29N</a> · <a href="{raiz}elecciones/votar-29n/">Dónde y cómo votar</a> · '
               f'<a href="{raiz}elecciones/voto-por-correo-29n/">Voto por correo</a></p>')
    return html_, qs


DONDE_CSS = ('.dondevotar{border:1px solid var(--rule);border-left:4px solid var(--fg);border-radius:6px;padding:.4rem 1rem .6rem;margin:1.4rem 0}'
             '.dondevotar h2{margin-top:.6rem}.dondevotar ul{padding-left:1.1rem;margin:.4rem 0}.dondevotar li{margin:.35rem 0}')


ENCUESTA_CSS = ('.encprov{display:block;border:1px solid var(--rule);border-left:4px solid var(--fg);border-radius:6px;padding:.55rem 1rem;margin:1.2rem 0;'
                'color:inherit;text-decoration:none}.encprov:hover b{text-decoration:underline}.encprov small{display:block;font-size:.8em;letter-spacing:.06em;'
                'text-transform:uppercase;opacity:.75}.encprov b{display:block;font-size:1.05em;line-height:1.3;margin:.15rem 0}')


def bloque_encuesta_prov(p, nombre):
    """Tarjeta arriba de la ficha (municipio o barrio) que lleva a la encuesta del 29N de su provincia. Sin cifras de la encuesta,
    para que no se quede atrás cuando se actualiza la media: solo los escaños que reparte la circunscripción."""
    n_prov, esc = escape(PROV_NOMBRE[p]), ESCANOS_2026[p]
    reparto = 'quién se lleva su único diputado' if esc == 1 else f'cómo se reparten sus {esc} diputados'
    return (f'<style>{ENCUESTA_CSS}</style><a class="encprov" href="{RAIZ_REL}encuestas/{PROV_SLUG[p]}/">'
            f'<small>Encuesta del 29N · {n_prov}</small>'
            f'<b>¿Quién ganaría en {n_prov}? Mira {reparto} según la media de encuestas →</b>'
            f'<span>{escape(nombre)} vota en la circunscripción de {n_prov}. La media se actualiza con cada encuesta nueva.</span></a>')


def bloque_donde_votar(nombre, cod, cifras_barrio=None):
    """Recuadro «Dónde votar en <municipio> el 29N», arriba de la ficha: cómo saber tu colegio y tu mesa, horario, documento,
    voto por correo y las cifras del municipio (electores residentes del censo de consulta y mesas de 2023). Solo plazos oficiales."""
    raiz = RAIZ_REL
    n = escape(nombre)
    c = None if cifras_barrio else censo_29n(cod)
    cifras = [cifras_barrio] if cifras_barrio else []
    if c:
        cifras.append(f'{num(c[0])} electores que viven en el municipio, según el censo de consulta del INE')
    if cod in MESAS.index and not cifras_barrio:
        m = MESAS.loc[cod]
        mesas, secs = int(m.mesas), int(m.secciones)
        cifras.append(f'{num(mesas)} {"mesa" if mesas == 1 else "mesas"} en las generales de 2023'
                      + (f', repartidas en {num(secs)} secciones censales' if secs > 1 else ''))
    li = [f'<li><b>Tu colegio y tu mesa</b> vienen en la tarjeta censal, que la Oficina del Censo Electoral envía del 2 al 10 de noviembre. '
          f'Sin esperarla, se consultan en la <a href="{INE_SEDE}">sede electrónica del INE</a> (con la provincia, el municipio y la primera letra del primer apellido, o con Cl@ve) '
          f'o en el teléfono gratuito {TEL_CENSO}. Con tu sección, mira <a href="{raiz}{TARJETA_RUTA}">cómo votó en 2023</a>.</li>',
          '<li><b>Horario</b>: el domingo 29 de noviembre, de 9.00 a 20.00.</li>',
          '<li><b>Qué llevar</b>: el DNI, el pasaporte o el permiso de conducir, con fotografía y en original. La tarjeta censal no es obligatoria.</li>',
          '<li><b>Si no puedes ir</b>: el voto por correo se pide en Correos hasta el 19 de noviembre y se envía hasta el 25'
          + (f'; {frase_correo_prov(cod)} (<a href="{raiz}actualidad/voto-correo-29n/">provincia a provincia</a>)' if frase_correo_prov(cod) else '') + '.</li>']
    if cifras:
        li.append(f'<li><b>En {n}</b>: ' + '; '.join(cifras) + '.</li>')
    return (f'<style>{DONDE_CSS}</style><section class="dondevotar" aria-labelledby="donde-votar"><h2 id="donde-votar">Dónde votar en {n} el 29N</h2>'
            + '<ul>' + ''.join(li) + '</ul>'
            + f'<p class="leyenda">Fuentes: <a href="{INE_PLAZOS}">INE, plazos de interés para los electores</a>; <a href="{LOREG}">LOREG</a>, artículos 84 y 85; '
              'censo de consulta del INE de 2026 y resultados por mesa de Interior de 2023.</p>'
            + f'<p><a href="{raiz}elecciones/votar-29n/">Guía completa para votar el 29N</a> · <a href="{raiz}elecciones/mesa-electoral-29n/">Si te ha tocado mesa</a> · '
              f'<a href="{raiz}elecciones/voto-por-correo-29n/">Voto por correo</a></p></section>')


def _correo_provincias():
    """Solicitudes de voto por correo por cada 100 electores residentes en 2023, por provincia (código INE). Salen de los datos
    de la pieza «voto-correo-29n» (INE, Oficina del Censo Electoral, tabla 59758), la misma fuente que ya verificó esa pieza."""
    s = (ROOT / 'actualidad' / 'src' / 'voto-correo-29n.html').read_text(encoding='utf-8')
    filas, _ = json.JSONDecoder().raw_decode(s[s.index('PROV=') + 5:])
    k = lambda x: unicodedata.normalize('NFD', x.lower()).encode('ascii', 'ignore').decode()
    nombres = {}
    for c, n in PROV_NOMBRE.items():
        for parte in [n] + n.split('/'):
            nombres[k(parte)] = c
    return {nombres[k(f[0])]: f[1] for f in filas}


CORREO_PROV = _correo_provincias()
assert len(CORREO_PROV) == 52, len(CORREO_PROV)


def frase_correo_prov(cod):
    """«En 2023 lo pidieron 12,9 de cada 100 electores de la provincia de Madrid», o '' si no hay dato."""
    p = cod[:2]
    if p not in CORREO_PROV:
        return ''
    v = CORREO_PROV[p]
    lugar = PROV_NOMBRE[p] if p in ('51', '52') else f'la provincia de {PROV_NOMBRE[p]}'
    if p in ('07', '28', '31', '33', '39', '26', '30'):   # comunidades uniprovinciales y Baleares: sin «la provincia de»
        lugar = {'07': 'las Illes Balears', '28': 'la Comunidad de Madrid', '31': 'Navarra', '33': 'Asturias', '39': 'Cantabria', '26': 'La Rioja', '30': 'la Región de Murcia'}[p]
    return f'en 2023 lo pidieron {f"{v:.1f}".replace(".", ",")} de cada 100 electores de {lugar}'


def preguntas_correo_lugar(nombre, cod):
    """Pregunta frecuente «¿Cómo se vota por correo en <lugar>?», con los plazos del INE y el dato de 2023 de su provincia."""
    raiz = RAIZ_REL
    f = frase_correo_prov(cod)
    return [(f'¿Cómo se vota por correo en {nombre} el 29N?',
             f'Se pide en cualquier oficina de Correos o en su web hasta el 19 de noviembre; la documentación llega del 9 al 22 y el voto se envía hasta el 25 (<a href="{INE_PLAZOS}">INE</a>). '
             + (f'{f[0].upper() + f[1:]}, según la Oficina del Censo Electoral (<a href="{raiz}actualidad/voto-correo-29n/">el voto por correo, provincia a provincia</a>). ' if f else '')
             + f'Todos los pasos, en <a href="{raiz}elecciones/voto-por-correo-29n/">el voto por correo del 29N</a>.')]


def preguntas_mesa_lugar(nombre):
    """Preguntas frecuentes de la mesa con el nombre del municipio o del barrio («¿Cuánto se cobra por la mesa en Chamberí?»):
    mismas respuestas y fuentes que la página de la mesa electoral."""
    raiz = RAIZ_REL
    return [(f'¿Cuánto se cobra por estar en una mesa electoral en {nombre}?',
             f'Lo mismo que en toda España: 75 euros para el presidente y los vocales, cinco más que en 2023, según la Orden INT/650/2026 (<a href="{CLM24_MESAS}">CLM24</a>, <a href="{UH_MESA}">Última Hora</a>). '
             f'Además, permiso retribuido de jornada completa el domingo si para ti es día laborable y, en todo caso, cinco horas menos de trabajo el lunes (<a href="{LOREG}">artículo 28 de la LOREG</a>).'),
            (f'¿Qué excusas valen para no ir a la mesa en {nombre}?',
             'Las mismas en todas partes. Siempre se aceptan, si se acreditan, tener entre 65 y 70 años, una discapacidad declarada, estar de baja médica, estar embarazada de seis meses o más o de permiso por nacimiento, '
             'cuidar de un lactante, de menores de 12 años o de un familiar dependiente, o haber estado en una mesa al menos tres veces en los últimos diez años. '
             f'Otras las valora la Junta Electoral de Zona caso a caso (<a href="{JEC_EXCUSAS}">Instrucción 6/2011 de la Junta Electoral Central</a>). '
             f'Hay siete días desde la notificación para alegarlas; todo, en <a href="{raiz}elecciones/mesa-electoral-29n/#excusas">la mesa electoral del 29N</a>.')]


def bloque_te_toca_mesa(nombre, cod=None, cifras_barrio=None):
    """Recuadro «¿Te ha tocado mesa en <lugar>?», para quien acaba de recibir la notificación: plazos para alegar, renuncia de los mayores
    de 65, requisitos, hora, dieta, permisos y sanción, con la LOREG y las fuentes que ya cita la página de la mesa electoral."""
    raiz = RAIZ_REL
    n = escape(nombre)
    li = ['<li><b>La notificación</b> llega en los tres días siguientes al sorteo, que los ayuntamientos hicieron entre el 31 de octubre y el 4 de noviembre. '
          f'Desde que la recibes tienes <b>siete días</b> para alegar una causa justificada ante la Junta Electoral de Zona, y los mayores de 65 pueden renunciar en ese plazo (<a href="{LOREG}">artículos 26 y 27 de la LOREG</a>).</li>',
          '<li><b>Excusas que se aceptan siempre</b>, si se acreditan: tener entre 65 y 70 años, una discapacidad declarada, estar de baja médica, estar embarazada de seis meses o más o de permiso por nacimiento, '
          f'cuidar de un lactante, de menores de 12 años o de un familiar dependiente, o haber estado en una mesa al menos tres veces en diez años, si la mesa queda cubierta. Otras las valora la Junta caso a caso (<a href="{JEC_EXCUSAS}">Instrucción 6/2011 de la JEC</a>).</li>',
          f'<li><b>Quién puede tocar</b>: cualquier elector de la mesa que sepa leer y escribir y tenga menos de 70 años. El presidente debe tener el título de Bachiller o de FP de segundo grado o, en su defecto, el de Graduado Escolar o equivalente (<a href="{LOREG}">artículo 26.2</a>).</li>',
          f'<li><b>El domingo</b>: a las 8.00 en el colegio, una hora antes de abrir, para constituir la mesa; se vota de 9.00 a 20.00 y después se cuenta (<a href="{LOREG}">artículos 80 y 84</a>).</li>',
          f'<li><b>Dieta y permisos</b>: 75 euros para presidentes y vocales (<a href="{CLM24_MESAS}">CLM24</a>), permiso retribuido de jornada completa el domingo si para ti es día laborable y, en todo caso, cinco horas menos de trabajo el lunes (<a href="{LOREG}">artículo 28 de la LOREG</a>).</li>',
          f'<li><b>Si no vas</b>: es obligatorio salvo excusa aceptada; no presentarse puede castigarse con prisión de tres meses a un año o multa (<a href="{LOREG}">artículo 143</a>).</li>']
    dato = ''
    if cifras_barrio:
        dato = f'<li><b>En {n}</b>: {cifras_barrio}.</li>'
    elif cod is not None and cod in MESAS.index:
        mesas = int(MESAS.loc[cod].mesas)
        dato = (f'<li><b>En {n}</b>: {num(mesas)} {"mesa" if mesas == 1 else "mesas"} en las generales de 2023, '
                f'{"nueve personas designadas" if mesas == 1 else f"{num(9 * mesas)} vecinos designados"} entre titulares y suplentes con esas mesas; el 29N pueden variar algo con el censo '
                f'(<a href="#mesas">detalle</a>).</li>')
    return (f'<style>{DONDE_CSS}</style><section class="dondevotar" aria-labelledby="te-toca-mesa"><h2 id="te-toca-mesa">¿Te ha tocado mesa en {n}?</h2>'
            + '<ul>' + ''.join(li) + dato + '</ul>'
            + f'<p><a href="{raiz}elecciones/mesa-electoral-29n/">Todo sobre la mesa electoral del 29N</a>: excusas aceptadas, qué se hace en la mesa y cómo se cobra.</p></section>')


def tema_votar():
    """Guía práctica «Cómo votar el 29N»: colegio, documentos, voto por correo y permisos, con fuentes oficiales."""
    ruta = 'elecciones/votar-29n/'
    titulo = 'Dónde y cómo votar el 29N: colegio electoral, voto por correo y plazos'
    desc = ('Guía práctica para votar en las elecciones generales del 29 de noviembre de 2026: cómo saber tu colegio y tu mesa, qué documento llevar, '
            'hasta cuándo pedir y enviar el voto por correo y qué permisos tienes si trabajas. Con los plazos oficiales del INE.')
    qs = [('¿Dónde me toca votar el 29N?',
           f'En el colegio y la mesa que indica la tarjeta censal, que la Oficina del Censo Electoral envía del 2 al 10 de noviembre. '
           f'También se puede consultar en la <a href="{INE_SEDE}">sede electrónica del INE</a> o en el teléfono gratuito 900 343 232.'),
          ('¿A qué hora abren los colegios electorales?',
           f'La votación empieza a las 9.00 y sigue sin interrupción hasta las 20.00 (<a href="{LOREG}">artículo 84 de la LOREG</a>).'),
          ('¿Qué documento hay que llevar para votar?',
           f'El DNI, el pasaporte o el permiso de conducir, con fotografía y en original (<a href="{LOREG}">artículo 85 de la LOREG</a>). No sirven fotocopias.'),
          ('¿Hasta cuándo se puede pedir el voto por correo?',
           f'Hasta el 19 de noviembre, en cualquier oficina de Correos o en su web con certificado digital o DNI electrónico. Hay que mandarlo antes del 25 de noviembre (<a href="{INE_PLAZOS}">INE</a>).'),
          ('¿Tengo derecho a horas libres para votar si trabajo el domingo?',
           f'Sí: hasta cuatro horas retribuidas, según cuánto coincida tu jornada con el horario de votación (<a href="{LEGALITAS_29N}">Legálitas</a>).')]
    faq_html, faq_ld = faq(qs)
    ld = ld_pagina(titulo, desc, ruta, ESPANA)
    h = [cabeza(titulo, desc, ruta, [ld, faq_ld], 2, 'Cómo votar el 29N')]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Guía práctica · 29 de noviembre de 2026</p><h1 data-miga="Cómo votar el 29N">Dónde y cómo votar el 29N</h1>')
    h.append('<p class="subtitulo">Tu colegio y tu mesa, qué llevar, el voto por correo paso a paso y los permisos si trabajas o te toca mesa</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    h.append(aviso_29n(raiz))
    h.append(f'<p class="resumen">{tipo("Dato")}Las generales se votan el domingo 29 de noviembre de 2026, de 9.00 a 20.00, en el colegio que asigna la Oficina del Censo Electoral. '
             'Quien no pueda ir ese día puede pedir el voto por correo hasta el 19 de noviembre y enviarlo hasta el 25.</p>')

    h.append('<h2 id="colegio">Dónde me toca votar</h2>'
             + p_('Dato', 'La Oficina del Censo Electoral manda a cada elector, del 2 al 10 de noviembre, la tarjeta censal con su colegio, su mesa y la dirección. '
                  f'Si cambian, lo comunica del 10 al 23 de noviembre (<a href="{INE_PLAZOS}">calendario del INE</a>).')
             + p_('Dato', f'No hace falta esperar a la carta: en la <a href="{INE_SEDE}">sede electrónica del INE</a> se consulta con la provincia, el municipio y la primera letra del primer apellido, '
                  'o con Cl@ve, que muestra directamente tus datos censales. Para dudas, la Oficina del Censo tiene el teléfono gratuito 900 343 232. '
                  f'Y el mismo domingo cada colegio tiene un callejero con la mesa que corresponde a cada calle (<a href="{PUBLICO_MESA}">Público</a>).')
             + f'<p>Con la sección de tu tarjeta, mira <a href="../tarjeta-censal-29n/">cómo votó tu sección el 29N</a>.</p>'
             + f'<p>Si quieres ver cuántos electores hay en tu municipio y cómo votó tu barrio el 29N, búscalo en el <a href="{raiz}municipio/">índice de municipios</a> o en el <a href="{raiz}">mapa</a>.</p>')

    h.append('<h2 id="candidatos">Quién va en cada papeleta</h2>'
             + p_('Dato', f'Antes de ir puedes ver a los candidatos de cada partido: las <a href="{raiz}listas-electorales-29n/">listas electorales del 29N</a> al Congreso y al Senado '
                  'de las 52 circunscripciones, tal como las publica el BOE, con un buscador por nombre y una página por provincia.'))
    h.append('<h2 id="documentos">Qué llevar</h2>'
             + p_('Dato', f'El DNI, el pasaporte o el permiso de conducir, con tu fotografía y en original (<a href="{LOREG}">artículo 85 de la LOREG</a>). '
                  'La tarjeta censal no es obligatoria: sirve para saber tu mesa, no para votar.')
             + f'<p>Las dos papeletas y lo que pasa en la mesa, paso a paso: <a href="{raiz}actualidad/como-votar-elecciones-generales-29n/">cómo votar en las elecciones generales del 29N</a>.</p>')

    filas = [['Residentes en España', 'del 6 de octubre al 19 de noviembre', 'del 9 al 22 de noviembre', 'del 9 al 25 de noviembre'],
             ['Residentes temporalmente en el extranjero', 'del 6 al 31 de octubre', 'del 3 al 17 de noviembre', 'del 3 al 25 de noviembre'],
             ['Residentes en el extranjero (CERA)', 'no hace falta, la documentación llega sin pedirla', 'del 24 de octubre al 14 de noviembre', 'por correo al consulado del 4 al 24 de noviembre, o en la urna del consulado del 21 al 26']]
    h.append('<h2 id="correo">Voto por correo</h2>'
             + p_('Dato', 'Se pide en cualquier oficina de Correos, con el DNI, el pasaporte o el permiso de conducir originales, o en la web de Correos con certificado digital o DNI electrónico. '
                  'Tiene que pedirlo cada elector en persona; solo en caso de enfermedad o discapacidad, acreditada con certificado médico oficial, puede hacerlo otra persona con un poder notarial o consular. '
                  f'La documentación llega a la dirección que indiques en la solicitud (<a href="{CORREOS_29N}">Correos</a>).')
             + ''.join(f'<h3>{q}</h3><ul><li><b>Pedirlo</b>: {x}</li><li><b>Recibir la documentación</b>: {y}</li><li><b>Enviar el voto</b>: {z}</li></ul>'
                       for q, x, y, z in filas)
             + f'<p class="leyenda">Fuente: <a href="{INE_PLAZOS}">INE, Oficina del Censo Electoral, plazos de interés para los electores</a>. '
               'Para los residentes temporales y los CERA, la documentación sale antes o después según haya o no impugnación de candidaturas.</p>'
             + f'<p>Cuánto se ha usado el voto por correo y quién lo pide: <a href="{raiz}actualidad/voto-correo-29n/">siete de cada cien electores lo pidieron en 2023</a>. '
               'Paso a paso, en <a href="../voto-por-correo-29n/">el voto por correo para el 29N</a>.</p>')

    h.append('<h2 id="trabajo">Si trabajas el domingo o te toca mesa</h2>'
             + p_('Dato', 'Quien trabaje el 29 de noviembre tiene derecho a hasta cuatro horas libres y retribuidas para votar, según cuánto coincida su jornada con el horario de votación; '
                  'la empresa puede decidir en qué momento se toman.')
             + p_('Dato', 'Formar parte de una mesa electoral es obligatorio salvo que la Junta Electoral acepte una excusa justificada; no presentarse puede castigarse con prisión de tres meses a un año o multa '
                  f'(<a href="{LOREG}">artículo 143 de la LOREG</a>). Presidentes y vocales tienen permiso retribuido de jornada completa el domingo si para ellos es día laborable y, en todo caso, cinco horas menos de trabajo el lunes '
                  f'(<a href="{LOREG}">artículo 28 de la LOREG</a>).')
             + '<p>El sorteo, las excusas y la dieta, en <a href="../mesa-electoral-29n/">la mesa electoral del 29N</a>.</p>')

    h.append('<h2>Y por la noche</h2>'
             f'<p>Los colegios cierran a las 20.00 y, desde las 21.00, hora peninsular, cuando Interior empieza a publicar el escrutinio, el <a href="{raiz}">mapa de resultados</a> irá mostrando el recuento en directo, y la página de <a href="../resultados-elecciones-generales-2026/">resultados de las generales de 2026</a> el reparto de escaños. '
             f'El calendario de campaña y los diputados de cada provincia están en <a href="../elecciones-29n-2026/">la guía del 29N</a>; cómo se convierten los votos en escaños, en <a href="../como-se-vota/">Cómo se vota</a>.</p>')
    h.append(faq_html)
    h.append('<h2>Fuentes</h2><ul>'
             f'<li><a href="{INE_PLAZOS}">INE, Oficina del Censo Electoral: plazos de interés para los electores, generales del 29 de noviembre de 2026</a></li>'
             f'<li><a href="{LOREG}">Ley Orgánica 5/1985, del Régimen Electoral General (LOREG)</a>, artículos 84, 85 y 143</li>'
             f'<li><a href="{CORREOS_29N}">Correos: ya se puede solicitar el voto por correo para las elecciones generales del 29 de noviembre</a></li>'
             f'<li><a href="{PUBLICO_MESA}">Público: dónde tengo que votar en las elecciones generales del 29N</a> (14 de octubre de 2026)</li>'
             f'<li><a href="{LEGALITAS_29N}">Legálitas: guía legal para votar, trabajar y formar parte de una mesa electoral el 29N</a> (5 de octubre de 2026)</li>'
             f'<li><a href="{BOE_29N}">Real Decreto 806/2026</a>, de convocatoria</li></ul>'
             '<p class="leyenda">Esta guía resume la norma y los plazos oficiales; ante cualquier duda manda lo que digan el INE, la Junta Electoral Central y el BOE. Si ves un error, escríbeme y lo corrijo.</p>')
    h.append(PIE)
    return ruta, ''.join(h)


TARJETA_RUTA = 'elecciones/tarjeta-censal-29n/'


NOMBRE_FAM_29N = {'SUMAR': 'Frente Amplio', 'JUNTS': 'Junts', 'BILDU': 'EH Bildu', 'OTROS': 'Otros'}


def datos_tarjeta():
    """Datos ligeros del buscador de la tarjeta censal: por provincia, el resultado del 29N de cada sección de 2026 (las de la
    tarjeta, escrutinio provisional de Interior, generales-2026/data/directo/secciones) y de cada municipio; y la lista de municipios."""
    import json as _j
    from resultados_29n import familia
    base = ROOT / 'generales-2026' / 'data'
    meta = _j.loads((base / 'meta.json').read_text())
    fams = [f for f in meta['familias']]
    cods = {f['cod'] for f in fams}
    lig = _j.loads((base / 'municipios-ligero.json').read_text())
    nom_mun = dict(zip(lig['cod'], lig['nombre']))
    out = ROOT / TARJETA_RUTA / 'datos'
    out.mkdir(parents=True, exist_ok=True)
    colores = {f['cod']: f['color'] for f in fams}
    nombres = {f['cod']: NOMBRE_FAM_29N.get(f['cod'], f['nombre']) for f in fams}
    colores['OTROS'] = colores.get('OTROS', '#9a9a9a')
    munis, nsec = [], 0
    for prov in sorted(PROV_NOMBRE):
        f = base / 'directo' / 'secciones' / f'{prov}.json'
        if not f.exists():
            continue
        d = _j.loads(f.read_text())
        fam = [{'FA': 'SUMAR'}.get(familia(x), familia(x)) for x in d['siglas']]
        fam = [x if x in cods else 'OTROS' for x in fam]
        ks = [k for k in dict.fromkeys(fam) if k != 'OTROS'] + ['OTROS']
        cs = sorted(d['s'])
        secs = {'cod': cs, 'part': [], 'censo': []}
        secs.update({k: [] for k in ks})
        mun = {}
        for c in cs:
            a = d['s'][c]
            v = {k: 0 for k in ks}
            for fa, n in zip(fam, a[4:]):
                v[fa] += n
            val = sum(a[4:]) + a[2]   # voto válido: candidaturas más blancos
            secs['censo'].append(a[0])
            secs['part'].append(round(a[1] / a[0], 4) if a[0] else None)
            for k in ks:
                secs[k].append(round(v[k] / val, 4) if val else None)
            m = mun.setdefault(c[:5], {'censo': 0, 'votantes': 0, 'val': 0, **{k: 0 for k in ks}})
            m['censo'] += a[0]; m['votantes'] += a[1]; m['val'] += val
            for k in ks:
                m[k] += v[k]
        ks = [k for k in ks if any(secs[k])]
        secs = {k: v for k, v in secs.items() if k in ('cod', 'part', 'censo') or k in ks}
        mun = {c: [round(m['votantes'] / m['censo'], 4) if m['censo'] else None] + [round(m[k] / m['val'], 4) if m['val'] else None for k in ks] for c, m in mun.items()}
        _, nom = nombres_29n({}, (prov,))   # Comuns-Front Amplí, Compromís...; en Cataluña, PSC y Junts
        nom = {k: v for k, v in nom.items() if k in ks and v != nombres.get(k)}
        (out / f'{prov}.json').write_text(_j.dumps({'partidos': ks, 'sec': secs, 'mun': mun, **({'nombres': nom} if nom else {})}, ensure_ascii=False, separators=(',', ':')))
        nsec += len(cs)
        munis += [[c, nom_mun.get(c, c), PROV_NOMBRE[prov], CIUDADES.get(c, '')] for c in sorted(mun) if c in nom_mun]
    (out / 'municipios.json').write_text(_j.dumps({'municipios': munis, 'colores': colores, 'nombres': nombres}, ensure_ascii=False, separators=(',', ':')))
    return len(munis), nsec


TARJETA_JS = r"""
(function(){
const R=document.getElementById('tc'),inp=document.getElementById('tc-mun'),sel=document.getElementById('tc-sec'),out=document.getElementById('tc-res'),dl=document.getElementById('tc-lista');
const base=R.dataset.datos,raiz=R.dataset.raiz;let M=null,P={},mun=null;
const pc=v=>v==null?'—':(v*100).toFixed(1).replace('.',',')+' %';
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const lab=c=>'Distrito '+c.slice(5,7)+' · Sección '+c.slice(7,10);
async function lista(){if(M)return M;M=await (await fetch(base+'municipios.json')).json();
  dl.innerHTML=M.municipios.map(m=>'<option value="'+esc(m[1]+' ('+m[2]+')')+'">').join('');return M;}
async function prov(p){if(!P[p])P[p]=await (await fetch(base+p+'.json')).json();return P[p];}
inp.addEventListener('focus',lista,{once:true});
async function eligeMun(cod,sec){await lista();mun=M.municipios.find(m=>m[0]===cod);if(!mun)return;
  inp.value=mun[1]+' ('+mun[2]+')';const d=await prov(cod.slice(0,2));
  const cs=d.sec.cod.map((c,i)=>[c,i]).filter(x=>x[0].slice(0,5)===cod);
  sel.innerHTML='<option value="">Elige tu distrito y sección</option>'+cs.map(x=>'<option value="'+x[1]+'">'+lab(x[0])+'</option>').join('');
  sel.disabled=false;out.innerHTML='';
  const k=sec!=null?cs.find(x=>x[0]===sec):(cs.length===1?cs[0]:null);
  if(k){sel.value=k[1];muestra(+k[1]);}else if(sec){out.innerHTML='<p class="tc-aviso">No encuentro la sección '+esc(lab(sec).toLowerCase())+' en '+esc(mun[1])+'. Puede haber cambiado: busca tu calle en el <a href="'+raiz+'?q='+encodeURIComponent(mun[1])+'#mapa">mapa</a>.</p>';}}
inp.addEventListener('change',async()=>{await lista();const m=M.municipios.find(m=>(m[1]+' ('+m[2]+')')===inp.value)||M.municipios.find(m=>m[1].toLowerCase()===inp.value.trim().toLowerCase());
  if(m)eligeMun(m[0]);else{sel.disabled=true;sel.innerHTML='<option>Primero, tu municipio</option>';out.innerHTML='<p class="tc-aviso">Elige tu municipio de la lista.</p>';}});
sel.addEventListener('change',()=>{if(sel.value!=='')muestra(+sel.value);});
function muestra(i){const d=P[mun[0].slice(0,2)],c=d.sec.cod[i],mm=d.mun[mun[0]]||[];
  history.replaceState(null,'','#s='+c);
  const fs=d.partidos.map((k,j)=>[k,d.sec[k][i],mm[j+1]]).filter(x=>x[1]>=0.005||x[2]>=0.005).sort((a,b)=>b[1]-a[1]);
  const max=Math.max(...fs.map(x=>Math.max(x[1]||0,x[2]||0)),0.01);
  const nm=k=>(d.nombres&&d.nombres[k])||M.nombres[k]||k;const ot=fs.find(x=>x[0]==='OTROS'),pa=fs.filter(x=>x[0]!=='OTROS');const emp=pa.length>1&&pa[0][1]===pa[1][1];const g=pa.length&&pa[0][1]>0&&!emp&&!(ot&&ot[1]>=pa[0][1])?nm(pa[0][0]):null;
  let h='<h3>'+esc(lab(c))+' de '+esc(mun[1])+'</h3>';
  if(d.sec.censo[i]==null||d.sec.part[i]==null){out.innerHTML=h+'<p class="tc-aviso">Esta sección no tiene resultado propio del 29N.</p>';return;}
  h+='<p>En las generales del 29N votó el <b>'+pc(d.sec.part[i])+'</b> de sus '+d.sec.censo[i].toLocaleString('es-ES')+' electores (en todo '+esc(mun[1])+', el '+pc(mm[0])+')'+(g?', y el partido más votado fue <b>'+esc(g)+'</b>':(emp?', y <b>'+esc(nm(pa[0][0]))+'</b> y <b>'+esc(nm(pa[1][0]))+'</b> empataron como los más votados':''))+'.</p>';
  h+='<div class="tc-bar" role="list">'+fs.map(x=>'<div role="listitem" class="tc-f"><span class="tc-n">'+esc(nm(x[0]))+'</span><span class="tc-b"><i style="width:'+(x[1]/max*100).toFixed(1)+'%;background:'+(M.colores[x[0]]||'#999')+'"></i></span><b>'+pc(x[1])+'</b><small>'+pc(x[2])+'</small></div>').join('')+'</div>';
  h+='<p class="leyenda">Porcentaje del voto válido. A la derecha, en gris, el de todo '+esc(mun[1])+'. «Otros» suma el resto de candidaturas. Escrutinio provisional del Ministerio del Interior, sin el voto desde el extranjero. Cada sección vota en sus propias mesas: el resultado es el del conjunto de las mesas de la sección.</p>';
  h+='<p><a class="vermapa" href="'+raiz+'?m='+mun[0]+'">Ver '+esc(mun[1])+' en el mapa, calle a calle</a>'+(mun[3]?' · <a href="'+raiz+mun[3]+'">Ficha de '+esc(mun[1])+'</a>':'')+'</p>';
  out.innerHTML=h;}
const s=(location.hash.match(/s=(\d{10})/)||[])[1];if(s)eligeMun(s.slice(0,5),s);
})();
"""

TARJETA_CSS = ('.tc{border:1px solid var(--rule);border-radius:8px;padding:.8rem 1rem 1rem;margin:1.2rem 0 1.6rem}'
               '.tc label{display:block;font:600 15px var(--sans);margin:.5rem 0 .3rem}'
               '.tc input,.tc select{width:100%;box-sizing:border-box;font:inherit;font-size:16px;padding:.6rem .7rem;border:1px solid var(--rule);border-radius:6px;background:var(--bg);color:var(--fg)}'
               '.tc h3{margin:1rem 0 .3rem}.tc-aviso{color:var(--muted)}'
               '.tc-f{display:grid;grid-template-columns:7.5rem 1fr 3.6rem 3.4rem;gap:.5rem;align-items:center;font:14px var(--sans);margin:.25rem 0}'
               '.tc-b{background:var(--rule);height:.8rem;border-radius:3px;overflow:hidden}.tc-b i{display:block;height:100%}'
               '.tc-f b{text-align:right}.tc-f small{text-align:right;color:var(--muted)}'
               '@media (max-width:420px){.tc-f{grid-template-columns:5.6rem 1fr 3.4rem 3.2rem;font-size:13px}}')


def tema_tarjeta():
    """«Tarjeta censal del 29N»: cuándo llega, qué trae y qué hacer, con un buscador que muestra cómo votó el 29N la sección de la tarjeta."""
    ruta = TARJETA_RUTA
    nmun, nsec = datos_tarjeta()
    titulo = 'Tarjeta censal 29N: cuándo llega, qué trae y cómo votó tu sección'
    desc = ('La tarjeta censal de las generales del 29 de noviembre llega del 2 al 10 de noviembre con tu colegio, tu sección y tu mesa. '
            'Qué hacer si no te llega, si hace falta para votar y un buscador para ver cómo votó tu sección el 29N.')   # Nacho, 14-12 (tarjeta)
    qs = [('¿Cuándo llega la tarjeta censal del 29N?',
           f'La Oficina del Censo Electoral la envía del 2 al 10 de noviembre. Si después cambia tu colegio o tu mesa, lo comunica del 10 al 23 de noviembre (<a href="{INE_PLAZOS}">INE</a>).'),
          ('¿Hace falta la tarjeta censal para votar?',
           f'No. Sirve para saber dónde votas. Para votar hay que llevar el DNI, el pasaporte o el permiso de conducir, con fotografía y en original (<a href="{LOREG}">artículo 85 de la LOREG</a>).'),
          ('¿Qué hago si no me llega la tarjeta censal?',
           f'Puedes votar igual. Tu colegio y tu mesa se consultan en la <a href="{INE_SEDE}">sede electrónica del INE</a>, con la provincia, el municipio y la primera letra del primer apellido o con Cl@ve, '
           f'o en el teléfono gratuito de la Oficina del Censo Electoral, {TEL_CENSO}.'),
          ('¿Puedo ver qué se votó en mi mesa?',
           'Lo más cerca que se puede llegar es tu sección censal, el trozo de barrio que vota en tus mismas mesas. Elige tu municipio y la sección de tu tarjeta en el buscador de esta página y verás su resultado en las generales del 29N. '
           'El voto de cada persona es secreto.')]
    faq_html, faq_ld = faq(qs)
    ld = ld_pagina(titulo, desc, ruta, ESPANA)
    h = [cabeza(titulo, desc, ruta, [ld, faq_ld], 2, 'Tarjeta censal 29N')]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Guía práctica · 29 de noviembre de 2026</p><h1 data-miga="Tarjeta censal 29N">La tarjeta censal del 29N y cómo votó tu sección</h1>')
    h.append('<p class="subtitulo">Cuándo llega, qué trae, qué hacer si no te llega y qué se votó el 29N en la sección que aparece en ella</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    h.append(aviso_29n(raiz))
    h.append(f'<p class="resumen">{tipo("Dato")}La Oficina del Censo Electoral envía del 2 al 10 de noviembre la tarjeta censal de las generales del 29N: dice en qué colegio, sección y mesa vota cada elector. '
             'No hace falta para votar. Con la sección que trae, aquí puedes ver cómo votaron el 29N tus vecinos de sección.</p>')
    h.append(f'<style>{TARJETA_CSS}</style>'
             f'<section class="tc" id="tc" aria-labelledby="tc-h" data-datos="datos/" data-raiz="{raiz}"><h2 id="tc-h" style="margin-top:.3rem">Cómo votó tu sección</h2>'
             '<p>Busca en tu tarjeta censal, o en la consulta del INE, tu distrito y tu sección.</p>'
             '<label for="tc-mun">1. Tu municipio</label><input id="tc-mun" list="tc-lista" autocomplete="off" placeholder="Escribe y elige de la lista"><datalist id="tc-lista"></datalist>'
             '<label for="tc-sec">2. Tu distrito y tu sección</label><select id="tc-sec" disabled><option>Primero, tu municipio</option></select>'
             '<div id="tc-res" aria-live="polite"></div>'
             f'<noscript><p>El buscador necesita JavaScript. También puedes buscar tu calle en el <a href="{raiz}">mapa</a>.</p></noscript></section>'
             f'<script>{TARJETA_JS}</script>')
    h.append(f'<p class="leyenda">{num(nsec)} secciones censales de {num(nmun)} municipios, las de la tarjeta del 29N, con el escrutinio provisional del Ministerio del Interior por sección, sin el voto desde el extranjero. '
             'Si no encuentras la tuya, '
             f'busca tu calle en <a href="{raiz}elecciones/que-voto-tu-calle/">Qué votó tu calle</a>.</p>')
    h.append('<h2 id="llega">Cuándo llega y qué trae</h2>'
             + p_('Dato', 'La Oficina del Censo Electoral manda a cada elector, del 2 al 10 de noviembre, la tarjeta censal con su colegio, su sección, su mesa y la dirección del colegio. '
                  f'Si alguno de esos datos cambia después, lo comunica del 10 al 23 de noviembre (<a href="{INE_PLAZOS}">calendario del INE</a>).'))
    h.append('<h2 id="sin-tarjeta">Si no te llega o la pierdes</h2>'
             + p_('Dato', f'La tarjeta no es obligatoria: se vota con el DNI, el pasaporte o el permiso de conducir, con fotografía y en original (<a href="{LOREG}">artículo 85 de la LOREG</a>). '
                  f'El colegio y la mesa se consultan en la <a href="{INE_SEDE}">sede electrónica del INE</a>, con la provincia, el municipio y la primera letra del primer apellido o con Cl@ve, '
                  f'o en el teléfono gratuito {TEL_CENSO}. Y el mismo domingo cada colegio tiene un callejero con la mesa que corresponde a cada calle (<a href="{PUBLICO_MESA}">Público</a>).'))
    h.append('<h2 id="y-ahora">Y después</h2>'
             f'<p>Qué llevar, el horario y el voto por correo, en <a href="../votar-29n/">dónde y cómo votar el 29N</a>. Si te ha llegado también la notificación de mesa, en <a href="../mesa-electoral-29n/">la mesa electoral del 29N</a>. '
             f'Y cuántos electores hay en tu municipio, en <a href="../censo-electoral-2026/">el censo electoral de 2026</a>.</p>')
    h.append(faq_html)
    h.append('<h2>Fuentes</h2><ul>'
             f'<li><a href="{INE_PLAZOS}">INE, Oficina del Censo Electoral: plazos de interés para los electores, generales del 29 de noviembre de 2026</a></li>'
             f'<li><a href="{LOREG}">Ley Orgánica 5/1985, del Régimen Electoral General (LOREG)</a>, artículo 85</li>'
             '<li>Ministerio del Interior: escrutinio provisional de las generales del 29 de noviembre de 2026 por sección censal</li>'
             f'<li><a href="{PUBLICO_MESA}">Público: dónde tengo que votar en las elecciones generales del 29N</a> (14 de octubre de 2026)</li></ul>')
    h.append(bloque_metodo())
    h.append(PIE)
    return ruta, ''.join(h)


def tema_mesa():
    """Explicativo «Mesa electoral del 29N»: sorteo, notificación, excusas, horario, dieta y permisos, con la LOREG y el número de mesas por municipio."""
    ruta = 'elecciones/mesa-electoral-29n/'
    # «alegaciones»: la búsqueda que más sale en Bing (10-11-2026). 16-11-2026: el sorteo ya pasó; ahora se busca «me ha tocado, ¿qué hago?»
    titulo = 'Mesa electoral 29N: me ha tocado, ¿qué hago? Alegaciones y dieta'
    desc = ('¿Te ha tocado mesa el 29N? Mira qué excusas valen en las alegaciones, qué pasa si no vas, a qué hora ir, '
            'la dieta de 75 euros y los permisos. Con la LOREG.')
    total23 = int(MESAS.mesas.sum())
    qs = [('¿Cuándo es el sorteo de las mesas electorales del 29N?',
           f'Entre el 31 de octubre y el 4 de noviembre de 2026: la ley lo fija entre los días 25 y 29 después de la convocatoria, publicada el 6 de octubre '
           f'(<a href="{LOREG}">artículo 26.4 de la LOREG</a>). Lo hace cada ayuntamiento en sorteo público.'),
          ('¿Cómo sé si me ha tocado mesa electoral?',
           f'La designación se notifica a cada persona en un plazo de tres días desde el sorteo (<a href="{LOREG}">artículo 27.2 de la LOREG</a>), así que las notificaciones llegan hasta el 7 de noviembre '
           f'(<a href="{CLM24_MESAS}">CLM24</a>). Ante cualquier duda, el ayuntamiento o la Junta Electoral de Zona.'),
          ('¿Quién puede ser miembro de una mesa?',
           f'Cualquier elector de la mesa que sepa leer y escribir y tenga menos de 70 años. El presidente debe tener el título de Bachiller o de FP de segundo grado o, en su defecto, el de Graduado Escolar o equivalente, '
           f'o, si no hay suficientes, el de Graduado Escolar (<a href="{LOREG}">artículo 26.2 de la LOREG</a>).'),
          ('¿Me puedo librar de la mesa electoral?',
           f'Solo con una causa justificada y documentada, que hay que alegar ante la Junta Electoral de Zona en los siete días siguientes a la notificación; la Junta resuelve en cinco días y sin recurso. '
           f'Los mayores de 65 años pueden renunciar en ese mismo plazo (<a href="{LOREG}">artículos 26 y 27 de la LOREG</a>).'),
          ('¿Qué excusas acepta la Junta Electoral?',
           'Siempre se aceptan, si se acreditan, tener entre 65 y 70 años, una discapacidad declarada, estar de baja médica, estar embarazada de seis meses o más o de permiso por nacimiento, '
           'cuidar de un lactante, de menores de 12 años o de un familiar dependiente, o haber estado en una mesa al menos tres veces en los últimos diez años. '
           f'Otras, como una enfermedad, una operación inaplazable o una boda familiar, las valora la Junta caso a caso (<a href="{JEC_EXCUSAS}">Instrucción 6/2011 de la Junta Electoral Central</a>).'),
          ('¿Qué hago si ya no puedo ir a la mesa el 29N?',
           'Si el impedimento surge después de los siete días para alegar, hay que comunicarlo con justificante a la Junta Electoral de Zona al menos 72 horas antes, es decir, antes de las 8.00 del 26 de noviembre. '
           f'Si surge más tarde, el aviso tiene que ser inmediato y siempre antes de las 8.00 del domingo; la Junta llama al suplente (<a href="{LOREG}">artículo 27.4 de la LOREG</a>).'),
          ('¿Cuánto se cobra por estar en una mesa electoral?',
           f'75 euros para el presidente y los vocales, cinco más que en 2023, según la Orden INT/650/2026 (<a href="{CLM24_MESAS}">CLM24</a>, <a href="{UH_MESA}">Última Hora</a>). '
           'Los suplentes solo la cobran si acaban ocupando el puesto de un titular.'),
          ('¿A qué hora hay que estar en la mesa el 29N?',
           f'A las 8.00, una hora antes de que empiece la votación, para constituir la mesa; la votación va de 9.00 a 20.00 y después se hace el recuento (<a href="{LOREG}">artículos 80 y 84 de la LOREG</a>).'),
          ('¿Qué pasa si no me presento?',
           f'Es un delito electoral: puede castigarse con prisión de tres meses a un año o multa de seis a 24 meses (<a href="{LOREG}">artículo 143 de la LOREG</a>).'),
          ('¿Tengo permiso en el trabajo si me toca mesa?',
           f'Sí: permiso retribuido de jornada completa el domingo si para ti es día laborable y, en todo caso, una reducción de cinco horas en la jornada del lunes siguiente (<a href="{LOREG}">artículo 28 de la LOREG</a>).')]
    faq_html, faq_ld = faq(qs)
    ld = ld_pagina(titulo, desc, ruta, ESPANA)
    h = [cabeza(titulo, desc, ruta, [ld, faq_ld], 2, 'Mesa electoral 29N')]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Guía práctica · 29 de noviembre de 2026</p><h1 data-miga="Mesa electoral 29N">La mesa electoral del 29N, paso a paso</h1>')
    h.append('<p class="subtitulo">El sorteo, cómo te enteras, cuándo y cómo librarte, qué hay que hacer el domingo y cuánto se cobra</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    h.append(aviso_29n(raiz))
    h.append(f'<p class="resumen">{tipo("Dato")}Los ayuntamientos sortean del 31 de octubre al 4 de noviembre a los presidentes y vocales de las mesas del 29N, y notifican la designación en los tres días siguientes. '
             f'En las generales de 2023 hubo {num(total23)} mesas en España, sin contar las de residentes en el extranjero; para estas se prevén 61.033 (<a href="{CLM24_MESAS}">CLM24</a>).</p>')
    h.append('<h2 id="sorteo">El sorteo y la notificación</h2>'
             + p_('Dato', 'Cada mesa la forman un presidente y dos vocales, y para cada uno se sortean dos suplentes: nueve personas por mesa. Se eligen por sorteo público entre los electores de esa mesa '
                  'que saben leer y escribir y tienen menos de 70 años; el presidente, además, debe tener el título de Bachiller o de FP de segundo grado, o en su defecto el de Graduado Escolar. '
                  f'El sorteo se hace entre los días 25 y 29 después de la convocatoria, que se publicó el 6 de octubre: del 31 de octubre al 4 de noviembre (<a href="{LOREG}">artículo 26 de la LOREG</a>).')
             + p_('Dato', f'La designación se notifica a cada persona en tres días (<a href="{LOREG}">artículo 27.2</a>), es decir, hasta el 7 de noviembre. '
                  f'Para estas elecciones se calcula que los ayuntamientos llamarán a 549.297 personas entre titulares y suplentes (<a href="{CLM24_MESAS}">CLM24</a>).'))
    h.append('<h2 id="excusas">Excusas y renuncias</h2>'
             + p_('Dato', 'Quien recibe la designación tiene siete días para alegar ante la Junta Electoral de Zona una causa justificada y documentada que le impida aceptar el cargo; '
                  f'la Junta resuelve en cinco días y no cabe recurso administrativo (<a href="{LOREG}">artículo 27.3 de la LOREG</a>), aunque sí uno contencioso-administrativo. Los mayores de 65 años pueden renunciar en ese mismo plazo de siete días, sin más explicación.')
             + p_('Dato', 'La Junta Electoral Central fija desde 2011 qué excusas valen, con una lista que ha ido ampliando y que es orientativa, no cerrada. Se aceptan siempre, si se acreditan con el documento que pide, '
                  'tener entre 65 y 70 años, una discapacidad declarada de cualquier grado, una incapacidad permanente absoluta o gran invalidez, estar de baja médica, estar embarazada de seis meses o más o disfrutar del permiso por nacimiento o adopción, '
                  'haber formado parte de una mesa al menos tres veces en los últimos diez años si la mesa queda cubierta, o tener una orden de alejamiento en vigor frente a alguien que vota en el mismo colegio. '
                  'También el cuidado de un lactante, de menores de 12 años o personas con discapacidad a cargo, o de un familiar hasta el segundo grado que no pueda valerse por sí mismo.')
             + p_('Dato', 'Otras excusas las valora cada Junta según el caso: una enfermedad o lesión que impida o haga muy penoso el cargo, con certificado médico que lo detalle; una operación o pruebas médicas inaplazables esos días; '
                  'un acontecimiento familiar inaplazable, como una boda, del interesado o de un familiar cercano; ser madre o padre de menores de 14 años en una familia monoparental o sin otro progenitor disponible ese día; '
                  'haberse mudado a otra comunidad; o trabajar el domingo en servicios esenciales, en la administración electoral o como responsable informativo de un medio. '
                  f'Si la Junta rechaza la excusa, tiene que explicar por qué (<a href="{JEC_EXCUSAS}">Instrucción 6/2011</a>).')
             + p_('Dato', f'No presentarse sin causa justificada es un delito electoral, castigado con prisión de tres meses a un año o multa de seis a 24 meses (<a href="{LOREG}">artículo 143</a>).'))
    h.append('<h2 id="no-puedo-ir">Si después no puedes ir</h2>'
             + p_('Dato', 'Si el problema aparece cuando ya han pasado los siete días para alegar, por ejemplo una baja o una urgencia familiar, hay que comunicarlo a la Junta Electoral de Zona con los justificantes '
                  'al menos 72 horas antes de la hora a la que hay que estar en la mesa, es decir, antes de las 8.00 del jueves 26 de noviembre. Si surge después, el aviso tiene que ser inmediato y, en todo caso, '
                  f'antes de las 8.00 del domingo. La Junta avisa al suplente si hay tiempo y, si hace falta, nombra a otra persona (<a href="{LOREG}">artículo 27.4 de la LOREG</a>).')
             + p_('Dato', 'Si a las 8.00 no se reúnen un presidente y dos vocales ni con los suplentes, los presentes o, si no hay nadie, la autoridad gubernativa, levantan una declaración de lo ocurrido y avisan a la Junta. '
                  'La Junta puede designar libremente a quien quiera, incluso a un elector que esté en ese momento en el local, e informa a la Fiscalía de quién no se presentó. '
                  f'Si a las 10.00 la mesa sigue sin constituirse, la Junta convoca una nueva votación en esa mesa en los dos días siguientes (<a href="{LOREG}">artículo 80 de la LOREG</a>).'))
    h.append('<h2 id="domingo">El domingo 29</h2>'
             + p_('Dato', f'Titulares y suplentes deben estar en el colegio a las 8.00 para constituir la mesa (<a href="{LOREG}">artículo 80 de la LOREG</a>); si faltan titulares, los sustituyen los suplentes. '
                  'La votación va de 9.00 a 20.00 sin interrupción; después la mesa cuenta los votos del Congreso y del Senado en público y firma las actas.')
             + p_('Dato', f'Presidentes y vocales cobran una dieta de 75 euros, cinco más que en 2023 (Orden INT/650/2026; <a href="{CLM24_MESAS}">CLM24</a>, <a href="{UH_MESA}">Última Hora</a>); '
                  'los suplentes solo si acaban ocupando un puesto. Tienen permiso retribuido de jornada completa el domingo si para ellos es día laborable y, en todo caso, cinco horas menos de trabajo el lunes '
                  f'(<a href="{LOREG}">artículo 28 de la LOREG</a>).'))
    top = MESAS.mesas.nlargest(15)
    nom = T.MUN.set_index('mun_code').municipio
    enl = lambda c: f'<a href="../../{CIUDADES[c]}">{escape(nom[c])}</a>' if c in CIUDADES else escape(nom.get(c, c))
    h.append('<h2 id="municipios">Cuántas mesas hay en tu municipio</h2>'
             + p_('Dato', 'Cada ficha de municipio dice cuántas mesas tuvo en las generales de 2023 y cuántas personas se sortearon. Estos son los que más tuvieron:')
             + tabla('Municipios con más mesas electorales en las generales de 2023', ['Municipio', 'Mesas', 'Personas sorteadas (titulares y suplentes)'],
                     [[enl(c), num(v), num(9 * v)] for c, v in top.items()])
             + '<p class="leyenda">Fuente: Ministerio del Interior, resultados por mesa de las generales de 2023, sin las mesas de residentes en el extranjero. '
               'El resto, en el <a href="../../municipio/">índice de municipios</a>.</p>')
    h.append(faq_html)
    h.append('<h2>Más guías</h2><ul>'
             '<li><a href="../votar-29n/">Dónde y cómo votar el 29N</a>: tu colegio, qué llevar y los permisos</li>'
             '<li><a href="../../actualidad/me-ha-tocado-mesa-electoral-29n/">En los pueblos pequeños la mesa necesita a uno de cada seis vecinos</a>: por qué el sorteo no pesa igual en todas partes</li>'
             '<li><a href="../voto-por-correo-29n/">Voto por correo para el 29N</a>: plazos y cómo pedirlo</li>'
             '<li><a href="../censo-electoral-2026/">Censo electoral de 2026</a>: cómo consultarlo y cuántos electores hay en cada municipio</li>'
             '<li><a href="../elecciones-29n-2026/">Elecciones generales del 29N</a>: calendario y diputados por provincia</li></ul>')
    h.append('<h2>Fuentes</h2><ul>'
             f'<li><a href="{LOREG}">Ley Orgánica 5/1985, del Régimen Electoral General (LOREG)</a>, artículos 26, 27, 80, 84 y 143</li>'
             f'<li><a href="{JEC_EXCUSAS}">Instrucción 6/2011 de la Junta Electoral Central sobre excusas para formar parte de las mesas</a>, texto consolidado con las reformas de 2014, 2016, 2018, 2023 y 2025</li>'
             f'<li><a href="{CLM24_MESAS}">CLM24: mesas electorales del 29N, sorteos desde el sábado 31 de octubre</a> (30 de octubre de 2026)</li>'
             f'<li><a href="{UH_MESA}">Última Hora: mesa electoral para el 29N, cuándo sabrás si te ha tocado</a> (25 de octubre de 2026)</li>'
             f'<li><a href="{LEGALITAS_29N}">Legálitas: guía legal para votar, trabajar y formar parte de una mesa electoral el 29N</a></li>'
             f'<li><a href="{INE_PLAZOS}">INE, Oficina del Censo Electoral: plazos de interés para los electores</a></li></ul>'
             '<p class="leyenda">Esta guía resume la norma; ante cualquier duda manda lo que digan la Junta Electoral de Zona, la Junta Electoral Central y el BOE. Si ves un error, escríbeme y lo corrijo.</p>')
    h.append(PIE)
    return ruta, ''.join(h)


def tema_correo():
    """Explicativo «Voto por correo para el 29N»: plazos del INE para residentes, residentes temporales y CERA, y cómo pedirlo."""
    ruta = 'elecciones/voto-por-correo-29n/'
    titulo = 'Voto por correo 29N: hasta el 19 de noviembre para pedirlo y el 25 para enviarlo'
    desc = ('Cómo votar por correo en las elecciones generales del 29 de noviembre de 2026: quién puede pedirlo, dónde y con qué documento, '
            'y los plazos oficiales del INE para residentes en España, residentes temporales en el extranjero y CERA.')
    qs = [('¿Hasta cuándo se puede pedir el voto por correo para el 29N?',
           f'Hasta el 19 de noviembre si vives en España. La documentación llega del 9 al 22 de noviembre y el voto hay que enviarlo hasta el 25 (<a href="{INE_PLAZOS}">INE</a>).'),
          ('¿Dónde se pide el voto por correo?',
           f'En cualquier oficina de Correos, con el DNI, el pasaporte o el permiso de conducir originales, o en la web de Correos con certificado digital o DNI electrónico (<a href="{CORREOS_29N}">Correos</a>).'),
          ('¿Puede pedir el voto por correo otra persona por mí?',
           f'Solo en caso de enfermedad o discapacidad acreditada con certificado médico oficial, con un poder notarial o consular (<a href="{CORREOS_29N}">Correos</a>).'),
          ('¿Cómo votan los españoles que viven en el extranjero?',
           f'Los inscritos en el CERA reciben la documentación sin pedirla y votan por correo al consulado del 4 al 24 de noviembre o en la urna del consulado del 21 al 26. '
           f'Los residentes temporales en el extranjero tenían que pedirlo hasta el 31 de octubre (<a href="{INE_PLAZOS}">INE</a>).')]
    faq_html, faq_ld = faq(qs)
    ld = ld_pagina(titulo, desc, ruta, ESPANA)
    h = [cabeza(titulo, desc, ruta, [ld, faq_ld], 2, 'Voto por correo 29N')]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Guía práctica · 29 de noviembre de 2026</p><h1 data-miga="Voto por correo 29N">Voto por correo para el 29N</h1>')
    h.append('<p class="subtitulo">Quién puede, dónde se pide, con qué documento y los plazos para residentes en España y en el extranjero</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    h.append(aviso_29n(raiz))
    h.append(f'<p class="resumen">{tipo("Dato")}Quien no pueda ir a votar el domingo 29 de noviembre puede pedir el voto por correo hasta el 19 de noviembre en cualquier oficina de Correos '
             'y enviarlo hasta el 25. La documentación llega del 9 al 22 de noviembre a la dirección que se indique.</p>')
    h.append('<h2 id="pedirlo">Cómo se pide</h2>'
             + p_('Dato', 'Se pide en cualquier oficina de Correos, con el DNI, el pasaporte o el permiso de conducir originales, o en la web de Correos con certificado digital o DNI electrónico. '
                  'Tiene que pedirlo cada elector en persona; solo en caso de enfermedad o discapacidad, acreditada con certificado médico oficial, puede hacerlo otra persona con un poder notarial o consular. '
                  f'La documentación llega a la dirección que indiques en la solicitud (<a href="{CORREOS_29N}">Correos</a>).'))
    filas = [['Residentes en España', 'del 6 de octubre al 19 de noviembre', 'del 9 al 22 de noviembre', 'del 9 al 25 de noviembre'],
             ['Residentes temporalmente en el extranjero', 'del 6 al 31 de octubre', 'del 3 al 17 de noviembre', 'del 3 al 25 de noviembre'],
             ['Residentes en el extranjero (CERA)', 'no hace falta pedirlo', 'del 24 de octubre al 14 de noviembre', 'al consulado por correo del 4 al 24 de noviembre, o en su urna del 21 al 26']]
    h.append('<h2 id="plazos">Plazos</h2>'
             + tabla('Plazos del voto por correo para las generales del 29 de noviembre de 2026', ['Quién', 'Pedirlo', 'Recibir la documentación', 'Enviar el voto'], filas)
             + f'<p class="leyenda">Fuente: <a href="{INE_PLAZOS}">INE, Oficina del Censo Electoral, plazos de interés para los electores</a>. '
               'Para los residentes temporales y los CERA, la documentación sale antes o después según haya o no impugnación de candidaturas.</p>')
    h.append('<h2 id="cuantos">Cuántos votan por correo</h2>'
             f'<p>En las generales de 2023, siete de cada cien electores pidieron el voto por correo: quién lo pide y dónde, en <a href="{raiz}actualidad/voto-correo-29n/">el voto por correo del 29N</a>.</p>')
    h.append(faq_html)
    h.append('<h2>Más guías</h2><ul>'
             '<li><a href="../votar-29n/">Dónde y cómo votar el 29N</a>: tu colegio, qué llevar y los permisos</li>'
             '<li><a href="../mesa-electoral-29n/">La mesa electoral del 29N</a>: sorteo, excusas y dieta</li>'
             '<li><a href="../censo-electoral-2026/">Censo electoral de 2026</a>: cómo consultarlo</li></ul>')
    h.append('<h2>Fuentes</h2><ul>'
             f'<li><a href="{INE_PLAZOS}">INE, Oficina del Censo Electoral: plazos de interés para los electores, generales del 29 de noviembre de 2026</a></li>'
             f'<li><a href="{CORREOS_29N}">Correos: ya se puede solicitar el voto por correo para las elecciones generales del 29 de noviembre</a></li></ul>'
             '<p class="leyenda">Ante cualquier duda manda lo que digan el INE, Correos y la Junta Electoral Central. Si ves un error, escríbeme y lo corrijo.</p>')
    h.append(PIE)
    return ruta, ''.join(h)


def tema_calle():
    """Entrada «Qué votó tu calle»: buscador de dirección que lleva al mapa, qué se puede saber y qué no, y fichas de barrio."""
    ruta = 'elecciones/que-voto-tu-calle/'
    titulo = 'Qué votó tu calle: busca tu dirección y mira el voto de tu barrio en cada elección'
    nsec = len(T.SEC23)   # las secciones del mapa (las de 2023); el 29N, con las de 2026
    fichas = {c: [b for b in bs if b['ficha']] for c, bs in BARRIOS.items()}
    fichas = {c: v for c, v in fichas.items() if len(v) >= 2}
    nfichas = sum(len(v) for v in fichas.values())
    desc = (f'Escribe tu calle y número y el mapa te lleva a tu sección censal: qué se votó en ella en las generales desde 2004, con renta, edad y población extranjera. '
            f'{num(nsec)} secciones de toda España y {num(nfichas)} barrios con ficha propia.')
    qs = [('¿Puedo saber qué votó mi vecino?',
           'No. El voto es secreto y nadie publica qué votó cada persona. Lo más cerca que se puede llegar es la sección censal, '
           'un trozo de barrio de entre unas 500 y 2.500 personas con derecho a voto que vota en sus propias mesas: su resultado sí se conoce y es el que muestra el mapa.'),
          ('¿Cómo veo qué se votó en mi calle?',
           'Escribe tu calle y número en el buscador de esta página o en el del mapa de la portada. El mapa se acerca a tu dirección, marca tu sección censal y abre su ficha con el voto de cada partido y la participación.'),
          ('¿Desde cuándo hay resultados por calle?',
           'Las generales al Congreso están por sección censal desde 2004, las municipales desde 2011 y las europeas desde 2004. Las elecciones anteriores se ven por municipio, desde 1977.'),
          ('¿Están los resultados del 29N por calle?',
           f'Sí. Elige «29N 2026» en el mapa: muestra el escrutinio provisional del Ministerio del Interior en cada una de las {num(T.NSEC26)} secciones censales con las que se votó, '
           'con el cambio frente a 2023. Las fichas de barrio también tienen ya el 29N.'),
          ('¿Por qué mi calle sale partida en dos secciones?',
           'Las secciones se dibujan por número de electores, no por calles: una avenida larga puede repartirse entre varias, y una acera votar en una sección y la de enfrente en otra. Por eso el buscador usa el número del portal.')]
    faq_html, faq_ld = faq(qs)
    ld = ld_pagina(titulo, desc, ruta, ESPANA)
    h = [cabeza(titulo, desc, ruta, [ld, faq_ld], 2, 'Qué votó tu calle', imagen_og(ruta))]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Guía · Calle a calle</p><h1 data-miga="Qué votó tu calle">Qué votó tu calle</h1>')
    h.append('<p class="subtitulo">Escribe tu dirección y mira cómo votó tu sección censal en cada elección desde 2004</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    h.append('<style>.buscacalle{display:flex;flex-wrap:wrap;gap:8px;margin:1.2rem 0 1.6rem}.buscacalle input{flex:1 1 16rem;font:inherit;padding:.6rem .8rem;border:1px solid var(--rule);border-radius:6px;background:var(--bg);color:var(--fg)}'
             '.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.buscacalle button{font:600 1rem var(--sans);padding:.6rem 1.1rem;border:0;border-radius:6px;background:var(--fg);color:var(--bg);cursor:pointer}</style>'
             f'<form class="buscacalle" action="{raiz}#mapa" method="get" role="search"><label class="vh" for="q-calle">Calle y número, municipio</label>'
             '<input id="q-calle" name="q" required placeholder="Calle Mayor 3, Soria" autocomplete="off" list="sug-calle"><datalist id="sug-calle"></datalist><button type="submit">Ver mi calle en el mapa</button></form>')
    h.append(f'<p class="resumen">{tipo("Dato")}El mapa tiene el voto de las generales en las {num(nsec)} secciones censales de España, la unidad más pequeña con resultado propio. '
             'Escribe tu calle y número y te lleva a la tuya: partido más votado, voto de cada candidatura con su nombre real y participación, y también su renta, su edad media y su población extranjera.</p>')
    # El mapa, en la propia página (el de insertar/, que en móvil carga municipios-ligero). El buscador lo mueve a la dirección;
    # sin JavaScript, el formulario sigue llevando a la portada. Sugerencias de calles: CartoCiudad (IGN), como el buscador del mapa.
    h.append('<style>.mapa-calle{display:block;width:100%;height:min(72vh,520px);border:1px solid var(--rule);border-radius:6px;margin:0 0 1.4rem;background:var(--grid)}</style>'
             f'<iframe id="mapa-calle" class="mapa-calle" src="{raiz}insertar/" data-src="{raiz}insertar/" title="Mapa electoral de España calle a calle, sección censal a sección censal"></iframe>'
             '<script>(()=>{const f=document.querySelector(".buscacalle"),i=document.getElementById("q-calle"),dl=document.getElementById("sug-calle"),fr=document.getElementById("mapa-calle");'
             'const CC="https://www.cartociudad.es/geocoder/api/geocoder/candidates?limit=8&no_process=municipio,poblacion,provincia,comunidad%20autonoma,toponimo,expendeduria,ngbe,codpost,refcatastral&q=";'
             'const PEQ=new Set(["de","del","la","las","el","los","i","y","e","a","en","dels","les","els","do","da","dos","das"]);'
             'const tit=t=>t.toLowerCase().replace(/[^\\s/-]+/g,(w,k)=>k&&PEQ.has(w.replace(/[()]/g,""))?w:w.replace(/^(\\(?)(d\'|l\')?(.)/,(m,p,a,b)=>p+(a||"")+b.toUpperCase()));'
             'const esc=t=>t.replace(/[&<>"]/g,c=>"&#"+c.charCodeAt(0)+";");let tq,nq=0;'
             'i.addEventListener("input",()=>{const v=i.value.trim();clearTimeout(tq);if(v.length<4)return;tq=setTimeout(async()=>{const k=++nq;try{'
             'const cs=(await (await fetch(CC+encodeURIComponent(v))).json()).filter(c=>(c.type==="portal"||c.type==="callejero")&&c.muniCode);if(k!==nq)return;'
             'const sin=cs.filter(c=>!c.extension);'   # «CALLE MAYOR 1 3»: portal con extensión, confuso en la lista
             'dl.innerHTML=(sin.length?sin:cs).map(c=>{const[a,m]=c.address.split(/,\\s*/);return\'<option value="\'+esc(tit(a)+", "+(m||c.muni))+\'">\'}).join("")}catch(e){}},300)});'
             'f.addEventListener("submit",e=>{const v=i.value.trim();if(!v||!fr)return;e.preventDefault();fr.src=fr.dataset.src+"?q="+encodeURIComponent(v);'
             'fr.scrollIntoView({behavior:"smooth",block:"center"})})})();</script>')
    h.append(foto_html(ruta, raiz))
    filas = []
    for c, v in sorted(fichas.items(), key=lambda kv: -len(kv[1])):
        filas.append([f'<a href="{raiz}{CIUDADES[c]}#barrios">{escape(_nom(c))}</a>', num(len(v))])
    h.append('<h2 id="barrios">Tu barrio, con ficha propia</h2>'
             + p_('Dato', f'En {num(len(fichas))} ciudades grandes, cada barrio o distrito tiene además su ficha: {num(nfichas)} en total, con el voto de cada una de sus secciones, '
                  f'en qué se separa del resto de la ciudad, su renta y quién vive en él. Están todas en el <a href="{raiz}municipio/barrios/">índice de barrios</a>.')
             + tabla('Ciudades con fichas de barrio o distrito', ['Ciudad', 'Fichas'], filas[:15], num_desde=1)
             + (f'<p class="leyenda">Y {num(len(filas) - 15)} ciudades más en el <a href="{raiz}municipio/barrios/">índice de barrios</a>.</p>' if len(filas) > 15 else ''))
    h.append('<h2>Calles que parten el voto</h2>' + lista_piezas(TEMA_SECCION + ['calle-que-parte-madrid', 'calle-que-parte-barcelona'], 2))
    h.append(faq_html)
    h.append('<h2>Más guías</h2><ul>'
             '<li><a href="../mapa-electoral-seccion-censal/">Mapa electoral por sección censal</a>: qué es una sección y qué datos tiene</li>'
             '<li><a href="../participacion-electoral-por-barrio/">Participación por barrio</a>: dónde se vota más y dónde menos</li>'
             '<li><a href="../voto-y-renta-por-barrios/">Voto y renta por barrios</a>: cómo vota cada sección según su renta</li>'
             '<li><a href="../votar-29n/">Dónde y cómo votar el 29N</a>: tu colegio electoral</li></ul>')
    h.append(bloque_metodo())
    h.append(PIE)
    return ruta, ''.join(h)


def indice(resumen):
    titulo = 'Elecciones en España por comunidad autónoma, provincia y sección censal'
    desc = 'Resultados de las elecciones generales de 1977 al 29N de 2026 en cada comunidad autónoma y provincia, con el voto por renta de los barrios y enlaces al mapa por sección censal.'
    partes = [{'@type': 'WebPage', 'name': f'Elecciones en {i["nombre"]}', 'url': BASE + f'elecciones/{s}/'} for s, i in resumen.items()]
    h = [cabeza(titulo, desc, 'elecciones/', ld_pagina(titulo, desc, 'elecciones/', ESPANA, partes), 1, 'Elecciones')]
    h.append(migas_html([('../', 'Inicio')]))
    e29 = T.ESPANA29
    h.append(f'<p class="kicker">Elecciones generales 1977-2026</p><h1 data-miga="Elecciones por territorio">Elecciones en España por comunidad y provincia</h1>')
    h.append(f'<p class="resumen">{tipo("Dato")}Una página por comunidad autónoma y por provincia con el resultado de las generales del 29 de noviembre de 2026 y el cambio frente a 2023, la serie de las {len(T.GENERALES29)} elecciones '
             f'al Congreso desde 1977, cómo vota cada grupo de barrios según su renta y los municipios principales. En el conjunto de España, el 29N votó el '
             f'{pct(e29["part"])} del censo residente y el PP fue el más votado con el {pct(e29["pct"]["PP"])} (escrutinio provisional, sin el voto desde el extranjero).</p>')
    h.append(f'<p><a class="vermapa" href="../">Abrir el mapa electoral calle a calle, por sección censal</a></p>')
    filas = [fila_resumen(f'<a href="{s}/">{escape(i["nombre"])}</a>', i['r29']) for s, i in resumen.items()]
    h.append('<h2>Comunidades autónomas</h2>' + tabla('Generales del 29N de 2026 por comunidad autónoma', ['Comunidad', 'Participación', 'Más votado', 'Segundo'], filas))
    li = []
    for p in sorted(PROV_SLUG, key=lambda p: PROV_SLUG[p]):
        u = ruta_provincia(p)[len('elecciones/'):]
        li.append(f'<li><a href="{u}">Elecciones en {escape(PROV_NOMBRE[p])}</a></li>')
    h.append('<h2>Provincias</h2><ul class="cols">' + ''.join(li) + '</ul>')
    pob = T.MUN.set_index('mun_code').poblacion
    cs = sorted((c for c in CIUDADES if c in CAPITALES or pob[c] >= GRANDE), key=lambda c: slug(T.MUN.loc[T.MUN.mun_code == c, 'municipio'].iloc[0]))
    h.append(f'<h2>Ciudades</h2><p>Las {len(cs)} capitales de provincia y municipios de más de 50.000 habitantes, con el voto barrio a barrio. '
             f'Los {num(len(CIUDADES) - len(cs))} municipios de entre 1.000 y 50.000 habitantes con página propia están en la página de su provincia.</p><ul class="cols">'
             + ''.join(f'<li><a href="../{CIUDADES[c]}">Resultados en {escape(T.MUN.loc[T.MUN.mun_code == c, "municipio"].iloc[0])}</a></li>' for c in cs) + '</ul>')
    h.append('<p>Todos los municipios con página propia, provincia a provincia: <a href="../municipio/">elecciones por municipio</a>. '
             'Las piezas agrupadas por tema: <a href="../temas/">temas</a>.</p>')
    h.append('<h2>Por tema</h2><ul>'
             '<li><a href="elecciones-29n-2026/">Elecciones generales del 29N de 2026</a>: fecha, campaña y diputados por provincia</li>'
             '<li><a href="resultados-elecciones-generales-2026/">Resultados de las elecciones generales de 2026</a>: los del 29N, provincia a provincia, frente a los de 2023</li>'
             '<li><a href="resultados-elecciones-por-municipio/">Resultados de las elecciones por municipio</a>: quién ganó en cada pueblo y ciudad desde 1977</li>'
             '<li><a href="censo-electoral-2026/">Censo electoral de 2026</a>: cuántos electores podían votar el 29N en cada provincia y municipio</li>'
             '<li><a href="participacion-electoral-por-barrio/">Participación electoral por barrio</a>: dónde se vota más y dónde menos</li>'
             '<li><a href="que-voto-tu-calle/">Qué votó tu calle</a>: busca tu dirección y mira el voto de tu sección censal</li>'
             '<li><a href="mapa-electoral-seccion-censal/">Mapa electoral de España por sección censal</a>: qué es una sección, qué datos tiene cada una y cómo consultarlas</li>'
             '<li><a href="voto-y-renta-por-barrios/">Voto y renta por barrios</a>: participación y voto de cada partido según la renta de la sección</li>'
             '<li><a href="votar-29n/">Dónde y cómo votar el 29N</a>: tu colegio electoral, qué llevar, el voto por correo y los plazos</li>'
             '<li><a href="tarjeta-censal-29n/">Tarjeta censal del 29N</a>: cuándo llega, qué hacer si no te llega y cómo votó tu sección</li>'
             '<li><a href="mesa-electoral-29n/">Mesa electoral del 29N</a>: el sorteo, cómo saber si te ha tocado, excusas, horario y dieta</li>'
             '<li><a href="voto-por-correo-29n/">Voto por correo para el 29N</a>: cómo pedirlo y hasta cuándo enviarlo</li>'
             '<li><a href="como-se-vota/">Cómo se vota</a>: el precio de un escaño por provincia y los votos que no eligen a nadie</li>'
             '<li><a href="../abstencion.html">Participación por sección censal en Cataluña</a>: quién no vota y dónde</li>'
             '<li><a href="../atlas/">Atlas de las anomalías electorales</a>: los lugares que votan distinto de lo que cabría esperar</li></ul>')
    h.append(bloque_metodo())
    h.append(PIE)
    return 'elecciones/', ''.join(h)


def lista_piezas(slugs, nivel):
    raiz = '../' * nivel
    li = [f'<li><a href="{u}"><span class="kicker">{k}</span><b>{escape(t)}</b></a></li>' for u, t, k in actualidad_de(slugs, raiz)]
    return '<ul class="sigue">' + ''.join(li) + '</ul>'


def tema_renta(resumen):
    ruta = 'elecciones/voto-y-renta-por-barrios/'
    titulo = 'Voto y renta por barrios: cómo vota cada sección censal de España según su renta'
    desc = ('Participación y voto a cada partido en las 36.000 secciones censales de España ordenadas por renta, en las generales del 29N de 2026 y desde 2004. '   # Nacho, 14-12 (tarjeta)
            'Datos del Ministerio del Interior y del INE.')
    q10 = T.por_renta(T.SEC, 10)
    q23 = T.por_renta(T.SEC23, 10)
    _, nom29 = nombres_29n({'sumar_b': 1})   # en las secciones, Frente Amplio y Podemos van sumados en la familia
    h = [cabeza(titulo, desc, ruta, ld_pagina(titulo, desc, ruta, ESPANA), 2, 'Voto y renta', imagen_og(ruta))]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Tema · Generales 2026</p><h1 data-miga="Voto y renta por barrios">Voto y renta por barrios</h1>')
    h.append('<p class="subtitulo">Cómo votan las secciones censales de España según su renta: participación y voto a cada partido, del 10 % más pobre al 10 % más rico</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    h.append(foto_html(ruta, raiz))
    a, b = q10[0], q10[-1]
    h.append(f'<p class="resumen">{tipo("Patrón")}En el 10 % del censo que vive en las secciones censales con menos renta de España (menos de {euros(a["hasta"])} por unidad de consumo) '
             f'votó el {pct(a["part"])} en las generales del 29 de noviembre de 2026; en el 10 % con más renta (más de {euros(b["desde"])}), el {pct(b["part"])}. '
             f'En 2023 habían votado el {pct(q23[0]["part"])} y el {pct(q23[-1]["part"])}: la distancia pasó de {puntos(q23[-1]["part"] - q23[0]["part"])} a {puntos(b["part"] - a["part"])} puntos. '
             f'El 29N, el PP pasó del {pct(a["pct"]["PP"])} en las secciones más pobres al {pct(b["pct"]["PP"])} en las más ricas, y el PSOE, del {pct(a["pct"]["PSOE"])} al {pct(b["pct"]["PSOE"])}.</p>')
    h.append('<p>La renta no se conoce para cada votante, pero sí para cada sección censal, el barrio de unas 1.000 a 2.500 personas en el que se organiza el censo. '
             'Ordenando las 36.000 secciones de España por la renta neta por unidad de consumo que publica el INE y agrupándolas en diez grupos con el mismo censo, '
             'se ve cómo cambian la participación y el voto de un extremo a otro.</p>')
    fams = ['PP', 'PSOE', 'VOX', 'SUMAR']
    filas = [[f'{x["q"]}.º', f'{euros(x["desde"])} – {euros(x["hasta"])}', pct(x['part'])] + [pct(x['pct'][c]) for c in fams] for x in q10]
    filas = [f + [pct(y['part'])] for f, y in zip(filas, q23)]
    h.append('<h2>Diez grupos de barrios, del más pobre al más rico</h2>' + svg_deciles(q10, fams, 'Generales del 29 de noviembre de 2026 (escrutinio provisional, sin el voto desde el extranjero); «FA y Podemos», Frente Amplio y Podemos sumados', {'SUMAR': 'FA y Podemos'})
             + tabla('Generales del 29N de 2026: secciones censales de España agrupadas por renta en diez grupos con el mismo censo electoral',
                     ['Decil', 'Renta', 'Participación'] + [nom29.get(c, T.NOMBRE[c]) for c in fams] + ['Participación en 2023'], filas)
             + '<p class="leyenda">El 29N se votó con las secciones de 2026; para ordenarlas por la renta del INE, las que no existían en 2023 (el 1,4 % del censo) se llevan a las secciones de 2023 de las que salen, en proporción a su censo. '
               f'«{escape(nom29["SUMAR"])}» suma las dos listas, que el 29N fueron por separado.</p>')
    h.append('<p class="leyenda">Es una relación entre barrios, no entre personas (lo que en estadística se llama falacia ecológica): que un barrio rico vote más al PP no significa que cada vecino rico lo haga.</p>')
    # brecha por comunidad
    filas = []
    for slug, (nombre, en, provs) in CCAA.items():
        q = T.por_renta(T.SEC[T.SEC.prov.isin(provs)])
        q0 = T.por_renta(T.SEC23[T.SEC23.prov.isin(provs)])
        if q:
            filas.append([f'<a href="../{slug}/#renta">{escape(nombre)}</a>', pct(q[0]['part']), pct(q[-1]['part']),
                          f'{(q[-1]["part"] - q[0]["part"]) * 100:+.1f}'.replace('.', ',').replace('-', '−') + ' p.',
                          f'{(q0[-1]["part"] - q0[0]["part"]) * 100:+.1f}'.replace('.', ',').replace('-', '−') + ' p.' if q0 else '—'])
    h.append('<h2>La brecha en cada comunidad</h2>'
             + p_('Patrón', 'Participación en las generales del 29N de 2026 del 20 % del censo que vive en las secciones con menos renta de cada comunidad y del 20 % que vive en las de más renta, '
                  'y la diferencia que había en 2023. Cada comunidad se ordena con sus propias secciones.')
             + tabla('Participación por grupo de renta dentro de cada comunidad, generales del 29N de 2026', ['Comunidad', 'Menos renta', 'Más renta', 'Diferencia', 'Diferencia en 2023'], filas))
    h.append('<h2>Piezas sobre renta, vivienda y voto</h2>' + lista_piezas(TEMA_RENTA, 2))
    h.append(f'<ul class="sigue"><li><a href="{raiz}abstencion.html"><span class="kicker">Reportaje</span><b>¿Quién no vota en Cataluña? La abstención por sección censal, cruzada con renta, edad y origen</b></a></li>'
             f'<li><a href="{raiz}atlas/quien-no-vota/paro-renta-participacion/"><span class="kicker">Atlas</span><b>{escape(h1_de("atlas/quien-no-vota/paro-renta-participacion") or "Paro, renta y participación")}</b></a></li></ul>')
    h.append(f'<p>Los mismos datos, sección a sección, en el <a href="{raiz}">mapa de resultados por sección censal</a>, con gráficos por decil de renta, edad, pobreza y población extranjera.</p>')
    h.append(bloque_metodo())
    h.append(PIE)
    return ruta, ''.join(h)


def svg_deciles(q, fams, cuando='Generales de 2023', nombres=None):
    nombres = nombres or {}
    w, h, x0, x1, y0, y1 = 660, 280, 36, 560, 14, 250
    tope = 0.9
    X = lambda i: x0 + (x1 - x0) * i / (len(q) - 1)
    Y = lambda v: y1 - (y1 - y0) * v / tope
    g = [f'<line x1="{x0}" x2="{x1}" y1="{Y(k / 100):.1f}" y2="{Y(k / 100):.1f}" class="rej"/><text x="{x0 - 6}" y="{Y(k / 100) + 4:.1f}" text-anchor="end" class="ej">{k}</text>' for k in range(0, 91, 10)]
    g += [f'<text x="{X(i):.1f}" y="{y1 + 18}" text-anchor="middle" class="ej">{x["q"]}.º</text>' for i, x in enumerate(q)]
    series = [('Participación', 'var(--fg)', [x['part'] for x in q])] + [(nombres.get(c, T.NOMBRE[c]), T.COLOR[c], [x['pct'][c] for x in q]) for c in fams]
    finales = []
    for n, col, vs in series:
        g.append(f'<polyline points="{" ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vs))}" fill="none" stroke="{col}" stroke-width="2.5"{" stroke-dasharray=\"5 3\"" if n == "Participación" else ""}/>')
        finales.append([Y(vs[-1]), n, col])
    finales.sort()
    for i in range(1, len(finales)):
        finales[i][0] = max(finales[i][0], finales[i - 1][0] + 14)
    g += [f'<text x="{x1 + 6}" y="{yy + 4:.1f}" class="lb" fill="{col}">{escape(n.split(" /")[0])}</text>' for yy, n, col in finales]
    return (f'<figure><svg class="graf" viewBox="0 0 {w} {h}" role="img" aria-label="Participación y voto por decil de renta">'
            '<style>.ej{font:12px var(--sans);fill:var(--muted)}.rej{stroke:var(--rule)}.lb{font:600 12px var(--sans)}</style>' + ''.join(g)
            + '</svg><figcaption>Porcentaje por decil de renta (1.º, el 10 % del censo con menos renta; 10.º, el 10 % con más). Participación sobre censo; voto sobre voto válido. '
              f'{cuando}. Fuente: Ministerio del Interior e INE.</figcaption></figure>')


def tema_seccion(resumen):
    ruta = 'elecciones/mapa-electoral-seccion-censal/'
    # Intención de búsqueda: «voto por secciones», «resultados por sección censal», «qué votó mi sección»
    titulo = 'Voto por secciones censales en España: mapa de resultados sección a sección desde 2004'
    desc = ('Mapa del voto por secciones censales: resultados de las generales, municipales y europeas en las 36.462 secciones de España. '
            'Busca tu calle y mira qué votó tu sección, con su renta, edad y población extranjera. Datos abiertos.')
    sec = T.SEC23   # las secciones de 2023, las del mapa en todas las elecciones anteriores al 29N
    cuenta = T.GANA26   # el 29N, en sus propias secciones de 2026: lista a lista y con los empates
    nsec = sec.tract_code.astype(str).str[:5].value_counts()
    grandes = [c for c in nsec.index if c in CIUDADES][:12]
    qs = [('¿Dónde puedo ver el voto por secciones censales?',
           f'En el mapa de la portada de mapaelectoral.es: al acercarte a cualquier municipio aparecen sus secciones sobre el callejero, coloreadas por el partido más votado, '
           f'y al pulsar en una se abre su resultado. Están las {num(len(sec))} secciones de España.'),
          ('¿Cómo sé cuál es mi sección censal?',
           'Escribe tu calle y número en el buscador de esta página: el mapa se acerca a tu portal y marca la sección a la que pertenece. '
           'La sección también figura en la tarjeta censal que envía la Oficina del Censo Electoral antes de cada elección.'),
          ('¿Qué votó mi sección?',
           'Al pulsar en tu sección, su ficha muestra el voto de cada candidatura con su nombre real, el partido más votado y la participación, '
           'y con el selector de elección se ve cómo ha cambiado desde 2004.'),
          ('¿Qué elecciones hay por sección censal?',
           'Las generales al Congreso desde 2004, las municipales desde 2011 y las europeas desde 2004. Las anteriores se ven por municipio: generales desde 1977, municipales desde 1979 y europeas desde 1987.'),
          ('¿Está el voto por secciones del 29N?',
           f'Sí. El mapa tiene el escrutinio provisional del 29 de noviembre de 2026 en las {num(T.NSEC26)} secciones censales con las que se votó, las de 2026, '
           'con el cambio frente a 2023 en cada una. Las elecciones anteriores se ven con las secciones de 2023.'),
          ('¿Se pueden descargar los resultados por sección?',
           f'Sí, en CSV y con licencia <a href="{LICENCIA}">CC BY 4.0</a>, desde la <a href="{RAIZ_REL}generales-2026/metodologia.html#descargas">metodología del mapa</a>.')]
    faq_html, faq_ld = faq(qs)
    h = [cabeza(titulo, desc, ruta, [ld_pagina(titulo, desc, ruta, ESPANA), faq_ld], 2, 'Voto por secciones', imagen_og(ruta))]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Tema · Datos abiertos</p><h1 data-miga="Voto por secciones">Voto por secciones censales: el mapa electoral de España sección a sección</h1>')
    h.append(f'<p class="subtitulo">Resultados de las elecciones en las {num(len(sec))} secciones censales de España, barrio a barrio, cruzados con renta, edad y población extranjera</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    h.append('<style>.buscacalle{display:flex;flex-wrap:wrap;gap:8px;margin:1.2rem 0 1.6rem}.buscacalle input{flex:1 1 16rem;font:inherit;padding:.6rem .8rem;border:1px solid var(--rule);border-radius:6px;background:var(--bg);color:var(--fg)}'
             '.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.buscacalle button{font:600 1rem var(--sans);padding:.6rem 1.1rem;border:0;border-radius:6px;background:var(--fg);color:var(--bg);cursor:pointer}</style>'
             f'<form class="buscacalle" action="{raiz}#mapa" method="get" role="search"><label class="vh" for="q-seccion">Calle y número, municipio</label>'
             '<input id="q-seccion" name="q" required placeholder="Calle Mayor 3, Soria" autocomplete="street-address"><button type="submit">Ver mi sección en el mapa</button></form>')
    h.append(foto_html(ruta, raiz))
    top = cuenta.index[:4]
    _, nom29 = nombres_29n({})
    h.append(f'<p class="resumen">{tipo("Dato")}En las generales del 29 de noviembre de 2026 el PP fue la lista más votada en {num(cuenta.get("PP", 0))} de las {num(T.NSEC26)} secciones censales de España; '
             f'el PSOE, en {num(cuenta.get("PSOE", 0))}. ' + ', '.join(f'{nom29.get(c, T.NOMBRE[c])}, en {num(cuenta[c])}' for c in top if c not in ('PP', 'PSOE', 'EMPATE'))
             + (f'. En {num(cuenta["EMPATE"])} empataron a votos las dos primeras listas' if cuenta.get('EMPATE') else '') + '.</p>')
    h.append(f'<p><a class="vermapa" href="{raiz}">Abrir el mapa electoral calle a calle</a> <a class="vermapa" href="{raiz}generales-2026/metodologia.html#descargas">Descargar los datos</a></p>')
    h.append('<h2>Qué es una sección censal</h2>'
             '<p>Es la unidad más pequeña en la que se organiza el censo electoral: cada municipio se divide en distritos y cada distrito en secciones, de entre unas 500 y 2.500 personas con derecho a voto. '
             'Cada sección vota en sus propias mesas, así que su resultado se conoce, y el INE publica para cada una la renta, la edad media, la población extranjera y, con el censo de 2021, los estudios y el paro. '
             'Por eso la sección es la mejor escala para ver cómo vota un barrio sin bajar a las personas.</p>'
             '<p>Las secciones cambian con el tiempo: se parten cuando crecen y se unen cuando se vacían. El mapa usa las de 2023 y lleva a ellas los resultados desde 2004; el 29N se ve con las de 2026, con las que se votó, y las elecciones anteriores a 2004, por municipio.</p>')
    h.append('<h2>Qué hay en el mapa</h2><ul>'
             '<li>Elecciones al Congreso por sección censal de 2004 al 29N de 2026, y por municipio desde 1977.</li>'
             '<li>Municipales por sección de 2011 a 2023 y europeas por sección de 2004 a 2024.</li>'
             '<li>Para cada sección: participación, voto de cada partido y partido más votado; renta neta por unidad de consumo, población en riesgo de pobreza, edad media y población extranjera (INE, 2023), estudios y paro (Censo 2021).</li>'
             '<li>Gráficos por decil de renta, edad, pobreza y población extranjera.</li></ul>')
    h.append('<h2>Cómo usarlo</h2><ol>'
             '<li>Escribe tu calle y número, o tu municipio, en el buscador del mapa; al acercarte aparecen las secciones sobre el callejero, calle a calle.</li>'
             '<li>Cambia de elección con el selector para ver cómo ha cambiado el voto del barrio.</li>'
             '<li>Pulsa en una sección para ver su ficha: voto por partido con el nombre real de la candidatura (PSC, UPN, En Comú Podem…), renta, edad y población extranjera.</li>'
             f'<li>Para usarlo en otra web, el mapa se puede <a href="{raiz}insertar/">insertar</a> con un iframe.</li></ol>')
    filas = [fila_resumen(f'<a href="../{s}/">{escape(i["nombre"])}</a>', i['r29']) for s, i in resumen.items()]
    h.append('<h2>Por comunidad y provincia</h2>' + tabla('Generales del 29N de 2026 por comunidad autónoma', ['Comunidad', 'Participación', 'Más votado', 'Segundo'], filas)
             + '<p>Cada comunidad tiene su página con sus provincias, la serie desde 1977 y el voto por renta de sus secciones: <a href="../">elecciones por comunidad y provincia</a>.</p>')
    h.append('<h2>Voto por secciones en las grandes ciudades</h2>'
             + p_('Dato', 'Cada municipio tiene su ficha con el resultado de las generales y el voto de sus secciones censales. Estas son las ciudades con más secciones:')
             + tabla('Ciudades con más secciones censales', ['Ciudad', 'Secciones'],
                     [[f'<a href="{raiz}{CIUDADES[c]}">{escape(_nom(c))}</a>', num(nsec[c])] for c in grandes], num_desde=1)
             + f'<p class="leyenda">Todos los municipios, en el <a href="{raiz}municipio/">índice de municipios</a>; los barrios de las grandes ciudades, en el <a href="{raiz}municipio/barrios/">índice de barrios</a>.</p>')
    h.append('<h2>Piezas hechas con las secciones censales</h2>' + lista_piezas(TEMA_SECCION, 2)
             + f'<ul class="sigue"><li><a href="../voto-y-renta-por-barrios/"><span class="kicker">Tema</span><b>Voto y renta por barrios: cómo vota cada sección según su renta</b></a></li>'
               f'<li><a href="{raiz}abstencion.html"><span class="kicker">Reportaje</span><b>¿Quién no vota en Cataluña? La abstención en las 5.115 secciones censales catalanas</b></a></li></ul>')
    h.append(faq_html)
    h.append('<h2>Datos abiertos</h2>'
             f'<p>Todas las tablas se descargan en CSV con licencia <a href="{LICENCIA}">CC BY 4.0</a>: se pueden reutilizar citando la fuente. '
             f'Columnas, fuentes y límites, en la <a href="{raiz}generales-2026/metodologia.html">metodología del mapa</a>; el código está en <a href="{atlas.REPO}">GitHub</a>.</p>')
    h.append(bloque_metodo())
    h.append(PIE)
    return ruta, ''.join(h)


# ---------- páginas de entrada por intención de búsqueda ----------
def slugs_actualidad():
    return sorted(p.parent.name for p in (ROOT / 'actualidad').glob('*/index.html'))


def faq(qs):
    """Bloque visible de preguntas frecuentes y su FAQPage."""
    html_ = '<h2>Preguntas frecuentes</h2><div class="faq">' + ''.join(f'<h3>{escape(q)}</h3><p>{a}</p>' for q, a in qs) + '</div>'
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage',
          'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', a)}} for q, a in qs]}
    return html_, ld


def r_prov(p, y=None):
    return T.resultado(T.MUN[T.MUN.prov == p], y or T.ULTIMA)


BOE_29N = 'https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-20742'
# Ilustración de cabecera de cada página de entrada (collages con IA de Nacho; los mapas y gráficos, nunca)
FOTOS = {
    'elecciones/que-voto-tu-calle/': ('barrios-generica.jpg',
                                     'Bloques de pisos y casas bajas en una calle de barrio, con una urna en medio: un collage.'),
    'elecciones/elecciones-29n-2026/': ('congreso-urna-calendario-29n.jpg',
                                       'El hemiciclo del Congreso, una urna con papeletas y un calendario con el 29 marcado: un collage.'),
    'elecciones/participacion-electoral-por-barrio/': ('colegio-electoral-cola-y-bloques.jpg',
                                                       'Una cola a la puerta de un colegio electoral y, enfrente, bloques de pisos de un barrio: un collage.'),
    'elecciones/resultados-elecciones-por-municipio/': ('libros-plazas-y-arquitectura-de-espana.jpg',
                                                        'Libros, plazas y arquitectura de pueblos y ciudades de España: un collage.'),
    'elecciones/censo-electoral-2026/': ('listas-censo-sobre-pasaporte.jpg',
                                         'Listas del censo con los nombres tapados, un sobre, un pasaporte, el mapa de España y el Congreso: un collage.'),
    'elecciones/voto-y-renta-por-barrios/': ('urna-entre-bloques-y-chalets.jpg',
                                             'Una urna entre bloques de pisos humildes y chalés con jardín, y monedas y billetes al pie: un collage.'),
    'elecciones/mapa-electoral-seccion-censal/': ('plano-secciones-lupa.jpg',
                                                  'Un plano de calles dividido en teselas de colores y una lupa sobre una de ellas: un collage.'),
}
# Escala neutra para la participación (no es de ningún partido)
RAMPA_PART = [(0.60, '#e9eef2', 'menos del 60 %'), (0.65, '#c3d2dc', '60-65 %'), (0.70, '#93aec0', '65-70 %'),
              (0.75, '#6489a3', '70-75 %'), (0.80, '#3d6683', '75-80 %'), (9, '#1f4560', '80 % o más')]


def color_part(v):
    return next(c for tope, c, _ in RAMPA_PART if v < tope)


def foto_html(ruta, raiz):
    if ruta not in FOTOS:
        return ''
    f, alt = FOTOS[ruta]
    return (f'<figure class="foto"><img src="{raiz}img/elecciones/{f}" alt="{escape(alt)}" width="1280" height="720" loading="eager">'
            f'<figcaption>{escape(alt)} Ilustración generada con IA para Mapa Electoral. <a href="{raiz}atlas/politica-editorial/#ia">Uso de IA</a>.</figcaption></figure>')


def imagen_og(ruta):
    return f'img/elecciones/{FOTOS[ruta][0]}' if ruta in FOTOS else None


def svg_fichero(nombre, svg):
    """Guarda un mapa grande como fichero aparte (se carga con <img> y pesa menos en la página)."""
    d = OUT / 'img'
    d.mkdir(exist_ok=True)
    (d / nombre).write_text(svg, encoding='utf-8')
    return f'../img/{nombre}'


def figura(svg_o_img, pie, items=None):
    return f'<figure>{svg_o_img}{MS.leyenda(items) if items else ""}<figcaption>{pie}</figcaption></figure>'


def leyenda_partidos(cods, nombres=None):
    orden = [c for c in T.FAM + ['EMPATE'] if c in set(cods)]
    return [(T.COLOR[c], (nombres or {}).get(c, T.NOMBRE[c]) if c != 'EMPATE' else 'Empate a votos') for c in orden]


SIS = json.loads((ROOT / 'actualidad' / 'src' / 'sistema' / 'cifras.json').read_text(encoding='utf-8'))['2023_07']   # escaños de 2023 (actualidad/src/sistema/calcular.py)
R26 = json.loads((ROOT / 'actualidad' / 'src' / 'sistema' / 'cifras.json').read_text(encoding='utf-8'))['votos_2023_reparto_2026']


def diputados_por_provincia():
    grupos = {}
    for p, n in ESCANOS_2026.items():
        grupos.setdefault(n, []).append(PROV_NOMBRE[p])
    y = lambda v: v[0] if len(v) == 1 else ', '.join(v[:-1]) + ' y ' + v[-1]
    return '; '.join(f'{y(sorted(v, key=slug))}, {n}' for n, v in sorted(grupos.items(), reverse=True)) + '.'


def tema_29n(resumen):
    ruta = 'elecciones/elecciones-29n-2026/'
    titulo = 'Elecciones 29N 2026: mapa, quién ganó, escaños por provincia y por partido y cambio frente a 2023'   # Nacho, 14-12 (tarjeta)
    desc = ('El PP ganó las elecciones generales del 29 de noviembre de 2026 con 134 diputados, por delante del PSOE (116) y Vox (52). '
            'Los 350 escaños provincia a provincia y partido a partido, cuántos votos costó cada uno y mapas del 29N frente a 2023.')
    R = r29()
    W = R.W
    Y = T.Y29N

    def por_familia(c):
        v, e = {}, {}
        for sig, vv, ee in c:
            f = R.familia(sig)
            v[f] = v.get(f, 0) + vv
            e[f] = e.get(f, 0) + ee
        return v, e
    to = W['ambitos']['TO']
    v26, e26 = por_familia(to['c'])
    val26 = sum(v26.values()) + to['bl']
    nomf = lambda f: R.NOMBRE.get(f, f)
    orden26 = sorted(v26, key=lambda f: (-e26[f], -v26[f]))
    con_esc = [f for f in orden26 if e26[f]]
    esc23 = {x['partido']: x['escanos'] for x in SIS['partidos']}
    vot23 = {x['partido']: x['votos'] for x in SIS['partidos']}
    pct23 = {x['partido']: x['pct'] for x in SIS['partidos']}
    N23 = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'FA': 'Sumar', 'ERC': 'ERC', 'JUNTS': 'Junts', 'BILDU': 'EH Bildu', 'PNV': 'PNV', 'BNG': 'BNG', 'CC': 'CC'}
    E26P = {p: por_familia(W['ambitos']['PR'][p]['c'])[1] for p in ESCANOS_2026}
    assert sum(e26.values()) == 350 and all(sum(d.values()) == ESCANOS_2026[p] for p, d in E26P.items())
    pp, ps, vx = e26['PP'], e26['PSOE'], e26['VOX']
    pcf = lambda f: v26[f] / val26
    e = T.ESPANA
    e29 = T.ESPANA29
    vpe26 = {f: v26[f] / e26[f] for f in con_esc}
    qs = [('¿Cuándo fueron las elecciones generales de 2026?',
           f'El domingo 29 de noviembre de 2026. Las convocó el <a href="{BOE_29N}">Real Decreto 806/2026</a>, publicado en el BOE el 6 de octubre, que disolvió el Congreso y el Senado elegidos el 23 de julio de 2023.'),
          ('¿Quién ganó las elecciones del 29N?',
           f'El PP, con el {pct(pcf("PP"))} del voto válido y {pp} diputados, según el escrutinio provisional del Ministerio del Interior. '
           f'El PSOE quedó segundo, con el {pct(pcf("PSOE"))} y {ps}, y Vox tercero, con el {pct(pcf("VOX"))} y {vx}.'),
          ('¿Cuántos diputados sacó cada partido?',
           '; '.join(f'{nomf(f)}, {e26[f]}' for f in con_esc) + '. Son los escaños del escrutinio provisional, sin el voto desde el extranjero; '
           'son definitivos cuando las juntas electorales proclaman a los electos.'),
          ('¿Cuántos diputados elige cada provincia?',
           'De mayor a menor: ' + diputados_por_provincia() + ' Respecto a 2023, Madrid pasó de 37 a 38 y Cádiz de 9 a 8.'),
          ('¿Cuántos escaños sacó Podemos?',
           f'Ninguno con sus siglas: la lista de Podemos sumó {num(v26.get("PODEMOS", 0))} votos en toda España. En la Comunitat Valenciana, Podem fue dentro de la coalición de Compromís, '
           'que se cuenta aquí con el Frente Amplio.'),
          ('¿Cuántos escaños hacen falta para la mayoría absoluta?',
           f'176 de 350. Ningún partido la alcanzó: el PP sacó {pp} y el PSOE {ps}. PP y Vox suman {pp + vx}, contando los dos diputados de la lista conjunta de UPN y PP en Navarra.'),
          ('¿Cuántos votos hicieron falta para un escaño?',
           f'Depende de la provincia y del partido. El 29N cada diputado le costó al PP {num(round(vpe26["PP"]))} votos de media, al PSOE {num(round(vpe26["PSOE"]))}, a Vox {num(round(vpe26["VOX"]))} '
           f'y al Frente Amplio {num(round(vpe26["FA"]))}; los partidos que concentran su voto en pocas provincias, como Junts ({num(round(vpe26["JUNTS"]))}) o el PNV ({num(round(vpe26["PNV"]))}), necesitan menos. '
           'La ley D\'Hondt reparte los escaños de cada provincia por separado, y solo cuentan las candidaturas que superan el 3 % del voto válido en esa provincia.'),
          ('¿Cuántos senadores elige cada provincia?',
           'Cuatro en cada provincia; tres en Gran Canaria, Mallorca y Tenerife; uno en Ibiza-Formentera, Menorca, Fuerteventura, La Gomera, El Hierro, Lanzarote y La Palma, y dos en Ceuta y en Melilla.'),
          ('¿Cuándo se constituyen las nuevas Cortes?',
           'El 23 de diciembre de 2026, a las diez de la mañana, según el decreto de convocatoria.'),
          ('¿Dónde puedo ver cómo votó mi barrio el 29N?',
           'En el mapa de Mapa Electoral: escribe tu calle y número en el buscador y pulsa en tu sección censal.')]
    faq_html, faq_ld = faq(qs)
    ld = ld_pagina(titulo, desc, ruta, ESPANA)
    act = ld['dateModified'] = LASTMOD[ruta] = ACT_29N
    h = [cabeza(titulo, desc, ruta, [ld, faq_ld], 2, 'Elecciones 29N 2026', imagen_og(ruta))]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Elecciones generales · 29 de noviembre de 2026</p><h1 data-miga="Elecciones 29N 2026">Elecciones generales del 29N de 2026</h1>')
    h.append('<p class="subtitulo">Quién ganó, cuántos diputados sacó cada partido en cada provincia y qué cambió frente a 2023</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{act}">{fecha(act)}</time></p>')
    h.append(foto_html(ruta, raiz))
    dp = round(e29['part'] * 1000) - round(e['part'] * 1000)
    h.append(f'<p class="resumen">{tipo("Dato")}El PP ganó las elecciones generales del domingo 29 de noviembre de 2026 con el {pct(pcf("PP"))} del voto válido y {pp} diputados, '
             f'por delante del PSOE ({pct(pcf("PSOE"))} y {ps}) y de Vox ({pct(pcf("VOX"))} y {vx}). Ningún partido llegó a la mayoría absoluta, 176; PP y Vox suman {pp + vx}. '
             f'Votó el {pct(e29["part"])} del censo residente, {puntos(abs(dp) / 1000)} puntos {"más" if dp > 0 else "menos"} que en 2023. '
             'Escrutinio provisional del Ministerio del Interior, sin el voto desde el extranjero.</p>')
    h.append(f'<p><a class="vermapa" href="{raiz}">Abrir el mapa electoral calle a calle</a> <a class="vermapa" href="../resultados-elecciones-generales-2026/">Resultados completos del 29N</a></p>')
    h.append('<p>Fueron las decimoséptimas elecciones generales desde 1977 y las primeras desde las del 23 de julio de 2023. '
             'Esta página reúne el calendario, el reparto de escaños provincia a provincia y partido a partido y lo que cambió frente a 2023. '
             'Cada provincia, comunidad y municipio de más de 1.000 habitantes tiene su propia página con el resultado del 29N y la serie desde 1977.</p>')
    h.append('<h2>Calendario</h2><ul>'
             '<li><b>6 de octubre</b>: el BOE publicó la disolución de las Cortes y la convocatoria.</li>'
             '<li><b>13 al 27 de noviembre</b>: campaña electoral.</li>'
             '<li><b>19 de noviembre</b>: último día para pedir el voto por correo.</li>'
             '<li><b>29 de noviembre</b>: jornada electoral.</li>'
             '<li><b>23 de diciembre</b>, a las 10.00: sesiones constitutivas del Congreso y del Senado.</li></ul>'
             + p_('Dato', f'Fuente: <a href="{BOE_29N}">Real Decreto 806/2026, de 5 de octubre</a>.'))
    # partidos
    filas = []
    for f in con_esc:
        n23 = N23.get(f)
        filas.append([escape(nomf(f)), num(v26[f]), pct(pcf(f)), str(e26[f]), str(esc23.get(n23, 0)) if n23 else '—'])
    h.append('<h2 id="partidos">Cuántos diputados sacó cada partido</h2>'
             + p_('Dato', f'El PP pasó de {esc23["PP"]} diputados en 2023 a {pp} el 29N y el PSOE, de {esc23["PSOE"]} a {ps}; Vox subió de {esc23["Vox"]} a {vx}. '
                  f'El Frente Amplio, con las listas de Comuns y Compromís, sacó {e26["FA"]}, frente a los {esc23["Sumar"]} de Sumar en 2023, que entonces incluía a Podemos. '
                  'La mayoría absoluta está en 176.')
             + tabla('Votos y escaños de cada partido en las generales del 29N de 2026 y escaños en 2023',
                     ['Partido', 'Votos', '% del voto válido', 'Escaños 2026', 'Escaños 2023'], filas)
             + f'<p class="leyenda">Escrutinio provisional del Ministerio del Interior, sin el voto desde el extranjero (CERA); los escaños son definitivos cuando las juntas electorales proclaman a los electos. '
               f'El PP incluye la lista conjunta de UPN y PP en Navarra; en 2023 UPN fue por separado y sacó {esc23.get("UPN", 0)} diputado. Frente Amplio en 2026 frente a Sumar en 2023. '
               f'Lista a lista y con los 350 diputados, en <a href="../resultados-elecciones-generales-2026/">los resultados del 29N</a>.</p>'
             f'<p><a href="{raiz}encuestas/simulador-pactos/">¿Quién puede gobernar tras el 29N? Prueba los pactos en el simulador: qué partidos suman 176 →</a></p>')
    # provincias
    rp = {p: r_prov(p, Y) for p in ESCANOS_2026}
    rp23 = {p: r_prov(p) for p in ESCANOS_2026}
    gp = {p: T.ganador(r) for p, r in rp.items()}
    gp23 = {p: T.ganador(r) for p, r in rp23.items()}
    epd = {p: rp[p]['censo'] / ESCANOS_2026[p] for p in ESCANOS_2026}   # electores residentes por diputado
    filas = []
    for p in sorted(ESCANOS_2026, key=lambda p: (-ESCANOS_2026[p], PROV_NOMBRE[p])):
        d = ESCANOS_2026[p] - ESCANOS_2023[p]
        e23 = SIS['provincias'][p]['esc']
        filas.append([f'<a href="../../{ruta_provincia(p)}">{escape(PROV_NOMBRE[p])}</a>', str(ESCANOS_2026[p]) + (f' ({d:+d})'.replace('-', '−') if d else ''),
                      ' · '.join(f'{escape(nomf(k))} {v}' for k, v in sorted(E26P[p].items(), key=lambda kv: -kv[1]) if v),
                      ' · '.join(f'{escape({"CC": "Coalición Canaria"}.get(k, k))} {v}' for k, v in sorted(e23.items(), key=lambda kv: -kv[1])),
                      pct(rp[p]['part'])])
    h.append('<h2 id="escanos">Escaños por provincia: cuántos diputados sacó cada partido en cada una</h2>'
             + p_('Dato', 'Las 52 circunscripciones eligen, de mayor a menor: ' + diputados_por_provincia())
             + p_('Dato', 'En la tabla, diputados que elige cada circunscripción (entre paréntesis, el cambio frente a 2023), cómo se repartieron el 29N y en 2023, y participación del censo residente el 29N. '
                  'Cada provincia enlaza a su página, con el voto por municipio y la serie desde 1977.')
             + tabla('Escaños por circunscripción en las generales del 29N de 2026 y de 2023', ['Provincia', 'Diputados', 'Reparto 29N', 'Reparto 2023', 'Participación 29N'], filas)
             + '<p class="leyenda">Escrutinio provisional, sin voto desde el extranjero. Fuente: Ministerio del Interior.</p>')
    cuenta = {}
    for g in gp.values():
        cuenta[g] = cuenta.get(g, 0) + 1
    orden = sorted(cuenta, key=lambda c: -cuenta[c])
    h.append('<h2 id="mapa">Mapa de diputados por provincia y partido más votado el 29N</h2>'
             + p_('Dato', 'El 29N el PP fue la lista más votada en ' + num(cuenta.get('PP', 0)) + ' de las 52 circunscripciones; '
                  + '; '.join(f'{T.NOMBRE[c]}, en {num(cuenta[c])}' for c in orden if c != 'PP') + '. '
                  'El número de cada provincia es el de diputados que elige.')
             + figura(MS.mapa({p: T.COLOR[g] for p, g in gp.items()}, 'Partido más votado en cada provincia en las generales del 29N de 2026 y diputados que elige',
                              etiquetas=ESCANOS_2026),
                      'Partido más votado en cada provincia en las generales del 29 de noviembre de 2026 (escrutinio provisional, sin voto desde el extranjero) y diputados que elige cada una. '
                      'Canarias, en el recuadro. Fuente: Ministerio del Interior.', leyenda_partidos(gp.values())))
    cambian = [p for p in ESCANOS_2026 if gp23[p] != gp[p]]
    if cambian:
        h.append(p_('Dato', f'Frente a 2023, cambió el partido más votado en {num(len(cambian))} provincias: '
                    + ', '.join(f'<a href="../../{ruta_provincia(p)}">{escape(PROV_NOMBRE[p])}</a> ({T.NOMBRE[gp23[p]]} → {T.NOMBRE[gp[p]]})' for p in sorted(cambian, key=lambda p: PROV_NOMBRE[p])) + '.'))
    else:
        h.append(p_('Dato', 'En ninguna provincia cambió el partido más votado frente a 2023.'))
    mn, mx = min(epd, key=epd.get), max(epd, key=epd.get)
    h.append('<h2 id="votos-escano">Cuántos votos fueron un escaño</h2>'
             + p_('Dato', 'No hay una cifra fija: cada provincia reparte sus diputados por separado con la regla D\'Hondt. El 29N, de media, cada escaño costó '
                  + '; '.join(f'{num(round(vpe26[k]))} votos al {nomf(k)}' if k in ('PP', 'PSOE') else f'{num(round(vpe26[k]))} a {nomf(k)}'
                              for k in ('PP', 'PSOE', 'VOX', 'FA', 'ERC', 'JUNTS', 'BILDU', 'PNV') if k in vpe26) + '. '
                  'Los partidos grandes y los que concentran su voto en pocas provincias pagan menos por escaño; los que quedan terceros o cuartos en provincias pequeñas pierden muchos votos sin representación.')
             + p_('Dato', f'Con el censo residente del 29N, en {escape(PROV_NOMBRE[mn])} hubo un diputado por cada {num(round(epd[mn], -2))} electores, y en {escape(PROV_NOMBRE[mx])}, '
                  f'uno por cada {num(round(epd[mx], -2))}: {str(round(epd[mx] / epd[mn], 1)).replace(".", ",")} veces más. La ley electoral da a cada provincia un mínimo de dos diputados y reparte el resto por población, '
                  'así que las provincias pequeñas eligen más diputados por elector.')
             + f'<p>Cuánto costó cada escaño en 2023, provincia a provincia, está en <a href="{raiz}actualidad/precio-del-escano-29n/">el precio del escaño</a>.</p>')
    gm = T.MUN.set_index('mun_code')[f'{Y}_gana'].dropna()
    img = svg_fichero('ganador-municipios-2026.svg', MS.mapa({c: T.COLOR[v] for c, v in gm.items() if v in T.COLOR},
                                                            'Partido más votado en cada municipio en las generales del 29N de 2026', 'mun', xmlns=True))
    h.append('<h2>Municipio a municipio</h2>'
             + p_('Dato', f'Por municipios, el mapa del 29N es más variado que el de provincias: el PP fue el más votado en {num((gm == "PP").sum())} de los {num(len(gm))} municipios '
                  f'y el PSOE en {num((gm == "PSOE").sum())}.')
             + figura(f'<img class="mapa" src="{img}" alt="Mapa de España con el partido más votado en cada uno de sus {num(len(gm))} municipios en las generales del 29N de 2026" width="800" loading="lazy">',
                      f'Partido más votado en cada municipio en las generales del 29N de 2026. Más detalle, en <a href="../resultados-elecciones-por-municipio/">resultados por municipio</a>. Fuente: Ministerio del Interior.',
                      leyenda_partidos(gm.unique())))
    filas = [fila_resumen(f'<a href="../{s}/">{escape(i["nombre"])}</a>', i['r29']) for s, i in resumen.items()]
    h.append('<h2>Por comunidad autónoma</h2>' + tabla('Generales del 29N de 2026 por comunidad autónoma', ['Comunidad', 'Participación', 'Más votado', 'Segundo'], filas))
    h.append(faq_html)
    h.append('<h2>Piezas sobre el 29N</h2>' + lista_piezas([s for s in slugs_actualidad() if es_29n(s)], 2))
    h.append('<h2>Más datos</h2><ul><li><a href="../resultados-elecciones-generales-2026/">Resultados de las elecciones generales de 2026: el 29N y 2023</a></li>'
             '<li><a href="../censo-electoral-2026/">Censo electoral de 2026 por provincia y municipio</a></li>'
             '<li><a href="../participacion-electoral-por-barrio/">Participación electoral por barrio</a></li>'
             '<li><a href="../resultados-elecciones-por-municipio/">Resultados de las elecciones por municipio desde 1977</a></li>'
             '<li><a href="../mapa-electoral-seccion-censal/">Mapa electoral de España por sección censal</a></li>'
             '<li><a href="../voto-y-renta-por-barrios/">Voto y renta por barrios</a></li></ul>')
    h.append(bloque_metodo(ACT_29N))
    h.append(PIE)
    return ruta, ''.join(h)


def tema_participacion(resumen):
    ruta = 'elecciones/participacion-electoral-por-barrio/'
    titulo = 'Participación electoral por barrio: dónde se vota más y dónde menos en España, sección a sección'
    desc = ('Participación en las generales en las 36.000 secciones censales de España: mapas por provincia y municipio, los barrios que más y menos votan, '
            'la brecha por renta, las provincias y ciudades con más y menos participación y su evolución desde 1977.')
    sec = T.SEC26[T.SEC26.censo > 0].copy()   # las secciones del 29N tal como votaron
    sec['p'] = sec.votantes / sec.censo
    q10 = T.por_renta(T.SEC, 10)
    q23 = T.por_renta(T.SEC23, 10)
    serie_esp = {y: T.resultado(T.MUN, y)['part'] for y in T.GENERALES29}
    h = [cabeza(titulo, desc, ruta, ld_pagina(titulo, desc, ruta, ESPANA), 2, 'Participación por barrio', imagen_og(ruta))]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Tema · Generales 1977-2026</p><h1 data-miga="Participación por barrio">Participación electoral por barrio</h1>')
    h.append('<p class="subtitulo">Cuánta gente vota en cada sección censal de España, de qué depende y cómo ha cambiado desde 1977</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    h.append(foto_html(ruta, raiz))
    bajo, alto = (sec.p < 0.5).sum(), (sec.p >= 0.8).sum()
    h.append(f'<p class="resumen">{tipo("Dato")}En las generales del 29 de noviembre de 2026 votó el {pct(T.ESPANA29["part"])} del censo residente en España, frente al {pct(T.ESPANA["part"])} de 2023. '
             f'Por secciones censales: en {num(bajo)} de las {num(len(sec))} secciones censales votó menos de la mitad del censo, y en {num(alto)} votó el 80 % o más. '
             f'En el 10 % del censo que vive en los barrios con menos renta votó el {pct(q10[0]["part"])}; en el 10 % con más renta, el {pct(q10[-1]["part"])}.</p>')
    h.append(f'<p><a class="vermapa" href="{raiz}">Ver la participación de tu barrio en el mapa</a></p>')
    h.append('<p>Busca tu calle en el mapa y pulsa en tu sección: la ficha da la participación de cada elección desde 2004 junto a la renta, la edad y la población extranjera del barrio. '
             'La participación se calcula sobre el censo de residentes en España; el voto desde el extranjero (CERA) no se asigna a ninguna sección, '
             'por eso las cifras de esta página son algo más altas que las oficiales, que lo incluyen.</p>')
    rp = {p: r_prov(p, T.Y29N) for p in PROV_NOMBRE}
    bajas = sorted(rp, key=lambda p: rp[p]['part'])[:5]
    h.append('<h2>El mapa de la participación</h2>'
             + p_('Dato', 'Participación en las generales del 29N de 2026 por provincia. Donde menos se votó: ' + ', '.join(f'{escape(PROV_NOMBRE[p])} ({pct(rp[p]["part"])})' for p in bajas) + '.')
             + figura(MS.mapa({p: color_part(r['part']) for p, r in rp.items()}, 'Participación por provincia en las generales del 29N de 2026',
                              etiquetas={p: f'{r["part"] * 100:.0f}' for p, r in rp.items()}),
                      'Participación del censo residente por provincia, generales del 29 de noviembre de 2026 (escrutinio provisional). Fuente: Ministerio del Interior.',
                      [(c, t) for _, c, t in RAMPA_PART]))
    pm = T.MUN.set_index('mun_code')
    pm = (pm[f'{T.Y29N}_votantes'] / pm[f'{T.Y29N}_censo']).dropna()
    img = svg_fichero('participacion-municipios-2026.svg', MS.mapa({c: color_part(v) for c, v in pm.items()},
                                                                   'Participación por municipio en las generales del 29N de 2026', 'mun', xmlns=True))
    h.append(figura(f'<img class="mapa" src="{img}" alt="Mapa de España con la participación de cada municipio en las generales del 29N de 2026" width="800" loading="lazy">',
                    'Participación del censo residente en cada municipio, generales del 29N de 2026 (escrutinio provisional). Fuente: Ministerio del Interior.', [(c, t) for _, c, t in RAMPA_PART]))
    filas = [[f'{x["q"]}.º', f'{euros(x["desde"])} – {euros(x["hasta"])}', pct(x['part']), pct(y['part'])] for x, y in zip(q10, q23)]
    h.append('<h2>La renta del barrio y la participación</h2>'
             + p_('Patrón', f'De los barrios más pobres a los más ricos, la participación sube en cada escalón: {pct(q10[0]["part"])}, {pct(q10[4]["part"])} en el grupo central y {pct(q10[-1]["part"])} arriba. '
                  'Es una relación entre barrios, no entre personas.')
             + tabla('Participación en las generales del 29N de 2026 y de 2023 por decil de renta de la sección censal (grupos con el mismo censo)', ['Decil', 'Renta por unidad de consumo', '29N 2026', '2023'], filas)
             + '<p class="leyenda">Las secciones del 29N que no existían en 2023 (el 1,4 % del censo) se llevan a las de 2023 de las que salen, en proporción a su censo, para ordenarlas por la renta del INE.</p>'
             + f'<p>Con el voto a cada partido por decil, en <a href="../voto-y-renta-por-barrios/">voto y renta por barrios</a>. La brecha es mayor en las grandes ciudades: '
               f'en Málaga va del 46,7 % al 80,6 %, según <a href="{raiz}actualidad/malaga-barrio-a-barrio-29n/">la pieza de Málaga barrio a barrio</a>.</p>')
    # los barrios que menos votan
    s5 = sec[sec.censo >= 500].sort_values('p')
    nombres = T.MUN.set_index('mun_code').municipio
    def lbar(d):
        out = []
        for tc, mc, v in zip(d.tract_code, d.mun_code, d.p):
            n = escape(nombres.get(mc, mc))
            n = f'<a href="../../{CIUDADES[mc]}">{n}</a>' if mc in CIUDADES else n
            out.append(f'<li>{n}, {distrito_seccion(tc)}: {pct(v)}</li>')
        return '<ul>' + ''.join(out) + '</ul>'
    h.append('<h2>Los barrios que menos y más votan</h2>'
             + p_('Dato', 'Secciones censales con al menos 500 electores y la participación más baja de España en las generales del 29N de 2026, con las secciones con las que se votó. '
                  'Están en ' + y_lista([escape(nombres.get(m, m)) for m in dict.fromkeys(s5.head(10).mun_code)]) + '.')
             + lbar(s5.head(10))
             + p_('Dato', 'Y las diez secciones con al menos 500 electores donde más se votó:') + lbar(s5.tail(10).iloc[::-1])
             + '<p class="leyenda">El número de distrito y sección es el del INE; en el mapa se busca escribiendo la calle o pulsando en el municipio.</p>')
    srt = sorted(rp.items(), key=lambda x: -x[1]['part'])
    li = lambda xs: ', '.join(f'<a href="../../{ruta_provincia(p)}">{escape(PROV_NOMBRE[p])}</a> ({pct(r["part"])})' for p, r in xs)
    h.append('<h2>Provincias que más y menos votan</h2>'
             + p_('Dato', f'Donde más se votó el 29N: {li(srt[:5])}. Donde menos: {li(srt[::-1][:5])}.'))
    d19 = {p: rp[p]['part'] - r_prov(p)['part'] for p in PROV_NOMBRE}   # 29N frente a 2023
    sube = sorted(d19, key=lambda p: -d19[p])
    pp = lambda v: f'{v * 100:+.1f}'.replace('.', ',').replace('-', '−') + ' p.'
    h.append(p_('Dato', 'Entre julio de 2023 y el 29N de 2026, la participación subió en ' + num(sum(1 for v in d19.values() if v > 0)) + ' de las 52 provincias. Donde más subió: '
                + ', '.join(f'{escape(PROV_NOMBRE[p])} ({pp(d19[p])})' for p in sube[:3]) + '; donde menos, '
                + ', '.join(f'{escape(PROV_NOMBRE[p])} ({pp(d19[p])})' for p in sube[::-1][:3]) + '.'))
    pob = T.MUN.set_index('mun_code').poblacion
    m = T.MUN[T.MUN.mun_code.isin([c for c in CIUDADES if pob[c] >= GRANDE]) & T.MUN[f'{T.Y29N}_part'].notna()]
    m = m.assign(pp=m[f'{T.Y29N}_votantes'] / m[f'{T.Y29N}_censo']).sort_values('pp')
    lm = lambda d: ', '.join(f'<a href="../../{CIUDADES[c]}">{escape(n)}</a> ({pct(v)})' for c, n, v in zip(d.mun_code, d.municipio, d.pp))
    h.append('<h2>Ciudades que más y menos votan</h2>'
             + p_('Dato', f'Entre los {num(len(m))} municipios de más de 50.000 habitantes, donde menos se votó el 29N fue en {lm(m.head(5))}; '
                  f'donde más, en {lm(m.tail(5).iloc[::-1])}. Cada ciudad tiene su página con la participación de cada barrio.'))
    filas = [[T.etiqueta(y), pct(serie_esp[y])] for y in T.GENERALES29]
    mx = max(T.GENERALES29, key=lambda y: serie_esp[y]); mn = min(T.GENERALES29, key=lambda y: serie_esp[y])
    h.append('<h2>La participación desde 1977</h2>'
             + p_('Dato', f'Entre los residentes en España, la participación más alta de las 17 generales fue en {T.etiqueta(mx)} ({pct(serie_esp[mx])}) y la más baja en {T.etiqueta(mn)} ({pct(serie_esp[mn])}). '
                  'Contando también el voto desde el extranjero, que aquí no entra, el mínimo oficial es el de noviembre de 2019, con el 66,2 %: '
                  f'<a href="{raiz}actualidad/votar-en-noviembre/">el último noviembre electoral</a>.')
             + tabla('Participación del censo residente en España en las elecciones al Congreso', ['Elección', 'Participación'], filas))
    filas = []
    for s, i in resumen.items():
        filas.append([f'<a href="../{s}/">{escape(i["nombre"])}</a>', pct(i['r29']['part']), pct(i['r']['part'])])
    h.append('<h2>Por comunidad autónoma</h2>' + tabla('Participación del censo residente por comunidad autónoma', ['Comunidad', '29N 2026', '2023'], filas))
    h.append('<h2>Piezas sobre quién vota y quién no</h2>' + lista_piezas(TEMA_PARTICIPACION, 2)
             + f'<ul class="sigue"><li><a href="{raiz}abstencion.html"><span class="kicker">Reportaje</span><b>¿Quién no vota en Cataluña? La abstención en las 5.115 secciones censales catalanas</b></a></li></ul>')
    h.append('<h2>Más datos</h2><ul><li><a href="../elecciones-29n-2026/">Elecciones generales del 29N de 2026</a></li>'
             '<li><a href="../participacion-29n-hora-a-hora/">Participación del 29N hora a hora: los avances de las 14.00 y las 18.00</a></li>'
             '<li><a href="../voto-y-renta-por-barrios/">Voto y renta por barrios</a></li>'
             '<li><a href="../mapa-electoral-seccion-censal/">Mapa electoral de España por sección censal</a></li></ul>')
    h.append(bloque_metodo())
    h.append(PIE)
    return ruta, ''.join(h)


AVANCES = pd.read_csv(ROOT / 'data' / 'censo' / 'avances_participacion.csv', dtype={'mun_code': str})   # src/avances_participacion.py
CANARIAS = ('35', '38')   # una hora menos: el avance «de las 14.00» es allí a las 13.00
RUTA_HORAS = 'elecciones/participacion-29n-hora-a-hora/'


def avances(df):
    """Avances de las 14.00 y las 18.00 y participación final sobre el censo de un conjunto de filas de AVANCES."""
    c = df.censo.sum()
    return {'a14': df.a14.sum() / c, 'a18': df.a18.sum() / c, 'fin': df.votantes.sum() / c, 'censo': c} if c else None


def avances_mun(cod, y='2023_07'):
    d = AVANCES[(AVANCES.mun_code == cod) & (AVANCES.eleccion == y)]
    return avances(d) if len(d) else None


def frase_avances_mun(nombre, cod):
    """Para la ficha del municipio: cómo iba la participación a las 14.00 y a las 18.00 en 2023, frente a España."""
    a, e = avances_mun(cod), avances(AVANCES[AVANCES.eleccion == '2023_07'])
    if not a:
        return ''
    hora = ' (13.00 y 17.00 en Canarias)' if cod[:2] in CANARIAS else ''
    return p_('Dato', f'Para comparar los avances del 29N: en las generales de 2023, a las 14.00 había votado en las mesas el {pct(a["a14"])} del censo de {escape(nombre)} '
              f'y a las 18.00 el {pct(a["a18"])}{hora}; en el conjunto de España, el {pct(e["a14"])} y el {pct(e["a18"])}. Al cierre, con el voto por correo, votó el {pct(a["fin"])}. '
              f'<a href="{RAIZ_REL}{RUTA_HORAS}">La participación hora a hora en toda España</a>.')


def tema_participacion_horas():
    ruta = RUTA_HORAS
    raiz = '../../'
    global RAIZ_REL
    RAIZ_REL = raiz
    A = AVANCES
    S = {y: avances(A[A.eleccion == y]) for y in sorted(A.eleccion.unique())}
    a23, a19 = S['2023_07'], S['2019_11']
    titulo = 'Participación del 29N hora a hora: los avances de las 14.00 y las 18.00, provincia a provincia y municipio a municipio'
    desc = (f'Cuánta gente había votado a las 14.00 y a las 18.00 en cada generales desde 2004: en 2023, el {pct(a23["a14"])} y el {pct(a23["a18"])} del censo; '
            f'en noviembre de 2019, el {pct(a19["a14"])} y el {pct(a19["a18"])}. Por provincia y por municipio, para comparar los avances del 29N.')
    h = [cabeza(titulo, desc, ruta, ld_pagina(titulo, desc, ruta, ESPANA), 2, 'Participación hora a hora', imagen_og('elecciones/participacion-electoral-por-barrio/'))]
    h.append(migas_html([(raiz, 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Elecciones del 29N · Participación</p><h1 data-miga="Participación hora a hora">Participación del 29N hora a hora</h1>')
    h.append('<p class="subtitulo">Los avances de las 14.00 y las 18.00 de cada elección general desde 2004, para saber si el 29N se vota más o menos que otras veces</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACTUALIZADO}">{fecha(ACTUALIZADO)}</time></p>')
    h.append(f'<p class="resumen">{tipo("Dato")}En las generales de julio de 2023, a las 14.00 había votado en las mesas el {pct(a23["a14"])} del censo residente en España y a las 18.00, el {pct(a23["a18"])}. '
             f'Al final votó el {pct(a23["fin"])}. En las últimas generales de noviembre, las de 2019, los avances fueron del {pct(a19["a14"])} y el {pct(a19["a18"])}, y la participación final, del {pct(a19["fin"])}.</p>')
    h.append(p_('Contexto', 'El domingo 29 de noviembre los colegios abren de 9.00 a 20.00. El Ministerio del Interior da dos avances de participación durante el día, con los votantes '
                'que han pasado por las mesas a las 14.00 y a las 18.00, y publica cada uno poco después de esa hora. Esta página se actualizará con los avances del 29N cuando se conozcan.'))
    h.append(p_('Contexto', 'Los avances solo cuentan a quien vota en persona. El voto por correo se suma al final, al abrir las urnas, así que entre las 18.00 y el cierre la participación '
                f'sube más cuando hay mucho voto por correo: en julio de 2023, cuando Correos admitió el récord de 2.471.935 votos, subió {pct(a23["fin"] - a23["a18"])[:-2]} puntos entre las 18.00 y el final; '
                f'en noviembre de 2019, {pct(a19["fin"] - a19["a18"])[:-2]}. Por eso un avance de las 18.00 más bajo no anuncia por sí solo una participación final más baja. '
                f'Más en <a href="{raiz}actualidad/voto-correo-29n/">el voto por correo, provincia a provincia</a>.'))
    filas = [[T.etiqueta(y), pct(S[y]['a14']), pct(S[y]['a18']), pct(S[y]['fin'])] for y in S]
    h.append('<h2>Los avances de cada elección general desde 2004</h2>'
             + p_('Dato', f'La participación a las 14.00 ha ido del {pct(min(s["a14"] for s in S.values()))} al {pct(max(s["a14"] for s in S.values()))} en las ocho generales desde 2004. '
                  f'En las dos de noviembre, 2011 y 2019, el primer avance se quedó en el {pct(S["2011_11"]["a14"])} y el {pct(S["2019_11"]["a14"])}.')
             + tabla('Participación sobre el censo residente en España: avances de las 14.00 y las 18.00 y participación final', ['Elección', '14.00', '18.00', 'Final'], filas))
    # por tamaño de municipio
    pob = T.MUN.set_index('mun_code').poblacion
    cortes = [(0, 1000, 'Menos de 1.000 habitantes'), (1000, 5000, 'De 1.000 a 5.000'), (5000, 20000, 'De 5.000 a 20.000'), (20000, 100000, 'De 20.000 a 100.000'), (100000, 10**9, 'Más de 100.000')]
    filas, tam = [], {}
    for y in ('2019_11', '2023_07'):
        d = A[(A.eleccion == y) & ~A.mun_code.str[:2].isin(CANARIAS)]
        d = d.assign(pob=d.mun_code.map(pob))
        for lo, hi, et in cortes:
            tam[(y, et)] = avances(d[(d.pob >= lo) & (d.pob < hi)])
    for lo, hi, et in cortes:
        a, b = tam[('2019_11', et)], tam[('2023_07', et)]
        filas.append([et, pct(a['a14']), pct(a['a18']), pct(b['a14']), pct(b['a18'])])
    p0, p4 = tam[('2023_07', cortes[0][2])], tam[('2023_07', cortes[-1][2])]
    q0, q4 = tam[('2019_11', cortes[0][2])], tam[('2019_11', cortes[-1][2])]
    h.append('<h2>Pueblos y ciudades: depende de la elección</h2>'
             + p_('Dato', f'En julio de 2023, a las 14.00 ya había votado el {pct(p0["a14"])} del censo en los municipios de menos de 1.000 habitantes y el {pct(p4["a14"])} en los de más de 100.000, sin contar Canarias. '
                  f'En noviembre de 2019 fue al revés: el {pct(q0["a14"])} en los pueblos más pequeños y el {pct(q4["a14"])} en las ciudades más grandes. '
                  'Qué tipo de municipio va por delante a mediodía cambia de una elección a otra, así que un avance alto en un sitio no anticipa por sí solo cómo acabará. '
                  'Es una comparación entre municipios: no dice a qué hora vota cada persona.')
             + tabla('Avances de participación por tamaño del municipio (sin Canarias, que vota con una hora menos)', ['Municipio', '14.00 (2019)', '18.00 (2019)', '14.00 (2023)', '18.00 (2023)'], filas))
    # por provincia
    filas = []
    for p in sorted(PROV_NOMBRE, key=lambda p: slug(PROV_NOMBRE[p])):
        a, b = avances(A[(A.eleccion == '2019_11') & (A.mun_code.str[:2] == p)]), avances(A[(A.eleccion == '2023_07') & (A.mun_code.str[:2] == p)])
        if a and b:
            filas.append([f'<a href="{raiz}{ruta_provincia(p)}">{escape(PROV_NOMBRE[p])}</a>' + (' *' if p in CANARIAS else ''),
                          pct(a['a14']), pct(a['a18']), pct(a['fin']), pct(b['a14']), pct(b['a18']), pct(b['fin'])])
    h.append('<h2>Provincia a provincia</h2>'
             + p_('Dato', 'Avances de participación de las dos últimas generales en cada provincia, sobre el censo residente. El asterisco marca las provincias canarias, donde los avances se toman a las 13.00 y a las 17.00, hora local.')
             + tabla('Avances de participación por provincia en noviembre de 2019 y julio de 2023', ['Provincia', '14.00 (2019)', '18.00 (2019)', 'Final (2019)', '14.00 (2023)', '18.00 (2023)', 'Final (2023)'], filas))
    # ciudades
    d = A[(A.eleccion == '2023_07') & A.mun_code.isin([c for c in CIUDADES if pob.get(c, 0) >= GRANDE]) & ~A.mun_code.str[:2].isin(CANARIAS)]
    d = d.assign(p14=d.a14 / d.censo).sort_values('p14')
    lm = lambda x: ', '.join(f'<a href="{raiz}{CIUDADES[c]}">{escape(_nom(c))}</a> ({pct(v)})' for c, v in zip(x.mun_code, x.p14))
    h.append('<h2>Las ciudades que votan más pronto y más tarde</h2>'
             + p_('Dato', f'Entre los municipios de más de 50.000 habitantes fuera de Canarias, donde más se había votado a las 14.00 en 2023 fue en {lm(d.tail(5).iloc[::-1])}; '
                  f'donde menos, en {lm(d.head(5))}.')
             + '<p>Cada municipio de más de 1.000 habitantes tiene en su página sus avances de 2023, para compararlos con los del 29N. Búscalo en <a href="' + raiz + 'municipio/">el índice de municipios</a>.</p>')
    h.append('<h2>Más datos</h2><ul>'
             '<li><a href="../resultados-elecciones-generales-2026/">Resultados de las elecciones generales de 2026: el 29N y 2023</a></li>'
             '<li><a href="../participacion-electoral-por-barrio/">Participación electoral por barrio, sección a sección</a></li>'
             '<li><a href="../votar-29n/">Dónde y cómo votar el 29N</a></li></ul>')
    h.append('<h2>Método y fuentes</h2>'
             '<p>Los avances salen de los ficheros por mesa del Ministerio del Interior, que dan para cada mesa los votantes del primer y del segundo avance, '
             'leídos por <a href="https://github.com/dadosdelaplace/pollspaindata">pollspaindata</a>. Se suman por municipio y se dividen por el censo de residentes en España; '
             'el voto desde el extranjero (CERA) no entra, así que las cifras pueden diferir hasta en una décima de las que dio Interior aquella noche. '
             'Datos por municipio y elección: <a href="https://github.com/nachotronic/abstencio-catalunya/blob/main/data/censo/avances_participacion.csv">avances_participacion.csv</a> (CC BY 4.0).</p>')
    h.append(PIE)
    return ruta, ''.join(h)


RAMPA_CENSO = [(0.0, '#f2e6dc', 'pierde electores'), (0.02, '#e9eef2', '0-2 %'), (0.04, '#93aec0', '2-4 %'), (9, '#3f6c8c', 'más del 4 %')]
SEGREGADOS = {'48916': '48036'}   # Usansolo se separó de Galdakao después de 2023: se comparan juntos


def tema_censo(resumen):
    ruta = 'elecciones/censo-electoral-2026/'
    c = CENSO.copy()
    c['prov'] = c.index.str[:2]
    c['t23'], c['t26'] = c.cer_2023 + c.cera_2023, c.cer_2026 + c.cera_2026
    cer, cera, total, t23 = censo_29n(c.index)
    d = total - t23
    titulo = f'Censo electoral 2026: {str(round(total / 1e6, 1)).replace(".", ",")} millones de electores para el 29N, provincia a provincia'
    desc = (f'El censo de las elecciones generales del 29 de noviembre de 2026 tiene {num(total)} electores, {num(d)} más que en 2023: '
            f'{num(cer)} viven en España y {num(cera)} en el extranjero. Por provincia, comunidad y municipio, con datos del INE.')
    qs = [('¿Cuántos electores había en España en las elecciones del 29N?',
           f'{num(total)}, según el censo de consulta del INE: {num(cer)} residentes en España y {num(cera)} residentes en el extranjero.'),
          ('¿Cuántos españoles que viven en el extranjero podían votar el 29N?',
           f'{num(cera)}, inscritos en el Censo de Españoles Residentes Ausentes (CERA): {num(c.cera_2026.sum() - c.cera_2023.sum())} más que en 2023. '
           'Votaron desde su país de residencia y su voto se sumó al de la provincia en la que están inscritos.'),
          ('¿Dónde puedo comprobar si estoy en el censo?',
           f'En la <a href="{INE_SEDE}">sede electrónica del INE</a>, con Cl@ve, que muestra tus datos censales, tu colegio y tu mesa, o en el teléfono gratuito {TEL_CENSO}. '
           f'El plazo oficial de consulta y reclamaciones en los ayuntamientos y consulados fue del 12 al 19 de octubre (<a href="{INE_PLAZOS}">INE</a>).'),
          ('¿Cuándo se pudo reclamar el censo del 29N?',
           f'El plazo de reclamaciones del censo de las generales del 29N terminó el 19 de octubre; la Oficina del Censo las resolvió hasta el 22 y las expuso el 23 (<a href="{INE_PLAZOS}">INE</a>).'),
          ('¿Cuándo llegó la tarjeta censal?',
           f'La Oficina del Censo Electoral la envió del 2 al 10 de noviembre, con el colegio y la mesa de cada elector; los cambios los comunicó del 10 al 23 de noviembre (<a href="{INE_PLAZOS}">INE</a>). '
           'No hacía falta llevarla para votar.')]
    faq_html, faq_ld = faq(qs)
    h = [cabeza(titulo, desc, ruta, [ld_pagina(titulo, desc, ruta, ESPANA), faq_ld], 2, 'Censo electoral 2026', imagen_og(ruta))]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Tema · Elecciones generales del 29N</p><h1 data-miga="Censo electoral 2026">Censo electoral de las generales de 2026</h1>')
    h.append('<p class="subtitulo">Cuántos electores podían votar el 29N en cada provincia, comunidad y municipio, y cuánto ha cambiado el censo desde 2023</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    h.append(foto_html(ruta, raiz))
    h.append(f'<p class="resumen">{tipo("Dato")}En las elecciones generales del 29 de noviembre de 2026 había {num(total)} electores, {num(d)} más que en las de julio de 2023 '
             f'({variacion(total, t23)}). {num(cer)} viven en España y {num(cera)} en el extranjero, el {pct(cera / total)} del censo; '
             f'los del extranjero han crecido un {variacion(c.cera_2026.sum(), c.cera_2023.sum())[1:]}, y los residentes, un {variacion(cer, c.cer_2023.sum())[1:]}.</p>')
    h.append(f'<p><a class="vermapa" href="{raiz}">Abrir el mapa electoral calle a calle</a> <a class="vermapa" href="{CENSO_INE}">Datos del INE</a></p>')
    filas_c = [['Consulta del censo en ayuntamientos y consulados', 'del 12 al 19 de octubre'], ['Reclamaciones de inclusión o exclusión', 'del 12 al 19 de octubre'],
               ['Resolución de las reclamaciones', 'del 12 al 22 de octubre'], ['Exposición de las resoluciones', '23 de octubre'],
               ['Envío de la tarjeta censal (colegio y mesa)', 'del 2 al 10 de noviembre'], ['Aviso de cambio de mesa o colegio', 'del 10 al 23 de noviembre']]
    h.append('<h2 id="consultar">Cómo consultar el censo y dónde votas</h2>'
             + p_('Dato', f'En la <a href="{INE_SEDE}">sede electrónica del INE</a> se comprueba con Cl@ve si estás inscrito y en qué colegio y mesa votas; '
                  f'sin Cl@ve, con la provincia, el municipio y la primera letra del primer apellido. La Oficina del Censo atiende dudas en el teléfono gratuito {TEL_CENSO}.')
             + tabla('Plazos del censo electoral para las generales del 29 de noviembre de 2026', ['Trámite', 'Fechas'], filas_c)
             + f'<p class="leyenda">Fuente: <a href="{INE_PLAZOS}">INE, Oficina del Censo Electoral, plazos de interés para los electores</a>. '
               'El censo de cada municipio, con sus mesas, está en su ficha: búscalo en el <a href="../../municipio/">índice de municipios</a>.</p>')
    # provincias
    P = c.groupby('prov')[['cer_2023', 'cera_2023', 'cer_2026', 'cera_2026', 't23', 't26']].sum()
    P['v'] = P.t26 / P.t23 - 1
    P['ce'] = P.cera_2026 / P.t26
    sube, baja = P.v.nlargest(4), P[P.v < 0].v.sort_values()
    lista = lambda ser: ', '.join(f'{escape(PROV_NOMBRE[p])} ({variacion(P.t26[p], P.t23[p])})' for p in ser.index)
    color = lambda v: next(col for tope, col, _ in RAMPA_CENSO if v < tope)
    h.append('<h2>Provincia a provincia</h2>'
             + p_('Dato', f'El censo crece más en {lista(sube)}. '
                  + (f'Solo pierde electores en {num(len(baja))} provincias: {lista(baja)}.' if len(baja) else 'No baja en ninguna provincia.'))
             + figura(MS.mapa({p: color(v) for p, v in P.v.items()}, 'Cambio del censo electoral entre las generales de 2023 y las de 2026, por provincia'),
                      'Variación del número de electores, residentes en España y en el extranjero, entre el censo de 2023 y el de 2026. Canarias, en el recuadro. Fuente: INE.',
                      [(col, et) for _, col, et in RAMPA_CENSO])
             + p_('Dato', 'Donde más pesan los electores que viven en el extranjero es en ' + ', '.join(f'{escape(PROV_NOMBRE[p])} ({pct(P.ce[p])})' for p in P.ce.nlargest(5).index)
                  + '.'))
    filas = [[f'<a href="../../{ruta_provincia(p)}#censo">{escape(PROV_NOMBRE[p])}</a>', num(r.cer_2026), num(r.cera_2026), num(r.t26), variacion(r.t26, r.t23),
              num(round(r.t26 / ESCANOS_2026[p], -2))] for p, r in sorted(P.iterrows(), key=lambda x: -x[1].t26)]
    h.append(tabla('Censo electoral de las generales de 2026 por provincia', ['Provincia', 'Residentes en España', 'En el extranjero', 'Total', 'Cambio desde 2023', 'Electores por diputado'], filas))
    # comunidades
    filas = []
    for slug_c, (nombre, _, provs) in CCAA.items():
        q = P.loc[[p for p in provs if p in P.index]].sum()
        filas.append([f'<a href="../{slug_c}/#censo">{escape(nombre)}</a>', num(q.t26), variacion(q.t26, q.t23)])
    h.append('<h2>Por comunidad autónoma</h2>' + tabla('Censo electoral de las generales de 2026 por comunidad autónoma', ['Comunidad', 'Electores', 'Cambio desde 2023'], filas))
    # municipios
    m = c.rename(index=lambda x: SEGREGADOS.get(x, x)).groupby(level=0)[['t23', 't26']].sum()
    m = m[m.t23 >= 10000]
    m['v'] = m.t26 / m.t23 - 1
    nom = T.MUN.set_index('mun_code').municipio
    enl = lambda x: f'<a href="../../{CIUDADES[x]}#censo">{escape(nom[x])}</a>' if x in CIUDADES else escape(nom.get(x, x))
    fila = lambda x: [enl(x), num(m.t23[x]), num(m.t26[x]), variacion(m.t26[x], m.t23[x])]
    cab = ['Municipio', 'Electores 2023', 'Electores 2026', 'Cambio']
    baja = c[c.t26 < c.t23]
    h.append('<h2>Municipio a municipio</h2>'
             + p_('Dato', f'De los {num(len(c))} municipios, el censo baja en {num(len(baja))}; el {pct((baja.t23 < 1000).mean(), 0)} de ellos tenía menos de 1.000 electores en 2023. '
                  f'Entre los de más de 10.000 electores, el que más crece es {escape(nom[m.v.idxmax()])} ({variacion(m.t26[m.v.idxmax()], m.t23[m.v.idxmax()])}). '
                  'Cada municipio de más de 1.000 habitantes tiene su censo en su propia página.')
             + tabla('Municipios de más de 10.000 electores donde más crece el censo entre 2023 y 2026', cab, [fila(x) for x in m.v.nlargest(10).index])
             + tabla('Municipios de más de 10.000 electores donde más baja el censo entre 2023 y 2026', cab, [fila(x) for x in m.v.nsmallest(10).index])
             + '<p class="leyenda">Galdakao y Usansolo, que se separó de él después de 2023, se comparan juntos.</p>')
    h.append('<p class="leyenda">Fuente: INE, Oficina del Censo Electoral, censo de consulta de las '
             f'<a href="{CENSO_INE}">generales de 2026</a> y de 2023, por municipio. Es el censo que se expone para consultas y reclamaciones antes de la votación; '
             'el definitivo puede variar ligeramente. Electores por diputado: censo total entre los diputados que elige cada provincia el 29N.</p>')
    h.append(faq_html)
    h.append('<h2>Más datos</h2><ul>'
             f'<li><a href="{raiz}actualidad/censo-electoral-desde-1977/">El censo electoral desde 1977</a></li>'
             f'<li><a href="{raiz}actualidad/pensiones-censo-mayores-29n/">Electores de 65 años o más frente a los de 18 a 34, provincia a provincia</a></li>'
             '<li><a href="../elecciones-29n-2026/">Elecciones generales del 29N de 2026: escaños por provincia</a></li>'
             '<li><a href="../participacion-electoral-por-barrio/">Participación electoral por barrio</a></li>'
             '<li><a href="../resultados-elecciones-por-municipio/">Resultados de las elecciones por municipio desde 1977</a></li></ul>')
    h.append(bloque_metodo())
    h.append(PIE)
    return ruta, ''.join(h)


def tema_resultados(resumen):
    """Página fija para «resultados elecciones generales 2026»: hoy, el resultado de 2023 como punto de partida;
    la noche del 29N, el escrutinio en directo (mapa insertado de insertar/, que lee el directo de la portada)."""
    ruta = 'elecciones/resultados-elecciones-generales-2026/'
    # Hasta que se encienda NOCHE_29N no se promete directo: depende del acceso a los datos de Interior (editor, 10-11-2026).
    # «Resultados elecciones generales 2026» delante, que es la búsqueda (Search Console, 16-11-2026); «en directo» solo con datos.
    # Title y description fijos también con NOCHE_29N (Nacho, 18-11-2026: «no cambiaremos urls ni títulos»).
    titulo = 'Resultados elecciones generales 2026 (29N): votos y escaños, y los de 2023 por provincia'
    # Description en pasado tras el 29N (Nacho, 4-12-2026: «Entradilla, texto y description»; el title no se toca)
    desc = ('Resultados de las elecciones generales del 29 de noviembre de 2026: el PP, primero con el 33,0 % y 134 escaños; el PSOE, 28,9 % y 116; Vox, 16,1 % y 52. '
            'Los 350 diputados provincia a provincia y el resultado de 2023.')
    pt = SIS['partidos']
    e = T.ESPANA
    pc = lambda v: f'{v:.1f}'.replace('.', ',') + ' %'   # % de Interior, con el voto CERA, como en la tabla de escaños
    qs = [('¿Cuándo se conocen los resultados de las elecciones del 29N?',
           'Se conocieron la noche del domingo 29 de noviembre de 2026. Los colegios cerraron a las 20.00, hora de cada lugar, y el Ministerio del Interior empezó a publicar el escrutinio provisional a las 21.00, hora peninsular. En esta página están los votos y los escaños de cada candidatura.'),
          ('¿Quién ha ganado las elecciones generales de 2026?',
           'El PP fue el partido más votado el 29 de noviembre de 2026, con el 33,0 % del voto válido y 134 diputados, según el escrutinio provisional del Ministerio del Interior con el 99,99 % escrutado. El PSOE obtuvo 116 y Vox, 52. Ningún partido llegó a la mayoría absoluta, 176 escaños.'),
          ('¿Cómo van los votos el 29N?',
           'El escrutinio provisional del Ministerio del Interior llegó al 99,99 % la madrugada del 30 de noviembre. Esta página recoge los votos, el porcentaje y los escaños de cada candidatura en toda España, y el <a href="../../">mapa</a> los enseña provincia a provincia, municipio a municipio y barrio a barrio. Durante el día hubo dos avances de participación, a las 14.00 y a las 18.00, en <a href="../participacion-29n-hora-a-hora/">la participación hora a hora</a>.'),
          ('¿Cuántos escaños hacen falta para gobernar?',
           'La mayoría absoluta del Congreso es de 176 de los 350 diputados. Es la que necesita un candidato en la primera votación de investidura; en la segunda le basta con más síes que noes.'),
          ('¿Quién ganó las elecciones generales de 2023?',
           f'El PP fue el partido más votado el 23 de julio de 2023, con {num(pt[0]["escanos"])} diputados; el PSOE obtuvo {num(pt[1]["escanos"])}. '
           'Pedro Sánchez (PSOE) fue investido presidente en noviembre de 2023 con el apoyo de Sumar, ERC, Junts, EH Bildu, PNV, BNG y Coalición Canaria.'),
          ('¿A qué hora se supo quién había ganado el 29N?',
           'El Ministerio del Interior empezó a publicar el escrutinio provisional a las 21.00, hora peninsular, y lo llevó al 99,99 % la madrugada del 30 de noviembre. '
           'Durante el día publicó dos avances de participación, a las 14.00 y a las 18.00.'),
          ('¿Cuántos electores podían votar el 29N?',
           f'{num(38728356)}, según el censo de consulta del INE: los residentes en España y los españoles que viven en el extranjero. '
           'Por provincia y municipio, en el <a href="../censo-electoral-2026/">censo electoral de 2026</a>.'),
          ('¿Cómo se reparten los escaños?',
           'En cada provincia, con la regla D\'Hondt entre las candidaturas que superan el 3 % de los votos válidos de esa provincia. Ceuta y Melilla eligen un diputado cada una, '
           'que gana la lista más votada. Cada provincia tiene un mínimo de dos diputados; el resto se reparte por población. '
           'Cuántos diputados elige cada una, en <a href="../elecciones-29n-2026/#escanos">escaños por provincia</a>.'),
          ('¿Qué pasa si ningún partido tiene mayoría absoluta?',
           'El Rey propone un candidato tras consultar a los grupos, y el Congreso vota su investidura: en la primera votación necesita mayoría absoluta (176) y, '
           'en la segunda, más síes que noes. Si en dos meses desde la primera votación ningún candidato es investido, las Cortes se disuelven y se repiten las elecciones '
           '(artículo 99 de la Constitución).'),
          ('¿Cuándo son definitivos los resultados?',
           'Los de la noche electoral son provisionales. El escrutinio general lo hacen las juntas electorales provinciales desde el tercer día después de la votación, '
           'y en él se suma el voto de los españoles que viven en el extranjero, que puede cambiar algún escaño ajustado. Después se proclaman los electos.'),
          ('¿Acertaron las encuestas del 29N?',
           'La ley electoral prohibió publicar o difundir sondeos en los cinco días anteriores a la votación, del martes 24 al sábado 28 de noviembre. '
           f'Qué encuestas se acercaron más al resultado, en <a href="{RAIZ_REL}actualidad/acierto-encuestas-elecciones-generales-29n/">el acierto de las encuestas del 29N</a>. En esta página solo hay resultados oficiales.'),
          ('¿Dónde veo los resultados de mi municipio o de mi barrio?',
           'En el mapa de Mapa Electoral: escribe tu calle y número en el buscador. Cada provincia y cada municipio de más de 1.000 habitantes tiene además su página, '
           'con los resultados desde 1977, enlazada en la tabla de esta página.')]
    faq_html, faq_ld = faq(qs)
    ld = ld_pagina(titulo, desc, ruta, ESPANA)
    act = ld['dateModified'] = max(ACTUALIZADO, ACT_29N)   # 4-12: entradilla, texto, preguntas y description en pasado tras el 29N
    LASTMOD[ruta] = act
    h = [cabeza(titulo, desc, ruta, [ld, faq_ld], 2, 'Resultados 29N', imagen_og(ruta))]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Elecciones generales · 29 de noviembre de 2026</p><h1 data-miga="Resultados 29N">Resultados elecciones generales 2026</h1>')
    h.append('<p class="subtitulo">' + 'Los votos y los escaños del 29N en toda España, los 350 diputados provincia a provincia y el resultado de 2023 para comparar</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{act}">{fecha(act)}</time></p>')
    h.append(foto_html(ruta, raiz))
    h.append(f'<p class="resumen">{tipo("Dato")}En las elecciones generales del domingo 29 de noviembre de 2026, el PP fue el más votado, con el 33,0 % del voto válido y 134 diputados, '
             'según el escrutinio provisional del Ministerio del Interior con el 99,99 % escrutado; el PSOE fue segundo, con el 28,9 % y 116, y Vox tercero, con el 16,1 % y 52. '
             'Ningún partido llegó a la mayoría absoluta, 176 escaños. '
             f'En las generales del 23 de julio de 2023, el PP había sacado el {pc(pt[0]["pct"])} y {num(pt[0]["escanos"])} diputados, '
             f'y el PSOE, el {pc(pt[1]["pct"])} y {num(pt[1]["escanos"])}.</p>')
    # El mapa, encima del escrutinio (Nacho, 29-11 16:46: el de participación de los avances tiene que verse primero)
    h.append('<h2 id="directo">El mapa del 29N</h2>'
             + p_('Dato', 'El mapa enseña los resultados provincia a provincia, municipio a municipio y barrio a barrio. '
                  'Busca tu calle o tu municipio, o elige otra elección en el desplegable.')
             + f'<iframe class="mapa-vivo" src="{raiz}insertar/" title="Mapa electoral de España: resultados por sección censal" loading="lazy" '
               'style="width:100%;height:640px;border:1px solid #ddd;border-radius:6px"></iframe>'
             + f'<p><a class="vermapa" href="{raiz}">Abrir el mapa a pantalla completa</a></p>')
    # Escrutinio de toda España: lo pinta generales-2026/directo-resultados.js con el JSON del directo (sin URL en meta.json, solo el aviso)
    h.append(f'<style>{DIRECTO_CSS}.d-tabla{{width:100%;border-collapse:collapse;font:14px var(--sans);margin:.8em 0}}.d-tabla th,.d-tabla td{{text-align:right;padding:.25em .4em;border-bottom:1px solid var(--line,#ddd)}}'
             '.d-tabla th:first-child,.d-tabla td:first-child{text-align:left}.d-pt{display:inline-block;width:.7em;height:.7em;border-radius:2px;margin-right:.4em;vertical-align:baseline}'
             '.d-vivo{font:700 13px var(--sans);letter-spacing:.04em;text-transform:uppercase;color:#c8102e;margin:.2em 0}.d-punto{display:inline-block;width:.6em;height:.6em;border-radius:50%;background:#c8102e;margin-right:.45em;animation:dlat 1.6s infinite}'
             '@keyframes dlat{50%{opacity:.25}}@media (prefers-reduced-motion:reduce){.d-punto{animation:none}}'
             '.d-h3{font:700 15px var(--sans);margin:1.2em 0 .4em}.d-hitos{list-style:none;padding:0;margin:0;font:14px/1.45 var(--sans)}.d-hitos li{border-left:2px solid var(--line,#ddd);padding:.1em 0 .6em .8em}.d-hitos time{font-weight:700;margin-right:.3em}</style>'
             f'<section class="directo29n" id="directo-esp" data-raiz="{raiz or "./"}" aria-labelledby="escrutinio-29n">'
             '<h2 id="escrutinio-29n">Escrutinio del 29N en España</h2>'
             '<div class="d-aviso">' + p_('Dato', 'Escrutinio provisional del Ministerio del Interior de la noche del 29 de noviembre. El definitivo lo hacen las juntas electorales provinciales, '
                  'que suman el voto de los españoles que viven en el extranjero y pueden cambiar algún escaño ajustado.')
             + f'<p>Más resultados: <a href="#provincias">resultados por provincia</a> · <a href="../resultados-elecciones-por-municipio/">resultados por municipio</a> · '
               f'<a href="{raiz}municipio/">fichas de los municipios</a> · <a href="{raiz}{RUTA_HORAS}">participación hora a hora</a></p></div>'
             '<div class="d-cuerpo" aria-live="polite"></div>'
             f'<script src="{raiz}generales-2026/directo-resultados.js" defer></script></section>')
    # 14-12-2026: sin la tabla de escaños de 2023 (Nacho: que no quede nada en 2023); los del 29N, en el escrutinio de arriba y en el tema del 29N
    h.append(f'<p id="escanos">Los escaños del 29N partido a partido y provincia a provincia, con el cambio frente a 2023: <a href="../elecciones-29n-2026/">elecciones del 29N de 2026</a>.</p>'
            f'<p><a href="{raiz}encuestas/simulador-pactos/">¿Quién puede gobernar? Prueba los pactos en el simulador: qué partidos suman 176 →</a></p>'
            f'<p><a href="{raiz}listas-electorales-29n/">Listas electorales del 29N: los candidatos de cada partido en las 52 provincias →</a></p>'
            f'<p><a href="{raiz}listas-electorales-29n/mi-diputado/">¿Quién es mi diputado? Búscalo por código postal o municipio, con los candidatos del 29N que tienen opciones →</a></p>')
    h.append(bloque_resultado('España', T.ESPANA29, r0=T.ESPANA, h2='Voto por partido el 29N y cambio frente a 2023', enlace=False))
    rp = {p: r_prov(p, T.Y29N) for p in ESCANOS_2026}
    gp = {p: T.ganador(r) for p, r in rp.items()}
    R29 = r29()
    nomf = lambda f: R29.NOMBRE.get(f, f)
    filas = []
    for p in sorted(ESCANOS_2026, key=lambda p: PROV_NOMBRE[p]):
        r = rp[p]
        e26 = {}
        for sig, vv, ee in R29.W['ambitos']['PR'][p]['c']:
            if ee:
                e26[R29.familia(sig)] = e26.get(R29.familia(sig), 0) + ee
        orden = sorted((c for c in T.FAM if c != 'OTROS'), key=lambda c: -(r['pct'][c] or 0))
        esc = SIS['provincias'][p]['esc']
        filas.append([f'<a href="../../{ruta_provincia(p)}">{escape(PROV_NOMBRE[p])}</a>', str(ESCANOS_2026[p]),
                      f'{escape(T.NOMBRE[orden[0]])} {pct(r["pct"][orden[0]])}', f'{escape(T.NOMBRE[orden[1]])} {pct(r["pct"][orden[1]])}',
                      ' · '.join(f'{escape(nomf(k))} {v}' for k, v in sorted(e26.items(), key=lambda kv: -kv[1])),
                      ' · '.join(f'{escape(k)} {v}' for k, v in sorted(esc.items(), key=lambda kv: -kv[1])), pct(r['part'])])
    h.append('<h2 id="provincias">Resultados por provincia</h2>'
             + p_('Dato', 'Partido más votado, segundo y reparto de escaños de cada circunscripción el 29N, con el reparto de 2023 al lado para comparar. '
                  'Cada provincia enlaza a su página, con el voto por municipio y por barrio desde 1977.')
             + figura(MS.mapa({p: T.COLOR[g] for p, g in gp.items()}, 'Partido más votado en cada provincia en las generales del 29N de 2026 y diputados que elige',
                              etiquetas=ESCANOS_2026),
                      'Partido más votado en cada provincia en las generales del 29 de noviembre de 2026 (escrutinio provisional, sin voto desde el extranjero) y diputados que elige cada una. '
                      'Canarias, en el recuadro. Fuente: Ministerio del Interior.', leyenda_partidos(gp.values()))
             + tabla('Resultados de las generales del 29N de 2026 por provincia', ['Provincia', 'Diputados', 'Más votado 29N', 'Segundo', 'Reparto 29N', 'Reparto 2023', 'Participación 29N'], filas))
    filas = [fila_resumen(f'<a href="../{s}/">{escape(i["nombre"])}</a>', i['r29']) for s, i in resumen.items()]
    h.append('<h2 id="comunidades">Resultados por comunidad autónoma</h2>' + tabla('Generales del 29N de 2026 por comunidad autónoma', ['Comunidad', 'Participación', 'Más votado', 'Segundo'], filas))
    h.append(faq_html)
    h.append('<h2>Más datos</h2><ul><li><a href="../elecciones-29n-2026/">Elecciones del 29N: quién ganó y escaños por provincia</a></li>'
             '<li><a href="../resultados-elecciones-por-municipio/">Resultados de las elecciones por municipio desde 1977</a></li>'
             '<li><a href="../participacion-29n-hora-a-hora/">Participación del 29N hora a hora: los avances de las 14.00 y las 18.00</a></li>'
             '<li><a href="../censo-electoral-2026/">Censo electoral de 2026 por provincia y municipio</a></li>'
             '<li><a href="../votar-29n/">Dónde y cómo votar el 29N: colegio, voto por correo y plazos</a></li>'
             '<li><a href="../como-se-vota/">Cómo se vota: el precio de un escaño</a></li>'
             '<li><a href="../participacion-electoral-por-barrio/">Participación electoral por barrio</a></li></ul>')
    h.append(bloque_metodo(act))
    h.append(PIE)
    return ruta, ''.join(h)


def tema_municipios(resumen):
    ruta = 'elecciones/resultados-elecciones-por-municipio/'
    titulo = 'Resultados de las elecciones generales por municipio: cómo votó cada pueblo y ciudad de España desde 1977'
    desc = (f'Resultados de las 17 elecciones generales desde 1977 en los {num(len(T.MUN))} municipios de España: mapas de quién ganó en cada uno, '
            f'los que cambiaron de color el 29N, los que siempre votan igual y páginas propias para los {num(len(CIUDADES))} de más de 1.000 habitantes.')
    gana = T.MUN[f'{T.Y29N}_gana'].dropna()
    cuenta = gana.value_counts()
    h = [cabeza(titulo, desc, ruta, ld_pagina(titulo, desc, ruta, ESPANA), 2, 'Resultados por municipio', imagen_og(ruta))]
    raiz = RAIZ_REL
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Elecciones')]))
    h.append('<p class="kicker">Tema · Generales 1977-2026</p><h1 data-miga="Resultados por municipio">Resultados de las elecciones por municipio</h1>')
    h.append('<p class="subtitulo">Quién ganó en cada pueblo y ciudad de España, cómo ha cambiado desde 1977 y dónde consultar el voto de cada barrio</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    h.append(foto_html(ruta, raiz))
    top = [c for c in cuenta.index if c not in ('PP', 'PSOE', 'EMPATE')][:3]
    h.append(f'<p class="resumen">{tipo("Dato")}En las generales del 29 de noviembre de 2026 el PP fue la lista más votada en {num(cuenta.get("PP", 0))} de los {num(len(gana))} municipios de España, '
             f'y el PSOE, en {num(cuenta.get("PSOE", 0))}. ' + ', '.join(f'{T.NOMBRE[c]}, en {num(cuenta[c])}' for c in top) + '. '
             f'Los {num(len(CIUDADES))} municipios de más de 1.000 habitantes tienen página propia con las 17 generales desde 1977 y el voto de cada sección censal.</p>')
    h.append(f'<p><a class="vermapa" href="{raiz}">Buscar un municipio en el mapa</a></p>')
    gm = T.MUN.set_index('mun_code')[f'{T.Y29N}_gana'].dropna()
    img = svg_fichero('ganador-municipios-2026.svg', MS.mapa({c: T.COLOR[v] for c, v in gm.items() if v in T.COLOR},
                                                            'Partido más votado en cada municipio en las generales del 29N de 2026', 'mun', xmlns=True))
    h.append('<h2>El mapa del 29N, municipio a municipio</h2>'
             + p_('Dato', 'Cada municipio, del color del partido más votado en las generales del 29 de noviembre de 2026. La mayoría de los municipios son pequeños: '
                  'el mapa pesa más el campo que las ciudades, donde vive la mayor parte del censo.')
             + figura(f'<img class="mapa" src="{img}" alt="Mapa de España con el partido más votado en cada uno de sus {num(len(gm))} municipios en las generales del 29N de 2026" width="800" loading="lazy">',
                      'Partido más votado en cada municipio, generales del 29N de 2026 (escrutinio provisional, sin el voto desde el extranjero). Canarias, en el recuadro. Fuente: Ministerio del Interior.', leyenda_partidos(gm.unique())))
    g19 = T.MUN.set_index('mun_code')['2023_07_gana']
    cambio = gm[(g19.reindex(gm.index) != gm) & g19.reindex(gm.index).notna() & (gm != 'EMPATE') & (g19.reindex(gm.index) != 'EMPATE')]   # un empate no es un cambio de ganador
    trans = cambio.groupby([g19.reindex(cambio.index), cambio]).size().sort_values(ascending=False)
    img2 = svg_fichero('cambio-ganador-2023-2026.svg', MS.mapa({c: T.COLOR[v] for c, v in cambio.items() if v in T.COLOR},
                                                              'Municipios donde cambió el partido más votado entre 2023 y el 29N de 2026', 'mun', xmlns=True))
    h.append('<h2>Los que cambiaron de color el 29N</h2>'
             + p_('Dato', f'En {num(len(cambio))} municipios el partido más votado el 29N no fue el de 2023. Los cambios más frecuentes: '
                  + '; '.join(f'de {T.NOMBRE[a]} a {T.NOMBRE[b]}, en {num(n)}' for (a, b), n in trans.head(4).items()) + '.')
             + figura(f'<img class="mapa" src="{img2}" alt="Mapa de España con los municipios donde cambió el partido más votado entre 2023 y 2026" width="800" loading="lazy">',
                      'Municipios donde cambió el partido más votado entre las generales de 2023 y las del 29N de 2026, del color del ganador de 2026; en gris, los que no cambiaron o empataron a votos en una de las dos elecciones. Fuente: Ministerio del Interior.',
                      leyenda_partidos(cambio.unique()) + [('#e4e4e4', 'Sin cambio')]))
    # siempre el mismo ganador
    cols = [f'{y}_gana' for y in T.GENERALES29]
    G = T.MUN.set_index('mun_code')[cols]
    completos = G.dropna()
    fieles = completos[completos.nunique(axis=1) == 1].iloc[:, 0].value_counts()
    h.append('<h2>Los que siempre votan igual</h2>'
             + p_('Dato', f'De los {num(len(completos))} municipios con resultado en las 17 generales, {num(int(fieles.sum()))} han votado siempre como primera fuerza a la misma familia política: '
                  + ', '.join(f'{num(int(n))} a {T.NOMBRE[c]}' for c, n in fieles.items()) + '. '
                  f'Los municipios que nunca han dado la victoria al PSOE o a la derecha estatal están en <a href="{raiz}actualidad/nunca-gano-el-psoe/">dónde nunca ha ganado el PSOE</a> y '
                  f'<a href="{raiz}actualidad/nunca-gano-la-derecha/">dónde nunca ha ganado la derecha</a>.'))
    # los mayores municipios ganados por cada partido
    pob = T.MUN.set_index('mun_code').poblacion
    nom = T.MUN.set_index('mun_code').municipio
    li = []
    for c in [c for c in cuenta.index if c != 'OTROS'][:8]:
        cs = sorted(gm[gm == c].index, key=lambda x: -pob.get(x, 0))[:3]
        enl = ', '.join(f'<a href="../../{CIUDADES[x]}">{escape(nom[x])}</a>' if x in CIUDADES else escape(nom[x]) for x in cs)
        li.append(f'<li><b>{escape(T.NOMBRE[c])}</b> ({num(int(cuenta[c]))} municipios): {enl}</li>')
    h.append('<h2>Los municipios más poblados que ganó cada partido</h2>'
             + p_('Dato', 'Para cada partido, el número de municipios donde fue el más votado el 29N y los tres más poblados de ellos.') + '<ul>' + ''.join(li) + '</ul>')
    h.append('<h2>Cómo encontrar tu municipio</h2><ol>'
             '<li>Escribe el nombre del municipio, o tu calle, en el buscador del mapa: verás el resultado de cada sección y, al pulsar, la ficha del municipio.</li>'
             '<li>O entra en su provincia en la tabla de abajo: cada página de provincia lista sus municipios de más de 1.000 habitantes, con enlace a la página de cada uno.</li>'
             '<li>En la página de cada municipio están el resultado del 29N y el cambio frente a 2023, la serie desde 1977, las municipales frente a las generales y, si tiene más de una sección, el voto barrio a barrio.</li></ol>')
    filas = []
    for p in sorted(PROV_NOMBRE, key=lambda p: slug(PROV_NOMBRE[p])):
        g = T.MUN[T.MUN.prov == p][f'{T.Y29N}_gana'].dropna().value_counts()
        filas.append([f'<a href="../../{ruta_provincia(p)}">{escape(PROV_NOMBRE[p])}</a>', num(int((T.MUN.prov == p).sum())),
                      num(sum(1 for c in CIUDADES if c[:2] == p)), num(int(g.get('PP', 0))), num(int(g.get('PSOE', 0))), num(int(g.sum() - g.get('PP', 0) - g.get('PSOE', 0)))])
    h.append('<h2>Municipios por provincia</h2>'
             + p_('Dato', 'Número de municipios de cada provincia, cuántos tienen página propia (más de 1.000 habitantes o capital) y en cuántos fue la lista más votada cada partido el 29N de 2026.')
             + tabla('Municipios por provincia y partido más votado en las generales del 29N de 2026', ['Provincia', 'Municipios', 'Con página', 'Ganó el PP', 'Ganó el PSOE', 'Ganó otro'], filas))
    h.append('<h2>Piezas municipio a municipio</h2>' + lista_piezas(TEMA_MUNICIPIOS, 2)
             + f'<ul class="sigue"><li><a href="{raiz}atlas/"><span class="kicker">Atlas</span><b>Atlas de las anomalías electorales: los municipios que votan distinto de lo esperado</b></a></li></ul>')
    h.append('<h2>Más datos</h2><ul><li><a href="../elecciones-29n-2026/">Elecciones generales del 29N de 2026</a></li>'
             '<li><a href="../participacion-electoral-por-barrio/">Participación electoral por barrio</a></li>'
             '<li><a href="../mapa-electoral-seccion-censal/">Mapa electoral de España por sección censal</a></li></ul>')
    h.append(bloque_metodo(ACT_29N))
    h.append(PIE)
    return ruta, ''.join(h)


# ---------- sitemap y llms.txt ----------
def sitemap(rutas):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + ''.join(f'  <url><loc>{BASE}{r}</loc><lastmod>{LASTMOD.get(r, ACTUALIZADO)}</lastmod></url>\n' for r in rutas) + '</urlset>\n')


def llms(resumen):
    li = '\n'.join(f'- [Elecciones en {i["nombre"]}]({BASE}elecciones/{s}/): el 29N de 2026, {T.NOMBRE[i["ganador29"]]} {pct(i["r29"]["pct"][i["ganador29"]])}; participación {pct(i["r29"]["part"])}.'
                   for s, i in resumen.items())
    bar = '\n'.join(f'- [Barrios de {_nom(c)}]({BASE}{CIUDADES[c]}#barrios): {num(sum(b["ficha"] for b in bs))} fichas de barrio con el voto de cada sección censal, renta, edad y población extranjera.'
                     for c, bs in BARRIOS.items() if any(b['ficha'] for b in bs))
    return f"""# Elecciones en España por comunidad, provincia y sección censal

> Páginas de entrada de Mapa Electoral: una por comunidad autónoma y por provincia con el resultado de las generales del 29N de 2026 y el cambio frente a 2023, la serie de las 17 elecciones al Congreso desde 1977, el voto por renta de las secciones censales y los municipios principales. Más páginas temáticas: el 29N, resultados por municipio, participación por barrio, sección censal y renta. Autor: {esquema.FIRMA}. Datos: Ministerio del Interior e INE, licencia CC BY 4.0.

## Temas
- [Elecciones generales del 29N de 2026: quién ganó y diputados por provincia]({BASE}elecciones/elecciones-29n-2026/)
- [Resultados de las elecciones generales de 2026 (29N) y de 2023 por provincia]({BASE}elecciones/resultados-elecciones-generales-2026/)
- [Resultados de las elecciones generales por municipio desde 1977]({BASE}elecciones/resultados-elecciones-por-municipio/)
- [Censo electoral de las generales de 2026 por provincia y municipio]({BASE}elecciones/censo-electoral-2026/): electores de cada provincia y municipio el 29N.
- [Dónde y cómo votar el 29N]({BASE}elecciones/votar-29n/): colegio, documentos y permisos.
- [Mesa electoral del 29N]({BASE}elecciones/mesa-electoral-29n/): sorteo del 31 de octubre al 4 de noviembre, excusas, horario y dieta de 75 euros; cada ficha de municipio dice cuántas mesas tiene.
- [Voto por correo para el 29N]({BASE}elecciones/voto-por-correo-29n/): pedirlo hasta el 19 de noviembre y enviarlo hasta el 25.
- [Participación electoral por barrio]({BASE}elecciones/participacion-electoral-por-barrio/)
- [Qué votó tu calle]({BASE}elecciones/que-voto-tu-calle/): busca tu dirección y mira el voto de tu sección censal desde 2004.
- [Mapa electoral de España por sección censal]({BASE}elecciones/mapa-electoral-seccion-censal/)
- [Voto y renta por barrios]({BASE}elecciones/voto-y-renta-por-barrios/)

## Comunidades autónomas
{li}

## Barrios de las grandes ciudades
{bar}
"""


def franja_portada():
    """Bloque de la portada con enlaces a las páginas por territorio y por tema (anclas descriptivas)."""
    ccaa = ' · '.join(f'<a href="elecciones/{c}/">{escape(n)}</a>' for c, (n, _, _) in CCAA.items())
    return ('<section class="col explora" aria-labelledby="h-explora"><h2 id="h-explora">Elecciones por comunidad y provincia</h2>'
            '<p>Resultados del 29N y de las 17 generales desde 1977, voto por renta de los barrios y municipios principales de cada territorio: ' + ccaa + '. '
            '<a href="elecciones/">Todas las provincias</a>.</p>'
            '<p>Por tema: <a href="elecciones/elecciones-29n-2026/">elecciones generales del 29N de 2026</a> · '
            '<a href="elecciones/resultados-elecciones-generales-2026/">resultados de las elecciones generales de 2026</a> · '
            '<a href="encuestas/autonomicas-2027/">encuestas de las elecciones autonómicas de 2027</a> · '
            '<a href="elecciones/resultados-elecciones-por-municipio/">resultados por pueblos y municipios</a> · '
            '<a href="elecciones/censo-electoral-2026/">censo electoral de 2026</a> · '
            '<a href="elecciones/participacion-electoral-por-barrio/">participación electoral por barrio</a> · '
            '<a href="elecciones/voto-y-renta-por-barrios/">voto y renta por barrios</a> · '
            '<a href="elecciones/que-voto-tu-calle/">qué votó tu calle</a> · '
            '<a href="elecciones/mapa-electoral-seccion-censal/">mapa electoral por sección censal</a> · '
            '<a href="abstencion.html">participación por sección censal en Cataluña</a> · '
            '<a href="atlas/">anomalías electorales municipio a municipio</a></p></section>')


# Guías temáticas de elecciones/, en tarjetas en la portada, debajo de Actualidad
GUIAS = [('elecciones-29n-2026/', 'img/elecciones/congreso-urna-calendario-29n.jpg', '29N', 'Elecciones del 29N: quién ganó y escaños por provincia'),
         ('resultados-elecciones-por-municipio/', 'img/elecciones/libros-plazas-y-arquitectura-de-espana.jpg', 'Municipios', 'Cómo votó cada pueblo y ciudad de España desde 1977'),
         ('participacion-electoral-por-barrio/', 'img/elecciones/colegio-electoral-cola-y-bloques.jpg', 'Participación', 'Dónde se vota más y dónde menos, barrio a barrio'),
         ('censo-electoral-2026/', 'img/elecciones/listas-censo-sobre-pasaporte.jpg', 'Censo', 'Cuántos electores podían votar el 29N en cada provincia y municipio'),
         ('voto-y-renta-por-barrios/', 'img/elecciones/urna-entre-bloques-y-chalets.jpg', 'Renta', 'Cómo vota cada barrio según su renta'),
         ('mapa-electoral-seccion-censal/', 'img/elecciones/plano-secciones-lupa.jpg', 'Sección censal', 'El mapa electoral calle a calle: qué es una sección censal'),
         ('que-voto-tu-calle/', 'img/elecciones/barrios-generica.jpg', 'Tu calle', 'Qué votó tu calle: busca tu dirección')]


# texto alternativo de las ilustraciones de las guías (describen la imagen, no repiten el titular)
ALT_GUIAS = {'elecciones-29n-2026/': 'Urna ante el Congreso de los Diputados con un calendario marcado en el 29 de noviembre',
             'resultados-elecciones-por-municipio/': 'Plazas, calles y edificios de pueblos y ciudades de España',
             'participacion-electoral-por-barrio/': 'Cola de votantes ante un colegio electoral entre bloques de pisos',
             'censo-electoral-2026/': 'Listas del censo electoral, un sobre de votación y un pasaporte',
             'voto-y-renta-por-barrios/': 'Urna entre bloques de pisos y chalets',
             'mapa-electoral-seccion-censal/': 'Plano de secciones censales bajo una lupa',
             'que-voto-tu-calle/': 'Bloques de pisos, casas bajas y una urna en una calle de barrio'}


def guias_portada():
    li = ''.join(f'<li><a href="elecciones/{r}"><img src="{img}" alt="{ALT_GUIAS.get(r, "")}" loading="lazy" width="300" height="200"><span class="atlas-k">{k}</span><b>{titulo}</b></a></li>'
                 for r, img, k, titulo in GUIAS)
    li += '<li class="todas"><a href="elecciones/"><b>Por comunidad y provincia</b><span>Resultados, renta y participación de cada territorio</span></a></li>'
    return ('<section class="wide del-atlas del-guias" aria-labelledby="h-del-guias"><div class="da-cab"><h2 id="h-del-guias"><a href="elecciones/">Guías de las elecciones</a></h2>'
            '<span class="da-nav"><button type="button" class="da-prev" aria-label="Guías anteriores">←</button><button type="button" class="da-next" aria-label="Más guías">→</button></span></div>'
            f'<ul class="carrusel">{li}</ul></section>')


# Franja «Votar el 29N, estos días», justo debajo del mapa de la portada: lo que se busca cada semana antes del 29N
# (tarjeta censal del 2 al 10 de noviembre, notificaciones de mesa, voto por correo hasta el 19). Se cambia aquí según el calendario.
VOTAR_PORTADA_29N = [('elecciones/tarjeta-censal-29n/', 'Tarjeta censal', '¿Te ha llegado la tarjeta censal? Mira cómo votó tu sección en 2023'),
                 ('elecciones/mesa-electoral-29n/', 'Mesa electoral', '¿Te ha tocado mesa? Plazos, excusas que valen y cuánto se cobra'),
                 ('elecciones/voto-por-correo-29n/', 'Voto por correo', 'Voto por correo: se pide hasta el 19 de noviembre')]
VOTAR_PORTADA = []


def votar_portada():
    if not VOTAR_PORTADA:   # tras el 29N la franja de plazos ya no se enseña (14-12-2026)
        return ''
    li = ''.join(f'<li><a href="{r}"><span class="atlas-k">{k}</span><b>{t}</b></a></li>' for r, k, t in VOTAR_PORTADA)
    css = ('.votar-29n{margin:18px auto 6px}.votar-29n h2{font-size:15px;letter-spacing:.06em;text-transform:uppercase;margin:0 0 8px;color:var(--muted)}'
           '.votar-29n ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:10px}'
           '.votar-29n a{display:block;height:100%;box-sizing:border-box;padding:10px 12px;border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:6px;background:var(--surface);color:var(--ink);text-decoration:none}'
           '.votar-29n a:hover b{text-decoration:underline}.votar-29n b{display:block;font-size:16px;line-height:1.3;margin-top:2px}'
           '@media (max-width:760px){.votar-29n ul{grid-template-columns:1fr;gap:6px}.votar-29n a{padding:7px 10px}.votar-29n .atlas-k{font-size:11px}.votar-29n b{font-size:14.5px}}')
    return (f'<section class="wide votar-29n" aria-labelledby="h-votar-29n"><style>{css}</style>'
            f'<h2 id="h-votar-29n">Votar el 29N, estos días</h2><ul>{li}</ul></section>')


def portada():
    """Rellena la franja entre <!--territorios--> y las guías entre <!--elecciones:guias--> (debajo de Actualidad)
    en la portada y en la plantilla del mapa (rutas desde generales-2026/)."""
    for f in (ROOT / 'index.html', ROOT / 'generales-2026' / 'src' / 'plantilla.html'):
        t = f.read_text(encoding='utf-8')
        if '<!--territorios-->' not in t:
            t = t.replace('<!--/atlas:ultimas-->', '<!--/atlas:ultimas-->\n<!--territorios--><!--/territorios-->', 1)
        if '<!--elecciones:guias-->' not in t:
            t = t.replace('<!--/actualidad:ultimas-->', '<!--/actualidad:ultimas-->\n<!--elecciones:guias--><!--/elecciones:guias-->', 1)
        pre = '' if f.name == 'index.html' else '../'
        rel = lambda s: re.sub(r'(href|src)="(?!https?:)', lambda m: f'{m.group(1)}="{pre}', s)
        franja = re.sub(r'href="(?!https?:)', 'href="' + pre, franja_portada())
        guias = rel(guias_portada())
        votar = rel(votar_portada())
        # Las guías prácticas (correo, mesa, tarjeta censal) van debajo del carrusel de guías, no pegadas al mapa
        # (Nacho, 17-11-2026: «lo podemos bajar»). Mismos enlaces y mismas URL; solo cambia el sitio en la portada.
        t = re.sub(r'<!--votar:portada-->.*?<!--/votar:portada-->\n?', '', t, flags=re.S)
        t = t.replace('<!--/elecciones:guias-->', '<!--/elecciones:guias-->\n<!--votar:portada--><!--/votar:portada-->', 1)
        t = re.sub(r'<!--votar:portada-->.*?<!--/votar:portada-->', lambda m: '<!--votar:portada-->' + votar + '<!--/votar:portada-->', t, flags=re.S)
        t = re.sub(r'<!--territorios-->.*?<!--/territorios-->', lambda m: '<!--territorios-->' + franja + '<!--/territorios-->', t, flags=re.S)
        t = re.sub(r'<!--elecciones:guias-->.*?<!--/elecciones:guias-->', lambda m: '<!--elecciones:guias-->' + guias + '<!--/elecciones:guias-->', t, flags=re.S)
        f.write_text(t, encoding='utf-8')


# ---------- índices de municipios (/municipio/) ----------
def _nom(c):
    return T.MUN.loc[T.MUN.mun_code == c, 'municipio'].iloc[0]


def fila_municipio(c, raiz, y=None):
    y = y or T.Y29N   # 14-12-2026: el 29N como resultado principal
    m = T.MUN[T.MUN.mun_code == c].iloc[0]
    g = m[f'{y}_gana']
    if g == 'EMPATE':
        return [f'<a href="{raiz}{CIUDADES[c]}">{escape(m.municipio)}</a>', num(m.poblacion),
                f'<span style="color:{T.COLOR[g]}">■</span> ' + mas_votado_celda(T.resultado(T.MUN[T.MUN.mun_code == c], y)),
                pct(m[f'{y}_part']) if pd.notna(m[f'{y}_part']) else '—']
    gana = (f'<span style="color:{T.COLOR[g]}">■</span> {escape(T.NOMBRE[g])} ({pct(m[f"{y}_{g}"])})'
            if isinstance(g, str) and g in T.COLOR and pd.notna(m.get(f'{y}_{g}')) else '—')
    part = pct(m[f'{y}_part']) if pd.notna(m[f'{y}_part']) else '—'
    return [f'<a href="{raiz}{CIUDADES[c]}">{escape(m.municipio)}</a>', num(m.poblacion), gana, part]


def buscador_html(ejemplo='Getafe o Lavapiés'):
    """Buscador de municipios y barrios con ficha; carga municipio/buscador.json (src/pagina_404.py) al primer uso."""
    return ('<form class="busca-mun" role="search" onsubmit="return false"><label for="bq">Busca tu municipio o tu barrio</label>'
            f'<input id="bq" type="search" autocomplete="off" placeholder="Por ejemplo, {ejemplo}" aria-controls="bres">'
            '<ul id="bres" aria-live="polite"></ul><p id="bvacio" hidden>No hay ningún municipio ni barrio con ficha con ese nombre.</p></form>'
            '<style>.busca-mun{margin:1.2rem 0 1.6rem;font-family:var(--sans,system-ui)}.busca-mun label{display:block;font-weight:600;font-size:15px;margin-bottom:6px}'
            '.busca-mun input{width:100%;box-sizing:border-box;font:17px var(--sans,system-ui);padding:11px 13px;border:1.5px solid var(--rule);border-radius:6px;background:var(--surface,#fff);color:var(--fg)}'
            '.busca-mun input:focus{outline:none;border-color:var(--accent)}.busca-mun ul{list-style:none;margin:6px 0 0;padding:0}'
            '.busca-mun li a{display:flex;justify-content:space-between;gap:12px;padding:8px 12px;border-bottom:1px solid var(--rule);text-decoration:none;color:var(--fg);font-size:16px}'
            '.busca-mun li a:hover,.busca-mun li a:focus{color:var(--accent)}.busca-mun li span{color:var(--muted);font-size:14px}.busca-mun p{color:var(--muted);font-size:15px}</style>'
            '<script>(()=>{const norm=s=>s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9]+/g," ").trim();'
            'let d=null,c=null;const carga=()=>c||(c=fetch("/municipio/buscador.json").then(r=>r.json()).then(x=>d=x.map(y=>[y,norm(y[0])])));'
            'const q=document.getElementById("bq"),res=document.getElementById("bres"),v=document.getElementById("bvacio");'
            'const busca=t=>{t=norm(t);if(!t||!d)return[];const a=[],b=[];for(const[x,n]of d){if(n.startsWith(t))a.push(x);else if(n.includes(" "+t)||(t.length>3&&n.includes(t)))b.push(x)}'
            'const o=(p,r)=>p[3]-r[3]||p[0].length-r[0].length;return a.sort(o).concat(b.sort(o)).slice(0,10)};'
            'const pinta=()=>{const r=busca(q.value);res.replaceChildren(...r.map(x=>{const li=document.createElement("li"),a=document.createElement("a"),s=document.createElement("span");'
            'a.href=x[2];a.textContent=x[0];s.textContent=x[3]?"barrio de "+x[1]:x[1];a.append(s);li.append(a);return li}));v.hidden=!(q.value.trim().length>1&&!r.length)};'
            'q.addEventListener("focus",carga,{once:true});q.addEventListener("input",()=>carga().then(pinta));})()</script>')


def municipios_indice():
    ruta = 'municipio/'
    titulo = 'Elecciones por municipio: resultados de cada pueblo y ciudad de España desde 1977'
    desc = (f'Una página por cada uno de los {num(len(CIUDADES))} municipios de más de 1.000 habitantes y por cada capital: '
            'resultados por sección censal, voto por renta y las 17 elecciones generales desde 1977, provincia a provincia.')
    provs = sorted({c[:2] for c in CIUDADES}, key=lambda p: PROV_SLUG[p])
    partes = [{'@type': 'CollectionPage', 'name': f'Municipios de {PROV_NOMBRE[p]}', 'url': BASE + f'municipio/{PROV_SLUG[p]}/'} for p in provs]
    h = [cabeza(titulo, desc, ruta, ld_pagina(titulo, desc, ruta, ESPANA, partes), 1, 'Municipios')]
    h.append(migas_html([('../', 'Inicio')]))
    h.append('<p class="kicker">Elecciones generales 1977-2026</p><h1 data-miga="Municipios">Elecciones por municipio</h1>')
    h.append(f'<p class="firma">Por <a href="../sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACT_29N}">{fecha(ACT_29N)}</time></p>')
    pob = T.MUN.set_index('mun_code').poblacion
    h.append(f'<p class="resumen">{tipo("Dato")}Los {num(len(CIUDADES))} municipios de España con más de 1.000 habitantes, y las capitales de provincia que no llegan, '
             f'tienen página propia con el resultado de cada sección censal, el voto por renta de sus barrios, el resultado del 29N y las 17 elecciones generales desde 1977. '
             f'Reúnen a {num(pob[list(CIUDADES)].sum())} de los {num(pob.sum())} habitantes de los municipios con datos. '
             'Los demás se consultan en el <a href="../">mapa de la portada</a>.</p>')
    h.append(buscador_html())
    filas = []
    for p in provs:
        cs = [c for c in CIUDADES if c[:2] == p]
        mayor = max(cs, key=lambda c: pob[c])
        filas.append([f'<a href="{PROV_SLUG[p]}/">{escape(PROV_NOMBRE[p])}</a>', num(len(cs)), f'<a href="../{CIUDADES[mayor]}">{escape(_nom(mayor))}</a>'])
    h.append('<h2>Provincia a provincia</h2>' + tabla('Municipios con página propia en cada provincia', ['Provincia', 'Municipios', 'El más poblado'], filas, num_desde=1))
    h.append(f'<p>Las grandes ciudades tienen además una ficha por barrio: <a href="barrios/">elecciones barrio a barrio en {num(sum(1 for bs in BARRIOS.values() if any(b["ficha"] for b in bs)))} ciudades</a>.</p>')
    h.append('<p>Por comunidad y provincia, con la serie completa y el voto por renta: <a href="../elecciones/">elecciones por territorio</a>. '
             'Por tema: <a href="../temas/">renta y voto, participación, historia electoral y más</a>.</p>')
    h.append(bloque_metodo())
    h.append(PIE)
    return ruta, ''.join(h)


def barrios_indice():
    ruta = 'municipio/barrios/'
    cs = sorted((c for c, bs in BARRIOS.items() if any(b['ficha'] for b in bs)), key=lambda c: slug(_nom(c)))
    todas = [(c, b) for c in cs for b in BARRIOS[c] if b['ficha']]
    titulo = f'Elecciones barrio a barrio: {num(len(todas))} barrios de {num(len(cs))} grandes ciudades de España'
    desc = (f'Cómo vota cada barrio de Madrid, Barcelona, València, Sevilla, Málaga y {num(len(cs) - 5)} ciudades más: voto por sección censal, '
            'participación, renta, edad y población extranjera, con ficha propia para cada barrio.')
    partes = [{'@type': 'CollectionPage', 'name': f'Barrios de {_nom(c)}', 'url': BASE + CIUDADES[c] + '#barrios'} for c in cs]
    ld = ld_pagina(titulo, desc, ruta, ESPANA, partes)
    ld['datePublished'] = BARRIOS_PUBLICADO
    ld['dateModified'] = max(ACTUALIZADO, BARRIOS_PUBLICADO, ACT_29N)
    h = [cabeza(titulo, desc, ruta, ld, 2, 'Barrios', imagen='img/elecciones/' + FOTO_BARRIO_GENERICA[0])]
    raiz = '../../'
    act = max(ACTUALIZADO, BARRIOS_PUBLICADO, ACT_29N)
    h.append(migas_html([(raiz, 'Inicio'), ('../', 'Municipios')]))
    h.append('<p class="kicker">Barrios · Elecciones generales 2004-2026</p><h1 data-miga="Barrios">Elecciones barrio a barrio</h1>')
    h.append('<p class="subtitulo">Una ficha por barrio de las grandes ciudades: cómo vota, quién vive en él y en qué se separa del resto de su ciudad</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{act}">{fecha(act)}</time></p>')
    h.append(foto_barrio(None, raiz))
    con = [(c, b) for c, b in todas if b['r']['censo'] >= 3000]
    alto = sorted(con, key=lambda x: -x[1]['r']['part'])
    enl = lambda c, b: f'<a href="{raiz}{ruta_barrio(c, b)}">{escape(cap(b["nombre"]))}</a> ({escape(_nom(c))}, {pct(b["r"]["part"])})'
    h.append(f'<p class="resumen">{tipo("Dato")}{num(len(todas))} barrios de {num(len(cs))} ciudades tienen ficha propia, con el voto de cada una de sus secciones censales en las generales desde 2004, '
             f'la renta y quién vive en ellos. En las generales del 29N de 2026, el barrio que más votó fue {enl(*alto[0])} y el que menos, {enl(*alto[-1])}: '
             f'{puntos(alto[0][1]["r"]["part"] - alto[-1][1]["r"]["part"])} puntos de distancia.</p>')
    h.append(buscador_html('Lavapiés, Gràcia o Triana'))
    h.append('<h2>Ciudad a ciudad</h2>')
    filas = []
    for c in cs:
        fb = [b for b in BARRIOS[c] if b['ficha']]
        rico = max((b for b in fb if b['demo']['renta_uc']), key=lambda b: b['demo']['renta_uc'])
        pobre = min((b for b in fb if b['demo']['renta_uc']), key=lambda b: b['demo']['renta_uc'])
        tipos = 'barrios' if fb[0]['nivel'] == 10 else 'distritos'
        filas.append([f'<a href="{raiz}{CIUDADES[c]}#barrios">{escape(_nom(c))}</a>', f'{num(len(fb))} {tipos}',
                      f'<a href="{raiz}{ruta_barrio(c, rico)}">{escape(cap(rico["nombre"]))}</a> ({euros(rico["demo"]["renta_uc"])})',
                      f'<a href="{raiz}{ruta_barrio(c, pobre)}">{escape(cap(pobre["nombre"]))}</a> ({euros(pobre["demo"]["renta_uc"])})'])
    h.append(tabla('Ciudades con fichas de barrio: el barrio con más y con menos renta neta por unidad de consumo (INE, 2023)',
                   ['Ciudad', 'Fichas', 'Más renta', 'Menos renta'], filas, num_desde=9))
    fila = lambda c, b: [f'<a href="{raiz}{ruta_barrio(c, b)}">{escape(cap(b["nombre"]))}</a>', escape(_nom(c)), pct(b['r']['part']),
                         f'<span style="color:{T.COLOR[T.ganador(b["r"])]}">■</span> {escape(nombres_29n({}, (c[:2],))[1].get(T.ganador(b["r"]), T.NOMBRE[T.ganador(b["r"])]))}',
                         euros(b['demo']['renta_uc']) if b['demo']['renta_uc'] else '—']
    cab = ['Barrio', 'Ciudad', 'Participación', 'Más votado', 'Renta por u. c.']
    h.append('<h2>Donde más y donde menos se vota</h2>'
             + p_('Dato', 'Los diez barrios con más participación en las generales del 29N de 2026 y los diez con menos, entre los que tienen al menos 3.000 electores.')
             + tabla('Los diez barrios con más participación, generales del 29N de 2026', cab, [fila(*x) for x in alto[:10]], num_desde=2)
             + tabla('Los diez barrios con menos participación, generales del 29N de 2026', cab, [fila(*x) for x in alto[::-1][:10]], num_desde=2))
    h.append('<h2>Todos los barrios</h2>' + ''.join(
        f'<details><summary>{escape(_nom(c))}: {num(sum(b["ficha"] for b in BARRIOS[c]))} fichas</summary><p>'
        + ' · '.join(f'<a href="{raiz}{ruta_barrio(c, b)}">{escape(cap(b["nombre"]))}</a>' for b in sorted((b for b in BARRIOS[c] if b['ficha']), key=lambda b: slug(b['nombre'])))
        + '</p></details>' for c in cs))
    h.append(f'<p>El resto de municipios, con el voto por sección censal: <a href="../">elecciones por municipio</a>. '
             f'Por tema: <a href="{raiz}elecciones/participacion-electoral-por-barrio/">participación por barrio</a> y <a href="{raiz}elecciones/voto-y-renta-por-barrios/">voto y renta por barrios</a>.</p>')
    global RAIZ_REL
    RAIZ_REL = raiz
    h.append(bloque_metodo_barrio('barrio'))
    h.append(PIE)
    return ruta, ''.join(h)


def municipios_provincia(p):
    ruta = f'municipio/{PROV_SLUG[p]}/'
    pob = T.MUN.set_index('mun_code').poblacion
    cs = sorted((c for c in CIUDADES if c[:2] == p), key=lambda c: -pob[c])
    nombre = PROV_NOMBRE[p]
    en = en_provincia_txt(p)
    titulo = f'Resultados elecciones generales 2026 por municipio {en}{" (" + ALIAS_PROV[p] + ")" if p in ALIAS_PROV else ""}: 29N y 2023'
    desc = (f'Elecciones generales del 29N de 2026: resultados de 2023 en cada municipio de más de 1.000 habitantes {en}: '
            f'{num(len(cs))} páginas con dónde votar, mesas, voto por sección censal y por renta y la serie desde 1977.')
    partes = [{'@type': 'WebPage', 'name': f'Resultados elecciones generales 2026 en {_nom(c)}', 'url': BASE + CIUDADES[c]} for c in cs]
    ps = sorted((c for c in PUEBLOS if c[:2] == p), key=lambda c: slug(_nom(c)))   # 1-12-2026: los de menos de 1.000 habitantes, con ficha ligera
    ld = ld_pagina(titulo, desc, ruta, lugar(nombre, ESPANA), partes)
    act = ld['dateModified'] = LASTMOD[ruta] = max(PUEBLOS_PUBLICADO if ps else ACTUALIZADO, ACT_29N)
    h = [cabeza(titulo, desc, ruta, ld, 2, nombre)]
    h.append(migas_html([('../../', 'Inicio'), ('../', 'Municipios')]))
    h.append(f'<p class="kicker">Municipios · Elecciones generales del 29N de 2026</p><h1 data-miga="{escape(nombre)}">Resultados de las elecciones generales 2026 por municipio {escape(en)}</h1>')
    h.append(f'<p class="firma">Por <a href="../../sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{act}">{fecha(act)}</time></p>')
    df = T.MUN[T.MUN.mun_code.isin(cs)]
    gana = df[f'{T.Y29N}_gana'].value_counts()
    resto = len(T.MUN[T.MUN.prov == p]) - len(cs)
    h.append(f'<p class="resumen">{tipo("Dato")}{"Los " + num(len(cs)) + " municipios" if len(cs) > 1 else "El municipio"} {escape(en)} con página propia, '
             f'del más poblado al menos. En las generales del 29N de 2026 el más votado fue '
             + ', '.join(f'{T.NOMBRE[g]} en {num(n)}' if g != 'EMPATE' else f'empataron a votos los dos primeros en {num(n)}' for g, n in gana.items() if g in T.NOMBRE) + '. '
             + (f'Los otros {num(len(ps))} municipios de la provincia, con menos de 1.000 habitantes, tienen <a href="#pequenos">una ficha más breve</a>, con el resultado del 29N.' if ps else
                (f'Los otros {num(resto)} municipios de la provincia, con menos de 1.000 habitantes, se consultan en el <a href="../../?m={cs[0]}">mapa</a>.' if resto > 0 else ''))
             + '</p>')
    h.append(tabla(f'Generales del 29N de 2026 en cada municipio {escape(en)}', ['Municipio', 'Habitantes', 'Más votado', 'Participación'],
                   [fila_municipio(c, '../../') for c in cs]))
    if ps:
        h.append(f'<h2 id="pequenos">Municipios de menos de 1.000 habitantes</h2><p>{num(len(ps))} municipios, por orden alfabético.</p><ul class="cols">'
                 + ''.join(f'<li><a href="../../{PUEBLOS[c]}">{escape(_nom(c))}</a></li>' for c in ps) + '</ul>')
    h.append(f'<p>La provincia entera, con la serie desde 1977 y el voto por renta: <a href="../../{ruta_provincia(p)}">elecciones {escape(en)}</a>.</p>')
    h.append(bloque_metodo())
    h.append(PIE)
    return ruta, ''.join(h)


def en_provincia_txt(p):
    c = PROV_CCAA[p]
    return CCAA[c][1] if len(CCAA[c][2]) == 1 else f'en la provincia de {PROV_NOMBRE[p]}'


REDIRECCION = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Elecciones en {nombre}</title>
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={rel}">
<script>location.replace({rel_js} + location.search + location.hash)</script>
</head>
<body style="font-family:system-ui,sans-serif;padding:16px">
<p>La página de {nombre} se ha movido a <a href="{rel}">{url}</a>.</p>
</body>
</html>
"""


# Municipios que tenían página cuando la población era la del Atlas de renta del INE y que en el padrón municipal de 2023
# no llegan a 1.000 habitantes (cambio de fuente del 12-11-2026): sus dos direcciones llevan a la página de su provincia.
BAJAS_PADRON = {'10183', '18024', '18908', '25121', '25151', '31012', '31025', '39100', '41100', '43049', '45116', '48009',
                '49023', '49085', '50147'}


def redirecciones():
    """Páginas en las rutas antiguas de cada municipio que llevan a la nueva."""
    out = []
    for c, nueva in CIUDADES.items():
        m = T.MUN[T.MUN.mun_code == c].iloc[0]
        vieja = ruta_municipio_antigua(m.prov, m.municipio)
        rel = '../' * vieja.count('/') + nueva
        out.append((vieja, REDIRECCION.format(nombre=escape(m.municipio), url=BASE + nueva, rel=rel, rel_js=json.dumps(rel))))
    for c in sorted(BAJAS_PADRON - set(CIUDADES)):
        m = T.MUN[T.MUN.mun_code == c].iloc[0]
        # 1-12-2026: si ahora tiene ficha de pueblo, su ruta /municipio/ vuelve a ser una página y la antigua lleva a ella
        nueva = PUEBLOS.get(c) or f'municipio/{PROV_SLUG[m.prov]}/'
        for vieja in ((ruta_municipio_antigua(m.prov, m.municipio),) if c in PUEBLOS else (ruta_municipio(m.prov, m.municipio), ruta_municipio_antigua(m.prov, m.municipio))):
            rel = '../' * vieja.count('/') + nueva
            out.append((vieja, REDIRECCION.format(nombre=escape(m.municipio), url=BASE + nueva, rel=rel, rel_js=json.dumps(rel))))
    return out


# ---------- páginas nodales por tema (/temas/) ----------
def descripcion_de(ruta):
    f = ROOT / ruta / 'index.html'
    m = re.search(r'<meta name="description" content="([^"]*)"', f.read_text(encoding='utf-8')) if f.exists() else None
    return m.group(1) if m else ''


def municipios_de_pieza(s):
    """Municipios que cita una pieza de Actualidad publicada (su bloque «Ver datos de estos municipios»)."""
    f = ROOT / 'actualidad' / s / 'index.html'
    if not f.exists():
        return []
    b = re.search(r'<aside class="municipios-pieza">.*?</aside>', f.read_text(encoding='utf-8'), re.S)
    return re.findall(r'data-mun="(\d{5})"', b.group(0)) if b else []


def tema_hub(t, d):
    ruta = f'temas/{t}/'
    raiz = '../../'
    slugs = [s for s in dict.fromkeys(d['piezas']) if h1_de(f'actualidad/{s}')]
    piezas_ = sorted(((publicada(s), s) for s in slugs), reverse=True)
    titulo = d['titulo']
    desc = f'{d["intro"].split(":")[0].split(".")[0]}. {num(len(slugs))} piezas de Mapa Electoral, con sus datos y los municipios que analizan.'
    partes = [{'@type': 'NewsArticle', 'headline': h1_de(f'actualidad/{s}'), 'url': BASE + f'actualidad/{s}/'} for _, s in piezas_]
    ld = ld_pagina(titulo, desc, ruta, None, partes)
    ld['@type'] = 'CollectionPage'
    h = [cabeza(titulo, desc, ruta, ld, 2, d['nombre'])]
    h.append(migas_html([(raiz, 'Inicio'), ('../', 'Temas')]))
    h.append(f'<p class="kicker">Tema</p><h1 data-miga="{escape(d["nombre"])}">{escape(d["nombre"])}</h1>')
    h.append(f'<p class="subtitulo">{escape(titulo.split(": ", 1)[-1][0].upper() + titulo.split(": ", 1)[-1][1:])}</p>')
    h.append(f'<p class="firma">Por <a href="{raiz}sobre-mi.html">{esquema.FIRMA}</a> · Actualizado el <time datetime="{ACTUALIZADO}">{fecha(ACTUALIZADO)}</time></p>')
    h.append(f'<p class="resumen">{escape(d["intro"])}</p>')
    datos = d['datos'] + d['atlas']
    h.append('<h2>Los datos</h2><ul>' + ''.join(f'<li><a href="{raiz}{u}">{escape(n)}</a></li>' for u, n in datos) + '</ul>')
    li = []
    for fch, s in piezas_:
        li.append(f'<li><a href="{raiz}actualidad/{s}/"><span class="kicker">Actualidad{" · " + fecha(fch) if fch else ""}</span>'
                  f'<b>{escape(h1_de(f"actualidad/{s}"))}</b><span class="d">{escape(descripcion_de(f"actualidad/{s}"))}</span></a></li>')
    h.append(f'<h2>Las piezas</h2><ul class="sigue">' + ''.join(li) + '</ul>')
    cuenta = {}
    for s in slugs:
        for c in municipios_de_pieza(s):
            if c in CIUDADES:
                cuenta.setdefault(c, []).append(s)
    if cuenta:
        orden = sorted(cuenta, key=lambda c: (-len(cuenta[c]), slug(_nom(c))))[:40]
        h.append('<h2>Ver datos de estos municipios en el mapa</h2>'
                 f'<p>Los municipios que aparecen en las piezas de este tema{", los más citados primero" if len(orden) > 1 else ""}. Cada uno tiene su página con '
                 'el voto por sección censal, por renta y desde 1977.</p><ul class="cols">'
                 + ''.join(f'<li><a href="{raiz}{CIUDADES[c]}">{escape(_nom(c))}</a> ({escape(PROV_NOMBRE[c[:2]])})'
                           f'{" · " + str(len(cuenta[c])) + " piezas" if len(cuenta[c]) > 1 else ""} · <a href="{raiz}?m={c}">mapa</a></li>' for c in orden)
                 + '</ul>')
    otros = [f'<a href="../{o}/">{escape(TEMAS[o]["nombre"])}</a>' for o in TEMAS if o != t]
    h.append('<h2>Otros temas</h2><p>' + ' · '.join(otros) + '</p>')
    h.append(PIE)
    return ruta, ''.join(h)


def temas_indice():
    ruta = 'temas/'
    titulo = 'Temas: renta y voto, participación, historia electoral, vivienda e inmigración'
    desc = 'Las piezas de Mapa Electoral agrupadas por tema, con las páginas de datos de cada uno y los municipios que analizan.'
    partes = [{'@type': 'CollectionPage', 'name': d['nombre'], 'url': BASE + f'temas/{t}/'} for t, d in TEMAS.items()]
    h = [cabeza(titulo, desc, ruta, ld_pagina(titulo, desc, ruta, None, partes), 1, 'Temas')]
    h.append(migas_html([('../', 'Inicio')]))
    h.append('<p class="kicker">Mapa Electoral</p><h1 data-miga="Temas">Temas</h1>')
    h.append(f'<p class="resumen">{escape(desc)}</p>')
    li = []
    for t, d in TEMAS.items():
        n = sum(1 for s in dict.fromkeys(d['piezas']) if h1_de(f'actualidad/{s}'))
        li.append(f'<li><a href="{t}/"><span class="kicker">{num(n)} piezas</span><b>{escape(d["nombre"])}</b><span class="d">{escape(d["intro"])}</span></a></li>')
    h.append('<ul class="sigue">' + ''.join(li) + '</ul>')
    h.append('<p>Por territorio: <a href="../elecciones/">elecciones por comunidad y provincia</a> · <a href="../municipio/">elecciones por municipio</a>.</p>')
    h.append(PIE)
    return ruta, ''.join(h)


def main():
    pags, resumen = territorios()
    pags += [pagina_ciudad(c) for c in CIUDADES]
    pags += [x for x in (pagina_pueblo(c) for c in PUEBLOS) if x]
    css = re.search(r'<style>(.*?)</style>', cabeza('', '', 'municipio/', [], 1, ''), re.S).group(1)   # la hoja compartida de las fichas de pueblo
    (ROOT / CSS_FICHA).write_text(css.strip() + '\n' + PUEBLO_CSS + '\n', encoding='utf-8')
    pags += [pagina_barrio(c, b, bs) for c, bs in BARRIOS.items() for b in bs if b['ficha']]
    rutas_b = [(b['nombre'], ruta_barrio(c, b)) for c, bs in BARRIOS.items() for b in bs if b['ficha']]
    idx = {r: k for k, (_, r) in enumerate(rutas_b)}
    (ROOT / 'generales-2026' / 'data' / 'barrios.json').write_text(json.dumps(   # para el enlace «Ver el barrio» de la ficha del mapa
        {'r': rutas_b, 's': {t: idx[ruta_barrio(c, b)] for c, bs in BARRIOS.items() for b in bs if b['ficha'] for t in b['secciones']}},
        ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (ROOT / 'src' / 'ciudades.json').write_text(json.dumps(CIUDADES, ensure_ascii=False, indent=0, sort_keys=True), encoding='utf-8')
    (ROOT / 'src' / 'ciudades_nombres.json').write_text(json.dumps({c: [_nom(c), c[:2]] for c in CIUDADES}, ensure_ascii=False, indent=0, sort_keys=True), encoding='utf-8')
    pags += [indice(resumen), tema_renta(resumen), tema_seccion(resumen), tema_29n(resumen), tema_participacion(resumen), tema_municipios(resumen), tema_censo(resumen), tema_como_se_vota(), tema_votar(), tema_tarjeta(), tema_mesa(), tema_correo(), tema_calle(), tema_resultados(resumen), tema_participacion_horas()]
    pags += [municipios_indice(), barrios_indice()] + [municipios_provincia(p) for p in sorted({c[:2] for c in CIUDADES})]
    pags += [temas_indice()] + [tema_hub(t, d) for t, d in TEMAS.items()]
    # 26-11-2026: voto útil por circunscripción (votos de 2023, escaños de 2026), src/voto_util.py y voto_util_paginas.py
    import voto_util as VU
    import voto_util_paginas as VUP
    A = VU.todas()
    for p_, a_ in A.items():
        a_['n'] = PROV_NOMBRE[p_]
    T_ = dict(cabeza=cabeza, migas_html=migas_html, faq=faq, ld_pagina=ld_pagina, PIE=PIE, ruta_provincia=ruta_provincia, PROV_NOMBRE=PROV_NOMBRE,
              PROV_CCAA=PROV_CCAA, CCAA=CCAA, COLOR=T.COLOR, nombre_t=lambda p_: con_alias(PROV_NOMBRE[p_], ALIAS_PROV.get(p_)), fecha=fecha,
              esquema=esquema, LASTMOD=LASTMOD, BASE=BASE, clave=slug,
              historia=VU.historia, MUN=T.MUN, CIUDADES=CIUDADES)
    pags += [VUP.pagina(p_, a_, T_) for p_, a_ in A.items()] + [VUP.indice(A, T_)]
    for ruta, html in pags + redirecciones():
        f = ROOT / ruta / 'index.html'
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(html, encoding='utf-8')
    for sec in ('elecciones', 'municipio', 'temas'):   # un sitemap por carpeta: solo puede listar URL de su carpeta
        rutas = sorted(r for r, _ in pags if r.startswith(sec + '/'))
        if sec == 'elecciones':   # «Elecciones <comunidad> 2027», que escribe src/elecciones_2027.py
            rutas = sorted(set(rutas) | {f'elecciones/autonomicas-2027/{p.parent.name}/' for p in (ROOT / 'elecciones/autonomicas-2027').glob('*/index.html')})
        (ROOT / sec / 'sitemap.xml').write_text(sitemap(rutas), encoding='utf-8')
    (OUT / 'llms.txt').write_text(llms(resumen), encoding='utf-8')
    portada()
    esquema.main()
    print(f'territorios: {len(pags)} páginas en elecciones/, municipio/ y temas/')


if __name__ == '__main__':
    main()
