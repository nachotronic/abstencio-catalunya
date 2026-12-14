"""Cifras del 29N (generales del 29 de noviembre de 2026) para la pieza de Girona (girona.html y girona-ca.html).

Complementa a src/girona/datos.py (23J de 2023): mismas 536 secciones de la provincia 17 y mismas variables
sociodemográficas, con la participación del 29N. Escribe src/girona/resumen_29n.json.

Uso: python3 src/girona/datos_29n.py [DIR_29N]
  DIR_29N: carpeta con resultados_2026_11.csv y resultados_2023_07.csv (votos por sección, todas las candidaturas,
  censo electoral residente, sin voto exterior; suma de secciones = total municipal de Interior) y covariables_2026.csv
  (población y % de menores del Atlas de Distribución de Renta del INE, 1 de enero de 2024).
  Por defecto /mnt/project-files/cruces-29n/datos.
"""
import sys, json, pathlib
import numpy as np, pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
OUT = ROOT / 'src' / 'girona' / 'resumen_29n.json'
D29 = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('/mnt/project-files/cruces-29n/datos')
CATP = ['08', '17', '25', '43']

cat = pd.read_csv(ROOT / 'data' / 'catalunya_secciones_2023.csv', dtype={'tract_code': str, 'mun_code': str})
r29 = pd.read_csv(D29 / 'resultados_2026_11.csv', dtype={'tract_code': str, 'mun_code': str})
r23 = pd.read_csv(D29 / 'resultados_2023_07.csv', dtype={'tract_code': str, 'mun_code': str})
cov = pd.read_csv(D29 / 'covariables_2026.csv', dtype={'tract_code': str})
r29 = r29[r29.tract_code.str[:2].isin(CATP)]
r23 = r23[r23.tract_code.str[:2].isin(CATP)]
assert (r29.votantes == r29.blancos + r29.nulos + r29.candidaturas).all(), 'votantes != blancos + nulos + candidaturas'
assert set(r23.tract_code) == set(cat.tract_code), 'las secciones de 2023 no coinciden'
# control: 2023 de este fichero = 2023 de la pieza
chk = cat.set_index('tract_code')[['electorate', 'voters']].join(r23.set_index('tract_code')[['censo', 'votantes']])
assert (chk.voters == chk.votantes).all() and ((chk.electorate - chk.censo).abs() <= 3).all(), '2023 no cuadra con catalunya_secciones_2023.csv'
# (el censo de 75 secciones catalanas difiere en 1-3 electores entre las dos fuentes; los votos son idénticos)

# Seccionado: el 29N tiene secciones nuevas (divisiones). Una sección es comparable si existe en los dos años y su censo
# cambia menos de un 15 %. Las demás se agrupan por distrito (secciones de 2023 no comparables + secciones nuevas del
# mismo distrito) y cada sección de 2023 del grupo recibe la participación del grupo (solo para el mapa, no para el modelo).
r29['dist'] = r29.tract_code.str[:7]
e23 = cat.set_index('tract_code').electorate
c29 = r29.set_index('tract_code')
comun = c29.index.intersection(e23.index)
ratio = c29.censo.reindex(comun) / e23.reindex(comun)
comparable = set(ratio[(ratio > 0.85) & (ratio < 1.15)].index)
nuevas = set(c29.index) - set(e23.index)
grupo = {}
for dist in sorted({t[:7] for t in (set(e23.index) - comparable) | nuevas}):
    viejas = [t for t in e23.index if t[:7] == dist and t not in comparable]
    nuevas_d = [t for t in c29.index if t[:7] == dist and t not in comparable]
    cz, vz, ez = c29.censo.reindex(nuevas_d).sum(), c29.votantes.reindex(nuevas_d).sum(), e23.reindex(viejas).sum()
    for t in viejas:
        grupo[t] = dict(cens29=float(cz), vot29=float(vz), ratio=float(cz / ez) if ez else None, secciones=len(nuevas_d))
