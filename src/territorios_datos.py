"""Cifras de las páginas de entrada por territorio (src/territorios.py).

Todo sale de las descargas públicas del mapa (generales-2026/descargas/), las mismas que puede bajarse
cualquier lector: resultados al Congreso por municipio desde 1977 y por sección censal desde 2004,
con la renta del INE por sección.
"""
import pathlib, sys
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / 'generales-2026' / 'descargas'
sys.path.insert(0, str(ROOT / 'generales-2026' / 'src'))
from partidos import FAMILIAS, ALIAS, PROPIAS  # noqa: E402

# Las listas con código propio en noviembre de 2019 y 2023 (generales-2026/src/mapa_listas_propias.py: UPN, ¡Teruel
# Existe!, PRC, CUP, Soria ¡Ya!...) van detrás de las familias: solo tienen columnas en esas dos elecciones.
FAM = [c for c, _, _ in FAMILIAS] + [c for c, _, _ in PROPIAS]
_PROPIAS = [c for c, _, _ in PROPIAS]
NOMBRE = {c: n for c, n, _ in FAMILIAS + PROPIAS}
COLOR = {c: col for c, _, col in FAMILIAS + PROPIAS}
# Empate a votos entre los dos primeros (generales-2026/src/mapa_empates.py): «EMPATE» en la columna <elección>_gana
NOMBRE['EMPATE'], COLOR['EMPATE'] = 'Empate', '#8a8486'
GENERALES = ['1977_06', '1979_03', '1982_10', '1986_06', '1989_10', '1993_06', '1996_03', '2000_03',
             '2004_03', '2008_03', '2011_11', '2015_12', '2016_06', '2019_04', '2019_11', '2023_07']
ETIQUETA = {'2019_04': 'abr. 2019', '2019_11': 'nov. 2019'}
FECHA = {'1977_06': '15 de junio de 1977', '1979_03': '1 de marzo de 1979', '1982_10': '28 de octubre de 1982', '1986_06': '22 de junio de 1986',
         '1989_10': '29 de octubre de 1989', '1993_06': '6 de junio de 1993', '1996_03': '3 de marzo de 1996', '2000_03': '12 de marzo de 2000',
         '2004_03': '14 de marzo de 2004', '2008_03': '9 de marzo de 2008', '2011_11': '20 de noviembre de 2011', '2015_12': '20 de diciembre de 2015',
         '2016_06': '26 de junio de 2016', '2019_04': '28 de abril de 2019', '2019_11': '10 de noviembre de 2019', '2023_07': '23 de julio de 2023'}
ULTIMA = '2023_07'


def etiqueta(y):
    return ETIQUETA.get(y, y[:4])


def nombre_familia(c, y):
    """Nombre de la familia en esa elección (AP antes de 1989, PCE / PSUC antes de 1986...)."""
    for hasta, alias in ALIAS.get(c, []):
        if y[:4] < hasta:
            return alias
    return NOMBRE[c]


def _carga():
    m = pd.read_csv(D / 'municipios.csv', dtype={'mun_code': str})
    h = pd.read_csv(D / 'municipios_historico.csv', dtype={'mun_code': str})
    mun = m.merge(h.drop(columns=['municipio', 'provincia']), on='mun_code', how='left')
    mun = mun.copy()
    mun['prov'] = mun.mun_code.str[:2]
    s = pd.read_csv(D / 'secciones.csv', dtype={'tract_code': str, 'mun_code': str}, usecols=['tract_code', 'mun_code', 'renta_uc', f'{ULTIMA}_gana'])
    lar = pd.read_csv(D / 'resultados_secciones_largo.csv', dtype={'tract_code': str, 'mun_code': str})
    lar = lar[lar.eleccion == ULTIMA].merge(s[['tract_code', 'renta_uc', f'{ULTIMA}_gana']].rename(columns={f'{ULTIMA}_gana': 'gana'}), on='tract_code', how='left')
    lar['prov'] = lar.tract_code.str[:2]
    return mun, lar


MUN, SEC = _carga()

