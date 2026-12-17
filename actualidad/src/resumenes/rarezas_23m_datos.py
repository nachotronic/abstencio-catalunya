"""Datos de las piezas de rarezas y de sorteos de las municipales de 2023 (rarezas_23m.py), del fichero oficial de Interior.

Nacho, 14-12-2026: «Tenemos que empezar a pensar en anomalías municipales» («temas curiosos respecto a elecciones municipales y AA»),
«Y cosas sobre Vox», «Hazlas todas», «Habría que hacer una pieza con el sistema de voto por sorteo y todas las peculiaridades»,
«Y cosas más agregadas».

Fuente: Ministerio del Interior, municipales del 28-5-2023, resultados oficiales por municipio (04202305_MUNI.zip, en la carpeta
del proyecto municipales-2027/fuentes): 03 candidaturas, 04 candidatos de los municipios de más de 250 habitantes (sexo y si
salieron elegidos; la fecha de nacimiento viene a cero), 05 totales por municipio, 06 votos y concejales de cada candidatura,
11 totales de los municipios de 250 habitantes o menos y 12 sus candidatos, con los votos de cada uno.
Avisos del fichero:
- El «censo del INE» de cada municipio ya incluye a los extranjeros inscritos (CERE): no se suma otra vez.
- En los municipios de listas abiertas cada elector puede votar a dos o cuatro candidatos (Ley Electoral, art. 184), y el campo
  de votos a candidaturas del fichero 11 suma votos, no votantes: ahí no se calcula la participación.
29N y generales de 2023: resultados_29n.py (Interior, por mesa, sin voto exterior).
Uso, desde la raíz: python3 actualidad/src/resumenes/rarezas_23m_datos.py /ruta/a/04202305_MUNI.zip
"""
import io
import json
import re
import pathlib
import sys
import zipfile

import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import resultados_29n as R  # noqa: E402

SALIDA = AQUI / 'datos' / 'rarezas_23m.json'


def lee(z, k):
    nombre = [x for x in z.namelist() if pathlib.Path(x).name.startswith(k + '04')][0]
    return io.TextIOWrapper(z.open(nombre), encoding='latin-1').read().splitlines()


def campos(lineas, pos, nombres):
    return pd.DataFrame([[l[a - 1:b].strip() for a, b in pos] for l in lineas if l.strip()], columns=nombres)


CATALUNYA = {'08', '17', '25', '43'}
IZQ = re.compile(r'PODEM|^I\.?U\.?\b|IZQUIERDA UNIDA|ESQUERRA UNIDA|COMPROM[IÍ]S\b|ACORD PER GUANYAR|ACUERDO PARA GANAR|M[ÁA]S MADRID|COMUNS|EN COM[UÚ]N?\b|'
                 r'CON ANDALUC|ADELANTE|EUPV|SUMAR|UNIDAS|M[ÉE]S PER|M[ÉE]S-|^M[ÉE]S\b')
def familia(ine, a, nm):
    """Familia de una candidatura por sus siglas y su nombre oficial (fichero 03 de Interior). Versión del editor (14-12-2026):
    en Cataluña, «Compromís Municipal» (CM) es Junts, «Candidatura de Progrés» es el PSC y «Compromís per X» son listas locales;
    fuera, «Compromís» es la coalición valenciana."""
    a, nm, cat = str(a).upper().strip(), str(nm).upper(), ine[:2] in CATALUNYA
    if re.match(r'^(PP\b|PP-|P\.P\.)', a) or 'PARTIDO POPULAR' in nm:
        return 'PP'
    if cat and re.search(r'CANDIDATURA DE PROGR[ÉÈE]S', nm):   # marca municipal del PSC (Interior la acumula al PSC)
        return 'PSOE'
    if 'PSOE' in a or re.match(r'^PSC\b|^PSC[ -]', a) or 'PSC-CP' in a or 'PARTIT DELS SOCIALISTES' in nm:
        return 'PSOE'
    if a == 'VOX' or nm.strip() == 'VOX':   # también «VOX ALMANSA», «VOX CAUDETE» (siglas locales, nombre VOX)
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


