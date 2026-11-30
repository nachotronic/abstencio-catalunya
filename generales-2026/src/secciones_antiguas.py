"""Generales de 1982 a 2000 en las secciones censales de 2023: cada sección se pinta con el nivel más fino que sea fiable.

Las secciones de entonces no son las de ahora aunque conserven el código: en cuarenta años los ayuntamientos las han
dividido, unido y renumerado. Para cada sección de 2023 y cada elección:

  0  su sección de entonces, si existe el mismo código y pesa lo mismo dentro de su municipio (su parte del censo del
     municipio, entonces y en 2023, no cambia más de un tercio: entre 0,75 y 1,33 veces). Un municipio que en 2023 es
     una sola sección también va aquí: la sección es el municipio entero;
  1  si no, su distrito censal de entonces, con la misma prueba (el resultado es el de todo el distrito);
  2  si tampoco, el municipio (el mismo dato que el mapa por municipios).

La prueba se ha comprobado en elecciones recientes, en las que casi nada ha cambiado: deja pasar el 96 % del censo de 2023
en noviembre de 2019 y el 93 % en 2016. Una sección o un distrito no pasan, y bajan de nivel, si el fichero de mesas trae
algo raro en alguna de sus mesas: censo a cero con votos (Ciudad Real en 1982), censo topado en 9.999 (Madrid en 1982),
más votantes que censo o votos por candidatura que no suman los de la mesa (falta la mesa en el fichero de Interior), o si
su participación sale a cero o a más de 20 puntos de la de su municipio (mesas que faltan en el fichero).

Escribe data/sec/<provincia>_<elección>.json (las mismas columnas que las demás elecciones aparte, más <elección>_niv con
el nivel de cada sección) y marca esas elecciones con secciones en data/meta.json. No toca nada más.
Uso:  python3 generales-2026/src/secciones_antiguas.py ~/.cache/generales/pollspaindata/inst/extdata
"""
import glob, json, os, sys
import numpy as np, pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from partidos import familia, CODIGOS  # noqa: E402

WEB = os.path.join(AQUI, '..', 'data')
ELECCIONES = ['1982_10', '1986_06', '1989_10', '1993_06', '1996_03', '2000_03']
LO, HI = 0.75, 1.33
EMPATE = -2
FAM = [k for k in CODIGOS if k != 'OTROS']


def mesas(E, y):
    """Votos por sección con el código de la época (10 dígitos) y familia, y si la sección trae algo raro."""
    m = pd.read_parquet(f'{E}/raw_poll_stations_congress_{y}.parquet')
    v = pd.read_parquet(f'{E}/raw_candidacies_poll_congress_{y}.parquet')
    c = pd.read_parquet(f'{E}/raw_candidacies_congress_{y}.parquet').drop_duplicates('id_candidacies')
    c['abbrev_candidacies'] = c.abbrev_candidacies.fillna(c.name_candidacies)
    c['fam'] = [familia(a, n) for a, n in zip(c.abbrev_candidacies, c.name_candidacies)]
    k = ['cod_INE_prov', 'cod_INE_mun', 'cod_mun_district', 'cod_sec', 'cod_poll_station']
    for d in (m, v):
        d['cod_sec'] = d.cod_sec.str.zfill(4).str[-3:]
        d['t'] = d.cod_INE_prov + d.cod_INE_mun + d.cod_mun_district + d.cod_sec
    m, v = m[m.cod_INE_mun != '999'], v[v.cod_INE_mun != '999']
    v = v.merge(c[['id_candidacies', 'fam']], on='id_candidacies', how='left')
    assert v.fam.notna().all(), y
    # mesa a mesa: votos por candidatura frente a la casilla de la mesa
    sv = v.groupby(k).ballots.sum()
    m = m.set_index(k)
    m['suma'] = sv.reindex(m.index).fillna(0)
    m['votantes'] = m.blank_ballots + m.invalid_ballots + m.party_ballots
    m['rara'] = (((m.census_INE <= 0) & (m.votantes > 0)) | (m.census_INE >= 9999)
                 | (m.votantes > m.census_INE * 1.02 + 5)
                 | ((m.suma - m.party_ballots).abs() > (m.party_ballots * .01).clip(lower=3)))
    m = m.reset_index()
    s = m.groupby('t').agg(censo=('census_INE', 'sum'), blancos=('blank_ballots', 'sum'), nulos=('invalid_ballots', 'sum'),
                           cand=('party_ballots', 'sum'), rara=('rara', 'any'))
    pv = v.pivot_table(index='t', columns='fam', values='ballots', aggfunc='sum', fill_value=0).reindex(columns=CODIGOS, fill_value=0)
    s = s.join(pv).fillna({k: 0 for k in CODIGOS})
    s['votantes'] = s.blancos + s.nulos + s.cand
    return s