# En 2015 y en noviembre de 2019 la familia «Sumar / Podemos / IU» reúne dos listas que fueron por separado
# (Podemos e IU-Unidad Popular; Unidas Podemos y Más País), y en 2011 y abril de 2019, en la Comunitat Valenciana
# (EUPV y Compromís-Q; Unides Podem y Compromís). generales-2026/src/listas_separadas.py guarda los
# votos de la segunda por sección: con ellos el más votado se calcula con cada lista, no con la suma.
SEPARADAS = ('2011_11', '2015_12', '2019_04', '2019_11')
FUSIONES = {'36011': '36902', '36012': '36902', '15026': '15902', '15063': '15902'}   # las de construir.py
LS = pd.read_csv(D / 'listas_separadas.csv', dtype={'tract_code': str}) if (D / 'listas_separadas.csv').exists() else None
if LS is not None:
    _m = LS.assign(mun_code=LS.tract_code.str[:5].replace(FUSIONES)).groupby(['eleccion', 'mun_code']).sumar_b.sum()
    for _y in SEPARADAS:
        MUN[f'{_y}_vSUMAR_B'] = MUN.mun_code.map(_m.loc[_y]).fillna(0) if _y in _m.index.get_level_values(0) else 0
# las familias que solo existen en 1933-1936 (Segunda República) no están en las descargas desde 1977
FAM = [c for c in FAM if any(f'{y}_v{c}' in MUN.columns for y in GENERALES)]


def resultado(df, y):
    """Voto por familia sobre voto válido, participación, votantes y censo de un conjunto de municipios."""
    v = df.reindex(columns=[f'{y}_v{c}' for c in FAM]).fillna(0)   # una lista propia no tiene columna en las demás elecciones
    pct = df.reindex(columns=[f'{y}_{c}' for c in FAM]).fillna(0).sum(axis=1)
    ok = pct > 0
    validos = (v[ok].sum(axis=1) / pct[ok]).sum()   # voto válido = votos a candidaturas + blancos
    votos = {c: v[f'{y}_v{c}'][ok].sum() for c in FAM}
    # una lista propia con menos del 0,5 % del voto en el territorio vuelve a «Otros» (las tablas y gráficos solo muestran
    # lo que llega al 0,5 %): así la suma de lo que se ve sigue siendo el 100 % y «Otros» no pierde votos
    a_otros(votos, validos)
    con_part = df[df[f'{y}_part'].notna()]
    censo, votantes = con_part[f'{y}_censo'].sum(), con_part[f'{y}_votantes'].sum()
    b = df[f'{y}_vSUMAR_B'][ok].sum() if f'{y}_vSUMAR_B' in df else 0
    return {'pct': {c: votos[c] / validos if validos else None for c in FAM}, 'votos': votos, 'validos': validos,
            'sumar_b': b / validos if validos and b else None,
            'part': votantes / censo if censo else None, 'censo': censo, 'votantes': votantes,
            'municipios': int(ok.sum()), 'sin_dato': int((~ok & df[f'{y}_censo'].fillna(0).gt(0)).sum())}


def a_otros(votos, validos):
    """Las listas propias con menos del 0,5 % del voto del territorio, de vuelta en «Otros»."""
    for c in [c for c in _PROPIAS if c in votos]:
        if validos and votos[c] and votos[c] / validos < 0.005:
            votos['OTROS'] += votos[c]
            votos[c] = 0
    return votos


def pct_listas(r):
    """Voto de cada familia, salvo que la de Sumar / Podemos / IU cuenta solo su lista más votada en las elecciones
    en que fue en dos (2015 y nov. 2019): así se compara lista con lista."""
    p = {c: x for c, x in r['pct'].items() if c != 'OTROS' and x}
    b = r.get('sumar_b')
    if b and 'SUMAR' in p:
        p['SUMAR'] = max(p['SUMAR'] - b, b)
    return p


def empate(r):
    """Las dos familias empatadas a votos en el primer puesto (por orden de FAM), o None."""
    p = pct_listas(r)
    if len(p) < 2:
        return None
    o = sorted(sorted(p, key=FAM.index), key=lambda k: -round(p[k], 9))
    return tuple(sorted(o[:2], key=FAM.index)) if round(p[o[0]], 9) == round(p[o[1]], 9) and p[o[0]] > 0 else None


def ganador(r):
    p = pct_listas(r)
    # en un empate exacto, el orden de FAM (no el del diccionario) decide, para que el resultado no cambie
    # (redondeado: dos listas empatadas a votos no deben separarse por el error de coma flotante, Goñi 2015)
    return max(sorted(p, key=FAM.index), key=lambda k: round(p[k], 9)) if p else None


