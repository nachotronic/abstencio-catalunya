"""Las 30 ciudades más grandes ante el 23-M: una pieza por ciudad con su historia electoral (municipales desde 1979, generales
desde 1977 y el 29N), sus alcaldes, sus datos socioeconómicos y mapas interactivos por sección censal.

Nacho, 11-12-2026: «Haz 30 piezas mas. De los municipios mas grandes con historia electoral, alcaldes dataos socioeconomicos y
mapas interactivos». Primero, tres de muestra (Valladolid, Vitoria-Gasteiz y Badalona) para su revisión; después, por tandas.

Datos: /mnt/project-files/ciudades-23m/datos/<cod>.json (ciudades_23m_datos.py) y el 29N por municipio de resultados_29n.py.
Textos de cada ciudad (alcaldes, contexto, titular): ciudades_23m_textos.py.
Salida: actualidad/src/<slug>.html, actualidad/datos-ciudades-23m/<ciudad>/ (geometría y mapas por sección, que pinta
actualidad/datos-secciones-29n/mapa-secciones.js) y actualidad/src/resumenes/datos/ciudades_23m/<slug>.json (cifras, para la
verificación).
Uso, desde la raíz: python3 actualidad/src/resumenes/ciudades_23m.py [cod ...]
"""
import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd

import os
import ciudades_23m_textos as T
import resultados_29n as R
from ciudades_23m_datos import CIUDADES, familia


_SB = {}


def _sumar_b():
    """Votos de la segunda lista de la familia SUMAR cuando fueron dos (IU-UP en 2015, Compromís en 2019...), por municipio y elección."""
    if not _SB:
        ls = pd.read_csv(pathlib.Path(__file__).resolve().parents[3] / 'generales-2026/descargas/listas_separadas.csv', dtype={'tract_code': str})
        for (m, e), v in ls.groupby([ls.tract_code.str[:5], 'eleccion']).sumar_b.sum().items():
            _SB[(m, e)] = int(v)
    return _SB
from comun import BASE, RAIZ, SRC, esc, figura, n, pieza

DATOS = pathlib.Path('/mnt/project-files/ciudades-23m/datos')
WEB = RAIZ / 'actualidad/datos-ciudades-23m'
CIF_DIR = SRC / 'resumenes/datos/ciudades_23m'
FECHA = '11 de diciembre de 2026'
META = json.loads((RAIZ / 'generales-2026/data/meta.json').read_text(encoding='utf-8'))
COLF = {f['cod']: f['color'] for f in META['familias']}
COLF.update(EA='#4f9d2d', IZQ='#a2275f', IU='#b3001b', UPN='#0f4c8a', LOCAL='#8c6d4f', EMPATE='#8a8486', CUP='#e8c400')
NOMF = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'CS': 'Ciudadanos', 'UPYD': 'UPyD', 'UCD': 'UCD', 'CDS': 'CDS', 'PNV': 'PNV',
        'BILDU': 'EH Bildu', 'ERC': 'ERC', 'JUNTS': 'Junts', 'CUP': 'CUP', 'BNG': 'BNG', 'CC': 'Coalición Canaria', 'UPN': 'UPN',
        'IU': 'IU', 'EA': 'Eusko Alkartasuna', 'IZQ': 'Podemos y confluencias', 'LOCAL': 'Listas locales', 'SUMAR': 'Sumar', 'OTROS': 'Otros', 'EMPATE': 'Empate'}
# para las secciones sin color de partido propio (listas locales): una paleta que no se confunde con los partidos
LOCALES = ['#8c6d4f', '#0d7f8a', '#b0124a', '#6d6d9e', '#2e6d4f', '#c27c0e']
ANIOS_MUN = ['1979', '1983', '1987', '1991', '1995', '1999', '2003', '2007', '2011', '2015', '2019', '2023']
GEN_PAR = {'1979': '1979_03', '1983': '1982_10', '1987': '1986_06', '1991': '1989_10', '1995': '1993_06', '1999': '2000_03', '2003': '2004_03',
           '2007': '2008_03', '2011': '2011_11', '2015': '2015_12', '2019': '2019_04', '2023': '2023_07'}
GEN_ET = {'1977_06': '1977', '1979_03': '1979', '1982_10': '1982', '1986_06': '1986', '1989_10': '1989', '1993_06': '1993', '1996_03': '1996',
          '2000_03': '2000', '2004_03': '2004', '2008_03': '2008', '2011_11': '2011', '2015_12': '2015', '2016_06': '2016',
          '2019_04': 'abr. 2019', '2019_11': 'nov. 2019', '2023_07': '2023', '2026_11': '29N'}
GEN_NOM = dict(NOMF, SUMAR='IU / Podemos / Sumar', JUNTS='CiU / Junts', BILDU='HB / EH Bildu')
p1 = lambda v: n(v, 1)
sg = lambda v, d=1: ('+' if v > 0 else '−' if v < 0 else '') + n(abs(v), d)


def concejales(p):
    """LOREG, art. 179.1 (igual que municipales_23m_datos.py)."""
    for tope, c in ((100, 3), (250, 5), (1000, 7), (2000, 9), (5000, 11), (10000, 13), (20000, 17), (50000, 21), (100000, 25)):
        if p <= tope:
            return c
    k = 25 + int(np.ceil((p - 100000) / 100000))
    return k + 1 if k % 2 == 0 else k


def dhondt(listas, blancos, n_esc):
    """Ley D'Hondt entre las listas con al menos el 5 % de los votos válidos (LOREG, arts. 163 y 180). Empate de cocientes: la de
    más votos. Devuelve {siglas: concejales} y si el último concejal se decidió por menos de un voto de cociente."""
    validos = sum(l[2] for l in listas) + blancos
    ok = [l for l in listas if l[2] >= 0.05 * validos]
    q = sorted(((l[2] / d, l[2], l[0]) for l in ok for d in range(1, n_esc + 1)), reverse=True)
    esc_ = {}
    for _, _, s in q[:n_esc]:
        esc_[s] = esc_.get(s, 0) + 1
    return esc_


