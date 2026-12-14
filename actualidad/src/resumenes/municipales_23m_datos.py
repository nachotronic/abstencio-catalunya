"""Datos de las piezas generales del 23-M (municipales y autonómicas del 23-5-2027), por municipio.

Pieza del 11-12-2026 (Nacho: «Cúrrate temas grales de las mun y aa. Unos 10 titulares»; 11-12 «ok a todas»).

Fuentes (fuera del repositorio; este script deja en el repositorio solo lo que usan las piezas):
- Municipales del 28-5-2023, por mesa, con TODAS las candidaturas: /mnt/project-files/generales/datos/extra/
  raw_poll_stations_M2023.parquet, raw_candidacies_poll_M2023.parquet y raw_candidacies_M2023.parquet (ficheros de Interior
  09 y 10, ya convertidos). En los municipios de 250 habitantes o menos (listas abiertas) los votos de cada lista no son
  votos a una lista: allí no se reparte con D'Hondt ni se cuentan empates.
- Generales de julio de 2023 por municipio: generales-2026/descargas/municipios.csv (2023_07_censo, 2023_07_votantes).
- Padrón municipal del INE (cifras oficiales a 1-1-2022, las de las municipales de 2023, y a 1-1-2026, Real Decreto
  1089/2026, BOE 3-12-2026): tablas 2854-2909 de INEbase, descargadas el 11-12-2026 (/tmp/m23/padron_hist.csv).

Salida: actualidad/src/resumenes/datos/municipales_23m.csv (una fila por municipio) y municipales_23m_listas.json
(las cuatro listas más votadas de cada municipio en 2023, para las ventanas de los mapas).
Uso, desde la raíz: python3 actualidad/src/resumenes/municipales_23m_datos.py [padron_hist.csv]
"""
import json
import re
import sys

import numpy as np
import pandas as pd

from comun import RAIZ

X = '/mnt/project-files/generales/datos/extra/'
PADRON = sys.argv[1] if len(sys.argv) > 1 else '/tmp/m23/padron_hist.csv'
OUT = RAIZ / 'actualidad/src/resumenes/datos'


def concejales(p):
    """LOREG, art. 179.1."""
    for tope, c in ((100, 3), (250, 5), (1000, 7), (2000, 9), (5000, 11), (10000, 13), (20000, 17), (50000, 21), (100000, 25)):
        if p <= tope:
            return c
    k = 25 + int(np.ceil((p - 100000) / 100000))   # un concejal más por cada 100.000 residentes o fracción
    return k + 1 if k % 2 == 0 else k              # y uno más si sale par


assert (concejales(100), concejales(101), concejales(250), concejales(251), concejales(100000), concejales(100001),
        concejales(1636193), concejales(3280782)) == (3, 5, 5, 7, 25, 27, 41, 57)


CATALUNYA = {'08', '17', '25', '43'}
IZQ = re.compile(r'PODEM|^I\.?U\.?\b|IZQUIERDA UNIDA|ESQUERRA UNIDA|COMPROM[IÍ]S\b|ACORD PER GUANYAR|ACUERDO PARA GANAR|M[ÁA]S MADRID|COMUNS|EN COM[UÚ]N?\b|'
                 r'CON ANDALUC|ADELANTE|EUPV|SUMAR|UNIDAS|M[ÉE]S PER|M[ÉE]S-|^M[ÉE]S\b')


def familia(ine, a, nm):
    """Familia de una lista por sus siglas y su nombre oficial, con la provincia (ine). Corregida el 14-12-2026: antes «Compromís
    Municipal» (Junts) y TriasxBCN iban como izquierda, los Comuns como otros y las marcas «X - Candidatura de Progrés» del PSC como otros.
    Es la de rarezas_23m_datos.py, más las marcas del PSC, los Comuns con siglas CM… y los «Compromís per X» locales de Cataluña."""
    a, nm, cat = str(a).upper().strip(), str(nm).upper(), ine[:2] in CATALUNYA
    if re.match(r'^(PP\b|PP-|P\.P\.)', a) or 'PARTIDO POPULAR' in nm:
        return 'PP'
    if cat and re.search(r'CANDIDATURA DE PROGR[ÉÈE]S', nm):   # marca municipal del PSC (Interior la acumula al PSC)
        return 'PSOE'
    if 'PSOE' in a or re.match(r'^PSC\b|^PSC[ -]', a) or 'PSC-CP' in a or 'PARTIT DELS SOCIALISTES' in nm:
        return 'PSOE'
    if a == 'VOX':
        return 'VOX'
    if 'BILDU' in a:
        return 'BILDU'
    if 'PNV' in a:
        return 'PNV'
    if a.startswith('ERC') or 'ESQUERRA REPUBLICANA' in nm:
        return 'ERC'
    if cat and 'EN COMÚ' not in nm and ('JUNTS' in nm or 'COMPROM' in nm and 'MUNICIPAL' in nm or re.search(r'(^|[ -])CM$', a) or a.startswith(('JUNTS', 'JXCAT', 'CM'))):
        return 'JUNTS'
    if a in ('BNG', 'B.N.G.') or 'BLOQUE NACIONALISTA GALEGO' in nm:
        return 'BNG'
    if a in ('CCA', 'CC') or 'COALICIÓN CANARIA' in nm:
        return 'CC'
    if a == 'CS' or a.startswith('CS-') or nm.startswith(('CIUDADANOS', 'CIUTADANS')):
        return 'CS'
    if cat and re.search(r'COMPROM[IÍ]S\b', nm) and not re.search(r'PODEM|COMÚ|ACORD PER GUANYAR', nm):
        return 'OTRO'   # en Cataluña, «Compromís per X» son listas locales, no la coalición valenciana
    if IZQ.search(a) or IZQ.search(nm):
        return 'IZQ'
    return 'OTRO'


