"""¿Desgasta gobernar? El voto al PP y al PSOE el 29N según quién gobierna cada comunidad (2023-2026), comparando cada
comunidad consigo misma antes y después del cambio de gobierno de 2023 y, en los ayuntamientos, las municipales de 2023
ganadas por la mínima.

Reportaje del 3-12-2026 (Nacho, 2-12 20:51: «1 y 2», sobre la propuesta «El PP baja donde gobierna y sube donde gobiernan
otros»; coordinador: «haz el trabajo extra para separar gobierno de región»). Con ese trabajo la diferencia desaparece:
el titular lo dice así.
Gobiernos: 2023, los seis nuevos presidentes del PP (Vozpópuli); 2026, Infobae (5-7-2026); Cataluña, Salvador Illa desde
agosto de 2024. Datos: 29N, escrutinio provisional sin voto exterior; 2023, por mesa, sin voto exterior (el PP con UPN en
Navarra); noviembre de 2019, % municipal publicado (PP + Ciudadanos, que el PP absorbió en 2023). Con Santa Cruz de Tenerife
(el PP y el PSOE tuvieron lista en 2023; editor, 2-12); sin Ceuta ni Melilla. Cuenta quién PRESIDE cada comunidad.
Uso, desde la raíz: python3 actualidad/src/resumenes/desgaste_gobernar_29n.py
"""
import json

import numpy as np
import pandas as pd

import analisis29n as A
import resultados_29n as R
from comun import BASE, RAIZ, barras, figura, n, pieza

L = lambda s, t: f'<a href="{BASE}actualidad/{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = A.sg
SLUG = 'desgaste-gobernar-pp-psoe-29n'
BARONES = 'https://www.vozpopuli.com/espana/elecciones-autonomicas-2023/quienes-seis-nuevos-barones-pp-gobernaran-autonomias-espanolas.html'
INFOBAE_GOB = 'https://www.infobae.com/espana/2026/07/05/cuatro-vicepresidencias-nueve-consejerias-y-puestos-clave-en-medioambiente-cultura-y-ayudas-sociales-todo-lo-que-ha-sacado-vox-de-la-maraton-electoral-de-2026/'
MALDITA = 'https://maldita.es/malditodato/20230529/28m-elecciones-autonomicas-comunidades/'
NOMC = {k: v[0] for k, v in R.CCAA.items()}
# quién gobierna cada comunidad entre 2023 y el 29N
PP_SOLO = ['madrid', 'galicia', 'comunidad-valenciana', 'murcia', 'baleares', 'cantabria', 'la-rioja']
PP_VOX = ['andalucia', 'aragon', 'castilla-y-leon', 'extremadura']
PSOE_G = ['castilla-la-mancha', 'asturias', 'navarra', 'cataluna']
OTROS = ['pais-vasco', 'canarias']   # PNV con el PSE; Coalición Canaria con el PP
# el cambio de 2023: del PSOE (o el PRC) al PP, frente a las que siguieron con el PSOE
CAMBIO23 = ['aragon', 'baleares', 'comunidad-valenciana', 'extremadura', 'la-rioja', 'cantabria']
SIGUE_PSOE = ['asturias', 'castilla-la-mancha', 'navarra']

df = A.tabla_municipal(('PP', 'PSOE'), sin_tenerife=False)   # PP y PSOE sí tuvieron lista en Santa Cruz de Tenerife en 2023
df = df[~df.ccaa.isin(['ceuta', 'melilla'])]
df['gob'] = np.select([df.ccaa.isin(PP_SOLO), df.ccaa.isin(PP_VOX), df.ccaa.isin(PSOE_G), df.ccaa.isin(OTROS)], ['PPS', 'PPV', 'PSO', 'OTR'], 'X')
assert (df.gob == 'X').sum() == 0
for k in ('PP', 'PSOE'):
    df[k.lower() + '23s'] = 100 * df[k + '23'] / df.val23
    df[k.lower() + '26s'] = 100 * df[k] / df.val
