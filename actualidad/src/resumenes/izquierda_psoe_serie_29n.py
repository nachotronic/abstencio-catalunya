"""La izquierda del PSOE, de 1982 al 29N: votos, porcentaje y diputados de PCE, IU, Podemos, Sumar y el Frente Amplio, y el
mapa por provincia frente a 2011, la última vez que tuvo este tamaño.

Reportaje del 3-12-2026 (Nacho, 2-12 21:29: «La c», sobre la propuesta «La izquierda del PSOE vuelve al tamaño de IU: 7,1 %
el 29N, como el 7,4 % de 2011, lejos del 24,4 % de Podemos en 2015»). El 24,4 % de 2015 suma Podemos, sus confluencias e
IU-Unidad Popular, que fueron por separado: el titular dice «de 2015», sin atribuírselo solo a Podemos.

«Izquierda del PSOE» = la familia SUMAR de agregados.json (PCE, IU y sus federaciones, IC/ICV, Compromís en 2011 y abril de 2019, PSM-EN,EU,EV,ER en Baleares en 2004, Podemos y
sus confluencias, Más País, Sumar) y, el 29N, el Frente Amplio y Podemos. Sin partidos nacionalistas (ERC, Bildu, BNG, CUP,
Adelante Andalucía). Votos: Interior, por provincia, con el voto exterior de 1982 a 2023; 29N, escrutinio provisional sin él.
Diputados: 1982-2011, Wikipedia (tablas de resultados de PCE e IU, 2-12-2026), más los de IC-V (2000) y Compromís-Q (2011),
que el script comprueba repartiendo los votos de Barcelona y Valencia por D'Hondt; 2015-2023, cifras oficiales; 29N, Interior.
Uso, desde la raíz: python3 actualidad/src/resumenes/izquierda_psoe_serie_29n.py
"""
import json
import sys

import numpy as np

import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, RAIZ, barras, figura, mapa_provincias, n, pieza

sys.path.insert(0, str(RAIZ / 'src'))
import voto_util as V  # noqa: E402

L = lambda s, t: f'<a href="{BASE}actualidad/{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = lambda v, d=1: n(abs(v), d) if round(v, d) == 0 else ('+' if v > 0 else '') + n(v, d)
SLUG = 'izquierda-psoe-serie-historica-29n'
NP = R.PROV_NOMBRE
WIKI_IU = 'https://es.wikipedia.org/wiki/Izquierda_Unida_(Espa%C3%B1a)#Elecciones_generales'
WIKI_PCE = 'https://es.wikipedia.org/wiki/Partido_Comunista_de_Espa%C3%B1a#Elecciones_generales'
PUBLICO = 'https://www.publico.es/politica/elecciones-generales-29n-directo-3.html'
LANACION = 'https://www.lanacion.com.ar/el-mundo/elecciones-espana-2026-en-vivo-sanchez-y-feijoo-disputan-la-presidencia-y-las-ultimas-noticias-del-nid29112026/'

# ---------------------------------------------------------------- votos por elección
AG = json.load(open(RAIZ / 'generales-2026/data/agregados.json'))
ETQ = {'1982_10': '1982', '1986_06': '1986', '1989_10': '1989', '1993_06': '1993', '1996_03': '1996', '2000_03': '2000',
       '2004_03': '2004', '2008_03': '2008', '2011_11': '2011', '2015_12': '2015', '2016_06': '2016', '2019_04': 'abr. 2019',
       '2019_11': 'nov. 2019', '2023_07': '2023'}
VOT, PCT, PPROV = {}, {}, {}
for y, e in AG.items():
    iz = val = 0
    PPROV[y] = {}
    for c, r in e['PR'].items():
        v = r['bl'] + sum(x[1] for x in r['c']); s = sum(x[1] for x in r['c'] if x[3] == 'SUMAR')
        iz += s; val += v; PPROV[y][c] = 100 * s / v
    VOT[ETQ[y]], PCT[ETQ[y]] = iz, 100 * iz / val
