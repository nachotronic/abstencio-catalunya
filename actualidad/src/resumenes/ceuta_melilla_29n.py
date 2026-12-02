"""Ceuta y Melilla, mesa a mesa (Nacho, 2-12-2026 8:15: «Hacemos un tema de Ceuta? Con lo que varios medios dicen que puede haber
fraude, comparación con otros comicios mesa por mesa […] resultados mesa por mesa y un mapa en detalle»; 8:00, pieza conjunta
de Ceuta y Melilla; titular y hallazgos aprobados a las 9:23).

Datos (los prepara ceuta_melilla_prep_29n.py):
  datos/ceuta_melilla_29n_mesas.csv     una fila por mesa: escrutinio provisional del 29N y avances de las 14.00 y las 18.00
                                        (ficheros de mesa de Interior que leyó el Worker), con 2023 y 2019 por mesa (pollspaindata)
  datos/ceuta_melilla_29n_avances.json  votantes al avance de las 18.00 y al final, 2019, 2023 y 2026; España incluida
  datos/ceuta_melilla_29n_secciones.json  geometría y votos de cada sección, 29N y 23J
  datos/ceuta_melilla_29n_sociodemo.csv   renta, paro, universitarios y nacidos en África por sección (Nacho, 9:59: «Sí, por favor»)
Todo sin el voto exterior. Porcentajes de partido sobre voto válido (candidaturas + blancos).
Uso, desde la raíz: python3 actualidad/src/resumenes/ceuta_melilla_29n.py
"""
import json
import math

import pandas as pd

from comun import BASE, POP_ESTILO, POP_JS, RAIZ, esc, figura, n, pares, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
r1 = lambda v: float(p(v).replace('.', '').replace(',', '.').replace('−', '-'))   # la cifra tal como se ve
dif = lambda a, b: r1(a) - r1(b)   # diferencia de dos cifras mostradas: cuadra con lo que lee el lector
SLUG = 'ceuta-melilla-participacion-mesa-a-mesa-29n'
D_ = RAIZ / 'actualidad/src/resumenes/datos'
CIU = {'51': 'Ceuta', '52': 'Melilla'}
COLP = {'PP': '#1d84ce', 'PSOE': '#e30613', 'Vox': '#5ac035', 'VOX': '#5ac035', 'SALF': '#c0392b', 'Podemos (Paz, Casa y Trabajo)': '#5a3c8f',
        'Frente Obrero': '#c62828', 'Coalición por Melilla': '#3f9a5a', 'Sumar': '#a2275f'}
EMPATE = '#8a8a8a'

# ---------------------------------------------------------------- datos
X = pd.read_csv(D_ / 'ceuta_melilla_29n_mesas.csv', dtype={'prov': str, 'mesa': str})
AV = json.loads((D_ / 'ceuta_melilla_29n_avances.json').read_text())
SEC = json.loads((D_ / 'ceuta_melilla_29n_secciones.json').read_text())
SOC = pd.read_csv(D_ / 'ceuta_melilla_29n_sociodemo.csv', dtype={'tract_code': str}).set_index('tract_code')
X['validos'] = X.votantes - X.nulos
X['part'] = 100 * X.votantes / X.censo
X['part23'] = 100 * X.votantes23 / X.censo23
X['part19'] = 100 * X.votantes19 / X.censo19
X['comp'] = (X.censo23 / X.censo).between(1 / 1.15, 1.15)   # misma mesa (distrito, sección y letra) y censo parecido
X['dpart'] = X.part - X.part23
for f, c in (('PP', 'v_PP'), ('PSOE', 'v_PSOE'), ('VOX', 'v_VOX')):
    X[f + '%'] = 100 * X[c] / X.validos
    X[f + '23%'] = 100 * X[f + '23'] / X.validos23
    X['d' + f] = X[f + '%'] - X[f + '23%']
X['dist'] = X.mesa.str[:2]

T = {}   # totales por ciudad
for pr in CIU:
    m = X[X.prov == pr]
    s = SEC[pr]
    t = {'censo': sum(x['censo'] for x in s), 'vot': sum(x['vot'] for x in s), 'val': sum(x['val'] for x in s)}
    assert t['vot'] == int(m.votantes.sum()) == AV['2026_11'][pr]['votantes']   # secciones = suma de mesas
    t['censo23'], t['vot23'] = AV['2023_07'][pr]['censo'], AV['2023_07'][pr]['votantes']
    t['part'], t['part23'] = 100 * t['vot'] / t['censo'], 100 * t['vot23'] / t['censo23']
    t['mesas'], t['comp'] = len(m), int(m.comp.sum())
    mc = m[m.comp]
    t['dmin'], t['dmed'], t['dmax'] = mc.dpart.min(), mc.dpart.median(), mc.dpart.max()
    t['suben'] = int((mc.dpart > 0).sum())
    v = lambda k: sum(x['v'].get(k, 0) for x in s)
    t['PP'], t['PSOE'], t['VOX'] = v('PP'), v('PSOE'), v('Vox')
    t['PP%'], t['PSOE%'], t['VOX%'] = (100 * t[k] / t['val'] for k in ('PP', 'PSOE', 'VOX'))
    T[pr] = t
CE, ME = T['51'], T['52']

# España (sin voto exterior): votantes y avance de las 18.00 por sección; 2023 por mesa
ES26, ES23 = AV['2026_11']['es'], AV['2023_07']['es']
ES_PART26 = ES26['part']   # suma de todas las secciones del 29N (copia del Worker)
TARDE = {y: {k: 100 * (1 - AV[y][k]['av18'] / AV[y][k]['votantes']) for k in ('51', '52', 'es')} for y in ('2023_07', '2026_11')}
# voto por correo admitido por Correos (destino Ceuta y Melilla), notas de Correos recogidas por la prensa
CORREO = {'51': {'2023_07': 5262, '2026_11': 3041}, '52': {'2023_07': 5102, '2026_11': 3408}, 'es': {'2023_07': 2471932, '2026_11': 1012033}}
PCOR = {y: {k: 100 * CORREO[k][y] / AV[y][k]['votantes'] for k in CORREO} for y in ('2023_07', '2026_11')}
SINCOR = {y: {k: TARDE[y][k] - PCOR[y][k] for k in CORREO} for y in PCOR}
assert round(TARDE['2026_11']['52'], 1) == 20.3 and AV['2026_11']['52']['av18'] == 32155

# Melilla por distritos: 2019, 2023 y 2026 (mesas con el mismo código los tres años)
def por_distrito(pr, desde=None):
    m = X[(X.prov == pr)]
    g = m.groupby('dist')
    out = pd.DataFrame({'censo': g.censo.sum(), 'vot': g.votantes.sum(), 'PSOE': g.v_PSOE.sum(), 'PP': g.v_PP.sum(), 'val': g.validos.sum()})
    m3 = m[m.comp & m.censo19.notna()]
    g3 = m3.groupby('dist')
    out['part'] = 100 * out.vot / out.censo
    out['part23'] = 100 * g3.votantes23.sum() / g3.censo23.sum()
    out['part19'] = 100 * g3.votantes19.sum() / g3.censo19.sum()
    out['PSOE%'] = 100 * out.PSOE / out.val
    out['PSOE23%'] = 100 * g3.PSOE23.sum() / g3.validos23.sum()
    out['PP%'] = 100 * out.PP / out.val
    return out