df['ppcs19'] = df.PP19 + df.CS19
df['dpp'] = df.pp26s - df.pp23s
df['dps'] = df.psoe26s - df.psoe23s


def ch(d, k):
    """(2019, 2023, 29N) de un grupo; para el PP, 2019 = PP + Ciudadanos."""
    if k == 'PP':
        a = float((d.ppcs19 * d.vot19).sum() / d.vot19.sum())
        return (a,) + A.cuota(d, 'PP')[1:]
    return A.cuota(d, k)


GN = {'PPS': 'Preside el PP, sin Vox', 'PPV': 'Preside el PP, con Vox', 'PSO': 'Preside el PSOE', 'OTR': 'Presiden el PNV o CC'}
GOBC = {'pais-vasco': 'Preside el PNV (con el PSE)', 'canarias': 'Preside CC (con el PP)'}
GR = {g: {k: ch(df[df.gob == g], k) for k in ('PP', 'PSOE')} for g in GN}
PPG = {k: ch(df[df.gob.isin(['PPS', 'PPV'])], k) for k in ('PP', 'PSOE')}
NOPP = {k: ch(df[df.gob.isin(['PSO', 'OTR'])], k) for k in ('PP', 'PSOE')}
NOPP_SIN = {k: ch(df[df.gob.isin(['PSO', 'OTR']) & ~df.ccaa.isin(['cataluna', 'pais-vasco'])], k) for k in ('PP', 'PSOE')}
CATPV = {k: ch(df[df.ccaa.isin(['cataluna', 'pais-vasco'])], k) for k in ('PP', 'PSOE')}
PSO_SIN = {k: ch(df[(df.gob == 'PSO') & (df.ccaa != 'cataluna')], k) for k in ('PP', 'PSOE')}
NOPSO = {k: ch(df[df.gob != 'PSO'], k) for k in ('PP', 'PSOE')}
PCT_CATPV = 100 * df[df.ccaa.isin(['cataluna', 'pais-vasco'])].el.sum() / df[df.gob.isin(['PSO', 'OTR'])].el.sum()
assert PCT_CATPV > 50
CC = {k: {q: ch(df[df.ccaa == k], q) for q in ('PP', 'PSOE')} for k in PP_SOLO + PP_VOX + PSOE_G + OTROS}
d23 = lambda t: t[2] - t[1]
d19 = lambda t: t[1] - t[0]
PP_G, PP_NG, PP_NGS = d23(PPG['PP']), d23(NOPP['PP']), d23(NOPP_SIN['PP'])
assert PP_G < 0 < PP_NG and PP_NGS < PP_G   # sin Cataluña ni el País Vasco, el PP baja algo más donde no preside

# municipio a municipio (1.000 electores o más, con renta)
d = df[df.el >= 1000].dropna(subset=['renta_uc', 'est']).copy()
d['g'] = np.where(d.gob.isin(['PSO', 'OTR']), 'NOPP', 'PPG')
CTL = ('pp23s', 'est', 'lr', 'le')
PR0 = A.reg(d, y='dpp', treat=('NOPP',))
PR1 = A.reg(d, y='dpp', ctrl=CTL, treat=('NOPP',))
ds = d[~d.ccaa.isin(['cataluna', 'pais-vasco'])]
PR2 = A.reg(ds, y='dpp', treat=('NOPP',))
PR3 = A.reg(ds, y='dpp', ctrl=CTL, treat=('NOPP',))
d['g2'] = np.where(d.gob == 'PSO', 'PSO', 'NO')
dc = d[d.ccaa != 'cataluna']
SR0 = A.reg(d, y='dps', treat=('PSO',), grupo='g2')
SR1 = A.reg(d, y='dps', ctrl=('psoe23s', 'est', 'lr', 'le'), treat=('PSO',), grupo='g2')
SR2 = A.reg(dc, y='dps', ctrl=('psoe23s', 'est', 'lr', 'le'), treat=('PSO',), grupo='g2')
for r, k in ((PR1, 'NOPP'), (PR3, 'NOPP')):
    assert A.ic(r, k)[0] < 0 < A.ic(r, k)[1], r[k]
