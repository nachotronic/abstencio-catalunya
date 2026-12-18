"""Datos de las veinte piezas de rarezas de barrios, localidades y comunidades del 23-M (rarezas2_23m.py).

Nacho, 14-12-2026: «¿Buscamos más piezas para rarezas? Cosas concretas de barrios y localidades? Y de las CCAA? Preséntame 20
titulares»; 17-12-2026: «Todas».

Fuentes:
- Municipales del 28-5-2023 por mesa (Interior, vía /mnt/project-files/generales/datos/extra/raw_*_M2023.parquet): votos de cada
  candidatura por sección censal. Las cifras de toda una ciudad salen del fichero oficial por municipio (04202305_MUNI.zip, en
  /mnt/project-files/municipales-2027/fuentes), que es el que publica los concejales.
- Generales de 2023 y del 29N por sección (Interior, por mesa, sin voto exterior): /mnt/project-files/cruces-29n/datos/.
- Familias de partido: familia() de rarezas_23m_datos.py (la misma que usan las piezas de la serie).
Avisos:
- El censo de las mesas incluye a los extranjeros europeos inscritos (CERE); el «censo del INE» del fichero 05 también.
- Las secciones de los municipios de 250 habitantes o menos (listas abiertas) no cuentan: allí cada elector vota a varias personas.
Uso, desde la raíz: python3 actualidad/src/resumenes/rarezas2_23m_datos.py
"""
import json
import pathlib
import re
import sys
import zipfile

import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from rarezas_23m_datos import campos, familia, lee  # noqa: E402

X = pathlib.Path('/mnt/project-files/generales/datos/extra')
ZIP = pathlib.Path('/mnt/project-files/municipales-2027/fuentes/04202305_MUNI.zip')
CRU = pathlib.Path('/mnt/project-files/cruces-29n/datos')
SALIDA = AQUI / 'datos' / 'rarezas2_23m.json'
PARTIDOS = ['PP', 'PSOE', 'VOX', 'SUMAR', 'PODEMOS', 'SALF', 'ERC', 'JUNTS', 'CUP', 'PNV', 'BILDU', 'BNG', 'CC', 'AA', 'OTROS']
r1 = lambda v: round(float(v), 1)


def oficial():
    """Fichero oficial por municipio: población, censo, votos y concejales de cada lista. Devuelve (T, L, abiertas)."""
    z = zipfile.ZipFile(ZIP)
    c03 = campos(lee(z, '03'), [(9, 14), (15, 64), (65, 214)], ['cand', 'siglas', 'nom']).set_index('cand')
    m05 = campos(lee(z, '05'), [(12, 13), (14, 16), (17, 18), (19, 118), (129, 136), (142, 149), (190, 197), (198, 205), (206, 213), (214, 216)],
                 ['prov', 'mun', 'dist', 'nombre', 'pob', 'censo', 'bl', 'nu', 'vc', 'esc'])
    m06 = campos(lee(z, '06'), [(10, 11), (12, 14), (15, 16), (17, 22), (23, 30), (31, 33)], ['prov', 'mun', 'dist', 'cand', 'votos', 'conc'])
    m11 = campos(lee(z, '11'), [(12, 13), (14, 16)], ['prov', 'mun'])
    for df in (m05, m06, m11):
        df['ine'] = df.prov + df.mun
    T = m05[(m05.dist == '99') & (m05.mun != '999')].copy()
    for c in ['pob', 'censo', 'bl', 'nu', 'vc', 'esc']:
        T[c] = pd.to_numeric(T[c])
    T['vot'] = T.bl + T.nu + T.vc
    T['val'] = T.bl + T.vc
    T = T.set_index('ine')
    L = m06[m06.dist == '99'].copy()
    L['votos'] = pd.to_numeric(L.votos)
    L['conc'] = pd.to_numeric(L.conc)
    L['siglas'] = L.cand.map(c03.siglas)
    L['nom'] = L.cand.map(c03.nom)
    L['fam'] = [familia(i, a, b) for i, a, b in zip(L.ine, L.siglas, L.nom)]
    return T, L, set(m11.ine)


