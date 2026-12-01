"""Quién se sentó en el Consejo Europeo por cada Estado miembro, 1975-2026, y su familia política.

Fuente: la cronología de miembros de Wikipedia (Template:European Council Members Timeline, revisión del 30-11-2026:
https://en.wikipedia.org/wiki/Template:European_Council_Members_Timeline), que colorea a cada jefe de Estado o de Gobierno
por el grupo del Parlamento Europeo de su partido. La agrupamos en cinco familias:
  izq: socialdemócratas (S&D/PSE), izquierda radical y verdes
  lib: liberales (Renew/ALDE)
  epp: Partido Popular Europeo
  dra: conservadores y derecha nacionalista o radical (ECR, Patriotas por Europa y sus predecesores, como la UEN)
  ind: independientes y tecnócratas
Correcciones propias (columna «nota»), para que cada líder cuente con la familia de su partido EN ESA FECHA:
  - Orbán (Hungría): PPE hasta el 18-3-2021, cuando Fidesz dejó el PPE; después, derecha radical (no inscritos y Patriotas).
  - Christodoulides (Chipre): independiente, como lo cuenta Le Grand Continent (Wikipedia lo pone en el PPE).
  - Papadopoulos (Chipre, 2004-2008): liberal; el eurodiputado de su partido, DIKO, se sentaba en el grupo liberal en 2004-2009.
  - Ahern (Irlanda, 1997-2008): liberal. Fianna Fáil, partido de centro, estuvo en el grupo UEN hasta 2009 y desde entonces
    con los liberales; contarlo con la derecha radical por la UEN lo pondría junto a partidos con los que no se parece.
Uso, desde la raíz: python3 actualidad/src/resumenes/consejo_europeo_datos.py /ruta/plantilla.txt   (el wikitexto, con ?action=raw)
"""
import csv
import datetime as dt
import pathlib
import re
import sys

FAM = {'S&D': 'izq', 'LFT': 'izq', 'GRN': 'izq', 'LIB': 'lib', 'EPP': 'epp', 'CON': 'dra', 'PfE': 'dra', 'UNA': 'ind'}
HOY = '2026-11-30'


def main(ruta):
    pd = open(ruta, encoding='utf-8').read().split('PlotData =')[1]
    bar, filas = None, []
    f = lambda s: HOY if s == '$today' else dt.datetime.strptime(s, '%d/%m/%Y').date().isoformat()
    for linea in pd.split('\n'):
        m = re.match(r'\s*bar:(\w+)', linea)
        if m:
            bar = m.group(1); continue
        m = re.search(r'color:(\S+) from:(\S+) till:(\S+)\s+text:"\[\[([^|\]]+)(?:\|([^\]]+))?', linea)
        if m and bar not in ('1', '2'):
            c, de, ha, art, nom = m.groups()
            filas.append(dict(pais=bar, lider=art, desde=f(de), hasta=f(ha), grupo=c, familia=FAM[c], nota=''))
    out = []
    for r in filas:
        if r['lider'] == 'Viktor Orbán':
            a, b = dict(r), dict(r)
            a.update(hasta='2021-03-18', familia='epp', nota='Fidesz, en el PPE hasta el 18-3-2021')
            b.update(desde='2021-03-18', familia='dra', nota='Fidesz, fuera del PPE desde el 18-3-2021')
            out += [a, b]; continue
        if r['lider'] == 'Nikos Christodoulides':
            r.update(familia='ind', nota='independiente, como en Le Grand Continent')
        if r['lider'] == 'Bertie Ahern':
            r.update(familia='lib', nota='Fianna Fáil, de centro, en el grupo UEN hasta 2009 y liberal después')
        if r['lider'] == 'Tassos Papadopoulos':
            r.update(familia='lib', nota='DIKO, con el grupo liberal en 2004-2009')
        out.append(r)
    dest = pathlib.Path(__file__).parent / 'datos' / 'consejo_europeo_miembros.csv'
    with open(dest, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print('escrito', dest, len(out))


if __name__ == '__main__':
    main(sys.argv[1])
