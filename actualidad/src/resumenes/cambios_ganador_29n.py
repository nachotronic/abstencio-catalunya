"""Cambios de ganador del 29N frente a 2023: municipios, capitales de provincia, provincias y comunidades, y los municipios que
votaron distinto de su provincia.

Reportaje del 30-11-2026. Ganador: candidatura con más votos (en 2023, con las listas que pueden ganar un municipio por
separado y el PP de Navarra con UPN, para comparar con UPN-PP). Un empate de los dos primeros no es ganador y no cuenta
como cambio. Datos: resultados_29n.py (escrutinio provisional del 29N y 2023 por mesa, sin voto exterior en los dos años).
Uso, desde la raíz: python3 actualidad/src/resumenes/cambios_ganador_29n.py
"""
import collections
import json

import pandas as pd

import mapa29n
import resultados_29n as R
from comun import BASE, barras, esc, figura, mapa_provincias, n, pieza
from mapa_ccaa import apiladas

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
SLUG = 'cambios-ganador-municipios-elecciones-generales-29n'
M, M23, MU = R.M26, R.M23, R.MUNI
nom, col = R.nom, R.col
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')

# ---------------------------------------------------------------- municipios
g26, g23, s26, mg26 = R.ganadores(M, M23)
X = pd.DataFrame({'n': MU.municipio.reindex(M.index), 'prov': [R.prov(c) for c in M.index], 'censo': M.censo, 'g26': g26,
                  'g23': g23.reindex(M.index), 'seg': s26, 'margen': mg26, 'pct_m': 100 * mg26 / M.validos})
X = X[X.g23.notna()]
VAL = X[(X.g26 != 'EMPATE') & (X.g23 != 'EMPATE')]
CAM = VAL[VAL.g26 != VAL.g23]
NCAM, NVAL = len(CAM), len(VAL)
CENSO_CAM = 100 * CAM.censo.sum() / VAL.censo.sum()
GAN26 = collections.Counter(X.g26); GAN23 = collections.Counter(X.g23)
FLUJO = collections.Counter(zip(CAM.g23, CAM.g26))
FLUJOS = FLUJO.most_common()
GANA_NETO = {k: sum(v for (a, b), v in FLUJO.items() if b == k) - sum(v for (a, b), v in FLUJO.items() if a == k) for k in set(CAM.g23) | set(CAM.g26)}
GRANDES = CAM[CAM.censo >= 20000].sort_values('censo', ascending=False)
PRINC = [k for k, _ in GAN26.most_common() if k != 'EMPATE'][:8]

# ---------------------------------------------------------------- capitales
CAP = X.reindex(R.CAPITALES)
CAP_CAM = CAP[(CAP.g26 != CAP.g23) & (CAP.g26 != 'EMPATE') & (CAP.g23 != 'EMPATE')]
CAP26 = collections.Counter(CAP.g26); CAP23 = collections.Counter(CAP.g23)
CAP_AJ = CAP.sort_values('pct_m').head(5)

# ---------------------------------------------------------------- provincias y comunidades (suma de municipios, sin CERA)
def gtab(t26, t23):
    a, b, s, m = R.ganadores(t26, t23)
    return pd.DataFrame({'g26': a, 'g23': b, 'seg': s, 'margen': m, 'pct_m': 100 * m / t26.validos})


PR = gtab(R.PR26, R.PR23); PR['n'] = [R.PROV_NOMBRE[c] for c in PR.index]
CC = gtab(R.CC26, R.CC23); CC['n'] = [R.CCAA[c][0] for c in CC.index]
PR_CAM = PR[PR.g26 != PR.g23]; CC_CAM = CC[CC.g26 != CC.g23]
PR26 = collections.Counter(PR.g26); PR23c = collections.Counter(PR.g23)
CC26 = collections.Counter(CC.g26); CC23c = collections.Counter(CC.g23)

# ---------------------------------------------------------------- municipios distintos de su provincia
X['gprov'] = [PR.at[c[:2], 'g26'] for c in X.index]
DIST = X[(X.g26 != X.gprov) & (X.g26 != 'EMPATE')]
DIST_G = DIST[DIST.censo >= 20000].sort_values('censo', ascending=False)
DIST_P = collections.Counter(DIST.g26)

# ---------------------------------------------------------------- gráficos
D = {'M29': {'cambio': {'modo': 'cambio', 'cods': list(CAM.index), 'etiqueta': 'Municipios que cambian de ganador desde 2023'},
             'ganador': {'modo': 'ganador', 'etiqueta': 'Partido más votado en cada municipio el 29N'}},
     'POP': {}}