assert A.ic(PR0, 'NOPP')[0] > 0   # sin ajustar, sí hay diferencia

# antes y después del cambio de gobierno de 2023
dd = df[df.ccaa.isin(CAMBIO23 + SIGUE_PSOE)].copy()
dd['g'] = np.where(dd.ccaa.isin(CAMBIO23), 'CAM', 'SIG')
CAM = {k: ch(dd[dd.g == 'CAM'], k) for k in ('PP', 'PSOE')}
SIG = {k: ch(dd[dd.g == 'SIG'], k) for k in ('PP', 'PSOE')}
dd['pp_dd'] = (dd.pp26s - dd.pp23s) - (dd.pp23s - dd.ppcs19)
dd['ps_dd'] = (dd.psoe26s - dd.psoe23s) - (dd.psoe23s - dd.PSOE19)
dd['ps_19'] = dd.psoe26s - dd.PSOE19
ddd = dd[dd.el >= 1000].dropna(subset=['renta_uc', 'est'])
DPP = A.reg(ddd, y='pp_dd', ctrl=('est', 'lr', 'le'), treat=('CAM',))
DPS = A.reg(ddd, y='ps_dd', ctrl=('est', 'lr', 'le'), treat=('CAM',))
DPS19 = A.reg(ddd, y='ps_19', ctrl=('est', 'lr', 'le'), treat=('CAM',))
assert A.ic(DPP, 'CAM')[0] < 0 < A.ic(DPP, 'CAM')[1], DPP

# municipales de mayo de 2023 ganadas por la mínima (PP contra PSOE)
em = json.load(open(RAIZ / 'generales-2026/data/e/M2023.json'))
mjc = json.load(open(RAIZ / 'generales-2026/data/municipios.json'))['cod']
MM = pd.DataFrame({k[6:]: np.array(em[k], float) for k in em if k not in ('M2023_gana',)}, index=mjc)
m = df[df.el >= 1000].join(MM.add_prefix('m_'))
otros = m[[c for c in m.columns if c.startswith('m_') and c not in ('m_PP', 'm_PSOE', 'm_part', 'm_censo')]].max(axis=1)
m = m[m[['m_PP', 'm_PSOE']].min(axis=1) > otros].copy()
m['mg'] = 100 * (m.m_PP - m.m_PSOE)
m['y'] = m.dpp - m.dps


def rd(x, y, h):
    x = x[x.mg.abs() < h]
    t = (x.mg > 0).astype(float).values; mm = x.mg.values
    X = np.column_stack([np.ones(len(x)), t, mm, mm * t]); w = 1 - np.abs(mm) / h
    sw = np.sqrt(w); yy = x[y].values
    b, *_ = np.linalg.lstsq(X * sw[:, None], yy * sw, rcond=None)
    e = (yy - X @ b) * sw; Xw = X * sw[:, None]; XtX = np.linalg.pinv(Xw.T @ Xw)
    V = XtX @ (Xw * e[:, None]).T @ (Xw * e[:, None]) @ XtX * len(x) / (len(x) - 4)
    return float(b[1]), float(np.sqrt(V[1, 1])), len(x), int((x.mg > 0).sum())


RD10 = rd(m, 'y', 10); RD5 = rd(m, 'y', 5); RD15 = rd(m, 'y', 15)
RDP = rd(m, 'dpp', 10); RDS = rd(m, 'dps', 10)
N_RD = len(m)
for r in (RD5, RD10, RD15):
    assert abs(r[0]) < 1.96 * r[1], r

