"""Bloques de las municipales en las fichas de municipio ya publicadas (/municipio/<provincia>/<municipio>/).

Nacho, 11-12-2026: adaptar las fichas que ya tenemos para las municipales del 23 de mayo de 2027, sin tocar título,
H1, URL ni descripción. Este script añade dos bloques al cuerpo de cada ficha:

1. «Elecciones municipales del 23 de mayo de 2027 en X», encima del enlace al mapa: el reparto del ayuntamiento en
   2023 lista a lista (votos, porcentaje y concejales) con los datos de src/municipales_2023/m2023.json.
2. «Quién vive en X y quién gobierna», al final (antes de «Más datos»): datos demográficos del INE y la corporación
   que salió de las urnas en 2023.

En todas las fichas de municipio (piloto de nueve en el PR #905; Nacho, 11-12: «extiende»). Se puede ejecutar varias veces: sustituye sus propios bloques
(entre los comentarios <!--m23:a--> y <!--m23:b-->) y no toca nada más.

Uso:  python3 src/municipales_2023/fichas.py
"""
import csv, json, pathlib, re, sys
from html import escape

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
sys.path.insert(0, str(RAIZ / 'generales-2026' / 'src'))
from partidos import FAMILIAS, PROPIAS  # noqa: E402

COLOR = {c: col for c, _, col in FAMILIAS + PROPIAS}
COLOR['OTROS'] = '#8a8486'
PILOTO = ['28079', '46250', '50297', '41038', '31907', '02009', '20040', '19007', '09411']
M = json.loads((AQUI / 'm2023.json').read_text(encoding='utf-8'))
MUN = {r['mun_code']: r for r in csv.DictReader(open(RAIZ / 'generales-2026' / 'descargas' / 'municipios.csv', encoding='utf-8'))}

CSS = ('<style>.m23 table{width:100%;border-collapse:collapse;font:15px var(--sans,inherit)}.m23 th,.m23 td{padding:.3em .4em;border-top:1px solid var(--line,#ddd);text-align:left;vertical-align:top}'
       '.m23 td.n,.m23 th.n{text-align:right;white-space:nowrap}.m23 .pt{display:inline-block;width:.7em;height:.7em;border-radius:50%;margin-right:.35em}'
       '.m23 .nom{display:block;font-size:12px;color:var(--muted,#666)}.m23 .bar{display:block;height:8px;border-radius:2px;min-width:1px;margin-top:.25em}'
       '.m23 .esc{display:flex;flex-wrap:wrap;gap:3px;margin:.6em 0 .3em}.m23 .esc i{width:14px;height:14px;border-radius:3px;display:block}'
       '.m23 .bajo td{color:var(--muted,#666)}.m23 .ico{width:1.15em;height:1.15em;fill:currentColor;vertical-align:-.2em;margin-right:.5em;opacity:.75}</style>')


def pct(x, d=1):
    return f'{x * 100:.{d}f}'.replace('.', ',') + ' %'


def num(x):
    return f'{int(round(x)):,}'.replace(',', '.')


MINUS = {'de', 'del', 'la', 'las', 'los', 'el', 'y', 'i', 'e', 'en', 'por', 'para', 'con', 'a', 'al', 'per', 'les', 'els', 'da', 'do', 'dos', 'das', 'eta'}


def titulo(t):
    """«PARTIDO POPULAR DE MADRID» -> «Partido Popular de Madrid»."""
    if not t.isupper():
        return t
    ps = t.lower().split(' ')
    def may(w):
        if w.startswith('(') and w.endswith(')') and len(w) <= 12:   # siglas entre paréntesis: (ERC-AM), (PSOE)
            return w.upper()
        return '-'.join(x[:1].upper() + x[1:] for x in w.split('-'))
    return ' '.join(w if (i and w in MINUS) else may(w) for i, w in enumerate(ps))


def nombre_lista(sig, nom):
    """Siglas de Interior; el nombre completo debajo cuando aporta algo."""
    s = sig.strip() or nom.strip()
    extra = nom.strip() if nom.strip() and nom.strip().upper() != s.upper() else ''
    return s, extra


