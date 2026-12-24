"""Datos de las once piezas de los partidos nacionales en las municipales de 2023, de cara al 23-M de 2027.

Nacho, 22-12-2026: «Y algo general de los partidos nacionales?»; 23-12-2026, sobre los once titulares: «Hazlos todos».

Fuentes (fuera del repositorio; este script deja en él solo lo que usan las piezas):
- Ficheros oficiales de Interior de las municipales del 28-5-2023 (04202305_MUNI.zip) y del 26-5-2019 (04201905_MUNI.zip),
  área de descargas de infoelectoral.interior.gob.es. Se leen los ficheros 03 (candidaturas, con el código de acumulación
  nacional de cada una), 04 (candidatos, con el sexo y si salió elegido), 06 (votos y concejales de cada candidatura en los
  municipios de más de 250 habitantes, listas cerradas) y 12 (votos y elección de cada candidato en los de 250 o menos, listas
  abiertas). La suma de concejales da los 66.976 oficiales de 2023 y los 66.982 de 2019.
- El partido de cada lista es el código de acumulación nacional que le pone Interior (PP 000006, PSOE 000030, Vox 000007,
  Ciudadanos 000027 en 2023; 001522, 001287, 005779 y 001532 en 2019): incluye al PSC y a las federaciones del PSOE, y deja
  fuera las coaliciones con otro código (Ciudadanos-Tú Aragón, UPN). Podemos: las listas con «PODEM» en las siglas o el nombre.
- 29N: escrutinio provisional sin voto exterior, de resultados_29n.py. Generales de 2023, igual.
- Votos válidos de 2023 por municipio (candidaturas y blancos): datos/municipales_23m.csv (municipales_23m_datos.py).
- Gobiernos PP-Vox con nombre: las listas de vox_gobierna_29n.py (Público y Newtral).

Salida: actualidad/src/resumenes/datos/partidos_23m.json
Uso, desde la raíz: python3 actualidad/src/resumenes/partidos_23m_datos.py [zip_2023] [zip_2019]
"""
import collections
import io
import json
import re
import sys
import zipfile

import pandas as pd

import resultados_29n as R
from comun import RAIZ
from territorios_rutas import CCAA, PROV_CCAA

Z23 = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/municipales-2027/fuentes/04202305_MUNI.zip'
Z19 = sys.argv[2] if len(sys.argv) > 2 else '/mnt/project-files/uploads/hearth/bd91ea58-bcea-4f5e-8609-caeb829e27e0'
OUT = RAIZ / 'actualidad/src/resumenes/datos/partidos_23m.json'
CODIGOS = {2023: {'000006': 'PP', '000030': 'PSOE', '000007': 'VOX', '000027': 'CS'},
           2019: {'001522': 'PP', '001287': 'PSOE', '005779': 'VOX', '001532': 'CS'}}
PARTIDOS = ['PP', 'PSOE', 'VOX', 'CS', 'PODEM']


