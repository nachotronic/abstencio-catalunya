"""Los vuelcos del 29N: en cuántos municipios sube o baja cada partido desde 2023, los mayores cambios, los municipios que
votaron casi igual, el espacio de Sumar (Sumar en 2023, Frente Amplio y Podemos el 29N) y el mapa de Vox.

Reportaje del 30-11-2026 (y el titular que añadió Nacho el 29-11 21.44: «en cuántos barrios / municipios gana o pierde cada
partido desde 2023»; los barrios, en las piezas por secciones). Porcentajes sobre votos válidos (candidaturas y blancos), sin
voto exterior en los dos años. PP de Navarra 2023 = PP + UPN (UPN-PP el 29N). Volatilidad: índice de Pedersen (la mitad de la
suma de los cambios absolutos de cada partido) con las familias comparables y el resto juntos.
Uso, desde la raíz: python3 actualidad/src/resumenes/vuelcos_29n.py
"""
import json

import numpy as np
import pandas as pd
from pathlib import Path

import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, barras, esc, figura, n, pares, pieza
from graficos29n import dispersion

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = lambda v: ('+' if v > 0 else '−' if v < 0 else '') + n(abs(v), 1)
SLUG = 'vuelcos-municipios-elecciones-generales-29n'
M, M23, MU = R.M26, R.M23.reindex(R.M26.index), R.MUNI
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')
ok = M23.validos.notna() & (M23.validos > 0) & (M.validos > 0)
M, M23 = M[ok], M23[ok]

# pares comparables: (nombre, columnas 2026, columnas 2023)
PARES = [('PP', ['PP'], ['PP_NAV']), ('PSOE', ['PSOE'], ['PSOE']), ('VOX', ['VOX'], ['VOX']), ('SUMAR', ['FA', 'PODEMOS'], ['SUMAR']),
         ('ERC', ['ERC'], ['ERC']), ('JUNTS', ['JUNTS'], ['JUNTS']), ('PNV', ['PNV'], ['PNV']), ('BILDU', ['BILDU'], ['BILDU']), ('BNG', ['BNG'], ['BNG']),
         ('CC', ['CC'], ['CC'])]
NOMP = {'SUMAR': 'Frente Amplio y Podemos (Sumar en 2023)'}
nomp = lambda k: NOMP.get(k, R.nom(k))
S26 = pd.DataFrame({k: M[c26].sum(axis=1) for k, c26, _ in PARES if all(c in M for c in c26)})
S23 = pd.DataFrame({k: M23[c23].sum(axis=1) for k, _, c23 in PARES if all(c in M23 for c in c23)})
S23 = S23.reindex(columns=S26.columns, fill_value=0)
P26 = 100 * S26.div(M.validos, axis=0); P23 = 100 * S23.div(M23.validos, axis=0)
P26['RESTO'] = 100 - P26.sum(axis=1); P23['RESTO'] = 100 - P23.sum(axis=1)
DP = P26 - P23
DV = S26 - S23
PED = DP.abs().sum(axis=1) / 2   # el índice de Pedersen sí cuenta a quien no tuvo lista uno de los dos años
# Sin comparación donde un partido no tuvo lista en la provincia uno de los dos años: Vox no se presentó en Santa Cruz de Tenerife
# en 2023; el Frente Amplio no tiene lista en Teruel, Ceuta ni Melilla el 29N (en Teruel, solo Podemos)
_pv = S26.index.str[:2]
SIN_LISTA = {k: sorted(set(S26[k].groupby(_pv).sum().loc[lambda x: x == 0].index) | set(S23[k].groupby(_pv).sum().loc[lambda x: x == 0].index)) for k in S26}
SIN_LISTA['SUMAR'] = sorted(set(SIN_LISTA['SUMAR']) | set(M.FA.groupby(_pv).sum().loc[lambda x: x == 0].index))   # sin lista del Frente Amplio (Teruel, solo Podemos)
for k, provs in SIN_LISTA.items():
    if provs:
        m = pd.Series(_pv, index=S26.index).isin(provs)
        DP.loc[m, k] = np.nan; DV.loc[m, k] = np.nan
N_SIN_VOX = int(pd.Series(_pv).isin(SIN_LISTA['VOX']).sum())
INFO = pd.DataFrame({'n': MU.municipio.reindex(M.index), 'prov': [R.prov(c) for c in M.index], 'censo': M.censo})
G1 = M.censo >= 1000