DM, DC = por_distrito('52'), por_distrito('51')
PER = X[(X.prov == '52') & X.dist.isin(['04', '05'])]
PERc = PER[PER.comp]
PER_P = {'part': 100 * PER.votantes.sum() / PER.censo.sum(), 'part23': 100 * PERc.votantes23.sum() / PERc.censo23.sum(),
         'part19': 100 * PERc.votantes19.sum() / PERc.censo19.sum(), 'psoe': 100 * PER.v_PSOE.sum() / PER.validos.sum(),
         'psoe23': 100 * PERc.PSOE23.sum() / PERc.validos23.sum(), 'censo': int(PER.censo.sum()), 'vot': int(PER.votantes.sum()),
         'vot23': int(PERc.votantes23.sum()), 'mesas': len(PER)}
CEN = X[(X.prov == '52') & ~X.dist.isin(['04', '05'])]
CENc = CEN[CEN.comp]
CEN_P = {'psoe': 100 * CEN.v_PSOE.sum() / CEN.validos.sum(), 'psoe23': 100 * CENc.PSOE23.sum() / CENc.validos23.sum(),
         'part': 100 * CEN.votantes.sum() / CEN.censo.sum(), 'part23': 100 * CENc.votantes23.sum() / CENc.censo23.sum()}
MEc = X[(X.prov == '52') & X.comp]
SUBE_PSOE = int((MEc.dPSOE > 0).sum())
BAJA_PP = int((MEc.dPP < 0).sum())
DPSOE_MIN = MEc.dPSOE.min()
# votos que suma la periferia de Melilla (distritos 4 y 5) al total de votantes
SUMA_PER = PER_P['vot'] - PERc.votantes23.sum()
SUMA_ME = ME['vot'] - ME['vot23']

# 2019 en Melilla: PSOE y Coalición por Melilla (secciones, generales-2026/descargas)
LG = pd.read_csv(RAIZ / 'generales-2026/descargas/resultados_secciones_largo.csv', dtype={'tract_code': str, 'mun_code': str})
LG = LG[LG.mun_code.isin(['51001', '52001'])]
M19 = LG[(LG.mun_code == '52001') & (LG.eleccion == '2019_11')][['censo', 'votantes', 'PSOE', 'PP', 'CPM']].sum()
M23 = LG[(LG.mun_code == '52001') & (LG.eleccion == '2023_07')][['censo', 'votantes', 'PSOE', 'PP']].sum()
CPM23 = 1279   # datos/regionalistas_ceuta_melilla_2019_2023.csv (mapa_ceuta_melilla.py)
assert int(M19.CPM) == 8927 and int(M19.PSOE) == 5042
HIST = {c: (100 * LG[LG.mun_code == c].groupby('eleccion').votantes.sum() / LG[LG.mun_code == c].groupby('eleccion').censo.sum()).round(1).to_dict() for c in ('51001', '52001')}

# Ceuta: la mesa con el cambio más brusco
CEc = X[(X.prov == '51') & X.comp]
BR = CEc.sort_values('dPP', ascending=False).iloc[0]
CE_PERI = X[(X.prov == '51') & (X.dist == '06')]
CE_PERIc = CE_PERI[CE_PERI.comp]
CE6 = {'part': 100 * CE_PERI.votantes.sum() / CE_PERI.censo.sum(), 'part23': 100 * CE_PERIc.votantes23.sum() / CE_PERIc.censo23.sum(),
       'psoe': 100 * CE_PERI.v_PSOE.sum() / CE_PERI.validos.sum()}
CE1 = X[(X.prov == '51') & (X.dist == '01')]
CE1c = CE1[CE1.comp]
CE1P = {'part': 100 * CE1.votantes.sum() / CE1.censo.sum(), 'part23': 100 * CE1c.votantes23.sum() / CE1c.censo23.sum()}
AVMAL = X[X.av18 > X.votantes]   # mesas cuyo avance de las 18.00 da más votantes que el escrutinio: error de transmisión


# ---------------------------------------------------------------- gráficos
def nombre_mesa(m):
    return f'Distrito {int(m[:2])}, sección {int(m[2:5])}, mesa {m[5]}'


def pop_mesa(r):
    filas = []
    for f, c, nom in (('PP', 'v_PP', 'PP'), ('PSOE', 'v_PSOE', 'PSOE'), ('VOX', 'v_VOX', 'Vox')):
        d = f'{"+" if r["d" + f] >= 0 else "−"}{p(abs(r["d" + f]))}' if r.comp else ''
        filas.append(f'<tr><td><i style="background:{COLP[nom]}"></i>{nom}</td><td class="n">{n(r[c])}</td><td class="n">{p(r[f + "%"])} %</td><td class="n s">{d}</td></tr>')
    pa = f'{p(r.part)} %' + (f' (2023: {p(r.part23)} %)' if r.comp else '')
    return (f'<b>{nombre_mesa(r.mesa)}</b><br>{n(r.censo)} electores · votó el {pa}'
            f'<table>{"".join(filas)}</table>' + ('' if r.comp else 'Sin comparación con 2023: cambió la mesa o su censo'))


POP = {'mesa': {}, 'sec': {}}


def dispersion(pr):
    m = X[(X.prov == pr) & X.comp]
    W, H, ml, mb, mt = 640, 400, 46, 36, 10
    x0, x1, y0, y1 = 15, 90, 15, 90
    sx = lambda v: ml + (v - x0) / (x1 - x0) * (W - ml - 12)
    sy = lambda v: mt + (y1 - v) / (y1 - y0) * (H - mt - mb)
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(f"Participación de cada mesa de {CIU[pr]} en 2023 y el 29N")}">']
    for v in range(20, 91, 10):
        o.append(f'<line x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="{mt}" y2="{H - mb}" stroke="var(--grid)"/><text x="{sx(v):.1f}" y="{H - mb + 16}" text-anchor="middle">{v} %</text>')
        o.append(f'<line x1="{ml}" x2="{W - 12}" y1="{sy(v):.1f}" y2="{sy(v):.1f}" stroke="var(--grid)"/><text x="{ml - 6}" y="{sy(v) + 4:.1f}" text-anchor="end">{v} %</text>')
    o.append(f'<line x1="{sx(x0):.1f}" y1="{sy(x0):.1f}" x2="{sx(x1):.1f}" y2="{sy(x1):.1f}" stroke="var(--fg)" stroke-dasharray="3 3"/>'
             f'<text x="{sx(80):.1f}" y="{sy(80) + 16:.1f}" text-anchor="middle" class="lab">igual que en 2023</text>')
    o.append(f'<text x="{W - 12}" y="{H - 4}" text-anchor="end">Participación en 2023 →</text><text x="{ml + 4}" y="{mt + 12}" class="lab">↑ el 29N</text>')
    for _, r in m.iterrows():
        g = 'PP' if r.v_PP > r.v_PSOE and r.v_PP > r.v_VOX else 'PSOE' if r.v_PSOE > r.v_PP and r.v_PSOE > r.v_VOX else 'Vox' if r.v_VOX > max(r.v_PP, r.v_PSOE) else None
        k = pr + r.mesa
        POP['mesa'][k] = pop_mesa(r)
        o.append(f'<circle data-k="{k}" cx="{sx(r.part23):.1f}" cy="{sy(r.part):.1f}" r="{3 + math.sqrt(r.censo) / 9:.1f}" fill="{COLP.get(g, EMPATE)}" fill-opacity=".75" stroke="var(--bg)" stroke-width=".8"/>')
    o.append('</svg>')
    return ''.join(o)


