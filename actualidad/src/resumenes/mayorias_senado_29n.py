"""Las mayorías que salen del 29N en el Congreso y en el Senado.

Reportaje del 30-11-2026. Congreso: escaños del escrutinio provisional (Worker, sin voto exterior). Senado: senadores
elegidos del escrutinio provisional del Senado (Worker, senado TO/CI) y los 58 designados por los parlamentos
autonómicos (23 del PP y 5 de Vox, según Europa Press, 26-10-2026; ver pacto-pp-vox-senado-provincias-29n).
Tres quintos del Senado (art. 159 CE, magistrados del Constitucional): 3/5 de elegidos + designados, redondeado hacia arriba.
Uso, desde la raíz: python3 actualidad/src/resumenes/mayorias_senado_29n.py
"""
import collections
import math

import resultados_29n as R
from comun import BASE, barras, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
SLUG = 'mayorias-congreso-senado-elecciones-generales-29n'
W = R.W
nom, col = R.nom, R.col
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')
EP_DESIG = 'https://www.europapress.es/nacional/noticia-senado-tiene-casi-60-escanos-asignados-margen-elecciones-23-pp-19-psoe-vox-20261026175641.html'
EP_140 = 'https://www.europapress.es/nacional/noticia-pp-vox-esperan-lograr-140-senadores-gracias-pacto-concurrir-senado-20261026185958.html'
EP_ABASCAL = 'https://www.europapress.es/nacional/noticia-abascal-ve-renuncia-vox-presentar-candidaturas-senado-gesto-patriotico-todo-espana-20261026203730.html'
_CI = R.W['senado']['CI']   # Vox sí se presentó al Senado (repaso del 30-11): candidatos y circunscripciones
VOX_SEN_CAND = sum(1 for o in _CI.values() for c in o['c'] if c[0].upper() == 'VOX')
VOX_SEN_CIRC = sum(1 for o in _CI.values() if any(c[0].upper() == 'VOX' for c in o['c']))
assert (VOX_SEN_CAND, VOX_SEN_CIRC) == (106, 46) and not any(c[3] for o in _CI.values() for c in o['c'] if c[0].upper() == 'VOX')
CE159 = 'https://www.boe.es/buscar/act.php?id=BOE-A-1978-31229#a159'
DESIG = 58; DESIG_PPVOX = 28

# ---------------------------------------------------------------- Congreso
E = collections.Counter(); E23 = collections.Counter()
for s, _, e in W['ambitos']['TO']['c']:
    E[R.familia(s)] += e
for s, _, e in W['ant23']['ambitos']['TO']['c']:
    k = R.familia(s); k = 'PP' if s in ('U.P.N.', 'UPN') else ('FA' if s == 'SUMAR' else k)
    E23[k] += e
assert sum(E.values()) == 350 and sum(E23.values()) == 350
UPN_C = sum(e for s_, _, e in W['ambitos']['TO']['c'] if 'UPN' in s_.upper())   # escaños de UPN-PP en Navarra, contados en el PP
DCHA = E['PP'] + E['VOX']; DCHA23 = E23['PP'] + E23['VOX']
IZQ = ['PSOE', 'FA', 'ERC', 'BILDU', 'PNV', 'BNG', 'JUNTS', 'CC', 'AA', 'PODEMOS']
RESTO = 350 - DCHA
BLOQ = sum(E[k] for k in IZQ)
OTROS_DCHA = {k: v for k, v in E.items() if k not in IZQ and k not in ('PP', 'VOX') and v}
# primera votación de investidura (176) y segunda (más sí que no)
PP_SOLO_2 = E['PP'] > 350 - E['PP'] - E['VOX']        # con abstención de Vox
GRAN = E['PP'] + E['PSOE']
F3 = 210   # tres quintos del Congreso (reforma constitucional, art. 167)

# ---------------------------------------------------------------- Senado
S = W['senado']; S23 = W['ant23']['senado']
ESC_S = S['TO']['esc']
SEN = collections.Counter(); SEN23 = collections.Counter()
for s, e in S['TO']['c']:
    k = 'PP' if s in ('PP', 'UPN-PP') else ('SDP' if s.startswith('SDP') else s); SEN[k] += e
for s, e in S23['TO']['c']:
    k = 'PP' if s in ('PP', 'U.P.N.') else s; SEN23[k] += e
