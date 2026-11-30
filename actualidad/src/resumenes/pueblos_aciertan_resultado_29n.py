"""Los pueblos que siempre aciertan, después del 29N: cuántos de los 24 que habían votado al ganador en las 16 generales
(1977-2023) volvieron a votar al partido más votado en España.

Reportaje del 30-11-2026; sigue a pueblos-que-siempre-aciertan-29n (26-11), con el mismo criterio: partido más votado del
municipio frente al de España; un empate de los dos primeros no es acierto. Porcentajes sobre votos a candidaturas, como
en aquella pieza. 2023: datos/pueblos_aciertan_2023.csv. 29N: resultados_29n.py (escrutinio provisional del Worker).
El ganador en España el 29N es el PP (más votos y más escaños; se comprueba abajo).
Uso, desde la raíz: python3 actualidad/src/resumenes/pueblos_aciertan_resultado_29n.py
"""
import csv
import json

import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, RAIZ, barras, figura, n, pieza
from graficos29n import dispersion

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
SLUG = 'pueblos-que-siempre-aciertan-resultado-29n'
M = R.M26
nom, col = R.nom, R.col
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')
ART = {'PP': 'el PP', 'PSOE': 'el PSOE', 'VOX': 'Vox', 'FA': 'el Frente Amplio'}
el = lambda k: ART.get(k, nom(k))

TO = R.W['ambitos']['TO']['c']
GANA = max(TO, key=lambda x: x[1])[0]
assert GANA == 'PP' and max(TO, key=lambda x: x[2])[0] == 'PP'

F = list(csv.DictReader(open(RAIZ / 'actualidad/src/resumenes/datos/pueblos_aciertan_2023.csv', encoding='utf-8')))
F = [f for f in F if f['grupo'] in ('siempre', 'empate')]
g26, s26, mg26 = R.ganador(M, R.P26)
for f in F:
    c = f['mun_code'].zfill(5); f['c'] = c
    for k in ('censo', 'PP', 'PSOE', 'votos_candidaturas'):
        f[k] = int(f[k])
    v = M.loc[c]; cand = v.candidaturas
    f.update(g=g26[c], s=s26[c], mg=int(mg26[c]), pp=100 * v.PP / cand, psoe=100 * v.PSOE / cand, vox=100 * v.VOX / cand,
             d26=100 * (v.PP - v.PSOE) / cand, d23=100 * (f['PP'] - f['PSOE']) / f['votos_candidaturas'], v26=int(v.PP - v.PSOE),
             ok=bool(R.ESC_OK[c]), acierta=g26[c] == GANA)
S = [f for f in F if f['grupo'] == 'siempre']; EMP = [f for f in F if f['grupo'] == 'empate']
assert len(S) == 24 and len(EMP) == 4
SI = [f for f in S if f['acierta']]; NO = [f for f in S if not f['acierta']]
FALLA = [f for f in NO if f['g'] != 'EMPATE']; EMPATA = [f for f in NO if f['g'] == 'EMPATE']
EMP_SI = [f for f in EMP if f['acierta']]
SIN_TERMINAR = [f['municipio'] for f in F if not f['ok']]
JACA = next(f for f in S if f['municipio'] == 'Jaca'); PLAS = next(f for f in S if f['municipio'] == 'Plasencia')
AYER = next(f for f in S if f['municipio'] == 'Ayerbe')
AJUST = sorted(SI, key=lambda f: f['mg'])
# España, mismo criterio (sobre candidaturas, sin voto exterior)
T = R.T26
ESP_PP, ESP_PSOE = 100 * T.PP / T.candidaturas, 100 * T.PSOE / T.candidaturas
ESP_D23 = 100 * (R.T23.PP_NAV - R.T23.PSOE) / R.T23.candidaturas   # mismo criterio que 2026: sin CERA, PP+UPN en Navarra
assert round(ESP_D23, 1) == 1.6
GAN_ESP = {k: int((g26 == k).sum()) for k in ('PP', 'PSOE')}
N_MUN = int((M.validos > 0).sum())
acierta_hoy = int((g26 == GANA).sum())
TIPO = lambda f: 'acierta' if f['acierta'] else ('empata' if f['g'] == 'EMPATE' else 'falla')
COLT = {'acierta': 'var(--pp)', 'falla': 'var(--psoe)', 'empata': '#8a8486'}

