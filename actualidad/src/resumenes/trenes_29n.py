"""Los municipios de los dos accidentes ferroviarios de 2026 en las generales del 29N: Urda y Los Yébenes (Toledo), donde
chocaron dos trenes el 28-10-2026, y Adamuz (Córdoba), donde descarrilaron dos el 18-1-2026; sus provincias, y Valladolid,
por la que se presentaba el ministro de Transportes, Óscar Puente.

Reportaje del 30-11-2026 (Nacho, 29-11: «los pueblos de los accidentes de tren»; «Por ahora, no» a otros accidentes).
Porcentajes sobre votos a candidaturas. 29N: resultados_29n.py (escrutinio provisional, sin voto exterior). 2023: por mesa.
Uso, desde la raíz: python3 actualidad/src/resumenes/trenes_29n.py
"""
import json

import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, barras, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = lambda v: ('+' if v > 0 else '') + n(v, 1)
SLUG = 'urda-adamuz-trenes-voto-elecciones-generales-29n'
M, M23, MU = R.M26, R.M23, R.MUNI
nom, col = R.nom, R.col
PAR = [('PP', 'PP'), ('PSOE', 'PSOE'), ('VOX', 'VOX'), ('FA', 'SUMAR')]
URDA, YEB, ADA = '45177', '45200', '14001'
RTVC = 'https://rtvc.es/ultima-hora-accidente-trenes-ave-yryo-sevilla-madrid-toledo-directo-heridos-30-octubre-2026/'
MALDITA = 'https://maldita.es/desinfo/20261028/preguntas-respuestas-accidente-tren-urda/'
EP_ADA = 'https://www.bolsamania.com/noticias_print/empresas/economia--ascienden-a-41-los-fallecidos-por-el-accidente-ferroviario-en-adamuz-cordoba--21521159.html'
DEMOCRATA = 'https://www.democrata.es/politica/pp-exige-dimision-oscar-puente-accidente-tren-urda/'
ESPANOL = None   # la cita de SocioMétrica está en encuestas-antes-despues-urda-29n


def fila(v, v23):
    o = {'censo': v.censo, 'part': 100 * v.votantes / v.censo_part, 'part23': 100 * v23.votantes / v23.censo}
    for k, k23 in PAR:
        k23 = 'PP_NAV' if k23 == 'PP' and 'PP_NAV' in v23 else k23   # PP+UPN en Navarra, comparable con UPN-PP
        o[k] = 100 * v[k] / v.candidaturas; o[k + '23'] = 100 * v23[k23] / v23.candidaturas
    return o


def censo_part(df):
    df = df.copy(); df['censo_part'] = df['censo_esc'] if 'censo_esc' in df else df['censo']
    return df


M2 = censo_part(M)
PR26 = M2.groupby(M2.index.str[:2]).sum(numeric_only=True)
T26 = M2.sum(numeric_only=True)
Z = {'Urda': fila(M2.loc[URDA], M23.loc[URDA]), 'Los Yébenes': fila(M2.loc[YEB], M23.loc[YEB]), 'Adamuz': fila(M2.loc[ADA], M23.loc[ADA]),
     'Provincia de Toledo': fila(PR26.loc['45'], R.PR23.loc['45']), 'Provincia de Córdoba': fila(PR26.loc['14'], R.PR23.loc['14']),
     'Provincia de Valladolid': fila(PR26.loc['47'], R.PR23.loc['47']), 'Toda España': fila(T26, R.T23)}
d = lambda z, k: Z[z][k] - Z[z][k + '23']
ESC_OK = {c: bool(R.ESC_OK[c]) for c in (URDA, YEB, ADA)}
# Valladolid: escaños
VA = R.W['ambitos']['PR']['47']; VA23 = R.W['ant23']['ambitos']['PR']['47']
esc = lambda o: {R.familia(s): e for s, _, e in o['c'] if e}
E_VA, E_VA23 = esc(VA), esc(VA23)
# provincias donde el PSOE sube
DPSOE_PR = {c: 100 * PR26.loc[c].PSOE / PR26.loc[c].candidaturas - 100 * R.PR23.loc[c].PSOE / R.PR23.loc[c].candidaturas for c in PR26.index}
SUBE_PSOE = sorted([c for c, v in DPSOE_PR.items() if v > 0], key=lambda c: -DPSOE_PR[c])
RANK_VA = sorted(DPSOE_PR, key=lambda c: -DPSOE_PR[c]).index('47') + 1

