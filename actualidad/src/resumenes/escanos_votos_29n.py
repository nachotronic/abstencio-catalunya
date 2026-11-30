"""El último escaño del 29N con el escrutinio terminado, lo que cuesta un escaño a cada partido, los votos que no eligieron
a nadie y cómo sería el Congreso con una sola circunscripción.

Reportaje del 30-11-2026 (sigue a ultimo-escano-provincia-elecciones-generales-29n, que en la noche se pintaba en directo).
Datos: escrutinio provisional del Worker (datos/worker_29n_final.json), sin el voto desde el extranjero (CERA), que se cuenta
el viernes 4-12. 2023: resultados definitivos de Interior por provincia, con el CERA (datos/congreso_2023_provincias.json)
y CERA de 2023 por provincia (datos/voto_exterior_cera_provincias_2023.csv).
Reparto: d'Hondt con la barrera del 3 % del voto válido por provincia (resultados_29n.reparto, el de ultimo_escano_29n.py);
aquí se comprueba que da los escaños de Interior en las 52 circunscripciones.
Uso, desde la raíz: python3 actualidad/src/resumenes/escanos_votos_29n.py
"""
import collections
import json

import pandas as pd

import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, RAIZ, barras, figura, mapa_provincias, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
SLUG = 'escanos-votos-sin-escano-elecciones-generales-29n'
W = R.W
PR = W['ambitos']['PR']
TO = W['ambitos']['TO']
NOMX = {'ADELANTE ANDALUCÍA': 'Adelante Andalucía', 'SALF': 'Se Acabó La Fiesta', 'NEX': 'NEX', 'FO': 'Frente Obrero', 'PACMA': 'PACMA'}
fam = R.familia
nom = lambda k: NOMX.get(k, R.nom(k))
col = R.col
ART = {'PP': 'el', 'PSOE': 'el', 'FA': 'el', 'BNG': 'el', 'PNV': 'el'}
el = lambda k: (ART[k] + ' ' if k in ART else '') + nom(k)
al = lambda k: ('al ' + nom(k)) if k in ART else 'a ' + nom(k)
El = lambda k: el(k)[0].upper() + el(k)[1:]
Al = lambda k: al(k)[0].upper() + al(k)[1:]
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')

# ---------------------------------------------------------------- reparto y último escaño por provincia
F = []
SIN = collections.Counter()      # votos sin escaño por familia
VOT = collections.Counter()      # votos por familia
ESC = collections.Counter()      # escaños por familia
for cp, o in PR.items():
    c = [(s, v) for s, v, _ in o['c']]
    if not c or not sum(v for _, v in c):
        continue
    V, e, ult, riv = R.reparto(c, o['bl'], o['el'])
    assert all(e.get(s, 0) == es for s, _, es in o['c']), cp     # mismo reparto que Interior
    perdidos = sum(v for s, v in c if not e.get(s))
    for s, v in c:
        VOT[fam(s)] += v; ESC[fam(s)] += e.get(s, 0)
        if not e.get(s):
            SIN[fam(s)] += v
    F.append(dict(cp=cp, n=o['n'], el=o['el'], esc=o['esc'], V=V, ult=fam(ult[0]), riv=fam(riv[0]), need=riv[1], pct=100 * riv[1] / V,
                  ct=o['ct'], perdidos=perdidos, pperd=100 * perdidos / V))
F = pd.DataFrame(F).set_index('cp').sort_values('need')
assert len(F) == 52, len(F)
ESC_TOT = sum(ESC.values()); assert ESC_TOT == 350, ESC_TOT

# 2023 con el CERA (definitivos), mismo cálculo
P23 = json.load(open(RAIZ / 'actualidad/src/resumenes/datos/congreso_2023_provincias.json'))['PR']
F23 = {}
for cp, o in P23.items():
    V, e, ult, riv = R.reparto([(x[0], x[1]) for x in o['c']], o['bl'], o['el'])
    F23[cp] = dict(need=riv[1], ult=ult[0], riv=riv[0], perdidos=sum(x[1] for x in o['c'] if not e.get(x[0])), V=V)
