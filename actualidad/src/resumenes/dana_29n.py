"""Los 74 municipios valencianos de la DANA en las generales del 29N, las primeras desde la riada del 29-10-2024.

Reportaje del 30-11-2026; sigue a dana-pueblos-primeras-generales-29n (29-10-2026), con el mismo criterio: los 74
municipios de la provincia de Valencia del anexo del Real Decreto-ley 6/2024 (BOE), sin la ciudad de Valencia, que va
aparte; porcentajes sobre votos a candidaturas, como en aquella pieza. Comparación: el resto de la provincia (sin la
capital) y la capital. 29N: resultados_29n.py (escrutinio provisional, sin voto exterior). 2023: resultados por mesa.
Familias: el Frente Amplio frente a Sumar de 2023 (Compromís fue dentro de Sumar en 2023 y con el Frente Amplio en 2026).
Uso, desde la raíz: python3 actualidad/src/resumenes/dana_29n.py
"""
import json

import numpy as np
import pandas as pd

import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, RAIZ, barras, figura, n, pieza
from graficos29n import dispersion

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = lambda v: ('+' if v > 0 else '') + n(v, 1)
SLUG = 'dana-pueblos-voto-elecciones-generales-29n'
M, M23, MU = R.M26, R.M23, R.MUNI
nom, col = R.nom, R.col
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')
DANA = json.load(open(RAIZ / 'actualidad/src/resumenes/datos/dana_municipios_rdl_6_2024.json'))
assert len(DANA) == 74 and all(c[:2] == '46' for c in DANA)
CAP = '46250'
PAR = [('PP', 'PP'), ('PSOE', 'PSOE'), ('VOX', 'VOX'), ('FA', 'SUMAR')]
idx = M.index
GR = {'dana': idx.isin(DANA), 'resto': (idx.str[:2] == '46') & ~idx.isin(DANA) & (idx != CAP), 'cap': idx == CAP}
NOMG = {'dana': 'Los 74 de la DANA', 'resto': 'Resto de la provincia', 'cap': 'Ciudad de Valencia'}


def tot(mask):
    t = M[mask].sum(); t23 = M23.reindex(idx[mask]).sum(); c, c23 = t.candidaturas, t23.candidaturas
    o = {'censo': t.censo, 'part': 100 * t.votantes / t.censo, 'part23': 100 * t23.votantes / t23.censo}
    for k, k23 in PAR:
        o[k] = 100 * t[k] / c; o[k + '23'] = 100 * t23[k23] / c23
    o['SALF'] = 100 * t.get('SALF', 0) / c
    return o


T = {g: tot(m) for g, m in GR.items()}
d = lambda g, k: T[g][k] - T[g][k + '23']
# municipio a municipio
X = pd.DataFrame(index=idx[GR['dana'] | GR['resto']])
X['dana'] = X.index.isin(DANA)
X['n'] = MU.municipio.reindex(X.index); X['censo'] = M.censo.reindex(X.index)
for k, k23 in PAR:
    X[k] = 100 * M[k].reindex(X.index) / M.candidaturas.reindex(X.index)
    X['d' + k] = X[k] - 100 * M23[k23].reindex(X.index) / M23.candidaturas.reindex(X.index)
X['part'] = 100 * M.votantes.reindex(X.index) / M.censo.reindex(X.index)
X['dpart'] = X.part - 100 * M23.votantes.reindex(X.index) / M23.censo.reindex(X.index)
g26, g23, _, _ = R.ganadores(M, M23)
X['g26'] = g26.reindex(X.index); X['g23'] = g23.reindex(X.index)
XD = X[X.dana]
G26 = XD.g26.value_counts(); G23 = XD.g23.value_counts()
CAMB = XD[(XD.g26 != XD.g23) & (XD.g26 != 'EMPATE') & (XD.g23 != 'EMPATE')]
med = lambda g, k: float(X[X.dana == g][k].median())
BIG = XD.sort_values('censo', ascending=False).head(12)
VOXMAX = XD.sort_values('VOX', ascending=False).head(5)
DVOX = XD.sort_values('dVOX', ascending=False).head(5)
# los que sufrieron más muertes (según el balance oficial, no tenemos la cifra por municipio): no se usa