def svg_lineas(series, anios, etiqueta, ymax=None, W=640, H=260, ml=44, mb=26, fmt=lambda v: n(v), sufijo=''):
    """Líneas: series = [(nombre, color, [valor o None por año])]; anios = etiquetas del eje x."""
    ymax = ymax or max(v for _, _, vs in series for v in vs if v is not None) * 1.1
    x = lambda i: ml + i * (W - ml - 16) / max(1, len(anios) - 1)
    y = lambda v: 10 + (H - mb - 10) * (1 - v / ymax)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(etiqueta)}">']
    paso = [t for t in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500) if ymax / t <= 6]
    paso = paso[0] if paso else ymax / 5
    for k in range(0, int(ymax / paso) + 1):
        v = k * paso
        out.append(f'<line x1="{ml}" x2="{W - 10}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="var(--grid)"/>'
                   f'<text x="{ml - 6}" y="{y(v) + 4:.1f}" text-anchor="end">{fmt(v)}{sufijo}</text>')
    salto = max(1, math.ceil(len(anios) / 9))
    for i, a in enumerate(anios):
        if i % salto == 0 or i == len(anios) - 1:
            out.append(f'<text x="{x(i):.1f}" y="{H - 6}" text-anchor="middle">{esc(a)}</text>')
    for nom, col, vs in series:
        tramos, cur = [], []
        for i, v in enumerate(vs):
            if v is None:
                if cur:
                    tramos.append(cur)
                cur = []
            else:
                cur.append((x(i), y(v)))
        if cur:
            tramos.append(cur)
        for t in tramos:
            out.append(f'<polyline fill="none" stroke="{col}" stroke-width="2.4" stroke-linejoin="round" points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in t)}"/>')
        for i, v in enumerate(vs):
            if v is not None:
                out.append(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="3.2" fill="{col}"><title>{esc(nom)}, {esc(anios[i])}: {fmt(v)}{sufijo}</title></circle>')
    out.append('</svg>')
    return ''.join(out)


def svg_barras_v(filas, etiqueta, W=640, H=240, mb=40, fmt=lambda v: n(v)):
    """Barras verticales: filas = [(etiqueta, valor, color, texto)]."""
    mx = max(v for _, v, _, _ in filas) * 1.12
    bw = (W - 20) / len(filas)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(etiqueta)}">']
    for i, (et, v, col, txt) in enumerate(filas):
        h = (H - mb - 16) * v / mx
        x0 = 10 + i * bw
        out.append(f'<rect x="{x0 + bw * .15:.1f}" y="{H - mb - h:.1f}" width="{bw * .7:.1f}" height="{h:.1f}" fill="{col}" rx="2"><title>{esc(et)}: {esc(txt)}</title></rect>'
                   f'<text x="{x0 + bw / 2:.1f}" y="{H - mb - h - 5:.1f}" text-anchor="middle" class="lab">{esc(txt)}</text>'
                   f'<text x="{x0 + bw / 2:.1f}" y="{H - mb + 16:.1f}" text-anchor="middle">{esc(et)}</text>')
    out.append('</svg>')
    return ''.join(out)