LEY_CAM = [(f'Pasa al {nom(k)}' if k not in ('ERC', 'VOX', 'BILDU', 'JUNTS', 'PNV', 'FA') else f'Pasa a {nom(k)}', col(k)) for k in
           [k for k, _ in collections.Counter(CAM.g26).most_common(7)]] + [('Sin cambio', 'var(--grid)')]
g_mapa = figura(f'{n(NCAM)} municipios cambiaron de ganador desde 2023',
                'Municipios donde el partido más votado el 29N no es el de julio de 2023, con el color del nuevo ganador. Toca o pasa por encima para ver los datos',
                mapa29n.caja('cambio'),
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados por mesa de 2023, sin voto exterior. En 2023, el PP de Navarra suma PP y UPN. Sin los empates. Cálculo propio.',
                LEY_CAM)
LEY_G = [(nom(k), col(k)) for k in PRINC] + [('Empate', '#8a8486')]
g_mapa2 = figura('El mapa del 29N, municipio a municipio', 'Partido más votado en cada municipio', mapa29n.caja('ganador'),
                 'Fuente: Ministerio del Interior, escrutinio provisional. Cálculo propio.', LEY_G)

TOPF = [f for f in FLUJOS if f[1] >= 3][:12]
g_flujos = figura('De quién a quién', 'Municipios que cambian de ganador entre 2023 y el 29N, por partido que ganaba y partido que gana ahora',
                  barras([(f'{nom(a)} → {nom(b)}', v, col(b), n(v)) for (a, b), v in TOPF], TOPF[0][1], 'Cambios de ganador por partido', W=440, ml=170),
                  'Fuente: Ministerio del Interior. Solo los cambios que se repiten en tres municipios o más; la tabla los tiene todos. Cálculo propio.',
                  tabla=(['Ganaba en 2023', 'Gana el 29N', 'Municipios'], [[nom(a), nom(b), n(v)] for (a, b), v in FLUJOS]))

g_cuenta = figura('Cuántos municipios gana cada partido', 'Municipios en los que cada candidatura fue la más votada, en 2023 (claro) y el 29N (oscuro)',
                  ''.join(f'' for _ in []) + __import__('comun').pares([(nom(k), GAN23.get(k, 0), GAN26.get(k, 0), col(k)) for k in PRINC],
                                                                         max(max(GAN23.values()), max(GAN26.values())), 'Municipios ganados por partido', ['2023', '2026'], W=440, ml=110),
                  'Fuente: Ministerio del Interior. En 2023, el PP de Navarra con UPN. Cálculo propio.',
                  tabla=(['Partido', '2023', '2026', 'Diferencia'], [[nom(k), n(GAN23.get(k, 0)), n(GAN26.get(k, 0)), f'{GAN26.get(k, 0) - GAN23.get(k, 0):+d}'.replace('-', '−')] for k in PRINC + ['EMPATE']]))

g_grandes = figura(f'{len(GRANDES)} municipios de más de 20.000 electores cambiaron de manos', 'Los que tienen más electores, con el ganador de 2023 y el del 29N',
                   '<div class="tbl"><table><thead><tr><th>Municipio</th><th>Provincia</th><th class="n">Electores</th><th>2023</th><th>29N</th><th class="n">Ventaja (puntos)</th></tr></thead><tbody>'
                   + ''.join(f'<tr><td>{R.enlace_mun(c, esc(f["n"]))}</td><td>{esc(f["prov"])}</td><td class="n">{n(f["censo"])}</td><td><i class="sw" style="background:{col(f["g23"])}"></i> {nom(f["g23"])}</td>'
                             f'<td><i class="sw" style="background:{col(f["g26"])}"></i> {nom(f["g26"])}</td><td class="n">{p(f["pct_m"])}</td></tr>' for c, f in GRANDES.head(25).iterrows())
                   + '</tbody></table></div>',
                   'Fuente: Ministerio del Interior. Ventaja del ganador sobre el segundo, en puntos del voto válido. Cálculo propio.')