T26 = R.T26
VOT['29N'] = int(T26.FA + T26.PODEMOS)
PCT['29N'] = 100 * VOT['29N'] / T26.validos
PCT_AA = 100 * (VOT['29N'] + int(T26.AA)) / T26.validos
POD, FA = int(T26.PODEMOS), int(T26.FA)
PCT_FA = 100 * FA / T26.validos

# diputados
DIP = {'1982': 4, '1986': 7, '1989': 17, '1993': 18, '1996': 21, '2000': 8, '2004': 5, '2008': 2, '2011': 11}   # PCE / IU (Wikipedia)
# IC-V en 2000 (Barcelona) y Compromís-Q en 2011 (Valencia) iban fuera de IU: se comprueban con el reparto
for y, c, esc, lista, extra in (('2000_03', '08', 31, 'IC-V', '2000'), ('2011_11', '46', 16, 'COMPROMÍS-Q', '2011')):
    r = AG[y]['PR'][c]
    rep, _ = V.reparto({x[0]: x[1] for x in r['c']}, r['bl'] + sum(x[1] for x in r['c']), esc)
    assert rep.get(lista) == 1, (y, rep)
    DIP[extra] += 1
for k, e in (('2015_12', '2015'), ('2016_06', '2016'), ('2019_04', 'abr. 2019'), ('2019_11', 'nov. 2019'), ('2023_07', '2023')):
    DIP[e] = V.OFICIALES[k]['SUMAR']
PRW = R.W['ambitos']['PR']
DIP['29N'] = sum(x[2] for pp in PRW for x in PRW[pp]['c'] if R.familia(x[0]) in ('FA', 'PODEMOS'))
assert [DIP[e] for e in ('2000', '2011', '2015', '2016', '2023', '29N')] == [9, 12, 71, 71, 31, 13], DIP
EL = list(DIP)
assert EL == list(PCT), (EL, list(PCT))
P29, P11, P15, P96, P08, P23 = PCT['29N'], PCT['2011'], PCT['2015'], PCT['1996'], PCT['2008'], PCT['2023']
D29, D11, D15, D96 = DIP['29N'], DIP['2011'], DIP['2015'], DIP['1996']
assert abs(P29 - P11) < 0.5 and P15 > 24 and min(PCT.values()) == P08
# desde 2015, cada elección por debajo de la anterior
DESDE15 = ['2015', '2016', 'abr. 2019', 'nov. 2019', '2023', '29N']
SUBEN15 = [b for a, b in zip(DESDE15, DESDE15[1:]) if PCT[b] > PCT[a]]
assert SUBEN15 == ['nov. 2019'], SUBEN15   # la única que sube, por poco: Más País
MENOR29 = [e for e in EL if PCT[e] < P29]
assert MENOR29 == ['1982', '1986', '2000', '2004', '2008'], MENOR29