EL = S['TO']['el']; TOTAL_S = EL + DESIG; TRES5 = math.ceil(0.6 * TOTAL_S); MAY_S = TOTAL_S // 2 + 1
PPVOX_S = SEN['PP'] + SEN.get('VOX', 0) + DESIG_PPVOX
FALTAN = TRES5 - PPVOX_S
TOP = sorted(((v[2], v[1], v[0], c['n']) for c in S['CI'].values() for v in c['c'] if v[3]), reverse=True)
# provincias donde la lista de la izquierda (SDP) gana senadores de mayoría (3 de 4)
SDP_MAY = [c['n'] for c in S['CI'].values() if c['el'] == 4 and sum(v[3] for v in c['c'] if v[0].startswith('SDP')) >= 3]
PP_MAY = [c['n'] for c in S['CI'].values() if c['el'] == 4 and sum(v[3] for v in c['c'] if v[0] in ('PP', 'UPN-PP')) >= 3]
# ajustados: último senador elegido frente al primero no elegido
AJ = []
for c in S['CI'].values():
    el = sorted([v for v in c['c'] if v[3]], key=lambda v: v[2]); no = sorted([v for v in c['c'] if not v[3]], key=lambda v: -v[2])
    if el and no and el[0][0] != no[0][0]:
        AJ.append((el[0][2] - no[0][2], c['n'], el[0], no[0]))
AJ.sort()

# ---------------------------------------------------------------- gráficos
ORDEN = sorted([k for k in E if E[k]], key=lambda k: -E[k])
g_cong = figura('El Congreso del 29N', 'Escaños por partido y cambio desde 2023. El PP incluye los escaños de UPN-PP en Navarra (en 2023, el de UPN)',
                barras([(nom(k), E[k], col(k), f'{E[k]} ({E[k] - E23.get(k, 0):+d})') for k in ORDEN], max(E.values()) * 1.25, 'Escaños en el Congreso', W=430, ml=150, linea=None),
                'Fuente: Ministerio del Interior, escrutinio provisional sin voto exterior; 2023, resultados definitivos. Frente Amplio frente a Sumar en 2023.')
g_bloq = figura('Las cuentas de la investidura', 'Escaños de cada suma posible; la línea marca la mayoría absoluta, 176',
                barras([('PP + Vox', DCHA, col('VOX'), str(DCHA)), ('PP + PSOE', GRAN, col('PSOE'), str(GRAN)),
                        ('PSOE y todos los demás', BLOQ, col('PSOE'), str(BLOQ)), ('PP solo', E['PP'], col('PP'), str(E['PP']))], 300, 'Sumas de escaños', W=430, ml=160,
                       linea=(176, '176'), separar=True),
                'Fuente: Ministerio del Interior. Cálculo propio.')
SEN_ORD = sorted([k for k in SEN if SEN[k]], key=lambda k: -SEN[k])
NOMS = {'SDP': 'Senado de Progreso (PSOE y Frente Amplio)', 'PP': 'PP (con UPN-PP)', 'ERC-EH BILDU': 'ERC-EH Bildu', 'A.H.I.': 'AHI', 'ASG': 'ASG'}
COLS = {'SDP': 'var(--psoe)', 'PSOE': 'var(--psoe)', 'PP': 'var(--pp)', 'ERC-EH BILDU': 'var(--erc)'}
g_sen = figura('Los senadores elegidos el 29N', f'Senadores por candidatura, con el {p(ESC_S)} % escrutado. Sin los {DESIG} que designan los parlamentos autonómicos',
               barras([(NOMS.get(k, k), SEN[k], COLS.get(k, 'var(--otros)'), str(SEN[k])) for k in SEN_ORD], max(SEN.values()) * 1.25, 'Senadores elegidos', W=430, ml=190),
               'Fuente: Ministerio del Interior, escrutinio provisional del Senado.')