# Nombre de la lista de la familia Sumar / Podemos / IU en cada elección desde 2004, y el de la segunda lista
# cuando fue en dos. Por provincia donde la candidatura tuvo otro nombre (Cataluña, Comunitat Valenciana, Galicia).
_CAT, _VAL, _GAL = ('08', '17', '25', '43'), ('03', '12', '46'), ('15', '27', '32', '36')
LISTA_SUMAR = {
    '2004_03': ('IU', {_CAT: 'ICV-EUiA'}), '2008_03': ('IU', {_CAT: 'ICV-EUiA'}), '2011_11': ('IU', {_CAT: 'ICV-EUiA', _VAL: 'EUPV'}),
    '2015_12': ('Podemos', {_CAT: 'En Comú Podem', _VAL: 'Compromís-Podemos', _GAL: 'En Marea'}),
    '2016_06': ('Unidos Podemos', {_CAT: 'En Comú Podem', _VAL: 'A la valenciana', _GAL: 'En Marea'}),
    '2019_04': ('Unidas Podemos', {_CAT: 'En Comú Podem', _VAL: 'Unides Podem', _GAL: 'En Común-Unidas Podemos'}),
    '2019_11': ('Unidas Podemos', {_CAT: 'En Comú Podem', _VAL: 'Unides Podem', _GAL: 'En Común-Unidas Podemos'}),
    '2023_07': ('Sumar', {}),
}
SEGUNDA_SUMAR = {'2011_11': ('Compromís-Q', {}), '2015_12': ('IU-Unidad Popular', {_VAL: 'EUPV-Unitat Popular'}),
                 '2019_04': ('Compromís', {}), '2019_11': ('Más País', {_VAL: 'Més Compromís'})}


def nota_separadas(serie, ys, prov=None):
    """Nota bajo la tabla: en qué elecciones la columna «Sumar / Podemos / IU» suma dos listas, y cuáles."""
    out = []
    for y in ys:
        r = serie.get(y)
        if r and r.get('sumar_b') and y in SEGUNDA_SUMAR:
            out.append(f'en {etiqueta(y)}, {_por_prov(LISTA_SUMAR, y, prov)} y {_por_prov(SEGUNDA_SUMAR, y, prov)}')
    if not out:
        return ''
    return ('«Sumar / Podemos / IU» suma dos listas que se presentaron por separado (' + '; '.join(out)
            + '); el más votado se calcula lista a lista.')


def _por_prov(tabla, y, prov):
    if y not in tabla:
        return None
    n, reg = tabla[y]
    return next((v for ps, v in reg.items() if prov in ps), n)


def nombre_ganador(r, y, prov=None):
    """Nombre de la lista más votada en esa elección: el de la familia, salvo Sumar / Podemos / IU desde 2004, que
    lleva el de la candidatura de ese año (Podemos, En Comú Podem, Unidas Podemos, Más País...)."""
    e = empate(r)
    if e:
        return 'Empate: ' + ' y '.join(nombre_familia(c, y) for c in e)
    g = ganador(r)
    if g != 'SUMAR' or y not in LISTA_SUMAR:
        return nombre_familia(g, y) if g else None
    b = r.get('sumar_b')
    if b and b > r['pct']['SUMAR'] - b:
        return _por_prov(SEGUNDA_SUMAR, y, prov)
    return _por_prov(LISTA_SUMAR, y, prov)


def serie(df):
    """Todas las generales desde 1977; el 29N de 2026 (Y29N) se añade al final de este módulo."""
    return {y: resultado(df, y) for y in GENERALES + ([Y29N] if 'Y29N' in globals() else [])}


def por_renta(sec, partes=5, minimo=8):
    """Secciones ordenadas por renta y agrupadas en `partes` grupos con el mismo censo (quintiles por defecto).
    Sin resultado si no hay al menos `minimo` secciones por grupo."""
    s = sec[sec.renta_uc.notna() & (sec.censo > 0)].sort_values('renta_uc').copy()
    if len(s) < partes * minimo:
        return None
    acum = s.censo.cumsum() / s.censo.sum()
    s['q'] = (acum * partes).clip(upper=partes - 1e-9).astype(int)
    out = []
    for q, g in s.groupby('q'):
        val = (g.candidaturas + g.blancos).sum()
        out.append({'q': q + 1, 'desde': g.renta_uc.min(), 'hasta': g.renta_uc.max(), 'secciones': len(g),
                    'part': g.votantes.sum() / g.censo.sum(), 'pct': {c: g[c].sum() / val for c in FAM}})
    return out


ESPANA = resultado(MUN, ULTIMA)

# ------------------------------------------------------------------ 29N de 2026
# Elecciones del 29 de noviembre de 2026, municipio a municipio: el escrutinio provisional de Interior guardado al terminar
# (actualidad/src/resumenes/datos/worker_29n_final.json), sin voto exterior (CERA), como las demás. Mismas familias
# (generales-2026/src/partidos.py). Podemos se presentó aparte del Frente Amplio: la familia «Sumar / Podemos / IU»
# suma las dos listas y el más votado se calcula lista a lista (vSUMAR_B = Podemos), como en 2015 y noviembre de 2019.
# No hay aún resultados por sección en las descargas: lo que va por sección (renta, barrios) sigue siendo de 2023 (ULTIMA).
Y29N = '2026_11'
GENERALES29 = GENERALES + [Y29N]
FECHA[Y29N] = '29 de noviembre de 2026'
LISTA_SUMAR[Y29N] = ('Frente Amplio', {_CAT: 'Comuns-Front Amplí', _VAL: 'Compromís', ('35', '38'): 'NC-BC, Podemos, IU, Sumar', ('07',): 'Aramés-EU-MS'})
SEGUNDA_SUMAR[Y29N] = ('Podemos', {})