# ---------------------------------------------------------------- España
ESP26 = {k: 100 * S26[k].sum() / M.validos.sum() for k in S26}; ESP23 = {k: 100 * S23[k].sum() / M23.validos.sum() for k in S26}
VOT26 = {k: S26[k].sum() for k in S26}; VOT23 = {k: S23[k].sum() for k in S26}
PRIN = ['PP', 'PSOE', 'VOX', 'SUMAR']
ESP_FA = 100 * M.FA.sum() / M.validos.sum(); ESP_POD = 100 * M.PODEMOS.sum() / M.validos.sum()
ESP_SALF = 100 * M.SALF.sum() / M.validos.sum() if 'SALF' in M else 0

# ---------------------------------------------------------------- sube / baja
SB = {}
for k in PRIN + ['ERC', 'JUNTS', 'PNV', 'BILDU', 'BNG']:
    pres = ((S26[k] > 0) | (S23[k] > 0)) & DP[k].notna()
    SB[k] = dict(sube=int((DP[k][pres] > 0).sum()), baja=int((DP[k][pres] < 0).sum()), igual=int((DP[k][pres] == 0).sum()),
                 sube_v=int((DV[k][pres] > 0).sum()), baja_v=int((DV[k][pres] < 0).sum()), total=int(pres.sum()))

# ---------------------------------------------------------------- mayores cambios (municipios de más de 1.000 electores)
TOP = {}
for k in PRIN:
    d = DP[k][G1]
    TOP[k] = (d.sort_values(ascending=False).head(8), d.sort_values().head(8))
TODO = DP[PRIN][G1].stack()
MAX = TODO.idxmax(); MIN = TODO.idxmin()
TODO_ALL = DP[PRIN].stack()
MAX_ALL = TODO_ALL.idxmax()

# ---------------------------------------------------------------- volatilidad
QUIETOS = PED[G1].sort_values().head(10)
MOVIDOS = PED[G1].sort_values(ascending=False).head(10)
PED_ESP = sum(abs(ESP26[k] - ESP23[k]) for k in S26) / 2 + abs((100 - sum(ESP26.values())) - (100 - sum(ESP23.values()))) / 2
PED_MED = float(np.average(PED, weights=M.censo))
MEN5 = int((PED[G1] < 5).sum())

# ---------------------------------------------------------------- Sumar y Vox por provincia
def prov_tab(k):
    a = S26[k].groupby(S26.index.str[:2]).sum(); b = S23[k].groupby(S23.index.str[:2]).sum()
    va = M.validos.groupby(M.index.str[:2]).sum(); vb = M23.validos.groupby(M23.index.str[:2]).sum()
    t = pd.DataFrame({'p26': 100 * a / va, 'p23': 100 * b / vb}); t['d'] = t.p26 - t.p23; t['n'] = [R.PROV_NOMBRE[c] for c in t.index]
    t['ret'] = 100 * a / b.replace(0, np.nan)
    t.loc[(a == 0) | (b == 0), 'd'] = np.nan   # sin lista uno de los dos años: no se compara
    return t


SUM_PR = prov_tab('SUMAR').drop(SIN_LISTA['SUMAR'], errors='ignore').sort_values('ret')   # sin las provincias sin lista del Frente Amplio
VOX_PR = prov_tab('VOX').dropna(subset=['d']).sort_values('d', ascending=False)
N_PR_VOX = len(VOX_PR)
VOX_SUBE_PR = int((VOX_PR.d > 0).sum())

# ---------------------------------------------------------------- barrio a barrio (secciones censales comparables; cálculo del hilo de secciones, /mnt/project-files/cruces-29n)
SEC = pd.read_csv(Path(__file__).resolve().parent / 'datos' / 'suben_bajan_secciones_29n.csv').set_index('familia')
SECF = {k: {c: int(SEC.at[k, c]) for c in SEC.columns} for k in ('PP', 'PSOE', 'VOX', 'IZQ', 'ERC', 'JUNTS', 'PNV', 'BILDU', 'BNG', 'CC', 'part')}
SEC_N = SECF['PP']['secciones']
NOMSEC = {'IZQ': 'Frente Amplio y Podemos (Sumar en 2023)', 'part': 'Participación'}

