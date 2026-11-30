"""Datos de la pieza 3D «Vox, sección a sección» (actualidad/vox-3d-secciones-29n/).

Lee las secciones del 29N y del 23J del cruce por sección censal (carpeta del proyecto cruces-29n, util.py: mismo conjunto
comparable que «Vox subió en 28.740 de las 31.269 secciones» y «De dónde salen los votantes de Vox») y la geometría de las
secciones y provincias que ya publica el sitio (generales-2026/data/sec/<pp>.json, provincias.json).

Uso: REPO=. python3 src/vox3d/datos.py  ->  actualidad/vox-3d-secciones-29n/datos.json y src/vox3d/cifras.json
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

REPO = Path(os.environ.get('REPO', '.')).resolve()
CRUCE = Path(os.environ.get('CRUCE', '/mnt/project-files/cruces-29n'))
sys.path.insert(0, str(CRUCE / 'piezas'))
os.environ['REPO'] = str(REPO)
import warnings; warnings.simplefilter('ignore')
from util import P  # noqa: E402

OUT = REPO / 'actualidad' / 'vox-3d-secciones-29n' / 'datos.json'
CIF = REPO / 'src' / 'vox3d' / 'cifras.json'
P = P.copy(); P['prov'] = P.tract_code.str[:2]; P['mun_code'] = P.tract_code.str[:5]

# Zonas con secciones: provincia (o municipio) y tolerancia de simplificación en grados
ZONAS = [('almeria', '04', None, 0.00035), ('rioja', '26', None, 0.0004), ('madrid', '28', '28079', 0.00008),
         ('bizkaia', '48', None, 0.0002), ('alava', '01', None, 0.0003)]
DISTRITOS = {'01': 'Centro', '02': 'Arganzuela', '03': 'Retiro', '04': 'Salamanca', '05': 'Chamartín', '06': 'Tetuán', '07': 'Chamberí',
             '08': 'Fuencarral-El Pardo', '09': 'Moncloa-Aravaca', '10': 'Latina', '11': 'Carabanchel', '12': 'Usera',
             '13': 'Puente de Vallecas', '14': 'Moratalaz', '15': 'Ciudad Lineal', '16': 'Hortaleza', '17': 'Villaverde',
             '18': 'Villa de Vallecas', '19': 'Vicálvaro', '20': 'San Blas-Canillejas', '21': 'Barajas'}

def dp(a, tol):
    if len(a) < 4: return a
    keep = np.zeros(len(a), bool); keep[0] = keep[-1] = True; st = [(0, len(a) - 1)]
    while st:
        i, j = st.pop()
        if j <= i + 1: continue
        p, q = a[i], a[j]; d = q - p; n = np.hypot(*d); v = a[i + 1:j] - p
        dist = np.abs(d[0] * v[:, 1] - d[1] * v[:, 0]) / n if n else np.hypot(v[:, 0], v[:, 1])
        k = int(np.argmax(dist))
        if dist[k] > tol: keep[i + 1 + k] = True; st += [(i, i + 1 + k), (i + 1 + k, j)]
    return a[keep]

S = 10000
def anillos(partes, s0, tol):
    out = []
    for f in partes:
        a = np.cumsum(np.array(f, dtype=float).reshape(-1, 2), axis=0) / s0
        b = dp(a, tol)
        if len(b) < 4: b = a
        if len(b) < 3: continue
        q = np.round(b * S).astype(int)
        out.append(np.vstack([q[:1], np.diff(q, axis=0)]).ravel().tolist())
    return out

def r1(x, k=4): return None if x is None or pd.isna(x) else round(float(x), k)

idx = P.set_index('tract_code')
muns, mi = [], {}
cols = {k: [] for k in ['cod', 'z', 'm', 'v', 'v0', 'dv', 'dpp', 'dpa', 'pa', 'renta', 'votos', 'censo']}
polys, cent = [], {}
for zona, pr, mun, tol in ZONAS:
    j = json.loads((REPO / f'generales-2026/data/sec/{pr}.json').read_text())
    n0 = n1 = 0
    for cod, partes in zip(j['cod'], j['poly']):
        if mun and not cod.startswith(mun): continue
        n0 += 1
        rs = anillos(partes, j['S'], tol)
        if not rs: continue
        if cod in idx.index and idx.loc[cod].valido: s = idx.loc[cod]; n1 += 1
        else:  # sección de la cartografía que no existe con ese código el 29N: se dibuja en gris, sin datos
            s = pd.Series({k: np.nan for k in ['VOX', 'VOX_0', 'd_VOX', 'd_PP', 'd_part', 'part', 'renta_uc', 'vVOX', 'censo']})
            s['municipio'] = P.loc[P.mun_code == cod[:5], 'municipio'].dropna().iloc[0] if (P.mun_code == cod[:5]).any() else None
        name = s.municipio if isinstance(s.municipio, str) else cod
        if zona == 'madrid': name = 'Madrid · ' + DISTRITOS.get(cod[5:7], '')
        if name not in mi: mi[name] = len(muns); muns.append(name)
        i = len(cols['cod'])
        cols['cod'].append(cod); cols['z'].append(zona); cols['m'].append(mi[name])
        cols['v'].append(r1(s.VOX)); cols['v0'].append(r1(s.VOX_0)); cols['dv'].append(r1(s.d_VOX))
        cols['dpp'].append(r1(s.d_PP)); cols['dpa'].append(r1(s.d_part)); cols['pa'].append(r1(s.part))
        cols['renta'].append(None if pd.isna(s.renta_uc) else int(s.renta_uc)); cols['votos'].append(None if pd.isna(s.vVOX) else int(s.vVOX)); cols['censo'].append(None if pd.isna(s.censo) else int(s.censo))
        for r in rs: polys.append([i, r])
    print(zona, n0, 'secciones con geometría,', n1, 'con datos del 29N')

# centro de cada municipio / distrito (media de vértices ponderada, suficiente para encuadrar la cámara)
acc = {}
for i, r in polys:
    a = np.cumsum(np.array(r).reshape(-1, 2), axis=0) / S
    k = muns[cols['m'][i]]; acc.setdefault(k, []).append(a.mean(axis=0))
cent = {k: [round(float(x), 4) for x in np.mean(v, axis=0)] for k, v in acc.items()}

# provincias: voto a Vox 29N y 23J con todas las secciones (sin voto exterior)
pv = json.loads((REPO / 'generales-2026/data/provincias.json').read_text())
R23 = pd.read_csv(CRUCE / 'datos/resultados_2023_07.csv', dtype={'tract_code': str})
R26 = pd.read_csv(CRUCE / 'datos/resultados_2026_11.csv', dtype={'tract_code': str})
def prov(df):
    df = df.assign(prov=df.tract_code.str[:2]); g = df.groupby('prov')[['VOX', 'candidaturas', 'blancos']].sum()
    return g.VOX / (g.candidaturas + g.blancos)
v23, v26 = prov(R23), prov(R26)
SIN_LISTA_23 = {'38'}  # Vox no se presentó en Santa Cruz de Tenerife en 2023
nomprov = P.groupby('prov').provincia.first().to_dict()
provs = []
for cod, partes in zip(pv['cod'], pv['poly']):
    provs.append({'cod': cod, 'n': nomprov.get(cod, cod), 'v': r1(v26.get(cod)), 'v0': None if cod in SIN_LISTA_23 else r1(v23.get(cod)),
                  'r': anillos(partes, pv['S'], 0.004)})

OUT.write_text(json.dumps({'S': S, 'muns': muns, 'cent': cent, 'cols': cols, 'polys': polys, 'provs': provs}, separators=(',', ':'), ensure_ascii=False))
print(OUT, f'{OUT.stat().st_size / 1e6:.2f} MB', len(cols['cod']), 'secciones')


# ---- valores de todas las secciones, un fichero por provincia, para el paso «Tu turno» (la geometría la pone el sitio:
# generales-2026/data/sec/<pp>.json). Por código: [municipio, voto Vox 29N, voto Vox 23J, cambio, votos Vox 29N]
PD = OUT.parent / 'prov'; PD.mkdir(exist_ok=True)
for pr, e in P.groupby('prov'):
    ms = sorted(e.municipio.dropna().unique().tolist()); im = {m: k for k, m in enumerate(ms)}
    cod = {r.tract_code: [im.get(r.municipio, -1), r1(r.VOX), r1(r.VOX_0), r1(r.d_VOX), None if pd.isna(r.vVOX) else int(r.vVOX)]
           for r in e.itertuples() if r.valido}
    (PD / f'{pr}.json').write_text(json.dumps({'m': ms, 'c': cod}, separators=(',', ':'), ensure_ascii=False))
print('prov/', len(list(PD.glob('*.json'))), 'ficheros', sum(f.stat().st_size for f in PD.glob('*.json')) // 1000, 'kB')

# ---- cifras de la pieza (todas desde los votos brutos; se comprueban con verificar.py)
def wr(d, a, b):
    d = d[[a, b, 'censo']].dropna(); w = d.censo; x = d[a]; y = d[b]
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    return float(np.average((x - mx) * (y - my), weights=w) / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))
def quin(D, x, k=5):
    d = D[D.d_VOX.notna() & D[x].notna()].sort_values(x).copy()
    c = d.censo.cumsum() / d.censo.sum(); d['g'] = np.minimum(np.ceil(c * k).astype(int), k).clip(1)
    out = {}
    for g, e in d.groupby('g'):
        f = {'lo': float(e[x].min()), 'hi': float(e[x].max()), 'n': int(len(e))}
        for p in ['VOX', 'PP']:
            f[p] = float(e['v' + p].sum() / e.valido.sum()); f[p + '_0'] = float(e['v' + p + '_0'].sum() / e.valido_0.sum())
        f['part'] = float(e.votantes.sum() / e.censo.sum()); f['part_0'] = float(e.votantes_0.sum() / e.censo_0.sum())
        out[int(g)] = f
    return out
def tot(D):
    c = D[D.d_VOX.notna()]
    return {'n': int(len(c)), 'suben': int((c.d_VOX > 0).sum()), 'VOX_0': float(c.vVOX_0.sum() / c.valido_0.sum()), 'VOX': float(c.vVOX.sum() / c.valido.sum()),
            'PP_0': float(c.vPP_0.sum() / c.valido_0.sum()), 'PP': float(c.vPP.sum() / c.valido.sum()),
            'part_0': float(c.votantes_0.sum() / c.censo_0.sum()), 'part': float(c.votantes.sum() / c.censo.sum()),
            'VOX_todas': float(D.vVOX.sum() / D.valido.sum())}
M = P[P.mun_code == '28079']; Ri = P[P.prov == '26']; EU = P[P.prov.isin(['48', '01'])]
dist = {}
for k, e in M.assign(d=M.tract_code.str[5:7]).groupby('d'):
    c = e[e.d_VOX.notna()]
    dist[DISTRITOS[k]] = {'VOX': float(e.vVOX.sum() / e.valido.sum()), 'dVOX_comp': float(c.vVOX.sum() / c.valido.sum() - c.vVOX_0.sum() / c.valido_0.sum())}
ej = idx.loc['0490201013']
cif = {
    'espana': tot(P),
    'ejido_0490201013': {k: (float(ej[k]) if not isinstance(ej[k], str) else ej[k]) for k in ['censo', 'censo_0', 'poblacion', 'VOX', 'VOX_0', 'vVOX', 'vVOX_0', 'PP', 'PP_0', 'part', 'part_0', 'nacidos_fuera', 'renta_uc']},
    'top_almeria': {c: {'mun': idx.loc[c].municipio, 'VOX': float(idx.loc[c].VOX), 'vVOX': int(idx.loc[c].vVOX)} for c in ['0490201025', '0490201043', '0400302003', '0400305002', '0406601010']},
    'madrid': tot(M), 'madrid_renta': quin(M, 'renta_uc'), 'madrid_r_dvox_renta': wr(M[M.d_VOX.notna()], 'd_VOX', 'renta_uc'),
    'madrid_r_vox_renta': wr(M, 'VOX', 'renta_uc'), 'madrid_distritos': dist,
    'rioja': tot(Ri), 'rioja_dvox': quin(Ri, 'd_VOX'), 'rioja_r_dvox_dpp': wr(Ri[Ri.d_VOX.notna()], 'd_VOX', 'd_PP'),
    'bizkaia': tot(P[P.prov == '48']), 'alava': tot(P[P.prov == '01']), 'euskadi_dpart': quin(EU, 'd_part'),
    'euskadi_r_dvox_dpart': wr(EU[EU.d_VOX.notna()], 'd_VOX', 'd_part'),
}
CIF.write_text(json.dumps(cif, ensure_ascii=False, indent=1))
print(CIF)