# ---------------------------------------------------------------- provincias: 29N frente a 2011
P = R.PR26
SINLISTA = ['44', '51', '52']   # el Frente Amplio no se presentó en Teruel, Ceuta y Melilla
assert all(P.at[c, 'FA'] == 0 for c in SINLISTA)
p26 = {c: 100 * (P.at[c, 'FA'] + P.at[c, 'PODEMOS']) / P.at[c, 'validos'] for c in P.index if c not in SINLISTA}
p11 = {c: PPROV['2011_11'][c] for c in p26}
p96 = {c: PPROV['1996_03'][c] for c in p26}
p23 = {c: PPROV['2023_07'][c] for c in p26}
dif = {c: p26[c] - p11[c] for c in p26}
SUBE = sorted([c for c in dif if dif[c] > 0], key=lambda c: -dif[c])
BAJA = sorted([c for c in dif if dif[c] < 0], key=lambda c: dif[c])
N_PROV = len(p26)
AND = ['04', '11', '14', '18', '21', '23', '29', '41']
assert set(BAJA[:7]) == set(AND) - {'04'}, BAJA[:7]   # las siete provincias donde más baja son andaluzas
TOP26 = sorted(p26, key=lambda c: -p26[c])[:4]
assert [NP[c][:5] for c in TOP26] == ['Valen', 'Zarag', 'Madri', 'Illes'], TOP26
r11 = AG['2011_11']['PR']
AND_11 = 100 * sum(x[1] for c in AND for x in r11[c]['c'] if x[3] == 'SUMAR') / sum(r11[c]['bl'] + sum(x[1] for x in r11[c]['c']) for c in AND)
AND_26 = 100 * sum(P.at[c, 'FA'] + P.at[c, 'PODEMOS'] for c in AND) / sum(P.at[c, 'validos'] for c in AND)
assert AND_26 < AND_11 / 2, (AND_11, AND_26)
SUBE_N19 = PCT['nov. 2019'] - PCT['abr. 2019']
k = list(p26)
COR11 = float(np.corrcoef([p11[c] for c in k], [p26[c] for c in k])[0, 1])
COR96 = float(np.corrcoef([p96[c] for c in k], [p26[c] for c in k])[0, 1])
COR23 = float(np.corrcoef([p23[c] for c in k], [p26[c] for c in k])[0, 1])
assert COR96 < COR11 < COR23
MEJOR96 = max(PPROV['1996_03'], key=PPROV['1996_03'].get); MEJOR26 = max(p26, key=p26.get)
assert NP[MEJOR96] == 'Córdoba' and NP[MEJOR26].startswith('Valencia')
COR_96, COR_26 = p96['14'], p26['14']
VAL_26, MAD_26, BAL_26 = p26['46'], p26['28'], p26['07']
VAL_11, MAD_11, BAL_11 = p11['46'], p11['28'], p11['07']
CAD_11, CAD_26, SEV_11, SEV_26 = p11['11'], p26['11'], p11['41'], p26['41']
AA_CAD, AA_SEV = 100 * P.at['11', 'AA'] / P.at['11', 'validos'], 100 * P.at['41', 'AA'] / P.at['41', 'validos']

# para la verificación: cada cifra del texto con su nombre
P82, P16, PA19, PN19, P08, D08, D82, IP11, N_SUBE, N_BAJA = PCT['1982'], PCT['2016'], PCT['abr. 2019'], PCT['nov. 2019'], PCT['2008'], DIP['2008'], DIP['1982'], DIP['2011'] - 1, len(SUBE), len(BAJA)
V29 = VOT['29N']
# ---------------------------------------------------------------- gráficos
col = lambda e: 'var(--sumar)' if e in ('2011', '29N') else 'color-mix(in srgb,var(--sumar) 45%,var(--bg))'
g_serie = figura(f'El 29N, la izquierda del PSOE vuelve al tamaño de 2011: {p(P29)} %',
                 'Voto a la izquierda del PSOE en las elecciones generales, en % de los votos válidos: PCE (1982), IU y sus aliados (1986-2011), Podemos, IU y sus confluencias (2015-2019), Sumar (2023) y Frente Amplio y Podemos (29N)',
                 barras([(e, PCT[e], col(e), f'{p(PCT[e])} % · {DIP[e]} dip.') for e in EL], 27, 'Voto a la izquierda del PSOE desde 1982', W=420, ml=70, alto=22),
                 'Fuente: Ministerio del Interior; de 1982 a 2023, con el voto exterior; 29N, escrutinio provisional, sin él. Diputados: de 1982 a 2011, Wikipedia (PCE e IU), más IC-V en 2000 y Compromís-Q en 2011. Sin partidos nacionalistas. Cálculo propio.',
                 tabla=(['Elección', 'Votos', '% de los válidos', 'Diputados'], [[e, n(VOT[e]), p(PCT[e]), str(DIP[e])] for e in EL]))