# ---------------------------------------------------------------- gráficos
D = {'M29': {'vox': {'modo': 'dif:VOX', 'tramos': [1, 3, 5, 8], 'etiqueta': 'Cambio del voto a Vox desde 2023, municipio a municipio'},
             'pp': {'modo': 'dif:PP', 'tramos': [1, 3, 5, 8], 'etiqueta': 'Cambio del voto al PP desde 2023'},
             'psoe': {'modo': 'dif:PSOE', 'tramos': [1, 3, 5, 8], 'etiqueta': 'Cambio del voto al PSOE desde 2023'}},
     'POP': {'vx': {}}}
g_esp = figura('Cómo cambió el voto en España', 'Porcentaje del voto válido en 2023 (claro) y el 29N (oscuro), sin el voto exterior',
               pares([(nomp(k).replace(' (Sumar en 2023)', '*'), ESP23[k], ESP26[k], R.col('FA' if k == 'SUMAR' else k)) for k in PRIN + ['ERC', 'BILDU', 'JUNTS', 'PNV', 'BNG']],
                     max(ESP26['PP'], ESP23['PP']) * 1.1, 'Voto por partido en 2023 y el 29N', ['2023', '2026'], W=440, ml=150),
               'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados por mesa de 2023, sin voto exterior. * En 2023, Sumar (con Podemos); el 29N, Frente Amplio y Podemos por separado, sumados. PP de Navarra en 2023, con UPN. Cálculo propio.',
               tabla=(['Partido', '2023 (%)', '2026 (%)', 'Cambio', 'Votos 2023', 'Votos 2026'],
                      [[nomp(k), p(ESP23[k]), p(ESP26[k]), sg(ESP26[k] - ESP23[k]), n(VOT23[k]), n(VOT26[k])] for k in S26]))

def sb_svg():
    W, ml, alto = 640, 150, 30
    mx = max(max(v['sube'], v['baja']) for v in SB.values())
    H = alto * len(SB) + 24
    cx = ml + (W - ml) / 2
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Municipios donde sube y baja cada partido">',
         f'<text x="{cx - 6}" y="12" text-anchor="end" class="lab">← Baja</text><text x="{cx + 6}" y="12" class="lab">Sube →</text>']
    for i, (k, v) in enumerate(SB.items()):
        y = 20 + i * alto
        c = R.col('FA' if k == 'SUMAR' else k)
        wb = v['baja'] / mx * (W - ml) / 2 * .82; ws = v['sube'] / mx * (W - ml) / 2 * .82
        s.append(f'<text x="{ml - 8}" y="{y + 15}" text-anchor="end" class="lab">{esc(nomp(k).replace(" (Sumar en 2023)", "*"))}</text>')
        s.append(f'<rect x="{cx - wb:.1f}" y="{y + 3}" width="{wb:.1f}" height="18" fill="var(--muted)" fill-opacity=".45" rx="2"><title>{esc(nomp(k))}: baja en {n(v["baja"])} municipios</title></rect>')
        s.append(f'<rect x="{cx:.1f}" y="{y + 3}" width="{ws:.1f}" height="18" fill="{c}" rx="2"><title>{esc(nomp(k))}: sube en {n(v["sube"])} municipios</title></rect>')
        s.append(f'<text x="{cx - wb - 5:.1f}" y="{y + 16}" text-anchor="end">{n(v["baja"])}</text><text x="{cx + ws + 5:.1f}" y="{y + 16}">{n(v["sube"])}</text>')
    s.append(f'<line x1="{cx}" x2="{cx}" y1="16" y2="{H}" stroke="var(--fg)"/></svg>')
    return ''.join(s)