g_cap = figura(f'Las capitales de provincia: {len(CAP_CAM)} cambian de ganador', 'Partido más votado en las 50 capitales y en Ceuta y Melilla, en 2023 y el 29N',
               '<div class="tbl"><table><thead><tr><th>Ciudad</th><th>2023</th><th>29N</th><th class="n">Ventaja (puntos)</th></tr></thead><tbody>'
               + ''.join(f'<tr{" style=\"font-weight:600\"" if c in CAP_CAM.index else ""}><td>{R.enlace_mun(c, esc(f["n"]))}</td><td><i class="sw" style="background:{col(f["g23"])}"></i> {nom(f["g23"])}</td>'
                         f'<td><i class="sw" style="background:{col(f["g26"])}"></i> {nom(f["g26"])}</td><td class="n">{p(f["pct_m"])}</td></tr>' for c, f in CAP.sort_values('n').iterrows())
               + '</tbody></table></div>',
               'Fuente: Ministerio del Interior. En negrita, las que cambian. Cálculo propio.')

PCOL = {c: col(f['g26']) for c, f in PR.iterrows()}
POP = {c: R.pop_prov(c, f'<b>{esc(f["n"])}</b><br>2023: {nom(f["g23"])} · 29N: {nom(f["g26"])}') for c, f in PR.iterrows()}   # votos y % (Nacho, 30-11)
D['POP']['prov'] = POP
g_prov = figura(f'{len(PR_CAM)} provincias cambian de color', 'Partido más votado en cada provincia el 29N; más claras, las que no cambian desde 2023. Toca una provincia para ver los datos',
                f'<div data-pop="prov">{mapa_provincias(PCOL, {}, "Partido más votado por provincia", opacidad={c: (1 if c in PR_CAM.index else .45) for c in PR.index}, claves=True)}</div>',
                'Fuente: Ministerio del Interior, suma de los municipios de cada provincia (sin voto exterior). Cálculo propio.',
                [(nom(k), col(k)) for k, _ in PR26.most_common()])

g_ccaa = figura(f'Por comunidades: {len(CC_CAM)} {"cambia" if len(CC_CAM) == 1 else "cambian"} de ganador', 'Partido más votado en cada comunidad y ciudad autónoma, en 2023 y el 29N',
                '<div class="tbl"><table><thead><tr><th class="n">N.º</th><th>Comunidad</th><th>2023</th><th>29N</th><th class="n">Ventaja (puntos)</th></tr></thead><tbody>'
                + ''.join(f'<tr{" style=\"font-weight:600\"" if c in CC_CAM.index else ""}><td class="n">{i}</td><td>{esc(f["n"])}</td><td><i class="sw" style="background:{col(f["g23"])}"></i> {nom(f["g23"])}</td>'
                          f'<td><i class="sw" style="background:{col(f["g26"])}"></i> {nom(f["g26"])}</td><td class="n">{p(f["pct_m"])}</td></tr>' for i, (c, f) in enumerate(CC.sort_values('n').iterrows(), 1))
                + '</tbody></table></div>', 'Fuente: Ministerio del Interior. Sin voto exterior. Cálculo propio.')

g_dist = figura(f'{n(len(DIST))} municipios votaron distinto de su provincia', 'Municipios de más de 20.000 electores cuyo ganador no es el de su provincia, de más a menos electores',
                '<div class="tbl"><table><thead><tr><th>Municipio</th><th>Provincia (gana)</th><th>Municipio (gana)</th><th class="n">Electores</th></tr></thead><tbody>'
                + ''.join(f'<tr><td>{R.enlace_mun(c, esc(f["n"]))}</td><td>{esc(f["prov"])} ({nom(f["gprov"])})</td><td><i class="sw" style="background:{col(f["g26"])}"></i> {nom(f["g26"])}</td><td class="n">{n(f["censo"])}</td></tr>' for c, f in DIST_G.head(25).iterrows())
                + '</tbody></table></div>', 'Fuente: Ministerio del Interior. Cálculo propio.')