POPP = {}
for c in P.index:
    if c in SINLISTA:
        cab = f'<b>{NP[c]}</b><br>El Frente Amplio no se presentó'
    else:
        cab = f'<b>{NP[c]}</b><br>Izquierda del PSOE: {p(p11[c])} % en 2011, {p(p23[c])} % en 2023 y {p(p26[c])} % el 29N'
    POPP[c] = R.pop_prov(c, cab, filas=6)


def tono(c):
    return .4 + .6 * sum(abs(dif[c]) >= x for x in (2, 4, 6)) / 3


g_mapa = figura(f'Mismo tamaño, otro mapa: sube frente a 2011 en {len(SUBE)} provincias y baja en {len(BAJA)}',
                'Diferencia entre el voto al Frente Amplio y Podemos el 29N y el de la izquierda del PSOE en 2011, en puntos. Pasa el dedo o el ratón por cada provincia para ver los votos, el porcentaje y el cambio desde 2023 de cada candidatura',
                '<div data-pop="prov">' + mapa_provincias({c: ('var(--sumar)' if dif.get(c, 0) > 0 else '#6b6b6b') if c in dif else '#d9d9d9' for c in P.index}, {},
                                                          'Izquierda del PSOE, 29N frente a 2011, por provincia',
                                                          opacidad={c: round(tono(c), 2) for c in dif}, claves=True) + '</div>',
                'Fuente: Ministerio del Interior; 2011, con el voto exterior; 29N, escrutinio provisional, sin él. Tramos: 2, 4 y 6 puntos. En gris claro, Teruel, Ceuta y Melilla, donde el Frente Amplio no se presentó. Cálculo propio.',
                leyenda=[('Más que en 2011', 'var(--sumar)'), ('Menos que en 2011', '#6b6b6b'), ('Sin lista del Frente Amplio', '#d9d9d9')],
                tabla=(['Provincia', '2011', '2023', '29N', 'Frente a 2011 (puntos)'],
                       [[NP[c], p(p11[c]), p(p23[c]), p(p26[c]), sg(dif[c])] for c in sorted(dif, key=lambda c: -dif[c])]))

