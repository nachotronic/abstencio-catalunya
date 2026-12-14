"""Brecha de participación por renta en las municipales (pieza «Quién vota», párrafo de municipales y europeas).

Mismo cálculo que generales-2026/src/pagina.py (historia): deciles de renta 2023 por sección, ponderados por el censo del 23J;
participación de cada decil = votantes / censo, solo en las secciones con dato. Lo escribe para que la verificación de la pieza
pueda recalcular las cifras (corrección del 14-12-2026: el censo de las municipales contaba dos veces a los extranjeros inscritos).
Fuentes: generales-2026/descargas/secciones.csv (renta y censo del 23J), secciones_municipales_europeas.csv
y resultados_secciones_largo_municipales_europeas.csv (voto a Vox por decil en las municipales de 2023, sobre voto válido).
Uso, desde la raíz: python3 actualidad/src/resumenes/brecha_renta_municipales.py
"""
import json
import pandas as pd

D = 'generales-2026/descargas/'
sec = pd.read_csv(D + 'secciones.csv', dtype={'tract_code': str}, usecols=['tract_code', 'renta_uc', '2023_07_censo'])
me = pd.read_csv(D + 'secciones_municipales_europeas.csv', dtype={'tract_code': str}, low_memory=False)
x = sec[sec.renta_uc.notna() & (sec['2023_07_censo'] > 0)].sort_values('renta_uc')
cum = x['2023_07_censo'].cumsum() / x['2023_07_censo'].sum()
dec = pd.Series((cum * 10).apply(lambda v: min(10, int(-(-v // 1)))).values, index=x.tract_code)
me = me.assign(dec=me.tract_code.map(dec)).dropna(subset=['dec'])
out = {}
for e in ('M2011', 'M2015', 'M2019', 'M2023', 'E2009', 'E2014', 'E2019', 'E2024'):
    y = me[me[f'{e}_part'].notna()]
    g = y.groupby('dec')[[f'{e}_votantes', f'{e}_censo']].sum()
    p = 100 * g[f'{e}_votantes'] / g[f'{e}_censo']
    out[e] = {'pobres': round(float(p.loc[1]), 4), 'ricos': round(float(p.loc[10]), 4), 'brecha': round(float(p.loc[10] - p.loc[1]), 4)}
L = pd.read_csv(D + 'resultados_secciones_largo_municipales_europeas.csv', dtype={'tract_code': str},
                usecols=['tract_code', 'eleccion', 'candidaturas', 'blancos', 'VOX'])
L = L[L.eleccion == 'M2023'].assign(dec=lambda d: d.tract_code.map(dec)).dropna(subset=['dec']).groupby('dec').sum(numeric_only=True)
v = 100 * L.VOX / (L.candidaturas + L.blancos)
out['M2023'].update(vox_pobres=round(float(v.loc[1]), 4), vox_ricos=round(float(v.loc[10]), 4))
json.dump(out, open('actualidad/src/resumenes/datos/brecha_renta_municipales.json', 'w'), indent=1)
print(out)