def tasas(s, fams):
    """part, familias (sobre votos válidos: candidaturas + blanco) y ganador, como construir.tasas()."""
    val = (s.cand + s.blancos).where(lambda x: x > 0)
    out = pd.DataFrame(index=s.index)
    out['part'] = (s.votantes / s.censo.where(s.censo > 0)).where(lambda p: p <= 1)
    for f in fams:
        out[f] = s[f] / val
    sub = s[[f for f in FAM if f in fams]]
    top = sub.max(axis=1)
    gana = sub.idxmax(axis=1).map(CODIGOS.index)
    empate = (sub.eq(top, axis=0).sum(axis=1) > 1) & (top > 0)
    out['gana'] = np.where(s.cand > 0, np.where(empate, EMPATE, gana), -1)
    return out


def peso(censo, n):
    """Parte del censo de su municipio (n = dígitos de la unidad: 10 sección, 7 distrito)."""
    g = censo.groupby(censo.index.str[:n]).sum()
    tot = g.groupby(g.index.str[:5]).transform('sum')
    return g / tot.where(tot > 0)


def main(E):
    meta = json.load(open(os.path.join(WEB, 'meta.json')))
    mun = json.load(open(os.path.join(WEB, 'municipios-ligero.json')))
    mi = {c: i for i, c in enumerate(mun['cod'])}
    provs = sorted(os.path.basename(f)[:2] for f in glob.glob(os.path.join(WEB, 'sec', '[0-9][0-9].json')))
    base = {p: json.load(open(os.path.join(WEB, 'sec', f'{p}.json'))) for p in provs}
    cod = pd.Index([c for p in provs for c in base[p]['cod']])
    c23 = pd.Series([x for p in provs for x in base[p]['2023_07_censo']], index=cod, dtype=float).fillna(0)
    w23s, w23d = peso(c23, 10), peso(c23, 7)
    nsec = pd.Series(cod.str[:5]).value_counts()
    ndis = pd.Series(cod.str[:7]).drop_duplicates().str[:5].value_counts()
    resumen = {}
    for y in ELECCIONES:
        ey = json.load(open(os.path.join(WEB, 'e', f'{y}.json')))
        fams = [f for f in CODIGOS if f'{y}_{f}' in ey]
        s = mesas(E, y)
        d = s.groupby(s.index.str[:7]).sum()
        d['rara'] = s.groupby(s.index.str[:7]).rara.any()
        ts, td = tasas(s, fams), tasas(d, fams)
        # participación imposible: sin dato con censo, o a más de 20 puntos de la del municipio (mesas que faltan
        # en el fichero, o un censo que no casa con los votos; 0 % en 1101210012 en 1986, 14 % en 3501601044 en 1982).
        # Esa sección o ese distrito suben al nivel siguiente
        pm = pd.Series({c: ey[f'{y}_part'][i] for c, i in mi.items()}, dtype=float)
        for x, tx in ((s, ts), (d, td)):
            ref = pm.reindex(x.index.str[:5]).values
            x['rara'] = x.rara | ((x.censo > 0) & (tx.part.isna() | (tx.part.fillna(0) == 0)
                                                   | (np.abs(tx.part.fillna(0).values - np.nan_to_num(ref, nan=0)) > .20)))
            print(y, 'participación imposible:', int(((x.censo > 0) & (np.abs(tx.part.fillna(0).values - np.nan_to_num(ref, nan=0)) > .20)).sum()),
                  'secciones' if x is s else 'distritos')
        ws, wd = peso(s.censo, 10), peso(s.censo, 7)
        rs = (ws.reindex(cod) / w23s.reindex(cod)).values
        rd = wd.reindex(cod.str[:7]).values / w23d.reindex(cod.str[:7]).where(lambda x: x > 0).values
        ok_s = (np.nan_to_num(rs) >= LO) & (np.nan_to_num(rs) <= HI) & ~s.rara.reindex(cod).fillna(True).astype(bool).values
        ok_d = (np.nan_to_num(rd) >= LO) & (np.nan_to_num(rd) <= HI) & ~d.rara.reindex(cod.str[:7]).fillna(True).astype(bool).values
        # municipios en que la suma de sus mesas no da el resultado del municipio (más de un punto en alguna familia):
        # el fichero de mesas no es fiable ahí (51 en 1982, Madrid entre ellos; ninguno de 1986 a 2000), van por municipio
        sm = s.groupby(s.index.str[:5]).sum()
        vm = (sm.cand + sm.blancos).where(lambda x: x > 0)
        mal = set()
        for c, r in sm.iterrows():
            i = mi.get(c)
            if i is None or pd.isna(vm[c]):
                mal.add(c); continue
            if any(ey[f'{y}_{f}'][i] is not None and abs(r[f] / vm[c] - ey[f'{y}_{f}'][i]) > .01 for f in fams):
                mal.add(c)
        malm = cod.str[:5].isin(mal)
        ok_s &= ~malm; ok_d &= ~malm
        print(y, 'municipios con mesas que no cuadran con el municipio:', len(mal))
        una = (nsec.reindex(cod.str[:5]).values == 1)
        un_dis = (ndis.reindex(cod.str[:5]).values == 1)   # un solo distrito en 2023: el distrito es el municipio
        niv = np.where(una, 0, np.where(ok_s, 0, np.where(ok_d & ~un_dis, 1, 2)))
        uso_mun = una | (niv == 2)
        cols = ['part', 'gana'] + fams
        out = pd.DataFrame(index=cod, columns=cols, dtype=float)
        a = ts.reindex(cod)[cols].values
        b = td.reindex(cod.str[:7])[cols].values
        idx = np.array([mi.get(c[:5], -1) for c in cod])
        mm = np.array([[ey[f'{y}_{k}'][i] if i >= 0 and ey[f'{y}_{k}'][i] is not None else np.nan for k in cols] for i in idx], dtype=float)
        out[:] = np.where(uso_mun[:, None], mm, np.where((niv == 1)[:, None], b, a))
        censo = np.where(uso_mun, [ey[f'{y}_censo'][i] if i >= 0 and ey[f'{y}_censo'][i] is not None else np.nan for i in idx],
                         np.where(niv == 1, d.censo.reindex(cod.str[:7]).values, s.censo.reindex(cod).values))
        out['censo'] = censo
        out['niv'] = niv
        # resumen: censo de 2023 por nivel
        t = c23.sum()
        resumen[y] = {'seccion': round(float(c23[(niv == 0)].sum() / t), 3), 'distrito': round(float(c23[niv == 1].sum() / t), 3),
                      'municipio': round(float(c23[niv == 2].sum() / t), 3),
                      'sin_ganador': round(float(c23[out['gana'].fillna(-1).values.astype(float) == -1].sum() / t), 3)}
        print(y, resumen[y])
        for p in provs:
            sub = out.loc[base[p]['cod']]
            j = {}
            for k in cols:
                vals = sub[k].values
                if k == 'gana':
                    j[f'{y}_gana'] = [-1 if pd.isna(v) else int(v) for v in vals]
                else:
                    j[f'{y}_{k}'] = [None if pd.isna(v) else round(float(v), 3) for v in vals]
            j[f'{y}_censo'] = [None if pd.isna(v) else int(v) for v in sub.censo.values]
            j[f'{y}_niv'] = [int(v) for v in sub.niv.values]
            json.dump(j, open(os.path.join(WEB, 'sec', f'{p}_{y}.json'), 'w'), separators=(',', ':'))
    for e in meta['elecciones']:
        if e['cod'] in ELECCIONES:
            e['secciones'] = True
            e['niveles'] = True   # app.js: en la ficha, de qué nivel sale el resultado (<elección>_niv)
    json.dump(meta, open(os.path.join(WEB, 'meta.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    return resumen


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1])