def lee(ruta, anio):
    """Una fila por candidatura y municipio: votos, concejales, mujeres elegidas, listas abiertas o no."""
    z = zipfile.ZipFile(ruta)
    yy = '04' + str(anio)[2:] + '05'
    txt = lambda k: io.TextIOWrapper(z.open(f'{k}{yy}.DAT'), encoding='latin-1')
    C = {}
    for l in txt('03'):
        C[l[8:14]] = (l[14:64].strip(), l[64:214].strip(), l[226:232])
    filas = {}
    for l in txt('06'):
        if l[14:16] != '99':
            continue
        filas[(l[9:14], l[16:22])] = dict(votos=int(l[22:30]), electos=int(l[30:33]), abierta=False, mujeres=0)
    for l in txt('12'):
        l = l.rstrip('\r\n')
        if len(l) < 100:
            continue
        k = (l[9:14], l[14:20])
        f = filas.setdefault(k, dict(votos=0, electos=0, abierta=True, mujeres=0))
        if l[-1] == 'S':
            f['electos'] += 1
            f['mujeres'] += l[100] == 'F'
    for l in txt('04'):   # mujeres elegidas en las listas cerradas: titulares (T) elegidos (S)
        l = l.rstrip('\r\n')
        if l[24] != 'T' or l[-1] != 'S':
            continue
        k = (l[9:11] + l[12:15], l[15:21])
        if k in filas and not filas[k]['abierta']:
            filas[k]['mujeres'] += l[100] == 'F'
    D = pd.DataFrame([dict(ine=i, cand=c, **f) for (i, c), f in filas.items()])
    D['sig'] = D.cand.map(lambda c: C[c][0])
    D['nom'] = D.cand.map(lambda c: C[c][1])
    D['p'] = D.cand.map(lambda c: CODIGOS[anio].get(C[c][2], 'X'))
    pod = (D.sig.str.upper().str.contains('PODEM') | D.nom.str.upper().str.contains('PODEM')) & (D.p == 'X')
    D.loc[pod, 'p'] = 'PODEM'
    # presencia (implantación): también las coaliciones con las siglas del partido que Interior cuenta con otro código
    # (2023: AV-SLT-PP en Santa Lucía de Tirajana, PP-AV, PP-SOMOS; PSIB-PSOE-EUIB, PSOE-IU Berceo…)
    D['pres'] = D.p
    sg = D.sig.str.upper()
    D.loc[(D.p == 'X') & (sg.str.contains(r'(?:^|[-\s])PP(?:[-\s]|$)') | D.nom.str.upper().str.contains('PARTIDO POPULAR')), 'pres'] = 'PP'
    D.loc[(D.p == 'X') & sg.str.contains(r'PSOE|^PSC\b|PSIB|PSPV|PSDEG|PSE-EE|^PSN\b'), 'pres'] = 'PSOE'
    return D


def ganador(D):
    """Lista más votada de cada municipio por partido (en listas abiertas, la de más concejales); empate si los dos primeros igualan."""
    out = {}
    for ine, g in D.groupby('ine'):
        k = 'electos' if g.abierta.iloc[0] else 'votos'
        g = g.sort_values(k, ascending=False)
        out[ine] = 'EMPATE' if len(g) > 1 and g[k].iloc[0] == g[k].iloc[1] else (g.p.iloc[0] if g.p.iloc[0] != 'X' else 'OTRA')
    return pd.Series(out)


def absoluta(D):
    t = D.groupby('ine').electos.sum()
    m = D.sort_values('electos', ascending=False).groupby('ine').head(1).set_index('ine')
    m = m[m.electos * 2 > t.reindex(m.index)]
    return m.p.replace({'X': 'OTRA'})


D23, D19 = lee(Z23, 2023), lee(Z19, 2019)
M = pd.read_csv(RAIZ / 'actualidad/src/resumenes/datos/municipales_23m.csv', dtype={'cod': str}).set_index('cod')
MUN = R.MUNI
nombre = lambda c: str(MUN.at[c, 'municipio']) if c in MUN.index else str(M.at[c, 'municipio'])
O = {'fuentes_zip': {'2023': '04202305_MUNI.zip', '2019': '04201905_MUNI.zip'}}

# ------------------------------------------------------------------ 1. concejales, listas y mujeres, 2019 y 2023
for anio, D in ((2023, D23), (2019, D19)):
    a = str(anio)
    O[a] = dict(total_concejales=int(D.electos.sum()), municipios=int(D.ine.nunique()), total_mujeres=int(D.mujeres.sum()),
                concejales={}, listas={}, mujeres={}, con_concejal={}, mas_votada={}, absolutas={})
    G, A = ganador(D), absoluta(D)
    for p in PARTIDOS:
        s = D[D.p == p]
        O[a]['concejales'][p] = int(s.electos.sum())
        O[a]['listas'][p] = int(s.ine.nunique())
        O[a]['mujeres'][p] = int(s.mujeres.sum())
        O[a]['con_concejal'][p] = int(s[s.electos > 0].ine.nunique())
        O[a]['mas_votada'][p] = int((G == p).sum())
        O[a]['absolutas'][p] = int((A == p).sum())
    O[a]['mas_votada']['OTRA'] = int((G == 'OTRA').sum())
    O[a]['mas_votada']['EMPATE'] = int((G == 'EMPATE').sum())
    O[a]['absolutas']['OTRA'] = int((A == 'OTRA').sum())
    O[a]['mas_votada_abiertas'] = {p: int(((G == p) & G.index.isin(D[D.abierta].ine)).sum()) for p in PARTIDOS}