def secciones():
    ps = pd.read_parquet(X / 'raw_poll_stations_M2023.parquet')
    cp = pd.read_parquet(X / 'raw_candidacies_poll_M2023.parquet')
    cn = pd.read_parquet(X / 'raw_candidacies_M2023.parquet')
    for d in (ps, cp):
        d['mun'] = d.cod_INE_prov + d.cod_INE_mun
        d['sec'] = d.mun + d.cod_mun_district + d.cod_sec
    S = ps.groupby('sec').agg(mun=('mun', 'first'), censo=('census_INE', 'sum'), bl=('blank_ballots', 'sum'), nu=('invalid_ballots', 'sum'),
                              pv=('party_ballots', 'sum'), mesas=('cod_poll_station', 'count'))
    S['vot'] = S.bl + S.nu + S.pv
    S['val'] = S.bl + S.pv
    V = cp.groupby(['sec', 'id_candidacies']).ballots.sum().reset_index().merge(cn, on='id_candidacies')
    V['mun'] = V.sec.str[:5]
    V['fam'] = [familia(m, a, b) for m, a, b in zip(V.mun, V.abbrev_candidacies, V.name_candidacies)]
    V['pct'] = 100 * V.ballots / V.sec.map(S.val)
    return S, V


def generales():
    g = {}
    for k, f in (('g23', 'resultados_2023_07.csv'), ('g26', 'resultados_2026_11.csv')):
        d = pd.read_csv(CRU / f, dtype={'tract_code': str, 'mun_code': str})
        d['val'] = d.candidaturas + d.blancos
        g[k] = d
    return g


def nombres_seccion():
    """Nombre (barrio · secc. DD-SSS) de cada sección de las 578 ciudades, el mismo que enseñan sus mapas."""
    from ciudades_23m_datos import CIUDADES
    web = AQUI.parents[1] / 'datos-ciudades-23m'
    out = {}
    for cod, _, slug in CIUDADES:
        f = web / slug / 'pop-m23.json'
        if not f.exists():
            continue
        for fila in json.loads(f.read_text(encoding='utf-8'))['f']:
            if not fila or not isinstance(fila[0], str):
                continue
            m = re.search(r'(\d\d)-(\d\d\d)$', fila[0])
            if m:
                out[cod + m.group(1) + m.group(2)] = [fila[0], slug]
    return out


def filas_sec(V, s, k=6):
    x = V[V.sec == s].sort_values('ballots', ascending=False).head(k)
    return [[a, f, int(b), r1(p)] for a, f, b, p in zip(x.abbrev_candidacies, x.fam, x.ballots, x.pct)]


def filas_mun(L, T, ine, k=8):
    x = L[L.ine == ine].sort_values('votos', ascending=False).head(k)
    val = T.at[ine, 'val']
    return [[a, f, int(v), r1(100 * v / val), int(c)] for a, f, v, c in zip(x.siglas, x.fam, x.votos, x.conc)]


def gen_mun(g, ine):
    """Votos de cada partido en un municipio en unas generales (sin voto exterior), de mayor a menor."""
    d = g[g.mun_code == ine]
    val = d.val.sum()
    tot = d[PARTIDOS].sum().sort_values(ascending=False)
    return {'censo': int(d.censo.sum()), 'votantes': int(d.votantes.sum()), 'val': int(val),
            'partidos': [[p, int(v), r1(100 * v / val)] for p, v in tot.items() if v > 0][:6]}


def gana_gen(g, nivel):
    d = g.groupby(nivel)[PARTIDOS].sum()
    return d.idxmax(axis=1)


def gana_vox(d):
    """Filas (secciones o municipios) donde Vox fue el más votado, sin empates en cabeza."""
    mx = d[PARTIDOS].max(axis=1)
    return int(((d.VOX == mx) & (d[PARTIDOS].eq(mx, axis=0).sum(axis=1) == 1)).sum())


