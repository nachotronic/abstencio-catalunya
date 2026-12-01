"""La derecha rompe el «techo» de los 12 millones (Nacho, 1-12-2026 8:49: «Algo sobre el techo electoral de la derecha en ESP?
Los 14 millones? Los 12 que decía redondo?»; 8:54: «Y con análisis de dónde ha crecido más en num total?»).

Bloque de la derecha, como en ivan-redondo-12-millones-derecha-29n (23-10-2026): PP, Vox, Ciudadanos, UPyD y UPN o Navarra Suma.
El 29N solo hay dos de esas candidaturas: PP (con UPN-PP en Navarra) y Vox. Se Acabó la Fiesta y Democracia 21 se dan aparte.

Datos:
- 2004-2023: agregados.json (Interior por mesa, con el voto exterior), la misma serie que la pieza de octubre.
- 29N: escrutinio provisional de Interior (resultados_29n), sin el voto exterior, que se cuenta el viernes 4 de diciembre.
- Comparaciones con 2023 por comunidad, provincia y municipio: resultados_29n.PR23 y M23, también sin el voto exterior.
  2023 = PP (con UPN en Navarra, columna PP_NAV) + Vox. Vox no se presentó en Santa Cruz de Tenerife en 2023: se avisa.
- Comparaciones con 2011 por comunidad y provincia: agregados.json, que en 2011 incluye el voto exterior (aviso en la pieza).
Uso, desde la raíz: python3 actualidad/src/resumenes/derecha_techo_12_millones_29n.py
"""
import json

import resultados_29n as R
import mapa29n
from comun import BASE, POP_ESTILO, POP_JS, RAIZ, barras, figura, mapa_provincias, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
mill = lambda v: n(v / 1e6, 2)
sg = lambda v: ('+' if v > 0 else '−' if v < 0 else '') + n(abs(int(v)))
SLUG = 'derecha-techo-12-millones-pp-vox-29n'
NP = R.PROV_NOMBRE

U_DEBATE = 'https://www.eldebate.com/espana/20261014/ivan-redondo-suma-discurso-remontada-psoe-sanchez-tiene-posibilidades-feijoo_469316.html'
U_ESP_ALI = 'https://www.elespanol.com/alicante/20261022/ivan-redondo-desembarca-alicante-teoria-remontada-psoe/1003744430892_0.html'
U_ESP_PART = 'https://www.elespanol.com/espana/politica/20261130/aumento-participacion-niveles-historicos-no-beneficio-psoe-sanchez-cayo-zonas-subio/1003744477386_0.html'

# ---------------------------------------------------------------- serie nacional
BLOQUE = ('PP', 'VOX', 'CS', 'UPYD', 'UPN')
AG = json.load(open(RAIZ / 'generales-2026/data/agregados.json'))
SERIE, PCT_C = {}, {}
B11 = {}
for y in ('2004_03', '2008_03', '2011_11', '2015_12', '2016_06', '2019_04', '2019_11', '2023_07'):
    b = cand = 0
    for c, r in AG[y]['PR'].items():
        bc = sum(x[1] for x in r['c'] if x[3] in BLOQUE)
        b += bc; cand += sum(x[1] for x in r['c'])
        if y == '2011_11':
            B11[c] = bc
    SERIE[y], PCT_C[y] = b, 100 * b / cand
# los de la pieza de octubre: 12.009.791 en 2011 (PP 10.866.566 + UPyD 1.143.225); 11,27 millones en 2023; entre 10,45 y 11,33 desde 2015
assert SERIE['2011_11'] == 12009791 and round(SERIE['2023_07'] / 1e6, 2) == 11.27 and round(SERIE['2019_11'] / 1e6, 2) == 10.45
assert round(PCT_C['2011_11'], 1) == 50.0

