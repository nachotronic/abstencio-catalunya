#!/usr/bin/env python3
"""Cabeceras congeladas de las 52 páginas /encuestas/<provincia>/ (Nacho, 30-11-2026: «Arregla lo antes posible»).

Pasado el 29N, la actualización automática de encuestas no debe cambiar el title, la descripción, el og:title, el
og:description, la descripción de los datos estructurados ni el H1 de las páginas de provincia ya indexadas. Este
script los devuelve a los guardados en encuestas/src/cabeceras_congeladas.json (los del 23-11-2026, antes de la
actualización del 30-11). Lo ejecuta encuestas.yml después de encuestas/src/construir.py.

  python3 src/congelar_cabeceras_encuestas.py            # aplica las cabeceras guardadas
  python3 src/congelar_cabeceras_encuestas.py --guardar  # guarda las de los ficheros actuales (solo para crear el JSON)
"""
import json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON = os.path.join(RAIZ, 'encuestas', 'src', 'cabeceras_congeladas.json')
PATRONES = {
    'title': r'<title>.*?</title>',
    'description': r'<meta name="description" content="[^"]*">',
    'og_title': r'<meta property="og:title" content="[^"]*">',
    'og_description': r'<meta property="og:description" content="[^"]*">',
    'ld_description': r'^  "description": ".*?",$',
    'h1': r'<h1[^>]*>.*?</h1>',
}


def extrae(html):
    out = {}
    for k, p in PATRONES.items():
        m = re.search(p, html, flags=re.M | re.S)
        if m:
            out[k] = m.group(0)
    return out


def main():
    if '--guardar' in sys.argv:
        rutas = [l.strip() for l in sys.stdin if l.strip()]
        d = {r: extrae(open(os.path.join(RAIZ, r), encoding='utf-8').read()) for r in rutas}
        json.dump(d, open(JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'{len(d)} páginas guardadas en {JSON}')
        return
    d = json.load(open(JSON, encoding='utf-8'))
    n = 0
    for r, cab in d.items():
        f = os.path.join(RAIZ, r)
        if not os.path.exists(f):
            continue
        html = open(f, encoding='utf-8').read()
        nuevo = html
        for k, v in cab.items():
            nuevo = re.sub(PATRONES[k], lambda m: v, nuevo, count=1, flags=re.M | re.S)
        if nuevo != html:
            open(f, 'w', encoding='utf-8').write(nuevo); n += 1
    print(f'cabeceras congeladas: {n} de {len(d)} páginas de provincia restauradas')


if __name__ == '__main__':
    main()