def mayores_vox(g, T, k=4):
    d = g.groupby('mun_code')[PARTIDOS + ['val']].sum()
    mx = d[PARTIDOS].max(axis=1)
    w = d[(d.VOX == mx) & (d[PARTIDOS].eq(mx, axis=0).sum(axis=1) == 1)]
    r = [[i, T.at[i, 'nombre'], int(T.at[i, 'pob']), r1(100 * x.VOX / x.val)] for i, x in w.iterrows() if i in T.index]
    return sorted(r, key=lambda t: -t[2])[:k]


def abiertas_vox(T):
    """Municipios de listas abiertas (hasta 250 habitantes, fichero 12): dónde fueron de Vox la mayoría de los concejales elegidos."""
    z = zipfile.ZipFile(ZIP)
    c03 = campos(lee(z, '03'), [(9, 14), (15, 64), (65, 214)], ['cand', 'siglas', 'nom']).set_index('cand')
    m12 = campos(lee(z, '12'), [(10, 11), (12, 14), (15, 20), (120, 122), (123, 123)], ['prov', 'mun', 'cand', 'votos', 'eleg'])
    m12['ine'] = m12.prov + m12.mun
    m12['fam'] = [familia(i, c03.siglas.get(c, ''), c03.nom.get(c, '')) for i, c in zip(m12.ine, m12.cand)]
    m11 = campos(lee(z, '11'), [(12, 13), (14, 16), (17, 116), (126, 128)], ['prov', 'mun', 'nombre', 'pob'])
    nom11 = dict(zip(m11.prov + m11.mun, m11.nombre.str.strip()))
    pob11 = dict(zip(m11.prov + m11.mun, pd.to_numeric(m11.pob)))
    e = m12[m12.eleg == 'S']
    cnt = e.groupby(['ine', 'fam']).size().unstack(fill_value=0)
    mx = cnt.max(axis=1)
    solo = cnt[(cnt.VOX == mx) & (cnt.eq(mx, axis=0).sum(axis=1) == 1)]
    empate = cnt[(cnt.VOX == mx) & (cnt.eq(mx, axis=0).sum(axis=1) > 1)]
    fila = lambda i: [i, nom11.get(i, i), int(pob11.get(i, 0)), int(cnt.loc[i, 'VOX']), int(cnt.loc[i].sum())]
    return {'con_electos': int((cnt.VOX > 0).sum()), 'electos': int(cnt.VOX.sum()), 'con_candidatos': int(m12[m12.fam == 'VOX'].ine.nunique()), 'mayoria': [fila(i) for i in solo.index], 'empate': [fila(i) for i in empate.index]}