sec = c29.reindex(sorted(comparable))[['censo', 'votantes', 'blancos', 'nulos', 'candidaturas']]
sec.columns = ['cens29', 'vot29', 'bl29', 'nu29', 'cand29']
d = cat.merge(sec.reset_index(), on='tract_code', how='left')
d['comparable'] = d.tract_code.isin(comparable)
d = d.merge(r23[['tract_code', 'blancos', 'nulos']].rename(columns={'blancos': 'bl23', 'nulos': 'nu23'}), on='tract_code')
d = d.merge(cov[['tract_code', 'poblacion', 'menores18']], on='tract_code', how='left')
d['prov'] = d.tract_code.str[:2]
d['t29'] = d.vot29 / d.cens29
d['dt'] = d.t29 - d.turnout
# adultos a 1-1-2024 (Atlas de Renta, seccionado antiguo = el de 2023); si falta, la población de 2023
d['ad29'] = (d.poblacion * (1 - d.menores18)).fillna(d.adults)
d['sin29'] = (d.ad29 - d.cens29).clip(lower=0)
# totales por municipio con TODAS las secciones del 29N (también las nuevas)
r29['prov'] = r29.tract_code.str[:2]
M29 = r29.groupby('mun_code')[['censo', 'votantes', 'blancos', 'nulos']].sum()
# adultos a 1-1-2024 por municipio, con todas las secciones del Atlas de Renta de 2024 (no solo las que cruzan con 2023)
c24 = cov[cov.demo_anyo == 2024]
AD24M = (c24.poblacion * (1 - c24.menores18)).groupby(c24.tract_code.str[:5]).sum()
g = d[d.prov == '17'].copy()
COM = json.load(open(ROOT / 'src' / 'girona' / 'comarcas.json'))
g['com'] = g.mun_code.map(COM)
popm = g.groupby('mun_code').population.sum()


def s(x):
    """Agregados de un conjunto de secciones de 2023. El 29N se toma por municipios completos (todas sus secciones de 2026)."""
    mu = x.mun_code.unique(); pv = x.prov.unique()
    full = x.groupby('mun_code').size().reindex(mu) == d[d.mun_code.isin(mu)].groupby('mun_code').size().reindex(mu)
    if len(x) == (d.prov.isin(pv)).sum():  # provincias enteras: todas las secciones del 29N y todos los adultos de 2024
        z = r29[r29.prov.isin(pv)]; cens29, vot29 = float(z.censo.sum()), float(z.votantes.sum())
        ad = AD24M[AD24M.index.str[:2].isin(pv)]
        ad29 = float(ad.sum()); sin29 = float(sum(max(a_ - M29.censo.get(m, 0), 0) for m, a_ in ad.items()))
    elif full.all() and M29.index.isin(mu).sum() == len(mu) and AD24M.index.isin(mu).sum() == len(mu):  # municipios enteros
        cens29, vot29 = float(M29.censo.reindex(mu).sum()), float(M29.votantes.reindex(mu).sum())
        ad29 = float(AD24M.reindex(mu).sum()); sin29 = float(sum(max(AD24M[m] - M29.censo[m], 0) for m in mu))
    else:  # grupos que parten municipios (cuartiles, ciudad por renta): solo secciones comparables
        x = x[x.comparable]; cens29, vot29 = float(x.cens29.sum()), float(x.vot29.sum()); sin29 = float(x.sin29.sum()); ad29 = float(x.ad29.sum())
    return dict(t29=vot29 / cens29, t23=x.voters.sum() / x.electorate.sum(), cens29=cens29, vot29=vot29,
                cens23=float(x.electorate.sum()), vot23=float(x.voters.sum()),
                vota29=vot29 / ad29, sin29=sin29 / ad29, ad29=ad29,
                vota23=x.voters.sum() / x.adults.sum(), sin23=x.sin_derecho.sum() / x.adults.sum(), ad23=float(x.adults.sum()),
                # con la población de 2023 (misma base que la pieza), para separar el cambio de población del de voto
                vota29_pob23=vot29 / x.adults.sum())


R = dict(n_sec23=len(g), n_sec29=int((r29.prov == '17').sum()), n_comparables=int(g.comparable.sum()), n_agrupadas=int(sum(t[:2] == '17' for t in grupo)),
         sin_pob_2024=int(g.poblacion.isna().sum()))