# ---------------------------------------------------------------- gráficos
orden = ['PPS', 'PPV', 'PSO', 'OTR']
colpp = lambda v: 'var(--pp)' if v >= 0 else 'var(--otros)'
g_bruto = figura('Sin ajustar, el PP baja donde preside y sube donde no',
                 'Cambio del voto al PP entre 2023 y el 29N, en puntos sobre los votos válidos, según quién preside la comunidad; en gris, donde baja',
                 barras([(GN[g], abs(d23(GR[g]['PP'])), colpp(d23(GR[g]['PP'])), sg(d23(GR[g]['PP']))) for g in orden] +
                        [('Preside el PSOE, sin Cataluña', abs(d23(PSO_SIN['PP'])), colpp(d23(PSO_SIN['PP'])), sg(d23(PSO_SIN['PP']))),
                         ('Cataluña y País Vasco', abs(d23(CATPV['PP'])), colpp(d23(CATPV['PP'])), sg(d23(CATPV['PP'])))],
                        3.6, 'Cambio del PP según quién preside', W=420, ml=200),
                 'Fuente: Ministerio del Interior, sin voto exterior. PP sin Vox: Madrid, Galicia, C. Valenciana, Murcia, Baleares, Cantabria y La Rioja. Con Vox: Andalucía, Aragón, Castilla y León y Extremadura. PSOE: Castilla-La Mancha, Asturias, Navarra y Cataluña. PNV o CC: País Vasco y Canarias (en Canarias gobierna el PP como socio de CC). Sin Ceuta ni Melilla. Barras en valor absoluto. Cálculo propio.',
                 tabla=(['Comunidad', 'Gobierno', 'PP 2023', 'PP 29N', 'Cambio PP', 'PSOE 2023', 'PSOE 29N', 'Cambio PSOE'],
                        [[NOMC[k], GOBC.get(k, GN[df[df.ccaa == k].gob.iloc[0]]), p(CC[k]['PP'][1]), p(CC[k]['PP'][2]), sg(d23(CC[k]['PP'])),
                          p(CC[k]['PSOE'][1]), p(CC[k]['PSOE'][2]), sg(d23(CC[k]['PSOE']))] for k in sorted(CC, key=lambda k: d23(CC[k]['PP']))]))
g_int = figura('Con municipios comparables, la diferencia del PP desaparece',
               'Cuántos puntos más sube (o menos baja) el PP donde no preside que donde preside. El punto es la estimación; la raya, el margen del 95 %',
               A.intervalos([('Sin ajustar', *PR0['NOPP'], 'a'), ('… con los controles', *PR1['NOPP'], 'a'),
                             ('Sin Cataluña ni País Vasco', *PR2['NOPP'], 'b'), ('… y con los controles', *PR3['NOPP'], 'b')],
                            'Diferencia del PP donde no preside', lo=-1.5, hi=4.5, ml=230, color='var(--pp)'),
               f'Regresión por municipio (1.000 electores o más), ponderada por electores, con errores agrupados por provincia. Controles: voto al PP en 2023, % con estudios superiores, renta por unidad de consumo y electores (en logaritmo). Fuente: Interior e INE. Cálculo propio.')


def pares3(filas, etiqueta, col, W=420, ml=150):
    return barras([(f'{nm}: {et}', v, col if i % 3 == 2 else f'color-mix(in srgb,{col} {35 + 25 * (i % 3)}%,var(--bg))', p(v) + ' %')
                   for i, (nm, et, v) in enumerate(filas)], 45, etiqueta, W=W, ml=ml, alto=20)