G23, A23 = ganador(D23), absoluta(D23)

# ------------------------------------------------------------------ 2. votos y concejales en las listas cerradas (2023), por tamaño
C23 = D23[~D23.abierta]
cerr = sorted(C23.ine.unique())
VAL = M.validos.reindex(cerr)
O['cerradas'] = dict(municipios=len(cerr), validos=int(VAL.sum()), concejales=int(C23.electos.sum()), votos={}, concejales_p={})
for p in PARTIDOS:
    s = C23[C23.p == p]
    O['cerradas']['votos'][p] = int(s.votos.sum())
    O['cerradas']['concejales_p'][p] = int(s.electos.sum())
TRAMOS = [(251, 1000, 'De 251 a 1.000'), (1001, 5000, 'De 1.001 a 5.000'), (5001, 20000, 'De 5.001 a 20.000'),
          (20001, 100000, 'De 20.001 a 100.000'), (100001, 10 ** 8, 'Más de 100.000')]
pob = M.pob22
O['tramos'] = []
for lo, hi, et in TRAMOS:
    ms = [c for c in cerr if lo <= pob.get(c, 0) <= hi]
    s = C23[C23.ine.isin(ms)]
    f = dict(tramo=et, municipios=len(ms), validos=int(VAL.reindex(ms).sum()), concejales=int(s.electos.sum()),
             votos_por_concejal=round(VAL.reindex(ms).sum() / s.electos.sum(), 1))
    for p in ('PP', 'PSOE', 'VOX'):
        q = s[s.p == p]
        f[p] = dict(votos=int(q.votos.sum()), concejales=int(q.electos.sum()), listas=int(q.ine.nunique()))
    O['tramos'].append(f)
rk = C23.groupby('ine').votos.rank(ascending=False, method='min')
O['vox_puesto'] = {str(int(k)): int(v) for k, v in rk[C23.p == 'VOX'].value_counts().sort_index().items()}
O['abiertas'] = dict(municipios=int(D23[D23.abierta].ine.nunique()), concejales=int(D23[D23.abierta].electos.sum()),
                     vox_listas=int(D23[D23.abierta & (D23.p == 'VOX')].ine.nunique()),
                     vox_concejales=int(D23[D23.abierta & (D23.p == 'VOX')].electos.sum()))

# ------------------------------------------------------------------ 3. implantación: dónde no hubo lista
CEN = M.censo_m23
todos = sorted(D23.ine.unique())
CT = CEN.reindex(todos).sum()
O['implantacion'] = {}
for p in ('PP', 'PSOE', 'VOX', 'CS', 'PODEM'):
    con = set(D23[D23.pres == p].ine)
    sin = [c for c in todos if c not in con]
    cc = collections.Counter(CCAA[PROV_CCAA[c[:2]]][0] for c in sin)
    O['implantacion'][p] = dict(listas=len(con), sin_lista=len(sin), censo_cubierto=round(100 * CEN.reindex(list(con)).sum() / CT, 2),
                                censo_sin=int(CEN.reindex(sin).sum()), sin_por_ccaa=dict(cc.most_common()),
                                sin_mas_5000=int((pob.reindex(sin) > 5000).sum()), sin_mas_1000=int((pob.reindex(sin) > 1000).sum()),
                                mayores_sin=[[c, nombre(c), int(pob.get(c, 0))] for c in pob.reindex(sin).sort_values(ascending=False).index[:15]])
    O['implantacion'][p]['listas_2019'] = int(D19[D19.pres == p].ine.nunique())
    O['implantacion'][p]['coaliciones'] = int(D23[(D23.pres == p) & (D23.p != p)].ine.nunique())
O['implantacion']['censo_total'] = int(CT)

