"""¿Le costó escaños a la izquierda del PSOE ir dividida el 29N? (Nacho, 30-11-2026 7:41: «Las cuatro»).

Ejercicio con los mismos votos del escrutinio provisional (datos/worker_29n_final.json, vía resultados_29n): en cada provincia
se suman los votos de las listas del Frente Amplio (con Compromís-EUPV-Podem y NC-BC-Podemos-IU-Sumar) y de Podemos, y
después también los de Adelante Andalucía, y se reparte con d'Hondt y la barrera del 3 % (resultados_29n.reparto, que da los
escaños de Interior en las 52). 2023: escaños definitivos de Sumar por provincia (datos/congreso_2023_provincias.json, con el
voto exterior) y votos por mesa sumados (resultados_29n.T23, sin él).
Uso, desde la raíz: python3 actualidad/src/resumenes/izquierda_dividida_resultado_29n.py
"""
import json

import resultados_29n as R
from comun import BASE, RAIZ, barras, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
SLUG = 'izquierda-dividida-escanos-resultado-elecciones-generales-29n'
PUBLICO = 'https://www.publico.es/politica/elecciones-generales-29n-directo-3.html'
LANACION = 'https://www.lanacion.com.ar/el-mundo/elecciones-espana-2026-en-vivo-sanchez-y-feijoo-disputan-la-presidencia-y-las-ultimas-noticias-del-nid29112026/'
PRW = R.W['ambitos']['PR']
P23 = json.load(open(RAIZ / 'actualidad/src/resumenes/datos/congreso_2023_provincias.json'))['PR']
DER = {'PP', 'VOX'}   # PP incluye UPN-PP


def sim(grupo):
    base = junt = der0 = der1 = 0
    cam = []
    for pp, o in PRW.items():
        c = [(R.familia(x[0]) + '|' + x[0], x[1]) for x in o['c']]
        _, e, _, _ = R.reparto(c, o['bl'], o['el'])
        assert all(e.get(R.familia(x[0]) + '|' + x[0], 0) == x[2] for x in o['c']), pp
        a = sum(v for k, v in e.items() if k.split('|')[0] in grupo)
        j = sum(v for k, v in c if k.split('|')[0] in grupo)
        c2 = [x for x in c if x[0].split('|')[0] not in grupo] + ([('IZQ', j)] if j else [])
        _, e2, _, _ = R.reparto(c2, o['bl'], o['el'])
        b = e2.get('IZQ', 0)
        base += a; junt += b
        der0 += sum(v for k, v in e.items() if k.split('|')[0] in DER); der1 += sum(v for k, v in e2.items() if k.split('|')[0] in DER)
        if a != b:
            pierde = [R.nom(k.split('|')[0]) for k, v in e.items() if v > e2.get(k, 0) and k.split('|')[0] not in grupo]
            cam.append([o['n'], a, b, pierde])
    return dict(antes=base, juntos=junt, cambios=cam, der0=der0, der1=der1)


S1 = sim({'FA', 'PODEMOS'})
S2 = sim({'FA', 'PODEMOS', 'AA'})
assert (S1['antes'], S1['juntos']) == (13, 14) and S1['cambios'] == [['Asturias', 0, 1, ['PSOE']]], S1
assert (S2['antes'], S2['juntos']) == (17, 20), S2
assert S2['der0'] == 186 and S2['der1'] == 184, S2

# escaños de Sumar en 2023 frente al Frente Amplio el 29N
E23 = {pp: sum(x[2] for x in P23[pp]['c'] if 'SUMAR' in x[0]) for pp in PRW}
E26 = {pp: sum(x[2] for x in PRW[pp]['c'] if R.familia(x[0]) == 'FA') for pp in PRW}
assert sum(E23.values()) == 31 and sum(E26.values()) == 13
PIERDE = sorted([pp for pp in PRW if E26[pp] < E23[pp]], key=lambda pp: (E26[pp] - E23[pp], PRW[pp]['n']))
CERO = [pp for pp in PIERDE if E26[pp] == 0]
T26, T23 = R.T26, R.T23
V26 = int(T26.FA + T26.PODEMOS); V26AA = V26 + int(T26.AA); V23 = int(T23.SUMAR)
PC26 = 100 * V26 / T26.validos; PC26AA = 100 * V26AA / T26.validos; PC23 = 100 * V23 / (T23.candidaturas + T23.blancos)
NPOD = sum(1 for pp in PRW if any(R.familia(x[0]) == 'PODEMOS' and x[1] for x in PRW[pp]['c']))
POD = int(T26.PODEMOS)