def _carga_29n():
    import json
    sys.path.insert(0, str(ROOT / 'actualidad' / 'src' / 'resumenes'))
    from resultados_29n import familia   # la de las piezas del 29N: Compromís con el Frente Amplio, Adelante Andalucía aparte...
    w = json.load(open(ROOT / 'actualidad' / 'src' / 'resumenes' / 'datos' / 'worker_29n_final.json', encoding='utf-8'))
    fam = [{'FA': 'SUMAR', 'PODEMOS': 'SUMAR'}.get(familia(x), familia(x)) for x in w['siglas']]
    fam = [f if f in FAM else 'OTROS' for f in fam]
    podemos = [x.upper() == 'PODEMOS' for x in w['siglas']]
    filas = []
    for c, a in w['mun'].items():
        if not a[1]:   # sin mesas escrutadas
            continue
        r = {'mun_code': c, 'censo': a[0], 'votantes': a[2], 'blancos': a[3]}
        for f, pod, n in zip(fam, podemos, a[5:]):
            if n:
                r['v' + f] = r.get('v' + f, 0) + n
                if pod:
                    r['vSUMAR_B'] = r.get('vSUMAR_B', 0) + n
        filas.append(r)
    d = pd.DataFrame(filas).set_index('mun_code').fillna(0)
    vs = [k for k in d.columns if k.startswith('v') and k not in ('vSUMAR_B', 'votantes')]
    val = d[vs].sum(axis=1) + d.blancos
    out = pd.DataFrame(index=d.index)
    for k in vs:
        out[f'{Y29N}_{k}'] = d[k]
        out[f'{Y29N}_{k[1:]}'] = (d[k] / val).where(val > 0)
    out[f'{Y29N}_vSUMAR_B'] = d.get('vSUMAR_B', 0)
    out[f'{Y29N}_censo'], out[f'{Y29N}_votantes'] = d.censo, d.votantes
    out[f'{Y29N}_part'] = (d.votantes / d.censo).where(d.censo > 0)
    return out


_m29 = _carga_29n()
MUN = MUN.drop(columns=[c for c in MUN.columns if c.startswith(Y29N)], errors='ignore').merge(_m29, left_on='mun_code', right_index=True, how='left')


def _gana(row_df):
    r = resultado(row_df, Y29N)
    e = empate(r)
    return 'EMPATE' if e else ganador(r)


MUN[f'{Y29N}_gana'] = [(_gana(MUN.iloc[[i]]) if pd.notna(MUN[f'{Y29N}_censo'].iat[i]) else None) for i in range(len(MUN))]
ESPANA29 = resultado(MUN, Y29N)



# ---------- el 29N por sección censal, llevado a las secciones de 2023 (14-12-2026) ----------
# Interior dio el 29N con el seccionado de 2026 (generales-2026/data/directo/secciones/<prov>.json, todas las candidaturas).
# Las fichas de barrio, la renta (Atlas del INE, 2023) y los mapas van con las secciones de 2023, así que cada sección de 2026
# se lleva a las de 2023 con la correspondencia de generales-2026/data/sec26/<prov>.json (src/secciones_2026.py):
# las que siguen igual, a sí mismas; las renumeradas o retocadas, a su sección de 2023 (c23); las que salen de unir varias
# de 2023, repartidas entre ellas por su censo de 2023; las partes de una sección partida, a la sección de 2023 que las
# contenía (madre); si no hay correspondencia limpia pero el código sigue, a esa misma sección. Las pocas que quedan
# sin ninguna (SIN_SECCION, en torno al 0,5 % del censo) no entran en los cálculos por sección.
SIN_SECCION = {'secciones': 0, 'censo': 0}