ps = pd.read_parquet(X + 'raw_poll_stations_M2023.parquet')
cp = pd.read_parquet(X + 'raw_candidacies_poll_M2023.parquet')
cn = pd.read_parquet(X + 'raw_candidacies_M2023.parquet')
ps['mun'] = ps.cod_INE_prov + ps.cod_INE_mun
cp['mun'] = cp.cod_INE_prov + cp.cod_INE_mun
MS = ps.groupby('mun')[['census_INE', 'blank_ballots', 'invalid_ballots', 'party_ballots']].sum()
MS['votantes'] = MS.blank_ballots + MS.invalid_ballots + MS.party_ballots
V = cp.groupby(['mun', 'id_candidacies']).ballots.sum().reset_index().merge(cn, on='id_candidacies')
V['fam'] = [familia(m, a, b) for m, a, b in zip(V.mun, V.abbrev_candidacies, V.name_candidacies)]
V = V.sort_values(['mun', 'ballots'], ascending=[True, False])

P = pd.read_csv(PADRON, dtype={'cod': str}).set_index('cod')[['2022', '2026']]
GEN = pd.read_csv(RAIZ / 'generales-2026/descargas/municipios.csv', dtype={'mun_code': str}, low_memory=False,
                  usecols=['mun_code', 'municipio', 'provincia', '2023_07_censo', '2023_07_votantes', 'M2023_censo', 'M2023_votantes']).set_index('mun_code')

filas, listas = [], {}
for c in P.index.union(GEN.index):
    p22, p26 = P['2022'].get(c, np.nan), P['2026'].get(c, np.nan)
    f = dict(cod=c, municipio=GEN.municipio.get(c, ''), provincia=GEN.provincia.get(c, ''), pob22=p22, pob26=p26,
             c22=concejales(p22) if p22 == p22 else np.nan, c26=concejales(p26) if p26 == p26 else np.nan,
             censo_m23=GEN.M2023_censo.get(c, np.nan), vot_m23=GEN.M2023_votantes.get(c, np.nan),
             censo_g23=GEN['2023_07_censo'].get(c, np.nan), vot_g23=GEN['2023_07_votantes'].get(c, np.nan))
    g = V[V.mun == c] if c in MS.index else V.iloc[0:0]
    f['listas'] = len(g)
    if len(g):
        validos = g.ballots.sum() + MS.at[c, 'blank_ballots']
        f.update(validos=validos, gana=g.iloc[0].abbrev_candidacies, gana_nombre=g.iloc[0].name_candidacies, gana_fam=g.iloc[0].fam,
                 gana_votos=int(g.iloc[0].ballots), segundo_votos=int(g.iloc[1].ballots) if len(g) > 1 else 0)
        abiertas = p22 == p22 and p22 <= 250
        f['abiertas'] = bool(abiertas)
        f['empate'] = (not abiertas) and len(g) > 1 and g.iloc[0].ballots == g.iloc[1].ballots
        if not abiertas and p22 == p22:
            # reparto: D'Hondt entre las listas con el 5 % de los votos válidos (LOREG, arts. 180 y 163.1)
            n = int(f['c22'])
            ok = g[g.ballots >= 0.05 * validos]
            q = sorted(((b / d, i) for i, b in zip(ok.index, ok.ballots) for d in range(1, n + 1)), key=lambda t: -t[0])
            esc = {}
            for _, i in q[:n]:
                esc[i] = esc.get(i, 0) + 1
            f['empate_reparto'] = len(q) > n and abs(q[n - 1][0] - q[n][0]) < 1e-9   # último escaño a sorteo
            top = max(esc.items(), key=lambda t: (t[1], g.at[t[0], 'ballots']))
            f.update(mayor_lista=g.at[top[0], 'abbrev_candidacies'], mayor_fam=g.at[top[0], 'fam'], mayor_esc=top[1],
                     absoluta=top[1] > n / 2)
            g = g.assign(esc=[esc.get(i, 0) for i in g.index])
        listas[c] = [[str(r.abbrev_candidacies)[:28], r.fam, int(r.ballots), round(1000 * r.ballots / validos) if validos else 0, int(r.get('esc', -1)) if 'esc' in g else -1]
                     for _, r in g.head(4).iterrows()]
    filas.append(f)

D = pd.DataFrame(filas)
D.to_csv(OUT / 'municipales_23m.csv', index=False)
json.dump(listas, open(OUT / 'municipales_23m_listas.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(D), 'municipios;', int((D.listas == 0).sum()), 'sin candidatura;', int((D.listas == 1).sum()), 'con una;',
      int(D.absoluta.fillna(False).astype(bool).sum()), 'mayorías absolutas')