g_antes = figura('Donde el PP llegó al gobierno en 2023, su voto se movió igual que donde siguió el PSOE',
                 'Voto al PP (en 2019, PP y Ciudadanos) y al PSOE en las generales, en %. Las seis comunidades que pasaron al PP en 2023 y las tres donde siguió gobernando el PSOE',
                 pares3([(nm, et, v) for nm, gg in (('Pasaron al PP', CAM), ('Siguió el PSOE', SIG)) for et, v in zip(('2019', '2023', '29N'), gg['PP'])],
                        'Voto al PP antes y después del cambio de gobierno', 'var(--pp)', ml=170),
                 'Pasaron al PP: Aragón, Baleares, C. Valenciana, Extremadura, La Rioja y Cantabria. Siguió el PSOE: Asturias, Castilla-La Mancha y Navarra. Fuente: Interior, sin voto exterior. Cálculo propio.',
                 tabla=(['Grupo', 'Partido', 'Nov. 2019', 'Jul. 2023', '29N'],
                        [[nm, k + (' (+ Cs en 2019)' if k == 'PP' else ''), *(p(v) + ' %' for v in gg[k])] for nm, gg in (('Pasaron al PP', CAM), ('Siguió el PSOE', SIG)) for k in ('PP', 'PSOE')]))
g_rd = figura('En los ayuntamientos, ganar por la mínima tampoco cambia nada',
              f'Diferencia en el cambio de PP y PSOE en las generales (2023-29N) donde el PP ganó las municipales de 2023 al PSOE por menos de 10, 5 o 15 puntos, frente a donde las perdió por lo mismo',
              A.intervalos([('Margen de 10 puntos', RD10[0], RD10[1], 'a'), ('Margen de 5 puntos', RD5[0], RD5[1], 'a'), ('Margen de 15 puntos', RD15[0], RD15[1], 'a')],
                           'Efecto de ganar las municipales por poco', lo=-4, hi=3, ml=170, color='var(--pp)'),
              f'Regresión en discontinuidad sobre la ventaja del PP sobre el PSOE en las municipales de mayo de 2023, en los {n(N_RD)} municipios de 1.000 electores o más donde fueron los dos más votados. Ganar las municipales no siempre da la alcaldía. Fuente: Interior. Cálculo propio.')