# ---------------------------------------------------------------- gráficos
ZS = ['Urda', 'Los Yébenes', 'Provincia de Toledo', 'Adamuz', 'Provincia de Córdoba', 'Provincia de Valladolid', 'Toda España']


def g_par(k, t):
    return figura(t, f'Cambio del voto {"al " + nom(k) if k in ("PP", "PSOE") else "a " + nom(k)} entre 2023 y el 29N, en puntos sobre los votos a candidaturas',
                  barras([(z, abs(d(z, k)), col(k) if d(z, k) >= 0 else 'var(--otros)', sg(d(z, k))) for z in ZS], max(abs(d(z, k)) for z in ZS) * 1.35,
                         f'Cambio de {nom(k)}', W=430, ml=165, alto=24),
                  'Fuente: Ministerio del Interior. En gris, donde baja. Barras en valor absoluto. Cálculo propio.')


g_psoe = g_par('PSOE', 'El PSOE baja en los tres pueblos y sube en Valladolid')
g_vox = g_par('VOX', 'Vox, en los pueblos de los accidentes')
tabla = figura('Los resultados, uno a uno', 'Voto el 29N y en 2023, en % de los votos a candidaturas, y participación',
               '', 'Fuente: Ministerio del Interior. Cálculo propio.',
               tabla=(['', 'Electores', 'PP', 'PSOE', 'Vox', 'FA', 'PP 2023', 'PSOE 2023', 'Vox 2023', 'Sumar 2023', 'Participación', 'Participación 2023'],
                      [[z, n(Z[z]['censo']), p(Z[z]['PP']), p(Z[z]['PSOE']), p(Z[z]['VOX']), p(Z[z]['FA']), p(Z[z]['PP23']), p(Z[z]['PSOE23']), p(Z[z]['VOX23']),
                        p(Z[z]['FA23']), p(Z[z]['part']), p(Z[z]['part23'])] for z in ZS]))
D = {'M29': {'to': {'modo': 'dif:PSOE', 'solo': ['45'], 'marca': [URDA, YEB], 'tramos': [2, 4, 6, 8, 10], 'etiqueta': 'Cambio del PSOE en la provincia de Toledo'},
             'co': {'modo': 'dif:PSOE', 'solo': ['14'], 'marca': [ADA], 'tramos': [2, 4, 6, 8, 10], 'etiqueta': 'Cambio del PSOE en la provincia de Córdoba'}}}
g_to = figura('Toledo, municipio a municipio', 'Cambio del voto al PSOE entre 2023 y el 29N, en puntos (en gris, donde baja). Con borde oscuro, Urda y Los Yébenes',
              mapa29n.caja('to'), 'Fuente: Ministerio del Interior. Cálculo propio.')
g_co = figura('Córdoba, municipio a municipio', 'Cambio del voto al PSOE entre 2023 y el 29N, en puntos (en gris, donde baja). Con borde oscuro, Adamuz',
              mapa29n.caja('co'), 'Fuente: Ministerio del Interior. Cálculo propio.')