CERA = pd.read_csv(RAIZ / 'actualidad/src/resumenes/datos/voto_exterior_cera_provincias_2023.csv', dtype={'prov': str}).set_index('prov')
F['cera23'] = CERA.validos_cera.reindex(F.index)
F['need23'] = [F23[c]['need'] for c in F.index]
EN_JUEGO = F[F.need < F.cera23].sort_values('need')    # provincias donde el margen es menor que los votos válidos del CERA de 2023
MIL = F[F.need < 1000]
G1, G2, G3 = F.iloc[0], F.iloc[1], F.iloc[2]
MED = F.need.median(); MED23 = pd.Series([x['need'] for x in F23.values()]).median()
PERD_TOT = int(F.perdidos.sum()); V_TOT = int(F.V.sum())
PERD23 = sum(x['perdidos'] for x in F23.values()); V23 = sum(x['V'] for x in F23.values())
F_PERD = F.sort_values('pperd', ascending=False)

# ---------------------------------------------------------------- lo que cuesta un escaño
CUESTA = sorted(((k, VOT[k] / ESC[k], ESC[k]) for k in ESC if ESC[k]), key=lambda x: x[1])
SIN_NADA = sorted(((k, VOT[k]) for k in VOT if not ESC[k] and VOT[k] > 50000), key=lambda x: -x[1])
F['elect_esc'] = F.ct / F.el
EE = F.sort_values('elect_esc')
SORIA = F.loc['42']; MADRID = F.loc['28']
RATIO = MADRID.elect_esc / SORIA.elect_esc

# ---------------------------------------------------------------- circunscripción única (350 escaños, d'Hondt, sin barrera y con el 3 % nacional)
def dhondt(votos, el, barrera=0.0, V=None):
    V = V or sum(votos.values())
    ok = {k: v for k, v in votos.items() if v >= barrera * V and v > 0}
    e = {k: 0 for k in ok}
    for _ in range(el):
        k = max(ok, key=lambda x: (ok[x] / (e[x] + 1), ok[x])); e[k] += 1
    return e


VALIDOS = sum(VOT.values()) + TO['bl']
UNICA0 = dhondt(dict(VOT), 350, 0, VALIDOS)
UNICA3 = dhondt(dict(VOT), 350, 0.03, VALIDOS)
ORDEN = [k for k, _ in sorted(VOT.items(), key=lambda x: -x[1]) if ESC[k] or UNICA0.get(k)]
DIF = {k: UNICA0.get(k, 0) - ESC[k] for k in ORDEN}
pp_vox = ESC['PP'] + ESC['VOX']; pp_vox_u = UNICA0.get('PP', 0) + UNICA0.get('VOX', 0); pp_vox_u3 = UNICA3.get('PP', 0) + UNICA3.get('VOX', 0)

# ---------------------------------------------------------------- gráficos
g_ult = figura('Los escaños que se decidieron por menos votos',
               'Votos que le faltaron a la candidatura más cercana para quitar el último escaño de cada provincia el 29N. Las diez más ajustadas; el color es el de la candidatura que se quedó a las puertas',
               barras([(f['n'], f['need'], col(f['riv']), f'{n(f["need"])}') for _, f in F.head(10).iterrows()],
                      max(F.head(10).need) * 1.6, 'Votos que faltaron por el último escaño', W=430, ml=125),
               'Fuente: Ministerio del Interior, escrutinio provisional sin voto exterior. Cálculo propio con la ley d’Hondt y la barrera del 3 %.',
               tabla=(['Provincia', 'Escaños', 'Último escaño', 'Más cerca', 'Votos que faltan', '% del voto válido', 'Votos válidos del CERA en 2023'],
                      [[f['n'], f['el'], nom(f['ult']), nom(f['riv']), n(f['need']), n(f['pct'], 2), n(f['cera23'])] for _, f in F.iterrows()]))
g_mapa = figura('Quién se llevó el último escaño de cada provincia', 'El color es el partido que se queda el último escaño el 29N; pasa el dedo o el ratón por cada provincia',
                '<div data-pop="ue">' + mapa_provincias({c: col(f['ult']) for c, f in F.iterrows()}, {}, 'Mapa del último escaño por provincia', claves=True) + '</div>',
                'Fuente: Ministerio del Interior. Cálculo propio.', leyenda=[(nom(k), col(k)) for k, _ in collections.Counter(F.ult).most_common()])