R['prov'] = s(g)
R['cat'] = s(d)
R['provincias'] = {p: s(x) for p, x in d.groupby('prov')}
TOWNS = ['Salt', 'Lloret de Mar', "Castelló d'Empúries", 'Figueres', 'Olot', 'Girona', 'Banyoles', 'Roses', "Castell d'Aro, Platja d'Aro i s'Agaró"]
R['towns'] = {t: s(g[g.mun_name == t]) for t in TOWNS}
rural = g[g.mun_code.map(popm) < 2000]
R['rural'] = dict(s(rural), n=int(rural.mun_code.nunique()))
g['size'] = pd.cut(g.mun_code.map(popm), [0, 2000, 10000, 30000, 1e7], labels=['< 2.000', '2.000–10.000', '10.000–30.000', '> 30.000'])
R['size'] = {str(k): s(x) for k, x in g.groupby('size', observed=True)}
R['comarcas'] = {k: s(x) for k, x in g.groupby('com')}
m = g.groupby(['mun_code', 'mun_name'])
mm = pd.DataFrame({k: dict(s(x), pop=float(x.population.sum())) for (c, k), x in m}).T
R['muni10k'] = mm[mm['pop'] > 10000].sort_values('vota29')[['pop', 't29', 't23', 'vota29', 'sin29', 'vota23']].reset_index().rename(columns={'index': 'mun_name'}).to_dict('records')
R['mun_t29_min'] = mm.sort_values('t29')[['t29', 'cens29']].head(5).reset_index().rename(columns={'index': 'mun_name'}).to_dict('records')
R['mun_t29_max'] = mm.sort_values('t29')[['t29', 'cens29']].tail(5).reset_index().rename(columns={'index': 'mun_name'}).to_dict('records')
R['secciones_subieron'] = float((g[g.comparable].dt > 0).mean())


# ---- quintiles por variable (mismas variables que la pieza)
def q(c, n=5):
    return [dict(lo=float(x[c].min()), hi=float(x[c].max()), t29=x.vot29.sum() / x.cens29.sum(), t23=x.voters.sum() / x.electorate.sum(),
                 vota29=x.vot29.sum() / x.ad29.sum(), sin29=x.sin29.sum() / x.ad29.sum(), n=len(x)) for _, x in gk.groupby(pd.qcut(gk[c], n, labels=False))]


gk = g[g.comparable]  # análisis por sección: solo secciones comparables
R['quint'] = {c: q(c) for c in ['net_income_equiv', 'pct_foreign', 'pct_higher_ed_completed', 'unemployment_rate', 'mean_age']}

# ---- modelo: el mismo de la pieza (MCO ponderada por censo, variables estandarizadas, IC bootstrap), con la participación del 29N
X = ['pct_higher_ed_completed', 'unemployment_rate', 'mean_age', 'pct_foreign', 'pct_secondary', 'pct_naturalized', 'pct_rented', 'net_income_equiv']
dm = g.dropna(subset=X + ['turnout', 't29']).copy()
Z = (dm[X] - dm[X].mean()) / dm[X].std(); Z.insert(0, 'c', 1)


def ols(ycol, wcol, cols=None, boot=500):
    Zc = Z if cols is None else Z[['c'] + cols]
    W = np.sqrt(dm[wcol].values); A = Zc.values * W[:, None]; y = dm[ycol].values * W
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    rng = np.random.default_rng(1)
    bs = [np.linalg.lstsq(A[ix], y[ix], rcond=None)[0] for ix in [rng.integers(0, len(dm), len(dm)) for _ in range(boot)]] if boot else [b]
    se = np.std(bs, axis=0)
    pred = Zc.values @ b; yy = dm[ycol]; w = dm[wcol]
    r2 = 1 - ((yy - pred) ** 2 * w).sum() / (((yy - np.average(yy, weights=w)) ** 2) * w).sum()
    names = list(Zc.columns[1:])
    order = np.argsort(-np.abs(b[1:]))
    return dict(r2=float(r2), n=len(dm), coef=[dict(var=names[i], b=float(b[i + 1] * 100), se=float(se[i + 1] * 100), sd=float(dm[names[i]].std())) for i in order])


R['reg29'] = ols('t29', 'cens29')
R['reg23'] = ols('turnout', 'electorate')      # control: tiene que dar lo mismo que resumen.json
R['reg_cambio'] = ols('dt', 'cens29')         # qué explica cuánto subió la participación de 2023 al 29N
# renta y estudios por separado: cada una sola, y cada una controlando por la otra
R['renta_estudios'] = {
    'solo_renta': ols('t29', 'cens29', ['net_income_equiv'], 300),
    'solo_estudios': ols('t29', 'cens29', ['pct_higher_ed_completed'], 300),
    'renta_y_estudios': ols('t29', 'cens29', ['net_income_equiv', 'pct_higher_ed_completed'], 300),
    'renta_estudios_paro': ols('t29', 'cens29', ['net_income_equiv', 'pct_higher_ed_completed', 'unemployment_rate'], 300),
}
R['corr29'] = {v: float(dm[[v, 't29']].corr().iloc[0, 1]) for v in X}
R['corr_renta_estudios'] = float(dm[['net_income_equiv', 'pct_higher_ed_completed']].corr().iloc[0, 1])

