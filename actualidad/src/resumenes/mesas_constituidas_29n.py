"""Mesas electorales constituidas el 29N (pieza del 29-11-2026, Nacho: «Mesas constituidas? Haz una pieza de eso»).

- Constitución de mesas: avance de Interior (getAvancesTotales, registro TO: mesas totales, constituidas y suspendidas, censo
  total y censo de las mesas constituidas) que lee el Worker de la noche electoral; /estado da la línea TO tal cual, con la hora
  de Interior. Leída cada minuto desde las 9.55 en datos/mesas_constituidas_29n.csv.
- 2023: mesas del Congreso por municipio (data/censo/mesas_congreso_2023.csv, ficheros por mesa de Interior) y censo de
  de las mesas (avances de Interior por municipio, data/censo/avances_participacion.csv).
- Qué pasa si una mesa no se constituye: artículo 80 de la LOREG (BOE).
Uso, desde la raíz: python3 actualidad/src/resumenes/mesas_constituidas_29n.py
"""
import json

import pandas as pd

from comun import BASE, RAIZ, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v, d=1: n(v, d)
SLUG = 'mesas-constituidas-elecciones-generales-29n'
LOREG = 'https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672'

T = pd.read_csv(RAIZ / 'actualidad/src/resumenes/datos/mesas_constituidas_29n.csv', dtype={'hora_interior': str})
T = T.drop_duplicates('hora_interior').sort_values('hora_interior').reset_index(drop=True)
T['hora'] = T.hora_interior.str[6:8].str.lstrip('0') + '.' + T.hora_interior.str[8:10]
T['pct'] = T.constituidas / T.total * 100
U = T.iloc[-1]
TOTAL, CONST, SUSP = int(U.total), int(U.constituidas), int(U.suspendidas)
FALTAN = TOTAL - CONST
CENSO, CENSO_C = int(U.censo_total), int(U.censo_constituidas)
assert TOTAL == 61033 and SUSP == 0 and T.total.nunique() == 1 and T.censo_total.nunique() == 1
assert T.constituidas.is_monotonic_increasing
P0 = T.iloc[0]

M23 = pd.read_csv(RAIZ / 'data/censo/mesas_congreso_2023.csv', dtype={'mun_code': str})
MESAS23 = int(M23.mesas.sum())
assert MESAS23 == 60314
AV = pd.read_csv(RAIZ / 'data/censo/avances_participacion.csv', dtype={'mun_code': str})
CENSO23 = int(AV[AV.eleccion == '2023_07'].censo.sum())
assert CENSO23 == 35140881
MAS = TOTAL - MESAS23
EPM26, EPM23 = CENSO / TOTAL, CENSO23 / MESAS23

# Gráfico: mesas constituidas minuto a minuto (las que faltan, en barras)
filas = [(r.hora, r.total - r.constituidas) for r in T.itertuples()]
W, ml, alto = 440, 60, 22
mx = max(f for _, f in filas) or 1
svg = [f'<svg viewBox="0 0 {W} {alto * len(filas) + 8}" role="img" aria-label="Mesas sin constituir, minuto a minuto">']
for i, (h, f) in enumerate(filas):
    y = 4 + i * alto
    w = max(1.5, f / mx * (W - ml - 70))
    svg.append(f'<text x="{ml - 8}" y="{y + alto / 2 + 4:.1f}" text-anchor="end" class="lab">{h}</text>'
               f'<rect x="{ml}" y="{y + 4}" width="{w:.1f}" height="{alto - 8}" fill="var(--acc)" rx="2"><title>{h}: faltan {n(f)}</title></rect>'
               f'<text x="{ml + w + 6:.1f}" y="{y + alto / 2 + 4:.1f}" class="lab">{n(f)}</text>')
svg.append('</svg>')
g_min = figura(f'Mesas que faltaban por constituir, de {P0.hora} a {U.hora}',
               f'Mesas electorales del Congreso aún sin constituir en cada lectura del avance de Interior, de las {n(TOTAL)} de toda España',
               ''.join(svg), 'Fuente: Ministerio del Interior, constitución de mesas (avance de participación). Lectura propia cada minuto.',
               tabla=(['Hora', 'Constituidas', 'Faltan', 'Constituidas (%)', 'Electores de las constituidas'],
                      [[r.hora, n(r.constituidas), n(r.total - r.constituidas), p(r.pct, 2), n(r.censo_constituidas)] for r in T.itertuples()]))

TITULO = f'Mesas electorales del 29N: constituidas {n(CONST)} de {n(TOTAL)}, {n(MAS)} más que en 2023'
DEK = ((f'A las {U.hora} estaban constituidas todas las mesas menos {n(FALTAN)}' if FALTAN else f'A las {U.hora} estaban constituidas todas las mesas') + ', según el Ministerio del Interior, y ninguna suspendida. '
       'Si una mesa no se forma una hora después de abrir, la Junta Electoral de Zona convoca otra votación en los dos días siguientes.')
