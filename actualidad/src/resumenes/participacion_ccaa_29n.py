"""Participación a las 14.00 y a las 18.00 del 29N en cada comunidad autónoma (17 piezas y Ceuta y Melilla, juntas, como en la
serie «El mapa electoral de…»): frente a la misma hora de 2023 y de las generales desde 2004, provincia a provincia, municipio
a municipio y sección a sección, y lo que votaron en 2023 las secciones donde más sube y más baja (Nacho, 28-11-2026).

- Historia por municipio: data/censo/avances_participacion.csv; por sección (2023): data/censo/avances_secciones_2023.csv
  (src/avances_participacion.py, de los ficheros por mesa de Interior vía pollspaindata). Residentes en España, sin CERA.
- 29N: datos/avances_29n.json (avance de España, provincias y municipios) y datos/avances_secc_29n.csv.gz (avance por
  sección, sumado por mesa en el Worker), que guarda participacion_avances_29n.py --capturar.
- Voto de 2023: generales-2026/descargas/municipios.csv y resultados_secciones_largo.csv, sobre todas las candidaturas.
Sin los datos del 29N, cada pieza sale solo con la historia (para preparar el texto).
Uso, desde la raíz: python3 actualidad/src/resumenes/participacion_ccaa_29n.py [slug-de-la-comunidad ...]
"""
import json
import sys

import numpy as np
import pandas as pd

from comun import BASE, RAIZ, esc, figura, n, barras, pieza
from mapa_ccaa import caminos, trazados, mapa_svg

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
s1 = lambda v: '0,0' if round(v, 1) == 0 else f'{v:+.1f}'.replace('.', ',').replace('-', '−')
mm = lambda d: 'más' if d > 0 else 'menos'
NACIONAL = 'participacion-elecciones-generales-2026'
DAT = RAIZ / 'actualidad/src/resumenes/datos'

from participacion_territorios import CCAA, slug_de, titulos  # noqa: E402

# ---------- Datos comunes ----------
AV = pd.read_csv(RAIZ / 'data/censo/avances_participacion.csv', dtype={'mun_code': str})
AV['prov'] = AV.mun_code.str[:2]
ANOS = ['2004_03', '2008_03', '2011_11', '2015_12', '2016_06', '2019_04', '2019_11', '2023_07']
NOMBRE = {y: ({'04': 'abr. ', '11': 'nov. '}[y[5:]] if y[:4] == '2019' else '') + y[:4] for y in ANOS}
SC23 = pd.read_csv(RAIZ / 'data/censo/avances_secciones_2023.csv', dtype={'sec': str}).set_index('sec')
assert abs(SC23.a14.sum() / SC23.censo.sum() * 100 - 40.49) < .01
MUN = pd.read_csv(RAIZ / 'generales-2026/descargas/municipios.csv', dtype={'mun_code': str}).set_index('mun_code')
NOMM = MUN.municipio
NOMP = MUN.assign(prov=MUN.index.str[:2]).groupby('prov').provincia.first().str.split('/').str[0]
_vc = [c for c in MUN.columns if c.startswith('2023_07_v') and c != '2023_07_votantes']
VM = MUN[_vc].copy()
VM.columns = [c[len('2023_07_v'):] for c in _vc]
VS = pd.read_csv(RAIZ / 'generales-2026/descargas/resultados_secciones_largo.csv', dtype={'tract_code': str, 'mun_code': str})
VS = VS[VS.eleccion == '2023_07'].set_index('tract_code')
_NOVOTO = {'censo', 'blancos', 'nulos', 'candidaturas', 'votantes', 'eleccion', 'mun_code'}
PCOLS = [c for c in VS.columns if c not in _NOVOTO]
VS[PCOLS] = VS[PCOLS].fillna(0)
assert (abs(VS[PCOLS].sum(axis=1) - VS.candidaturas) < 1).mean() > .999   # las candidaturas suman el voto a candidaturas
NOMPART = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'SUMAR': 'Sumar', 'ERC': 'ERC', 'JUNTS': 'Junts', 'PNV': 'PNV', 'BILDU': 'EH Bildu',
           'BNG': 'BNG', 'CC': 'CC', 'UPN': 'UPN', 'CUP': 'CUP', 'OTROS': 'Otros', 'TE': 'Teruel Existe', 'NC': 'NC', 'PRC': 'PRC'}