def bloque_a(cod, nombre):
    r = M.get(cod)
    if not r:
        return ''
    vot = r['bl'] + r['nu'] + r['vc']   # papeletas según el acta de cada mesa
    valido = r['bl'] + sum(l[3] for l in r['l'])
    n = r['n']
    may = n // 2 + 1
    h = [f'<!--m23:a--><section class="m23" id="municipales" aria-labelledby="m23-t">{CSS}'
         f'<h2 id="m23-t">Elecciones municipales del 23 de mayo de 2027 en {escape(nombre)}</h2>']
    h.append(f'<p><span class="tipo t-dato">Dato</span>{escape(nombre)} elige a su ayuntamiento el 23 de mayo de 2027. '
             f'En 2023 se repartieron {n} concejales{"" if r["ab"] else f" y la mayoría absoluta era de {may}"}. '
             'El número de 2027 depende de la población oficial a 1 de enero de 2026.</p>')
    h.append(f'<h3>Resultado de las municipales del 28 de mayo de 2023</h3>')
    h.append(f'<p><span class="tipo t-dato">Dato</span>Votaron {num(vot)} de {num(r["censo"])} electores ({pct(vot / r["censo"])}). '
             f'Votos en blanco: {num(r["bl"])}; nulos: {num(r["nu"])}.</p>')
    if r['ab']:
        h.append('<p>En los municipios de hasta 250 habitantes se vota con listas abiertas: cada elector marca hasta '
                 f'{4 if n == 5 else 2} nombres, no una lista, así que los concejales no se reparten en proporción a los votos de cada partido.</p>'
                 '</section><!--m23:b-->')
        return ''.join(h)
    ls = sorted(r['l'], key=lambda l: (-l[3], -l[4], l[0]))
    top = ls[0]
    if not r.get('emp'):
        s, _ = nombre_lista(top[0], top[1])
        empatan = [l for l in ls if l[3] == top[3]]
        if len(empatan) > 1:   # empate a votos: decide el reparto (art. 163 LOREG, sorteo si persiste)
            h.append('<p><span class="tipo t-dato">Dato</span>Empataron a votos, con ' + pct(top[3] / valido) + ' del voto válido cada una, '
                     + ' y '.join(escape(nombre_lista(l[0], l[1])[0]) + f' ({l[4]} concejal{"es" if l[4] != 1 else ""})' for l in empatan) + '.</p>')
            if r.get('sorteo'):   # el fichero de Interior trae el reparto provisional; aquí va el resultado del sorteo (datos.py, SORTEOS)
                so = r['sorteo']
                h.append(f'<p><span class="tipo t-dato">Dato</span>El concejal empatado se sorteó {escape(so["como"])} y lo ganó el {escape(so["gana"])}, '
                         f'que se quedó también la alcaldía (<a href="{escape(so["fuente"][1])}">{escape(so["fuente"][0])}</a>). '
                         'El fichero de resultados de Interior recoge el resultado provisional, no el del sorteo.</p>')
        else:
            falta = may - top[4]
            h.append(f'<p><span class="tipo t-dato">Dato</span>La lista más votada fue {escape(s)}, con {pct(top[3] / valido)} del voto válido y {top[4]} '
                     f'concejal{"es" if top[4] != 1 else ""}: ' + ('mayoría absoluta' if falta <= 0 else f'le falt{"ó" if falta == 1 else "aron"} {falta} para la mayoría absoluta') + '.</p>')
        h.append('<div class="esc" role="img" aria-label="Concejales por lista en 2023">'
                 + ''.join(f'<i style="background:{COLOR.get(l[2], "#8a8486")}" title="{escape(l[0])}"></i>' for l in ls for _ in range(l[4])) + '</div>')
    mx = top[3]
    filas = []
    resto = [l for l in ls if l[4] == 0 and l[3] < 0.01 * valido]   # las listas de menos del 1 %, sin concejales, en una fila
    vistas = [l for l in ls if l not in resto] if len(resto) > 1 else ls
    for sig, nom, fam, v, c in vistas:
        s, extra = nombre_lista(sig, nom)
        col = COLOR.get(fam, '#8a8486')
        bajo = v < 0.05 * valido
        filas.append(f'<tr{" class=bajo" if bajo else ""}><td><span class="pt" style="background:{col}"></span>{escape(s)}'
                     + (f'<span class="nom">{escape(titulo(extra))}</span>' if extra else '')
                     + f'<span class="bar" style="width:{max(1, round(v / mx * 100))}%;background:{col}"></span>'
                     + f'</td><td class="n">{num(v)}</td><td class="n">{pct(v / valido)}</td>'
                     f'<td class="n">{"—" if r.get("emp") else c}</td></tr>')
    if len(resto) > 1:
        vr = sum(l[3] for l in resto)
        filas.append(f'<tr class=bajo><td>Otras {len(resto)} candidaturas<span class="nom">{escape(", ".join(l[0] for l in resto))}</span></td>'
                     f'<td class="n">{num(vr)}</td><td class="n">{pct(vr / valido)}</td><td class="n">0</td></tr>')
    h.append(f'<table><caption>Voto y concejales por candidatura en {escape(nombre)}, municipales del 28 de mayo de 2023</caption>'
             '<thead><tr><th scope="col">Candidatura</th><th scope="col" class="n">Votos</th><th scope="col" class="n">Voto</th>'
             '<th scope="col" class="n">Concejales</th></tr></thead><tbody>'
             + ''.join(filas) + '</tbody></table>')
    nota = ('Porcentajes sobre el voto válido (candidaturas y en blanco). Las listas con menos del 5 % del voto válido no entran en el reparto. '
            'Fuente: Ministerio del Interior, resultados oficiales por municipio (votos y concejales electos).')
    if r.get('emp'):
        nota += ' En este municipio hubo empate en el último concejal y el reparto se comprueba a mano antes de publicarlo.'
    h.append(f'<p class="leyenda">{nota}</p></section><!--m23:b-->')
    return ''.join(h)