def _secciones_29n():
    import json
    from resultados_29n import familia
    base = ROOT / 'generales-2026' / 'data'
    c23 = SEC.set_index('tract_code').censo
    filas = {}
    for f in sorted((base / 'directo' / 'secciones').glob('*.json')):
        p = f.stem
        d = json.load(open(f, encoding='utf-8'))
        fam = [{'FA': 'SUMAR', 'PODEMOS': 'SUMAR'}.get(familia(x), familia(x)) for x in d['siglas']]
        fam = [x if x in FAM else 'OTROS' for x in fam]
        pod = [x.upper() == 'PODEMOS' for x in d['siglas']]
        mapa = {}
        if (base / 'sec26' / f'{p}.json').exists():
            cod23 = json.load(open(base / 'sec' / f'{p}.json', encoding='utf-8'))['cod']
            P = json.load(open(base / 'sec26' / f'{p}.json', encoding='utf-8'))
            for j, c in enumerate(P['cod']):
                lista = [cod23[k] for k in P['c23'][j]]
                if c in c23.index:   # el mismo código que en los resultados de 2023: esa sección (como en las demás elecciones)
                    mapa[c] = [(c, 1.0)]
                elif lista:
                    w = [c23.get(x, 0) or 0 for x in lista]
                    t = sum(w) or len(lista)
                    mapa[c] = [(x, (wi or (0 if sum(w) else 1)) / t) for x, wi in zip(lista, w)]
                elif P['madre'][j] >= 0:
                    mapa[c] = [(cod23[P['madre'][j]], 1.0)]
                else:   # sin correspondencia limpia: si el código sigue existiendo en 2023, a esa misma sección
                    mapa[c] = [(c, 1.0)] if c in c23.index else []
        for c, a in d['s'].items():
            destino = mapa.get(c, [(c, 1.0)])
            destino = [(x, w) for x, w in destino if x in c23.index]
            if not destino:
                SIN_SECCION['secciones'] += 1
                SIN_SECCION['censo'] += a[0]
                continue
            v = {'censo': a[0], 'votantes': a[1], 'blancos': a[2], 'nulos': a[3]}
            for fa, po, n in zip(fam, pod, a[4:]):
                if n:
                    v[fa] = v.get(fa, 0) + n
                    if po:
                        v['sumar_b'] = v.get('sumar_b', 0) + n
            for x, w in destino:
                r = filas.setdefault(x, {})
                for k, n in v.items():
                    r[k] = r.get(k, 0) + n * w
    s = pd.DataFrame.from_dict(filas, orient='index').fillna(0)
    s.index.name = 'tract_code'
    for c in FAM + ['sumar_b']:
        if c not in s:
            s[c] = 0.0
    s['candidaturas'] = s[FAM].sum(axis=1)
    s = s.reset_index()
    info = SEC[['tract_code', 'mun_code', 'renta_uc', 'prov']]
    s = s.merge(info, on='tract_code', how='left')
    s['eleccion'] = Y29N
    fams = [c for c in FAM if c != 'OTROS']
    m = s[fams].max(axis=1)
    s['gana'] = s[fams].idxmax(axis=1).where(m > 0)
    s.loc[(s[fams].eq(m, axis=0).sum(axis=1) > 1) & (m > 0), 'gana'] = 'EMPATE'
    return s


def _ganadores_29n():
    """Lista más votada en cada sección del 29N, con las secciones de 2026 tal como votaron (sin llevarlas a las de 2023)."""
    import json
    from resultados_29n import familia
    cuenta, n, filas = {}, 0, []
    for f in sorted((ROOT / 'generales-2026' / 'data' / 'directo' / 'secciones').glob('*.json')):
        d = json.load(open(f, encoding='utf-8'))
        fam = [{'FA': 'SUMAR', 'PODEMOS': 'SUMAR'}.get(familia(x), familia(x)) for x in d['siglas']]
        fam = [x if x in FAM else 'OTROS' for x in fam]
        for c, a in d['s'].items():
            filas.append((c, c[:5], a[0], a[1]))
            v = {}
            for fa, k in zip(fam, a[4:]):
                if fa != 'OTROS':   # lista a lista: Frente Amplio y Podemos no se suman para ver quién gana
                    v[(fa, len(v))] = k
            if not v or max(v.values()) <= 0:
                continue
            n += 1
            m = max(v.values())
            top = [fa for (fa, _), k in v.items() if k == m]
            g = 'EMPATE' if len(top) > 1 else top[0]
            cuenta[g] = cuenta.get(g, 0) + 1
    return pd.Series(cuenta).sort_values(ascending=False), n, pd.DataFrame(filas, columns=['tract_code', 'mun_code', 'censo', 'votantes'])


SEC23 = SEC
SEC = _secciones_29n()
GANA26, NSEC26, SEC26 = _ganadores_29n()   # SEC26: las secciones de 2026 tal como votaron (censo y votantes)   # desde el 14-12-2026, los bloques por sección van con el 29N (en las secciones de 2023)