# ------------------------------------------------------------------ 4. Vox: el 29N donde no tuvo lista en 2023
M26 = R.M26
g26, _, _ = R.ganador(M26, [k for k in R.P26 if k in M26])
vox23 = set(D23[D23.p == 'VOX'].ine)
sin = M26.index.isin(todos) & ~M26.index.isin(vox23)   # los 8.087 municipios con elecciones de 2023 (fuera los de concejo abierto y los nuevos)
con = M26.index.isin(vox23)
pv = 100 * M26.VOX / M26.validos
O['vox29'] = dict(votos=int(M26.VOX.sum()), votos_sin_lista=int(M26[sin].VOX.sum()), municipios_sin_lista=int(sin.sum()),
                  pct_con=round(100 * M26[con].VOX.sum() / M26[con].validos.sum(), 2), pct_sin=round(100 * M26[sin].VOX.sum() / M26[sin].validos.sum(), 2),
                  gana=int((g26 == 'VOX').sum()), gana_sin_lista=int(((g26 == 'VOX') & sin).sum()),
                  gana_sin_lista_cods=sorted(g26[(g26 == 'VOX') & sin].index),
                  umbral={str(t): dict(total=int(((pv >= t) & M26.index.isin(todos)).sum()), sin_lista=int(((pv >= t) & sin).sum())) for t in (15, 20, 25, 30)})
s20 = M26[sin & (pv >= 20)]
O['vox29']['sin20_cods'] = sorted(s20.index)
O['vox29']['sin20_votos'] = int(s20.VOX.sum())
O['vox29']['sin20_pob'] = {k: int(((pob.reindex(s20.index) >= lo) & (pob.reindex(s20.index) <= hi)).sum()) for lo, hi, k in
                           [(0, 250, 'hasta 250'), (251, 1000, '251-1.000'), (1001, 5000, '1.001-5.000'), (5001, 10 ** 8, 'más de 5.000')]}
O['vox29']['sin20_ccaa'] = dict(collections.Counter(CCAA[PROV_CCAA[c[:2]]][0] for c in s20.index).most_common())
O['vox29']['sin20_prov'] = dict(collections.Counter(R.prov(c) for c in s20.index).most_common(12))
top = M26[sin].assign(pv=pv[sin]).sort_values('VOX', ascending=False).head(12)
O['vox29']['mayores_sin'] = [[c, nombre(c), int(pob.get(c, 0)), int(r.VOX), round(r.pv, 2)] for c, r in top.iterrows()]
top20 = s20.assign(pv=pv[s20.index]).sort_values('pv', ascending=False).head(12)
O['vox29']['record_sin'] = [[c, nombre(c), int(pob.get(c, 0)), int(r.VOX), round(r.pv, 2), int(r.validos)] for c, r in top20.iterrows()]
O['vox29']['votos_fuera_8087'] = int(M26[~M26.index.isin(todos)].VOX.sum())
O['vox29']['listas_2019'] = int(D19[D19.p == 'VOX'].ine.nunique())

# ------------------------------------------------------------------ 5. PP y Vox se necesitan (listas cerradas y abiertas)
tot = D23.groupby('ine').electos.sum()
sp = lambda p: D23[D23.p == p].groupby('ine').electos.sum().reindex(tot.index, fill_value=0)
pp, vx, ps = sp('PP'), sp('VOX'), sp('PSOE')
need = tot // 2 + 1
llave = (pp < need) & (vx < need) & (pp + vx >= need) & (vx > 0)
O['llave'] = dict(n=int(llave.sum()), pob=int(pob.reindex(tot[llave].index).sum()),
                  mas_20000=int((pob.reindex(tot[llave].index) > 20000).sum()),
                  capitales=[nombre(c) for c in tot[llave].index if c in R.CAPITALES],
                  lista=[[c, nombre(c), int(pob.get(c, 0)), int(pp[c]), int(vx[c]), int(tot[c]), int(ps[c])]
                         for c in pob.reindex(tot[llave].index).sort_values(ascending=False).index])
O['llave']['pp_solo_absoluta'] = int((pp >= need).sum())
O['llave']['vox_mas_que_falta'] = int((llave & (vx >= need - pp)).sum())
O['llave']['falta_uno'] = int((llave & (need - pp == 1)).sum())
O['llave']['abiertas'] = [c for c in tot[llave].index if c in set(D23[D23.abierta].ine)]