def wcorr(a, b, w):
    a, b, w = np.asarray(a), np.asarray(b), np.asarray(w)
    ma, mb = np.average(a, weights=w), np.average(b, weights=w)
    return np.average((a - ma) * (b - mb), weights=w) / np.sqrt(np.average((a - ma) ** 2, weights=w) * np.average((b - mb) ** 2, weights=w))


# ---------------------------------------------------------------- gráficos
filas = []
for k, _ in PAR:
    for g in ('dana', 'resto', 'cap'):
        filas.append((f'{nom(k)} · {NOMG[g]}', d(g, k), col(k) if g == 'dana' else f'color-mix(in srgb,{col(k)} 45%,var(--bg))', sg(d(g, k))))
g_cambio = figura('Cuánto cambió cada partido: la DANA, el resto de la provincia y la capital',
                  'Diferencia entre el 29N y 2023, en puntos sobre los votos a candidaturas. Color fuerte, los 74 municipios de la DANA',
                  barras([(a, abs(v), c, t) for a, v, c, t in filas], max(abs(f[1]) for f in filas) * 1.3, 'Cambio del voto por zonas', W=430, ml=200, alto=22),
                  'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados por mesa de 2023. Barras en valor absoluto. Cálculo propio.',
                  tabla=(['Zona', 'Electores', 'PP 29N', 'PSOE 29N', 'Vox 29N', 'FA 29N', 'PP 2023', 'PSOE 2023', 'Vox 2023', 'Sumar 2023', 'Participación 29N', 'Participación 2023'],
                         [[NOMG[g], n(T[g]['censo']), p(T[g]['PP']), p(T[g]['PSOE']), p(T[g]['VOX']), p(T[g]['FA']), p(T[g]['PP23']), p(T[g]['PSOE23']),
                           p(T[g]['VOX23']), p(T[g]['FA23']), p(T[g]['part']), p(T[g]['part23'])] for g in ('dana', 'resto', 'cap')]))
pts = [(f['dPSOE'], f['dVOX'], 'var(--acc)' if f['dana'] else 'var(--otros)', c, f['censo'], f['n']) for c, f in X.iterrows()]
POP = {c: f'<b>{f["n"]}</b>{" · DANA" if f["dana"] else ""}<br>PSOE {sg(f["dPSOE"])} · Vox {sg(f["dVOX"])} · PP {sg(f["dPP"])} puntos<br>Participación {sg(f["dpart"])}' for c, f in X.iterrows()}
xr = (min(X.dPSOE) - 1, max(X.dPSOE) + 1); yr = (min(X.dVOX) - 1, max(X.dVOX) + 1)
g_disp = figura('Los pueblos de la DANA, entre los demás', 'Cada punto, un municipio de la provincia de Valencia: cambio del PSOE (horizontal) y de Vox (vertical) entre 2023 y el 29N, en puntos. En color, los 74 de la DANA',
                dispersion(pts, 'Cambio del PSOE y de Vox por municipio', 'PSOE (puntos)', 'Vox (puntos)', pop='dn', x0=xr[0], x1=xr[1], y0=yr[0], y1=yr[1], radio=10, W=430, H=430,
                           rotulos=[c for c in BIG.index[:4]]),
                'Fuente: Ministerio del Interior. Tamaño según electores. Cálculo propio.', leyenda=[('Municipios de la DANA', 'var(--acc)'), ('Resto de la provincia', 'var(--otros)')])
D = {'M29': {'dg': {'modo': 'ganador', 'solo': ['46'], 'marca': DANA, 'etiqueta': 'Partido más votado el 29N en la provincia de Valencia'},
             'dv': {'modo': 'dif:VOX', 'solo': ['46'], 'marca': DANA, 'tramos': [2, 4, 6, 8, 10], 'etiqueta': 'Cambio del voto a Vox en la provincia de Valencia'},
             'dp': {'modo': 'dif:PSOE', 'solo': ['46'], 'marca': DANA, 'tramos': [2, 4, 6, 8, 10], 'etiqueta': 'Cambio del voto al PSOE en la provincia de Valencia'}},
     'POP': {'dn': POP}}