# ---------------------------------------------------------------- texto
CAT, PV = CC['cataluna'], CC['pais-vasco']
PR1_B, PR3_LO, PR3_HI, SIG_PP_D, CAM_PP_D = PR1['NOPP'][0], A.ic(PR3, 'NOPP')[0], A.ic(PR3, 'NOPP')[1], d23(SIG['PP']), d23(CAM['PP'])   # para la verificación
cuerpo = f'''
<p data-tipo="dato">En las once comunidades que preside, con Vox en el gobierno o sin él, el PP bajó el 29N {p(abs(PP_G))} puntos sobre las generales de 2023. En las seis que presiden otros partidos, subió {p(PP_NG)}. A primera vista, gobernar desgasta. Pero la subida está en Cataluña y el País Vasco, donde el PP partía de mínimos y sube {p(d23(CATPV["PP"]))} puntos. En las otras cuatro que no preside, Castilla-La Mancha, Asturias, Navarra y Canarias, el PP también baja, {p(abs(PP_NGS))} puntos, algo más que donde preside.</p>
<p data-tipo="patron">Comparando municipios con el mismo voto previo al PP, la misma renta, los mismos estudios y el mismo tamaño, la diferencia entre donde preside y donde no es de {sg(PR1["NOPP"][0])} puntos, dentro del margen de error. Y en las seis comunidades que pasaron del PSOE al PP en 2023, el voto al PP se movió igual que en las tres donde siguió el PSOE. Con estos datos, gobernar no se asocia a un castigo ni a un premio para el PP.</p>
<div class="resumen"><b>En corto</b><ul>
<li>PP donde preside: {sg(PP_G)} puntos. Donde no: {sg(PP_NG)}; sin Cataluña ni País Vasco, {sg(PP_NGS)}.</li>
<li>Con controles, la diferencia es de {sg(PR1["NOPP"][0])} puntos (de {sg(A.ic(PR1, "NOPP")[0])} a {sg(A.ic(PR1, "NOPP")[1])}).</li>
<li>Donde el PP llegó al gobierno en 2023: {p(CAM["PP"][1])} % en 2023 y {p(CAM["PP"][2])} % el 29N. Donde siguió el PSOE: {p(SIG["PP"][1])} % y {p(SIG["PP"][2])} %.</li>
<li>El PSOE pierde {p(-d23(GR["PSO"]["PSOE"]))} puntos donde preside, por Cataluña ({sg(d23(CAT["PSOE"]))}); en Castilla-La Mancha, Asturias y Navarra, {sg(d23(PSO_SIN["PSOE"]))}, frente a {sg(d23(NOPSO["PSOE"]))} donde no preside.</li>
<li>En los ayuntamientos, ganar las municipales de 2023 por la mínima no cambia el voto de PP y PSOE en las generales: {sg(RD10[0])} puntos (±{p(1.96 * RD10[1])}).</li>
</ul></div>
{g_bruto}
<h2>Quién preside dónde</h2>
<p data-tipo="contexto">Aquí cuenta quién preside cada comunidad, porque hay gobiernos de coalición: en Canarias, el PP gobierna como socio de Coalición Canaria, y en el País Vasco, el PSE como socio del PNV. De las diecisiete comunidades, el PP preside once: siete sin Vox en el gobierno, Madrid, Galicia, la Comunitat Valenciana, la Región de Murcia, Baleares, Cantabria y La Rioja, y cuatro con Vox, Andalucía, Aragón, Castilla y León y Extremadura, tras las autonómicas de 2025 y 2026 (<a href="{INFOBAE_GOB}">Infobae</a>). El PSOE preside Castilla-La Mancha, Asturias y Navarra, y Cataluña con Salvador Illa desde agosto de 2024. El PNV preside el País Vasco, y Coalición Canaria, Canarias.</p>
<p data-tipo="contexto">Seis de esas comunidades cambiaron de manos en 2023: Aragón, Baleares, la Comunitat Valenciana, Extremadura, La Rioja y Cantabria pasaron a tener presidente del PP: Jorge Azcón, Marga Prohens, Carlos Mazón, María Guardiola, Gonzalo Capellán y María José Sáenz de Buruaga, «los seis nuevos rostros clave en la política territorial de los populares», según <a href="{BARONES}">Vozpópuli</a> (las claves de aquel 28M, en <a href="{MALDITA}">Maldita</a>). Eso permite comparar cada comunidad consigo misma, antes y después de que gobernara el PP.</p>
<h2>Cataluña y el País Vasco</h2>
<p data-tipo="dato">En Cataluña, el PP pasó del {p(CAT["PP"][1])} % al {p(CAT["PP"][2])} %, y en el País Vasco, del {p(PV["PP"][1])} % al {p(PV["PP"][2])} %. Son las dos comunidades donde el PP es más débil y donde más sube. Juntas suman el {n(PCT_CATPV, 0)} % de los electores de las comunidades que no preside el PP, y arrastran la media.</p>
<p data-tipo="patron">Al quitarlas, el PP baja {p(abs(PP_NGS))} puntos donde no preside, frente a {p(abs(PP_G))} donde preside. Municipio a municipio y con los mismos controles, sin esas dos comunidades, la diferencia es de {sg(PR3["NOPP"][0])} puntos, con un margen de {sg(A.ic(PR3, "NOPP")[0])} a {sg(A.ic(PR3, "NOPP")[1])}.</p>
{g_int}
<h2>Antes y después de gobernar</h2>
<p data-tipo="patron">La prueba más directa es mirar las seis comunidades que pasaron al PP en 2023 y compararlas con las tres donde el PSOE siguió en el gobierno. En las seis, el PP (con Ciudadanos en 2019, que absorbió después) pasó del {p(CAM["PP"][0])} % de noviembre de 2019 al {p(CAM["PP"][1])} % de 2023, en la oposición, y al {p(CAM["PP"][2])} % del 29N, ya gobernando. En las tres del PSOE: del {p(SIG["PP"][0])} % al {p(SIG["PP"][1])} % y al {p(SIG["PP"][2])} %. Los dos grupos bajan lo mismo el 29N: {sg(d23(CAM["PP"]))} y {sg(d23(SIG["PP"]))}.</p>
<p data-tipo="patron">Municipio a municipio, el cambio de tendencia del PP tras llegar al gobierno difiere en {sg(DPP["CAM"][0])} puntos del de las comunidades donde siguió el PSOE, con un margen de {sg(A.ic(DPP, "CAM")[0])} a {sg(A.ic(DPP, "CAM")[1])}.</p>
{g_antes}
<p data-tipo="patron">El PSOE dibuja otra curva. Donde perdió el gobierno en 2023 había subido más entre 2019 y 2023 (del {p(CAM["PSOE"][0])} % al {p(CAM["PSOE"][1])} %) y bajó más el 29N, hasta el {p(CAM["PSOE"][2])} %. Donde lo conservó, pasó del {p(SIG["PSOE"][0])} % al {p(SIG["PSOE"][1])} % y al {p(SIG["PSOE"][2])} %. Frente a 2019, los dos grupos quedan casi igual: {sg(CAM["PSOE"][2] - CAM["PSOE"][0])} y {sg(SIG["PSOE"][2] - SIG["PSOE"][0])} puntos.</p>
<h2>El PSOE, en sus comunidades</h2>
<p data-tipo="dato">El PSOE bajó el 29N {p(-d23(GR["PSO"]["PSOE"]))} puntos en las cuatro comunidades que preside y {p(-d23(NOPSO["PSOE"]))} en el resto. La diferencia la marca Cataluña, donde Salvador Illa preside la Generalitat y el PSC pasó del {p(CAT["PSOE"][1])} % de 2023, su mejor resultado en unas generales desde 2008, al {p(CAT["PSOE"][2])} %. En Castilla-La Mancha, Asturias y Navarra juntas, el PSOE solo pierde {p(-d23(PSO_SIN["PSOE"]))} puntos: {", ".join(f"{NOMC[k]} {sg(d23(CC[k]['PSOE']))}" for k in ('castilla-la-mancha', 'asturias', 'navarra'))}.</p>
<p data-tipo="patron">Con los mismos controles y sin Cataluña, el PSOE baja {p(SR2["PSO"][0])} puntos menos donde preside que donde no (margen de {sg(A.ic(SR2, "PSO")[0])} a {sg(A.ic(SR2, "PSO")[1])}). Que aguante mejor en Castilla-La Mancha, Asturias y Navarra no prueba que sea por gobernar: son también comunidades donde el PSOE es fuerte desde hace décadas, y con tres no se puede separar una cosa de otra.</p>
<h2>En los ayuntamientos</h2>
<p data-tipo="patron">Los ayuntamientos permiten una comparación casi de laboratorio. En las municipales de mayo de 2023 hubo cientos de municipios donde el PP y el PSOE quedaron a pocos puntos. Un pueblo donde el PP ganó por dos puntos y otro donde perdió por dos son muy parecidos; lo que los separa es quién ganó. Si gobernar el ayuntamiento desgastara o premiara, se vería en las generales siguientes.</p>
<p data-tipo="patron">No se ve. En los {n(RD10[2])} municipios donde la diferencia entre PP y PSOE fue de menos de 10 puntos, que el PP ganara o perdiera no cambia cómo se movió el voto de los dos entre 2023 y el 29N: {sg(RD10[0])} puntos, con un margen de ±{p(1.96 * RD10[1])}. Con márgenes de 5 y 15 puntos, igual: las tres estimaciones apuntan a cerca de un punto menos para el partido que ganó, pero ninguna se distingue de cero.</p>
{g_rd}
<h2>Lo que no se puede decir</h2>
<p data-tipo="patron">Con diecisiete comunidades, cada una con su historia, ningún cálculo separa del todo el efecto de gobernar del de la región. Lo que muestran estos datos es que la diferencia que se ve a primera vista desaparece al comparar lo comparable. Son datos por municipio, no por persona. Las generales se votan en clave nacional, y en las autonómicas de 2027 el resultado puede ser otro. Ganar las municipales no siempre da la alcaldía: en algunos municipios gobierna quien quedó segundo.</p>
<p data-tipo="contexto">Lo mismo pasa con Vox: {L("vox-gobierna-ayuntamientos-29n", "no sube más donde gobierna")}, ni en los ayuntamientos ni en las comunidades.</p>
'''
preguntas = [
    ('¿Ha perdido votos el PP donde gobierna?', f'Bajó {p(abs(PP_G))} puntos el 29N en las once comunidades que preside y subió {p(PP_NG)} en el resto, pero la subida es de Cataluña y el País Vasco; sin ellas, también baja donde no preside, {p(abs(PP_NGS))} puntos. Con controles, es de {sg(PR1["NOPP"][0])} puntos, dentro del margen de error.'),
    ('¿Y el PSOE donde preside?', f'Bajó {p(-d23(GR["PSO"]["PSOE"]))} puntos, por Cataluña. En Castilla-La Mancha, Asturias y Navarra, {sg(d23(PSO_SIN["PSOE"]))}, menos que en el resto.'),
    ('¿Desgasta gobernar un ayuntamiento?', f'En los municipios donde PP y PSOE quedaron a menos de 10 puntos en 2023, ganar no cambió el voto de los dos en las generales: {sg(RD10[0])} puntos (±{p(1.96 * RD10[1])}).'),
]
enlaces = (f'{L("vox-gobierna-ayuntamientos-29n", "Vox no sube más donde gobierna")} · {L("ccaa-gobierno-pp-vox-voto-elecciones-generales-29n", "Las comunidades de PP y Vox, el 29N")} · '
           f'<a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026</a>')
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N, resultados por mesa de 2023 y por municipio de noviembre de 2019 y de las municipales de 2023, sin voto exterior; '
        'INE (renta del Atlas de Renta, estudios superiores del Censo 2021). En 2023, el PP de Navarra suma UPN; en 2019, el PP suma Ciudadanos. Con Santa Cruz de Tenerife; sin Ceuta ni Melilla. Cuenta quién preside cada comunidad. '
        'Regresiones: MCO ponderado por electores, municipios de 1.000 electores o más, errores agrupados por provincia; discontinuidad: lineal a cada lado, núcleo triangular, errores robustos. '
        'Script: actualidad/src/resumenes/desgaste_gobernar_29n.py.')