# ---------------------------------------------------------------- texto
top_fl = FLUJOS[0]; seg_fl = FLUJOS[1] if len(FLUJOS) > 1 else None
neto = sorted(GANA_NETO.items(), key=lambda x: -x[1])
cap_txt = ord_([f'{f["n"]} ({nom(f["g23"])} → {nom(f["g26"])})' for _, f in CAP_CAM.iterrows()])
DIF_GAN = {k: GAN26[k] - GAN23.get(k, 0) for k in GAN26}
cuerpo = f'''
<p data-tipo="dato">El 29N, <strong>{n(NCAM)} municipios</strong> eligieron un partido más votado distinto del de julio de 2023: uno de cada {round(NVAL / NCAM) if NCAM else 0} de los {n(NVAL)} que tuvieron ganador claro en las dos elecciones. Viven en ellos el {p(CENSO_CAM)} % de los electores. El cambio más repetido es el de {nom(top_fl[0][0])} a {nom(top_fl[0][1])}, en {n(top_fl[1])} municipios{f", seguido del de {nom(seg_fl[0][0])} a {nom(seg_fl[0][1])}, en {n(seg_fl[1])}" if seg_fl else ""}.</p>
<p data-tipo="dato">Haciendo cuentas, quien más municipios suma es {nom(neto[0][0])} ({neto[0][1]:+d}) y quien más pierde, {nom(neto[-1][0])} ({neto[-1][1]:+d}). Ese saldo cuenta los cambios entre municipios con un ganador claro los dos años. En total, el PP es el más votado en {n(GAN26["PP"])} municipios, frente a {n(GAN23.get("PP", 0))} en 2023, y el PSOE, en {n(GAN26["PSOE"])}, frente a {n(GAN23.get("PSOE", 0))}; la diferencia de esos recuentos no coincide con el saldo porque incluye los municipios con empate o sin votos un año. Vox gana en {n(GAN26.get("VOX", 0))}, frente a {n(GAN23.get("VOX", 0))} en 2023.</p>
{g_mapa}
{g_flujos}
{g_cuenta}
<h2>Las ciudades que cambian de manos</h2>
<p data-tipo="dato">Entre los municipios de más de 20.000 electores, cambian de ganador {len(GRANDES)}. Los mayores son {ord_([f'{f["n"]} ({nom(f["g23"])} → {nom(f["g26"])})' for _, f in GRANDES.head(5).iterrows()])}.</p>
{g_grandes}
<h2>Las capitales de provincia</h2>
<p data-tipo="dato">El PP es el más votado en {CAP26.get("PP", 0)} de las 52 capitales de provincia y ciudades autónomas, y el PSOE, en {CAP26.get("PSOE", 0)}{"".join(f", {nom(k)} en {v}" for k, v in CAP26.items() if k not in ("PP", "PSOE"))}. En 2023, el PP ganaba en {CAP23.get("PP", 0)} y el PSOE en {CAP23.get("PSOE", 0)}. {f"Cambian {len(CAP_CAM)}: {cap_txt}." if len(CAP_CAM) else "Ninguna cambia de ganador."}</p>
<p data-tipo="dato">La capital más ajustada es {CAP_AJ.iloc[0]["n"]}, donde {nom(CAP_AJ.iloc[0]["g26"])} supera a {nom(CAP_AJ.iloc[0]["seg"])} por {p(CAP_AJ.iloc[0]["pct_m"])} puntos ({n(CAP_AJ.iloc[0]["margen"])} votos), seguida de {CAP_AJ.iloc[1]["n"]} ({p(CAP_AJ.iloc[1]["pct_m"])} puntos) y {CAP_AJ.iloc[2]["n"]} ({p(CAP_AJ.iloc[2]["pct_m"])}).</p>
{g_cap}
<h2>Provincias y comunidades</h2>
<p data-tipo="dato">Sumando sus municipios, el PP es el más votado en {PR26.get("PP", 0)} provincias y el PSOE en {PR26.get("PSOE", 0)}{"".join(f"; {nom(k)}, en {v}" for k, v in PR26.items() if k not in ("PP", "PSOE"))}. En 2023 fueron {PR23c.get("PP", 0)} y {PR23c.get("PSOE", 0)}. {f"Cambian de color {len(PR_CAM)}: " + ord_([f'{f["n"]} ({nom(f["g23"])} → {nom(f["g26"])})' for _, f in PR_CAM.iterrows()]) + "." if len(PR_CAM) else "Ninguna cambia."}</p>
{g_prov}
<p data-tipo="dato">Por comunidades, el PP gana en {CC26.get("PP", 0)} de las 19 y el PSOE en {CC26.get("PSOE", 0)}{"".join(f"; {nom(k)}, en {v}" for k, v in CC26.items() if k not in ("PP", "PSOE"))}. {f"Dan la vuelta {len(CC_CAM)}: " + ord_([f'{f["n"]} ({nom(f["g23"])} → {nom(f["g26"])})' for _, f in CC_CAM.iterrows()]) + "." if len(CC_CAM) else "Ninguna cambia."}</p>
{g_ccaa}
<h2>Los que no votan como su provincia</h2>
<p data-tipo="dato">{n(len(DIST))} municipios eligieron como más votado a un partido distinto del que ganó en su provincia. Por partido: {ord_([f"{nom(k)} en {n(v)}" for k, v in DIST_P.most_common(5)])}. Entre los de más de 20.000 electores, son {len(DIST[DIST.censo >= 20000])}; los mayores, {ord_([f'{f["n"]} ({nom(f["g26"])}, en una provincia del {nom(f["gprov"])})' for _, f in DIST_G.head(4).iterrows()])}.</p>
{g_dist}
{g_mapa2}
<h2>Lo que dice y no dice un cambio de ganador</h2>
<p data-tipo="contexto">Un cambio de ganador no mide cuánto se movió el voto: en un municipio basta que dos partidos que iban casi empatados se crucen por unos pocos votos. Cuánto subió o bajó cada partido, municipio a municipio, está en {L("vuelcos-municipios-elecciones-generales-29n", "la pieza de los vuelcos")}; los récords de cada partido y los empates, en {L("records-municipios-elecciones-generales-29n", "la de los récords")}; y el mismo análisis por barrios, en las piezas por secciones censales. El politólogo Pablo Simón lo escribió antes de otras generales igual de abiertas: «Probablemente por ello, más que nunca, la geografía del voto será decisiva» (<a href="https://es.ara.cat/misc/articulo-pablo-simon-manipulacion-electoral_1_1758559.html">Ara</a>, 2015).</p>
'''
preguntas = [
    ('¿Cuántos municipios cambiaron de ganador en las elecciones del 29N?',
     f'{n(NCAM)} de {n(NVAL)}: el partido más votado fue distinto del de 2023. El cambio más repetido, de {nom(top_fl[0][0])} a {nom(top_fl[0][1])}, en {n(top_fl[1])}.'),
    ('¿Qué capitales de provincia cambiaron de ganador el 29N?', cap_txt + '.' if len(CAP_CAM) else 'Ninguna.'),
    ('¿Qué provincias cambian de color el 29N?', (ord_([f'{f["n"]} ({nom(f["g23"])} → {nom(f["g26"])})' for _, f in PR_CAM.iterrows()]) + '.') if len(PR_CAM) else 'Ninguna.'),
    ('¿En cuántas provincias ganó el PP el 29N?', f'En {PR26.get("PP", 0)} de las 52, sumando sus municipios (sin voto exterior). El PSOE, en {PR26.get("PSOE", 0)}.'),
]
enlaces = (f'<a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026</a> · '
           f'{L("asi-queda-el-mapa-29n", "Así quedaba el mapa antes del 29N")} · {L("secciones-cambian-ganador-29n", "Las secciones que cambiaron de ganador entre 2019 y 2023")}')
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados por mesa de julio de 2023, sin voto exterior. '
        'Cálculo: actualidad/src/resumenes/cambios_ganador_29n.py.')