# renta a igualdad de estudios: quintiles de renta dentro de cada tercil de estudios
dm['qe'] = pd.qcut(dm.pct_higher_ed_completed, 3, labels=['estudios bajos', 'estudios medios', 'estudios altos'])
R['renta_dentro_estudios'] = {str(k): [float(z.vot29.sum() / z.cens29.sum()) for _, z in x.groupby(pd.qcut(x.net_income_equiv, 3, labels=False))]
                              for k, x in dm.groupby('qe', observed=True)}
dm['qr'] = pd.qcut(dm.net_income_equiv, 3, labels=['renta baja', 'renta media', 'renta alta'])
R['estudios_dentro_renta'] = {str(k): [float(z.vot29.sum() / z.cens29.sum()) for _, z in x.groupby(pd.qcut(x.pct_higher_ed_completed, 3, labels=False))]
                              for k, x in dm.groupby('qr', observed=True)}


# efectos fijos de comarca y de municipio, errores agrupados por municipio
def ols_fe(fe, ycol='t29', wcol='cens29'):
    W = np.sqrt(dm[wcol].values); y = dm[ycol].values * W
    Dm = pd.get_dummies(dm[fe] if fe != 'com' else dm.mun_code.map(COM), drop_first=True, dtype=float)
    M = np.column_stack([Z.values, Dm.values]); Aw = M * W[:, None]
    bb, *_ = np.linalg.lstsq(Aw, y, rcond=None)
    u = (dm[ycol].values - M @ bb) * W
    inv = np.linalg.pinv(Aw.T @ Aw); cl = pd.factorize(dm.mun_code)[0]; G = cl.max() + 1
    S = np.zeros_like(inv)
    for k in range(G):
        sk = Aw[cl == k].T @ u[cl == k]; S += np.outer(sk, sk)
    V = inv @ S @ inv * G / (G - 1) * (len(dm) - 1) / (len(dm) - M.shape[1])
    return [dict(var=X[i], b=float(bb[i + 1] * 100), se=float(np.sqrt(V[i + 1, i + 1]) * 100)) for i in range(len(X))]


R['reg29_fe'] = {'comarca': ols_fe('com'), 'municipio': ols_fe('mun_code')}

# ---- quintiles de renta: brecha entre el 20 % más pobre y el más rico, 2023 y 29N
R['brecha_renta'] = dict(q1_23=R['quint']['net_income_equiv'][0]['t23'], q5_23=R['quint']['net_income_equiv'][-1]['t23'],
                         q1_29=R['quint']['net_income_equiv'][0]['t29'], q5_29=R['quint']['net_income_equiv'][-1]['t29'])

# ---- voto independentista de 2019: participación 2019N, 2023 y 29N por cuartil
gi = gk.dropna(subset=['indep_share19']).copy(); gi['q4'] = pd.qcut(gi.indep_share19, 4, labels=False)
R['indep'] = [dict(lo=float(x.indep_share19.min()), hi=float(x.indep_share19.max()),
                   t19=float((x.t2019_11 * x.electorate).sum() / x.dropna(subset=['t2019_11']).electorate.sum()),
                   t23=float(x.voters.sum() / x.electorate.sum()), t29=float(x.vot29.sum() / x.cens29.sum()),
                   nb23=float((x.bl23 + x.nu23).sum() / x.electorate.sum()), nb29=float((x.bl29 + x.nu29).sum() / x.cens29.sum()))
              for _, x in gi.groupby('q4')]
R['hist_prov'] = [float((g[c] * g.electorate).sum() / g.dropna(subset=[c]).electorate.sum()) for c in ['t2015_12', 't2016_06', 't2019_04', 't2019_11']] + [R['prov']['t23'], R['prov']['t29']]
R['hist_comarca'] = {k: [float((x.t2019_11 * x.electorate).sum() / x.dropna(subset=['t2019_11']).electorate.sum()), s(x)['t23'], s(x)['t29']] for k, x in g.groupby('com')}

