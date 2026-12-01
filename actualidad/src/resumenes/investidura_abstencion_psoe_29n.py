"""La investidura de Feijóo y la abstención del PSOE: las cuentas del Congreso del 29N (Nacho, 1-12-2026 8:14: «De la 1 a la 3,
con citas, mapa, doblemente chequeado todo»).

Datos: escaños del escrutinio provisional (resultados_29n.W, por provincia y candidatura; familias con resultados_29n.familia),
sin el voto exterior, que se cuenta el 4 de diciembre. Mayorías: artículo 99.3 de la Constitución. Investidura de Rajoy de
2016 (170 a favor, 111 en contra, 68 abstenciones; 15 socialistas en contra): La Moncloa y Nació Digital.
Uso, desde la raíz: python3 actualidad/src/resumenes/investidura_abstencion_psoe_29n.py
"""
import collections
import json

import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, cuadrados, figura, mapa_provincias, n, pares, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
SLUG = 'abstencion-psoe-investidura-feijoo-29n'
NP = R.PROV_NOMBRE

U_CE = 'https://www.boe.es/buscar/act.php?id=BOE-A-1978-31229#a99'
U_INFOBAE = 'https://www.infobae.com/espana/2026/12/01/ni-pp-ni-vox-tienen-prisa-por-sentarse-a-negociar-mientras-el-psoe-descarta-facilitar-la-investidura-de-feijoo-es-un-debate-que-no-existe/'
U_MONCLOA_COM = 'https://www.moncloa.com/2026/11/30/investidura-feijoo-pnv-psoe-3478256/'
U_TO_PSOE = 'https://theobjective.com/espana/politica/2026-12-01/dirigentes-psoe-investidura-feijoo-vox/'
U_TO_PP = 'https://theobjective.com/espana/politica/2026-12-01/feijoo-investidura-vox-negociacion/'
U_2016 = 'https://www.lamoncloa.gob.es/presidente/actividades/Paginas/2016/22102016investidura.aspx'
U_2016B = 'https://naciodigital.cat/politica/labstencio-dun-psoe-dividit-fa-rajoy-president_85458_102.html'
U_ES_SANCHEZ = 'https://www.elespanol.com/espana/politica/20261130/pedro-sanchez-dimite-secretario-general-psoe-perder-elecciones/1003744477699_0.html'

# ---------------------------------------------------------------- los 350
PRW = R.W['ambitos']['PR']
ESC = collections.Counter()
ESCP = collections.defaultdict(collections.Counter)
for c, d in PRW.items():
    for s, _, e in d['c']:
        if e:
            f = R.familia(s) or s
            ESC[f] += e
            ESCP[c][f] += e
assert sum(ESC.values()) == 350
assert dict(ESC) == {'PP': 134, 'PSOE': 116, 'VOX': 52, 'FA': 13, 'ERC': 11, 'BILDU': 7, 'JUNTS': 5, 'AA': 4, 'BNG': 3, 'PNV': 3, 'CC': 2}, ESC
UPN = sum(x[2] for c, d in PRW.items() for x in d['c'] if x[0] == 'UPN-PP')
PP_SOLO = ESC['PP'] - UPN
assert (PP_SOLO, UPN) == (132, 2)
SI = ESC['PP']                                  # PP y UPN
PSOE, VOX = ESC['PSOE'], ESC['VOX']
RESTO = 350 - SI - PSOE - VOX
assert RESTO == 48
MAYORIA = 176
assert SI + VOX == 186 >= MAYORIA

# segunda votación: mayoría simple (más síes que noes)
NO_SI_PSOE_SE_ABSTIENE = 350 - SI - PSOE      # Vox y todos los demás, en contra
assert NO_SI_PSOE_SE_ABSTIENE == 100 and SI > NO_SI_PSOE_SE_ABSTIENE
NO_SI_VOX_SE_ABSTIENE = 350 - SI - VOX        # el PSOE y los demás, en contra
assert NO_SI_VOX_SE_ABSTIENE == 164 and SI < NO_SI_VOX_SE_ABSTIENE
# mínimo de abstenciones socialistas con Vox en contra: SI > 350 - SI - a  ->  a > 350 - 2*SI
MIN_ABS = 350 - 2 * SI + 1
assert MIN_ABS == 83 and SI > 350 - SI - MIN_ABS and not SI > 350 - SI - (MIN_ABS - 1)
# con Vox abstenido, cuántos socialistas tendrían que abstenerse: SI > 350 - SI - VOX - a
MIN_ABS_VOX = 350 - 2 * SI - VOX + 1
assert MIN_ABS_VOX == 31
R16 = dict(si=170, no=111, abst=68, psoe_no=15)   # 29-10-2016, La Moncloa y Nació Digital