def g_disp(pr):
    t = T[pr]
    return figura(f'{CIU[pr]}: todas las mesas votaron más que en 2023',
                  f'Cada punto es una mesa: participación en 2023 (horizontal) y el 29N (vertical). Por encima de la línea, subió. Color: el partido más votado el 29N. Toca un punto para ver sus votos',
                  f'<div data-pop="mesa">{dispersion(pr)}</div>',
                  f'Fuente: Ministerio del Interior, escrutinio provisional por mesa del 29N y resultados por mesa de 2023 (vía pollspaindata). Sin voto exterior. '
                  f'{t["comp"]} de {t["mesas"]} mesas, las que mantienen distrito, sección, letra y un censo parecido (±15 %). El tamaño del punto, según los electores.',
                  [('PP', COLP['PP']), ('PSOE', COLP['PSOE']), ('Vox', COLP['Vox'])])


def caja(pr):
    xs = [q[0] for s in SEC[pr] for r in s['rings'] for q in r]
    ys = [q[1] for s in SEC[pr] for r in s['rings'] for q in r]
    return min(xs), max(xs), min(ys), max(ys)


def mezcla(hexa, t):
    h = [int(hexa[i:i + 2], 16) for i in (1, 3, 5)]
    b = (243, 239, 230)
    return '#' + ''.join(f'{round(b[i] + (h[i] - b[i]) * t):02x}' for i in range(3))


def pop_sec(pr, s):
    val, v26 = s['val'], s['v']
    filas = []
    for nom, x in sorted(v26.items(), key=lambda t: -t[1]):
        d = ''
        if s['comp'] and s['val23']:
            x0 = s['v23'].get(nom)
            if x0 is not None or nom in ('PP', 'PSOE', 'Vox'):
                x0 = x0 or 0
                dp, dv = 100 * (x / val - x0 / s['val23']), x - x0
                d = f'{"+" if dp >= 0 else "−"}{p(abs(dp))} · {"+" if dv >= 0 else "−"}{n(abs(dv))}'
        filas.append(f'<tr><td><i style="background:{COLP.get(nom, "#999")}"></i>{nom}</td><td class="n">{n(x)}</td><td class="n">{p(100 * x / val)} %</td><td class="n s">{d}</td></tr>')
    if s['comp']:
        for nom, x0 in s['v23'].items():
            if nom not in v26 and x0 >= 20:
                filas.append(f'<tr><td class="s">{nom} (2023, no se presentó)</td><td class="n s">{n(x0)}</td><td class="n s">{p(100 * x0 / s["val23"])} %</td><td></td></tr>')
    part = 100 * s['vot'] / s['censo']
    pa = f'votó el {p(part)} %'
    if s['comp']:
        pa += f' (2023: {p(100 * s["vot23"] / s["censo23"])} %'
        pa += f'; nov. 2019: {p(100 * s["part19"])} %)' if s['part19'] else ')'
    c = s['c']
    soc = ''
    if c in SOC.index:
        q = SOC.loc[c]
        soc = (f'<br>Renta media: {n(q.renta_uc)} € por unidad de consumo<br>Paro: {p(100 * q.paro)} % · universitarios: {p(100 * q.est_superior)} %'
               f'<br>Nacidos en África: {p(100 * q.nac_africa)} %')
    return (f'<b>{CIU[pr]}, distrito {int(c[5:7])}, sección {int(c[7:])}</b><br>{n(s["censo"])} electores · {pa}{soc}'
            f'<table><tr><td></td><td class="n s">votos</td><td class="n s">%</td><td class="n s">desde 2023<br>pt · votos</td></tr>{"".join(filas)}</table>'
            + ('' if s['comp'] else 'Sección con otros límites o censo que en 2023: sin comparación'))


def secs_soc(pr):
    """Secciones comparables con 2023 y con datos de renta: participación, cambio y voto al PSOE."""
    r = []
    for s in SEC[pr]:
        if s['comp'] and s['c'] in SOC.index:
            q = SOC.loc[s['c']]
            r.append(dict(c=s['c'], censo=s['censo'], vot=s['vot'], censo23=s['censo23'], vot23=s['vot23'], val=s['val'], psoe=s['v'].get('PSOE', 0),
                          renta=q.renta_uc, paro=q.paro, est=q.est_superior, afr=q.nac_africa, s=s,
                          dpart=100 * (s['vot'] / s['censo'] - s['vot23'] / s['censo23'])))
    return pd.DataFrame(r)


def tercios(pr):
    """Tercios de secciones por renta: participación de 2023 y del 29N, voto al PSOE."""
    d = secs_soc(pr).sort_values('renta')
    d['t'] = pd.qcut(d.renta, 3, labels=['baja', 'media', 'alta'])
    o = {}
    for t, g in d.groupby('t', observed=True):
        o[t] = {'n': len(g), 'rmin': g.renta.min(), 'rmax': g.renta.max(), 'paro': 100 * g.paro.median(), 'est': 100 * g.est.median(), 'afr': 100 * g.afr.median(),
                'p23': 100 * g.vot23.sum() / g.censo23.sum(), 'p26': 100 * g.vot.sum() / g.censo.sum(), 'psoe': 100 * g.psoe.sum() / g.val.sum(),
                'mas': int(g.vot.sum() - g.vot23.sum())}
        o[t]['d'] = o[t]['p26'] - o[t]['p23']
    o['mas'] = int(d.vot.sum() - d.vot23.sum())
    o['n'] = len(d)
    o['r'] = {k: d[['dpart', k]].corr().iloc[0, 1] for k in ('renta', 'paro', 'est', 'afr')}
    return o