g_sec = figura(f'Vox sube en {n(SECF["VOX"]["suben_pt"])} secciones censales y el espacio de Sumar baja en {n(SECF["IZQ"]["bajan_pt"])}',
               'Secciones censales donde cada partido sube y baja en porcentaje del voto válido entre 2023 y el 29N',
               barras([({'IZQ': 'FA + Podemos'}.get(k, nomp(k)), SECF[k]['suben_pt'], R.col('FA' if k == 'IZQ' else k), f'{n(SECF[k]["suben_pt"])} suben · {n(SECF[k]["bajan_pt"])} bajan')
                       for k in ('VOX', 'PP', 'PSOE', 'IZQ')], SEC_N * 2.1, 'Secciones donde sube cada partido', W=440, ml=110),
               'Fuente: Ministerio del Interior, resultados por mesa de 2023 y del 29N, agregados por sección. Secciones con el mismo código los dos años, al menos 200 electores y censo dentro de ±15 %; fuera, las pocas con errores aparentes en las actas. Sin Santa Cruz de Tenerife para Vox (sin lista en 2023) ni Teruel, Ceuta y Melilla para el espacio de Sumar (sin lista del Frente Amplio). Cálculo propio.',
               tabla=(['Partido', 'Secciones comparables', 'Sube', 'Baja', 'Sube en votos', 'Baja en votos'],
                      [[NOMSEC.get(k, nomp(k)), n(SECF[k]['secciones']), n(SECF[k]['suben_pt']), n(SECF[k]['bajan_pt']), n(SECF[k]['suben_votos']), n(SECF[k]['bajan_votos'])]
                       for k in ('VOX', 'PP', 'PSOE', 'IZQ', 'ERC', 'JUNTS', 'PNV', 'BILDU', 'BNG', 'CC', 'part')]))
g_sb = figura(f'Vox sube en {n(SB["VOX"]["sube"])} municipios; el espacio de Sumar baja en {n(SB["SUMAR"]["baja"])}',
              'Municipios donde cada partido sube y baja en porcentaje del voto válido entre 2023 y el 29N',
              sb_svg(), 'Fuente: Ministerio del Interior. Solo los municipios donde el partido se presentó en alguna de las dos elecciones. * Sumar en 2023; Frente Amplio y Podemos el 29N. Cálculo propio.',
              tabla=(['Partido', 'Sube (puntos)', 'Baja (puntos)', 'Sube (votos)', 'Baja (votos)', 'Municipios'],
                     [[nomp(k), n(v['sube']), n(v['baja']), n(v['sube_v']), n(v['baja_v']), n(v['total'])] for k, v in SB.items()]))

g_mvox = figura(f'Vox crece en {VOX_SUBE_PR} de las {N_PR_VOX} provincias donde se puede comparar', 'Cambio del voto a Vox entre 2023 y el 29N, en puntos, en cada municipio. Toca o pasa por encima para ver los datos',
                mapa29n.caja('vox'), 'Fuente: Ministerio del Interior. En gris, donde baja. Cálculo propio.',
                [('Sube 8 puntos o más', 'var(--vox)'), ('De 3 a 5', 'color-mix(in srgb,var(--vox) 50%,var(--bg))'), ('Menos de 1', 'var(--grid)'), ('Baja de 3 a 5', 'color-mix(in srgb,#6b6b6b 50%,var(--bg))')])
g_mpp = figura('El PP, municipio a municipio', 'Cambio del voto al PP entre 2023 y el 29N, en puntos', mapa29n.caja('pp'), 'Fuente: Ministerio del Interior. En gris, donde baja. Cálculo propio.',
               [('Sube 8 o más', 'var(--pp)'), ('De 3 a 5', 'color-mix(in srgb,var(--pp) 50%,var(--bg))'), ('Menos de 1', 'var(--grid)'), ('Baja de 3 a 5', 'color-mix(in srgb,#6b6b6b 50%,var(--bg))')])
g_mpsoe = figura('Y el PSOE', 'Cambio del voto al PSOE entre 2023 y el 29N, en puntos', mapa29n.caja('psoe'), 'Fuente: Ministerio del Interior. En gris, donde baja. Cálculo propio.',
                 [('Sube 8 o más', 'var(--psoe)'), ('De 3 a 5', 'color-mix(in srgb,var(--psoe) 50%,var(--bg))'), ('Menos de 1', 'var(--grid)'), ('Baja de 3 a 5', 'color-mix(in srgb,#6b6b6b 50%,var(--bg))')])

V1 = M.index[G1]
pts = []
for c in V1:
    a, b = float(P23.at[c, 'VOX']), float(P26.at[c, 'VOX'])
    D['POP']['vx'][c] = f'<b>{esc(INFO.at[c, "n"])}</b> ({esc(INFO.at[c, "prov"])})<br>Vox: {p(a)} % → {p(b)} %'
    pts.append((a, b, 'var(--vox)', c, float(M.censo[c])))