ICONOS = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="i-pob" viewBox="0 0 24 24"><path d="M8 7a3 3 0 1 0 0-6 3 3 0 0 0 0 6zm8 0a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM2 16c0-3.3 2.7-6 6-6s6 2.7 6 6zm12.5 0c0-1.8-.6-3.4-1.6-4.7A5 5 0 0 1 22 16z"/></symbol><symbol id="i-edad" viewBox="0 0 24 24"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 2a8 8 0 1 1 0 16 8 8 0 0 1 0-16zm-1 3v6l5 3 1-1.6-4-2.4V7z"/></symbol><symbol id="i-nino" viewBox="0 0 24 24"><path d="M12 6a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM8 8h8l-1 7h-2v7h-2v-7H9z"/></symbol><symbol id="i-mayor" viewBox="0 0 24 24"><path d="M10 6a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM7 8h6l1 6h-2l-.5 8h-2.5l-.5-8H7zm9.5 2H18v12h-1.5z"/></symbol><symbol id="i-ext" viewBox="0 0 24 24"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm6.9 9h-3a15 15 0 0 0-1.3-5.6A8 8 0 0 1 18.9 11zM12 4c.9 1.2 1.8 3.6 2 7h-4c.2-3.4 1.1-5.8 2-7zM9.4 5.4A15 15 0 0 0 8.1 11h-3a8 8 0 0 1 4.3-5.6zM5.1 13h3a15 15 0 0 0 1.3 5.6A8 8 0 0 1 5.1 13zM12 20c-.9-1.2-1.8-3.6-2-7h4c-.2 3.4-1.1 5.8-2 7zm2.6-1.4a15 15 0 0 0 1.3-5.6h3a8 8 0 0 1-4.3 5.6z"/></symbol><symbol id="i-fuera" viewBox="0 0 24 24"><path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></symbol><symbol id="i-renta" viewBox="0 0 24 24"><path d="M15 4a8 8 0 0 0-7.4 5H4v2h3.1a8 8 0 0 0 0 2H4v2h3.6A8 8 0 0 0 15 20a8 8 0 0 0 5-1.8l-1.3-1.5A6 6 0 0 1 9.8 15H15v-2H9.1a6 6 0 0 1 0-2H15V9H9.8a6 6 0 0 1 8.9-1.7L20 5.8A8 8 0 0 0 15 4z"/></symbol><symbol id="i-est" viewBox="0 0 24 24"><path d="M12 3 1 9l11 6 9-4.9V17h2V9zM5 13.2V17l7 4 7-4v-3.8L12 17z"/></symbol><symbol id="i-paro" viewBox="0 0 24 24"><path d="M10 2h4a2 2 0 0 1 2 2v2h4a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4V4a2 2 0 0 1 2-2zm4 4V4h-4v2z"/></symbol></svg>'


def fila(icono, nombre, valor):
    return (f'<tr><th scope="row"><svg class="ico" aria-hidden="true"><use href="#i-{icono}"/></svg>{nombre}</th>'
            f'<td class="n">{valor}</td></tr>')