def disp_soc(pr):
    d = secs_soc(pr)
    W, H, ml, mb, mt = 640, 330, 46, 36, 14
    x0, x1, y0, y1 = 5000, 55000, 0, 40
    sx = lambda v: ml + (v - x0) / (x1 - x0) * (W - ml - 12)
    sy = lambda v: mt + (y1 - v) / (y1 - y0) * (H - mt - mb)
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(f"Renta y subida de la participación en cada sección de {CIU[pr]}")}">']
    for v in range(10000, 55001, 10000):
        o.append(f'<line x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="{mt}" y2="{H - mb}" stroke="var(--grid)"/><text x="{sx(v):.1f}" y="{H - mb + 16}" text-anchor="middle">{v // 1000}.000 €</text>')
    for v in range(0, 41, 10):
        o.append(f'<line x1="{ml}" x2="{W - 12}" y1="{sy(v):.1f}" y2="{sy(v):.1f}" stroke="var(--grid)"/><text x="{ml - 6}" y="{sy(v) + 4:.1f}" text-anchor="end">+{v}</text>')
    o.append(f'<text x="{W - 12}" y="{H - 4}" text-anchor="end">Renta media por unidad de consumo →</text>'
             f'<text x="{ml + 4}" y="{mt - 2}" class="lab">↑ puntos de participación ganados desde 2023</text>')
    for _, r in d.iterrows():
        top = sorted(r.s['v'].items(), key=lambda t: -t[1])
        col = EMPATE if top[0][1] == top[1][1] else COLP.get(top[0][0], '#999')
        k = pr + r.c
        POP['sec'][k] = pop_sec(pr, r.s)
        o.append(f'<circle data-k="{k}" cx="{sx(r.renta):.1f}" cy="{sy(r.dpart):.1f}" r="{3 + math.sqrt(r.censo) / 9:.1f}" fill="{col}" fill-opacity=".75" stroke="var(--bg)" stroke-width=".8"/>')
    o.append('</svg>')
    return ''.join(o)


def g_soc():
    tm, tc = TER['52'], TER['51']
    return figura('Donde menos renta hay, más subió la participación',
                  'Cada punto es una sección censal: su renta media (horizontal) y cuántos puntos de participación ganó desde 2023 (vertical). '
                  'Color: el partido más votado el 29N. Toca un punto para ver sus votos, su renta, su paro y sus universitarios',
                  f'<p class="lab" style="margin:.2rem 0">Melilla</p><div data-pop="sec">{disp_soc("52")}</div>'
                  f'<p class="lab" style="margin:1rem 0 .2rem">Ceuta</p><div data-pop="sec">{disp_soc("51")}</div>',
                  'Fuente: Ministerio del Interior (29N y 2023, votos de cada mesa sumados por sección); INE, Atlas de Distribución de Renta de los Hogares '
                  '(renta media por unidad de consumo, 2024), Censo de 2021 (tasa de paro) y Censo anual (estudios, 2024; país de nacimiento, 2025). '
                  f'Sin voto exterior. {tm["n"]} secciones de Melilla y {tc["n"]} de Ceuta, las que no cambiaron de límites ni de censo. El tamaño del punto, según los electores.',
                  [('PP', COLP['PP']), ('PSOE', COLP['PSOE']), ('Empate', EMPATE)],
                  tabla=(['', 'Secciones', 'Renta (€)', 'Paro (mediana)', 'Participación 2023', 'Participación 29N', 'Subida (pt)', 'PSOE 29N'],
                         [[f'{CIU[pr]}, renta {t}', str(TER[pr][t]['n']), f'{n(TER[pr][t]["rmin"])}–{n(TER[pr][t]["rmax"])}', f'{p(TER[pr][t]["paro"])} %',
                           f'{p(TER[pr][t]["p23"])} %', f'{p(TER[pr][t]["p26"])} %', f'+{p(dif(TER[pr][t]["p26"], TER[pr][t]["p23"]))}', f'{p(TER[pr][t]["psoe"])} %']
                          for pr in ('52', '51') for t in ('baja', 'media', 'alta')]))


def mapa(pr, modo):
    x0, x1, y0, y1 = caja(pr)
    k = math.cos(math.radians((y0 + y1) / 2))
    W = 640
    sc = (W - 8) / ((x1 - x0) * k)
    H = round((y1 - y0) * sc + 8)
    P = lambda q: f'{4 + (q[0] - x0) * k * sc:.1f},{4 + (y1 - q[1]) * sc:.1f}'
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(f"Mapa de las secciones censales de {CIU[pr]}")}" style="max-width:{560 if pr == "52" else 640}px;margin:0 auto">'
         f'<defs><pattern id="r{pr}{modo}" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#e6e1d8"/><rect width="2" height="6" fill="#b9b2a8"/></pattern></defs>'
         '<g stroke="var(--bg)" stroke-width=".9" stroke-linejoin="round">']
    for s in SEC[pr]:
        kk = pr + s['c']
        POP['sec'][kk] = pop_sec(pr, s)
        if modo == 'part':
            col = mezcla('#2f4b73', min(1, max(.06, (100 * (s['vot'] / s['censo'] - s['vot23'] / s['censo23'])) / 32))) if s['comp'] else f'url(#r{pr}{modo})'
        else:
            top = sorted(s['v'].items(), key=lambda t: -t[1])
            col = EMPATE if top[0][1] == top[1][1] else COLP.get(top[0][0], '#999')
        d = ''.join('M' + 'L'.join(P(q) for q in r) + 'Z' for r in s['rings'])
        o.append(f'<path data-k="{kk}" d="{d}" fill="{col}"/>')
    o.append('</g></svg>')
    return ''.join(o)


def g_mapas(pr):
    ley_p = [(f'+{a} puntos', mezcla('#2f4b73', a / 32)) for a in (8, 16, 24, 32)] + [('Sin comparación', '#cfc8bd')]
    ley_g = [('PP', COLP['PP']), ('PSOE', COLP['PSOE']), ('Empate', EMPATE)]
    t = T[pr]
    return (f'<figure>\n<figcaption><span class="t">{CIU[pr]}, sección a sección</span><span class="s">Arriba, cuánto subió la participación desde 2023; abajo, el partido más votado el 29N. '
            f'Toca una sección para ver sus votos, su porcentaje y el cambio desde 2023</span></figcaption>\n'
            f'<div class="chart" data-pop="sec">{mapa(pr, "part")}</div>\n<div class="legend">'
            + ''.join(f'<span><i class="sw" style="background:{c}"></i>{esc(e)}</span>' for e, c in ley_p) + '</div>\n'
            f'<div class="chart" data-pop="sec" style="margin-top:1.2rem">{mapa(pr, "gana")}</div>\n<div class="legend">'
            + ''.join(f'<span><i class="sw" style="background:{c}"></i>{esc(e)}</span>' for e, c in ley_g) + '</div>\n'
            f'<div class="src">Fuente: Ministerio del Interior, escrutinio provisional del 29N (votos de cada mesa sumados por sección) y generales de 2023 y noviembre de 2019. '
            f'Sin voto exterior. Porcentajes sobre voto válido. {sum(1 for s in SEC[pr] if not s["comp"])} secciones cambiaron de límites o de censo y no se comparan.</div>\n</figure>\n')