P26, P23 = R.PR26, R.PR23
B26 = P26['PP'] + P26['VOX']
B23 = P23['PP_NAV'] + P23['VOX']
assert (P23['PP_NAV'] == P23['PP'] + P23['UPN']).all()
T26, T23 = int(B26.sum()), int(B23.sum())
assert T26 == 13877316 and int(P26['PP'].sum()) == 9322091 and int(P26['VOX'].sum()) == 4555225
SALF, D21 = int(P26['SALF'].sum()), int(P26['D21'].sum())
PCT26_C = 100 * T26 / P26['candidaturas'].sum()
PCT26_V = 100 * T26 / P26['validos'].sum()
PCT23_C = 100 * T23 / P23['candidaturas'].sum()
SOBRE_2011 = T26 - SERIE['2011_11']
FALTA_14 = 14_000_000 - T26
# voto exterior de PP (con UPN) y Vox en 2023: agregados (con exterior) menos PR23 (sin él)
EXT23 = sum(x[1] for r in AG['2023_07']['PR'].values() for x in r['c'] if x[3] in ('PP', 'VOX', 'UPN')) - T23
assert 90000 < EXT23 < 91500
MAS_VOTANTES = int(P26['votantes'].sum() - P23['votantes'].sum())
GANA = T26 - T23
RESTO = int(P26['validos'].sum() - T26) - int(P23['validos'].sum() - T23)
PART26 = 100 * P26['votantes'].sum() / P26['censo'].sum()
PART23 = 100 * P23['votantes'].sum() / P23['censo'].sum()
PP_GANA = int(P26['PP'].sum() - P23['PP_NAV'].sum()); VOX_GANA = int(P26['VOX'].sum() - P23['VOX'].sum())
assert PP_GANA + VOX_GANA == GANA

# ---------------------------------------------------------------- comunidades y provincias
SIN23 = '38'   # Santa Cruz de Tenerife: Vox no se presentó en 2023; fuera de las comparaciones con 2023 (regla de Nacho)
CC = []
for k, (nom, _, cs) in R.CCAA.items():
    a, e = (sum(int(s[c]) for c in cs) for s in (B26, B11))
    cs23 = [c for c in cs if c != SIN23]   # Canarias: el cambio desde 2023, solo con Las Palmas
    a23, b23 = (sum(int(s[c]) for c in cs23) for s in (B26, B23))
    CC.append(dict(nom=nom + ('*' if cs23 != cs else ''), v26=a, d23=a23 - b23, p23=100 * (a23 / b23 - 1), d11=a - e))
CC.sort(key=lambda x: -x['d23'])
assert [x['nom'] for x in CC[:3]] == ['Andalucía', 'Cataluña', 'Comunidad de Madrid']
D23 = {c: int(B26[c] - B23[c]) for c in P26.index}
D11 = {c: int(B26[c]) - B11[c] for c in P26.index}
assert min(D23.values()) > 0
assert max((x for x in CC), key=lambda x: x['p23'])['nom'] == 'Cataluña'
TOP_P = sorted([c for c in D23 if c != SIN23], key=lambda c: -D23[c])
assert TOP_P[:2] == ['28', '08']
CREC = {c: 100 * (B26[c] / B23[c] - 1) for c in P26.index}
TOP_PCT = [c for c in sorted(CREC, key=lambda c: -CREC[c]) if c != '38']   # sin Santa Cruz de Tenerife (Vox no se presentó en 2023)
BAJA11 = sorted([c for c in D11 if D11[c] < 0], key=lambda c: D11[c])
assert len(BAJA11) == 13 and BAJA11[0] == '32'
N_MAS11 = len(D11) - len(BAJA11)
TRES = sum(x['d23'] for x in CC[:3])
CAT = next(x for x in CC if x['nom'] == 'Cataluña')

# ---------------------------------------------------------------- municipios
M26, M23 = R.M26, R.M23
MB26 = M26['PP'] + M26['VOX']
MB23 = (M23['PP_NAV'] + M23['VOX']).reindex(M26.index)
MD = (MB26 - MB23).dropna().astype(int)
MD = MD[~MD.index.str.startswith(SIN23)]
NOMM = R.MUNI['municipio']
TOP_M = MD.sort_values(ascending=False).index[:10].tolist()
N_SUBE, N_BAJA = int((MD > 0).sum()), int((MD < 0).sum())
assert TOP_M[0] == '28079' and not any(c.startswith(SIN23) for c in TOP_M)
PEQ_BAJA = int(((MD < 0) & (M26['censo'].reindex(MD.index) < 1000)).sum())