g_cuesta = figura('Lo que cuesta un escaño a cada partido', 'Votos por cada escaño conseguido el 29N, en toda España',
                  barras([(nom(k), v, col(k), f'{n(v)}') for k, v, es in CUESTA], max(v for _, v, _ in CUESTA) * 1.25, 'Votos por escaño', W=430, ml=120),
                  'Fuente: Ministerio del Interior, escrutinio provisional sin voto exterior. Cálculo propio.')
g_elect = figura('Cuántos electores hay detrás de cada diputado', 'Electores residentes en España por escaño en cada provincia el 29N: las cinco con menos y las cinco con más',
                 barras([(f['n'], f['elect_esc'], 'var(--acc)', n(f['elect_esc'])) for _, f in pd.concat([EE.head(5), EE.tail(5)]).iterrows()],
                        EE.elect_esc.max() * 1.15, 'Electores por escaño', W=430, ml=110),
                 'Fuente: Ministerio del Interior (censo de residentes del escrutinio). Cálculo propio.',
                 tabla=(['Provincia', 'Escaños', 'Electores por escaño'], [[f['n'], f['el'], n(f['elect_esc'])] for _, f in EE.iterrows()]))
g_perd = figura('Los votos que no eligieron a nadie', 'Porcentaje del voto válido de cada provincia que fue a candidaturas sin escaño allí el 29N (incluye el voto en blanco)',
                '<div data-pop="sp">' + mapa_provincias({c: 'var(--acc)' for c in F.index}, {},
                                'Mapa del voto sin escaño', opacidad={c: min(1, 0.15 + (f['pperd'] + 100 * PR[c]['bl'] / f['V']) / 45) for c, f in F.iterrows()}, claves=True) + '</div>',
                'Fuente: Ministerio del Interior. Cálculo propio.',
                tabla=(['Provincia', 'Escaños', 'Votos a listas sin escaño', '% del voto válido (con blancos)'],
                       [[f['n'], f['el'], n(f['perdidos']), p(f['pperd'] + 100 * PR[c]['bl'] / f['V'])] for c, f in F_PERD.iterrows()]))
g_unica = figura('El Congreso con una sola circunscripción', 'Escaños del 29N y los que saldrían con los mismos votos repartidos por d’Hondt en toda España, sin barrera',
                 barras([(nom(k), UNICA0.get(k, 0), col(k), f'{UNICA0.get(k, 0)} ({DIF[k]:+d})') for k in ORDEN], max(UNICA0.values()) * 1.2,
                        'Escaños con circunscripción única', W=430, ml=120),
                 'Fuente: Ministerio del Interior. Cálculo propio: d’Hondt con 350 escaños y los votos de todas las provincias sumados por partido.',
                 tabla=(['Partido', 'Votos', 'Escaños el 29N', 'Una circunscripción, sin barrera', 'Una circunscripción, barrera del 3 %'],
                        [[nom(k), n(VOT[k]), ESC[k], UNICA0.get(k, 0), UNICA3.get(k, 0)] for k in ORDEN]))