# ------------------------------------------------------------------ 6. PP y Vox, más de la mitad del voto: municipales y 29N
v23 = C23[C23.p.isin(['PP', 'VOX'])].groupby('ine').votos.sum().reindex(cerr, fill_value=0) / VAL
cm = [c for c in cerr if c in M26.index]
s26 = ((M26.PP + M26.VOX) / M26.validos).reindex(cm)
O['mitad'] = dict(municipios=len(cm), m23=int((v23.reindex(cm) > .5).sum()), g26=int((s26 > .5).sum()),
                  nuevos=int(((s26 > .5) & ~(v23.reindex(cm) > .5)).sum()), perdidos=int((~(s26 > .5) & (v23.reindex(cm) > .5)).sum()))
nuevos = [c for c in cm if s26[c] > .5 and not v23[c] > .5]
O['mitad']['nuevos_cods'] = nuevos
O['mitad']['nuevos_ccaa'] = dict(collections.Counter(CCAA[PROV_CCAA[c[:2]]][0] for c in nuevos).most_common())
O['mitad']['mayores_nuevos'] = [[c, nombre(c), int(pob.get(c, 0)), round(100 * v23[c], 2), round(100 * s26[c], 2)]
                               for c in pob.reindex(nuevos).sort_values(ascending=False).index[:15]]
cm_pob = pob.reindex(cm)
O['mitad']['pob_m23'] = int(cm_pob[(v23.reindex(cm) > .5).values].sum())
O['mitad']['pob_g26'] = int(cm_pob[(s26 > .5).values].sum())
# derecha en las municipales: PP + Vox frente a todo lo demás, con el voto local aparte
loc = C23[C23.p == 'X'].groupby('ine').votos.sum().reindex(cerr, fill_value=0) / VAL
O['mitad']['local_media_nuevos'] = round(100 * loc.reindex(nuevos).mean(), 2)
gan = G23.reindex(nuevos)
O['mitad']['nuevos_ganador23'] = {k: int(v) for k, v in gan.value_counts().items()}

# ------------------------------------------------------------------ 7. Ciudadanos
cs = D23[D23.p == 'CS']
O['cs'] = dict(capitales_lista=int(cs.ine.isin(R.CAPITALES).sum()), capitales_concejal=[nombre(c) for c in cs[(cs.electos > 0) & cs.ine.isin(R.CAPITALES)].ine],
               mayores=[[c, nombre(c), int(r.votos), int(r.electos), int(tot.get(c, 0))] for c, r in cs.sort_values('electos', ascending=False).set_index('ine').head(8).iterrows()],
               absolutas=[nombre(c) for c in A23[A23 == 'CS'].index])
cs19 = D19[D19.p == 'CS']
O['cs']['capitales_concejal_2019'] = int(cs19[(cs19.electos > 0) & cs19.ine.isin(R.CAPITALES)].ine.nunique())
O['cs']['capitales_lista_2019'] = int(cs19.ine.isin(R.CAPITALES).sum())
O['cs']['votos_2019'] = int(D19[(D19.p == 'CS') & ~D19.abierta].votos.sum())
O['cs']['votos_2023'] = int(cs[~cs.abierta].votos.sum())
cst = D23[D23.nom.str.upper().str.startswith('CIUDADANOS-TÚ ARAGÓN')]
O['cs']['tu_aragon'] = dict(listas=int(cst.ine.nunique()), concejales=int(cst.electos.sum()))

# ------------------------------------------------------------------ 8. Podemos
po = D23[D23.p == 'PODEM']
O['podemos'] = dict(capitales_lista=int(po.ine.isin(R.CAPITALES).sum()), capitales_concejal=int(po[(po.electos > 0) & po.ine.isin(R.CAPITALES)].ine.nunique()),
                    capitales_concejales=int(po[po.ine.isin(R.CAPITALES)].electos.sum()))
po19 = D19[D19.p == 'PODEM']
O['podemos']['capitales_concejal_2019'] = int(po19[(po19.electos > 0) & po19.ine.isin(R.CAPITALES)].ine.nunique())
O['podemos']['capitales_concejales_2019'] = int(po19[po19.ine.isin(R.CAPITALES)].electos.sum())
fuera = []
for c in R.CAPITALES + ['28074', '28092', '08101', '29069', '30016']:
    q = po[po.ine == c]
    if len(q) and q.electos.sum() == 0:
        fuera.append([c, nombre(c), q.sig.iloc[0], int(q.votos.sum()), round(100 * q.votos.sum() / M.validos[c], 2)])