# ---------------------------------------------------------------- gráficos
ETQ = {'2004_03': '2004', '2008_03': '2008', '2011_11': '2011', '2015_12': '2015', '2016_06': '2016', '2019_04': 'abr. 2019',
       '2019_11': 'nov. 2019', '2023_07': '2023'}
FILAS = [(ETQ[y], SERIE[y] / 1e6, 'color-mix(in srgb,var(--pp) 45%,var(--bg))', f'{mill(SERIE[y])} M') for y in ETQ]
FILAS.append(('29N', T26 / 1e6, 'var(--pp)', f'{mill(T26)} M'))
g_serie = figura(f'De {mill(SERIE["2023_07"])} a {mill(T26)} millones de votos',
                 'Votos al bloque de la derecha (PP, Vox, Ciudadanos, UPyD y UPN o Navarra Suma) en cada elección general, en millones',
                 barras(FILAS, 15, 'Votos al bloque de la derecha en cada elección general', W=400, ml=62, alto=24,
                        linea=(12, 'El «techo» de Redondo: 12 millones'), separar=True),
                 'Fuente: Ministerio del Interior. De 2004 a 2023, con el voto exterior; el 29N, escrutinio provisional, sin él (solo PP y Vox: el resto del bloque ya no se presenta).',
                 tabla=(['Elección', 'Votos', '% de los votos a candidaturas'], [[ETQ[y], n(SERIE[y]), p(PCT_C[y])] for y in ETQ] + [['29N', n(T26), p(PCT26_C)]]))
g_cc = figura(f'Andalucía, Cataluña y Madrid suman {mill(sum(x["d23"] for x in CC[:3]))} millones de los {mill(GANA)} que gana la derecha',
              'Votos que ganan PP y Vox juntos entre 2023 y el 29N en cada comunidad',
              barras([(x['nom'].replace('Comunidad de ', '').replace('Región de ', '').replace('Comunitat ', 'C. '), x['d23'], 'var(--pp)', '+' + n(x['d23'])) for x in CC],
                     550000, 'Votos que gana la derecha en cada comunidad', W=400, ml=118, alto=22),
              'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, los dos sin el voto exterior. En 2023, el PP con UPN en Navarra. * Canarias, solo Las Palmas: en Santa Cruz de Tenerife, Vox no se presentó en 2023.',
              tabla=(['Comunidad', 'PP y Vox el 29N', 'Desde 2023', '% de crecimiento', 'Desde el bloque de 2011*'],
                     [[x['nom'], n(x['v26']), '+' + n(x['d23']), p(x['p23']), sg(x['d11'])] for x in CC]))

TR = [10000, 25000, 50000, 100000, 200000]
op = lambda v: round(.18 + .82 * sum(v >= t for t in TR) / len(TR), 2)
POPP = {}
for c in P26.index:
    cab = (f'<b>{NP[c]}</b><br>PP y Vox: {n(int(B26[c]))} votos, <b>+{n(D23[c])}</b> desde 2023 ({p(CREC[c])} % más)'
           f'<br>Frente al bloque de 2011: {sg(D11[c])}' + (' (en 2023, Vox no se presentó)' if c == '38' else ''))
    POPP[c] = R.pop_prov(c, cab, filas=6)
g_prov = figura('Dónde gana más votos la derecha',
                'Votos que ganan PP y Vox juntos entre 2023 y el 29N en cada provincia. Pasa el dedo o el ratón para ver los votos, el porcentaje y el cambio de cada candidatura',
                '<div data-pop="prov">' + mapa_provincias({c: 'var(--pp)' for c in P26.index}, {}, 'Votos que gana la derecha en cada provincia',
                                                          opacidad={c: op(D23[c]) for c in P26.index}, claves=True) + '</div>',
                'Fuente: Ministerio del Interior, sin el voto exterior. Tramos: 10.000, 25.000, 50.000, 100.000 y 200.000 votos. En Santa Cruz de Tenerife, Vox no se presentó en 2023.',
                leyenda=[('Menos de 10.000', 'color-mix(in srgb,var(--pp) 18%,var(--bg))'), ('Más de 200.000', 'var(--pp)')],
                tabla=(['Provincia', 'PP y Vox el 29N', 'Desde 2023', '% de crecimiento', 'Desde el bloque de 2011*'],
                       [[NP[c], n(int(B26[c])), '+' + n(D23[c]), p(CREC[c]), sg(D11[c])] for c in TOP_P]))