# ---------------------------------------------------------------- texto
gana_u = [k for k in ORDEN if DIF[k] > 0]; pierde_u = [k for k in ORDEN if DIF[k] < 0]
cuesta_min, cuesta_max = CUESTA[0], CUESTA[-1]
cera_txt = ord_([f'{f["n"]} ({n(f["need"])} votos de margen; {n(f["cera23"])} votos válidos desde fuera en 2023)' for _, f in EN_JUEGO.head(6).iterrows()])
cuerpo = f'''
<p data-tipo="dato">El último de los 350 escaños que se repartieron el 29N con más apuros fue el de {G1["n"]}: {el(G1["ult"])} se lo llevó y {al(G1["riv"])} le faltaron {n(G1["need"])} votos para quitárselo, el {n(G1["pct"], 2)} % del voto válido de la provincia. Le siguen {G2["n"]}, donde {el(G2["riv"])} se quedó a {n(G2["need"])} votos de arrebatar el último escaño {al(G2["ult"])}, y {G3["n"]}, a {n(G3["need"])} votos ({el(G3["riv"])} frente {al(G3["ult"])}). En {len(MIL)} provincias el último escaño se decidió por menos de mil votos.</p>
<p data-tipo="dato">La noche electoral seguimos {L("ultimo-escano-provincia-elecciones-generales-29n", "el último escaño de cada provincia en directo")}, minuto a minuto. Con el escrutinio provisional terminado ({p(R.ESCRUTADO)} % de las mesas), estos son los márgenes, y el reparto que sale de aplicar la ley d’Hondt con la barrera del 3 % coincide, provincia a provincia, con los escaños que da el Ministerio del Interior.</p>
<div class="resumen"><b>En corto</b><ul>
<li>El escaño más ajustado, en {G1["n"]}: {al(G1["riv"])} le faltaron {n(G1["need"])} votos.</li>
<li>La mitad de las provincias tienen un último escaño que se decidió por menos de {n(MED)} votos (en 2023, {n(MED23)}).</li>
<li>Un escaño le costó {al(cuesta_min[0])} {n(cuesta_min[1])} votos y {al(cuesta_max[0])}, {n(cuesta_max[1])}.</li>
<li>{n(PERD_TOT)} votos, el {p(100 * PERD_TOT / V_TOT)} % del voto válido, fueron a listas que no sacaron escaño en su provincia.</li>
<li>Con una sola circunscripción, PP y Vox sumarían {pp_vox_u} escaños, frente a los {pp_vox} que tienen.</li>
</ul></div>
{g_ult}
<p data-tipo="contexto">A las 21.30, con el recuento a medias, el secretario general del PP, Miguel Tellado, describía la noche como «de infarto, con muchos escaños decidiéndose en foto-finish», según el directo de <a href="https://www.elmira.es/articulo/nacional/elecciones-29n-2026-directo-votaciones-ultima-hora-feijoo-abascal-pedro-sanchez/20261129132439631590.html">El MIRA</a>.</p>
{g_mapa}
<h2>Falta el voto de fuera</h2>
<p data-tipo="contexto">Estos márgenes no son todavía los definitivos. El voto de los españoles inscritos en el censo de residentes en el extranjero (CERA) se cuenta en el escrutinio general, que este año empieza el viernes 4 de diciembre, como explicamos en {L("voto-exterior-cera-loreg-29n", "la pieza sobre el voto desde el extranjero")}. Y puede cambiar escaños: en 2023 le dio uno al PP en Madrid, que pasó de 15 a 16 diputados mientras el PSOE bajaba de 11 a 10, una historia que contamos en {L("ley-nietos-voto-exterior-29n", "esta pieza")}.</p>
<p data-tipo="dato">{f"Hay {len(EN_JUEGO)} provincias donde el margen del último escaño es menor que los votos válidos que llegaron desde el extranjero en 2023. Las seis más ajustadas: {cera_txt}. Que el margen sea menor no quiere decir que el escaño vaya a cambiar: haría falta que el voto de fuera se repartiera de forma muy distinta al de dentro." if len(EN_JUEGO) else "En ninguna provincia el margen del último escaño es menor que los votos válidos que llegaron desde el extranjero en 2023."}</p>
<h2>Lo que cuesta un escaño</h2>
<p data-tipo="dato">Repartidos los 350 escaños, {al(cuesta_min[0])} cada diputado le salió por {n(cuesta_min[1])} votos, el precio más bajo. En el otro extremo, {al(cuesta_max[0])} le costó {n(cuesta_max[1])} votos cada uno y {al(CUESTA[-2][0])}, {n(CUESTA[-2][1])}. Al PP, {n(VOT["PP"] / ESC["PP"])}; al PSOE, {n(VOT["PSOE"] / ESC["PSOE"])}; a Vox, {n(VOT["VOX"] / ESC["VOX"])}.</p>
<p data-tipo="dato">{f"Y hay partidos con muchos votos y ningún escaño: {ord_([f'{nom(k)}, con {n(v)}' for k, v in SIN_NADA])}." if SIN_NADA else ""}</p>
{g_cuesta}
<p data-tipo="patron">La diferencia no es un error del recuento: es el sistema. Los partidos que reparten sus votos por toda España sin ser primeros ni segundos en casi ninguna provincia pagan más por cada escaño, y los que concentran su voto en pocas provincias, o ganan en las pequeñas, pagan menos.</p>
<p data-tipo="dato">Detrás de cada diputado de {SORIA["n"]} hay {n(SORIA["elect_esc"])} electores; detrás de cada uno de {MADRID["n"]}, {n(MADRID["elect_esc"])}, {p(RATIO)} veces más. La provincia con menos electores por escaño es {EE.iloc[0]["n"]} ({n(EE.iloc[0]["elect_esc"])}) y la que más, {EE.iloc[-1]["n"]} ({n(EE.iloc[-1]["elect_esc"])}).</p>
<blockquote class="cita"><p>«El voto de un ciudadano de Soria tiene un valor, en términos de representación parlamentaria, cerca de cinco veces superior al de uno de Madrid.»</p><footer>Pablo Simón, politólogo, en <a href="https://es.ara.cat/misc/articulo-pablo-simon-manipulacion-electoral_1_1758559.html">Ara</a> (30-11-2015)</footer></blockquote>
<p data-tipo="contexto">Simón escribía en 2015, con otro censo; con el del 29N, la diferencia entre Soria y Madrid es de {p(RATIO)} veces en electores por escaño. En el mismo artículo explicaba el motivo: «Esto genera que algunas provincias despobladas tengan un peso específico muy superior». Cada provincia tiene dos escaños fijos y el resto se reparte por población, y en las que eligen tres, cuatro o cinco diputados la barrera real para entrar está muy por encima del 3 % que fija la ley.</p>
{g_elect}
<h2>Los votos que no eligieron a nadie</h2>
<p data-tipo="dato">El 29N, {n(PERD_TOT)} votos fueron a candidaturas que se quedaron sin escaño en su provincia: el {p(100 * PERD_TOT / V_TOT)} % del voto válido. En 2023, con el voto exterior ya contado, fueron {n(PERD23)}, el {p(100 * PERD23 / V23)} %. A ellos se suman los {n(TO["bl"])} votos en blanco, que cuentan para calcular la barrera del 3 % pero no van a nadie.</p>
<p data-tipo="dato">Por provincias, donde más voto se quedó sin representación fue en {F_PERD.iloc[0]["n"]} (que, como {F_PERD.iloc[1]["n"]}, elige un solo diputado; {p(F_PERD.iloc[0]["pperd"])} % del voto válido, sin contar los blancos), {F_PERD.iloc[1]["n"]} ({p(F_PERD.iloc[1]["pperd"])} %) y {F_PERD.iloc[2]["n"]} ({p(F_PERD.iloc[2]["pperd"])} %). Donde menos, en {F_PERD.iloc[-1]["n"]} ({p(F_PERD.iloc[-1]["pperd"])} %). Por partidos, los que más votos sin escaño acumularon fueron {ord_([f"{el(k)} ({n(v)})" for k, v in SIN.most_common(4)])}.</p>
{g_perd}
<h2>Y si toda España fuera una sola circunscripción</h2>
<p data-tipo="hipotesis">Es un ejercicio, no una predicción: con otro sistema, los partidos harían otra campaña y muchos votantes votarían distinto, porque no tendría sentido el voto útil provincial. Pero sirve para medir lo que pesa el reparto por provincias. Con los mismos votos del 29N repartidos por d’Hondt entre los 350 escaños de una sola circunscripción, y sin barrera, {ord_([f"{el(k)} tendría {UNICA0.get(k, 0)} ({DIF[k]:+d})" for k in ORDEN[:4]])}.</p>
<p data-tipo="dato">Ganarían escaños {ord_([el(k) for k in gana_u]) or "ninguno"}, y perderían {ord_([el(k) for k in pierde_u]) or "ninguno"}. PP y Vox, que suman {pp_vox} escaños con el sistema actual, tendrían {pp_vox_u}; con una barrera del 3 % en toda España, {pp_vox_u3}. La mayoría absoluta está en 176.</p>
{g_unica}
<p data-tipo="contexto">Qué hace cada partido con estos escaños, y qué mayorías salen, está en {L("despues-elecciones-generales-29n-investidura", "la pieza sobre la investidura")}. Los resultados de cada provincia, con todos sus votos, en la <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">página de resultados</a>.</p>
'''
preguntas = [
    ('¿Cuál fue el escaño más ajustado de las elecciones del 29N?',
     f'El último de {G1["n"]}: {el(G1["ult"])} se lo llevó y {al(G1["riv"])} le faltaron {n(G1["need"])} votos, con el escrutinio provisional y sin el voto exterior.'),
    ('¿Puede cambiar algún escaño con el voto desde el extranjero?',
     f'Sí: se cuenta a partir del viernes 4 de diciembre. En 2023 le dio un escaño al PP en Madrid. {f"Este año hay {len(EN_JUEGO)} provincias con un margen menor que los votos que llegaron desde fuera en 2023." if len(EN_JUEGO) else ""}'),
    ('¿Cuántos votos cuesta un escaño?',
     f'Depende del partido: {al(cuesta_min[0])} le costó {n(cuesta_min[1])} votos cada uno y {al(cuesta_max[0])}, {n(cuesta_max[1])}. Al PP, {n(VOT["PP"] / ESC["PP"])}, y al PSOE, {n(VOT["PSOE"] / ESC["PSOE"])}.'),
    ('¿Cuántos votos se quedaron sin escaño el 29N?', f'{n(PERD_TOT)}, el {p(100 * PERD_TOT / V_TOT)} % del voto válido, más {n(TO["bl"])} votos en blanco.'),
]
enlaces = (f'<a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026</a> · '
           f'{L("ultimo-escano-provincia-elecciones-generales-29n", "El último escaño de cada provincia, en directo")} · {L("voto-exterior-cera-loreg-29n", "El voto desde el extranjero")}')
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N (sin voto exterior) y resultados definitivos de 2023 (con voto exterior). '
        "Cálculo: ley d'Hondt con la barrera del 3 % por provincia; los votos que faltan son los que necesita la candidatura más cercana para que su siguiente cociente supere al del último escaño. "
        'Script: actualidad/src/resumenes/escanos_votos_29n.py.')