# ---------------------------------------------------------------- gráficos
orden = sorted(S, key=lambda f: f['d26'])
g_bar = figura('Ventaja del PP sobre el PSOE el 29N en los 24 pueblos que siempre acertaban',
               'En puntos sobre los votos a candidaturas. En azul, los que votan al PP, el ganador en España; en rojo, los que votan al PSOE; en gris, el empate',
               barras([(f['municipio'], abs(f['d26']), COLT[TIPO(f)], (f'{p(f["d26"])} ({n(f["v26"])} votos)' if f['g'] != 'EMPATE' else f'empate ({n(M.loc[f["c"]].PP)} a {n(M.loc[f["c"]].VOX)})')) for f in orden],
                      max(abs(f['d26']) for f in S) * 1.45, 'Ventaja del PP en los 24 municipios', W=430, ml=150, alto=24),
               'Fuente: Ministerio del Interior, escrutinio provisional. Barras en valor absoluto; un número negativo es ventaja del PSOE.',
               leyenda=[('Acierta (gana el PP)', COLT['acierta']), ('Falla (gana el PSOE)', COLT['falla']), ('Empate', COLT['empata'])],
               tabla=(['Municipio', 'Provincia', 'Electores', 'PP 29N (%)', 'PSOE 29N (%)', 'Vox 29N (%)', 'Ventaja PP 2023 (puntos)', 'Ventaja PP 29N (puntos)', 'Más votado 29N'],
                      [[f['municipio'], f['provincia'], n(f['censo']), p(f['pp']), p(f['psoe']), p(f['vox']), p(f['d23']), p(f['d26']), 'empate' if f['g'] == 'EMPATE' else nom(f['g'])] for f in orden]))
pts = [(f['d23'], f['d26'], COLT[TIPO(f)], f['c'], f['censo'], f['municipio']) for f in S]
POP = {f['c']: f'<b>{f["municipio"]}</b> ({f["provincia"]})<br>Ventaja del PP: {p(f["d23"])} puntos en 2023 y {p(f["d26"])} el 29N ({n(f["v26"])} votos)' for f in S}
g_disp = figura('De 2023 al 29N: quién se acercó y quién se alejó', 'Ventaja del PP sobre el PSOE en 2023 (horizontal) y el 29N (vertical), en puntos. Por debajo de la línea, el PSOE recorta; por debajo del cero, gana',
                dispersion(pts, 'Ventaja del PP en 2023 y el 29N', '2023 (puntos)', '29N (puntos)', pop='pa',
                           x0=-12, x1=24, y0=-12, y1=22, diagonal=True, cero_y=True, radio=12, W=430, H=430,
                           rotulos=[f['c'] for f in S if f['municipio'] in ('Jaca', 'Plasencia', 'Ayerbe', 'Robres', 'Gines')]),
                'Fuente: Ministerio del Interior. El tamaño del punto, según los electores. Cálculo propio.',
                leyenda=[('Acierta', COLT['acierta']), ('Falla', COLT['falla']), ('Empate', COLT['empata'])])
D = {'M29': {'ac': {'modo': 'lista', 'cods': [f['c'] for f in F], 'etiqueta': 'Los 28 pueblos que acertaban: más votado el 29N'}}, 'POP': {'pa': POP}}
g_mapa = figura('Dónde están los pueblos que acertaban', 'Los 24 que acertaron siempre y los 4 que solo fallaron por un empate, coloreados por el partido más votado el 29N. Pasa el dedo o el ratón por cada uno',
                mapa29n.caja('ac'), 'Fuente: Ministerio del Interior. Cálculo propio.')

