"""Añade a las páginas de municipio ya publicadas el recuadro «Inserta el mapa de … en tu web» (src/insertar_municipio.py)
justo debajo del enlace «Ver … en el mapa por sección censal», igual que lo pone src/territorios.py al regenerarlas.
No toca nada más (ni título, ni H1, ni fechas). Se puede ejecutar varias veces: no lo pone dos veces."""
import html, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import insertar_municipio as INS  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PAT = re.compile(r'<p><a class="vermapa" href="((?:\.\./)+)\?m=(\d{5})">Ver (.+?) (?:calle a calle )?en el mapa por sección censal</a></p>')

n = 0
for f in sorted((RAIZ / 'municipio').rglob('index.html')):
    s = f.read_text(encoding='utf-8')
    if 'id="insertar-mapa"' in s:
        continue
    m = PAT.search(s)
    if not m:
        continue
    raiz, cod, nombre = m.group(1), m.group(2), html.unescape(m.group(3))
    s = s[:m.end()] + INS.bloque(cod, nombre, raiz) + s[m.end():]
    f.write_text(s, encoding='utf-8')
    n += 1
print(n, 'páginas')