# ---- secciones con menos participación el 29N
g['rank29'] = g.t29.rank(); g['rank23'] = g.turnout.rank()
R['low29'] = g[g.cens29 > 300].sort_values('t29').head(10)[['tract_code', 'mun_name', 't29', 'turnout', 'cens29', 'vot29', 'net_income_equiv',
                                                            'pct_foreign', 'pct_higher_ed_completed', 'unemployment_rate', 'ad29', 'sin29']].to_dict('records')
R['high_dt'] = g[g.cens29 > 300].sort_values('dt', ascending=False).head(10)[['tract_code', 'mun_name', 't29', 'turnout', 'dt', 'net_income_equiv']].to_dict('records')
R['low_dt'] = g[g.cens29 > 300].sort_values('dt').head(5)[['tract_code', 'mun_name', 't29', 'turnout', 'dt']].to_dict('records')
R['rank_fig'] = dict(t29=int(g.set_index('tract_code').rank29['1706601005']), t23=int(g.set_index('tract_code').rank23['1706601005']))

# ---- ciudad de Girona y otras ciudades: quintiles de renta
gc = gk[gk.mun_name == 'Girona']
R['girona_quint'] = [dict(lo=float(x.net_income_equiv.min()), t29=x.vot29.sum() / x.cens29.sum(), t23=x.voters.sum() / x.electorate.sum(), n=len(x))
                     for _, x in gc.groupby(pd.qcut(gc.net_income_equiv, 5, labels=False))]
R['girona_range'] = dict(min=float(gc.t29.min()), max=float(gc.t29.max()), n=len(gc), min_code=gc.loc[gc.t29.idxmin(), 'tract_code'])
R['ciudades_quint'] = {}
for c in ['Barcelona', 'Girona', 'Lleida', 'Tarragona', 'Reus', 'Sabadell', 'Terrassa']:
    x = d[(d.mun_name == c) & d.comparable].dropna(subset=['net_income_equiv'])
    t = x.groupby(pd.qcut(x.net_income_equiv, 5, labels=False)).apply(lambda z: pd.Series(dict(t29=z.vot29.sum() / z.cens29.sum(), t23=z.voters.sum() / z.electorate.sum())))
    R['ciudades_quint'][c] = dict(q1_29=float(t.t29.iloc[0]), q5_29=float(t.t29.iloc[-1]), q1_23=float(t.t23.iloc[0]), q5_23=float(t.t23.iloc[-1]), n=len(x))

# ---- por sección, para el mapa (participación 29N, cambio y adultos)
R['secciones'] = {r.tract_code: [int(r.cens29), int(r.vot29), round(float(r.t29), 4), round(float(r.dt), 4), 1, round(float(r.ad29), 1)] for r in g[g.comparable].itertuples()}
adg = {}
for t, v in grupo.items():
    if t[:2] == '17':
        k = (v['cens29'], v['vot29']); adg[k] = adg.get(k, 0) + float(g.set_index('tract_code').ad29[t])
for t, v in grupo.items():
    if t[:2] == '17':
        t23 = float(g.set_index('tract_code').turnout[t]); t29 = v['vot29'] / v['cens29']
        R['secciones'][t] = [int(v['cens29']), int(v['vot29']), round(t29, 4), None, 0, round(adg[(v['cens29'], v['vot29'])], 1)]
R['grupos'] = {t: v for t, v in grupo.items() if t[:2] == '17'}
qi5 = pd.qcut(g.net_income_equiv, 5, labels=False); qi10 = pd.qcut(g.net_income_equiv, 10, labels=False)
R['evo_q29'] = [round(float(x.vot29.sum() / x.cens29.sum()), 4) for _, x in g[g.comparable].groupby(qi5[g.comparable])]
R['deciles29'] = [dict(lo=float(x.net_income_equiv.min()), hi=float(x.net_income_equiv.max()), t29=round(float(x.vot29.sum() / x.cens29.sum()), 3), n=len(x))
                  for _, x in g[g.comparable].groupby(qi10[g.comparable])]
# la sección de Figueres que menos vota: puesto en cada elección (1 = la que menos) contando el 29N
R['rank_fig']['secciones29'] = int(g.t29.notna().sum())

json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1, default=float)

# ---- resumen en pantalla
f = lambda v: round(float(v) * 100, 1)
print({k: R[k] for k in ['n_sec23', 'n_sec29', 'n_comparables', 'n_agrupadas', 'sin_pob_2024']}, 'grupos', R['grupos'])
for k, v in [('Girona', R['prov']), ('Cataluña', R['cat'])] + [(p, R['provincias'][p]) for p in CATP]:
    print(k, 't23', f(v['t23']), 't29', f(v['t29']), 'vota23', f(v['vota23']), 'vota29', f(v['vota29']), 'sin29', f(v['sin29']),
          '| pob23: vota29', f(v['vota29_pob23']))