COLP = {'PP': 'var(--pp)', 'PSOE': 'var(--psoe)', 'VOX': 'var(--vox)', 'SUMAR': 'var(--sumar)', 'ERC': 'var(--erc)', 'JUNTS': 'var(--junts)',
        'PNV': 'var(--pnv)', 'BILDU': 'var(--bildu)', 'BNG': 'var(--bng)', 'CC': 'var(--cc)', 'OTROS': 'var(--otros)'}

A26 = json.load(open(DAT / 'avances_29n.json')) if (DAT / 'avances_29n.json').exists() else None
S26 = pd.read_csv(DAT / 'avances_secc_29n.csv.gz', dtype={'sec': str}).set_index('sec') if (DAT / 'avances_secc_29n.csv.gz').exists() else None
if S26 is not None and not (S26.v1 > 0).any():   # el Worker tiene las secciones a cero: Interior no ha dado aún el avance por mesa
    S26 = None
ACC, BAJA = 'var(--acc)', 'var(--baja)'


def apiladas(filas, etiqueta, W=440, ml=150, alto=30):
    """Barras apiladas al 100 %: filas = [(nombre, [(valor, color, nombre_parte)])]."""
    out = [f'<svg viewBox="0 0 {W} {alto * len(filas) + 8}" role="img" aria-label="{esc(etiqueta)}">']
    for i, (nom, partes) in enumerate(filas):
        y = 4 + i * alto
        out.append(f'<text x="{ml - 8}" y="{y + alto / 2 + 4:.1f}" text-anchor="end" class="lab">{esc(nom)}</text>')
        x = ml
        for v, col, np_ in partes:
            w = v / 100 * (W - ml - 10)
            out.append(f'<rect x="{x:.1f}" y="{y + 3}" width="{w:.1f}" height="{alto - 8}" fill="{col}"><title>{esc(nom)}, {esc(np_)}: {p(v)} %</title></rect>')
            if w > 26:
                out.append(f'<text x="{x + w / 2:.1f}" y="{y + alto / 2 + 3.5:.1f}" text-anchor="middle" class="lab" style="fill:#fff">{p(v)}</text>')
            x += w
    out.append('</svg>')
    return ''.join(out)


def quintiles(df, peso):
    """Cinco grupos con el mismo peso (electores), ordenados por df.d de menor a mayor."""
    df = df.sort_values('d')
    cw = df[peso].cumsum() / df[peso].sum()
    return df.assign(q=np.minimum((cw * 5).astype(int), 4))