VMAX = float(np.ceil(max(P26.VOX[G1].max(), P23.VOX[G1].max()) / 5) * 5)
g_dvox = figura('Por encima de la diagonal, Vox sube', 'Municipios de más de 1.000 electores: voto a Vox en 2023 (horizontal) y el 29N (vertical), en %. El tamaño del punto, el censo',
                dispersion(pts, 'Voto a Vox en 2023 y el 29N por municipio', 'Vox en 2023 (%)', 'Vox el 29N (%)', pop='vx', x0=0, x1=VMAX, y0=0, y1=VMAX, diagonal=True, radio=8, H=470),
                f'Fuente: Ministerio del Interior. {n(len(V1))} municipios. Cálculo propio.')

def tabtop(k, serie, txt):
    return (['Municipio', 'Provincia', 'Electores', '2023 (%)', '2026 (%)', 'Cambio'],
            [[INFO.at[c, 'n'], INFO.at[c, 'prov'], n(INFO.at[c, 'censo']), p(P23.at[c, k]), p(P26.at[c, k]), sg(v)] for c, v in serie.items()])


TOPS = ''
for k in PRIN:
    up, dn = TOP[k]
    TOPS += figura(f'{nomp(k).replace(" (Sumar en 2023)", "")}: donde más sube y donde más baja',
                   f'Municipios de más de 1.000 electores con el mayor cambio de {nomp(k)} entre 2023 y el 29N, en puntos',
                   barras([(f'{INFO.at[c, "n"]}', v, R.col('FA' if k == 'SUMAR' else k), sg(v)) for c, v in up.head(5).items()]
                          + [(f'{INFO.at[c, "n"]}', abs(v), 'var(--muted)', sg(v)) for c, v in dn.head(5).items()],
                          max(abs(up.max()), abs(dn.min())), f'Mayores cambios de {nomp(k)}', W=440, ml=170, fmt=lambda v: p(v)),
                   'Fuente: Ministerio del Interior. Arriba, las cinco mayores subidas (color del partido); abajo, las cinco mayores bajadas (gris). Cálculo propio.',
                   tabla=tabtop(k, pd.concat([up, dn]), ''))

g_quietos = figura(f'Los municipios que votaron casi igual que en 2023', 'Municipios de más de 1.000 electores con menos volatilidad (índice de Pedersen: cuánto voto cambió de partido en neto, en puntos)',
                   barras([(f'{INFO.at[c, "n"]} ({INFO.at[c, "prov"]})', v, 'var(--acc)', p(v)) for c, v in QUIETOS.items()], float(QUIETOS.max()) * 1.2,
                          'Municipios con menos volatilidad', W=440, ml=220, fmt=p),
                   'Fuente: Ministerio del Interior. Pedersen: la mitad de la suma de los cambios absolutos de PP, PSOE, Vox, el espacio de Sumar, ERC, Junts, PNV, EH Bildu, BNG, CC y el resto. Cálculo propio.',
                   tabla=(['Municipio', 'Provincia', 'Electores', 'Volatilidad'], [[INFO.at[c, 'n'], INFO.at[c, 'prov'], n(INFO.at[c, 'censo']), p(v)] for c, v in QUIETOS.items()]))
g_movidos = figura('Y los que más se movieron', 'Municipios de más de 1.000 electores con más volatilidad entre 2023 y el 29N',
                   barras([(f'{INFO.at[c, "n"]} ({INFO.at[c, "prov"]})', v, 'var(--acc)', p(v)) for c, v in MOVIDOS.items()], float(MOVIDOS.max()) * 1.1,
                          'Municipios con más volatilidad', W=440, ml=220, fmt=p),
                   'Fuente: Ministerio del Interior. Cálculo propio.',
                   tabla=(['Municipio', 'Provincia', 'Electores', 'Volatilidad'], [[INFO.at[c, 'n'], INFO.at[c, 'prov'], n(INFO.at[c, 'censo']), p(v)] for c, v in MOVIDOS.items()]))