g_mg = figura('Quién ganó en cada municipio', 'Partido más votado el 29N en la provincia de Valencia. Con borde oscuro, los 74 de la DANA; pasa el dedo o el ratón por cada uno',
              mapa29n.caja('dg'), 'Fuente: Ministerio del Interior. En gris oscuro, empates.')
g_mv = figura('Vox, municipio a municipio', 'Cambio del voto a Vox entre 2023 y el 29N, en puntos. Con borde oscuro, los 74 de la DANA', mapa29n.caja('dv'), 'Fuente: Ministerio del Interior. Cálculo propio.')
g_mp = figura('Y el PSOE', 'Cambio del voto al PSOE entre 2023 y el 29N, en puntos; en gris, donde baja', mapa29n.caja('dp'), 'Fuente: Ministerio del Interior. Cálculo propio.')
g_big = figura('Los mayores municipios de la DANA', 'Voto el 29N y cambio desde 2023, en puntos, en los doce con más electores',
               barras([(f['n'], f['VOX'], col('VOX'), f'Vox {p(f["VOX"])} ({sg(f["dVOX"])})') for _, f in BIG.iterrows()], max(BIG.VOX) * 1.7, 'Vox en los mayores municipios de la DANA', W=430, ml=130),
               'Fuente: Ministerio del Interior. Cálculo propio.',
               tabla=(['Municipio', 'Electores', 'PP', 'PSOE', 'Vox', 'FA', 'Cambio PP', 'Cambio PSOE', 'Cambio Vox', 'Más votado'],
                      [[f['n'], n(f['censo']), p(f['PP']), p(f['PSOE']), p(f['VOX']), p(f['FA']), sg(f['dPP']), sg(f['dPSOE']), sg(f['dVOX']), nom(f['g26']) if f['g26'] != 'EMPATE' else 'empate']
                       for _, f in XD.sort_values('censo', ascending=False).iterrows()]))