g_part = figura('La participación, en 2023 y el 29N',
                'Votantes sobre electores residentes en cada ciudad y en el conjunto de España, sin el voto exterior',
                pares([('Ceuta', CE['part23'], CE['part'], '#2f4b73'), ('Melilla', ME['part23'], ME['part'], '#2f4b73'),
                       ('España', 100 * ES23['votantes'] / ES23['censo'], ES_PART26, '#7d7d7d')], 100,
                      'Participación en 2023 y el 29N', ['2023', '29N'], ml=90),
                'Fuente: Ministerio del Interior. Sin el voto de los residentes en el extranjero, que se cuenta el 4 de diciembre; por eso las cifras no coinciden con las que dan algunos medios, que lo incluyen.')

g_tarde = figura('Qué parte del voto llegó después del avance de las 18.00',
                 'Votantes del escrutinio que no estaban en el avance de participación de las 18.00, en porcentaje del total. Incluye el voto por correo, que no entra en los avances',
                 pares([('Ceuta', TARDE['2023_07']['51'], TARDE['2026_11']['51'], '#2f4b73'), ('Melilla', TARDE['2023_07']['52'], TARDE['2026_11']['52'], '#2f4b73'),
                        ('España', TARDE['2023_07']['es'], TARDE['2026_11']['es'], '#7d7d7d')], 40,
                       'Porcentaje del voto posterior al avance de las 18.00, 2023 y 29N', ['2023', '29N'], ml=90),
                 'Fuente: Ministerio del Interior, avances y escrutinio por mesa (2023, vía pollspaindata). Sin voto exterior.',
                 tabla=(['', '2023', '29N', 'Voto por correo admitido, 2023', 'Voto por correo admitido, 29N'],
                        [[CIU.get(k, 'España'), f'{p(TARDE["2023_07"][k])} %', f'{p(TARDE["2026_11"][k])} %', n(CORREO[k]["2023_07"]), n(CORREO[k]["2026_11"])] for k in ('51', '52', 'es')]))

g_dist = figura('Melilla: dónde subió la participación',
                'Participación por distrito, en noviembre de 2019, julio de 2023 y el 29N. Los distritos 4 y 5 son los de la periferia, junto a la frontera',
                pares([(f'Distrito {int(d)}', DM.at[d, 'part23'], DM.at[d, 'part'], COLP['PSOE'] if DM.at[d, 'PSOE%'] > DM.at[d, 'PP%'] else COLP['PP']) for d in DM.index], 100,
                      'Participación por distrito de Melilla, 2023 y 29N', ['2023', '29N'], ml=90),
                'Fuente: Ministerio del Interior, por mesa. Sin voto exterior. 2019 y 2023, solo mesas que no cambiaron. Color: el partido más votado del distrito el 29N.',
                tabla=(['Distrito', 'Nov. 2019', '2023', '29N', 'PSOE 2023', 'PSOE 29N'],
                       [[f'Distrito {int(d)}', f'{p(DM.at[d, "part19"])} %', f'{p(DM.at[d, "part23"])} %', f'{p(DM.at[d, "part"])} %', f'{p(DM.at[d, "PSOE23%"])} %', f'{p(DM.at[d, "PSOE%"])} %'] for d in DM.index]))

# ---------------------------------------------------------------- texto
TER = {pr: tercios(pr) for pr in CIU}
U = dict(
    obj='https://theobjective.com/espana/politica/2026-12-02/feijoo-melilla-psoe/',
    obj30='https://theobjective.com/espana/andalucia/2026-11-30/partido-musulman-melilla-psoe-12-000-votos-vuelco/',
    esp='https://www.elespanol.com/reportajes/20261201/marruecos-facilito-cruce-votantes-melilla-sanchez-logro-historico-entraron-votaron/1003744478610_0.html',
    okd='https://okdiario.com/espana/imbroda-sobre-sorprendente-victoria-del-psoe-melilla-vinieron-marruecos-miedo-perder-paguita-21310258',
    efe='https://www.infobae.com/espana/agencias/2026/12/01/el-gobierno-niega-anomalias-en-la-frontera-de-melilla-el-29n-y-acusa-a-imbroda-de-bulos/',
    ep='https://www.pressdigital.es/articulo/politica/2026-12-01/6117350-feijoo-apuesta-analizar-sorpasso-psoe-pp-melilla-subida-180',
    cons='https://www.elconstitucional.es/es/comunidades/melilla/delegada-gobierno-melilla-acusa-imbroda-difundir-mentiras-sobre-voto-psoe-no-se-debe-hacer-nunca-jamas-es-lanzar-bulos-estas-caracteristicas_11058_102.html',
    coa='https://elfarodemelilla.es/la-linea-de-la-coa-de-la-frontera-triplico-sus-viajeros-el-29n/',
    fmcor='https://elfarodemelilla.es/un-total-de-3-408-melillenses-votan-por-correo-en-las-elecciones-del-29n/',
    ctvcor='https://www.ceutatv.com/politica/ceuta-registra-3041-votos-correo-admitidos-generales-29-n/20261127150244262305.html',
    fceu='https://elfarodeceuta.es/actualidad/politica/delegado-gobierno-valora-historica-participacion-elecciones/',
    ld='https://www.libertaddigital.com/espana/politica/2026-12-01/que-se-cuece-en-los-grupos-de-apoyo-al-candidato-del-psoe-en-ceuta-7500367/',
    xat='https://www.xataka.com/magnet/ceuta-melilla-vivieron-crisis-migratoria-primera-linea-han-votado-al-reves-que-resto-espana',
    cope='https://copemelilla.com/actualidad/coalicion-por-melilla-cpm-ha-anunciado-que-no-concurrira-a-las-elecciones-generales-y-ha-pedido-a-los-melillenses-que-respalden-la-candidatura-de-pedro-sanchez/224198',
    verif='https://www.verificat.cat/es/rumores-fraude-electoral-29n/',
    loreg='https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672#a88',
    elcano='https://www.realinstitutoelcano.org/comentarios/ceuta-28-31-de-julio-de-2026-la-crisis-migratoria-express-de-la-union-europea/',
)

TITULO = 'La participación se duplicó en la periferia de Melilla: lo que dicen los datos, mesa a mesa, sobre las sospechas del 29N'
DEK = (f'Melilla pasó del {p(ME["part23"])} % al {p(ME["part"])} % y Ceuta, del {p(CE["part23"])} % al {p(CE["part"])} %: las dos mayores subidas de España. '
       f'Subió en todas las mesas, sobre todo donde menos se votaba. El voto de las dos últimas horas fue menor que en 2023 y el voto por correo bajó.')