cuerpo = f'''<p data-tipo="dato">A las {U.hora} de este domingo estaban constituidas {n(CONST)} de las {n(TOTAL)} mesas electorales del Congreso, el {p(CONST / TOTAL * 100, 3)} %, según el avance del Ministerio del Interior. {"No faltaba ninguna" if FALTAN == 0 else f"Faltaban {n(FALTAN)}"}, y ninguna estaba suspendida. Las mesas constituidas reúnen a {n(CENSO_C)} de los {n(CENSO)} electores que Interior cuenta en el conjunto de las mesas.</p>
<p data-tipo="dato">A las {P0.hora}, la primera lectura que guardamos, faltaban {n(int(P0.total - P0.constituidas))}.</p>
{g_min}
<h2>Más mesas que en 2023</h2>
<p data-tipo="dato">En las generales de julio de 2023 hubo {n(MESAS23)} mesas para el Congreso, según los ficheros por mesa de Interior: este domingo hay {n(MAS)} más. El censo de las mesas también ha crecido: sumaba {n(CENSO23)} electores en 2023, según los avances de Interior por municipio, y {n(CENSO)} este domingo, según el avance de constitución de mesas. Cada mesa tiene de media {n(EPM26)} electores, frente a {n(EPM23)} en 2023.</p>
<h2>Qué pasa si una mesa no se constituye</h2>
<p data-tipo="contexto">La <a href="{LOREG}">Ley Orgánica del Régimen Electoral General</a> fija los pasos en su artículo 80. El presidente, los dos vocales y sus suplentes se reúnen a las ocho de la mañana; si falta el presidente, lo sustituye un suplente o uno de los vocales. «No puede constituirse la Mesa sin la presencia de un Presidente y dos Vocales». Si no se llega, los presentes o la autoridad gubernativa lo comunican a la Junta Electoral de Zona, que «designa, en tal caso, libremente, a las personas que habrán de constituir la Mesa Electoral, pudiendo incluso ordenar que forme parte de ella alguno de los electores que se encuentre presente en el local», y avisa al Ministerio Fiscal por la posible responsabilidad penal de quienes no fueron.</p>
<p data-tipo="contexto">Si una hora después del inicio de la votación, a las 10.00, la mesa sigue sin poder formarse, la Junta de Zona «convocará para nueva votación en la mesa, dentro de los dos días siguientes», y nombra a sus miembros de oficio.</p>
<p data-tipo="contexto">La participación de hoy, en cuanto Interior dé el primer avance hacia las 14.00, municipio a municipio en {L("participacion-elecciones-generales-2026", "el buscador de participación")}.</p>
'''
preguntas = [('¿Cuántas mesas electorales hay en las elecciones generales del 29N?',
              f'{n(TOTAL)} mesas para el Congreso, {n(MAS)} más que en las generales de julio de 2023 ({n(MESAS23)}), según el Ministerio del Interior.'),
             ('¿Qué pasa si una mesa electoral no se constituye?',
              'La Junta Electoral de Zona nombra libremente a sus miembros, incluso entre los electores presentes. Si una hora después de abrir sigue sin formarse, convoca una nueva votación en esa mesa en los dos días siguientes (artículo 80 de la LOREG).')]
enlaces = f'{L("participacion-elecciones-generales-2026", "Participación municipio a municipio")} · {L("como-votar-elecciones-generales-29n", "Cómo votar el 29N")}'
foot = ('Datos: Ministerio del Interior, constitución de mesas del 29N (avance de participación) y ficheros por mesa de las generales de 2023; LOREG, artículo 80. '
        'Cálculo: mesas_constituidas_29n.py, en actualidad/src/resumenes.')
D = {'T': [{'hora': r.hora, 'constituidas': int(r.constituidas), 'total': int(r.total), 'censo_c': int(r.censo_constituidas)} for r in T.itertuples()],
     'TOTAL': TOTAL, 'CONST': CONST, 'FALTAN': FALTAN, 'SUSP': SUSP, 'CENSO': CENSO, 'CENSO_C': CENSO_C, 'MESAS23': MESAS23, 'CENSO23': CENSO23,
     'MAS': MAS, 'EPM26': round(EPM26, 3), 'EPM23': round(EPM23, 3), 'PCT': round(CONST / TOTAL * 100, 4), 'FALTAN0': int(P0.total - P0.constituidas)}
pieza(SLUG, 'Mesas constituidas', TITULO, DEK, '29 de noviembre de 2026', cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';</script>\n')
print(TITULO); print(DEK); print(T.tail(3).to_string())