for t, v in R['towns'].items():
    print(t, 't23', f(v['t23']), 't29', f(v['t29']), 'vota29', f(v['vota29']), 'sin29', f(v['sin29']), 'pob23 vota', f(v['vota29_pob23']))
print('rural', R['rural']['n'], f(R['rural']['t29']), f(R['rural']['vota29']), f(R['rural']['sin29']))
print('size', {k: (f(v['t23']), f(v['t29'])) for k, v in R['size'].items()})
print('comarcas', {k: (f(v['t23']), f(v['t29']), f(v['vota29']), f(v['sin29'])) for k, v in R['comarcas'].items()})
print('muni10k', [(r['mun_name'], f(r['vota29']), f(r['sin29']), f(r['t29'])) for r in R['muni10k']])
print('mun min', [(r['mun_name'], f(r['t29']), r['cens29']) for r in R['mun_t29_min']], 'max', [(r['mun_name'], f(r['t29']), r['cens29']) for r in R['mun_t29_max']])
print('secciones que suben', f(R['secciones_subieron']))
print('quint', {k: [(f(z['t23']), f(z['t29'])) for z in v] for k, v in R['quint'].items()})
for k in ['reg23', 'reg29', 'reg_cambio']:
    print(k, round(R[k]['r2'], 3), R[k]['n'], [(c['var'], round(c['b'], 2), round(c['se'], 2)) for c in R[k]['coef']])
print('reg29_fe', {k: [(c['var'], round(c['b'], 2), round(c['se'], 2)) for c in v] for k, v in R['reg29_fe'].items()})
print('renta/estudios', {k: (round(v['r2'], 3), [(c['var'], round(c['b'], 2), round(c['se'], 2)) for c in v['coef']]) for k, v in R['renta_estudios'].items()}, 'corr', round(R['corr_renta_estudios'], 3))
print('renta dentro estudios', {k: [f(x) for x in v] for k, v in R['renta_dentro_estudios'].items()})
print('estudios dentro renta', {k: [f(x) for x in v] for k, v in R['estudios_dentro_renta'].items()})
print('corr29', {k: round(v, 3) for k, v in R['corr29'].items()})
print('brecha', {k: f(v) for k, v in R['brecha_renta'].items()})
print('indep', [(f(z['lo']), f(z['hi']), f(z['t19']), f(z['t23']), f(z['t29']), round(z['nb23'] * 100, 2), round(z['nb29'] * 100, 2)) for z in R['indep']])
print('hist prov', [f(x) for x in R['hist_prov']])
print('hist comarca', {k: [f(x) for x in v] for k, v in R['hist_comarca'].items()})
print('low29', [(r['tract_code'], r['mun_name'], f(r['t29']), f(r['turnout'])) for r in R['low29']])
print('high dt', [(r['tract_code'], r['mun_name'], f(r['turnout']), f(r['t29']), r['net_income_equiv']) for r in R['high_dt']])
print('low dt', [(r['tract_code'], r['mun_name'], f(r['turnout']), f(r['t29'])) for r in R['low_dt']])
print('rank figueres', R['rank_fig'])
print('girona quint', [(z['lo'], f(z['t23']), f(z['t29']), z['n']) for z in R['girona_quint']], R['girona_range'])
print('ciudades', {k: (f(v['q1_23']), f(v['q5_23']), f(v['q1_29']), f(v['q5_29'])) for k, v in R['ciudades_quint'].items()})

# ---- CSV de descarga: participación del 29N por sección de 2023 (data/girona_secciones_29n.csv)
csv = pd.DataFrame([dict(tract_code=t, mun_name=g.set_index('tract_code').mun_name[t], censo_29n=v[0], votantes_29n=v[1], participacion_29n=v[2],
                         participacion_23j=round(float(g.set_index('tract_code').turnout[t]), 4), cambio_puntos=None if v[3] is None else round(v[3] * 100, 2),
                         limites_2023=bool(v[4]), secciones_2026=1 if v[4] else R['grupos'][t]['secciones']) for t, v in sorted(R['secciones'].items())])
csv.to_csv(ROOT / 'data' / 'girona_secciones_29n.csv', index=False)