cuerpo = f'''<div class="resumen"><b>En corto</b>
La participación subió en las {CE["comp"] + ME["comp"]} mesas de Ceuta y Melilla que se pueden comparar con 2023. En la periferia de Melilla votó el {p(PER_P["part"])} % de los electores, frente al {p(PER_P["part23"])} % de 2023 y el {p(PER_P["part19"])} % de 2019.
Después del avance de las 18.00 llegó el {p(TARDE["2026_11"]["52"])} % del voto de Melilla, contando el voto por correo; en 2023 fue el {p(TARDE["2023_07"]["52"])} %.
Los datos no pueden decir quién votó ni dónde vive. Sí dicen dónde y cuándo se votó más.</div>
<p data-tipo="dato">Ceuta y Melilla fueron el 29N las dos circunscripciones donde más subió la participación. En Melilla votó el {p(ME["part"])} % de los electores residentes, frente al {p(ME["part23"])} % de julio de 2023: {p(dif(ME["part"], ME["part23"]))} puntos más. En Ceuta, el {p(CE["part"])} %, {p(dif(CE["part"], CE["part23"]))} puntos más. En el conjunto de España, sin contar el voto exterior, la subida fue de {p(ES_PART26 - 100 * ES23["votantes"] / ES23["censo"])} puntos. Son cifras sin el voto de los residentes en el extranjero, que se cuenta el viernes; los medios que lo incluyen dan cifras algo más bajas para 2023.</p>
<p data-tipo="dato">En Melilla, el PSOE pasó de {n(int(M23.PSOE))} votos a {n(ME["PSOE"])} y le quitó el escaño al PP. En Ceuta ganó el PP, que subió de {n(12887)} a {n(CE["PP"])} votos; el PSOE subió de {n(11299)} a {n(CE["PSOE"])} y Vox bajó de {n(7742)} a {n(CE["VOX"])}.</p>
{g_part}
<h2>Qué se ha dicho</h2>
<p data-tipo="contexto">El presidente de Melilla, Juan José Imbroda (PP), atribuye el vuelco a votantes que cruzaron desde Marruecos. «Han venido a votar en tromba muchos que viven en Nador», dijo el lunes, según <a href="{U["okd"]}">OKDiario</a>. A <a href="{U["esp"]}">El Español</a> le dijo que «entre las 6 y las 8 de la tarde se introdujeron en las urnas el 20% de los votos, sobre todo en los colegios periféricos». El diputado del PP Rafael Hernando escribió en X: «La otra invasión organizada por Sánchez y Marruecos. Esta vez en Melilla», según <a href="{U["obj30"]}">The Objective</a>. Alberto Núñez Feijóo pidió el lunes en la Junta Directiva Nacional del PP «analizar» el resultado de Melilla, según fuentes del partido citadas por <a href="{U["ep"]}">Europa Press</a> y <a href="{U["obj"]}">The Objective</a>; no hay declaraciones públicas suyas.</p>
<p data-tipo="contexto">La delegada del Gobierno en Melilla, Sabrina Moh, lo niega. «La participación ha sido alta porque la gente se ha movilizado», dijo el martes, según <a href="{U["efe"]}">EFE</a>, y aseguró que «todo se analiza, se contrasta, todos los datos se cruzan y no hay nada extraño aquí». En la misma rueda de prensa, el jefe regional de Operaciones de la Policía Nacional, Diego Saavedra, dijo del paso fronterizo que «puede haber un poco más, un poco menos, pero no un volumen importante o sobredimensionado», y el teniente coronel de la Guardia Civil Arturo Ortega, que «la diferencia no llega ni a cien vehículos más que entraron». <a href="{U["coa"]}">El Faro de Melilla</a> publicó que la línea de autobús entre la frontera de Beni Enzar y el centro llevó 1.283 viajeros el domingo electoral, frente a 477, 187 y 246 los tres domingos anteriores.</p>
<p data-tipo="contexto">En Ceuta no hemos encontrado acusaciones parecidas de ningún cargo público. <a href="{U["ld"]}">Libertad Digital</a> atribuye la subida del PSOE a la «movilización del voto musulmán», sin datos. El delegado del Gobierno, David de la Encina, habló de «uno de los mayores hitos participativos de su historia democrática reciente», según <a href="{U["fceu"]}">El Faro de Ceuta</a>.</p>
<p data-tipo="contexto">Lo que estos datos pueden comprobar es otra cosa: dónde subió la participación, cuándo llegaron los votos y si hay mesas que se salgan de lo normal. Para eso hemos usado los ficheros por mesa que el Ministerio del Interior dio a los medios la noche electoral, con los avances de las 14.00 y las 18.00 y el escrutinio de las {T["51"]["mesas"]} mesas de Ceuta y las {T["52"]["mesas"]} de Melilla, y los hemos comparado con los resultados de cada mesa en 2023 y 2019.</p>
<h2>Subió en todas las mesas</h2>
<p data-tipo="dato">La participación subió en las {ME["comp"]} mesas de Melilla que se pueden comparar con 2023 (las que tienen el mismo distrito, sección y letra y un censo parecido). La que menos, {p(ME["dmin"])} puntos; la que más, {p(ME["dmax"])}; la mitad subió más de {p(ME["dmed"])}. En Ceuta pasó lo mismo en sus {CE["comp"]} mesas comparables: entre {p(CE["dmin"])} y {p(CE["dmax"])} puntos, con una mediana de {p(CE["dmed"])}.</p>
{g_disp("52")}
<p data-tipo="patron">No hay unas pocas mesas que tiren del resultado: la subida es general y crece donde en 2023 se votaba menos. En los distritos 4 y 5 de Melilla, los de la periferia junto a la frontera, votó el {p(PER_P["part"])} % de los electores, frente al {p(PER_P["part23"])} % de 2023. Allí se sumaron {n(SUMA_PER)} de los {n(SUMA_ME)} votantes más que tuvo la ciudad, y el PSOE sacó el {p(PER_P["psoe"])} % del voto, frente al {p(PER_P["psoe23"])} % de 2023.</p>
{g_dist}
<p data-tipo="dato">El dato de 2023 era, en realidad, un mínimo. En noviembre de 2019, esas mismas mesas de la periferia votaron al {p(PER_P["part19"])} %; en julio de 2023 bajaron al {p(PER_P["part23"])} %. Frente a 2019, la subida del 29N es de {p(dif(PER_P["part"], PER_P["part19"]))} puntos, no de {p(dif(PER_P["part"], PER_P["part23"]))}. En toda Melilla, la participación de las generales fue del {p(HIST["52001"]["2008_03"])} % en 2008, del {p(HIST["52001"]["2019_04"])} % en abril de 2019 y del {p(HIST["52001"]["2023_07"])} % en 2023, la más baja desde 2004, el primer año de la serie.</p>
<p data-tipo="dato">El PSOE subió en las {SUBE_PSOE} mesas comparables de Melilla, también fuera de la periferia: en los distritos distintos del 4 y el 5 pasó del {p(CEN_P["psoe23"])} % al {p(CEN_P["psoe"])} %. El PP bajó en {BAJA_PP} de las {ME["comp"]}.</p>
<h2>Las dos últimas horas</h2>
<p data-tipo="dato">La cifra de Imbroda coincide con la de los datos. Al avance de las 18.00, Interior contaba {n(AV["2026_11"]["52"]["av18"])} votantes en Melilla, y el escrutinio terminó con {n(AV["2026_11"]["52"]["votantes"])}: el {p(TARDE["2026_11"]["52"])} % de los votos no estaba en el avance. Es más que en el conjunto de España ({p(TARDE["2026_11"]["es"])} %).</p>
<p data-tipo="dato">Pero es mucho menos que en 2023, cuando en Melilla llegó después de las 18.00 el {p(TARDE["2023_07"]["52"])} % del voto, y en Ceuta, el {p(TARDE["2023_07"]["51"])} %. Y esa cuenta incluye el voto por correo, que no entra en los avances: los sobres se guardan hasta el cierre y la mesa los mete en la urna después de las 20.00, según el <a href="{U["loreg"]}">artículo 88 de la ley electoral</a>. En Melilla se admitieron {n(CORREO["52"]["2026_11"])} votos por correo, según <a href="{U["fmcor"]}">El Faro de Melilla</a>: el {p(PCOR["2026_11"]["52"])} % del total. Sin ellos, lo que se votó en persona después de las 18.00 queda en torno al {p(SINCOR["2026_11"]["52"])} %, cerca del {p(SINCOR["2026_11"]["es"])} % de España y por debajo del {p(SINCOR["2023_07"]["52"])} % de Melilla en 2023. Es una aproximación: los votos por correo admitidos por Correos no son exactamente los que se cuentan.</p>
{g_tarde}
<p data-tipo="dato">En los colegios de la periferia, el voto posterior a las 18.00 fue prácticamente el mismo que en el resto de la ciudad: el {p(100 * (1 - PER.av18.sum() / PER.votantes.sum()))} % en los distritos 4 y 5, frente al {p(100 * (1 - CEN.av18.sum() / CEN.votantes.sum()))} % en los demás, contando el correo en los dos casos. En 2023, las mismas mesas de la periferia recibieron después de las 18.00 el {p(100 * (1 - PERc.av18_23.sum() / PERc.votantes23.sum()))} % de su voto.</p>
<p data-tipo="dato">Ninguna mesa de Melilla destaca por el voto tardío. En la que más, el {p(X[(X.prov == "52") & (X.av18 <= X.votantes)].assign(t=lambda d: 100 * (1 - d.av18 / d.votantes)).t.max())} % de sus votantes no estaba en el avance de las 18.00, contando el correo, menos que la media de la ciudad en 2023. En {len(AVMAL[AVMAL.prov == "52"])} mesas el avance de las 18.00 da más votantes que el escrutinio final, una incoherencia del avance que no afecta al escrutinio.</p>
<h2>El voto por correo bajó</h2>
<p data-tipo="dato">La única condena firme por fraude electoral que encontró <a href="{U["verif"]}">Verificat</a> antes del 29N fue por voto por correo, en Melilla, en 2008. Esta vez bajó en las dos ciudades. Correos admitió {n(CORREO["52"]["2026_11"])} votos por correo con destino a Melilla, frente a {n(CORREO["52"]["2023_07"])} en 2023, y {n(CORREO["51"]["2026_11"])} con destino a Ceuta, frente a {n(CORREO["51"]["2023_07"])}, según <a href="{U["ctvcor"]}">Ceuta TV</a>. La subida de votantes no llegó por correo.</p>
<h2>Sin Coalición por Melilla en la papeleta</h2>
<p data-tipo="contexto">El 29N no se presentó Coalición por Melilla, el partido localista con más voto en la periferia, que pidió el voto para Pedro Sánchez, según <a href="{U["cope"]}">COPE Melilla</a>. En noviembre de 2019 sacó {n(int(M19.CPM))} votos y se quedó a 178 del escaño, con una participación del {p(HIST["52001"]["2019_11"])} %. En 2023 bajó a {n(CPM23)} votos.</p>
<p data-tipo="dato">El PSOE sacó el 29N {n(ME["PSOE"])} votos. En 2019, el PSOE y Coalición por Melilla sumaron {n(int(M19.PSOE + M19.CPM))}. La diferencia, unos {n(round(ME["PSOE"] - int(M19.PSOE + M19.CPM), -2))} votos, es menor que los {n(round(ME["vot"] - int(M19.votantes), -2))} votantes más que tuvo Melilla frente a 2019. Las cifras son compatibles con que el PSOE recogiera el voto de Coalición por Melilla y una parte de los nuevos votantes, pero los datos por mesa no dicen quién votó a quién.</p>
<h2>Ceuta: más votos para el PP y para el PSOE</h2>
<p data-tipo="dato">En Ceuta la participación también subió más en la periferia: en el distrito 6, el del Príncipe y Benzú, pasó del {p(CE6["part23"])} % al {p(CE6["part"])} %, y el PSOE sacó allí el {p(CE6["psoe"])} %. En el distrito 1, el del centro, subió del {p(CE1P["part23"])} % al {p(CE1P["part"])} %. Pero el que más votos ganó fue el PP: {n(CE["PP"] - 12887)} más que en 2023, frente a {n(CE["PSOE"] - 11299)} del PSOE.</p>
{g_disp("51")}
<p data-tipo="dato">La mesa con el cambio más brusco de Ceuta favorece al PP: es la mesa {BR.mesa[5]} de la sección {int(BR.mesa[2:5])} del distrito {int(BR.mesa[:2])}. Su participación pasó del {p(BR.part23)} % al {p(BR.part)} %, y el PP, de {n(BR.PP23)} votos a {n(BR.v_PP)}, mientras el PSOE se quedó en {n(BR.v_PSOE)} ({n(BR.PSOE23)} en 2023).</p>
<h2>Dónde subió más: en las secciones con menos renta</h2>
<p data-tipo="dato">Los datos del INE por sección censal permiten ver en qué barrios subió más la participación. En Melilla, en el tercio de secciones con menos renta (de {n(TER["52"]["baja"]["rmin"])} a {n(TER["52"]["baja"]["rmax"])} euros de renta media por unidad de consumo), pasó del {p(TER["52"]["baja"]["p23"])} % de 2023 al {p(TER["52"]["baja"]["p26"])} %; en el tercio con más renta, del {p(TER["52"]["alta"]["p23"])} % al {p(TER["52"]["alta"]["p26"])} %. La distancia entre unos barrios y otros, que en 2023 era de {p(dif(TER["52"]["alta"]["p23"], TER["52"]["baja"]["p23"]))} puntos, se quedó el 29N en {p(dif(TER["52"]["alta"]["p26"], TER["52"]["baja"]["p26"]))}. En Ceuta pasó lo mismo: el tercio con menos renta ganó {p(dif(TER["51"]["baja"]["p26"], TER["51"]["baja"]["p23"]))} puntos y el de más renta, {p(dif(TER["51"]["alta"]["p26"], TER["51"]["alta"]["p23"]))}. Esa brecha entre barrios ya la contamos {L("ceuta-melilla-participacion-29n", "antes de las elecciones")}.</p>
{g_soc()}
<p data-tipo="dato">Esas secciones son también las de más paro, menos universitarios y más vecinos nacidos en África: son los barrios de la periferia de las dos ciudades. En el tercio con menos renta de Melilla, la mediana de paro era del {p(TER["52"]["baja"]["paro"])} % en el Censo de 2021, frente al {p(TER["52"]["alta"]["paro"])} % en el de más renta; los universitarios, el {p(TER["52"]["baja"]["est"])} % frente al {p(TER["52"]["alta"]["est"])} %. Como todas esas características van juntas, con {TER["52"]["n"]} secciones comparables en Melilla y {TER["51"]["n"]} en Ceuta no se puede separar cuál de ellas pesa más. Los datos describen dónde subió la participación, no por qué.</p>
<p data-tipo="dato">En esos barrios gana el PSOE: sacó el {p(TER["52"]["baja"]["psoe"])} % del voto válido en el tercio con menos renta de Melilla y el {p(TER["52"]["alta"]["psoe"])} % en el de más renta; en Ceuta, el {p(TER["51"]["baja"]["psoe"])} % y el {p(TER["51"]["alta"]["psoe"])} %. De los {n(TER["52"]["mas"])} votantes más que tuvieron las secciones comparables de Melilla, {n(TER["52"]["baja"]["mas"])} son del tercio con menos renta.</p>
<h2>Los mapas</h2>
{g_mapas("52")}
{g_mapas("51")}
<h2>Lo que estos datos no dicen</h2>
<p data-tipo="hipotesis">Los resultados por mesa dicen cuánta gente votó en cada mesa y a qué hora, pero no quiénes son ni dónde viven. Para votar en Melilla o en Ceuta hay que estar inscrito en su censo electoral, que para estas elecciones se cerró el 1 de agosto, según <a href="{U["verif"]}">Verificat</a>. El censo de residentes creció un {p(100 * (ME["censo"] / ME["censo23"] - 1))} % en Melilla y un {p(100 * (CE["censo"] / CE["censo23"] - 1))} % en Ceuta desde 2023; en la mesa mediana, un {p(X[X.comp].assign(d=lambda d: 100 * (d.censo / d.censo23 - 1)).d.median())} %. Si alguien inscrito en el censo vive al otro lado de la frontera, eso no se ve en los resultados. Tampoco hemos podido comprobar los datos de tráfico en la frontera.</p>
<p data-tipo="contexto">Lo que sí muestran es que la participación subió en todas las mesas, que lo hizo sobre todo en los barrios que menos votaban en 2023, que esos barrios ya votaron más en 2019, que el voto de las dos últimas horas fue menor que hace tres años y que el voto por correo bajó. Hay otra explicación posible, que no se puede medir con estos datos: el 29N se votó en noviembre, cuatro meses después de la entrada masiva de migrantes en Ceuta del 30 y el 31 de julio, que analizó el <a href="{U["elcano"]}">Real Instituto Elcano</a>, y en 2023 se votó el 23 de julio, en plenas vacaciones.</p>
<p data-tipo="contexto">Más sobre las dos ciudades: {L("mapa-electoral-ceuta-melilla-29n", "el mapa electoral de Ceuta y Melilla")} antes del 29N, {L("psoe-cinco-barrios-ceuta", "los barrios de Ceuta donde el PSOE pasa del 86 %")} y {L("participacion-elecciones-generales-2026-ceuta-y-melilla", "los avances de participación del 29N")}.</p>'''

