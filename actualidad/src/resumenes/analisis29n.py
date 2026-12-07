"""Herramientas de las piezas de análisis del 29N (1-12 y 2-12-2026): regresión ponderada con errores agrupados por
provincia, gráfico de estimaciones con su intervalo y los porcentajes municipales de noviembre de 2019.

reg(d, y, ...)        MCO (ponderado por electores) con dummies de grupo, controles y efectos fijos; errores CR1 por provincia
intervalos(filas, …)  SVG: punto y raya del 95 % por fila
tabla_municipal()     DataFrame por municipio (sin Santa Cruz de Tenerife): votos de 2023 y del 29N, 2019 (nov.) en %,
                      renta, estudios, provincia y comunidad
"""
import json

import numpy as np
import pandas as pd

import resultados_29n as R
from comun import RAIZ, esc, n

sg = lambda v, d=1: n(abs(v), d) if round(v, d) == 0 else ('+' if v > 0 else '') + n(v, d)


def reg(d, y='dv', wt=True, ctrl=(), fe=None, treat=(), grupo='g'):
    d = d.dropna(subset=[y, *ctrl])
    X, nm = [np.ones(len(d))], ['c']
    for g in treat:
        X.append((d[grupo] == g).astype(float).values); nm.append(g)
    for c in ctrl:
        X.append(d[c].values.astype(float)); nm.append(c)
    if fe:
        for v in sorted(d[fe].unique())[1:]:
            X.append((d[fe] == v).astype(float).values); nm.append('_fe')
    X = np.column_stack(X)
    yy = d[y].values
    w = d.el.values.astype(float) if wt else np.ones(len(d))
    sw = np.sqrt(w)
    Xw = X * sw[:, None]
    b, *_ = np.linalg.lstsq(Xw, yy * sw, rcond=None)
    e = (yy - X @ b) * sw
    XtX = np.linalg.pinv(Xw.T @ Xw)
    meat = np.zeros((X.shape[1],) * 2)
    for _, ix in d.groupby('prov').indices.items():
        s = (Xw[ix] * e[ix][:, None]).sum(0); meat += np.outer(s, s)
    G, k, N = d.prov.nunique(), X.shape[1], len(d)
    se = np.sqrt(np.diag(XtX @ meat @ XtX * G / (G - 1) * (N - 1) / (N - k)))
    out = {nm[i]: (float(b[i]), float(se[i])) for i in range(len(nm)) if nm[i] != '_fe'}
    out['n'] = {g: int((d[grupo] == g).sum()) for g in treat}
    out['N'] = N
    return out


def ic(r, k):
    b, se = r[k]
    return b - 1.96 * se, b + 1.96 * se


def intervalos(filas, etiqueta, W=420, ml=190, lo=-2.0, hi=1.5, alto=24, color='var(--vox)'):
    """filas = [(nombre, b, se, bloque)]; una raya entre bloques."""
    H = alto * len(filas) + 34
    x = lambda v: ml + (v - lo) / (hi - lo) * (W - ml - 12)
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(etiqueta)}">']
    for t in np.arange(lo, hi + 0.01, 0.5 if hi - lo <= 4 else 1):
        o.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="0" y2="{H - 22}" stroke="var(--grid)"/>'
                 f'<text x="{x(t):.1f}" y="{H - 8}" text-anchor="middle" font-size="11">{sg(t) if t else "0"}</text>')
    o.append(f'<line x1="{x(0):.1f}" x2="{x(0):.1f}" y1="0" y2="{H - 22}" stroke="var(--fg)" stroke-dasharray="3 3"/>')
    prev = None
    for i, (nom, b, se, bl) in enumerate(filas):
        y = 6 + i * alto + alto / 2
        if prev is not None and bl != prev:
            o.append(f'<line x1="0" x2="{W}" y1="{y - alto / 2:.1f}" y2="{y - alto / 2:.1f}" stroke="var(--grid)"/>')
        prev = bl
        a, z = max(lo, b - 1.96 * se), min(hi, b + 1.96 * se)
        o.append(f'<text x="{ml - 8}" y="{y + 4:.1f}" text-anchor="end" class="lab" font-size="12">{esc(nom)}</text>'
                 f'<line x1="{x(a):.1f}" x2="{x(z):.1f}" y1="{y:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'
                 f'<circle cx="{x(b):.1f}" cy="{y:.1f}" r="5" fill="{color}" stroke="var(--bg)" stroke-width="1.5"><title>{esc(nom)}: {sg(b, 2)} puntos (de {sg(b - 1.96 * se, 2)} a {sg(b + 1.96 * se, 2)})</title></circle>')
    o.append('</svg>')
    return ''.join(o)


def tabla_municipal(partidos=('VOX', 'PP', 'PSOE'), sin_tenerife=True):
    """Votos por municipio del 29N y de 2023 (el PP de 2023 con UPN en Navarra) y % de noviembre de 2019 (publicado con
    tres decimales sobre votos válidos; se pondera por votantes). Sin Santa Cruz de Tenerife (Vox no tuvo lista en 2023)."""
    M26, M23, MU = R.M26, R.M23, R.MUNI
    mj = json.load(open(RAIZ / 'generales-2026/data/municipios.json'))
    e19 = json.load(open(RAIZ / 'generales-2026/data/e/2019_11.json'))
    df = pd.DataFrame(index=M26.index)
    df['val'], df['val23'] = M26['validos'], M23['validos'].reindex(df.index)
    for k in partidos:
        df[k] = M26[k]
        df[k + '23'] = M23['PP_NAV' if k == 'PP' else k].reindex(df.index)
    p19 = pd.DataFrame({k: 100 * np.array(e19[f'2019_11_{k}'], float) for k in (*partidos, 'CS')}, index=mj['cod'])
    p19['vot'] = np.array(e19['2019_11_part'], float) * np.array(e19['2019_11_censo'], float)
    df = df.join(p19.add_suffix('19'))
    df['el'] = M26['censo']
    df['renta_uc'], df['est'] = MU['renta_uc'].reindex(df.index), 100 * MU['estudios_sup_2021'].reindex(df.index)
    df['lr'], df['le'] = np.log(df.renta_uc), np.log(df.el)
    df['prov'] = df.index.str[:2]
    cc = {c: k for k, (_, _, cs) in R.CCAA.items() for c in cs}
    df['ccaa'] = df.prov.map(cc)
    df = df[((df.prov != '38') | (not sin_tenerife)) & (df.el > 0) & df.val23.notna() & (df.val23 > 0)]
    return df


def cuota(d, k):
    """(% 2019, % 2023, % 29N) de un grupo de municipios: votos sumados entre válidos sumados; 2019, ponderado por votantes."""
    return (float((d[k + '19'] * d.vot19).sum() / d.vot19.sum()), float(100 * d[k + '23'].sum() / d.val23.sum()),
            float(100 * d[k].sum() / d.val.sum()))