def bloque_c(cod, nombre):
    r, d = M.get(cod), MUN.get(cod)
    if not d:
        return ''
    f = lambda k: float(d[k]) if d.get(k) not in (None, '') else None  # noqa: E731
    filas = []
    if f('poblacion'):
        filas.append(fila('pob', 'Habitantes (padrón del INE, 1-1-2023)', num(f('poblacion'))))
    if f('edad_media'):
        filas.append(fila('edad', 'Edad media', f'{f("edad_media"):.1f} años'.replace('.', ',')))
    if f('menores18') is not None:
        filas.append(fila('nino', 'Menores de 18 años', pct(f('menores18'))))
    if f('mayores65') is not None:
        filas.append(fila('mayor', 'Mayores de 65 años', pct(f('mayores65'))))
    if f('extranjeros') is not None:
        filas.append(fila('ext', 'Población extranjera', pct(f('extranjeros'))))
    if f('nacidos_fuera_2021') is not None:
        filas.append(fila('fuera', 'Nacidos fuera de España (2021)', pct(f('nacidos_fuera_2021'))))
    if f('renta_uc'):
        filas.append(fila('renta', 'Renta neta por unidad de consumo', num(f('renta_uc')) + ' €'))
    if f('estudios_sup_2021') is not None:
        filas.append(fila('est', 'Adultos con estudios superiores (2021)', pct(f('estudios_sup_2021'))))
    if f('paro_2021') is not None:
        filas.append(fila('paro', 'Paro (2021)', pct(f('paro_2021'))))
    h = [f'<!--m23:c--><section class="m23" id="vecinos-y-gobierno" aria-labelledby="m23-v">{"" if r else CSS}<h2 id="m23-v">Quién vive en {escape(nombre)} y quién gobierna</h2>']
    if filas:
        h.append(ICONOS + f'<table class="cifras"><caption>{escape(nombre)} en cifras</caption><tbody>' + ''.join(filas) + '</tbody></table>'
                 '<p class="leyenda">Fuentes: INE, padrón municipal (habitantes); Atlas de Distribución de Renta de los Hogares, 2023 (edad, '
                 'menores, mayores, población extranjera y renta); Censo de Población 2021 (nacidos fuera de España, estudios y paro).</p>')
    if r and not r['ab'] and not r.get('emp'):
        cs = [l for l in r['l'] if l[4]]
        h.append(f'<h3>El ayuntamiento que salió de las urnas en 2023</h3><p><span class="tipo t-dato">Dato</span>{r["n"]} concejales: '
                 + '; '.join(f'{escape(l[0])}, {l[4]}' for l in cs) + '.</p>')
    # El alcalde se añadirá cuando se cargue el registro del Ministerio de Política Territorial (Nacho 11-12:
    # mientras tanto, sin línea de «pendiente»).
    h.append('</section><!--m23:d-->')
    return ''.join(h)


QUITA = re.compile(r'<!--m23:a-->.*?<!--m23:b-->|<!--m23:c-->.*?<!--m23:d-->', re.S)
VERMAPA = re.compile(r'<p><a class="vermapa" href="(?:\.\./)+\?m=(\d{5})">')


def piezas_ciudad():
    """Ficha (municipio/<prov>/<mun>) -> pieza «<ciudad>-municipales-23m» que la enlaza (una sola ficha por pieza)."""
    m = {}
    for p in sorted((RAIZ / 'actualidad').glob('*-municipales-23m/index.html')):
        if p.parent.name.startswith('provincia-'):
            continue
        fs = {x for x in re.findall(r'href="\.\./\.\./municipio/([a-z0-9-]+/[a-z0-9-]+)/"', p.read_text(encoding='utf-8')) if x != 'barrios'}
        if len(fs) == 1:
            m[fs.pop()] = p.parent.name
    return m


def enlace_pieza(slug, nombre):
    return (f'<p class="m23-pieza"><a href="../../../actualidad/{slug}/">Elecciones municipales en {escape(nombre)}: '
            'quién gobierna y el resultado de 2023, sección a sección</a></p>')


def main():
    PIEZAS = piezas_ciudad()
    rutas = {}
    for f in (RAIZ / 'municipio').glob('*/*/index.html'):
        s = f.read_text(encoding='utf-8')
        m = VERMAPA.search(s)
        if m:
            rutas[m.group(1)] = f
    n, sin = 0, []
    for cod, f in sorted(rutas.items()):
        s = QUITA.sub('', f.read_text(encoding='utf-8'))
        nombre = re.search(r'<h1 data-miga="([^"]+)"', s).group(1)
        import html as _h
        nombre = _h.unescape(nombre)
        m = VERMAPA.search(s)
        bloque = bloque_a(cod, nombre)
        pieza = PIEZAS.get('/'.join(f.parent.parts[-2:]))
        if pieza and bloque:   # enlace a la pieza de la ciudad (búsquedas «quién gobierna en X», «municipales X»)
            bloque = bloque.replace('</section><!--m23:b-->', enlace_pieza(pieza, nombre) + '</section><!--m23:b-->')
        s = s[:m.start()] + bloque + s[m.start():]
        i = s.find('<h2>Más datos</h2>')
        if i < 0:
            i = s.find('<h2>Método y fuentes</h2>')
        if i < 0:
            sin.append(cod)
            continue
        s = s[:i] + bloque_c(cod, nombre) + s[i:]
        f.write_text(s, encoding='utf-8')
        n += 1
    print(n, 'fichas;', len(rutas) - n, 'sin tocar:', ' '.join(sin), '; sin datos de municipales:', ' '.join(c for c in rutas if c not in M))


if __name__ == '__main__':
    main()