def una(c):
    nombre, cslug, en, provs, mapa = c
    slug = slug_de(c)
    a = AV[AV.prov.isin(provs)]
    G = a.groupby('eleccion')[['censo', 'a14', 'a18', 'votantes']].sum()
    H = [dict(y=y, nombre=NOMBRE[y], p14=G.a14[y] / G.censo[y] * 100, p18=G.a18[y] / G.censo[y] * 100, pf=G.votantes[y] / G.censo[y] * 100) for y in ANOS]
    R23 = H[-1]
    D = {'H': [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()} for r in H]}
    # Partidos de la comunidad en 2023: los cuatro más votados y «Otros»
    v23 = VM.loc[VM.index.str[:2].isin(provs)].sum()
    TOP = list(v23.drop('OTROS', errors='ignore').sort_values(ascending=False).index[:4])
    nomp = lambda k: 'PSC' if (k == 'PSOE' and cslug == 'cataluna') else NOMPART.get(k, k)
    elp = lambda k: ('el ' if nomp(k) in ('PP', 'PSOE', 'PSC', 'PNV', 'BNG') else '') + nomp(k)   # «el PP», pero «Vox», «Sumar», «ERC»
    # Mapa municipal
    cam, Hm = caminos(provs, W=640, lat=40, umbral=1.2)
    a23 = a[a.eleccion == '2023_07'].set_index('mun_code')
    p23m = a23.a14 / a23.censo * 100
    partes = []
    hay = A26 is not None
    if hay:
        E14 = A26['es'][0]
        pr = {k: v[0] for k, v in A26['pr'].items() if k in provs}
        cen = {k: A26['censo'][k] for k in A26['censo'] if k[:2] in provs}
        av = {k: v[0] for k, v in A26['avmun'].items() if k[:2] in provs and v[0] is not None}
        tot26 = sum(cen.values())
        C14 = sum(av[k] * cen[k] for k in av if k in cen) / sum(cen[k] for k in av if k in cen)   # media ponderada por censo de los municipios
        cober = sum(cen[k] for k in av if k in cen) / tot26 * 100
        assert cober > 95, (nombre, cober)
        DC = C14 - R23['p14']
        D.update(E14=E14, C14=round(C14, 3), DC=round(DC, 3))
        lead = (f'<p data-tipo="dato">A las 14.00 del 29N había votado el {p(C14)} % de los electores residentes {en}, '
                f'según el avance del Ministerio del Interior por municipio. Son {p(abs(DC))} puntos {mm(DC)} que a la misma hora de julio de 2023 ({p(R23["p14"])} %). '
                f'En el conjunto de España, el {p(E14)} %.</p>\n')
        hay18 = A26['es'][1] is not None
        if hay18:
            E18 = A26['es'][1]
            # a las 18.00 Interior va dando los municipios poco a poco: la comunidad, con las provincias (completas) ponderadas por su censo
            cprov = {}
            for k, v in cen.items(): cprov[k[:2]] = cprov.get(k[:2], 0) + v
            pr18 = {k: v[1] for k, v in A26['pr'].items() if k in provs}
            assert set(pr18) == set(provs) and all(v is not None for v in pr18.values()), nombre
            C18 = sum(pr18[k] * cprov[k] for k in provs) / sum(cprov[k] for k in provs)
            DC18 = C18 - R23['p18']
            D.update(E18=E18, C18=round(C18, 3), DC18=round(DC18, 3))
            lead = (f'<p data-tipo="dato">A las 18.00 había votado el {p(C18)} % de los electores residentes {en}, según el segundo avance del Ministerio del Interior: '
                    f'{p(abs(DC18))} puntos {mm(DC18)} que a la misma hora de julio de 2023 ({p(R23["p18"])} %). En el conjunto de España, el {p(E18)} %.</p>\n'
                    + lead.replace('<p data-tipo="dato">A las 14.00 del 29N había votado', '<p data-tipo="dato">En el primer avance, a las 14.00, había votado'))
    else:
        lead = (f'<p data-tipo="dato">A las 14.00 de julio de 2023 había votado el {p(R23["p14"])} % de los electores residentes {en}, y a las 18.00, '
                f'el {p(R23["p18"])} %. Al final del día, con el voto por correo, votó el {p(R23["pf"])} %.</p>\n'
                f'<p data-tipo="contexto">El Ministerio del Interior da el primer avance del 29N hacia las 14.00 y el segundo hacia las 18.00. Esta página se actualiza con cada uno, '
                f'con el dato {"provincia a provincia, " if len(provs) > 1 else ""}municipio a municipio y por secciones. El de tu municipio, en cuanto llega, en {L(NACIONAL, "el buscador de participación")}.</p>\n')
    # Serie
    filas = [(r['nombre'], r['p14'], 'var(--otros)', f'{p(r["p14"])} %') for r in H] + ([('29N (2026)', C14, ACC, f'{p(C14)} %')] if hay else [])
    partes.append(lead + figura(f'La participación a las 14.00 {en}, elección a elección',
                                'Votantes en la mesa a las 14.00 sobre el censo de residentes en España' + (' (en Canarias, a las 13.00)' if cslug == 'canarias' else ''),
                                barras(filas, 55, f'Participación a las 14.00 {en}', W=440, ml=100, fmt=lambda v: p(v) + ' %'),
                                'Fuente: Ministerio del Interior, avances de participación por municipio. Cálculo propio.',
                                tabla=(['Elección', '14.00 (%)', '18.00 (%)', 'Final (%)'], [[r['nombre'], p(r['p14']), p(r['p18']), p(r['pf'])] for r in H])))
    # Provincias
    if len(provs) > 1:
        g23 = a[a.eleccion == '2023_07'].groupby('prov')[['censo', 'a14']].sum()
        P = pd.DataFrame({'p23': g23.a14 / g23.censo * 100, 'nombre': NOMP.reindex(g23.index)})
        if hay:
            P['p26'] = pd.Series(pr)
            P['d'] = P.p26 - P.p23
            P = P.sort_values('d', ascending=False)
            sube = int((P.d > 0).sum())
            D['PROV'] = {r.nombre: {'p26': r.p26, 'p23': round(r.p23, 3), 'd': round(r.d, 3)} for r in P.itertuples()}
            txt18 = ''
            if hay18:
                g23b = a[a.eleccion == '2023_07'].groupby('prov')[['censo', 'a18']].sum()
                P['q26'] = pd.Series({k: v[1] for k, v in A26['pr'].items() if k in provs})
                P['q23'] = g23b.a18 / g23b.censo * 100
                P['dq'] = P.q26 - P.q23
                D['PROV18'] = {r.nombre: {'q26': r.q26, 'q23': round(r.q23, 3), 'dq': round(r.dq, 3)} for r in P.itertuples()}
                _a = P.sort_values('q26', ascending=False)
                txt18 = (f'<p data-tipo="dato">A las 18.00, por provincias, la participación más alta es la de {_a.nombre.iloc[0]} ({p(_a.q26.iloc[0])} %) y la más baja, la de {_a.nombre.iloc[-1]} ({p(_a.q26.iloc[-1])} %). '
                         f'Frente a las 18.00 de 2023, sube en {int((P.dq > 0).sum())} de {len(P)}: ' + '; '.join(f'{r.nombre}, {s1(r.dq)} puntos' for r in P.sort_values('dq', ascending=False).itertuples()) + '.</p>\n')
            txt = txt18 + (f'<p data-tipo="dato">Por provincias, la participación a las 14.00 sube frente a 2023 en {sube} de {len(P)}. '
                   f'{"Donde más sube es" if P.d.iloc[0] > 0 else "Donde menos baja es"} en {P.nombre.iloc[0]} ({s1(P.d.iloc[0])} puntos), y {"donde más baja" if P.d.iloc[-1] < 0 else "donde menos sube"}, en {P.nombre.iloc[-1]} ({s1(P.d.iloc[-1])}).</p>\n')
            graf = figura('La participación a las 14.00, provincia a provincia', 'Diferencia frente a las 14.00 de julio de 2023, en puntos',
                          barras([(r.nombre, abs(r.d), ACC if r.d > 0 else BAJA, s1(r.d)) for r in P.itertuples()], max(4, P.d.abs().max() * 1.15),
                                 'Cambio por provincia', W=440, ml=120),
                          'Fuente: Ministerio del Interior, avances de participación. Cálculo propio.', [('Sube', ACC), ('Baja', BAJA)],
                          (['Provincia', '29N (%)', '2023 (%)', 'Diferencia (puntos)'], [[r.nombre, p(r.p26), p(r.p23), s1(r.d)] for r in P.itertuples()]))
        else:
            P = P.sort_values('p23', ascending=False)
            D['PROV'] = {r.nombre: {'p23': round(r.p23, 3)} for r in P.itertuples()}
            txt = (f'<p data-tipo="dato">Por provincias, a las 14.00 de 2023 votaba más gente en {P.nombre.iloc[0]} ({p(P.p23.iloc[0])} %) '
                   f'y menos en {P.nombre.iloc[-1]} ({p(P.p23.iloc[-1])} %).</p>\n')
            graf = figura('La participación a las 14.00 de 2023, provincia a provincia', 'Votantes en la mesa a las 14.00 sobre el censo de residentes',
                          barras([(r.nombre, r.p23, ACC, f'{p(r.p23)} %') for r in P.itertuples()], 55, 'Participación por provincia', W=440, ml=120),
                          'Fuente: Ministerio del Interior, avances de participación por municipio. Cálculo propio.',
                          tabla=(['Provincia', '14.00 de 2023 (%)'], [[r.nombre, p(r.p23)] for r in P.itertuples()]))
        partes.append('<h2>Provincia a provincia</h2>\n' + txt + graf)
    # Municipios
    if hay:
        M = pd.DataFrame({'p26': pd.Series(av), 'censo': pd.Series(cen)}).join(p23m.rename('p23')).dropna()
        M['d'] = M.p26 - M.p23
        M['nombre'] = NOMM.reindex(M.index)
        G20 = M[M.censo >= 20000].sort_values('d', ascending=False)
        D['MUN20'] = {r.nombre: {'p26': r.p26, 'p23': round(r.p23, 3), 'd': round(r.d, 3)} for r in G20.itertuples()}
        rel = lambda k: ACC if M.d.get(k, 0) > 0 else BAJA
        op = lambda k: (f'{min(1, .25 + abs(M.d[k]) / 8):.2f}' if k in M.index else '0')
        svg = mapa_svg(cam, Hm, lambda k: rel(k) + f'" fill-opacity="{op(k)}', lambda k: (f'{p(M.p26[k])} % a las 14.00 ({s1(M.d[k])} frente a 2023)' if k in M.index else 'sin dato'),
                        f'Cambio de la participación a las 14.00 por municipio {en}', NOMM.reindex(list(cam)).fillna('').to_dict())
        txt = ''
        if len(G20) >= 3:
            txt = (f'<p data-tipo="dato">Entre los {len(G20)} municipios con más de 20.000 electores, donde más sube la participación a las 14.00 es en '
                   f'{G20.nombre.iloc[0]} ({s1(G20.d.iloc[0])} puntos), y {"donde más baja" if G20.d.iloc[-1] < 0 else "donde menos sube"}, en {G20.nombre.iloc[-1]} ({s1(G20.d.iloc[-1])}).</p>\n')
        partes.append('<h2>Municipio a municipio</h2>\n' + txt + trazados(cam) + figura(
            'La participación a las 14.00 frente a 2023, municipio a municipio',
            'Diferencia frente a las 14.00 de julio de 2023. Cuanto más intenso el color, mayor la diferencia. Pasa el ratón o toca un municipio para ver su dato',
            svg, 'Fuente: Ministerio del Interior, avances de participación por municipio. Cálculo propio.', [('Sube', ACC), ('Baja', BAJA)],
            (['Municipio (más de 20.000 electores)', '29N (%)', '2023 (%)', 'Diferencia (puntos)'], [[r.nombre, p(r.p26), p(r.p23), s1(r.d)] for r in G20.itertuples()]) if len(G20) else None))
    # Secciones: qué votaron en 2023 las que más suben y más bajan
    # Sin avance por sección (el Worker las tiene a cero hasta que Interior da el dato por mesa), los mismos grupos con municipios
    if hay:
        if S26 is not None:
            s26 = S26[S26.index.str[:2].isin(provs) & (S26.c1 > 0)]
            S = pd.DataFrame({'p26': s26.v1 / s26.c1 * 100, 'censo': s26.c1}).join(SC23.assign(p23=SC23.a14 / SC23.censo * 100)[['p23']], how='inner')
            PC = PCOLS
            S = S.join(VS[PC], how='inner')
            UNI, UNI1, UNI_T = 'secciones censales', 'secciones', 'barrios'
        else:
            PC = list(VM.columns)
            S = M[M.censo > 0][['p26', 'p23', 'censo']].join(VM.fillna(0), how='inner')
            UNI, UNI1, UNI_T = 'municipios', 'municipios', 'municipios'
        S['d'] = S.p26 - S.p23
        S = quintiles(S, 'censo')
        S = S if len(S) >= 20 else None   # Ceuta y Melilla: dos ciudades no hacen cinco grupos
    if hay and S is not None:
        Q = []
        for q, g in S.groupby('q'):
            v = g[PC].sum()
            t = {'q': int(q), 'n': len(g), 'censo': int(g.censo.sum()), 'd': float(np.average(g.d, weights=g.censo))}
            t.update({k: float(v.get(k, 0) / v.sum() * 100) for k in TOP})
            t['OTROS'] = 100 - sum(t[k] for k in TOP)
            Q.append(t)
    # Con municipios, una ciudad muy grande (Madrid, Zaragoza, Palma...) no deja hacer cinco grupos parecidos: sin bloque
    if hay and S is not None and (len(Q) < 5 or max(x['censo'] for x in Q) > 0.3 * sum(x['censo'] for x in Q)):
        S = None
    if hay and S is not None:
        D['Q'] = [{k: (round(x, 3) if isinstance(x, float) else x) for k, x in t.items()} for t in Q]
        D['NSEC'] = len(S)
        b, t = Q[0], Q[-1]
        _qn = ['Donde más baja' if Q[0]['d'] < -0.05 else 'Donde menos sube', 'Segundo grupo', 'En medio', 'Cuarto grupo', 'Donde más sube']
        _qn = [f'{nm} ({s1(x["d"])})' for nm, x in zip(_qn, Q)]
        k1, k2 = TOP[0], TOP[1]
        partes.append(f'<h2>Qué votaron esos {UNI_T}</h2>\n' +
                      f'<p data-tipo="patron">En la quinta parte de los electores que viven en los {UNI} donde más sube la participación a las 14.00, '
                      f'de media {s1(t["d"])} puntos, {elp(k1)} sacó en 2023 el {p(t[k1])} % del voto a candidaturas, y {elp(k2)}, el {p(t[k2])} %. '
                      f'En la quinta parte donde {"más baja" if b["d"] < -0.05 else "menos sube"} ({s1(b["d"])} puntos de media), {elp(k1)} sacó el {p(b[k1])} %, y {elp(k2)}, el {p(b[k2])} %.</p>\n' +
                      figura(f'Lo que votaron en 2023 los {UNI1} donde sube y donde baja la participación a las 14.00',
                             f'Los {n(len(S))} {UNI} {en}, ordenados por el cambio de su participación a las 14.00 frente a 2023 y repartidos en cinco grupos con '
                             'un número de electores parecido. Entre paréntesis, el cambio medio, en puntos. Las barras, el voto de 2023 sobre todas las candidaturas',
                             apiladas([(nm, [(x[k], COLP.get(k, 'var(--otros)'), nomp(k)) for k in TOP + ['OTROS']]) for nm, x in zip(_qn, Q)], f'Voto de 2023 por grupo de {UNI1}'),
                             ('Fuente: Ministerio del Interior, avances de participación por mesa del 29N y de 2023, sumados por sección, y resultados por sección de 2023. Cálculo propio.' if UNI1 == 'secciones' else 'Fuente: Ministerio del Interior, avances de participación y resultados de 2023 por municipio. Cálculo propio.'),
                             [(nomp(k), COLP.get(k, 'var(--otros)')) for k in TOP + ['OTROS']],
                             (['Grupo', UNI1.capitalize(), 'Electores', 'Cambio (puntos)'] + [f'{nomp(k)} (%)' for k in TOP] + ['Otros (%)'],
                              [[nm, n(x['n']), n(x['censo']), s1(x['d'])] + [p(x[k]) for k in TOP + ['OTROS']] for nm, x in zip(_qn, Q)])))
    partes.append(f'''<h2>Lo que no dice</h2>
<p data-tipo="contexto">El avance es una foto de media jornada: solo cuenta a quienes han votado en la mesa, no el voto por correo{", y en Canarias se da a las 13.00, hora de las islas" if cslug == "canarias" else ""}. Que la participación suba o baje en un sitio no dice quién ha ido a votar ni a quién: la comparación con el voto de 2023 es una relación entre territorios, no una previsión del resultado. En los municipios y las secciones pequeños, unos pocos votantes mueven mucho el porcentaje. Busca tu municipio en {L(NACIONAL, "la participación de las elecciones generales 2026")}; el voto de 2023 municipio a municipio, en {L(mapa, f"el mapa electoral de {nombre}")}.</p>
''')
    cuerpo = ''.join(partes)
    preguntas = [(f'¿Qué participación hubo a las 14.00 {en} en las elecciones generales de 2023?',
                  f'El {p(R23["p14"])} % de los electores residentes, y a las 18.00, el {p(R23["p18"])} %, según los avances del Ministerio del Interior. Al final votó el {p(R23["pf"])} %, con el voto por correo.')]
    if hay:
        preguntas.insert(0, (f'¿Cuál es la participación a las 14.00 {en} en las elecciones generales del 29N?',
                             f'El {p(C14)} % de los electores residentes, según el avance de Interior por municipio: {p(abs(DC))} puntos {mm(DC)} que a la misma hora de 2023.'))
        if hay18:
            preguntas.insert(1, (f'¿Cuál es la participación a las 18.00 {en} en las elecciones generales del 29N?',
                                 f'El {p(C18)} % de los electores residentes, según el segundo avance de Interior: {p(abs(DC18))} puntos {mm(DC18)} que a la misma hora de 2023.'))
    enlaces = f'{L(NACIONAL, "Participación en España y en tu municipio")} · {L(mapa, f"El mapa electoral de {nombre}")}'
    foot = ('Datos: Ministerio del Interior, avances de participación por mesa y municipio de las generales de 2004 a 2023 y del 29N, y resultados por sección y municipio de 2023. '
            'Cálculo: participacion_ccaa_29n.py, en actualidad/src/resumenes.')
    datos_js = ('<style>\n:root{--baja:#1b8fa8}\n@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--baja:#2a9ab4}}\n:root[data-theme="dark"]{--baja:#2a9ab4}\n</style>\n'
                '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';</script>\n')
    TIT, DEK = titulos(c)
    pieza(slug, f'Participación {en}', TIT, DEK, '29 de noviembre de 2026', cuerpo, preguntas, enlaces, foot, scripts=datos_js)
    return slug, TIT


if __name__ == '__main__':
    pedidas = sys.argv[1:]
    for c in CCAA:
        if not pedidas or c[1] in pedidas or slug_de(c) in pedidas:
            print(*una(c))