titulo = f'El último escaño de {G1["n"]} se decidió por {n(G1["need"])} votos, y {n(PERD_TOT)} votos se quedaron sin diputado'
dek = (f'{Al(cuesta_min[0])} cada escaño le costó {n(cuesta_min[1])} votos y {al(cuesta_max[0])}, {n(cuesta_max[1])}. '
       f'Con una sola circunscripción, PP y Vox tendrían {pp_vox_u} escaños. Y falta el voto de fuera, que en 2023 movió uno en Madrid.')
# Ventanas de los mapas: votos y % de cada candidatura en la provincia (Nacho, 30-11-2026: «tanto el % como el num de votos»)
_f = R._f
POP = {'ue': {c: R.pop_prov(c, f'<b>{f["n"]}</b><br>Último escaño: {nom(f["ult"])}; a {nom(f["riv"])} le faltaron {_f(f["need"])} votos') for c, f in F.iterrows()},
       'sp': {c: R.pop_prov(c, f'<b>{f["n"]}</b><br>Sin escaño: {_f(f["perdidos"])} votos a listas + {_f(PR[c]["bl"])} en blanco ({_f(f["pperd"] + 100 * PR[c]["bl"] / f["V"], 1)} % del válido)') for c, f in F.iterrows()}}
datos_js = '<script>const D=' + json.dumps({'POP': POP}, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + POP_JS + '</script>\n'
pieza(SLUG, 'Escaños y votos del 29N', titulo, dek, '30 de noviembre de 2026', POP_ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek)
print(F[['n', 'el', 'ult', 'riv', 'need', 'cera23']].head(12))
print('CUESTA', [(k, round(v)) for k, v, _ in CUESTA]); print('SIN_NADA', SIN_NADA)
print('UNICA', {k: (ESC[k], UNICA0.get(k, 0), UNICA3.get(k, 0)) for k in ORDEN}); print('EN_JUEGO', list(EN_JUEGO.n))
print('perd', PERD_TOT, V_TOT, PERD23, V23, 'med', MED, MED23, 'ratio', RATIO)