# ---------------------------------------------------------------- texto
falla_txt = ord_([f'{f["municipio"]} ({f["provincia"]}), donde el PSOE gana por {n(-f["v26"])} {"voto" if -f["v26"] == 1 else "votos"}' for f in sorted(FALLA, key=lambda f: f['v26'])])
emp_txt = ord_([f'{f["municipio"]} ({f["provincia"]}), donde el PP y {nom(f["s"])} empatan a {n(M.loc[f["c"]].PP)} votos' for f in EMPATA])
cuerpo = f'''
<p data-tipo="dato">De los 24 municipios que habían votado como primera fuerza al partido ganador en las 16 elecciones generales desde 1977, {len(SI)} volvieron a hacerlo el 29N: el PP fue el más votado allí, como en el conjunto de España. Los otros {len(NO)} rompieron la racha. {f"En {len(FALLA)} ganó el PSOE: {falla_txt}." if FALLA else ""} {f"Y en {emp_txt}, así que tampoco acierta: un empate no cuenta." if EMPATA else ""}</p>
<p data-tipo="dato">El que siguió acertando por menos fue Jaca (Huesca): el PP sacó {n(M.loc[JACA["c"]].PP)} votos y el PSOE, {n(M.loc[JACA["c"]].PSOE)}. {"Un voto" if JACA["mg"] == 1 else f"{n(JACA['mg'])} votos"} de diferencia en un municipio de {n(JACA["censo"])} electores. Plasencia (Cáceres), el mayor de los 24, siguió acertando por {n(PLAS["mg"])} votos, cuando en 2023 el PP le sacó 641 al PSOE.</p>
<div class="resumen"><b>En corto</b><ul>
<li>{len(SI)} de los 24 pueblos que siempre acertaban vuelven a votar al ganador; {len(NO)} fallan por primera vez.</li>
<li>Jaca sigue en la lista por {"un voto" if JACA["mg"] == 1 else f"{n(JACA['mg'])} votos"}; Plasencia, por {n(PLAS["mg"])}.</li>
<li>Los que fallan están en La Rioja y en Aragón, donde el PSOE gana por unas pocas decenas de votos.</li>
<li>De los cuatro que solo habían fallado por un empate, {len(EMP_SI)} aciertan.</li>
</ul></div>
{g_bar}
<h2>Racha de 17 por un voto</h2>
<p data-tipo="dato">El 26 de noviembre contamos en {L("pueblos-que-siempre-aciertan-29n", "esta pieza")} que en seis de los 24 pueblos la racha dependía de muy pocos votos: el PP había ganado en 2023 por menos de tres puntos. El resultado de esos seis se partió en dos. Ayerbe, donde el PP había ganado por 2 votos, se fue al PSOE por {n(-AYER["v26"])} el 29N, y Biescas, por {n(-next(f for f in S if f["municipio"] == "Biescas")["v26"])}. Los Navalmorales, Villaquilambre, Plasencia y Jaca siguieron con el PP.</p>
<p data-tipo="contexto">Que Jaca siga acertando depende ahora del escrutinio general, que las juntas electorales hacen a partir del miércoles y que incluye el voto de los residentes en el extranjero censados en el municipio, el viernes 4 de diciembre. Un voto más para el PSOE lo dejaría en empate, y un empate no cuenta como acierto.</p>
<p data-tipo="dato">En Plasencia, la ventaja del PP pasó de {p(PLAS["d23"])} puntos en 2023 a {p(PLAS["d26"])} el 29N. Para el viernes 27, último día de campaña, Pedro Sánchez tenía previsto un acto en la ciudad, según <a href="https://www.laportadadeextremadura.com/extremadura/pedro-sanchez-participara-este-viernes-en-un-acto-en-plasencia_9984_102.html">La Portada de Extremadura</a>. Con estos datos no se puede saber qué peso tuvo la campaña en el resultado: lo que dicen es que el PSOE se quedó a {n(PLAS["mg"])} votos.</p>
{g_disp}
<h2>Los que fallan, en el valle del Ebro</h2>
<p data-tipo="dato">Los {len(FALLA)} que fallan están en La Rioja (Ezcaray y Murillo de Río Leza) y en Aragón (Ayerbe, Biescas y Jarque de Moncayo): todos pequeños, de 333 a 1.606 electores. {f"La Cañada de Verich (Teruel), con {n(next(f for f in S if f['municipio'] == 'La Cañada de Verich')['censo'])} electores, empata entre el PP y Vox." if EMPATA else ""} En España, el PP sacó el {p(ESP_PP)} % de los votos a candidaturas y el PSOE el {p(ESP_PSOE)} %, sin el voto exterior: una ventaja de {p(ESP_PP - ESP_PSOE)} puntos, frente a los {p(ESP_D23)} de 2023.</p>
<p data-tipo="patron">Con una ventaja nacional de ese tamaño, lo raro sería que todos siguieran acertando. Un municipio que vota casi como la media de España acierta siempre que el ganador saque una ventaja clara; cuando los dos primeros van casi empatados, como en 2023, el más parecido a la media puede caer de cualquier lado por unos pocos votos.</p>
<h2>Los cuatro del empate</h2>
<p data-tipo="dato">Otros cuatro municipios habían votado al ganador en todas las generales menos en una, en la que empataron los dos primeros. El 29N {"aciertan " + ord_([f["municipio"] for f in EMP_SI]) if EMP_SI else "no acierta ninguno"}{"; " + ord_([f'{f["municipio"]} vota al {nom(f["g"])}' for f in EMP if not f["acierta"]]) if len(EMP_SI) < 4 else ""}.</p>
<p data-tipo="dato">En toda España, el PP fue el más votado en {n(GAN_ESP["PP"])} de los {n(N_MUN)} municipios y el PSOE en {n(GAN_ESP["PSOE"])}. Quién ganó en cada uno, y qué municipios cambiaron de color, está en {L("cambios-ganador-municipios-elecciones-generales-29n", "la pieza de los cambios de ganador")}.</p>
{f'<p data-tipo="contexto">A la hora de este cálculo quedaba alguna mesa por escrutar en {ord_(SIN_TERMINAR)}; con la ventaja que tiene el ganador allí, no cambia el resultado.</p>' if SIN_TERMINAR else ''}
'''
preguntas = [
    ('¿Siguieron acertando los pueblos que siempre aciertan el 29N?', f'{len(SI)} de los 24 sí: votaron al PP, el ganador en España. Fallaron {ord_([f["municipio"] for f in NO])}.'),
    ('¿Por cuántos votos acertó Jaca?', f'Por {"uno" if JACA["mg"] == 1 else n(JACA["mg"])}: el PP sacó {n(M.loc[JACA["c"]].PP)} votos y el PSOE, {n(M.loc[JACA["c"]].PSOE)}, en el escrutinio provisional.'),
    ('¿Qué pasó en Plasencia?', f'El PP fue el más votado por {n(PLAS["mg"])} votos ({p(PLAS["d26"])} puntos), frente a 641 en 2023.'),
]
enlaces = (f'{L("pueblos-que-siempre-aciertan-29n", "Los pueblos que siempre aciertan, antes del 29N")} · '
           f'<a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026</a> · {L("ganar-por-un-voto-29n", "Los pueblos que se ganaron por un voto")}')
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados de las generales de 1977 a 2023. Acierto: el partido más votado del municipio es el más votado en España; '
        'un empate no es acierto. Porcentajes sobre los votos a candidaturas. Script: actualidad/src/resumenes/pueblos_aciertan_resultado_29n.py.')
titulo = f'{len(SI)} de los 24 pueblos que siempre acertaban vuelven a votar al ganador; Jaca, por {"un voto" if JACA["mg"] == 1 else n(JACA['mg']) + ' votos'}'
dek = f'Ayerbe, Biescas, Ezcaray, Murillo de Río Leza y Jarque de Moncayo se van al PSOE y La Cañada de Verich empata. Plasencia, el mayor, acierta por {n(PLAS["mg"])} votos.'
DATOS = {**D}
datos_js = '<script>const D=' + json.dumps(DATOS, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS + '</script>\n'
pieza(SLUG, 'Los pueblos que acertaban, el 29N', titulo, dek, '30 de noviembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek); print([f['municipio'] for f in NO], SIN_TERMINAR, len(EMP_SI))
