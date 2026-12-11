"""Bloques de las municipales en las fichas de municipio ya publicadas (/municipio/<provincia>/<municipio>/).

Nacho, 11-12-2026: adaptar las fichas que ya tenemos para las municipales del 23 de mayo de 2027, sin tocar título,
H1, URL ni descripción. Este script añade dos bloques al cuerpo de cada ficha:

1. «Elecciones municipales del 23 de mayo de 2027 en X», encima del enlace al mapa: el reparto del ayuntamiento en
   2023 lista a lista (votos, porcentaje y concejales) con los datos de src/municipales_2023/m2023.json.
2. «Quién vive en X y quién gobierna», al final (antes de «Más datos»): datos demográficos del INE y la corporación
   que salió de las urnas en 2023.

De momento solo en las fichas del piloto (PILOTO). Se puede ejecutar varias veces: sustituye sus propios bloques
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
       '.m23 .bajo td{color:var(--muted,#666)}</style>')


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
    may = lambda w: '-'.join(x[:1].upper() + x[1:] for x in w.split('-'))  # noqa: E731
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
    ls = r['l']
    top = ls[0]
    if not r['emp']:
        s, _ = nombre_lista(top[0], top[1])
        h.append(f'<p><span class="tipo t-dato">Dato</span>La lista más votada fue {escape(s)}, con {pct(top[3] / valido)} del voto válido y {top[4]} '
                 f'concejal{"es" if top[4] != 1 else ""}: {"mayoría absoluta" if top[4] >= may else f"le faltaron {may - top[4]} para la mayoría absoluta"}.</p>')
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
                     f'<td class="n">{"—" if r["emp"] else c}</td></tr>')
    if len(resto) > 1:
        vr = sum(l[3] for l in resto)
        filas.append(f'<tr class=bajo><td>Otras {len(resto)} candidaturas<span class="nom">{escape(", ".join(l[0] for l in resto))}</span></td>'
                     f'<td class="n">{num(vr)}</td><td class="n">{pct(vr / valido)}</td><td class="n">0</td></tr>')
    h.append(f'<table><caption>Voto y concejales por candidatura en {escape(nombre)}, municipales del 28 de mayo de 2023</caption>'
             '<thead><tr><th scope="col">Candidatura</th><th scope="col" class="n">Votos</th><th scope="col" class="n">Voto</th>'
             '<th scope="col" class="n">Concejales</th></tr></thead><tbody>'
             + ''.join(filas) + '</tbody></table>')
    nota = ('Porcentajes sobre el voto válido (candidaturas y en blanco). Las listas con menos del 5 % del voto válido no entran en el reparto. '
            'Concejales calculados con los artículos 179 y 180 de la Ley Electoral (LOREG) a partir de los votos oficiales del Ministerio del Interior.')
    if r['emp']:
        nota += ' En este municipio hubo empate en el último concejal y el reparto se comprueba a mano antes de publicarlo.'
    h.append(f'<p class="leyenda">{nota}</p></section><!--m23:b-->')
    return ''.join(h)


def fila(nombre, valor):
    return f'<tr><th scope="row">{nombre}</th><td class="n">{valor}</td></tr>'


def bloque_c(cod, nombre):
    r, d = M.get(cod), MUN.get(cod)
    if not d:
        return ''
    f = lambda k: float(d[k]) if d.get(k) not in (None, '') else None  # noqa: E731
    filas = []
    if f('poblacion'):
        filas.append(fila('Habitantes (padrón del INE, 1-1-2023)', num(f('poblacion'))))
    if f('edad_media'):
        filas.append(fila('Edad media', f'{f("edad_media"):.1f} años'.replace('.', ',')))
    if f('menores18') is not None:
        filas.append(fila('Menores de 18 años', pct(f('menores18'))))
    if f('mayores65') is not None:
        filas.append(fila('Mayores de 65 años', pct(f('mayores65'))))
    if f('extranjeros') is not None:
        filas.append(fila('Población extranjera', pct(f('extranjeros'))))
    if f('renta_uc'):
        filas.append(fila('Renta neta por unidad de consumo', num(f('renta_uc')) + ' €'))
    if f('estudios_sup_2021') is not None:
        filas.append(fila('Adultos con estudios superiores (2021)', pct(f('estudios_sup_2021'))))
    if f('paro_2021') is not None:
        filas.append(fila('Paro (2021)', pct(f('paro_2021'))))
    h = [f'<!--m23:c--><section class="m23" id="vecinos-y-gobierno" aria-labelledby="m23-v"><h2 id="m23-v">Quién vive en {escape(nombre)} y quién gobierna</h2>']
    if filas:
        h.append(f'<table><caption>{escape(nombre)} en cifras</caption><tbody>' + ''.join(filas) + '</tbody></table>'
                 '<p class="leyenda">Fuentes: INE, padrón municipal (habitantes); Atlas de Distribución de Renta de los Hogares, 2023 (edad, '
                 'menores, mayores, población extranjera y renta); Censo de Población 2021 (estudios y paro).</p>')
    if r and not r['ab'] and not r['emp']:
        cs = [l for l in r['l'] if l[4]]
        h.append(f'<h3>El ayuntamiento que salió de las urnas en 2023</h3><p><span class="tipo t-dato">Dato</span>{r["n"]} concejales: '
                 + '; '.join(f'{escape(l[0])}, {l[4]}' for l in cs) + '.</p>')
    h.append('<p><strong>Alcalde o alcaldesa:</strong> pendiente. El nombre y los cambios del mandato (mociones de censura, pactos) '
             'se añadirán con el registro oficial del Ministerio de Política Territorial.</p></section><!--m23:d-->')
    return ''.join(h)


QUITA = re.compile(r'<!--m23:a-->.*?<!--m23:b-->|<!--m23:c-->.*?<!--m23:d-->', re.S)
VERMAPA = re.compile(r'<p><a class="vermapa" href="(?:\.\./)+\?m=(\d{5})">')


def main():
    rutas = {}
    for f in (RAIZ / 'municipio').glob('*/*/index.html'):
        s = f.read_text(encoding='utf-8')
        m = VERMAPA.search(s)
        if m:
            rutas[m.group(1)] = f
    for cod in PILOTO:
        f = rutas[cod]
        s = QUITA.sub('', f.read_text(encoding='utf-8'))
        nombre = re.search(r'<h1 data-miga="([^"]+)"', s).group(1)
        import html as _h
        nombre = _h.unescape(nombre)
        m = VERMAPA.search(s)
        s = s[:m.start()] + bloque_a(cod, nombre) + s[m.start():]
        i = s.find('<h2>Más datos</h2>')
        s = s[:i] + bloque_c(cod, nombre) + s[i:]
        f.write_text(s, encoding='utf-8')
        print(cod, f.relative_to(RAIZ), f.stat().st_size)


if __name__ == '__main__':
    main()
