"""Los récords del 29N: el municipio donde cada partido sacó su mejor resultado, los pueblos donde un partido pasó del 80 % y
los municipios con empate o con un solo voto de diferencia.

Reportaje del 30-11-2026. Porcentajes sobre votos válidos (candidaturas y blancos). Como en los pueblos muy pequeños unos
pocos votos dan porcentajes extremos, cada récord se da para todos los municipios y para los de más de 1.000 y de 20.000
electores. Datos: resultados_29n.py (escrutinio provisional de Interior, sin voto exterior).
Uso, desde la raíz: python3 actualidad/src/resumenes/records_29n.py
"""
import collections
import json

import pandas as pd

import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, barras, esc, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
SLUG = 'records-municipios-elecciones-generales-29n'
M, M23, MU = R.M26, R.M23, R.MUNI
nom, col = R.nom, R.col
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')
M = M[M.validos > 0]
INFO = pd.DataFrame({'n': MU.municipio.reindex(M.index), 'prov': [R.prov(c) for c in M.index], 'censo': M.censo, 'votantes': M.votantes})
PARTIDOS = [k for k in ['PP', 'PSOE', 'VOX', 'FA', 'ERC', 'BILDU', 'JUNTS', 'PNV', 'BNG', 'AA', 'SALF', 'CC', 'PODEMOS'] if k in M]
PCT = pd.DataFrame({k: 100 * M[k] / M.validos for k in PARTIDOS})
ESP = {k: 100 * M[k].sum() / M.validos.sum() for k in PARTIDOS}
PCT23 = {k: 100 * M23[R.COMP23[k]] / M23.validos for k in PARTIDOS if k in R.COMP23 and R.COMP23[k] in M23}

REC = {}
for k in PARTIDOS:
    s = PCT[k]
    r = {}
    for etq, mask in (('todos', s.index == s.index), ('mil', M.censo >= 1000), ('veinte', M.censo >= 20000)):
        t = s[mask]
        if not len(t) or t.max() <= 0:
            continue
        top = t.max()
        r[etq] = (t.idxmax(), float(top), int((t == top).sum()))
    r['top5'] = s[M.censo >= 1000].sort_values(ascending=False).head(5)
    if k in PCT23:
        t3 = PCT23[k][M23.censo >= 1000]
        r['rec23'] = (t3.idxmax(), float(t3.max())) if len(t3) and t3.max() > 0 else None
    REC[k] = r

# ---------------------------------------------------------------- más del 80 % y unanimidad
g26, _, s26, mg = R.ganadores(M, M23)
WIN = M[[k for k in R.P26]].max(axis=1)
WPCT = 100 * WIN / M.validos
OCH = INFO[WPCT > 80].assign(g=g26[WPCT > 80], pct=WPCT[WPCT > 80]).sort_values('censo', ascending=False)
OCH_P = collections.Counter(OCH.g)
CIEN = OCH[OCH.pct >= 100]
# ---------------------------------------------------------------- empates y un voto
EMP = INFO[g26 == 'EMPATE'].copy()
def dos(c):
    v = M.loc[c, [k for k in R.P26]].astype(int).sort_values(ascending=False)
    return v.index[0], v.index[1], int(v.iloc[0]), int(v.iloc[1])


EMP['par'] = [dos(c) for c in EMP.index]
EMP = EMP.sort_values('censo', ascending=False)
UNO = INFO[(mg == 1) & (g26 != 'EMPATE')].copy()
UNO['g'] = g26[UNO.index]; UNO['s'] = s26[UNO.index]
UNO = UNO.sort_values('censo', ascending=False)
_g23, _, _m23 = R.ganador(M23, [k for k in R.C23 if k in M23])
UNO23 = int(((_m23 == 1) & (_g23 != 'EMPATE')).sum())   # mismo criterio que 2026
assert UNO23 == 194
EMP_PAR = collections.Counter(tuple(sorted((a, b))) for a, b, _, _ in EMP.par)

# ---------------------------------------------------------------- gráficos
D = {'M29': {k.lower(): {'modo': f'voto:{k}', 'tramos': t, 'etiqueta': f'Voto a {nom(k)} el 29N, municipio a municipio'}
             for k, t in (('PP', [20, 30, 40, 50, 60]), ('PSOE', [20, 30, 40, 50, 60]), ('VOX', [10, 15, 20, 25, 30]))}}