D = {'S1': S1, 'S2': S2, 'E23': sum(E23.values()), 'E26': sum(E26.values()), 'NCERO': len(CERO), 'V26': V26, 'V26AA': V26AA, 'V23': V23,
     'PERD': V23 - V26, 'PERDAA': V23 - V26AA, 'PC26': PC26, 'PC26AA': PC26AA, 'PC23': PC23, 'NPOD': NPOD, 'POD': POD, 'EP': {PRW[pp]['n']: [E23[pp], E26[pp]] for pp in PRW if E23[pp] or E26[pp]},
     'N23': sum(1 for v in E23.values() if v), 'N26': sum(1 for v in E26.values() if v)}

nmp = lambda pp: PRW[pp]['n']
filas = []
for pp in PIERDE + [pp for pp in PRW if E26[pp] and E26[pp] >= E23[pp]]:
    filas.append((f'{nmp(pp)} · 2023', E23[pp], 'var(--otros)', str(E23[pp])))
    filas.append((f'{nmp(pp)} · 29N', E26[pp], 'var(--sumar)', str(E26[pp])))
g1 = figura(f'Sumar tenía diputados en {sum(1 for v in E23.values() if v)} provincias; el Frente Amplio, en {sum(1 for v in E26.values() if v)}',
            'Diputados de Sumar en 2023 (con el voto exterior) y del Frente Amplio y sus listas el 29N (escrutinio provisional), por provincia',
            barras(filas, max(E23.values()), 'Diputados de Sumar en 2023 y del Frente Amplio el 29N por provincia', W=440, ml=190, alto=20),
            'Fuente: Ministerio del Interior. El Frente Amplio incluye Comuns, Compromís-EUPV-Podem y las listas de cada comunidad. En 2023, Sumar incluía a Podemos.',
            tabla=(['Provincia', 'Sumar 2023', 'Frente Amplio 29N'], [[nmp(pp), str(E23[pp]), str(E26[pp])] for pp in sorted(PRW, key=nmp) if E23[pp] or E26[pp]]))
g2 = figura('Juntos habrían sacado un escaño más; con Adelante Andalucía, tres',
            'Diputados de la izquierda del PSOE con los votos del 29N, tal como fueron y sumando sus listas en una sola por provincia',
            barras([('Por separado (FA y Podemos)', S1['antes'], 'var(--otros)', str(S1['antes'])), ('Juntos FA y Podemos', S1['juntos'], 'var(--sumar)', str(S1['juntos'])),
                    ('Por separado (con Adelante)', S2['antes'], 'var(--otros)', str(S2['antes'])), ('Juntos con Adelante', S2['juntos'], 'var(--sumar)', str(S2['juntos']))],
                   S2['juntos'], 'Escaños por separado y juntos', W=440, ml=200, separar=True),
            "Fuente: Ministerio del Interior, escrutinio provisional del 29N. Cálculo propio con la ley d'Hondt y la barrera del 3 % por provincia, con los mismos votos.",
            tabla=(['Provincia', 'Escaños por separado', 'Juntos', 'Lo pierde'], [[c[0], str(c[1]), str(c[2]), ', '.join(c[3])] for c in S2['cambios']]))

TITULO = 'Juntos, Frente Amplio y Podemos solo habrían sacado un diputado más el 29N: la izquierda del PSOE perdió un millón de votos'
DEK = (f'Con los mismos votos y una sola lista en cada provincia, habrían ganado un escaño en Asturias, a costa del PSOE. Con Adelante Andalucía, tres. '
       f'Sumar sacó {n(V23)} votos en 2023; el Frente Amplio y Podemos, {n(V26)} el 29N.')