TRM = [100, 1000, 5000, 20000]
VAR = ['var(--d0)', 'var(--d1)', 'var(--d2)', 'var(--d3)', 'var(--d4)']
COLM = {c: ('var(--dn)' if v < 0 else VAR[sum(v >= t for t in TRM)]) for c, v in MD.items()}
COLM.update({c: 'var(--grid)' for c in M26.index if c.startswith(SIN23)})
EXTRA = {c: f'PP y Vox: {n(int(MB26[c]))} votos, {sg(MD[c])} desde 2023'
         for c in MD.index if M26.at[c, 'censo'] >= 2000}
ESTILO_M = ('<style>[data-m29="der"]{--d0:color-mix(in srgb,var(--pp) 15%,var(--bg));--d1:color-mix(in srgb,var(--pp) 35%,var(--bg));'
            '--d2:color-mix(in srgb,var(--pp) 60%,var(--bg));--d3:color-mix(in srgb,var(--pp) 82%,var(--bg));--d4:var(--pp);--dn:#6b6b6b}</style>')
g_mun = figura(f'La derecha gana votos en {n(N_SUBE)} municipios y pierde en {n(N_BAJA)}',
               'Votos que ganan o pierden PP y Vox juntos entre 2023 y el 29N en cada municipio. Pasa el dedo o el ratón para ver los votos de cada candidatura',
               mapa29n.caja('der'),
               'Fuente: Ministerio del Interior, sin el voto exterior. Tramos: hasta 100, 1.000, 5.000, 20.000 y más votos; en gris oscuro, donde la derecha pierde votos; en gris claro, la provincia de Santa Cruz de Tenerife, sin comparación porque Vox no se presentó en 2023. En los municipios de 2.000 electores o más, la ventana da la suma de PP y Vox.',
               leyenda=[('Gana votos (más oscuro, más votos)', 'var(--pp)'), ('Pierde votos', '#6b6b6b')],
               tabla=(['Municipio', 'Provincia', 'PP y Vox el 29N', 'Desde 2023'],
                      [[NOMM[c], NP[c[:2]], n(int(MB26[c])), '+' + n(int(MD[c]))] for c in TOP_M]))
D = {'POP': {'prov': POPP}, 'M29': {'der': {'modo': 'ganador', 'colores': COLM, 'extra': EXTRA, 'etiqueta': 'Votos que gana o pierde la derecha por municipio'}}}

# ---------------------------------------------------------------- texto
lista = lambda cs, f: ', '.join(f(c) for c in cs[:-1]) + ' y ' + f(cs[-1])
TITULO = f'La derecha rompe el «techo» de los 12 millones: PP y Vox suman {n(T26 / 1e6, 2)} millones de votos, casi 1,9 millones más que su récord de 2011'
assert 1.85e6 < SOBRE_2011 < 1.9e6
DEK = (f'Sin contar el voto exterior, PP y Vox ganan {n(GANA)} votos desde 2023, casi la mitad en Andalucía, Cataluña y Madrid. '
       f'Les faltan {n(FALTA_14)} para los 14 millones: el viernes se cuenta el exterior, donde en 2023 sacaron unos {n(round(EXT23, -2))}.')