g_sumar = figura('Dónde resiste y dónde se hunde el espacio de Sumar', 'Votos de Frente Amplio y Podemos el 29N por cada 100 de Sumar en 2023, por provincia. Sin Teruel, Ceuta ni Melilla, donde el Frente Amplio no tiene lista',
                 barras([(f['n'].split('/')[0], f['ret'], 'var(--sumar)', n(f['ret'], 0)) for _, f in SUM_PR.sort_values('ret', ascending=False).iterrows()],
                        float(SUM_PR.ret.max()) * 1.05, 'Votos conservados por el espacio de Sumar por provincia', W=440, ml=130, alto=19, fmt=lambda v: n(v, 0)),
                 'Fuente: Ministerio del Interior. Frente Amplio con sus listas de cada comunidad (Comuns, Compromís-EUPV-Podem, CHA-IU…). Cálculo propio.',
                 tabla=(['Provincia', 'Sumar 2023 (%)', 'FA+Podemos 2026 (%)', 'Cambio', 'Votos por cada 100 de 2023'],
                        [[f['n'], p(f['p23']), p(f['p26']), sg(f['d']), n(f['ret'], 0)] for _, f in SUM_PR.sort_values('ret', ascending=False).iterrows()]))

# ---------------------------------------------------------------- texto
CONTIN = 'https://theloop.ecpr.eu/spains-electoral-maze-winners-trends-and-the-road-ahead'
mx_c, mx_k = MAX; mn_c, mn_k = MIN
cuerpo = f'''
<p data-tipo="dato">Entre julio de 2023 y el 29N, Vox pasó del {p(ESP23["VOX"])} % al <strong>{p(ESP26["VOX"])} %</strong> del voto válido y subió en {n(SB["VOX"]["sube"])} de los {n(SB["VOX"]["total"])} municipios donde se presentó. El espacio que en 2023 fue Sumar, hoy partido en el Frente Amplio y Podemos, cayó del {p(ESP23["SUMAR"])} % al {p(ESP26["SUMAR"])} % y bajó en {n(SB["SUMAR"]["baja"])} de {n(SB["SUMAR"]["total"])}. El PP {"subió" if ESP26["PP"] > ESP23["PP"] else "bajó"} del {p(ESP23["PP"])} % al {p(ESP26["PP"])} % y el PSOE, del {p(ESP23["PSOE"])} % al {p(ESP26["PSOE"])} %, con el voto exterior todavía por contar.</p>
<p data-tipo="contexto">Estas cuentas comparan solo donde el partido tuvo lista los dos años. Vox no se presentó en Santa Cruz de Tenerife en 2023, así que sus {n(N_SIN_VOX)} municipios quedan fuera de sus subidas y bajadas; el Frente Amplio no tiene lista el 29N en Teruel, Ceuta ni Melilla, que quedan fuera de las del espacio de Sumar.</p>
<p data-tipo="dato">Con tanta participación, la cuenta en votos y en porcentaje no coincide: el PP sube en votos en {n(SB["PP"]["sube_v"])} municipios, pero en porcentaje solo en {n(SB["PP"]["sube"])}; el PSOE, en {n(SB["PSOE"]["sube_v"])} y {n(SB["PSOE"]["sube"])}. Cuando votan muchos más, un partido puede ganar votos y perder peso a la vez.</p>
{g_esp}
{g_sb}
<h2>Barrio a barrio</h2>
<p data-tipo="dato">Bajando a las secciones censales, los barrios en que el INE divide cada municipio, el patrón se repite. De las {n(SEC_N)} secciones que se pueden comparar con 2023 (las que conservan el mismo código, tienen al menos 200 electores y un censo parecido), Vox sube en <strong>{n(SECF["VOX"]["suben_pt"])}</strong> de {n(SECF["VOX"]["secciones"])}, sin Santa Cruz de Tenerife, y baja en {n(SECF["VOX"]["bajan_pt"])}. El espacio de Sumar baja en <strong>{n(SECF["IZQ"]["bajan_pt"])}</strong> de {n(SECF["IZQ"]["secciones"])}, sin Teruel, Ceuta ni Melilla. El PSOE baja en {n(SECF["PSOE"]["bajan_pt"])} y sube en {n(SECF["PSOE"]["suben_pt"])}, y el PP queda casi a la par: sube en {n(SECF["PP"]["suben_pt"])} y baja en {n(SECF["PP"]["bajan_pt"])}, aunque gana votos en {n(SECF["PP"]["suben_votos"])}. La participación sube en {n(SECF["part"]["suben_pt"])} secciones y baja solo en {n(SECF["part"]["bajan_pt"])}.</p>
{g_sec}
<h2>El mapa de Vox</h2>
<p data-tipo="dato">Vox crece en {VOX_SUBE_PR} de las {N_PR_VOX} provincias donde se presentó en 2023 y el 29N; en Santa Cruz de Tenerife no tuvo lista en 2023, y sus {N_SIN_VOX} municipios quedan fuera de estas cuentas. Donde más, en {ord_([f"{f['n']} ({sg(f['d'])})" for _, f in VOX_PR.head(4).iterrows()])}; donde menos, en {ord_([f"{f['n']} ({sg(f['d'])})" for _, f in VOX_PR.tail(3).iterrows()])}. Entre los municipios de más de 1.000 electores, su mayor subida es la de {INFO.at[TOP["VOX"][0].index[0], "n"]} ({INFO.at[TOP["VOX"][0].index[0], "prov"]}), {sg(TOP["VOX"][0].iloc[0])} puntos.</p>
{g_mvox}
{g_dvox}
<h2>El mayor vuelco de España</h2>
<p data-tipo="dato">El mayor cambio de un partido en un municipio de más de 1.000 electores es el de <strong>{nomp(mx_k)} en {INFO.at[mx_c, "n"]}</strong> ({INFO.at[mx_c, "prov"]}): pasa del {p(P23.at[mx_c, mx_k])} % al {p(P26.at[mx_c, mx_k])} %, {sg(DP.at[mx_c, mx_k])} puntos. La mayor caída, la de {nomp(mn_k)} en {INFO.at[mn_c, "n"]} ({INFO.at[mn_c, "prov"]}): del {p(P23.at[mn_c, mn_k])} % al {p(P26.at[mn_c, mn_k])} %.</p>
{TOPS}
{g_mpp}
{g_mpsoe}
<h2>El espacio de Sumar, partido en dos</h2>
<p data-tipo="dato">En 2023, Sumar sacó {n(VOT23["SUMAR"])} votos en España sin contar el exterior. El 29N, el Frente Amplio y sus listas de cada comunidad suman {n(M.FA.sum())} ({p(ESP_FA)} %) y Podemos, {n(M.PODEMOS.sum())} ({p(ESP_POD)} %): juntos, {n(round(100 * VOT26["SUMAR"] / VOT23["SUMAR"]))} votos por cada 100 de entonces. Donde mejor resiste es en {ord_([f"{f['n']} ({n(f['ret'], 0)})" for _, f in SUM_PR.sort_values('ret', ascending=False).head(3).iterrows()])}; donde más cae, en {ord_([f"{f['n']} ({n(f['ret'], 0)})" for _, f in SUM_PR.head(3).iterrows()])}.</p>
{g_sumar}
<p data-tipo="contexto">Las dos mitades lo leyeron de forma distinta. Ada Colau, desde el Espacio Larra, criticó la «estrategia del PSOE de apostar por el voto útil», que según ella «no ha funcionado», y prometió: «No hemos venido a bajar los brazos, no vamos a fallar a la gente». Irene Montero, de Podemos, que se queda sin escaños, anunció su salida: «Cumpliré con el mandato de las urnas, abandonaré la política institucional». Las tres frases, según el directo de <a href="https://www.elmira.es/articulo/nacional/elecciones-29n-2026-directo-votaciones-ultima-hora-feijoo-abascal-pedro-sanchez/20261129132439631590.html">El MIRA</a>.</p>
<h2>Los que votaron como en 2023</h2>
<p data-tipo="dato">Para medir cuánto se movió el voto de un municipio, los politólogos usan el índice de Pedersen: la mitad de la suma de lo que sube y baja cada partido. En el conjunto de España, sin el exterior, es de {p(PED_ESP)} puntos; en el municipio medio, ponderado por censo, de {p(PED_MED)}. Entre los de más de 1.000 electores, el que menos se movió fue <strong>{INFO.at[QUIETOS.index[0], "n"]}</strong> ({INFO.at[QUIETOS.index[0], "prov"]}), con {p(QUIETOS.iloc[0])} puntos, seguido de {INFO.at[QUIETOS.index[1], "n"]} ({p(QUIETOS.iloc[1])}) y {INFO.at[QUIETOS.index[2], "n"]} ({p(QUIETOS.iloc[2])}). Solo {n(MEN5)} se movieron menos de cinco puntos.</p>
{g_quietos}
{g_movidos}
<p data-tipo="contexto">Que el voto se mueva tanto era previsible para algunos académicos. Tras las generales de 2023, los politólogos Sebastian Contin Trillo-Figueroa y James F. Downes anticipaban en el blog de la ECPR que aquellas elecciones llevarían probablemente a «further volatility and fragmentation on the left and right of the political spectrum» (más volatilidad y fragmentación a la izquierda y a la derecha; <a href="{CONTIN}">The Loop</a>, 28-7-2023, traducción propia). La división del espacio de Sumar y la entrada de Se Acabó la Fiesta ({p(ESP_SALF)} %) apuntan en esa dirección.</p>
<p data-tipo="contexto">Estos cambios son entre territorios: que un partido suba en un municipio no dice qué votantes cambiaron de papeleta. Lo mismo vale para las secciones: que un partido suba en un barrio no quiere decir que los mismos vecinos cambiaran de voto. Los municipios que cambiaron de ganador están en {L("cambios-ganador-municipios-elecciones-generales-29n", "la pieza de los cambios de ganador")}.</p>
'''
preguntas = [
    ('¿En cuántos municipios subió Vox el 29N?', f'En {n(SB["VOX"]["sube"])} de {n(SB["VOX"]["total"])}, en porcentaje del voto válido. Pasó del {p(ESP23["VOX"])} % al {p(ESP26["VOX"])} % en España, sin el voto exterior.'),
    ('¿Dónde se hundió Sumar?', f'Frente Amplio y Podemos juntos conservan {n(round(100 * VOT26["SUMAR"] / VOT23["SUMAR"]))} votos por cada 100 de Sumar en 2023. Donde más caen, en {ord_([f["n"] for _, f in SUM_PR.head(3).iterrows()])}.'),
    ('¿Qué municipio votó más parecido a 2023?', f'Entre los de más de 1.000 electores, {INFO.at[QUIETOS.index[0], "n"]} ({INFO.at[QUIETOS.index[0], "prov"]}), con una volatilidad de {p(QUIETOS.iloc[0])} puntos.'),
    ('¿Cuál fue el mayor vuelco del 29N?', f'{nomp(mx_k)} en {INFO.at[mx_c, "n"]} ({INFO.at[mx_c, "prov"]}): {sg(DP.at[mx_c, mx_k])} puntos, entre los municipios de más de 1.000 electores.'),
]
enlaces = (f'<a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026</a> · '
           f'{L("cambios-ganador-municipios-elecciones-generales-29n", "Cambios de ganador")} · {L("frente-amplio-podemos-madrid-escanos-29n", "Frente Amplio y Podemos por separado")}')
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados por mesa de julio de 2023, sin voto exterior. '
        'Cálculo: actualidad/src/resumenes/vuelcos_29n.py.')