# ---------------------------------------------------------------- texto
cuerpo = f'''
<p data-tipo="dato">El Frente Amplio y Podemos sumaron el 29N {n(VOT["29N"])} votos, el {p(P29)} % de los válidos, y {D29} diputados, todos del Frente Amplio. Es el tamaño que tenía la izquierda del PSOE en 2011: el {p(P11)} % y {D11} diputados, los {DIP["2011"] - 1} de La Izquierda Plural (IU, ICV y CHA) y el de Compromís-Q. Y es menos de un tercio del {p(P15)} % de 2015, cuando Podemos, sus confluencias e IU sacaron {D15} diputados.</p>
<p data-tipo="patron">El tamaño es el mismo, pero el mapa ha cambiado. La izquierda del PSOE ya no es fuerte donde lo era IU: en Córdoba, su mejor provincia en 1996 con el {p(COR_96)} %, el 29N se quedó en el {p(COR_26)} %. Ahora su mejor provincia es Valencia, con el {p(VAL_26)} %, seguida de Zaragoza, Madrid y Baleares.</p>
<div class="resumen"><b>En corto</b><ul>
<li>29N: {p(P29)} % y {D29} diputados. 2011: {p(P11)} % y {D11}. 2015: {p(P15)} % y {D15}.</li>
<li>Desde 2015 ha bajado en cada elección salvo en noviembre de 2019: {", ".join(f"{p(PCT[e])} %" for e in DESDE15)}.</li>
<li>Solo tuvo menos que el 29N en 1982, 1986, 2000, 2004 y 2008. Su mínimo: {p(P08)} % en 2008.</li>
<li>Frente a 2011, sube en {len(SUBE)} provincias y baja en {len(BAJA)}, sobre todo en Andalucía.</li>
<li>Con Adelante Andalucía, que no se integró en el Frente Amplio, el espacio llega al {p(PCT_AA)} %.</li>
</ul></div>
{g_serie}
<h2>Cuarenta y cuatro años de altibajos</h2>
<p data-tipo="contexto">En 1979, el PCE llegó al 10,8 % y 23 diputados, según la tabla de resultados de la <a href="{WIKI_PCE}">Wikipedia</a>. En 1982 se hundió al {p(PCT["1982"])} % y {DIP["1982"]} diputados.</p>
<p data-tipo="dato">Izquierda Unida, que se presentó por primera vez en 1986, subió hasta el {p(P96)} % y {D96} diputados en 1996 con Julio Anguita, su mejor resultado. Después cayó en tres elecciones seguidas, hasta el {p(P08)} % y {DIP["2008"]} diputados de 2008, el mínimo de la serie. En 2011 se recuperó al {p(P11)} %.</p>
<p data-tipo="dato">En 2015, con Podemos, el espacio se triplicó: {p(P15)} % y {D15} diputados. Desde entonces ha bajado en cada elección salvo en noviembre de 2019, cuando subió {['', 'una', 'dos', 'tres', 'cuatro'][round(SUBE_N19 * 10)]} décimas con Más País: {", ".join(f"{p(PCT[e])} % en {e}" for e in DESDE15[1:-1])}, y el {p(P29)} % del 29N. En el Congreso, de {D15} diputados a {D29}.</p>
<p data-tipo="contexto">«El Frente Amplio claramente no ha tenido el resultado que nos hubiera gustado», reconoció Ada Colau en la noche electoral, según <a href="{PUBLICO}">Público</a>. Antes había dicho que «las izquierdas no hemos sido capaces de responder con una alternativa en positivo lo suficientemente fuerte», según <a href="{LANACION}">La Nación</a>.</p>
<p data-tipo="dato">El Frente Amplio sacó solo el {p(PCT_FA)} %; Podemos, que se presentó por su cuenta, {n(POD)} votos y ningún diputado. Por qué se separaron y cuántos escaños les costó lo contamos en {L("izquierda-dividida-escanos-resultado-elecciones-generales-29n", "la izquierda dividida")}.</p>
<h2>El mismo tamaño, otro mapa</h2>
<p data-tipo="dato">Frente a 2011, el Frente Amplio y Podemos sacan más en {len(SUBE)} de las {N_PROV} provincias donde se presentó el Frente Amplio: sobre todo en Baleares (del {p(BAL_11)} % al {p(BAL_26)} %), Madrid (del {p(MAD_11)} % al {p(MAD_26)} %) y Valencia (del {p(VAL_11)} % al {p(VAL_26)} %). Baja en las otras {len(BAJA)}, y más que en ninguna en Andalucía, donde pasa del {p(AND_11)} % al {p(AND_26)} %: en Cádiz, del {p(CAD_11)} % al {p(CAD_26)} %; en Sevilla, del {p(SEV_11)} % al {p(SEV_26)} %.</p>
<p data-tipo="patron">En Andalucía, parte de ese voto está ahora en Adelante Andalucía, que el 29N sacó el {p(AA_CAD)} % en Cádiz y el {p(AA_SEV)} % en Sevilla. Por provincias, el voto del 29N se parece al de Sumar en 2023 (correlación de {n(COR23, 2)}), algo menos al de 2011 ({n(COR11, 2)}) y poco al de IU en 1996 ({n(COR96, 2)}).</p>
{g_mapa}
<h2>Lo que no se puede decir</h2>
<p data-tipo="patron">«La izquierda del PSOE» no es un partido: suma listas que en cada elección se llamaron de una manera y fueron juntas o separadas. Aquí entran el PCE, IU y sus aliados (ICV, CHA, Compromís en 2011 y en abril de 2019, y en 2004 la lista de PSM, EU y los Verdes en Baleares, que encabezaba un partido nacionalista), Podemos y sus confluencias, Más País (en noviembre de 2019, con Compromís dentro), Sumar y, el 29N, el Frente Amplio y Podemos. No entran los partidos nacionalistas, como ERC, Bildu, el BNG, la CUP o Adelante Andalucía. Que el porcentaje coincida con el de 2011 no quiere decir que sean los mismos votantes. El 29N, sin el voto exterior, que se cuenta el viernes.</p>
'''
preguntas = [
    ('¿Cuánto sacó la izquierda del PSOE el 29N?', f'El Frente Amplio y Podemos sumaron {n(VOT["29N"])} votos, el {p(P29)} % de los válidos, y {D29} diputados, todos del Frente Amplio. Sin el voto exterior.'),
    ('¿Cuándo tuvo un resultado parecido?', f'En 2011: el {p(P11)} % y {D11} diputados (La Izquierda Plural y Compromís-Q). Solo tuvo menos que el 29N en 1982, 1986, 2000, 2004 y 2008.'),
    ('¿Cuál fue su mejor resultado?', f'El de 2015: {p(P15)} % y {D15} diputados, con Podemos, sus confluencias e IU, que fueron por separado. IU tuvo su máximo en 1996: {p(P96)} % y {D96} diputados.'),
]
enlaces = (f'{L("izquierda-dividida-escanos-resultado-elecciones-generales-29n", "La izquierda dividida, en escaños")} · {L("frente-amplio-podemos-madrid-escanos-29n", "Frente Amplio y Podemos en Madrid")} · '
           f'{L("adelante-andalucia-diputados-elecciones-generales-29n", "Adelante Andalucía, en el Congreso")}')