# ---------------------------------------------------------------- gráficos
COL = R.col
g_cuad = figura(f'Si el PSOE se abstiene: {SI} síes, {PSOE} abstenciones y {NO_SI_PSOE_SE_ABSTIENE} noes',
                'Un cuadrado por diputado en la segunda votación de investidura, con el PSOE abstenido y Vox y el resto de la Cámara en contra',
                cuadrados([(f'Sí: PP ({PP_SOLO}) y UPN ({UPN})', SI, COL('PP'), 1), (f'Abstención: PSOE', PSOE, COL('PSOE'), .45),
                           ('No: Vox y el resto de la Cámara', NO_SI_PSOE_SE_ABSTIENE, 'var(--otros)', 1)], 'Escenario de investidura con la abstención del PSOE', por_fila=20, lado=14),
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N (sin el voto exterior, que se cuenta el 4 de diciembre). En la segunda votación basta con más síes que noes (artículo 99.3 de la Constitución).')
ESCEN = [('PP, UPN y Vox, a favor', SI + VOX, 350 - SI - VOX, COL('PP')),
         ('Vox se abstiene', SI, NO_SI_VOX_SE_ABSTIENE, COL('VOX')),
         (f'Se abstienen {MIN_ABS - 1} del PSOE', SI, 350 - SI - (MIN_ABS - 1), COL('PSOE')),
         (f'Se abstienen {MIN_ABS} del PSOE', SI, 350 - SI - MIN_ABS, COL('PSOE')),
         ('Se abstiene todo el PSOE', SI, NO_SI_PSOE_SE_ABSTIENE, COL('PSOE'))]
g_esc = figura(f'Con Vox en contra, hacen falta {MIN_ABS} abstenciones socialistas',
               'Síes y noes a Feijóo en la segunda votación según quién se abstenga; quien no se abstiene ni vota sí, vota no',
               pares([(t, a, b, c) for t, a, b, c in ESCEN], 350 - SI, 'Síes y noes en cada escenario de investidura', ['sí', 'no'], ml=190),
               f'Fuente: Ministerio del Interior, escrutinio provisional del 29N. Cálculo propio: con {SI} síes del PP y UPN, Feijóo necesita que los noes sean {SI - 1} o menos.',
               tabla=(['Escenario', 'Sí', 'No', 'Abstenciones', '¿Investido?'],
                      [[t, n(a), n(b), n(350 - a - b), 'Sí' if a > b else 'No'] for t, a, b, _ in ESCEN]))
g_2016 = figura(f'2016: {R16["abst"]} abstenciones socialistas para investir a Rajoy',
                'Votos de la segunda votación de investidura de Mariano Rajoy, el 29 de octubre de 2016',
                cuadrados([('Sí: PP, Ciudadanos, CC, Foro y UPN', R16['si'], COL('PP'), 1), ('Abstención: PSOE', R16['abst'], COL('PSOE'), .45),
                           (f'No: Unidos Podemos, ERC, PNV, PDECat, Compromís, Bildu, NC y {R16["psoe_no"]} socialistas', R16['no'], 'var(--otros)', 1)],
                          'Investidura de Rajoy en 2016', por_fila=20, lado=14),
                f'Fuente: <a href="{U_2016}">La Moncloa</a> y <a href="{U_2016B}">Nació Digital</a>, 29-10-2016.')
GAN = {c: max(ESCP[c], key=lambda f: (ESCP[c][f], f == 'PP')) for c in ESCP}
GANV = {c: max([k for k in R.P26 if R.PR26.at[c, k] > 0], key=lambda k: R.PR26.at[c, k]) for c in ESCP}
POPP = {}
for c in ESCP:
    linea = ' · '.join(f'{R.nom(f)} {k}' for f, k in sorted(ESCP[c].items(), key=lambda x: -x[1]))
    POPP[c] = R.pop_prov(c, f'<b>{NP[c]}</b><br>Diputados: {linea}', filas=6)
NGAN = collections.Counter(GANV.values())
g_mapa = figura(f'El PP, primero en {NGAN["PP"]} provincias; el PSOE, en {NGAN["PSOE"]}',
                'Candidatura más votada en cada provincia el 29N. Pasa el dedo o el ratón por cada provincia para ver sus diputados, los votos y el porcentaje de cada candidatura y el cambio desde 2023',
                '<div data-pop="prov">' + mapa_provincias({c: COL(GANV[c]) for c in ESCP}, {}, 'Candidatura más votada en cada provincia', claves=True) + '</div>',
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N, sin el voto exterior.',
                leyenda=[(R.nom(k), COL(k)) for k, _ in NGAN.most_common()])
D = {'POP': {'prov': POPP}}

# ---------------------------------------------------------------- texto
TITULO = f'Con la abstención del PSOE, Feijóo sería investido aunque Vox votara en contra: {SI} síes frente a {NO_SI_PSOE_SE_ABSTIENE} noes'
DEK = (f'Bastaría con que se abstuvieran {MIN_ABS} de los {PSOE} diputados socialistas. En 2016, {R16["abst"]} se abstuvieron para investir a Rajoy. '
       'La presidenta del PSOE, Cristina Narbona, lo ve «imposible».')
cuerpo = f'''<p data-tipo="dato">El PP tiene {PP_SOLO} diputados y UPN, que fue en la misma lista en Navarra, {UPN}: {SI} en total, según el escrutinio provisional de Interior. Con los {VOX} de Vox suman {SI + VOX}, más que los {MAYORIA} de la mayoría absoluta. Es la cuenta que todos dan por hecha. Pero no es la única que sale.</p>
<p data-tipo="dato">La Constitución pide mayoría absoluta en la primera votación de investidura y, si no la hay, «la confianza se entenderá otorgada si obtuviere la mayoría simple» en una segunda, 48 horas después (<a href="{U_CE}">artículo 99.3</a>). Mayoría simple es más síes que noes. Si el PSOE se abstuviera, Feijóo tendría {SI} síes y, como mucho, {NO_SI_PSOE_SE_ABSTIENE} noes, aunque Vox votara en contra con todos los demás grupos.</p>
{g_cuad}
<h2>La propuesta del PNV y el «imposible» de Narbona</h2>
<p data-tipo="contexto">La idea la lanzó el PNV la mañana después de las elecciones. Su portavoz en el Parlamento Vasco, Joseba Díez Antxustegi, pidió a los socialistas que se abstuvieran: «Esto implicaría un pacto para que se permita la gobernabilidad de Feijóo sin la necesidad de pactar con Abascal», dijo en Radio Euskadi, según <a href="{U_MONCLOA_COM}">Moncloa.com</a>.</p>
<p data-tipo="contexto">La presidenta del PSOE, Cristina Narbona, la descartó en RNE: «No la contemplo. He visto tal transformación del PP bajo el liderazgo de Núñez Feijóo, que creo que sería imposible apoyarle por parte de los socialistas», recogió <a href="{U_INFOBAE}">Infobae</a>. La decisión será ahora de la gestora que dirigirá el PSOE tras la dimisión de Pedro Sánchez como secretario general.</p>
<p data-tipo="contexto">Dentro del partido hay quien piensa lo contrario. «La única forma de que Vox no esté en el Gobierno es facilitando la investidura de Feijóo», dijo un alto cargo socialista a <a href="{U_TO_PSOE}">The Objective</a>, que habla de «varios» dirigentes que lo ven así, aunque reconocen que sería «complicada» por la militancia. Otro antiguo dirigente pide seguir la línea del «no es no» de 2016 y lo llama «una trampa» del PP.</p>
<h2>Cuántos socialistas harían falta</h2>
<p data-tipo="dato">No hace falta que se abstenga todo el grupo. Con Vox y el resto de la Cámara en contra, Feijóo necesita que se abstengan al menos {MIN_ABS} de los {PSOE} diputados socialistas: con {MIN_ABS}, los noes serían {350 - SI - MIN_ABS} frente a {SI} síes; con {MIN_ABS - 1}, habría empate a {SI}. Si Vox se abstuviera en vez de votar no, bastarían {MIN_ABS_VOX} abstenciones socialistas.</p>
{g_esc}
<p data-tipo="dato">La abstención de Vox, sola, no basta. Si Vox se abstiene y el PSOE vota en contra con el resto de grupos, Feijóo tendría {SI} síes frente a {NO_SI_VOX_SE_ABSTIENE} noes. Sin un acuerdo con Vox o sin la abstención socialista, no hay investidura.</p>
<h2>El precedente de 2016</h2>
<p data-tipo="dato">Ya pasó una vez. El 29 de octubre de 2016, Mariano Rajoy fue investido en segunda votación con {R16["si"]} votos a favor, {R16["no"]} en contra y {R16["abst"]} abstenciones, todas del PSOE, según <a href="{U_2016}">La Moncloa</a>. Otros {R16["psoe_no"]} socialistas, entre ellos los siete del PSC, rompieron la disciplina y votaron no, recoge <a href="{U_2016B}">Nació Digital</a>. Pedro Sánchez había dejado la secretaría general un mes antes, tras su «no es no» a Rajoy.</p>
{g_2016}
<p data-tipo="contexto">Ahora el PSOE está en una situación parecida: sin secretario general y con una gestora al frente. Será la gestora la que «mantenga las conversaciones con el resto de partidos a partir de ahora», escribe <a href="{U_ES_SANCHEZ}">El Español</a>. Los estatutos le dan un plazo máximo de 90 días, que puede prorrogarse.</p>
<h2>Lo que dicen el PP y Vox</h2>
<p data-tipo="contexto">En el PP nadie cuenta con el PSOE. Su secretario general, Miguel Tellado, dijo que «es prematuro» hablar de pactos: «No han pasado ni 24 horas de las elecciones y corresponde a Feijóo llevar los tiempos», según <a href="{U_INFOBAE}">Infobae</a>. La portavoz en el Congreso, Ester Muñoz, recomendó a PNV y PSOE «mirar hacia dentro y preocuparse de sus partidos», recoge <a href="{U_MONCLOA_COM}">Moncloa.com</a>. Varios barones piden una investidura «rápida» y un pacto con Vox «muy detallado», según <a href="{U_TO_PP}">The Objective</a>: «Cuando hemos hecho pactos de servilletas con Vox no han salido bien», dijo uno.</p>
<p data-tipo="contexto">Santiago Abascal no aclaró si Vox querrá entrar en el Gobierno: «Hoy no voy a entrar en ningún tipo de hipótesis sobre el gobierno, las coaliciones o las fórmulas de la investidura», dijo tras reunir a la dirección de su partido, según <a href="{U_INFOBAE}">Infobae</a>.</p>
<h2>El mapa de los 350</h2>
<p data-tipo="dato">El PP fue la lista más votada en {NGAN["PP"]} de las 52 provincias y el PSOE, en {NGAN["PSOE"]}. EH Bildu fue la más votada en {", ".join(NP[c] for c in sorted(GANV) if GANV[c] not in ("PP", "PSOE"))} y Vox no ganó en ninguna. El PSOE tiene escaño en todas las provincias salvo {", ".join(NP[c] for c in sorted(ESCP) if not ESCP[c]["PSOE"]) or "ninguna"}.</p>
{g_mapa}
<p data-tipo="contexto">Estas cuentas son con el escrutinio provisional. El viernes 4 de diciembre se cuenta el voto exterior, que puede mover algún escaño; lo explicamos en {L("voto-exterior-escanos-viernes-29n", "los escaños que se juegan el viernes")}. Las Cortes se constituyen el 23 de diciembre y después empiezan los plazos de la investidura, que contamos en {L("despues-elecciones-generales-29n-investidura", "qué pasa después de las elecciones")}.</p>
'''
preguntas = [('¿Podría Feijóo ser investido sin los votos de Vox?',
              f'Sí, si el PSOE se abstiene: en la segunda votación basta con más síes que noes. El PP y UPN tienen {SI} diputados; con el PSOE abstenido, los noes serían como mucho {NO_SI_PSOE_SE_ABSTIENE}. Harían falta al menos {MIN_ABS} abstenciones socialistas si Vox vota en contra.'),
             ('¿Cuántos votos necesita Feijóo para la investidura?',
              f'En la primera votación, {MAYORIA}, la mayoría absoluta: el PP, UPN y Vox suman {SI + VOX}. En la segunda, 48 horas después, más síes que noes.')]
enlaces = f'{L("despues-elecciones-generales-29n-investidura", "Los plazos de la investidura")} · {L("mayorias-congreso-senado-elecciones-generales-29n", "Las mayorías del Congreso y el Senado")}'
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N, sin el voto exterior; Constitución, artículo 99; La Moncloa y Nació Digital, investidura de 2016. '
        'Escaños del PP con los de UPN (UPN-PP en Navarra). Cálculo: investidura_abstencion_psoe_29n.py, en actualidad/src/resumenes.')
pieza(SLUG, 'La abstención del PSOE', TITULO, DEK, '1 de diciembre de 2026', POP_ESTILO + cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + POP_JS + '</script>\n')
print(TITULO); print(DEK)