# ---------------------------------------------------------------- texto
cuerpo = f'''
<p data-tipo="dato">El PP y Vox suman {DCHA} escaños en el Congreso que sale del 29N, {DCHA - 176} por encima de la mayoría absoluta de 176. El PP tiene {E["PP"]} (con los {UPN_C} de UPN-PP en Navarra) y Vox, {E["VOX"]}; en 2023 sumaban {DCHA23}, contando el escaño de UPN. El PSOE se queda en {E["PSOE"]} ({E["PSOE"] - E23["PSOE"]:+d}), y todos los partidos que apoyaron o podrían apoyar a Pedro Sánchez juntos suman {BLOQ}, lejos de los 176.</p>
<p data-tipo="dato">Para la investidura, a Alberto Núñez Feijóo le bastaría el sí de Vox en la primera votación. Con la abstención de Vox no le llegaría en la segunda: el PP solo tiene {E["PP"]} escaños y los demás partidos, sin Vox, suman {350 - E["PP"] - E["VOX"]}.</p>
<div class="resumen"><b>En corto</b><ul>
<li>Congreso: PP {E["PP"]} (con los {UPN_C} de UPN-PP) y Vox {E["VOX"]}, {DCHA} juntos; mayoría absoluta, 176.</li>
<li>El PSOE y todos sus posibles socios suman {BLOQ}.</li>
<li>Senado: el PP {"saca" if ESC_S >= 99.9 else "lleva"} {SEN["PP"]} de los {EL} senadores elegidos, con UPN-PP; la lista conjunta de PSOE y Frente Amplio, {SEN.get("SDP", 0)}.</li>
<li>Con sus designados, PP y Vox {"llegan a" if FALTAN <= 0 else "se quedan en"} {PPVOX_S} senadores; los tres quintos que hacen falta para el Constitucional son {TRES5}.</li>
</ul></div>
{g_cong}
<blockquote class="cita"><p>«¡Misión cumplida: se va, se va, porque le hemos echado todos juntos, ya es el pasado!»</p><footer>Santiago Abascal, presidente de Vox, en la sede de Bambú, según el directo de <a href="https://www.elmira.es/articulo/nacional/elecciones-29n-2026-directo-votaciones-ultima-hora-feijoo-abascal-pedro-sanchez/20261129132439631590.html">El MIRA</a> (29-11-2026)</footer></blockquote>
<h2>Las cuentas de la investidura</h2>
<p data-tipo="contexto">La investidura necesita en la primera votación «la mayoría absoluta de sus miembros», 176 diputados, y en la segunda, 48 horas después, basta con más síes que noes, como dice el <a href="https://www.boe.es/buscar/act.php?id=BOE-A-1978-31229#a99">artículo 99 de la Constitución</a>. Los plazos, desde la constitución de las Cortes, están en {L("despues-elecciones-generales-29n-investidura", "esta pieza")}.</p>
<p data-tipo="dato">Con los resultados del 29N, PP y Vox suman {DCHA}: con el sí de los dos, la investidura sale en la primera votación. PP y PSOE juntos tendrían {GRAN}, más que los tres quintos ({F3}) que exige una reforma constitucional. Ninguna otra suma de dos partidos llega a 176.</p>
{g_bloq}
<p data-tipo="contexto">Feijóo habló desde el balcón de Génova pasada la medianoche. Prometió gobernar «con serenidad y con firmeza» y «gobernar para todos los españoles, voten a quien hayan votado», según el directo de <a href="https://www.elmira.es/articulo/nacional/elecciones-29n-2026-directo-votaciones-ultima-hora-feijoo-abascal-pedro-sanchez/20261129132439631590.html">El MIRA</a>. Desde Ferraz, Sánchez reconoció la derrota: «Es nuestro deber democrático reconocerlo». Y avisó de cómo será su oposición: «Cuando enciendan la motosierra para recortar servicios públicos, estaremos enfrente».</p>
<h2>El Senado</h2>
<p data-tipo="dato">En el Senado, el PP {"ha sacado" if ESC_S >= 99.9 else "lleva"} {SEN["PP"]} de los {EL} senadores que se eligen en las urnas, con los de UPN-PP en Navarra; en 2023 sacó {SEN23["PP"]}. Senado de Progreso, la lista conjunta del PSOE y el Frente Amplio, {"ha sacado" if ESC_S >= 99.9 else "lleva"} {SEN.get("SDP", 0)}, y el PSOE, donde fue por separado, {SEN.get("PSOE", 0)}. ERC y EH Bildu, juntos, {SEN.get("ERC-EH BILDU", 0)}. Vox no ha sacado ninguno, aunque presentó {VOX_SEN_CAND} candidatos en {VOX_SEN_CIRC} de las {len(R.W["senado"]["CI"])} circunscripciones. Abascal había defendido como un gesto patriótico la renuncia de Vox a presentar candidaturas al Senado tras su pacto con el PP, según <a href="{EP_ABASCAL}">Europa Press</a>, pero en las papeletas sí estuvo.</p>
<p data-tipo="dato">{f"La lista conjunta de la izquierda ganó tres de los cuatro senadores en {len(SDP_MAY)} provincias ({ord_(SDP_MAY)}), y el PP en {len(PP_MAY)}." if SDP_MAY else f"El PP ganó tres de los cuatro senadores en {len(PP_MAY)} provincias."} El senador más votado de España es {TOP[0][1]} ({nom(TOP[0][2])}, {TOP[0][3]}), con {n(TOP[0][0])} votos.</p>
{g_sen}
<h2>Los tres quintos del Constitucional</h2>
<p data-tipo="contexto">El pacto del Senado buscaba una mayoría concreta: la de tres quintos, la que hace falta para que el Senado proponga a cuatro de los doce magistrados del Tribunal Constitucional (<a href="{CE159}">artículo 159</a>). El Senado tiene {EL} senadores elegidos ({EL - S23["TO"]["el"]} más que en 2023, porque Eivissa y Formentera eligen ahora uno cada una) y {DESIG} designados por los parlamentos autonómicos; de esos designados, 28 son del PP y de Vox, 23 de ellos del PP, según <a href="{EP_DESIG}">Europa Press</a>. PP y Vox esperaban «lograr 140 senadores» gracias al pacto, según el titular de <a href="{EP_140}">Europa Press</a> del 26 de octubre.</p>
<p data-tipo="dato">Con {SEN["PP"]} elegidos y {DESIG_PPVOX} designados, PP y Vox {"llegan a" if FALTAN <= 0 else "se quedan en"} {PPVOX_S} senadores, {f"{FALTAN} por debajo de" if FALTAN > 0 else ("justo en" if FALTAN == 0 else f"{-FALTAN} por encima de")} los {TRES5} de los tres quintos. La mayoría absoluta del Senado, {MAY_S}, la tiene el PP solo. Los designados tampoco son fijos: cada parlamento autonómico los renueva tras sus propias elecciones, como explicamos en {L("pacto-pp-vox-senado-provincias-29n", "la pieza del pacto del Senado")}.</p>
{f'<p data-tipo="dato">El senador elegido por menos margen es {AJ[0][2][1]} ({nom(AJ[0][2][0])}, {AJ[0][1]}), que supera por {n(AJ[0][0])} votos a {AJ[0][3][1]} ({nom(AJ[0][3][0]) if not AJ[0][3][0].startswith("SDP") else "Senado de Progreso"}).</p>' if AJ else ''}
<p data-tipo="contexto">{"Estas cifras son del escrutinio provisional del Senado, con el " + p(ESC_S) + " % escrutado: un senador ajustado todavía puede cambiar." if ESC_S < 99.9 else "Son cifras del escrutinio provisional, sin el voto desde el extranjero, que se cuenta a partir del viernes 4 de diciembre."}</p>
'''
preguntas = [
    ('¿Tienen mayoría absoluta PP y Vox tras el 29N?', f'Sí: suman {DCHA} escaños en el Congreso, {DCHA - 176} más que los 176 de la mayoría absoluta.'),
    ('¿Cuántos diputados tiene el PP?', f'{E["PP"]}, contando los {UPN_C} de UPN-PP, la lista conjunta con UPN en Navarra. Con los {E["VOX"]} de Vox suman {DCHA}.'),
    ('¿Cuántos senadores tiene el PP?', f'{SEN["PP"]} de los {EL} elegidos el 29N, con UPN-PP, más sus {23} designados por los parlamentos autonómicos.'),
    ('¿Tienen PP y Vox los tres quintos del Senado?', f'{"Sí" if FALTAN <= 0 else "No"}: con sus designados suman {PPVOX_S}, y los tres quintos son {TRES5}.'),
]
enlaces = (f'{L("despues-elecciones-generales-29n-investidura", "Después del 29N: los plazos de la investidura")} · '
           f'{L("pacto-pp-vox-senado-provincias-29n", "El pacto del Senado de PP y Vox")} · <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados</a>')
foot = ('Datos: Ministerio del Interior, escrutinio provisional del Congreso y del Senado del 29N; Europa Press, senadores designados. '
        'Script: actualidad/src/resumenes/mayorias_senado_29n.py.')
titulo = (f'PP y Vox suman {DCHA} escaños, {DCHA - 176} por encima de la mayoría absoluta, '
          + (f'y se quedan a {FALTAN} senadores de los tres quintos' if FALTAN > 0 else 'y tienen los tres quintos del Senado'))
dek = (f'El PP saca {E["PP"]} diputados y Vox, {E["VOX"]}. En el Senado, el PP tiene {SEN["PP"]} de los {EL} elegidos; con los designados, PP y Vox suman {PPVOX_S}, '
       f'y para proponer magistrados del Constitucional hacen falta {TRES5}.')
pieza(SLUG, 'Las mayorías del 29N', titulo, dek, '30 de noviembre de 2026', cuerpo, preguntas, enlaces, foot)
print(titulo); print(dek); print(dict(E), dict(E23)); print(dict(SEN), dict(SEN23), ESC_S, TRES5, PPVOX_S); print(SDP_MAY, PP_MAY); print(AJ[:3]); print(TOP[:2])