TITULO = f'El PP no pierde más donde preside: si el 29N baja allí y sube donde no, es por Cataluña y el País Vasco'
DEK = (f'Sin esas dos comunidades, el PP baja {p(abs(PP_NGS))} puntos donde no preside y {p(abs(PP_G))} donde preside. Donde llegó al gobierno en 2023, su voto se movió igual que donde siguió el PSOE. '
       f'Y en los ayuntamientos ganados por la mínima, tampoco hay diferencia.')
pieza(SLUG, '¿Desgasta gobernar?', TITULO, DEK, '2 de diciembre de 2026', cuerpo, preguntas, enlaces, foot)
print(TITULO); print(DEK)
print('PPG', PPG, 'NOPP', NOPP, 'NOPP_SIN', NOPP_SIN, 'CATPV', CATPV)
print('PR', PR0['NOPP'], PR1['NOPP'], PR2['NOPP'], PR3['NOPP']); print('SR', SR0['PSO'], SR1['PSO'], SR2['PSO'])
print('CAM', CAM, 'SIG', SIG, 'DPP', DPP['CAM'], 'DPS', DPS['CAM'], 'DPS19', DPS19['CAM']); print('RD', RD5, RD10, RD15, RDP, RDS, N_RD)
print({g: {k: tuple(round(v, 1) for v in GR[g][k]) for k in GR[g]} for g in GR}, 'PSO_SIN', PSO_SIN, 'NOPSO', NOPSO)