# ---------------------------------------------------------------- texto
U, Y, Ad, ES, VAz = Z['Urda'], Z['Los Yébenes'], Z['Adamuz'], Z['Toda España'], Z['Provincia de Valladolid']
cuerpo = f'''
<p data-tipo="dato">En Urda (Toledo), el municipio en el que chocaron dos trenes de alta velocidad el 28 de octubre, el PSOE sacó el 29N el {p(U["PSOE"])} % de los votos a candidaturas, {p(-d("Urda", "PSOE"))} puntos menos que en 2023. Vox subió {p(d("Urda", "VOX"))} puntos, hasta el {p(U["VOX"])} %, y el PP se quedó {"igual" if abs(d("Urda", "PP")) < 0.5 else ("arriba" if d("Urda", "PP") > 0 else "abajo")}, con el {p(U["PP"])} %. En el conjunto de España, el PSOE bajó {p(-d("Toda España", "PSOE"))} puntos y Vox subió {p(d("Toda España", "VOX"))}.</p>
<p data-tipo="dato">En Adamuz (Córdoba), donde descarrilaron dos trenes el 18 de enero, el PSOE bajó {p(-d("Adamuz", "PSOE"))} puntos, hasta el {p(Ad["PSOE"])} %, y el PP fue el más votado con el {p(Ad["PP"])} %. Y en la provincia de Valladolid, por la que se presentaba el ministro de Transportes, Óscar Puente, el PSOE {"subió" if d("Provincia de Valladolid", "PSOE") > 0 else "bajó"} {p(abs(d("Provincia de Valladolid", "PSOE")))} puntos: {f"es una de las {len(SUBE_PSOE)} provincias donde el PSOE mejora su porcentaje de 2023" if d("Provincia de Valladolid", "PSOE") > 0 else f"la {RANK_VA}.ª provincia que mejor le fue"}.</p>
<div class="resumen"><b>En corto</b><ul>
<li>Urda: el PSOE baja {p(-d("Urda", "PSOE"))} puntos y Vox sube {p(d("Urda", "VOX"))}.</li>
<li>Adamuz: el PSOE baja {p(-d("Adamuz", "PSOE"))} puntos y el PP gana con el {p(Ad["PP"])} %.</li>
<li>En España, el PSOE baja {p(-d("Toda España", "PSOE"))} puntos; en la provincia de Toledo, {p(-d("Provincia de Toledo", "PSOE"))}, y en la de Córdoba, {p(-d("Provincia de Córdoba", "PSOE"))}.</li>
<li>En Valladolid, la provincia de Óscar Puente, el PSOE {"sube" if d("Provincia de Valladolid", "PSOE") > 0 else "baja"} {p(abs(d("Provincia de Valladolid", "PSOE")))} puntos.</li>
</ul></div>
{g_psoe}
<h2>Dos accidentes en diez meses</h2>
<p data-tipo="contexto">El miércoles 28 de octubre, a las 8.53, un AVE que iba de Madrid a Sevilla chocó contra la cola de un tren de Iryo entre Los Yébenes y Urda. Murieron 69 personas, según el balance recogido por <a href="{RTVC}">RTVC</a>. Fue el segundo accidente ferroviario grave del año, después del de Adamuz, como recordó <a href="{MALDITA}">Maldita</a>. En Adamuz, el 18 de enero, descarrilaron un tren de Iryo y un Alvia de Renfe; el balance llegó al menos a 41 muertos, según <a href="{EP_ADA}">Europa Press</a>.</p>
<p data-tipo="contexto">Tras el choque de Urda, el PP pidió la dimisión de Puente, según <a href="{DEMOCRATA}">Demócrata</a>, y el ministro la descartó. Las cuatro encuestas publicadas en los días siguientes dieron una bajada al PSOE, como contamos en {L("encuestas-antes-despues-urda-29n", "la pieza de las encuestas antes y después de Urda")}.</p>
<p data-tipo="contexto">Hay que leer los datos con cuidado. Las víctimas no eran de estos pueblos, sino viajeros de toda España, y que un tren se estrelle en un término municipal no dice nada especial de cómo votan sus vecinos. Urda tiene {n(U["censo"])} electores; Adamuz, {n(Ad["censo"])}; y en pueblos de ese tamaño unas decenas de votos mueven varios puntos. Lo que sí se puede hacer es compararlos con sus provincias y con España.</p>
<h2>Urda y Los Yébenes</h2>
<p data-tipo="dato">En la provincia de Toledo, el PSOE bajó {p(-d("Provincia de Toledo", "PSOE"))} puntos y Vox subió {p(d("Provincia de Toledo", "VOX"))}. En Urda, el PSOE bajó {p(-d("Urda", "PSOE"))} y Vox subió {p(d("Urda", "VOX"))}: más que en su provincia en los dos casos. En Los Yébenes, el otro municipio junto a las vías, el PSOE bajó {p(-d("Los Yébenes", "PSOE"))} puntos, Vox {"subió" if d("Los Yébenes", "VOX") > 0 else "bajó"} {p(abs(d("Los Yébenes", "VOX")))} y el PP {"subió" if d("Los Yébenes", "PP") > 0 else "bajó"} {p(abs(d("Los Yébenes", "PP")))}.</p>
<p data-tipo="dato">La participación en Urda fue del {p(U["part"])} %, {sg(d("Urda", "part"))} puntos sobre 2023, y en Los Yébenes, del {p(Y["part"])} % ({sg(d("Los Yébenes", "part"))}).</p>
{g_to}
<h2>Adamuz</h2>
<p data-tipo="dato">En Adamuz, el PP sacó el {p(Ad["PP"])} %, {sg(d("Adamuz", "PP"))} puntos; el PSOE, el {p(Ad["PSOE"])} % ({sg(d("Adamuz", "PSOE"))}); y Vox, el {p(Ad["VOX"])} % ({sg(d("Adamuz", "VOX"))}). En la provincia de Córdoba, el PSOE bajó {p(-d("Provincia de Córdoba", "PSOE"))} puntos y Vox subió {p(d("Provincia de Córdoba", "VOX"))}. La participación en Adamuz fue del {p(Ad["part"])} % ({sg(d("Adamuz", "part"))} puntos).</p>
{g_co}
{g_vox}
<h2>La provincia del ministro</h2>
<p data-tipo="dato">En la provincia de Valladolid, el PSOE sacó el {p(VAz["PSOE"])} %, frente al {p(VAz["PSOE23"])} % de 2023, y el PP, el {p(VAz["PP"])} % ({sg(d("Provincia de Valladolid", "PP"))} puntos). Vox {"subió" if d("Provincia de Valladolid", "VOX") > 0 else "bajó"} {p(abs(d("Provincia de Valladolid", "VOX")))} puntos, menos que en el conjunto de España. De los cinco escaños de la provincia, el PSOE se queda con {E_VA.get("PSOE", 0)} (tenía {E_VA23.get("PSOE", 0)}), el PP con {E_VA.get("PP", 0)} ({E_VA23.get("PP", 0)}) y Vox con {E_VA.get("VOX", 0)} ({E_VA23.get("VOX", 0)}).</p>
<p data-tipo="patron">Con estos datos no se puede saber qué peso tuvieron los accidentes en el voto. Lo que dicen es que, en la provincia del ministro más señalado tras Urda, el PSOE aguantó mejor que en la mayoría: {f"fue la {RANK_VA}.ª de las 52 en la que mejor le fue" if RANK_VA > 1 else "fue donde mejor le fue de las 52"}.</p>
{tabla}
<p data-tipo="contexto">Los resultados de cada municipio están en la <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">página de resultados</a>. Cómo se movió el voto en toda España, municipio a municipio, en {L("vuelcos-municipios-elecciones-generales-29n", "la pieza de los vuelcos")}.</p>
'''
preguntas = [
    ('¿Cómo votó Urda el 29N?', f'El PP fue el más votado con el {p(U["PP"])} %, el PSOE sacó el {p(U["PSOE"])} % ({sg(d("Urda", "PSOE"))} puntos desde 2023) y Vox, el {p(U["VOX"])} % ({sg(d("Urda", "VOX"))}).'),
    ('¿Cómo votó Adamuz el 29N?', f'El PP sacó el {p(Ad["PP"])} %, el PSOE el {p(Ad["PSOE"])} % ({sg(d("Adamuz", "PSOE"))} puntos) y Vox el {p(Ad["VOX"])} %.'),
    ('¿Cómo le fue al PSOE en Valladolid, la provincia de Óscar Puente?', f'Sacó el {p(VAz["PSOE"])} %, {sg(d("Provincia de Valladolid", "PSOE"))} puntos desde 2023, cuando en España bajó {p(-d("Toda España", "PSOE"))}.'),
]
enlaces = (f'{L("encuestas-antes-despues-urda-29n", "Las encuestas antes y después de Urda")} · '
           f'<a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026</a>')
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N (sin voto exterior) y resultados por mesa de 2023. Porcentajes sobre los votos a candidaturas. '
        'Script: actualidad/src/resumenes/trenes_29n.py.')
titulo = (f'El PSOE baja {p(-d("Urda", "PSOE"))} puntos en Urda y {p(-d("Adamuz", "PSOE"))} en Adamuz, '
          f'y {"sube" if d("Provincia de Valladolid", "PSOE") > 0 else "baja"} en la Valladolid de Óscar Puente')
dek = (f'En los pueblos de los dos accidentes de tren del año, Vox sube {p(d("Urda", "VOX"))} y {p(d("Adamuz", "VOX"))} puntos. '
       f'En la provincia del ministro de Transportes, el PSOE {"mejora" if d("Provincia de Valladolid", "PSOE") > 0 else "empeora"} su resultado de 2023.')
datos_js = '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + '</script>\n'
pieza(SLUG, 'Urda y Adamuz, el 29N', titulo, dek, '30 de noviembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek); print(ESC_OK, RANK_VA, [(c, round(DPSOE_PR[c], 1)) for c in SUBE_PSOE], E_VA, E_VA23)
for z in ZS:
    print(z, {k: round(v, 1) for k, v in Z[z].items()})