def main():
    T, L, AB = oficial()
    S, V = secciones()
    G = generales()
    S['pob'] = S.mun.map(T.pob)
    S['nom'] = S.mun.map(T.nombre)
    S['part'] = 100 * S.vot / S.censo
    cer = S[~S.mun.isin(AB)]                          # secciones de municipios con listas cerradas
    Vc = V[V.sec.isin(cer.index)]
    W = Vc.loc[Vc.groupby('sec').ballots.idxmax()].set_index('sec')     # lista más votada en cada sección
    # empates en cabeza en una sección: no tienen ganador
    top2 = Vc.sort_values(['sec', 'ballots'], ascending=[True, False]).groupby('sec').head(2).groupby('sec').ballots.agg(list)
    empate = {s for s, b in top2.items() if len(b) == 2 and b[0] == b[1] and b[0] > 0}
    W = W[~W.index.isin(empate)]
    O = {}
    g23s = G['g23'].set_index('tract_code')
    g26s = G['g26'].set_index('tract_code')

    # 1. Participación más baja: secciones de ciudades de más de 100.000 habitantes
    big = cer[cer.pob > 100000]
    baja = big.sort_values('part').head(12)
    O['vallecas'] = {
        'sec': '2807918045', 'censo': int(S.at['2807918045', 'censo']), 'vot': int(S.at['2807918045', 'vot']), 'part': r1(S.at['2807918045', 'part']),
        'mesas': int(S.at['2807918045', 'mesas']), 'filas': filas_sec(V, '2807918045'),
        'g23': [int(g23s.at['2807918045', 'censo']), int(g23s.at['2807918045', 'votantes'])],
        'g26': [int(g26s.at['2807918045', 'censo']), int(g26s.at['2807918045', 'votantes'])],
        'madrid_part': r1(100 * S[S.mun == '28079'].vot.sum() / S[S.mun == '28079'].censo.sum()),
        'distrito18_part': r1(100 * S[S.index.str.startswith('2807918')].vot.sum() / S[S.index.str.startswith('2807918')].censo.sum()),
        'n_big': len(big), 'ciudades_big': int(big.mun.nunique()),
        'ranking': [[s, r.nom, int(r.censo), int(r.vot), r1(r.part)] for s, r in baja.iterrows()],
        'max': [[s, r.nom, int(r.censo), int(r.vot), r1(r.part)] for s, r in big[big.censo >= 500].sort_values('part', ascending=False).head(3).iterrows()],
    }

    # 2 y 9. Badalona
    bd = '08015'
    bS = S[S.mun == bd]
    F = Vc.groupby(['sec', 'fam']).ballots.sum().unstack(fill_value=0)
    ppm = 100 * F.loc[bS.index, 'PP'] / bS.val
    g23b = g23s[g23s.mun_code == bd]
    ppg = 100 * g23b.PP / g23b.val
    j = pd.concat([ppm.rename('m'), ppg.rename('g'), bS.val.rename('val')], axis=1).dropna()
    j['d'] = j.m - j.g
    vox_b = Vc[(Vc.mun == bd) & (Vc.fam == 'VOX')]
    O['badalona'] = {
        'oficial': filas_mun(L, T, bd), 'censo': int(T.at[bd, 'censo']), 'vot': int(T.at[bd, 'vot']), 'val': int(T.at[bd, 'val']),
        'g23': gen_mun(G['g23'], bd), 'g26': gen_mun(G['g26'], bd),
        'secciones': len(bS), 'pp_mas50': int((ppm > 50).sum()), 'pp_max': r1(ppm.max()), 'pp_min': r1(ppm.min()),
        'pp_gana': int((W[W.index.isin(bS.index)].fam == 'PP').sum()),
        'secciones_cmp': len(j), 'caida_min': r1(j.d.min()), 'caida_max': r1(j.d.max()), 'caida_mediana': r1(j.d.median()),
        'top_caida': [[s, r1(r.m), r1(r.g), r1(r.d)] for s, r in j.sort_values('d', ascending=False).head(5).iterrows()],
        'sec_ej': '0801506003', 'sec_ej_m': [int(F.at['0801506003', 'PP']), int(S.at['0801506003', 'val'])],
        'sec_ej_g': [int(g23s.at['0801506003', 'PP']), int(g23s.at['0801506003', 'val'])],
        'vox_votos': int(vox_b.ballots.sum()), 'vox_cero': sorted(vox_b[vox_b.ballots == 0].sec.tolist()), 'vox_secciones': len(vox_b),
        'vox_max': [vox_b.sort_values('pct').iloc[-1].sec, int(vox_b.sort_values('pct').iloc[-1].ballots), r1(vox_b.pct.max())],
        'vox_cero_filas': {s: filas_sec(V, s) for s in vox_b[vox_b.ballots == 0].sec},
        'vox_cero_vot': {s: [int(S.at[s, 'censo']), int(S.at[s, 'vot']), int(S.at[s, 'val'])] for s in vox_b[vox_b.ballots == 0].sec},
        'vox_cero_g23': {s: [int(g23s.at[s, 'VOX']), int(g23s.at[s, 'val'])] for s in vox_b[vox_b.ballots == 0].sec if s in g23s.index},
        'vox_cero_g26': {s: [int(g26s.at[s, 'VOX']), int(g26s.at[s, 'val'])] for s in vox_b[vox_b.ballots == 0].sec if s in g26s.index},
        'vox_m23_pct': r1(100 * vox_b.ballots.sum() / bS.val.sum()),
    }

    # 3. Secciones donde ganó Vox
    vx = W[W.fam == 'VOX']
    con_vox = Vc[Vc.fam == 'VOX'].sec.nunique()
    O['vox'] = {
        'secciones_cerradas': len(cer), 'con_lista': int(con_vox), 'gana': len(vx),
        'por_municipio': [[m, T.at[m, 'nombre'], int(k)] for m, k in vx.mun.value_counts().items()],
        'lista': [[s, S.at[s, 'nom'], int(r.ballots), r1(r.pct), filas_sec(V, s, 3)] for s, r in vx.sort_values('pct', ascending=False).iterrows()],
        'municipios_gana': sorted([[i, T.at[i, 'nombre'], int(T.at[i, 'pob']), int((S.mun == i).sum())] for i, x in L[~L.ine.isin(AB)].sort_values('votos').groupby('ine').tail(1).set_index('ine').iterrows()
                                   if x.fam == 'VOX'], key=lambda t: -t[2]),
        # generales de julio de 2023: secciones donde Vox fue el más votado, sin empates en cabeza
        'abiertas': abiertas_vox(T),
        'gana_g23': int(((G['g23'][PARTIDOS].max(axis=1) == G['g23'].VOX) & (G['g23'][PARTIDOS].eq(G['g23'][PARTIDOS].max(axis=1), axis=0).sum(axis=1) == 1)).sum()),
        'gana_g26': gana_vox(G['g26']),
        'mun_g23': gana_vox(G['g23'].groupby('mun_code')[PARTIDOS].sum()), 'mun_g26': gana_vox(G['g26'].groupby('mun_code')[PARTIDOS].sum()),
        # los cuatro municipios más poblados donde Vox fue el más votado: [ine, nombre, población, % de Vox]
        'mayores_g23': mayores_vox(G['g23'], T), 'mayores_g26': mayores_vox(G['g26'], T),
        # listas cerradas: listas, votos, concejales y municipios con concejales de Vox; % sobre los válidos de esos municipios
        'cerradas': {'listas': int((L.fam == 'VOX').sum()), 'votos': int(L[L.fam == 'VOX'].votos.sum()),
                     'concejales': int(L[L.fam == 'VOX'].conc.sum()), 'mun_concejales': int(L[(L.fam == 'VOX') & (L.conc > 0)].ine.nunique()),
                     'pct': r1(100 * L[L.fam == 'VOX'].votos.sum() / T[~T.index.isin(AB)].val.sum())},
        # alcaldías de Vox sin ser la lista más votada (Torrejón del Rey, La Puebla de Don Rodrigo; Público, 12-7-2023)
        'pactos': {i: filas_mun(L, T, i, 5) for i in ('19280', '13068')},
        'palma_sec': int((S.mun == '07040').sum()), 'murcia_sec': int((S.mun == '30030').sum()),
        'palma': filas_mun(L, T, '07040', 6), 'murcia': filas_mun(L, T, '30030', 6),
    }

    O['vox']['filas_gana'] = {m[0]: {'esc': int(T.at[m[0], 'esc']), 'filas': filas_mun(L, T, m[0], 5)} for m in O['vox']['municipios_gana']}

    # 4. Ciudades de más de 50.000 habitantes donde una lista ganó todas las secciones
    WW = W.assign(mun=W.index.str[:5])
    sw = []
    n50 = 0
    for m, x in cer[cer.pob > 50000].groupby('mun'):
        n50 += 1
        ws = WW[WW.mun == m]
        vc = ws.abbrev_candidacies.value_counts()
        if len(vc) == 1 and len(ws) == len(x):
            fam = ws.fam.iloc[0]
            pct = 100 * L[(L.ine == m) & (L.siglas == vc.index[0])].votos.sum() / T.at[m, 'val']
            sw.append([m, T.at[m, 'nombre'], int(T.at[m, 'pob']), vc.index[0], fam, len(x), r1(pct)])
    sw.sort(key=lambda t: -t[2])
    O['barridas'] = {'n50': n50, 'lista': sw, 'por_fam': pd.Series([s[4] for s in sw]).value_counts().to_dict()}

    # 5. Lugo
    lu = '27028'
    luS = S[S.mun == lu]
    ppl = 100 * F.loc[luS.index, 'PP'] / luS.val
    O['lugo'] = {'oficial': filas_mun(L, T, lu), 'secciones': len(luS), 'pp_gana': int((W[W.index.isin(luS.index)].fam == 'PP').sum()),
                 'pp_min': r1(ppl.min()), 'pp_max': r1(ppl.max()), 'esc': int(T.at[lu, 'esc']), 'part': r1(100 * T.at[lu, 'vot'] / T.at[lu, 'censo']),
                 'g23': gen_mun(G['g23'], lu), 'g26': gen_mun(G['g26'], lu)}

    # 6. La Línea
    ll = '11022'
    llS = S[S.mun == ll]
    l1 = Vc[(Vc.mun == ll)].groupby('abbrev_candidacies').ballots.sum().idxmax()
    llp = Vc[(Vc.mun == ll) & (Vc.abbrev_candidacies == l1)].set_index('sec').pct
    O['la_linea'] = {'oficial': filas_mun(L, T, ll), 'secciones': len(llS), 'gana': int((W[W.index.isin(llS.index)].abbrev_candidacies == l1).sum()),
                     'lista': l1, 'min': r1(llp.min()), 'max': r1(llp.max()), 'esc': int(T.at[ll, 'esc']), 'part': r1(100 * T.at[ll, 'vot'] / T.at[ll, 'censo']),
                     'g23': gen_mun(G['g23'], ll), 'g26': gen_mun(G['g26'], ll)}

    # 7. Terrassa: la sección del triple empate; y en toda España, secciones con tres listas a 10 votos o menos
    te = '0827906029'
    top3 = Vc.sort_values(['sec', 'ballots'], ascending=[True, False]).groupby('sec').head(3).groupby('sec').ballots.agg(list)
    tri = [s for s, b in top3.items() if len(b) == 3 and b[0] - b[2] <= 10 and b[0] > 0]
    O['terrassa'] = {'sec': te, 'filas': filas_sec(V, te, 6), 'censo': int(S.at[te, 'censo']), 'vot': int(S.at[te, 'vot']), 'val': int(S.at[te, 'val']),
                     'oficial': filas_mun(L, T, '08279'), 'tri10': len(tri),
                     'tri_lista': sorted([[s, S.at[s, 'nom'], top3[s], int(S.at[s, 'val']), filas_sec(V, s, 4)] for s in tri], key=lambda t: (t[2][0] - t[2][2], -t[3]))[:12],
                     'tri_triple': sorted([s for s in tri if top3[s][0] == top3[s][2]]),
                     'g23': [int(g23s.at[te, c]) for c in ['val', 'PSOE', 'PP', 'VOX', 'SUMAR', 'JUNTS', 'ERC']] if te in g23s.index else None,
                     'secciones': int((S.mun == '08279').sum()), 'vox_gana_terrassa': int(((W.fam == 'VOX') & (W.index.str[:5] == '08279')).sum())}

    # 8. Secciones de gran ciudad donde más votó un solo partido
    vb = Vc[Vc.sec.isin(big.index) & (Vc.sec.map(S.val) >= 200)].sort_values('pct', ascending=False)
    top = vb.groupby('fam').head(1).head(8)
    O['un_partido'] = {'top': [[r.sec, S.at[r.sec, 'nom'], r.abbrev_candidacies, r.fam, int(r.ballots), r1(r.pct), int(S.at[r.sec, 'val'])] for r in vb.head(10).itertuples()],
                       'por_fam': [[r.sec, S.at[r.sec, 'nom'], r.abbrev_candidacies, r.fam, int(r.ballots), r1(r.pct), int(S.at[r.sec, 'val'])] for r in top.itertuples()],
                       'mas80': int((vb.pct >= 80).sum()), 'mas80_fam': vb[vb.pct >= 80].fam.value_counts().to_dict()}
    for s in ('2906702010', '4718604011'):
        O['un_partido'][s] = {'filas': filas_sec(V, s, 5), 'val': int(S.at[s, 'val']), 'censo': int(S.at[s, 'censo']), 'vot': int(S.at[s, 'vot']),
                              'g23': [int(g23s.at[s, c]) for c in ['val', 'PP', 'PSOE', 'VOX', 'SUMAR']] if s in g23s.index else None,
                              'g26': [int(g26s.at[s, c]) for c in ['val', 'PP', 'PSOE', 'VOX', 'SUMAR']] if s in g26s.index else None}

    # 10 y 11. Tres elecciones, tres ganadores (municipios con listas cerradas)
    Lc = L[~L.ine.isin(AB)]
    fm = Lc.groupby(['ine', 'fam']).votos.sum().unstack(fill_value=0)
    # en las municipales, la lista más votada (no la familia): la familia de esa lista
    lm = Lc.sort_values('votos').groupby('ine').tail(1).set_index('ine')
    seg_m = Lc.sort_values('votos').groupby('ine').nth(-2).set_index('ine').votos
    lm = lm[lm.index.isin(seg_m.index)]   # sin los municipios de una sola lista: ahí no hay competición (editor, 17-12)
    lm = lm[lm.votos != lm.index.map(seg_m)]
    # ganador por partido: una lista local (OTRO) o Ciudadanos nunca coinciden con el ganador de unas generales
    w1 = lm.fam.where(~lm.fam.isin(['OTRO', 'CS']), 'LOCAL:' + lm.siglas)
    GEN_FAM = {'SUMAR': 'IZQ', 'PODEMOS': 'IZQ'}
    gg = {}
    for k in ('g23', 'g26'):
        d = G[k].groupby('mun_code')[PARTIDOS].sum()
        srt = pd.DataFrame(sorted(r, reverse=True)[:2] for r in d.values)
        ok = (srt[0] != srt[1]).values
        gg[k] = d.idxmax(axis=1)[ok].map(lambda f: GEN_FAM.get(f, f))
    Tw = pd.DataFrame({'m': w1, 'g': gg['g23'], 'n': gg['g26']}).dropna()
    Tw = Tw[(Tw.g != 'OTROS') & (Tw.n != 'OTROS')]      # «otros» de las generales es un saco de partidos, no un ganador
    t3 = Tw[(Tw.m != Tw.g) & (Tw.g != Tw.n) & (Tw.m != Tw.n)].copy()
    t3['pob'] = t3.index.map(T.pob)
    t3 = t3.sort_values('pob', ascending=False)
    O['tres'] = {'n': len(t3), 'comparables': len(Tw),
                 'lista': [[i, T.at[i, 'nombre'], int(r.pob), lm.at[i, 'siglas'], r.m, r.g, r.n] for i, r in t3.iterrows()],
                 'patrones': (t3.m.str.replace(r'LOCAL:.*', 'LOCAL', regex=True) + '>' + t3.g + '>' + t3.n).value_counts().to_dict(),
                 'filas': {i: filas_mun(L, T, i, 6) for i in t3.index}}
    for i in t3.index:
        O['tres'].setdefault('gen', {})[i] = {'g23': gen_mun(G['g23'], i), 'g26': gen_mun(G['g26'], i)}
    am = '21005'
    O['almonte'] = {'oficial': filas_mun(L, T, am), 'esc': int(T.at[am, 'esc']), 'part': r1(100 * T.at[am, 'vot'] / T.at[am, 'censo']),
                    'pob': int(T.at[am, 'pob']), 'g23': gen_mun(G['g23'], am), 'g26': gen_mun(G['g26'], am),
                    'en_tres': am in t3.index, 'secciones': int((S.mun == am).sum())}

    # 12. PP y PSOE juntos, en las ciudades de más de 50.000 habitantes
    m50 = T[(T.pob > 50000) & ~T.index.isin(AB)].index
    pp_ps = (100 * (fm.loc[m50, 'PP'] + fm.loc[m50, 'PSOE']) / T.loc[m50, 'val']).sort_values()
    O['ppsoe'] = {'n': len(m50), 'media': r1(100 * (fm.loc[m50, 'PP'].sum() + fm.loc[m50, 'PSOE'].sum()) / T.loc[m50, 'val'].sum()),
                  'espana': r1(100 * (fm.PP.sum() + fm.PSOE.sum()) / T.loc[fm.index, 'val'].sum()),
                  'lista': [[i, T.at[i, 'nombre'], int(T.at[i, 'pob']), r1(v), r1(100 * fm.at[i, 'PP'] / T.at[i, 'val']), r1(100 * fm.at[i, 'PSOE'] / T.at[i, 'val'])]
                            for i, v in pp_ps.head(15).items()],
                  'max': [[i, T.at[i, 'nombre'], r1(v)] for i, v in pp_ps.tail(3).items()],
                  'filas': {i: filas_mun(L, T, i, 7) for i in pp_ps.head(15).index},
                  'gen': {i: {'g23': gen_mun(G['g23'], i), 'g26': gen_mun(G['g26'], i)} for i in pp_ps.head(4).index}}

    # 13. Una sola lista: nulos y blancos (municipios con listas cerradas)
    nl = Lc.groupby('ine').size()
    una = T.loc[nl[nl == 1].index].copy()
    una['pnu'] = 100 * una.nu / una.vot
    una['pbl'] = 100 * una.bl / una.vot
    una['pnb'] = 100 * (una.nu + una.bl) / una.vot
    una['part'] = 100 * una.vot / una.censo
    O['una_lista'] = {'n': len(una), 'pob': int(una.pob.sum()),
                      'nulos': [[i, r.nombre, int(r.pob), int(r.nu), int(r.vot), r1(r.pnu)] for i, r in una.sort_values('pnu', ascending=False).head(10).iterrows()],
                      'blancos': [[i, r.nombre, int(r.pob), int(r.bl), int(r.vot), r1(r.pbl)] for i, r in una.sort_values('pbl', ascending=False).head(10).iterrows()],
                      'media_nb': r1(100 * (una.nu.sum() + una.bl.sum()) / una.vot.sum()),
                      'espana_nb': r1(100 * (T.loc[fm.index].nu.sum() + T.loc[fm.index].bl.sum()) / T.loc[fm.index].vot.sum()),
                      'part_una': r1(100 * una.vot.sum() / una.censo.sum()), 'part_resto': r1(100 * T.loc[fm.index.difference(una.index)].vot.sum() / T.loc[fm.index.difference(una.index)].censo.sum()),
                      'detalle': {i: {'nombre': T.at[i, 'nombre'], 'pob': int(T.at[i, 'pob']), 'censo': int(T.at[i, 'censo']), 'vot': int(T.at[i, 'vot']), 'bl': int(T.at[i, 'bl']),
                                      'nu': int(T.at[i, 'nu']), 'esc': int(T.at[i, 'esc']), 'lista': filas_mun(L, T, i, 1)} for i in una.index},
                      'por_fam': Lc[Lc.ine.isin(una.index)].fam.value_counts().to_dict()}
    for i in ('16202', '17016'):
        O['una_lista'][i] = {'g23': gen_mun(G['g23'], i), 'g26': gen_mun(G['g26'], i)}

    usadas = set(re.findall(r'\b\d{10}\b', json.dumps(O, default=int)))
    O['nombre_sec'] = {k: v for k, v in nombres_seccion().items() if k in usadas}
    O['municipio'] = {i: [T.at[i, 'nombre'], int(T.at[i, 'pob'])] for i in T.index}
    SALIDA.write_text(json.dumps(O, ensure_ascii=False, separators=(',', ':'), default=int), encoding='utf-8')
    print('escrito', SALIDA, round(SALIDA.stat().st_size / 1e6, 2), 'MB')


if __name__ == '__main__':
    main()
