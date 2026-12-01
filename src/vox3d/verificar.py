"""Verificación independiente de las cifras de la pieza 3D de Vox: recalcula desde los votos brutos por sección
(resultados_2023_07.csv y resultados_2026_11.csv), sin util.py, y compara con cifras.json y con el texto publicado.
Conjunto comparable: secciones de vuelcos.csv (mismo código, censo ±15 %, ≥200 electores, sin actas dudosas) con Vox en las dos.
Uso: python3 src/vox3d/verificar.py
"""
import json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[2]; CR = Path('/mnt/project-files/cruces-29n')
C = json.loads((R / 'src/vox3d/cifras.json').read_text())
rd = lambda f: pd.read_csv(f, dtype={'tract_code': str})
a = rd(CR / 'datos/resultados_2026_11.csv'); b = rd(CR / 'datos/resultados_2023_07.csv')
cov = rd(CR / 'datos/covariables_2026.csv')[['tract_code', 'renta_uc', 'poblacion', 'nacidos_fuera']]
for d in (a, b): d['val'] = d.candidaturas + d.blancos
comp = set(rd(CR / 'salida/2026_11/vuelcos.csv').dropna(subset=['VOX']).tract_code)
m = a.merge(b, on='tract_code', suffixes=('', '_0'), how='left').merge(cov, on='tract_code', how='left')
m['prov'] = m.tract_code.str[:2]; m['mun'] = m.tract_code.str[:5]; m['comp'] = m.tract_code.isin(comp)
errs = []
def chk(nombre, mio, ref, tol=5e-4):
    ok = abs(mio - ref) <= tol; print(('OK ' if ok else 'ERR'), f'{nombre:40} {mio:.5f}  vs {ref:.5f}')
    if not ok: errs.append(nombre)
sh = lambda d, p, s='': d[p + s].sum() / d['val' + s].sum()
def tot(d, k):
    c = d[d.comp]
    chk(k + ' secciones comparables', len(c), C[k]['n'], 0); chk(k + ' suben', (c.VOX / c.val > c.VOX_0 / c.val_0).sum(), C[k]['suben'], 0)
    for p in ['VOX', 'PP']:
        chk(f'{k} {p} 23J', sh(c, p, '_0'), C[k][p + '_0']); chk(f'{k} {p} 29N', sh(c, p), C[k][p])
    chk(k + ' part 23J', c.votantes_0.sum() / c.censo_0.sum(), C[k]['part_0']); chk(k + ' part 29N', c.votantes.sum() / c.censo.sum(), C[k]['part'])
    chk(k + ' Vox 29N todas', sh(d, 'VOX'), C[k]['VOX_todas'])
tot(m, 'espana'); tot(m[m.mun == '28079'], 'madrid'); tot(m[m.prov == '26'], 'rioja'); tot(m[m.prov == '48'], 'bizkaia'); tot(m[m.prov == '01'], 'alava')
def quin(d, x, k):
    d = d[d.comp & d[x].notna()].sort_values(x).copy(); c = d.censo.cumsum() / d.censo.sum(); d['g'] = np.minimum(np.ceil(c * 5), 5).clip(1)
    for g, e in d.groupby('g'):
        for p in ['VOX', 'PP']:
            chk(f'{k} q{int(g)} {p} 29N', sh(e, p), C[k][str(int(g))][p]); chk(f'{k} q{int(g)} {p} 23J', sh(e, p, '_0'), C[k][str(int(g))][p + '_0'])
m['dV'] = m.VOX / m.val - m.VOX_0 / m.val_0; m['dP'] = m.votantes / m.censo - m.votantes_0 / m.censo_0; m['dPP'] = m.PP / m.val - m.PP_0 / m.val_0
quin(m[m.mun == '28079'], 'renta_uc', 'madrid_renta'); quin(m[m.prov == '26'], 'dV', 'rioja_dvox'); quin(m[m.prov.isin(['48', '01'])], 'dP', 'euskadi_dpart')
def wr(d, x, y):
    d = d[d.comp][[x, y, 'censo']].dropna(); w = d.censo; X, Y = d[x], d[y]; mx, my = np.average(X, weights=w), np.average(Y, weights=w)
    return np.average((X - mx) * (Y - my), weights=w) / np.sqrt(np.average((X - mx) ** 2, weights=w) * np.average((Y - my) ** 2, weights=w))