cuerpo = f'''<p data-tipo="contexto">Durante la campaña, Iván Redondo defendió que la derecha tenía un techo. «El bloque de la derecha lleva en torno a 12 millones de votos desde 2011, los que sumaban Rajoy y Rosa Díez», escribió en <a href="https://x.com/thewarroomblog">su cuenta de X</a>. En televisión partió, según <a href="{U_DEBATE}">El Debate</a>, «de la premisa de que la derecha "siempre" ha tenido 12 millones de votos, lo que supone un 45% del electorado». Y en Alicante, según <a href="{U_ESP_ALI}">El Español</a>, sostuvo que una participación del 74 al 77 % favorecería más a la izquierda que a la derecha.</p>
<p data-tipo="dato">El 29N votó el {p(PART26)} % del censo, sin contar el voto exterior, y la derecha pasó de largo el techo. El PP sacó {n(int(P26["PP"].sum()))} votos y Vox, {n(int(P26["VOX"].sum()))}: juntos, {n(T26)}, según el escrutinio provisional de Interior. Son {n(SOBRE_2011)} más que el récord anterior del bloque, los {n(SERIE["2011_11"])} que sumaron el PP de Rajoy y la UPyD de Rosa Díez en 2011, y {n(GANA)} más que PP y Vox en 2023.</p>
<p data-tipo="dato">Ya en octubre comprobamos aquí que el techo de Redondo era, en realidad, algo más bajo: {L("ivan-redondo-12-millones-derecha-29n", "desde 2015 el bloque se había movido entre 10,45 y 11,33 millones")}. El 29N ha sumado más de dos millones y medio de votos a esa franja.</p>
{g_serie}
<h2>Los 14 millones se deciden el viernes</h2>
<p data-tipo="dato">A PP y Vox les faltan {n(FALTA_14)} votos para llegar a 14 millones. Los votos de los españoles que viven fuera se suman el viernes 4 de diciembre. En 2023, PP y Vox sacaron en el exterior unos {n(round(EXT23, -2))} votos; el censo de residentes fuera ha crecido un 19 % desde entonces, según el INE. Si su voto de fuera creciera lo mismo que el censo, serían unos {n(round(EXT23 * 1.19, -3))}: se quedarían muy cerca de los 14 millones, pero por debajo. Es solo una referencia, porque cada elección vota distinto. Los escaños que se juegan ese día los contamos en {L("voto-exterior-escanos-viernes-29n", "el voto exterior se cuenta el viernes")}.</p>
<p data-tipo="contexto">PP y Vox no son todo. Democracia 21, la lista de Miriam González con Ciudadanos en Madrid y Barcelona, sacó {n(D21)} votos: con ella, el bloque tal como lo contamos en octubre suma {n(T26 + D21)}. Y Se Acabó la Fiesta, de Alvise Pérez, que no se había presentado nunca a unas generales, sacó {n(SALF)}: con ella, la suma pasa ya de 14 millones, {n(T26 + D21 + SALF)}.</p>
<h2>Más votantes, y la mayoría para la derecha</h2>
<p data-tipo="dato">Fueron a votar {n(MAS_VOTANTES)} personas más que en 2023 y la participación subió del {p(PART23)} al {p(PART26)} %, sin el voto exterior en los dos casos. PP y Vox ganaron {n(GANA)} votos: {n(PP_GANA)} el PP y {n(VOX_GANA)} Vox. Todas las demás candidaturas y el voto en blanco, juntos, ganaron {n(RESTO)}. Son saldos netos: los resultados no dicen quién cambió de papeleta ni quién votaba por primera vez.</p>
<p data-tipo="dato">En porcentaje, el récord sigue siendo de 2011. PP y Vox tienen el {p(PCT26_C)} % de los votos a candidaturas; el bloque de Rajoy y Rosa Díez tuvo el {p(PCT_C["2011_11"])} %. Su porcentaje sube desde el {p(PCT23_C)} % de 2023, pero buena parte del salto en votos llega porque ha votado mucha más gente: hay {n(int(P26["censo"].sum() - P23["censo"].sum()))} electores más dentro de España que en 2023 y la participación es la más alta desde 1982. Ese aumento de la participación «no benefició al PSOE», tituló <a href="{U_ESP_PART}">El Español</a>.</p>
<h2>Dónde ha crecido más</h2>
<p data-tipo="dato">En votos, la derecha crece más donde hay más votantes. Andalucía aporta {n(CC[0]["d23"])} votos más, Cataluña {n(CC[1]["d23"])} y la Comunidad de Madrid {n(CC[2]["d23"])}: entre las tres, {n(sum(x["d23"] for x in CC[:3]))}, casi la mitad del total. PP y Vox ganan votos en las 51 provincias en las que se pueden comparar con 2023; en Santa Cruz de Tenerife, Vox no se presentó entonces. Las que más suman son {lista(TOP_P[:5], lambda c: f"{NP[c]} (+{n(D23[c])})")}.</p>
{g_cc}
<p data-tipo="dato">En proporción, el crecimiento más fuerte está en Cataluña: PP y Vox suman allí un {p(CAT["p23"])} % más votos que en 2023. Girona crece un {p(CREC["17"])} %, Lleida un {p(CREC["25"])} % y Barcelona un {p(CREC["08"])} %. Donde menos crece es en {lista(TOP_PCT[-4:][::-1], lambda c: f"{NP[c]} ({p(CREC[c])} %)")}.</p>
{g_prov}
<h2>Municipio a municipio</h2>
<p data-tipo="dato">Sin contar la provincia de Santa Cruz de Tenerife, PP y Vox ganan votos en {n(N_SUBE)} municipios y pierden en {n(N_BAJA)}, {n(PEQ_BAJA)} de ellos con menos de 1.000 electores. El mayor salto está en Madrid capital, con {n(int(MD["28079"]))} votos más; después vienen {lista(TOP_M[1:5], lambda c: f"{NOMM[c]} (+{n(int(MD[c]))})")}.</p>
{g_mun}
<h2>Frente a 2011</h2>
<p data-tipo="dato">Frente al bloque de 2011, el de Rajoy y Rosa Díez, PP y Vox tienen hoy más votos en {N_MAS11} provincias y menos en {len(BAJA11)}, casi todas de Galicia y Castilla y León: {lista(BAJA11[:5], lambda c: NP[c])}, entre otras. Aquí hay que ir con cuidado: los votos de 2011 incluyen el voto exterior y los del 29N todavía no, y en Galicia el voto de fuera pesa mucho. El viernes se verá cuántas de esas provincias superan también el récord de 2011.</p>
'''
preguntas = [('¿Cuántos votos han sacado PP y Vox el 29N?',
              f'{n(T26)} sin contar el voto exterior, según el escrutinio provisional de Interior: {n(int(P26["PP"].sum()))} el PP y {n(int(P26["VOX"].sum()))} Vox. Son {n(GANA)} más que en 2023.'),
             ('¿Es un récord de votos para la derecha?',
              f'Sí. El máximo anterior del bloque de la derecha eran los {n(SERIE["2011_11"])} votos de PP y UPyD en 2011. En porcentaje, no: PP y Vox tienen el {p(PCT26_C)} % de los votos a candidaturas y el bloque de 2011 tuvo el {p(PCT_C["2011_11"])} %.'),
             ('¿Llegarán PP y Vox a 14 millones de votos?',
              f'Les faltan {n(FALTA_14)}. Depende del voto exterior, que se cuenta el viernes 4 de diciembre; en 2023 sacaron fuera unos {n(round(EXT23, -2))} votos.')]
enlaces = f'{L("ivan-redondo-12-millones-derecha-29n", "El techo de los 12 millones, antes del 29N")} · {L("voto-exterior-escanos-viernes-29n", "Lo que mueve el voto exterior")}'
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N (sin el voto exterior) y resultados por mesa de 2004 a 2023 (con el voto exterior), vía pollspaindata. '
        'Bloque de la derecha: PP, Vox, Ciudadanos, UPyD y UPN o Navarra Suma. Las comparaciones por comunidad, provincia y municipio con 2023 son sin el voto exterior los dos años; '
        '* las de 2011, con el voto exterior en 2011 y sin él el 29N. Cálculo: derecha_techo_12_millones_29n.py, en actualidad/src/resumenes.')
pieza(SLUG, 'El techo de la derecha', TITULO, DEK, '1 de diciembre de 2026', mapa29n.ESTILO + POP_ESTILO + ESTILO_M + cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS + '</script>\n')
print(TITULO); print(DEK)