DATOS = {'ESP26': ESP26, 'ESP23': ESP23, 'VOT26': VOT26, 'VOT23': VOT23, 'SB': SB, 'PED_ESP': PED_ESP, 'PED_MED': PED_MED,
         'TOP': {k: {'sube': {c: float(v) for c, v in TOP[k][0].items()}, 'baja': {c: float(v) for c, v in TOP[k][1].items()}} for k in PRIN},
         'QUIETOS': {c: float(v) for c, v in QUIETOS.items()}, 'SUM_PR': {c: [float(f.p23), float(f.p26), float(f.ret)] for c, f in SUM_PR.iterrows()},
         'VOX_PR': {c: [float(f.p23), float(f.p26)] for c, f in VOX_PR.iterrows()}, **D}
datos_js = '<script>const D=' + json.dumps(DATOS, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS + '</script>\n'
titulo = f'Vox sube en {n(SB["VOX"]["sube"])} de {n(SB["VOX"]["total"])} municipios y el espacio de Sumar baja en {n(SB["SUMAR"]["baja"])}: los vuelcos del 29N, pueblo a pueblo'
dek = (f'Vox pasa del {p(ESP23["VOX"])} % al {p(ESP26["VOX"])} %. Frente Amplio y Podemos conservan {n(round(100 * VOT26["SUMAR"] / VOT23["SUMAR"]))} votos de cada 100 de Sumar. '
       f'El mayor vuelco, {nomp(mx_k).split(" (")[0]} en {INFO.at[mx_c, "n"]}: {sg(DP.at[mx_c, mx_k])} puntos. Y {INFO.at[QUIETOS.index[0], "n"]} votó casi igual que en 2023.')
pieza(SLUG, 'Los vuelcos del 29N', titulo, dek, '30 de noviembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek); print(SB); print(MAX, MIN, MAX_ALL)