preguntas = [
    ('¿Cuánto subió la participación en Melilla el 29N?',
     f'Del {p(ME["part23"])} % de 2023 al {p(ME["part"])} %, sin contar el voto exterior: {p(dif(ME["part"], ME["part23"]))} puntos, la mayor subida de España. Subió en todas las mesas comparables, sobre todo en los distritos 4 y 5.'),
    ('¿Es verdad que el 20 % del voto de Melilla llegó entre las 18.00 y las 20.00?',
     f'El {p(TARDE["2026_11"]["52"])} % de los votantes del escrutinio no estaba en el avance de las 18.00, pero esa cifra incluye el voto por correo, que se mete en la urna al cierre. En 2023 fue el {p(TARDE["2023_07"]["52"])} %.'),
    ('¿Subió el voto por correo en Ceuta y Melilla?',
     f'No. Bajó: en Melilla, de {n(CORREO["52"]["2023_07"])} votos admitidos en 2023 a {n(CORREO["52"]["2026_11"])}; en Ceuta, de {n(CORREO["51"]["2023_07"])} a {n(CORREO["51"]["2026_11"])}.'),
    ('¿En qué barrios subió más la participación?',
     f'En los de menos renta, que son también los de más paro y menos universitarios. En Melilla, el tercio de secciones con menos renta pasó del {p(TER["52"]["baja"]["p23"])} % al {p(TER["52"]["baja"]["p26"])} %, y el de más renta, del {p(TER["52"]["alta"]["p23"])} % al {p(TER["52"]["alta"]["p26"])} %.'),
    ('¿Hubo fraude en Melilla el 29N?',
     'La delegada del Gobierno dice que no hay ninguna investigación de las Fuerzas y Cuerpos de Seguridad del Estado. Los datos por mesa muestran una subida general de la participación, no saltos en unas pocas mesas. Los resultados no permiten saber dónde viven los votantes inscritos en el censo.'),
]
enlaces = (f'{L("mapa-electoral-ceuta-melilla-29n", "El mapa electoral de Ceuta y Melilla")} · '
           f'<a href="{BASE}elecciones/ceuta/">Resultados en Ceuta</a> · <a href="{BASE}elecciones/melilla/">Resultados en Melilla</a>')