D['M29']['och'] = {'modo': 'lista', 'cods': list(OCH.index), 'etiqueta': 'Municipios donde un partido pasó del 80 %'}
filas = []
for k in PARTIDOS:
    if 'mil' not in REC[k]:
        continue
    c, v, _ = REC[k]['mil']
    filas.append((f'{nom(k)} · {INFO.at[c, "n"]}', v, col(k), f'{p(v)} %'))
g_rec = figura('El mejor municipio de cada partido', 'Municipio de más de 1.000 electores donde cada candidatura sacó su porcentaje más alto el 29N, en % del voto válido',
               barras(filas, 100, 'Récord de cada partido en municipios de más de 1.000 electores', W=440, ml=230, fmt=p),
               'Fuente: Ministerio del Interior, escrutinio provisional (sin voto exterior). Cálculo propio.',
               tabla=(['Partido', 'Municipio', 'Provincia', 'Electores', '%', 'En España (%)'],
                      [[nom(k), INFO.at[REC[k]['mil'][0], 'n'], INFO.at[REC[k]['mil'][0], 'prov'], n(INFO.at[REC[k]['mil'][0], 'censo']), p(REC[k]['mil'][1]), p(ESP[k])]
                       for k in PARTIDOS if 'mil' in REC[k]]))

def tabla_rec():
    h = '<div class="tbl"><table><thead><tr><th>Partido</th><th>Todos los municipios</th><th>Más de 1.000 electores</th><th>Más de 20.000</th></tr></thead><tbody>'
    for k in PARTIDOS:
        r = REC[k]
        cel = lambda e: (f'{R.enlace_mun(r[e][0], esc(INFO.at[r[e][0], "n"]))} ({p(r[e][1])} %)' + (f' y {r[e][2] - 1} más' if r[e][2] > 1 else '')) if e in r else '–'
        h += f'<tr><td><i class="sw" style="background:{col(k)}"></i> {nom(k)}</td><td>{cel("todos")}</td><td>{cel("mil")}</td><td>{cel("veinte")}</td></tr>'
    return h + '</tbody></table></div>'


g_tabla = figura('Los récords, por tamaño de municipio', 'Municipio donde cada partido sacó su mejor porcentaje el 29N, entre todos, los de más de 1.000 electores y los de más de 20.000',
                 tabla_rec(), 'Fuente: Ministerio del Interior. Si varios empatan en el máximo, se da uno y cuántos más. Cálculo propio.')
MAPAS = ''.join(figura(f'El voto a {nom(k)}, municipio a municipio', f'Porcentaje del voto válido de {nom(k)} el 29N. Toca o pasa por encima de un municipio para ver sus datos',
                       mapa29n.caja(k.lower()), 'Fuente: Ministerio del Interior. Cálculo propio.',
                       [(f'Menos del {t[0]} %', 'var(--grid)'), (f'{t[2]}-{t[3]} %', f'color-mix(in srgb,{col(k)} 60%,var(--bg))'), (f'{t[4]} % o más', col(k))])
                for k, t in (('PP', [20, 30, 40, 50, 60]), ('PSOE', [20, 30, 40, 50, 60]), ('VOX', [10, 15, 20, 25, 30])))
g_och = figura(f'En {n(len(OCH))} municipios, un partido pasó del 80 %', 'Municipios donde la candidatura más votada sacó más del 80 % del voto válido el 29N',
               mapa29n.caja('och'), 'Fuente: Ministerio del Interior. Casi todos son pueblos de pocas decenas de electores. Cálculo propio.',
               [(nom(k), col(k)) for k, _ in OCH_P.most_common(6)])
g_emp = figura(f'{len(EMP)} municipios empataron', 'Municipios donde las dos candidaturas más votadas sacaron los mismos votos el 29N, de más a menos electores',
               '<div class="tbl"><table><thead><tr><th>Municipio</th><th>Provincia</th><th class="n">Electores</th><th>Empate</th><th class="n">Votos de cada uno</th></tr></thead><tbody>'
               + ''.join(f'<tr><td>{esc(f["n"])}</td><td>{esc(f["prov"])}</td><td class="n">{n(f["censo"])}</td><td>{nom(f["par"][0])} y {nom(f["par"][1])}</td><td class="n">{n(f["par"][2])}</td></tr>' for c, f in EMP.head(30).iterrows())
               + '</tbody></table></div>', 'Fuente: Ministerio del Interior, escrutinio provisional: el escrutinio general puede corregir algún voto. Cálculo propio.')