# ---------------------------------------------------------------- texto
dd = lambda k: d('dana', k) - d('resto', k)
camb_txt = ord_([f'{f["n"]} ({nom(f["g23"])} → {nom(f["g26"])})' for _, f in CAMB.sort_values('censo', ascending=False).head(6).iterrows()])
G26d, G23d = G26.to_dict(), G23.to_dict()
N_SUBE_VOX, N_BAJA_PSOE = int((XD.dVOX > 0).sum()), int((XD.dPSOE < 0).sum())
SOT_CHERA_2023 = int(M23.loc["46234", "PP"])
cuerpo = f'''
<p data-tipo="dato">Los 74 municipios valencianos que la DANA del 29 de octubre de 2024 dejó en el anexo del <a href="https://www.boe.es/buscar/act.php?id=BOE-A-2024-22928">Real Decreto-ley 6/2024</a> votaron el 29N por primera vez en unas generales desde la riada. El PP fue el partido más votado en su conjunto, con el {p(T["dana"]["PP"])} % de los votos a candidaturas, por delante del PSOE ({p(T["dana"]["PSOE"])} %), Vox ({p(T["dana"]["VOX"])} %) y el Frente Amplio, con Compromís dentro ({p(T["dana"]["FA"])} %). En 2023, el PSOE iba primero, con el {p(T["dana"]["PSOE23"])} %, y el PP sacaba el {p(T["dana"]["PP23"])} %.</p>
<p data-tipo="dato">Pero el cambio se parece mucho al del resto de la provincia. En los 74 pueblos, el PSOE baja {p(-d("dana", "PSOE"))} puntos; en el resto de la provincia de Valencia, sin la capital, {p(-d("resto", "PSOE"))}. Vox sube {p(d("dana", "VOX"))} en la zona de la DANA y {p(d("resto", "VOX"))} fuera de ella. El PP {"baja" if d("dana", "PP") < 0 else "sube"} {p(abs(d("dana", "PP")))} puntos en la zona de la DANA y {"baja" if d("resto", "PP") < 0 else "sube"} {p(abs(d("resto", "PP")))} en el resto.</p>
<div class="resumen"><b>En corto</b><ul>
<li>El PP gana en el conjunto de los 74 pueblos de la DANA ({p(T["dana"]["PP"])} %); en 2023 ganaba el PSOE.</li>
<li>El PSOE pierde {p(-d("dana", "PSOE"))} puntos allí, {p(abs(dd("PSOE")))} {"más" if dd("PSOE") < 0 else "menos"} que en el resto de la provincia.</li>
<li>Vox llega al {p(T["dana"]["VOX"])} %, {p(T["dana"]["VOX"] - T["resto"]["VOX"])} puntos más que en el resto de la provincia; en 2023 la distancia era de {p(T["dana"]["VOX23"] - T["resto"]["VOX23"])}.</li>
<li>La participación sube {p(d("dana", "part"))} puntos, hasta el {p(T["dana"]["part"])} %; en el resto de la provincia, {p(d("resto", "part"))}.</li>
</ul></div>
{g_cambio}
<h2>Lo que se esperaba medir</h2>
<p data-tipo="contexto">Hace un mes, en el segundo aniversario, contamos {L("dana-pueblos-primeras-generales-29n", "cómo llegaban estos pueblos al 29N")}: partidos por la mitad entre el PSOE y el PP en 2023, y sin ninguna elección después de la riada con la que comparar. Las generales del domingo son la primera.</p>
<p data-tipo="contexto">La ciencia política tiene dos ideas sobre cómo votan los afectados por una catástrofe. Una es que los votantes premian la ayuda: en Estados Unidos, los politólogos Andrew Healy y Neil Malhotra encontraron que los votantes «reward the incumbent presidential party for delivering disaster relief spending» («premian al partido del presidente por repartir ayudas tras un desastre»), «but not for investing in disaster preparedness spending» («pero no por invertir en prevención») (<a href="https://ideas.repec.org/a/cup/apsrev/v103y2009i03p387-406_99.html">American Political Science Review, 2009</a>).</p>
<blockquote class="cita"><p>«We estimate that the flood response increased vote shares for the incumbent party by 7 percentage points in affected areas in the 2002 election.»</p><footer>Michael Bechtel y Jens Hainmueller, sobre la riada del Elba en Alemania, en <a href="https://ideas.repec.org/a/wly/amposc/v55y2011i4p852-868.html">American Journal of Political Science</a> (2011). «La respuesta a la inundación aumentó el voto al partido del Gobierno en 7 puntos en las zonas afectadas».</footer></blockquote>
<p data-tipo="contexto">Los mismos autores midieron cuánto dura el premio: «Twenty-five percent of this short-term reward carried over to the 2005 election» («una cuarta parte de esa recompensa a corto plazo se mantuvo en las elecciones de 2005»), «before the gains vanished in the 2009 election» («antes de desaparecer en las de 2009»). En Valencia el caso es más enrevesado: la gestión de la emergencia fue de la Generalitat, del PP, y buena parte de las ayudas, del Gobierno central, del PSOE, y cada uno culpó al otro.</p>
<p data-tipo="patron">Con los datos del 29N, ninguno de los dos grandes partidos sale en los pueblos de la DANA muy distinto de como sale en el resto de la provincia: las diferencias en el cambio son de {p(abs(dd("PP")))} puntos para el PP, {p(abs(dd("PSOE")))} para el PSOE y {p(abs(dd("VOX")))} para Vox. Es una comparación entre zonas, no una medida del efecto de la riada: los pueblos de la DANA son, sobre todo, el área metropolitana del sur de la capital, y el resto de la provincia, más rural.</p>
{g_disp}
<h2>Municipio a municipio</h2>
<p data-tipo="dato">El PP fue el más votado el 29N en {G26.get("PP", 0)} de los 74 municipios de la DANA y el PSOE en {G26.get("PSOE", 0)}{"".join(f", {nom(k)} en {v}" for k, v in G26.items() if k not in ("PP", "PSOE", "EMPATE"))}{f", y en {G26['EMPATE']} hubo empate" if "EMPATE" in G26 else ""}. En 2023 eran {G23.get("PSOE", 0)} del PSOE y {G23.get("PP", 0)} del PP{", más Sot de Chera, donde los dos empataron a 108 votos" if G23.get("EMPATE") == 1 else ""}. Cambian de ganador {len(CAMB)}; los mayores, {camb_txt}.</p>
{g_mg}
<p data-tipo="dato">Vox sube en {int((XD.dVOX > 0).sum())} de los 74. Donde más votos saca es {ord_([f'{f["n"]} ({p(f["VOX"])} %)' for _, f in VOXMAX.head(3).iterrows()])}, y donde más crece, {ord_([f'{f["n"]} ({sg(f["dVOX"])} puntos)' for _, f in DVOX.head(3).iterrows()])}.</p>
{g_mv}
<p data-tipo="dato">El PSOE baja en {int((XD.dPSOE < 0).sum())} de los 74. En la mediana de los municipios de la DANA pierde {p(-med(True, "dPSOE"))} puntos, y en la del resto de la provincia, {p(-med(False, "dPSOE"))}.</p>
{g_mp}
{g_big}
<h2>Más gente a votar</h2>
<p data-tipo="dato">La participación en los 74 municipios fue del {p(T["dana"]["part"])} %, {p(d("dana", "part"))} puntos más que en 2023. En el resto de la provincia subió {p(d("resto", "part"))} puntos y en la capital, {p(d("cap", "part"))}. En toda España, sin el voto exterior, subió {p(100 * R.T26.votantes / R.T26.censo - 100 * R.T23.votantes / R.T23.censo)}, como contamos en {L("participacion-final-elecciones-generales-29n", "la pieza de la participación")}.</p>
<p data-tipo="contexto">Los resultados de cada municipio, con todos sus votos, están en la <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">página de resultados</a>, y la provincia entera, en la de <a href="{BASE}elecciones/comunidad-valenciana/valencia/">Valencia</a>.</p>
'''
preguntas = [
    ('¿Quién ganó en los pueblos de la DANA el 29N?', f'El PP, con el {p(T["dana"]["PP"])} % de los votos a candidaturas en el conjunto de los 74 municipios, por delante del PSOE ({p(T["dana"]["PSOE"])} %) y Vox ({p(T["dana"]["VOX"])} %).'),
    ('¿Votaron distinto los pueblos de la DANA del resto de Valencia?', f'Poco. El PSOE bajó {p(-d("dana", "PSOE"))} puntos allí y {p(-d("resto", "PSOE"))} en el resto de la provincia; Vox subió {p(d("dana", "VOX"))} y {p(d("resto", "VOX"))}.'),
    ('¿Cuántos municipios afectados por la DANA votaron?', '74 de la provincia de Valencia, los del anexo del Real Decreto-ley 6/2024, sin contar la ciudad de Valencia.'),
]
enlaces = (f'{L("dana-pueblos-primeras-generales-29n", "Dos años de la DANA: cómo llegaban sus pueblos al 29N")} · '
           f'<a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026</a>')
foot = ('Datos: BOE (Real Decreto-ley 6/2024, anexo) y Ministerio del Interior (escrutinio provisional del 29N, sin voto exterior, y resultados por mesa de 2023). '
        'Porcentajes sobre los votos a candidaturas. Script: actualidad/src/resumenes/dana_29n.py.')
titulo = (f'Los pueblos de la DANA dan la victoria al PP y suben a Vox al {p(T["dana"]["VOX"])} %, '
          f'pero cambian casi igual que el resto de Valencia')
dek = (f'En las primeras generales desde la riada, el PSOE pierde {p(-d("dana", "PSOE"))} puntos en los 74 municipios afectados y {p(-d("resto", "PSOE"))} en el resto de la provincia. '
       f'La participación sube {p(d("dana", "part"))} puntos.')
datos_js = '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS + '</script>\n'
pieza(SLUG, 'La DANA, el 29N', titulo, dek, '30 de noviembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek)
print({g: {k: round(v, 1) for k, v in t.items()} for g, t in T.items()})
print('corr', round(wcorr(X.dana.astype(float), X.dVOX, X.censo), 3), G26.to_dict(), G23.to_dict(), len(CAMB))