DATOS = {'CAM': {c: [f['g23'], f['g26']] for c, f in CAM.iterrows()}, 'GAN26': dict(GAN26), 'GAN23': dict(GAN23),
         'CAP': {c: [f['g23'], f['g26'], float(f['pct_m'])] for c, f in CAP.iterrows()},
         'PR': {c: [f['g23'], f['g26'], float(f['pct_m'])] for c, f in PR.iterrows()}, 'CC': {c: [f['g23'], f['g26'], float(f['pct_m'])] for c, f in CC.iterrows()},
         'DIST': len(DIST), 'NVAL': NVAL, **D}
from comun import POP_ESTILO, POP_JS  # noqa: E402
datos_js = '<script>const D=' + json.dumps(DATOS, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS + '</script>\n'
_el = lambda k: ('el ' + nom(k)) if k in ('PP', 'PSOE', 'PNV', 'BNG') else nom(k)
titulo = f'{n(NCAM)} municipios cambian de ganador el 29N: {_el(neto[-1][0])} pierde {-neto[-1][1]} y {_el(neto[0][0])} gana {neto[0][1]}'
dek = (f'El cambio más repetido es de {nom(top_fl[0][0])} a {nom(top_fl[0][1])}, en {n(top_fl[1])} municipios. {len(PR_CAM)} provincias cambian de color'
       + (f': {ord_([f["n"] for _, f in PR_CAM.iterrows()])}' if len(PR_CAM) else '') + f'. Y {n(len(DIST))} municipios votan distinto de su provincia.')
pieza(SLUG, 'Cambios de ganador del 29N', titulo, dek, '30 de noviembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek); print(FLUJOS[:8]); print(neto)