O['podemos']['fuera'] = sorted(fuera, key=lambda r: -r[3])
O['podemos']['grandes_2019'] = {}
for c in ('28079', '46250', '50297', '41091', '29067', '03014', '07040'):
    q, q19 = po[po.ine == c], po19[po19.ine == c]
    O['podemos']['grandes_2019'][nombre(c)] = dict(sig23=q.sig.tolist(), e23=int(q.electos.sum()), sig19=q19.sig.tolist(), e19=int(q19.electos.sum()))

# ------------------------------------------------------------------ 9. más votada y 29N
O['mas_votada_29n'] = {k: int(v) for k, v in g26.reindex(todos).value_counts().items()}
O['mas_votada_cerradas'] = {k: int(v) for k, v in G23.reindex(cerr).value_counts().items()}
O['mas_votada_29n_cerradas'] = {k: int(v) for k, v in g26.reindex(cerr).value_counts().items()}
cap_g = G23.reindex(R.CAPITALES)
O['capitales_mas_votada'] = {k: int(v) for k, v in cap_g.value_counts().items()}
cap_g19 = ganador(D19).reindex(R.CAPITALES)
O['capitales_mas_votada_2019'] = {k: int(v) for k, v in cap_g19.value_counts().items()}
O['capitales_concejales'] = {p: int(D23[(D23.p == p) & D23.ine.isin(R.CAPITALES)].electos.sum()) for p in PARTIDOS}
O['capitales_concejales_2019'] = {p: int(D19[(D19.p == p) & D19.ine.isin(R.CAPITALES)].electos.sum()) for p in PARTIDOS}
# pobladores: municipios donde ganó cada partido, con su población
O['mas_votada_pob'] = {p: int(pob.reindex(G23[G23 == p].index).sum()) for p in ('PP', 'PSOE', 'VOX', 'CS', 'PODEM', 'OTRA')}
O['mas_votada_ccaa'] = {}
for p in ('PP', 'PSOE'):
    O['mas_votada_ccaa'][p] = dict(collections.Counter(CCAA[PROV_CCAA[c[:2]]][0] for c in G23[G23 == p].index).most_common())
O['mas_votada_ccaa']['total'] = dict(collections.Counter(CCAA[PROV_CCAA[c[:2]]][0] for c in G23.index).most_common())
O['ganador23'] = {c: v for c, v in G23.items()}
O['ganador19'] = {c: v for c, v in ganador(D19).items()}

# ------------------------------------------------------------------ 10. mujeres por tamaño
O['mujeres_tramo'] = []
for lo, hi, et in [(0, 250, 'Hasta 250')] + TRAMOS:
    ms = set(c for c in todos if lo <= pob.get(c, 0) <= hi)
    s = D23[D23.ine.isin(ms)]
    O['mujeres_tramo'].append(dict(tramo=et, **{p: [int(s[s.p == p].mujeres.sum()), int(s[s.p == p].electos.sum())] for p in ('PP', 'PSOE', 'VOX')},
                                   total=[int(s.mujeres.sum()), int(s.electos.sum())]))

O['mujeres_ley'] = []
for lo, hi, et in [(0, 3000, 'Hasta 3.000'), (3001, 5000, 'De 3.001 a 5.000'), (5001, 10 ** 8, 'Más de 5.000')]:
    ms = set(c for c in todos if lo <= pob.get(c, 0) <= hi)
    for anio, D in (('2023', D23), ('2019', D19)):
        s = D[D.ine.isin(ms)]
        O['mujeres_ley'].append(dict(tramo=et, anio=anio, **{p: [int(s[s.p == p].mujeres.sum()), int(s[s.p == p].electos.sum())] for p in ('PP', 'PSOE', 'VOX', 'CS')},
                                     total=[int(s.mujeres.sum()), int(s.electos.sum())]))
json.dump(O, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, default=int)
print({k: O['2023'][k] for k in ('total_concejales', 'total_mujeres')}, O['2023']['concejales'], O['2019']['concejales'])