def cuadrados_esc(grupos, etiqueta, mayoria):
    """Un cuadrado por concejal en una fila continua, con la mayoría absoluta marcada."""
    tot = sum(k for _, k, _ in grupos)
    lado, gap = 18, 3
    por_fila = min(tot, 30)
    filas_n = math.ceil(tot / por_fila)
    W = por_fila * (lado + gap)
    H = filas_n * (lado + gap) + 22
    out = [f'<svg viewBox="0 0 {W} {H}" style="max-width:{W}px" role="img" aria-label="{esc(etiqueta)}">']
    i = 0
    for nom, k, col in grupos:
        for _ in range(k):
            cx, cy = (i % por_fila) * (lado + gap), (i // por_fila) * (lado + gap)
            out.append(f'<rect x="{cx}" y="{cy}" width="{lado}" height="{lado}" rx="3" fill="{col}"><title>{esc(nom)}: {k}</title></rect>')
            i += 1
    out.append(f'<text x="0" y="{H - 4}">Mayoría absoluta: {mayoria} de {tot}</text></svg>')
    return ''.join(out)


# ------------------------------------------------------------------ geometría de las secciones de una ciudad
def dp(a, tol):
    if len(a) < 4:
        return a
    keep = np.zeros(len(a), bool)
    keep[0] = keep[-1] = True
    st = [(0, len(a) - 1)]
    while st:
        i, j = st.pop()
        if j <= i + 1:
            continue
        p, q = a[i], a[j]
        d = q - p
        nn = np.hypot(*d)
        v = a[i + 1:j] - p
        dist = np.abs(d[0] * v[:, 1] - d[1] * v[:, 0]) / nn if nn else np.hypot(v[:, 0], v[:, 1])
        k = int(np.argmax(dist))
        if dist[k] > tol:
            keep[i + 1 + k] = True
            st += [(i, i + 1 + k), (i + 1 + k, j)]
    return a[keep]


def geo_ciudad(cod, tol=0.00006):
    """Secciones de 2023 de la ciudad (generales-2026/data/sec/<pp>.json, las del mapa), simplificadas a ~6 m."""
    j = json.loads((RAIZ / f'generales-2026/data/sec/{cod[:2]}.json').read_text())
    S = 100000
    cods, polys = [], []
    for c, partes in zip(j['cod'], j['poly']):
        if c[:5] != cod:
            continue
        out = []
        for f in partes:
            a = np.cumsum(np.array(f, dtype=float).reshape(-1, 2), axis=0) / j['S']
            b = dp(a, tol)
            if len(b) < 4:
                b = a
            if len(b) < 3:
                continue
            q = np.round(b * S).astype(int)
            out.append(np.vstack([q[:1], np.diff(q, axis=0)]).ravel().tolist())
        cods.append(c)
        polys.append(out)
    return {'S': S, 'cod': cods, 'p': polys}


B = json.loads((RAIZ / 'generales-2026/data/barrios.json').read_text(encoding='utf-8'))
BARRIO = {k: B['r'][v][0] for k, v in B['s'].items()}
BARRIO['2807918045'] = 'Cañada Real, Villa de Vallecas'   # barrios.json (OSM) la llama «Casco Histórico de Vallecas» (#815)


def nombre_sec(t):
    b = BARRIO.get(t)
    return f'{b} · secc. {t[5:7]}-{t[7:]}' if b else f'Sección {t[5:7]}-{t[7:]}'


# ------------------------------------------------------------------ una ciudad
def ciudad(cod):
    D = json.loads((DATOS / f'{cod}.json').read_text(encoding='utf-8'))
    nombre, slug_c = D['nombre'], D['slug']
    EXPLORA = os.environ.get('EXPLORA')   # EXPLORA=1: sin textos, imprime las cifras para escribirlos
    TX = T.TEXTOS[cod] if not EXPLORA else T.TEXTOS.get(cod, dict(slug=f'{slug_c}-municipales-23m', alcaldes=[], fuente_alcaldes='', lugar=nombre,
                                                                    antetitulo='', fuentes=[]))
    SLUG = TX['slug']
    C = {}                         # cifras de la pieza (las guarda para la verificación)
    alias = TX.get('alias', {})    # siglas de una misma lista en distintos años -> clave
    nombres = TX.get('nombres', {})

    def clave(s, nm=''):
        f = familia(s, nm)
        if f in ('LOCAL', 'IZQ', 'IU'):
            return alias.get(s, s)
        return f

    def color_clave(k, fam):
        if k in TX.get('colores', {}):
            return TX['colores'][k]
        return COLF.get(fam, COLF['LOCAL'])

    def nombre_lista(s, nm='', anio=None):
        k = clave(s, nm)
        if k == 'JUNTS' and anio and anio < '2019' and not nombres.get(s):   # antes de 2019, la lista era CiU
            return 'CiU'
        return nombres.get(k) or nombres.get(s) or (NOMF[k] if k in NOMF else s)

    PAD = {int(k): v for k, v in D['padron'].items()}
    C['pob26'], C['pob22'], C['pob96'] = PAD[2026], PAD[2022], PAD[1996]
    C['crec96'] = 100 * (PAD[2026] / PAD[1996] - 1)
    C['crec22'] = PAD[2026] - PAD[2022]
    orden = sorted(CIUDADES, key=lambda c: -json.loads((DATOS / f'{c[0]}.json').read_text())['padron']['2026'])
    C['puesto'] = [c[0] for c in orden].index(cod) + 1

    # ---------------- municipales, elección a elección
    MUN = D['municipales']
    HIST = []
    for y in ANIOS_MUN:
        if y not in MUN:
            continue
        m = MUN[y]
        val = sum(l[2] for l in m['listas']) + m['blancos']
        n_esc = concejales(PAD[int(y) - 1]) if int(y) - 1 in PAD else None
        esc_ = dhondt(m['listas'], m['blancos'], n_esc) if n_esc else {}
        ls = [dict(siglas=l[0], nombre=l[1], votos=l[2], fam=l[3], pct=100 * l[2] / val, esc=esc_.get(l[0]), clave=clave(l[0], l[1])) for l in m['listas']]
        empate = len(ls) > 1 and ls[0]['votos'] == ls[1]['votos']
        HIST.append(dict(anio=y, censo=m['censo'], votantes=m['votantes'], part=100 * m['votantes'] / m['censo'], validos=val, listas=ls,
                         n_esc=n_esc, empate=empate))
    # censo que no cuadra con las elecciones de al lado (Alicante 1983: 674.697, el triple): sin participación ese año
    DUDOSOS = []   # censos que no cuadran con la mediana de su ventana de cinco elecciones: se quita el más raro y se vuelve a mirar
    import math
    while True:
        ok = [i for i, h in enumerate(HIST) if h['part'] is not None]
        peor = None
        for pos, i in enumerate(ok):
            vec = sorted(HIST[ok[q]]['censo'] for q in range(pos - 2, pos + 3) if 0 <= q < len(ok))   # mediana de la ventana de cinco, él incluido
            if len(vec) >= 3:
                med = vec[len(vec) // 2] if len(vec) % 2 else (vec[len(vec) // 2 - 1] + vec[len(vec) // 2]) / 2
                r = abs(math.log(HIST[i]['censo'] / med))
                if r > math.log(1.6) and not 35 <= HIST[i]['part'] <= 95 and (peor is None or r > peor[0]):   # censo raro y participación imposible (Móstoles crece de verdad)
                    peor = (r, i)
        if peor is None:
            break
        HIST[peor[1]]['part'] = None
        DUDOSOS.append((HIST[peor[1]]['anio'], HIST[peor[1]]['censo']))
    DUDOSOS.sort()
    H23 = HIST[-1]
    assert H23['anio'] == '2023'
    for k, v in TX.get('concejales_2023', {}).items():   # comprobación contra el resultado oficial (fuente en ciudades_23m_textos.py)
        assert H23['listas'][[l['siglas'] for l in H23['listas']].index(k)]['esc'] == v, (k, v)
    g1, g2 = H23['listas'][0], H23['listas'][1]
    C.update(m23_part=H23['part'], m23_censo=H23['censo'], m23_votantes=H23['votantes'], m23_esc=H23['n_esc'], m23_may=H23['n_esc'] // 2 + 1,
             m23_g1_pct=g1['pct'], m23_g1_votos=g1['votos'], m23_g1_esc=g1['esc'], m23_g2_pct=g2['pct'], m23_g2_votos=g2['votos'], m23_g2_esc=g2['esc'],
             m23_dif_votos=g1['votos'] - g2['votos'], m23_n_listas=len(H23['listas']))
    for l in H23['listas']:
        C[f"m23_{l['siglas']}_pct"], C[f"m23_{l['siglas']}_votos"], C[f"m23_{l['siglas']}_esc"] = l['pct'], l['votos'], l['esc'] or 0
    if len(H23['listas']) >= 4:   # Hellín 2023: solo tres listas
        C['dif_1_4'] = H23['listas'][0]['pct'] - H23['listas'][3]['pct']
    if cod in RANK30:   # solo las 30 más pobladas: los textos que dicen «de las 30 ciudades» comparan con estas
        C['rank_dif_1_4'] = sorted(RANK30, key=lambda c: RANK30[c][0]).index(cod) + 1        # 1: la más igualada de las 30
        C['rank_g1_pct'] = sorted(RANK30, key=lambda c: -RANK30[c][1]).index(cod) + 1        # 1: la lista ganadora con más % de las 30
    C['n_esc27'] = concejales(PAD[2026])
    C['may27'] = C['n_esc27'] // 2 + 1
    ganadores = [(h['anio'], h['listas'][0]) for h in HIST]
    C['gana_mun'] = {a: l['clave'] for a, l in ganadores}
    C['mun_cuenta'] = {k: sum(1 for v in C['gana_mun'].values() if v == k) for k in set(C['gana_mun'].values())}

    # ---------------- generales
    GEN = D['generales']
    g26 = R.M26.loc[cod]
    fam26 = [k for k in R.P26 if g26[k] > 0]
    v26 = {k: int(g26[k]) for k in fam26}
    pct26 = {k: 100 * v26[k] / g26.validos for k in fam26}
    top26 = sorted(pct26, key=lambda k: -pct26[k])
    C.update(g26_part=100 * g26.votantes / g26.censo, g26_g1=top26[0], g26_g1_pct=pct26[top26[0]], g26_g2=top26[1], g26_g2_pct=pct26[top26[1]],
             g26_g1_votos=v26[top26[0]], g26_g2_votos=v26[top26[1]])
    for k in top26[:6]:
        C[f'g26_{k}_pct'], C[f'g26_{k}_votos'] = pct26[k], v26[k]
    m23_ = R.M23.loc[cod]
    C['g23_part'] = 100 * m23_.votantes / m23_.censo
    GH = []
    C['gen_faltan'] = [GEN_ET[e] for e in sorted(GEN) if not GEN[e]['votos']]   # Adeje: Interior no trae 1986-1993
    for e in sorted(GEN):
        g = GEN[e]
        if not g['votos']:
            continue
        gana = max(g['votos'], key=lambda k: g['votos'][k] if k != 'OTROS' else -1)
        if g.get('gana') not in (None, 'EMPATE', 'nan', ''):
            gana = g['gana']   # lista más votada (la familia SUMAR suma listas que fueron por separado: Podemos e IU en 2015, Compromís y UP en 2019)
        pg = g['pct'].get(gana, 0)
        if gana == 'SUMAR' and _sumar_b().get((cod, e), 0):   # el % de la lista ganadora, no el de la familia
            b = _sumar_b()[(cod, e)]
            pg = pg * max(b, g['votos']['SUMAR'] - b) / g['votos']['SUMAR']
        GH.append((e, g['pct'].get('PP', 0), g['pct'].get('PSOE', 0), gana, pg, 100 * g['votantes'] / g['censo']))
    fam_g = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'VOX', 'FA': 'SUMAR', 'SUMAR': 'SUMAR', 'PNV': 'PNV', 'BILDU': 'BILDU', 'ERC': 'ERC', 'JUNTS': 'JUNTS'}
    GH.append(('2026_11', pct26.get('PP', 0), pct26.get('PSOE', 0), fam_g.get(top26[0], top26[0]), pct26[top26[0]], C['g26_part']))
    C['gen_gana'] = {GEN_ET[x[0]]: x[3] for x in GH}
    C['gen_n_pp'] = sum(1 for x in GH if x[3] == 'PP')
    C['gen_n_psoe'] = sum(1 for x in GH if x[3] == 'PSOE')
    C['gen_n'] = len(GH)
    C['gen_cuenta'] = {k: sum(1 for x in GH if x[3] == k) for k in {x[3] for x in GH}}

    # ---------------- participación: municipales frente a generales del mismo ciclo
    PART = []
    for h in HIST:
        e = GEN_PAR[h['anio']]
        if e in GEN and h['part'] is not None:
            pg = 100 * GEN[e]['votantes'] / GEN[e]['censo']
            PART.append((h['anio'], h['part'], GEN_ET[e], pg))
    C['part_m_menos'] = sum(1 for _, pm, _, pg in PART if pm < pg)
    C['part_n'] = len(PART)
    C['dif_part_23'] = PART[-1][3] - PART[-1][1]
    C['dif_part_23_26'] = C['g26_part'] - H23['part']

    # ---------------- secciones: municipales de 2023 (con el cambio desde 2019) y 29N (con el cambio desde 2023)
    geo = geo_ciudad(cod)
    COD = geo['cod']
    S23, S19 = D['secciones_M2023'], D['secciones_M2019']

    NMS = {l[0]: l[1] for y in ('2019', '2023') if y in MUN for l in MUN[y]['listas']}   # siglas -> nombre, para la familia de cada lista por sección

    def claves_sec(votos):
        out = {}
        for s, v in votos.items():
            k = clave(s, NMS.get(s, ''))
            out[k] = out.get(k, 0) + v
        return out

    fams_ciudad = []    # claves que aparecen en la ciudad, por votos en 2023
    tot = {}
    for t, (ce, vo, bl, vv) in S23.items():
        for k, v in claves_sec(vv).items():
            tot[k] = tot.get(k, 0) + v
    fams_ciudad = sorted(tot, key=lambda k: -tot[k])
    famde = {l['clave']: l['fam'] for l in H23['listas']}
    colores = {}
    loc = iter(LOCALES)
    for k in fams_ciudad:
        f = famde.get(k, familia(k))
        colores[k] = TX.get('colores', {}).get(k) or (COLF[f] if f not in ('LOCAL',) else next(loc, COLF['LOCAL']))
    cortos = TX.get('cortos', {})   # nombres cortos para la ficha del mapa (la tabla no cabe en el móvil con nombres largos)
    nombres_k = {k: (cortos.get(k) or nombres.get(k) or NOMF.get(k) or k) for k in fams_ciudad}
    for k, v in nombres_k.items():
        if len(v) > 14:   # sin nombre corto: se recorta (las listas pequeñas; las grandes llevan «cortos» en los textos)
            print('   nombre largo en la ficha del mapa:', v)
            v = v.title() if v.isupper() else v
            nombres_k[k] = v[:13].rstrip() + '…'

    pop23, ganan23, n_cmp = [], [], 0
    for t in COD:
        if t not in S23:
            pop23.append(None)
            ganan23.append(None)
            continue
        ce, vo, bl, vv = S23[t]
        kv = claves_sec(vv)
        val = sum(kv.values()) + bl
        prev = S19.get(t)
        comparable = prev and prev[0] and 1 / 1.15 <= prev[0] / ce <= 1.15
        kv0, val0 = (claves_sec(prev[3]), sum(prev[3].values()) + prev[2]) if comparable else ({}, 0)
        fila = [nombre_sec(t), ce, vo, val, 0 if comparable else 1]
        orden_k = sorted(kv, key=lambda k: -kv[k])
        for k in orden_k[:6]:
            dif = dvo = None
            if comparable and kv0.get(k):
                dif = round((kv[k] / val - kv0[k] / val0) * 1000)
                dvo = kv[k] - kv0[k]
            fila += [fams_ciudad.index(k), kv[k], dif, dvo]
        pop23.append(fila)
        n_cmp += bool(comparable)
        top = orden_k[0]
        ganan23.append('EMPATE' if len(orden_k) > 1 and kv[orden_k[0]] == kv[orden_k[1]] else top)
    # recuentos por sección con TODAS las secciones de Interior, no con los polígonos del mapa (en Badalona faltan 2 de 149)
    def gana23(vv):
        kv = claves_sec(vv)
        o = sorted(kv, key=lambda k: -kv[k])
        return 'EMPATE' if len(o) > 1 and kv[o[0]] == kv[o[1]] else o[0]
    C['secciones'] = len(S23)
    C['secciones_mapa'] = len(COD)
    C['sec_sin_m23'] = sum(1 for x in ganan23 if x is None)
    cuenta23 = pd.Series([gana23(S23[t][3]) for t in S23]).value_counts().to_dict()
    C['sec_gana_m23'] = cuenta23

    def barrios(ganadores):
        """Barrios (nombre de la sección) con 3 secciones o más donde una lista ganó en el 75 % o más: {lista: [[barrio, ganadas, total]]}."""
        bar = {}
        for t, g in ganadores.items():
            b = nombre_sec(t).split(' · ')[0]
            if not b.startswith('Sección'):
                bar.setdefault(b, []).append(g)
        out = {}
        for b, gs in bar.items():
            top = max(set(gs), key=gs.count)
            if len(gs) >= 3 and top != 'EMPATE' and gs.count(top) >= 0.75 * len(gs):
                out.setdefault(top, []).append([b, gs.count(top), len(gs)])
        return {k: sorted(v, key=lambda r: (-r[2], -r[1])) for k, v in out.items()}
    C['barrios_m23'] = barrios({t: gana23(S23[t][3]) for t in S23})
    C['empates_m23'] = cuenta23.get('EMPATE', 0)

    # 29N por sección (votos del Worker por mesa, como los reportajes del 30-11)
    S26, S2023g = D['secciones_G2026'], D['secciones_G2023']
    FAM26 = [f for f in ['PP', 'PSOE', 'VOX', 'SUMAR', 'PODEMOS', 'SALF', 'ERC', 'JUNTS', 'CUP', 'PNV', 'BILDU', 'BNG', 'CC', 'AA']
             if any(r.get(f) for r in S26.values())]
    NOM26 = {'SUMAR': 'Frente Amplio', 'PODEMOS': 'Podemos', 'SALF': 'SALF', 'BILDU': 'EH Bildu', 'JUNTS': 'Junts', 'VOX': 'Vox', 'CC': 'Coalición Canaria', 'AA': 'Adelante Andalucía'}
    COL26 = {f: COLF.get(f, '#999') for f in FAM26}
    COL26['SUMAR'] = '#a2275f'
    sin_lista23 = {f for f in FAM26 if sum(r.get(f, 0) for r in S2023g.values()) == 0}   # p. ej., Vox sin lista en Tenerife en 2023
    RARAS = set(D['raras_29n'])
    pop26, ganan26 = [], []
    for t in COD:
        r = S26.get(t)
        if not r or not r.get('censo'):
            pop26.append(None)
            ganan26.append(None)
            continue
        val = r.get('candidaturas', 0) + r.get('blancos', 0)
        r0 = S2023g.get(t)
        nc = 2 if t in RARAS else 0 if (r0 and r0.get('censo') and 1 / 1.15 <= r0['censo'] / r['censo'] <= 1.15) else 1
        val0 = (r0.get('candidaturas', 0) + r0.get('blancos', 0)) if r0 else 0
        fila = [nombre_sec(t), r['censo'], r['votantes'], val, nc]
        partes = sorted(((r.get(f, 0), f) for f in FAM26 if r.get(f)), reverse=True)
        for x, f in partes[:6]:
            dif = dvo = None
            if not nc and val0 and f not in ('SALF', 'PODEMOS', 'SUMAR') and f not in sin_lista23 and not (cod[:2] == '31' and f == 'PP'):
                dif = round((x / val - r0.get(f, 0) / val0) * 1000)
                dvo = x - r0.get(f, 0)
            fila += [FAM26.index(f), x, dif, dvo]
        pop26.append(fila)
        cand = [(r.get(f, 0), f) for f in FAM26]
        cand.sort(reverse=True)
        ganan26.append('EMPATE' if cand[0][0] == cand[1][0] else cand[0][1])
    def gana26(r):
        cand = sorted(((r.get(f, 0), f) for f in FAM26), reverse=True)
        return 'EMPATE' if cand[0][0] == cand[1][0] else cand[0][1]
    S26v = {t: r for t, r in S26.items() if r and r.get('censo')}
    C['secciones_g26'] = len(S26v)
    cuenta26 = pd.Series([gana26(r) for r in S26v.values()]).value_counts().to_dict()
    C['sec_gana_g26'] = cuenta26
    C['barrios_g26'] = barrios({t: gana26(r) for t, r in S26v.items()})
    C['sec_sin_g26'] = sum(1 for x in ganan26 if x is None)

    # renta por sección (Atlas de Distribución de Renta de los Hogares) y participación en las municipales
    COV = D['covariables']
    ren = pd.Series({t: (COV.get(t) or {}).get('renta_uc') for t in COD}, dtype=float)
    C['renta_anyo'] = int(pd.Series([(COV.get(t) or {}).get('renta_anyo') for t in COD]).dropna().mode()[0])
    QP = []
    if ren.notna().sum() >= 5:
        q = pd.qcut(ren.rank(method='first'), 5, labels=False)
        for k in range(5):
            ts = [t for t in COD if q.get(t) == k and t in S23]
            ce = sum(S23[t][0] for t in ts)
            vo = sum(S23[t][1] for t in ts)
            QP.append((k, len(ts), 100 * vo / ce, ren[[t for t in ts]].min(), ren[[t for t in ts]].max()))
        C['part_q1'], C['part_q5'] = QP[0][2], QP[4][2]
        C['renta_q1_max'], C['renta_q5_min'] = QP[0][4], QP[4][3]
        C['renta_min'], C['renta_max'] = ren.min(), ren.max()
        t_min, t_max = ren.idxmin(), ren.idxmax()
        C['renta_min_sec'], C['renta_max_sec'] = nombre_sec(t_min), nombre_sec(t_max)
    else:   # el INE no publica la renta de sus secciones (Agüimes, Catarroja)
        C['sin_renta'] = True
    # participación por sección, de la más alta a la más baja (municipales de 2023)
    part_sec = pd.Series({t: 100 * S23[t][1] / S23[t][0] for t in COD if t in S23 and S23[t][0] >= 300})
    C['part_sec_min'], C['part_sec_max'] = part_sec.min(), part_sec.max()
    C['part_sec_min_nom'], C['part_sec_max_nom'] = nombre_sec(part_sec.idxmin()), nombre_sec(part_sec.idxmax())
    # perfil de la ciudad frente a España (medias ponderadas por población de las secciones)
    pobs = pd.Series({t: (COV.get(t) or {}).get('poblacion') or 0 for t in COV})

    def media(var):
        v = pd.Series({t: (COV.get(t) or {}).get(var) for t in COV}, dtype=float)
        ok = v.notna() & (pobs > 0)
        return float((v[ok] * pobs[ok]).sum() / pobs[ok].sum())

    for var in ('renta_uc', 'edad_media', 'nacidos_fuera', 'est_superior', 'mayores65'):
        C[f'ciudad_{var}'] = media(var)
        C[f'espana_{var}'] = ESPANA[var]

    # ---------------- ficheros de los mapas
    out = WEB / slug_c
    out.mkdir(parents=True, exist_ok=True)
    (out / 'geo.json').write_text(json.dumps(geo, separators=(',', ':')), encoding='utf-8')
    (out / 'pop-m23.json').write_text(json.dumps({'eleccion': 'M2023', 'anterior': 'mayo de 2019', 'cab': 5, 'paso': 4, 'fam': fams_ciudad, 'nombres': nombres_k,
                                                  'colores': colores, 'f': pop23}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (out / 'pop-g26.json').write_text(json.dumps({'eleccion': '29N', 'anterior': '23J', 'cab': 5, 'paso': 4, 'fam': FAM26,
                                                  'nombres': {f: NOM26.get(f, f) for f in FAM26}, 'colores': COL26, 'f': pop26},
                                                 ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    vistas = [['Toda la ciudad', None]]

    def mapa_json(nombre_f, ganan, ley_claves, cols, noms, titulo, nota, pop, dato=None, paleta=None, valores=None, leyenda=None):
        if paleta is None:
            paleta = [cols[k] for k in ley_claves]
            valores = [ley_claves.index(g) if g in ley_claves else -1 for g in ganan]
            leyenda = [[noms[k], cols[k]] for k in ley_claves]
        if len(COD) < len(S23):   # secciones sin contorno en la cartografía: cuentan en las cifras del texto, pero no se dibujan
            nota += f' El mapa dibuja {len(COD)} de las {len(S23)} secciones de 2023: las demás no tienen contorno en la cartografía.'
        o = {'titulo': titulo, 'leyenda': leyenda, 'paleta': paleta, 'v': valores, 'vistas': vistas, 'nota': nota, 'geo': 'geo.json', 'pop': pop}
        if dato:
            o['dato'] = dato
        (out / f'{nombre_f}.json').write_text(json.dumps(o, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        return f'<figure class="mapa-sec" data-src="../datos-ciudades-23m/{slug_c}/{nombre_f}.json"></figure>'

    ley23 = [k for k in fams_ciudad if k in cuenta23] + (['EMPATE'] if 'EMPATE' in cuenta23 else [])
    cols23 = dict(colores, EMPATE=COLF['EMPATE'])
    noms23 = dict(nombres_k, EMPATE='Empate')
    mapa_m23 = mapa_json('mapa-m23', ganan23, ley23, cols23, noms23, f'Lista más votada en cada sección en las municipales de 2023',
                         'Toca o pasa el ratón por una sección: votos y porcentaje de cada lista y cambio desde mayo de 2019. En gris, empates.', 'pop-m23.json')
    ley26 = [f for f in FAM26 if f in cuenta26] + (['EMPATE'] if 'EMPATE' in cuenta26 else [])
    cols26 = dict(COL26, EMPATE=COLF['EMPATE'])
    noms26 = dict({f: NOM26.get(f, f) for f in FAM26}, EMPATE='Empate')
    mapa_g26 = mapa_json('mapa-g26', ganan26, ley26, cols26, noms26, 'Partido más votado en cada sección en las generales del 29N',
                         'Toca o pasa el ratón por una sección: votos y porcentaje de cada candidatura y cambio desde julio de 2023. En gris, empates.', 'pop-g26.json')
    PAL_R = ['#f1e6c8', '#d9c48f', '#b59a5a', '#86703a', '#574721']
    PAL_RO = ['#3b3426', '#5a4b2c', '#806a38', '#a88c4c', '#d2b470']
    mapa_renta = ''
    if QP:
      etq = [f'{n(QP[k][3] / 1000, 1)}-{n(QP[k][4] / 1000, 1)} mil €' for k in range(5)]
      mapa_renta = mapa_json('mapa-renta', None, None, None, None, f'Renta neta media por unidad de consumo en cada sección ({C["renta_anyo"]})',
                             'Cinco grupos con el mismo número de secciones, de menos a más renta. Toca una sección: su renta y el resultado de las municipales de 2023.',
                             'pop-m23.json', dato={'pre': 'Renta por unidad de consumo:', 'etq': [''], 'v': [[round(ren[t])] if ren.get(t) == ren.get(t) else None for t in COD], 'suf': ' €'},
                             paleta=PAL_R, valores=[int(q[t]) if q.get(t) == q.get(t) else -1 for t in COD], leyenda=[[e, c] for e, c in zip(etq, PAL_R)])
      o = json.loads((out / 'mapa-renta.json').read_text())
      o['paleta_oscuro'] = PAL_RO
      (out / 'mapa-renta.json').write_text(json.dumps(o, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

    # ---------------- gráficos
    FUENTE_M = 'Fuente: Ministerio del Interior (resultados de las municipales; de 2011 a 2023, por mesa) e INE (padrón). Cálculo propio.'
    ley_hist = []
    filas_hist = []
    for h in HIST:
        l = h['listas'][0]
        col = COLF['EMPATE'] if h['empate'] else colores.get(l['clave']) or color_clave(l['clave'], l['fam'])
        filas_hist.append((h['anio'], l['pct'], col, f"{nombre_lista(l['siglas'], l['nombre'], h['anio'])} · {p1(l['pct'])} %"))
        et = nombre_lista(l['siglas'], l['nombre'], h['anio'])
        if (et, col) not in ley_hist:
            ley_hist.append((et, col))
    from comun import barras
    g_hist = figura(f'Quién ganó las municipales en {nombre} desde {HIST[0]["anio"]}', 'Lista más votada en cada elección y su porcentaje de votos válidos',
                    barras(filas_hist, 100, f'Lista más votada en las municipales de {nombre}', ml=44, W=480),
                    FUENTE_M + (' En 1979 Interior no da los votos en blanco: el porcentaje es sobre los votos a candidaturas.' if '1979' in MUN else '')
                    + (TX.get('nota_hist', '')),
                    leyenda=ley_hist,
                    tabla=(['Año', 'Lista más votada', '%', 'Segunda', '%', 'Participación'],
                           [[h['anio'], nombre_lista(h['listas'][0]['siglas'], h['listas'][0]['nombre'], h['anio']), p1(h['listas'][0]['pct']),
                             *((nombre_lista(h['listas'][1]['siglas'], h['listas'][1]['nombre'], h['anio']), p1(h['listas'][1]['pct'])) if len(h['listas']) > 1 else ('(lista única)', '')), (p1(h['part']) + ' %' if h['part'] is not None else 's. d.')] for h in HIST]))
    # concejales de 2023 y resultado completo
    grupos = [(nombre_lista(l['siglas'], l['nombre']), l['esc'], colores.get(l['clave'], COLF['LOCAL'])) for l in H23['listas'] if l['esc']]
    g_esc = figura(f'Así quedó el pleno de {nombre} en 2023', f'Concejales de cada lista en las municipales del 28 de mayo de 2023 ({H23["n_esc"]} en total)',
                   cuadrados_esc(grupos, f'Concejales de {nombre} en 2023', C['m23_may']),
                   FUENTE_M + ' Reparto con la ley D\'Hondt y la barrera del 5 % de los votos válidos.',
                   leyenda=[(g[0], g[2]) for g in grupos],
                   tabla=(['Candidatura', 'Votos', '%', 'Concejales'],
                          [[nombre_lista(l['siglas'], l['nombre']) + ('' if nombre_lista(l['siglas'], l['nombre']) == l['siglas'] else f' ({l["siglas"]})'),
                            n(l['votos']), p1(l['pct']), str(l['esc'] or 0)] for l in H23['listas']]))
    # generales
    ley_g, filas_g = [], []
    for e, pp, ps, gana, pg, part in GH:
        col = COLF.get(gana, '#999') if gana != 'SUMAR' else '#a2275f'
        filas_g.append((GEN_ET[e], pg, col, f'{GEN_NOM.get(gana, gana)} · {p1(pg)} %'))
        if (GEN_NOM.get(gana, gana), col) not in ley_g:
            ley_g.append((GEN_NOM.get(gana, gana), col))
    g_gen = figura(f'Y en las generales: quién ganó en {nombre} desde {GEN_ET[GH[0][0]]}', 'Partido más votado en la ciudad en cada elección general y su porcentaje de votos válidos',
                   barras(filas_g, 100, f'Partido más votado en las generales en {nombre}', ml=64, W=480, alto=24),
                   'Fuente: Ministerio del Interior, sin voto exterior; 29N, escrutinio provisional. Cálculo propio. Cada partido con su familia (AP y CD con el PP; IU, Podemos y Sumar, con el mismo color). Cuando una familia fue en dos listas, cuenta la más votada.',
                   leyenda=ley_g,
                   tabla=(['Elección', 'Más votado', '%', 'PP', 'PSOE', 'Participación'],
                          [[GEN_ET[e], GEN_NOM.get(gana, gana), p1(pg), p1(pp), p1(ps), p1(part) + ' %'] for e, pp, ps, gana, pg, part in GH]))
    # participación
    g_part = figura(f'En {nombre} se vota menos al alcalde que al Gobierno' if C['part_m_menos'] >= C['part_n'] - 1 else f'Participación en {nombre}: municipales y generales',
                    'Participación en cada municipales frente a las generales más cercanas, en % del censo',
                    svg_lineas([('Municipales', '#2f6db5', [pm for _, pm, _, _ in PART]), ('Generales', '#c0563a', [pg for _, _, _, pg in PART])],
                               [a for a, *_ in PART], f'Participación en {nombre}', ymax=100, sufijo=' %'),
                    'Fuente: Ministerio del Interior. Sin voto exterior. Generales: la más cercana a cada municipales (1979 con 1979, 1983 con 1982…). Cálculo propio.'
                    + ''.join(f' En {a} Interior da para {nombre} un censo de {n(cs)} electores, que no cuadra con el de las elecciones de antes y de después: ese año queda fuera.' for a, cs in DUDOSOS),
                    leyenda=[('Municipales', '#2f6db5'), ('Generales', '#c0563a')],
                    tabla=(['Municipales', 'Participación', 'Generales', 'Participación'], [[a, p1(pm) + ' %', b, p1(pg) + ' %'] for a, pm, b, pg in PART]))
    # renta y participación
    g_renta = '' if not QP else figura('En los barrios de menos renta se vota menos' if C['part_q1'] < C['part_q5'] else 'Renta y participación',
                     f'Participación en las municipales de 2023 en cinco grupos de secciones de {nombre}, de menos a más renta por unidad de consumo',
                     barras([(f'{["Menos renta", "Segundo", "Tercero", "Cuarto", "Más renta"][k]}', pp_, 'var(--fg)', f'{p1(pp_)} %') for k, _, pp_, _, _ in QP], 100,
                            'Participación por renta', ml=96, W=480),
                     f'Fuente: Interior (municipales de 2023, por mesa) e INE (Atlas de Distribución de Renta de los Hogares, {C["renta_anyo"]}). Grupos con el mismo número de secciones. Describe barrios, no personas.',
                     tabla=(['Grupo de secciones', 'Secciones', 'Renta por u. c.', 'Participación'],
                            [[["Menos renta", "Segundo", "Tercero", "Cuarto", "Más renta"][k], str(ns), f'{n(lo)}-{n(hi)} €', p1(pp_) + ' %'] for k, ns, pp_, lo, hi in QP]))
    # padrón
    anios_p = sorted(PAD)
    g_pad = figura(f'{nombre}, de {n(PAD[1996])} a {n(PAD[2026])} habitantes', 'Población a 1 de enero según el padrón municipal (cifras oficiales del INE)',
                   svg_lineas([('Habitantes', 'var(--fg)', [PAD[a] / 1000 for a in anios_p])], [str(a) for a in anios_p], f'Población de {nombre}',
                              ymax=max(PAD.values()) / 1000 * 1.15, sufijo=' mil', fmt=lambda v: n(v)),
                   'Fuente: INE, padrón municipal (cifras oficiales de población a 1 de enero; no hay cifra de 1997).',
                   tabla=(['Año', 'Habitantes'], [[str(a), n(PAD[a])] for a in anios_p]))
    perfil = figura(f'{nombre} frente a España', 'Medias de las secciones censales, ponderadas por su población',
                    '<div class="tbl"><table><thead><tr><th></th><th class="n">' + esc(nombre) + '</th><th class="n">España</th></tr></thead><tbody>'
                    + ''.join(f'<tr><td>{et}</td><td class="n">{fm(C["ciudad_" + v])}</td><td class="n">{fm(C["espana_" + v])}</td></tr>'
                              for et, v, fm in ((('Renta neta por unidad de consumo', 'renta_uc', lambda x: n(x) + ' €'),) if QP else ()) + (
                                                ('Edad media', 'edad_media', lambda x: p1(x) + ' años'),
                                                ('Mayores de 65 años', 'mayores65', lambda x: p1(100 * x) + ' %'),
                                                ('Nacidos fuera de España', 'nacidos_fuera', lambda x: p1(100 * x) + ' %'),
                                                ('Mayores de 15 con estudios superiores', 'est_superior', lambda x: p1(100 * x) + ' %'),))
                    + '</tbody></table></div>',
                    'Fuente: INE, Atlas de Distribución de Renta de los Hogares (renta, edad) y Censo anual (lugar de nacimiento, estudios), último año con dato por sección. Cálculo propio.')

    # alcaldes
    ALC = TX['alcaldes']
    t_alc, s_alc, c_alc = TX.get('tabla_alcaldes', (f'Los alcaldes de {nombre} desde 1979', 'Alcalde, partido y mandato', 'Alcalde'))
    tabla_alc = (f'<figure><figcaption><span class="t">{esc(t_alc)}</span>'
                 f'<span class="s">{esc(s_alc)}</span></figcaption><div class="tbl"><table><thead><tr><th>{esc(c_alc)}</th><th>Partido</th><th>Desde</th><th>Hasta</th></tr></thead><tbody>'
                 + ''.join(f'<tr><td><i class="sw" style="background:{COLF.get(f, COLF["LOCAL"])};display:inline-block;width:.7em;height:.7em;margin-right:.35em"></i>{esc(a)}</td>'
                           f'<td>{esc(pt)}</td><td>{esc(d)}</td><td>{esc(h)}</td></tr>' for a, pt, f, d, h in ALC)
                 + f'</tbody></table></div><div class="src">{TX["fuente_alcaldes"]}</div></figure>\n') if ALC else ''   # sin lista de alcaldes con fuente: sin tabla

    G = dict(hist=g_hist, esc=g_esc, gen=g_gen, part=g_part, renta=g_renta, pad=g_pad, perfil=perfil, alcaldes=tabla_alc,
             mapa_m23=mapa_m23, mapa_g26=mapa_g26, mapa_renta=mapa_renta)
    ficha = R.enlace_mun(cod, f'la ficha de {nombre}')
    # más variables para la verificación: cada municipales (las dos primeras listas), los porcentajes del perfil y la población
    C['hist'] = {h['anio']: {'part': h['part'], 'n_esc': h.get('n_esc') or 0, **{f'l{i + 1}_{x}': h['listas'][i].get(x) or 0 for i in range(min(3, len(h['listas']))) for x in ('pct', 'esc', 'votos')}}
                 for h in HIST}
    C['max_g1_pct'] = max(h['listas'][0]['pct'] for h in HIST)
    C['n_mun'] = len(HIST)
    for var in ('nacidos_fuera', 'est_superior', 'mayores65'):
        C[f'ciudad_{var}_pct'], C[f'espana_{var}_pct'] = 100 * C[f'ciudad_{var}'], 100 * C[f'espana_{var}']
    C['edad_dif'] = C['ciudad_edad_media'] - C['espana_edad_media']
    C['crec96_abs'] = PAD[2026] - PAD[1996]
    enc = TX.get('encuestas')
    if enc and not (pathlib.Path(__file__).resolve().parents[3] / 'encuestas' / 'municipales-2027' / enc / 'index.html').exists():
        enc = None  # sin página de encuestas de la ciudad: solo el enlace general
    ctx = dict(C=C, G=G, n=n, p1=p1, sg=sg, H=HIST, H23=H23, GH=GH, PART=PART, QP=QP, nombre=nombre, ficha=ficha, nl=nombre_lista,
               enc=f'<a href="{BASE}encuestas/municipales-2027/{enc}/">las encuestas de {nombre}</a>' if enc else None, top26=top26, pct26=pct26,
               NOM26=dict(R.NOMBRE, FA='Frente Amplio'))
    if EXPLORA:
        print('=====', cod, nombre, SLUG)
        for h in HIST:
            print('  ', h['anio'], f"part {h['part'] or 0:.1f}", ' | '.join(f"{l['clave']}:{l['siglas']}[{l['fam']}] {l['pct']:.1f}% {l['esc'] or ''}" for l in h['listas'][:6]))
        print('  23 todas:', [(l['clave'], l['siglas'], l['nombre'][:40], l['votos'], l['esc']) for l in H23['listas'] if l['pct'] > 1])
        print('  GEN:', [(GEN_ET[e], gana, round(pg, 1)) for e, pp, ps, gana, pg, part in GH])
        print('  C:', {k: (round(v, 2) if isinstance(v, float) else v) for k, v in C.items() if not k.startswith('m23_') and k != 'hist'})
        return
    P = TX['pieza'](ctx)
    # construir.py solo se queda con <main>: el script de los mapas va dentro del cuerpo
    cuerpo = ('<style>.mapa-sec .m-bot{display:none}</style>\n' + P['cuerpo']
              + '\n<script src="../datos-secciones-29n/mapa-secciones.js" defer></script>\n')
    scripts = ''
    enlaces = (f'{ficha.replace("la ficha de", "Ficha de")} · '
               + (f'<a href="{BASE}encuestas/municipales-2027/{enc}/">Encuestas de las municipales en {nombre}</a> · ' if enc else '')
               + f'<a href="{BASE}encuestas/municipales-2027/">Encuestas de las municipales de 2027</a>')
    foot = ('Municipales: Ministerio del Interior; de 1979 a 2007, por municipio; de 2011 a 2023, por mesa, con todas las candidaturas. '
            'Concejales: escala del art. 179 de la Ley Electoral con el padrón del 1 de enero anterior a cada elección (de 1999 en adelante) y ley D\'Hondt con la barrera del 5 %. '
            'Generales: Interior, sin voto exterior; 29N, escrutinio provisional. Secciones censales de 2023 (las del 29N que no existían en 2023 quedan sin color). '
            'Renta: INE, Atlas de Distribución de Renta de los Hogares. Padrón: INE. Script: actualidad/src/resumenes/ciudades_23m.py.')
    fecha_iso = TX.get('fecha', '2026-12-11')   # las 80 primeras, del 11-12-2026; desde la 81, la fecha de su tanda
    MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
    fecha_txt = f'{int(fecha_iso[8:])} de {MESES[int(fecha_iso[5:7]) - 1]} de {fecha_iso[:4]}'
    pieza(SLUG, P['corto'], P['titulo'], P['entradilla'], fecha_txt, cuerpo, P['preguntas'], enlaces, foot, scripts=scripts)
    CIF_DIR.mkdir(parents=True, exist_ok=True)
    (CIF_DIR / f'{SLUG}.json').write_text(json.dumps({'slug': SLUG, 'cod': cod, 'nombre': nombre, 'titulo': P['titulo'], 'entradilla': P['entradilla'], 'tuit': P['tuit'], 'lugar': TX['lugar'],
                                                       'antetitulo': TX['antetitulo'], 'fecha': fecha_iso, 'fuentes': TX['fuentes'],
                                                       **{k: TX[k] for k in ('actualizado', 'correcciones') if TX.get(k)}, 'variables': C},
                                                      ensure_ascii=False, indent=1, default=float), encoding='utf-8')
    print(SLUG, '|', P['titulo'], '|', P['entradilla'])
    print('  ', {k: (round(v, 2) if isinstance(v, float) else v) for k, v in C.items() if not isinstance(v, dict)})
    return C


def _rank30():
    out = {}
    for c, *_ in CIUDADES[:30]:
        m = json.loads((DATOS / f'{c}.json').read_text())['municipales']['2023']
        val = sum(l[2] for l in m['listas']) + m['blancos']
        p = [100 * l[2] / val for l in m['listas']]
        out[c] = (p[0] - p[3], p[0])
    return out


RANK30 = _rank30()
# medias de España (secciones ponderadas por población), para el perfil de cada ciudad
_cv = pd.read_csv('/mnt/project-files/cruces-29n/datos/covariables_2026.csv', usecols=['poblacion', 'renta_uc', 'edad_media', 'nacidos_fuera', 'est_superior', 'mayores65'])
ESPANA = {v: float((_cv[v] * _cv.poblacion)[_cv[v].notna()].sum() / _cv.poblacion[_cv[v].notna()].sum()) for v in ('renta_uc', 'edad_media', 'nacidos_fuera', 'est_superior', 'mayores65')}

if __name__ == '__main__':
    for c in (sys.argv[1:] or list(T.TEXTOS)):
        ciudad(c)