g_uno = figura(f'Y en {len(UNO)} ganó uno por un solo voto', 'Municipios donde el primero sacó un voto más que el segundo el 29N, de más a menos electores',
               '<div class="tbl"><table><thead><tr><th>Municipio</th><th>Provincia</th><th class="n">Electores</th><th>Gana</th><th>Segundo</th></tr></thead><tbody>'
               + ''.join(f'<tr><td>{esc(f["n"])}</td><td>{esc(f["prov"])}</td><td class="n">{n(f["censo"])}</td><td>{nom(f["g"])}</td><td>{nom(f["s"])}</td></tr>' for c, f in UNO.head(30).iterrows())
               + '</tbody></table></div>', 'Fuente: Ministerio del Interior, escrutinio provisional. Cálculo propio.')

# ---------------------------------------------------------------- texto
def frase(k):
    r = REC[k]
    c, v, _ = r['mil']
    t = f'{nom(k)}, en {R.enlace_mun(c, INFO.at[c, "n"])} ({INFO.at[c, "prov"]}), con el {p(v)} %'
    if r.get('rec23'):
        c3, v3 = r['rec23']
        t += f' (en 2023, {"el mismo municipio" if c3 == c else INFO.at[c3, "n"] if c3 in INFO.index else MU.municipio.get(c3, c3)}, {p(v3)} %)'
    return t