def dhondt(votos, n, contra=None):
    """Ley Electoral, art. 163.1: cocientes; a igual cociente, la lista con más votos. Igual número de votos: sorteo (aquí, sin resolver)."""
    esc = {k: 0 for k in votos}
    for _ in range(n):
        mejor = max(votos, key=lambda k: (votos[k] / (esc[k] + 1), votos[k], k != contra))   # contra: pierde los empates a votos (sorteo)
        esc[mejor] += 1
    return esc


def main(ruta):
    z = zipfile.ZipFile(ruta)
    c03 = campos(lee(z, '03'), [(9, 14), (15, 64), (65, 214)], ['cand', 'siglas', 'nom']).set_index('cand')
    cand, nomcand = c03.siglas, c03.nom
    c04 = campos(lee(z, '04'), [(10, 11), (13, 15), (16, 21), (25, 25), (101, 101), (120, 120)], ['prov', 'mun', 'cand', 'tipo', 'sexo', 'eleg'])
    m05 = campos(lee(z, '05'), [(12, 13), (14, 16), (17, 18), (19, 118), (129, 136), (142, 149), (158, 165), (190, 197), (198, 205), (206, 213), (214, 216)],
                 ['prov', 'mun', 'dist', 'nombre', 'pob', 'censo', 'cere', 'bl', 'nu', 'vc', 'esc'])
    m06 = campos(lee(z, '06'), [(10, 11), (12, 14), (15, 16), (17, 22), (23, 30), (31, 33)], ['prov', 'mun', 'dist', 'cand', 'votos', 'conc'])
    m11 = campos(lee(z, '11'), [(12, 13), (14, 16), (17, 116), (126, 128), (131, 133), (137, 139), (149, 151), (152, 154), (155, 157), (158, 159)],
                 ['prov', 'mun', 'nombre', 'pob', 'censo', 'cere', 'bl', 'nu', 'vc', 'esc'])
    m12 = campos(lee(z, '12'), [(10, 11), (12, 14), (15, 20), (21, 23), (101, 101), (120, 122), (123, 123)],
                 ['prov', 'mun', 'cand', 'votos_lista', 'sexo', 'votos', 'eleg'])
    for df in (c04, m05, m06, m11, m12):
        df['ine'] = df.prov + df.mun
    for df, cols in ((m05, ['pob', 'censo', 'cere', 'bl', 'nu', 'vc', 'esc']), (m06, ['votos', 'conc']),
                     (m11, ['pob', 'censo', 'cere', 'bl', 'nu', 'vc', 'esc']), (m12, ['votos_lista', 'votos'])):
        for c in cols:
            df[c] = pd.to_numeric(df[c])
    for df in (c04, m06, m12):
        df['siglas'] = df.cand.map(cand)

    T = pd.concat([m05[(m05.dist == '99') & (m05.mun != '999')].assign(ab=0), m11.assign(ab=1)])[
        ['ine', 'nombre', 'pob', 'censo', 'cere', 'bl', 'nu', 'vc', 'esc', 'ab']].set_index('ine')
    T['vot'] = T.bl + T.nu + T.vc
    L = m06[(m06.dist == '99') & (m06.mun != '999') & m06.ine.isin(T.index[T.ab == 0])].copy()
    L['fam'] = [familia(i, cand[c], nomcand[c]) for i, c in zip(L.ine, L.cand)]
    tit = c04[c04.tipo == 'T'].groupby(['ine', 'cand']).size().rename('ntit')
    L = L.join(tit, on=['ine', 'cand'])
    A = m12.copy()
    A['fam'] = [familia(i, cand[c], nomcand[c]) for i, c in zip(A.ine, A.cand)]

    # ---------------------------------------------------------------- filas de la ventana del mapa: [siglas, familia, votos, % × 10, concejales]
    def filas(ine):
        if T.at[ine, 'ab']:
            g = A[A.ine == ine].groupby(['siglas', 'fam'], as_index=False).agg(v=('votos_lista', 'first'), e=('eleg', lambda s: int((s == 'S').sum())))
            return [[r.siglas, r.fam, int(r.v), -1, int(r.e)] for r in g.sort_values('v', ascending=False).itertuples()]
        g = L[L.ine == ine].sort_values('votos', ascending=False)
        val = T.at[ine, 'vc'] + T.at[ine, 'bl']
        return [[r.siglas, r.fam, int(r.votos), round(1000 * r.votos / val) if val else 0, int(r.conc)] for r in g.itertuples()]

    def mun(ine, **extra):
        r = T.loc[ine]
        d = {'nombre': r.nombre, 'prov': R.PROV_NOMBRE.get(ine[:2], ine[:2]), 'pob': int(r.pob), 'censo': int(r.censo), 'votantes': int(r.vot),
             'blancos': int(r.bl), 'nulos': int(r.nu), 'concejales': int(r.esc), 'listas_abiertas': int(r.ab), 'filas': filas(ine)}
        d.update(extra)
        return d

    D = {'casos': {}}
    caso = lambda k, ine, **e: D['casos'].setdefault(k, {}).__setitem__(ine, mun(ine, **e))

    # ---------------------------------------------------------------- agregados
    elegidos = pd.concat([c04[c04.eleg == 'S'][['ine', 'sexo', 'siglas', 'cand']], A[A.eleg == 'S'][['ine', 'sexo', 'siglas', 'cand']]])
    elegidos['fam'] = [familia(i, cand[c], nomcand[c]) for i, c in zip(elegidos.ine, elegidos.cand)]
    conc_fam = elegidos.groupby('fam').size().sort_values(ascending=False)
    muj_fam = elegidos.groupby('fam').sexo.apply(lambda s: 100 * (s == 'F').mean())
    votos_fam = L.groupby('fam').votos.sum()
    conc_fam_cerradas = L.groupby('fam').conc.sum()
    D['agregados'] = {
        'municipios': len(T), 'municipios_cerradas': int((T.ab == 0).sum()), 'municipios_abiertas': int(T.ab.sum()),
        'concejales': len(elegidos), 'concejalas': int((elegidos.sexo == 'F').sum()), 'pct_concejalas': 100 * (elegidos.sexo == 'F').mean(),
        'concejales_cerradas': int(L.conc.sum()), 'concejales_abiertas': int((A.eleg == 'S').sum()),
        'candidaturas_cerradas': len(L), 'candidaturas_abiertas': int(A.groupby(['ine', 'cand']).ngroups),
        'candidatos_titulares_cerradas': int(tit.sum()), 'candidatos_abiertas': len(A),
        'censo': int(T.censo.sum()), 'cere': int(T.cere.sum()),
        'votantes_cerradas': int(T[T.ab == 0].vot.sum()), 'censo_cerradas': int(T[T.ab == 0].censo.sum()),
        'participacion_cerradas': 100 * T[T.ab == 0].vot.sum() / T[T.ab == 0].censo.sum(),
        'conc_fam': {k: int(v) for k, v in conc_fam.items()}, 'muj_fam': {k: float(v) for k, v in muj_fam.items()},
        'votos_fam_cerradas': {k: int(v) for k, v in votos_fam.items()}, 'conc_fam_cerradas': {k: int(v) for k, v in conc_fam_cerradas.items()},
        'listas_max': {k: int(v) for k, v in L.groupby('ine').size().sort_values(ascending=False).head(5).items()},
    }
    D['agregados']['votos_por_concejal'] = {k: D['agregados']['votos_fam_cerradas'][k] / D['agregados']['conc_fam_cerradas'][k]
                                            for k in votos_fam.index if D['agregados']['conc_fam_cerradas'].get(k)}
    nl = L.groupby('ine').size()
    T['nl'] = nl
    hornillo = T[(T.ab == 0)].assign(r=lambda x: x.nl / x.pob).sort_values('r', ascending=False).index[0]
    caso('mas_listas', hornillo, listas=int(T.at[hornillo, 'nl']))
    for ine in D['agregados']['listas_max']:
        caso('mas_listas', ine, listas=int(nl[ine]))

    # ---------------------------------------------------------------- nadie votó
    for ine in T.index[T.vot == 0]:
        caso('nadie_voto', ine)

    # ---------------------------------------------------------------- listas sin un voto y con menos votos que candidatos
    cero = L[L.votos == 0]
    for ine, g in cero.groupby('ine'):
        caso('lista_sin_votos', ine, siglas=sorted(g.siglas))
    D['lista_sin_votos'] = {'n': len(cero), 'por_siglas': {k: int(v) for k, v in cero.fam.value_counts().items()},
                            'n_menos_que_candidatos': int((L.votos < L.ntit).sum()),
                            'n_menos_que_candidatos_con_votos': int(((L.votos < L.ntit) & (L.votos > 0)).sum())}
    uno = L[(L.votos == 1) & (L.fam == 'VOX')]
    for ine in uno.ine:
        caso('vox_un_voto', ine)

    # ---------------------------------------------------------------- reparto: sorteos, empates de cociente, barrera, un voto
    sorteo, cociente, barrera, unvoto = [], [], [], []
    for ine, g in L.groupby('ine'):
        n_esc = int(T.at[ine, 'esc'])
        val = T.at[ine, 'vc'] + T.at[ine, 'bl']
        if not n_esc:
            continue
        ok = g[g.votos >= 0.05 * val]
        v = dict(zip(ok.cand, ok.votos))
        of = dict(zip(g.cand, g.conc))
        # 1. sorteo: dos listas con los mismos votos y distinto número de concejales oficiales
        vv = list(v.items())
        base = dhondt(v, n_esc)
        for i in range(len(vv)):
            for j in range(i + 1, len(vv)):
                a, b = vv[i][0], vv[j][0]
                # solo si el reparto oficial es el de D'Hondt salvo el desempate entre esas dos listas
                # (Guadassuar: el reparto oficial no sale de estos votos, no es un sorteo)
                cuadra = all(base[k] == of[k] for k in v if k not in (a, b)) and base[a] + base[b] == of[a] + of[b]
                if vv[i][1] == vv[j][1] and of[a] != of[b] and cuadra:
                    gana, pierde = (a, b) if of[a] > of[b] else (b, a)
                    sorteo.append(dict(ine=ine, votos=int(vv[i][1]), gana=cand[gana], pierde=cand[pierde], gana_fam=familia(ine, cand[gana], nomcand[gana]),
                                       conc_gana=int(of[gana]), conc_pierde=int(of[pierde]), n=n_esc, absoluta=bool(of[gana] > n_esc / 2)))
        # 2. empate de cocientes en el último concejal, resuelto por votos (no por sorteo)
        q = sorted([(vt / d, vt, k) for k, vt in v.items() for d in range(1, n_esc + 1)], reverse=True)
        if len(q) > n_esc and q[n_esc - 1][0] == q[n_esc][0] and q[n_esc - 1][1] != q[n_esc][1]:
            cociente.append(dict(ine=ine, gana=cand[q[n_esc - 1][2]], pierde=cand[q[n_esc][2]], votos_gana=int(q[n_esc - 1][1]), votos_pierde=int(q[n_esc][1])))
        # 3. barrera del 5 %: listas que sin ella habrían sacado concejal
        sin = dhondt(dict(zip(g.cand, g.votos)), n_esc)
        for k, e in sin.items():
            if k not in v and e > 0:
                fila = g[g.cand == k].iloc[0]
                barrera.append(dict(ine=ine, siglas=cand[k], fam=fila.fam, votos=int(fila.votos), pct=100 * fila.votos / val, conc=int(e)))
        # 4. un voto más a una lista le habría dado un concejal más (los demás votos, iguales; reparto con la regla del art. 163).
        # Cuentan también las listas a las que ese voto les habría hecho pasar el 5 % (Vallirana, editor 14-12); el voto de más
        # sube también los votos válidos y, con ellos, la barrera de las demás.
        todos = dict(zip(g.cand, g.votos))
        for k in todos:
            v2 = dict(todos)
            v2[k] += 1
            ok2 = {x: y for x, y in v2.items() if y >= 0.05 * (val + 1)}
            if k in ok2 and dhondt(ok2, n_esc, contra=k)[k] > base.get(k, 0):   # sin contar los casos en que el voto de más solo lleva a un sorteo
                unvoto.append(dict(ine=ine, siglas=cand[k], barrera=k not in v))
                break
    D['sorteo'] = sorteo
    D['cociente'] = cociente
    D['barrera'] = barrera
    D['unvoto'] = unvoto
    for c in cociente:
        caso('cociente', c['ine'])
    for u in unvoto:
        caso('unvoto', u['ine'], siglas_un_voto=u['siglas'])
    # San Mateo de Gállego: en el fichero, PSOE 807 y PP 806; el escrutinio de la Junta dejó un empate a 807 que se sorteó (Europa Press, 2-6-2023)
    caso('san_mateo', '50235')
    for s in sorteo:
        caso('sorteo', s['ine'], **{k: v for k, v in s.items() if k != 'ine'})
    for b in sorted(barrera, key=lambda b: -b['votos'])[:400]:
        caso('barrera', b['ine'])
    # empates en primer puesto con los mismos concejales (la alcaldía, si no hay mayoría absoluta, a sorteo: art. 196)
    alc = []
    for ine, g in L.groupby('ine'):
        g = g.sort_values('votos', ascending=False)
        if len(g) > 1 and g.votos.iloc[0] == g.votos.iloc[1] and g.votos.iloc[0] > 0 and g.conc.iloc[0] == g.conc.iloc[1]:
            alc.append(dict(ine=ine, a=g.siglas.iloc[0], b=g.siglas.iloc[1], votos=int(g.votos.iloc[0]), conc=int(g.conc.iloc[0]), n=int(T.at[ine, 'esc'])))
            caso('empate_alcaldia', ine)
    D['empate_alcaldia'] = alc
    # listas abiertas: empate en el último puesto (art. 184.e: sorteo)
    ab = []
    for ine, g in A.groupby('ine'):
        e, ne = g[g.eleg == 'S'].votos, g[g.eleg == 'N'].votos
        if len(e) and len(ne) and e.min() == ne.max() and e.min() > 0:
            ab.append(dict(ine=ine, votos=int(e.min()), empatados=int((g.votos == e.min()).sum()), elegidos=int(((g.votos == e.min()) & (g.eleg == 'S')).sum())))
            caso('empate_abiertas', ine, votos_empate=int(e.min()))
    D['empate_abiertas'] = ab

    # ---------------------------------------------------------------- mujeres
    g = elegidos.groupby('ine').sexo.agg(n='size', f=lambda s: int((s == 'F').sum()))
    sin_m, solo_m = g[g.f == 0].index, g[g.f == g.n].index
    D['mujeres'] = {'sin': len(sin_m), 'solo': len(solo_m), 'sin_mas_1000': int((T.loc[sin_m].pob > 1000).sum()),
                    'sin_cerradas': int((T.loc[sin_m].ab == 0).sum()), 'solo_cerradas': int((T.loc[solo_m].ab == 0).sum())}
    for ine in sin_m:
        caso('sin_mujeres', ine)
    for ine in solo_m:
        caso('solo_mujeres', ine)

    # ---------------------------------------------------------------- participación (solo listas cerradas) y extranjeros de la UE
    C = T[T.ab == 0].copy()
    C['part'] = 100 * C.vot / C.censo
    for ine in C.sort_values('part').index[:10]:
        caso('part_baja', ine, part=float(C.at[ine, 'part']))
    for ine in C[C.pob > 20000].sort_values('part').index[:10]:
        caso('part_baja_ciudad', ine, part=float(C.at[ine, 'part']))
    for ine in C.sort_values('part', ascending=False).index[:10]:
        caso('part_alta', ine, part=float(C.at[ine, 'part']))
    for ine in C[C.pob > 20000].sort_values('part', ascending=False).index[:5]:
        caso('part_alta_ciudad', ine, part=float(C.at[ine, 'part']))
    T['pct_cere'] = 100 * T.cere / T.censo
    for ine in T[T.pct_cere >= 25].index:
        caso('cere', ine, cere=int(T.at[ine, 'cere']), pct_cere=float(T.at[ine, 'pct_cere']))
    D['cere'] = {'n25': int((T.pct_cere >= 25).sum()), 'n25_prov': {k: int(v) for k, v in T[T.pct_cere >= 25].index.str[:2].value_counts().items()}}
    # más blancos y nulos que votos a la única lista
    una = L.groupby('ine').filter(lambda g: len(g) == 1)
    for r in una.itertuples():
        if T.at[r.ine, 'bl'] + T.at[r.ine, 'nu'] > r.votos:
            caso('blanco_gana', r.ine)
    for ine in C.assign(pn=100 * C.nu / C.vot).sort_values('pn', ascending=False).index[:5]:
        caso('nulos', ine, pct_nulos=float(100 * C.at[ine, 'nu'] / C.at[ine, 'vot']))

    # ---------------------------------------------------------------- partidos que ganan en pocos sitios
    gan = L.sort_values('votos', ascending=False).groupby('ine').head(2)
    prim = {}
    for ine, gg in gan.groupby('ine'):
        if len(gg) == 1 or gg.votos.iloc[0] > gg.votos.iloc[1]:
            prim[ine] = gg.iloc[0]
    G1 = pd.DataFrame(prim).T
    D['mas_votada'] = {k: int(v) for k, v in G1.fam.value_counts().items()}
    D['mas_votada_siglas'] = {k: int(v) for k, v in G1.siglas.value_counts().items()}
    for s in ('VOX', 'CS', 'BNG', 'UPL', 'XAV'):
        for ine in G1[G1.siglas.str.upper() == s].index:
            caso('gana_' + s.lower(), ine)

    # ---------------------------------------------------------------- Vox
    VX = L[L.fam == 'VOX']
    VA = A[A.fam == 'VOX']
    con_lista = sorted(set(VX.ine) | set(VA.ine))
    D['vox'] = {'municipios': len(con_lista), 'municipios_cerradas': VX.ine.nunique(), 'municipios_abiertas': VA.ine.nunique(),
                'pob_cubierta': 100 * T.loc[con_lista].pob.sum() / T.pob.sum(), 'concejales_cerradas': int(VX.conc.sum()),
                'concejales_abiertas': int((VA.eleg == 'S').sum()), 'votos_cerradas': int(VX.votos.sum()),
                'mujeres': float(muj_fam.get('VOX', 0)), 'mujeres_pp': float(muj_fam.get('PP', 0)), 'mujeres_psoe': float(muj_fam.get('PSOE', 0)),
                'mas_votada': int(D['mas_votada'].get('VOX', 0)), 'cero': sorted(cero[cero.fam == 'VOX'].ine), 'uno': sorted(uno.ine)}
    D['vox']['concejales'] = D['vox']['concejales_cerradas'] + D['vox']['concejales_abiertas']
    VX = VX.join(T[['vc', 'bl', 'esc', 'pob']], on='ine')
    VX['pct'] = 100 * VX.votos / (VX.vc + VX.bl)
    abs_c = VX[VX.conc > VX.esc / 2]
    va = VA[VA.eleg == 'S'].groupby('ine').size()
    abs_a = [i for i, k in va.items() if k > T.at[i, 'esc'] / 2]
    D['vox']['absoluta_cerradas'] = sorted(abs_c.ine)
    D['vox']['absoluta_abiertas'] = sorted(abs_a)
    for ine in list(abs_c.ine) + abs_a:
        caso('vox_absoluta', ine)
    for r in VX.sort_values('pct', ascending=False).head(10).itertuples():
        caso('vox_top', r.ine, pct_vox=float(r.pct))
    solo_pp_vox = [i for i, g in L.groupby('ine') if sorted(g.fam) == ['PP', 'VOX']]
    D['vox']['solo_pp_vox'] = solo_pp_vox
    for ine in solo_pp_vox:
        caso('solo_pp_vox', ine)
    # municipales frente a generales de 2023 y el 29N en los municipios con lista de Vox (sin S. C. de Tenerife: Vox no se presentó
    # allí a las generales de 2023)
    vm = VX.groupby('ine').votos.sum()
    cmp_ = pd.DataFrame({'m23': vm, 'g23': R.M23['VOX'], 'g26': R.M26['VOX']}).dropna()
    cmp_ = cmp_[~cmp_.index.str.startswith('38')]
    D['vox']['cmp'] = {'n': len(cmp_), 'm23': int(cmp_.m23.sum()), 'g23': int(cmp_.g23.sum()), 'g26': int(cmp_.g26.sum()),
                       'mas_en_municipales': int((cmp_.m23 > cmp_.g23).sum())}
    mas = cmp_[cmp_.m23 > cmp_.g23].join(T.pob).sort_values('pob', ascending=False)
    D['vox']['mas_en_municipales'] = [[i, int(r.m23), int(r.g23)] for i, r in mas.head(10).iterrows()]
    for i, r in mas.iterrows():
        caso('vox_mas_municipales', i, vox_m23=int(r.m23), vox_g23=int(r.g23))
    tf = VX[VX.ine.str.startswith('38')]
    D['vox']['tenerife'] = {'municipios': int(tf.ine.nunique()), 'votos': int(tf.votos.sum()), 'concejales': int(tf.conc.sum())}
    # 29N donde no hubo lista de Vox en 2023
    F = R.M26
    sinv = [k for k in F.index if k in T.index and k not in set(con_lista)]
    gan26, _, _ = R.ganador(F, R.P26)
    D['vox']['sin_lista'] = {'municipios': len(sinv), 'votos_29n': int(F.loc[sinv, 'VOX'].sum()), 'votos_29n_total': int(F.VOX.sum()),
                             'gana_29n': int((gan26.loc[sinv] == 'VOX').sum()), 'gana_29n_total': int((gan26 == 'VOX').sum())}
    for ine in gan26.loc[sinv][gan26.loc[sinv] == 'VOX'].index:
        caso('vox_29n_sin_lista', ine, vox_29n=int(F.at[ine, 'VOX']), pct_29n=float(100 * F.at[ine, 'VOX'] / F.at[ine, 'validos']))
    for ine in F.loc[sinv].VOX.sort_values(ascending=False).index[:10]:
        caso('vox_29n_sin_lista_votos', ine, vox_29n=int(F.at[ine, 'VOX']), pct_29n=float(100 * F.at[ine, 'VOX'] / F.at[ine, 'validos']))

    D['municipio'] = {k: [T.at[k, 'nombre'], R.PROV_NOMBRE.get(k[:2], ''), int(T.at[k, 'pob'])] for k in
                      {i for c in D['casos'].values() for i in c} | {s['ine'] for s in cociente} | {u['ine'] for u in unvoto}}
    SALIDA.write_text(json.dumps(D, ensure_ascii=False, indent=0, default=float), encoding='utf-8')
    print('escrito', SALIDA, {k: len(v) for k, v in D['casos'].items()})


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/municipales-2027/fuentes/04202305_MUNI.zip')