foot = ('Datos: Ministerio del Interior, resultados por provincia de las generales de 1982 a 2023, con el voto exterior, y escrutinio provisional del 29N, sin él. '
        'Diputados de 1982 a 2011: Wikipedia (tablas de resultados del PCE y de IU), más IC-V (2000) y Compromís-Q (2011), comprobados con el reparto por D\'Hondt de los votos de Barcelona y Valencia. '
        'Izquierda del PSOE: PCE, IU y sus aliados (con Compromís en 2011 y en abril de 2019, y en 2004 la lista PSM-EN, EU, EV, ER de Baleares), Podemos y sus confluencias, Más País (con Compromís en noviembre de 2019), Sumar, Frente Amplio y Podemos; sin los demás partidos nacionalistas. '
        'Script: actualidad/src/resumenes/izquierda_psoe_serie_29n.py.')
TITULO = f'La izquierda del PSOE vuelve al tamaño de 2011: {p(P29)} % el 29N, como el {p(P11)} % de entonces, lejos del {p(P15)} % de 2015'
DEK = (f'El Frente Amplio y Podemos suman {D29} diputados, frente a los {D11} de 2011 y los {D15} de 2015. El tamaño es el mismo que en 2011, pero el mapa no: '
       f'ahora su feudo es Valencia ({p(VAL_26)} %) y en Andalucía se queda en menos de la mitad.')
D = {'POP': {'prov': POPP}}
pieza(SLUG, 'La izquierda del PSOE, desde 1982', TITULO, DEK, '2 de diciembre de 2026', POP_ESTILO + cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';' + POP_JS + '</script>\n')
print(TITULO); print(DEK)
print({e: (round(PCT[e], 2), DIP[e]) for e in EL})
print('SUBE', [(NP[c], round(dif[c], 1)) for c in SUBE]); print('BAJA', [(NP[c], round(dif[c], 1)) for c in BAJA[:10]])
print('COR', COR96, COR11, COR23, 'AA', PCT_AA, AA_CAD, AA_SEV, 'FA', PCT_FA)
