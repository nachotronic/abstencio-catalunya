"""Recuadro «Inserta este mapa» de las páginas de municipio (Nacho, 30-11): el código <iframe> del mapa de ese municipio solo,
sección a sección y sin los de alrededor (insertar/?t=<código INE>), con un botón para copiarlo.
Lo usan src/territorios.py (pagina_ciudad) y src/insertar_municipio_parche.py (para no regenerar las 3.000 páginas)."""
from html import escape

ESTILO = ('border:1px solid var(--rule,#ddd);border-left:4px solid var(--accent,#b3261e);border-radius:6px;'
          'padding:10px 14px;margin:1rem 0 1.4rem;font-family:var(--sans,system-ui);font-size:.92rem')


def codigo(cod, nombre):
    return (f'<iframe src="https://mapaelectoral.es/insertar/?t={cod}" width="100%" height="800" style="border:0;max-width:100%" '
            f'loading="lazy" title="Mapa electoral de {escape(nombre)} por sección censal"></iframe>')


def bloque(cod, nombre, raiz):
    copia = ("var t=this.parentNode.querySelector('textarea'),b=this;t.select();"
             "(navigator.clipboard?navigator.clipboard.writeText(t.value):Promise.reject()).catch(function(){document.execCommand('copy')})"
             ".then(function(){b.textContent='Copiado'})")
    return (f'<div class="insertar-mun" id="insertar-mapa" style="{ESTILO}">'
            f'<p style="margin:0 0 6px"><b>Inserta el mapa de {escape(nombre)} en tu web.</b> Solo {escape(nombre)}, sección censal a sección censal, '
            f'sin los municipios de alrededor, con el resultado de cada elección. '
            f'<a href="{raiz}insertar/?t={cod}" target="_blank" rel="noopener">Ver cómo queda</a></p>'
            f'<textarea readonly rows="3" aria-label="Código para insertar el mapa de {escape(nombre)}" '
            'style="width:100%;box-sizing:border-box;font:12px/1.45 var(--mono,ui-monospace,monospace);color:inherit;background:transparent;'
            f'border:1px solid var(--rule,#ddd);border-radius:6px;padding:6px 8px;resize:vertical">{escape(codigo(cod, nombre))}</textarea>'
            f'<button type="button" onclick="{escape(copia)}" style="font:600 .9rem var(--sans,system-ui);margin-top:6px;padding:6px 12px;'
            'border:1px solid var(--accent,#b3261e);border-radius:999px;background:transparent;color:inherit;cursor:pointer">Copiar código</button></div>')
