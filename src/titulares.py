"""Tipografía de los titulares (H1) en todas las páginas del sitio.

Nacho, 16-12-2026: los titulares dejan de ir en IBM Plex Sans y pasan a una fuente poco vista en otras
webs. Primero Gloock (#941); el mismo día, Petrona 800 (serif compacta, licencia SIL OFL), que es la actual.
La fuente se sirve desde el propio dominio (/fuentes/), sin pedir nada a Google Fonts:
una sola descarga pequeña (subconjunto latin, 24 KB) que el navegador precarga. El subconjunto latin
cubre castellano y catalán (ñ, ç, à, ·); un carácter fuera de él saldría en la fuente de respaldo.

El script deja en el <head> de cada página, justo antes de </head>, el bloque
<style id="tipo-titulares"> (y su <link rel="preload">). Al ir el último gana a las reglas de h1 de cada
plantilla; font-family y font-weight van con !important porque algunas plantillas fijan el h1 con
selectores más específicos. No toca el texto de ningún título.

Es idempotente. src/iconos.py lo llama al terminar (y a iconos lo llaman src/seo.py, los flujos de
encuestas y src/girona/hora_29n.py), así que cualquier regeneración lo vuelve a aplicar. También se
puede lanzar solo:

    python3 src/titulares.py

Para cambiar de fuente: sustituir /fuentes/titulares-latin.woff2 y ajustar PESO y RESPALDO.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent

NOMBRE = 'Titulares'          # nombre interno de la familia; la fuente real son los .woff2 de /fuentes/
PESO = 800            # Petrona ExtraBold; solo se sirve este peso
RESPALDO = 'Georgia,"Times New Roman",serif'
LATIN = '/fuentes/titulares-latin.woff2?v=petrona'   # cambiar ?v= al cambiar de fuente (caché)

BLOQUE = (
    f'<link rel="preload" href="{LATIN}" as="font" type="font/woff2" crossorigin data-tipo-titulares>\n'
    '<style id="tipo-titulares">'
    f'@font-face{{font-family:"{NOMBRE}";src:url({LATIN}) format("woff2");font-weight:{PESO};font-display:swap}}'
    f'h1{{font-family:"{NOMBRE}",{RESPALDO}!important;font-weight:{PESO}!important;letter-spacing:-.01em}}'
    '</style>\n'
)
VIEJO = re.compile(r'<link rel="preload"[^>]*data-tipo-titulares>\n?|<style id="tipo-titulares">.*?</style>\n?', re.S)


def paginas():
    vistos = set()
    for f in sorted(ROOT.glob('*.html')):
        vistos.add(f)
        yield f
    for d in sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith('.')):
        if d.name in ('src', 'node_modules'):
            continue
        for f in sorted(d.rglob('*.html')):
            partes = f.relative_to(ROOT).parts
            if 'src' in partes or f in vistos:
                continue
            yield f


def procesa(f):
    s0 = f.read_text(encoding='utf-8')
    if '<h1' not in s0:
        return False
    fin = s0.find('</head>')
    if fin < 0:
        return False
    cab = VIEJO.sub('', s0[:fin])
    s = cab.rstrip('\n') + '\n' + BLOQUE + s0[fin:]
    if s != s0:
        f.write_text(s, encoding='utf-8')
        return True
    return False


def main():
    n = sum(procesa(f) for f in paginas())
    print(f'titulares: {n} páginas actualizadas (tipografía de los H1)')


if __name__ == '__main__':
    main()