rp, rs, rv = REC['PP']['mil'], REC['PSOE']['mil'], REC['VOX']['mil']
N_UNO_200 = int((UNO["votantes"] < 200).sum())
cuerpo = f'''
<p data-tipo="dato">El municipio de más de 1.000 electores que más votó al PP el 29N fue <strong>{INFO.at[rp[0], "n"]}</strong> ({INFO.at[rp[0], "prov"]}): el {p(rp[1])} % del voto válido, más del doble que en el conjunto de España ({p(ESP["PP"])} %). El del PSOE fue {INFO.at[rs[0], "n"]} ({INFO.at[rs[0], "prov"]}), con el {p(rs[1])} %, y el de Vox, {INFO.at[rv[0], "n"]} ({INFO.at[rv[0], "prov"]}), con el {p(rv[1])} %.</p>
<p data-tipo="dato">El resto de récords, entre los municipios de más de 1.000 electores: {ord_([frase(k) for k in PARTIDOS if k not in ("PP", "PSOE", "VOX") and "mil" in REC[k]])}.</p>
{g_rec}
<h2>Los récords absolutos, en pueblos de pocas decenas de vecinos</h2>
<p data-tipo="dato">Sin límite de tamaño, los récords se van a pueblos minúsculos donde un puñado de votos da porcentajes extremos. El mejor resultado del PP fue en {INFO.at[REC["PP"]["todos"][0], "n"]} ({INFO.at[REC["PP"]["todos"][0], "prov"]}, {n(INFO.at[REC["PP"]["todos"][0], "censo"])} electores), con el {p(REC["PP"]["todos"][1])} %{f", empatado con {REC['PP']['todos'][2] - 1} más" if REC["PP"]["todos"][2] > 1 else ""}; el del PSOE, en {INFO.at[REC["PSOE"]["todos"][0], "n"]} ({n(INFO.at[REC["PSOE"]["todos"][0], "censo"])} electores), con el {p(REC["PSOE"]["todos"][1])} %; y el de Vox, en {INFO.at[REC["VOX"]["todos"][0], "n"]} ({n(INFO.at[REC["VOX"]["todos"][0], "censo"])} electores), con el {p(REC["VOX"]["todos"][1])} %.</p>
<p data-tipo="dato">Entre las ciudades de más de 20.000 electores, el PP llegó al {p(REC["PP"]["veinte"][1])} % en {INFO.at[REC["PP"]["veinte"][0], "n"]}, el PSOE al {p(REC["PSOE"]["veinte"][1])} % en {INFO.at[REC["PSOE"]["veinte"][0], "n"]} y Vox al {p(REC["VOX"]["veinte"][1])} % en {INFO.at[REC["VOX"]["veinte"][0], "n"]}.</p>
{g_tabla}
{MAPAS}
<h2>Los pueblos del 80 %</h2>
<p data-tipo="dato">En {n(len(OCH))} municipios, la candidatura más votada pasó del 80 % del voto válido: {ord_([f"{n(v)} del {nom(k)}" if k in ("PP", "PSOE") else f"{n(v)} de {nom(k)}" for k, v in OCH_P.most_common(5)])}. El mayor es {OCH.iloc[0]["n"]} ({OCH.iloc[0]["prov"]}, {n(OCH.iloc[0]["censo"])} electores), donde {nom(OCH.iloc[0]["g"])} sacó el {p(OCH.iloc[0]["pct"])} %. {f"En {len(CIEN)} todos los votos válidos fueron para el mismo partido." if len(CIEN) else ""}</p>
{g_och}
<h2>Empates y victorias por un voto</h2>
<p data-tipo="dato">En {len(EMP)} municipios, los dos primeros sacaron exactamente los mismos votos{f"; el mayor es {EMP.iloc[0]['n']} ({EMP.iloc[0]['prov']}), donde {nom(EMP.iloc[0]['par'][0])} y {nom(EMP.iloc[0]['par'][1])} sacaron {n(EMP.iloc[0]['par'][2])} cada uno" if len(EMP) else ""}. El empate más repetido es entre {" y ".join(nom(x) for x in EMP_PAR.most_common(1)[0][0]) if EMP_PAR else "–"}. En otros {len(UNO)}, el primero ganó por un solo voto{f", el mayor de ellos {UNO.iloc[0]['n']} ({UNO.iloc[0]['prov']}, {n(UNO.iloc[0]['censo'])} electores)" if len(UNO) else ""}. Casi todos son pueblos pequeños: {(UNO["votantes"]<200).sum()} tenían menos de 200 votantes. En 2023, con estos mismos datos y el mismo criterio (PP y UPN sumados en Navarra), fueron {UNO23} los municipios que se ganaron por un voto; son 185 con el escrutinio definitivo y las familias de partidos que usamos en {L("ganar-por-un-voto-29n", "esta otra pieza")}.</p>
{g_emp}
{g_uno}
<p data-tipo="contexto">Estos resultados son del escrutinio provisional de la noche. El escrutinio general, que hacen las juntas electorales a partir del miércoles, puede corregir algún voto, y un solo voto basta para deshacer un empate. Cada municipio, con todos sus votos, está en la <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">página de resultados</a>.</p>
'''
preguntas = [
    ('¿Dónde sacó el PP su mejor resultado el 29N?', f'Entre los municipios de más de 1.000 electores, en {INFO.at[rp[0], "n"]} ({INFO.at[rp[0], "prov"]}), con el {p(rp[1])} % del voto válido.'),
    ('¿Y el PSOE?', f'En {INFO.at[rs[0], "n"]} ({INFO.at[rs[0], "prov"]}), con el {p(rs[1])} %, entre los de más de 1.000 electores.'),
    ('¿Dónde sacó Vox su mejor resultado?', f'En {INFO.at[rv[0], "n"]} ({INFO.at[rv[0], "prov"]}), con el {p(rv[1])} %, entre los de más de 1.000 electores.'),
    ('¿Cuántos municipios empataron el 29N?', f'{len(EMP)}: los dos primeros sacaron los mismos votos. En otros {len(UNO)}, el primero ganó por un voto.'),
]
enlaces = (f'<a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026</a> · '
           f'{L("vuelcos-municipios-elecciones-generales-29n", "Los vuelcos del 29N")} · {L("cambios-ganador-municipios-elecciones-generales-29n", "Cambios de ganador")}')
foot = 'Datos: Ministerio del Interior, escrutinio provisional del 29N, sin voto exterior. Cálculo: actualidad/src/resumenes/records_29n.py.'
DATOS = {'REC': {k: {e: list(v) for e, v in r.items() if e in ('todos', 'mil', 'veinte')} for k, r in REC.items()}, 'ESP': ESP,
         'OCH': len(OCH), 'OCH_P': dict(OCH_P), 'EMP': len(EMP), 'UNO': len(UNO), **D}
datos_js = '<script>const D=' + json.dumps(DATOS, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + '</script>\n'
titulo = f'Del {p(rp[1])} % del PP en {INFO.at[rp[0], "n"]} al {p(rv[1])} % de Vox en {INFO.at[rv[0], "n"]}: dónde arrasó cada partido el 29N'
dek = (f'El PSOE tuvo su mejor resultado en {INFO.at[rs[0], "n"]} ({p(rs[1])} %). En {n(len(OCH))} pueblos un partido pasó del 80 %, '
       f'en {len(EMP)} municipios hubo empate y en {len(UNO)} se ganó por un voto.')
pieza(SLUG, 'Los récords del 29N', titulo, dek, '30 de noviembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek)