foot = ('Datos: Ministerio del Interior, ficheros por mesa del 29N para medios (avances de las 14.00 y las 18.00 y escrutinio provisional), y resultados por mesa '
        'de julio de 2023 y noviembre de 2019 (vía pollspaindata). Sin el voto exterior. Porcentajes de partido sobre voto válido. Mesas comparables: mismo distrito, sección y letra, '
        'con un censo parecido (±15 %). Renta, paro, estudios y país de nacimiento por sección: INE (Atlas de Distribución de Renta de los Hogares, Censo de 2021 y Censo anual). Voto por correo: votos admitidos por Correos, según la prensa. Cálculo: ceuta_melilla_prep_29n.py y ceuta_melilla_29n.py, en actualidad/src/resumenes.')
pieza(SLUG, 'Ceuta y Melilla, mesa a mesa', TITULO, DEK, '2 de diciembre de 2026', POP_ESTILO + '<style>.tip{white-space:normal;width:max-content;max-width:min(360px,calc(100vw - 32px))}.tip td{vertical-align:top}.tip td.n{white-space:nowrap}</style>\n' + cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps({'POP': POP}, ensure_ascii=False, separators=(',', ':')) + ';' + POP_JS + '</script>\n')
print(TITULO)
print(DEK)
print({k: {kk: round(vv, 2) if isinstance(vv, float) else vv for kk, vv in v.items()} for k, v in T.items()})
print('tercios', {pr: {t: {k: round(v, 1) for k, v in TER[pr][t].items()} for t in ('baja', 'media', 'alta')} for pr in TER}, {pr: {k: round(v, 2) for k, v in TER[pr]['r'].items()} for pr in TER})
print('tarde', TARDE, 'sincor', SINCOR, 'per', PER_P, 'cen', CEN_P, SUBE_PSOE, BAJA_PP)