cuerpo = f'''<p data-tipo="dato">El Frente Amplio y sus listas sacaron el 29N {D["E26"]} diputados, frente a los {D["E23"]} de Sumar en 2023, cuando Podemos iba dentro. Podemos se presentó por su cuenta en {NPOD} provincias, sacó {n(POD)} votos y ningún escaño. Si los dos hubieran ido en una sola lista en cada provincia, con los mismos votos, habrían sacado un diputado más: el séptimo de Asturias, que se llevó el PSOE. En ninguna otra provincia cambia el reparto.</p>
<p data-tipo="dato">El problema no fue el reparto, sino los votos. Sumar sacó {n(V23)} votos en 2023, el {p(PC23)} % del voto válido; el Frente Amplio y Podemos sumaron {n(V26)} el 29N, el {p(PC26)} %: {n(V23 - V26)} menos, con más votantes. Con Adelante Andalucía, que no se integró en el Frente Amplio, el espacio suma {n(V26AA)} votos, el {p(PC26AA)} %.</p>
<p data-tipo="contexto">«El Frente Amplio claramente no ha tenido el resultado que nos hubiera gustado», reconoció Ada Colau en la noche electoral, según <a href="{PUBLICO}">Público</a>. Antes, había dicho que «las izquierdas no hemos sido capaces de responder con una alternativa en positivo lo suficientemente fuerte», según recoge <a href="{LANACION}">La Nación</a>.</p>
<h2>Dónde perdió los escaños</h2>
<p data-tipo="dato">De las {sum(1 for v in E23.values() if v)} provincias donde Sumar tenía diputado en 2023, el Frente Amplio se quedó sin ninguno en {len(CERO)}: entre ellas, las cinco andaluzas donde Sumar tenía escaño (Sevilla, que tenía dos, Cádiz, Córdoba, Granada y Málaga), y Girona, Tarragona, A Coruña, Pontevedra, Asturias, Murcia, Las Palmas y Bizkaia. En Barcelona bajó de 5 a 3, en Valencia de 3 a 2 y en Madrid de 6 a 5.</p>
{g1}
<h2>Si hubieran ido juntos</h2>
<p data-tipo="dato">Sumando en una sola lista al Frente Amplio, Podemos y Adelante Andalucía, la izquierda del PSOE habría pasado de {S2["antes"]} a {S2["juntos"]} diputados: el de Asturias, a costa del PSOE, uno en Córdoba, a costa del PP, y otro en Granada, a costa de Vox. El PP, Vox y UPN se quedarían con {S2["der1"]} escaños en lugar de {S2["der0"]}, por encima de los 176 de la mayoría absoluta.</p>
{g2}
<p data-tipo="contexto">Es un ejercicio con los mismos votos: con una sola papeleta, parte de los votantes habrían votado distinto. Lo mismo hicimos antes del 29N con los votos de 2023 en {L("izquierda-dividida-29n", "dónde podía costar más la división a la izquierda")}, y con el reparto de las coaliciones en {L("coaliciones-quien-va-con-quien-29n", "quién iba con quién")}.</p>
'''
preguntas = [('¿Cuántos escaños más habría sacado la izquierda del PSOE yendo junta el 29N?',
              'Con los mismos votos, el Frente Amplio y Podemos juntos habrían sacado uno más, en Asturias. Sumando también a Adelante Andalucía, tres: Asturias, Córdoba y Granada.'),
             ('¿Cuántos votos perdió la izquierda del PSOE respecto a 2023?',
              f'Sumar sacó {n(V23)} votos en 2023 y el Frente Amplio y Podemos, {n(V26)} el 29N, sin contar en ninguno de los dos años el voto exterior.')]
enlaces = f'{L("izquierda-dividida-29n", "La división a la izquierda, antes del 29N")} · {L("adelante-andalucia-diputados-elecciones-generales-29n", "Adelante Andalucía en el Congreso")}'
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N (sin el voto exterior), resultados definitivos de 2023 por provincia y por mesa. '
        "Cálculo: ley d'Hondt con la barrera del 3 % del voto válido en cada provincia; izquierda_dividida_resultado_29n.py, en actualidad/src/resumenes.")
pieza(SLUG, 'La izquierda dividida', TITULO, DEK, '30 de noviembre de 2026', cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';</script>\n')
print(TITULO); print(DEK); print(len(CERO), [nmp(x) for x in CERO], sum(1 for v in E23.values() if v))