chk('Madrid r subida Vox~renta', wr(m[m.mun == '28079'], 'dV', 'renta_uc'), C['madrid_r_dvox_renta'], 0.005)
m['vV'] = m.VOX / m.val; mm = m[m.mun == '28079'].copy(); mm['comp'] = True
chk('Madrid r voto Vox~renta', wr(mm, 'vV', 'renta_uc'), C['madrid_r_vox_renta'], 0.005)
chk('La Rioja r subida Vox~cambio PP', wr(m[m.prov == '26'], 'dV', 'dPP'), C['rioja_r_dvox_dpp'], 0.005)
chk('Euskadi r subida Vox~participación', wr(m[m.prov.isin(['48', '01'])], 'dV', 'dP'), C['euskadi_r_dvox_dpart'], 0.005)
md = m[m.mun == '28079'].assign(d=lambda x: x.tract_code.str[5:7])
DIS = {'Salamanca': '04', 'Hortaleza': '16', 'Villa de Vallecas': '18', 'Centro': '01', 'Puente de Vallecas': '13', 'Vicálvaro': '19', 'Chamartín': '05', 'Moncloa-Aravaca': '09', 'Chamberí': '07', 'Retiro': '03'}
for n, k in DIS.items():
    e = md[md.d == k]; c = e[e.comp]
    chk(f'Distrito {n} Vox 29N', sh(e, 'VOX'), C['madrid_distritos'][n]['VOX']); chk(f'Distrito {n} subida', sh(c, 'VOX') - sh(c, 'VOX', '_0'), C['madrid_distritos'][n]['dVOX_comp'])
s = m[m.tract_code == '0490201013'].iloc[0]; ej = C['ejido_0490201013']
for k, v in [('VOX', s.VOX / s.val), ('VOX_0', s.VOX_0 / s.val_0), ('vVOX', s.VOX), ('vVOX_0', s.VOX_0), ('censo', s.censo), ('censo_0', s.censo_0),
             ('part', s.votantes / s.censo), ('part_0', s.votantes_0 / s.censo_0), ('poblacion', s.poblacion), ('nacidos_fuera', s.nacidos_fuera)]:
    chk('El Ejido 01-013 ' + k, v, ej[k])
for c, ref in [('0490201025', .431), ('0490201043', .424), ('0400302003', .421), ('0400305002', .414), ('0406601010', .412), ('4109110009', .513)]:
    s = m[m.tract_code == c].iloc[0]; chk(f'{c} Vox 29N (texto)', round(s.VOX / s.val, 3), ref, 6e-4)
chk('Bellavista votos (texto)', m[m.tract_code == '4109110009'].VOX.iloc[0], 234, 0)
big = m[m.censo >= 200].assign(v=lambda x: x.VOX / x.val).sort_values('v', ascending=False)
chk('El Ejido 01-013 es 2.ª con ≥200 electores el 29N', list(big.tract_code).index('0490201013'), 1, 0)
b2 = b[b.censo >= 200].assign(v=lambda x: x.VOX / x.val).sort_values('v', ascending=False)
chk('El Ejido 01-013 es 1.ª con ≥200 electores en 2023', list(b2.tract_code).index('0490201013'), 0, 0)
pv = m.groupby('prov')[['VOX', 'val']].sum(); pv0 = b.assign(prov=b.tract_code.str[:2]).groupby('prov')[['VOX', 'val']].sum()
v29, v23 = pv.VOX / pv.val, pv0.VOX / pv0.val
print('Provincias más Vox:', list(v29.sort_values(ascending=False).index[:2]), 'más subida:', (v29 - v23).drop('38').idxmax(), round((v29 - v23).drop('38').max() * 100, 2))
assert list(v29.sort_values(ascending=False).index[:2]) == ['04', '30'] and (v29 - v23).drop('38').idxmax() == '26'
# cifras citadas de piezas ya publicadas: deben aparecer literalmente en ellas
pub = {'de-donde-salen-votos-vox-29n': ['Araba/Álava (56 %', 'Bizkaia (55 %', '381.596', 'de −0,40 comparando', 'entre el 21 % y el 25 %', '236.837', '164.453'],
       'vox-cambio-secciones-29n': ['correlación de 0,02 dentro de cada provincia', 'El Ejido, secc. 01-013Almería43,7 %327', '28.740 de las 31.269']}
for slug, frases in pub.items():
    t = re.sub(r'<[^>]+>', '', (R / f'actualidad/{slug}/index.html').read_text()).replace('\xa0', ' ')
    for f in frases:
        ok = f in t; print(('OK ' if ok else 'ERR'), f'publicado en {slug}: «{f}»'); errs += [] if ok else [f]
print('\nERRORES:', errs if errs else 'ninguno'); sys.exit(1 if errs else 0)
