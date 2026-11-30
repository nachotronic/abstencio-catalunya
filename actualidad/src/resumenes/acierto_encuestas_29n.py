"""Cuánto acertaron las encuestas de las elecciones generales del 29N y qué empresa lo hizo mejor (Nacho, 29-11-2026 21.25:
«Otra de como han acertado las encuestas. Y que empresa lo ha hecho mejor»; «esperate a que se acabe el recuento»; reportaje
largo, con citas, gráficos, mapas con ventana emergente y dispersión).

Encuestas: la última nacional de cada empresa publicada hasta el 23-11-2026 (desde el 24 rige la veda, art. 69.7 de la LOREG),
tal como figuran en /encuestas/ (copia congelada en la veda): datos/encuestas_finales_29n.json.
Estimaciones de las 20.00 del 29N: datos/estimaciones_20h_29n.json (cada una con el enlace a su medio).
Resultado: escrutinio provisional de Interior, copiado del Worker del directo (nunca de Interior):
datos/escrutinio_29n_acierto_encuestas.json. Sin voto de los residentes en el extranjero (se cuenta el 4-12).
2019 y 2023: las mismas encuestas y resultados que la pieza encuestas-error-2023-2019-29n (encuestas_error_2023.py).
Modelo de mapaelectoral.es: previsiones/datos/publico/historico/2026-11-23-2343.json (la última versión antes de la veda).

Medidas:
- Voto: error absoluto medio (EAM) en PP, PSOE, Vox y el espacio de Sumar, en puntos, sobre el voto válido (candidaturas y blancos).
  El espacio de Sumar suma, como /encuestas/, Frente Amplio y sus confluencias, Compromís y la Unidad del Pueblo Canario.
  El PP no incluye UPN-PP (Navarra), que las encuestas dan aparte.
- Distancia PP-PSOE: la ventaja del PP en la encuesta menos la real.
- Escaños: suma de los errores absolutos en PP, PSOE, Vox y Sumar; con horquilla, el punto medio. Para el PP, que unas empresas
  cuentan con los dos de UPN-PP y otras no, el error es la distancia a la franja 132-134.
Uso, desde la raíz: python3 actualidad/src/resumenes/acierto_encuestas_29n.py
"""
import json
import math
import statistics as st
import types

from comun import BASE, RAIZ, POP_ESTILO, POP_JS, esc, figura, barras, mapa_provincias, n, pieza
from mapa_ccaa import COL, grupos, p

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
SLUG = 'acierto-encuestas-elecciones-generales-29n'
D_ = RAIZ / 'actualidad/src/resumenes/datos'
LOREG = 'https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672#a69'
RESULTADOS = BASE + 'elecciones/resultados-elecciones-generales-2026/'
K4 = ('PP', 'PSOE', 'VOX', 'SUMAR')
NOM = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'SUMAR': 'Sumar'}
COLS = {'PP': COL['PP'], 'PSOE': COL['PSOE'], 'VOX': COL['VOX'], 'SUMAR': 'var(--sumar)'}
p2 = lambda v: n(v, 2)
pt = lambda v: ('+' if v > 0 else '−' if v < 0 else '') + p(abs(v))          # con signo
ent = lambda v: ('+' if v > 0 else '−' if v < 0 else '') + n(abs(v))
NUM = {1: 'una', 2: 'dos', 3: 'tres', 4: 'cuatro', 5: 'cinco', 6: 'seis', 7: 'siete', 8: 'ocho', 9: 'nueve', 10: 'diez', 11: 'once',
       12: 'doce', 13: 'trece', 14: 'catorce', 15: 'quince', 16: 'dieciséis', 17: 'diecisiete', 18: 'dieciocho', 19: 'diecinueve', 20: 'veinte'}
w = lambda k: NUM.get(k, n(k))

# --- Resultado (escrutinio provisional) ---
R = json.load(open(D_ / 'escrutinio_29n_acierto_encuestas.json'))
TO = R['TO']
ESCRUTADO = TO['esc']
V = {c[0]: c[1] for c in TO['c']}
E = {c[0]: c[2] for c in TO['c']}
VAL = sum(V.values()) + TO['bl']
ESPACIO = ('FA', 'COMPROMIS-EUPV-PODEM-ERPV', 'NC-BC, PODEMOS, IU, SUMAR')
RV = {'PP': V['PP'], 'PSOE': V['PSOE'], 'VOX': V['VOX'], 'SUMAR': sum(V.get(k, 0) for k in ESPACIO)}
RP = {k: RV[k] / VAL * 100 for k in K4}
RE = {'PP': E['PP'], 'PSOE': E['PSOE'], 'VOX': E['VOX'], 'SUMAR': sum(E.get(k, 0) for k in ESPACIO)}
UPN = E.get('UPN-PP', 0)
PPVOX = RE['PP'] + RE['VOX']
GAP = RP['PP'] - RP['PSOE']
_h = R['actualizado'][11:16]
CORTE = f'{int(_h[:2])}.{_h[3:]} del {int(R["actualizado"][8:10])} de {"noviembre" if R["actualizado"][5:7] == "11" else "diciembre"}'
assert sum(E.values()) == 350 and ESCRUTADO > 99, (sum(E.values()), ESCRUTADO)


def err_pp(lo, hi):
    """Error de escaños del PP: distancia del punto medio a la franja PP (sin UPN) .. PP + UPN-PP."""
    m = (lo + hi) / 2
    return 0 if RE['PP'] <= m <= RE['PP'] + UPN else min(abs(m - RE['PP']), abs(m - RE['PP'] - UPN))


def mide(vo, es):
    ks = [k for k in K4 if k in vo]
    o = {'ks': ks}
    o['eam'] = sum(abs(vo[k] - RP[k]) for k in ks) / len(ks) if ks else None
    o['err'] = {k: vo[k] - RP[k] for k in ks}
    o['gap'] = (vo['PP'] - vo['PSOE']) - GAP if ks else None
    if es:
        mid = {k: (es[k][0] + es[k][1]) / 2 for k in K4}
        o['mid'] = mid
        o['eesc'] = err_pp(*es['PP']) + sum(abs(mid[k] - RE[k]) for k in K4[1:])
        o['ppvox'] = mid['PP'] + mid['VOX']
        o['ppvox_txt'] = (f'{es["PP"][0] + es["VOX"][0]}-{es["PP"][1] + es["VOX"][1]}' if es['PP'][0] != es['PP'][1] or es['VOX'][0] != es['VOX'][1]
                          else str(es['PP'][0] + es['VOX'][0]))
    return o


F = json.load(open(D_ / 'encuestas_finales_29n.json'))
CASAS = []
for nom, medio, fecha, muestra, url, vo, es in F['casas']:
    CASAS.append(dict(nom=nom.rstrip('.') if nom != '40dB.' else '40dB', medio=medio, fecha=fecha, muestra=muestra, url=url, vo=vo, es=es, **mide(vo, es)))
CONVOTO = sorted([c for c in CASAS if c['eam'] is not None and len(c['ks']) == 4], key=lambda c: c['eam'])
TRES = [c for c in CASAS if c['eam'] is not None and len(c['ks']) == 3]   # Convergent Opinion: sin voto de Sumar
CONESC = sorted([c for c in CASAS if c['es']], key=lambda c: c['eesc'])
N_V, N_E = len(CONVOTO), len(CONESC)
MEJOR, PEOR = CONVOTO[0], CONVOTO[-1]
SEGUNDO = CONVOTO[1]
MEJOR_E = CONESC[0]
EAM3 = sorted(CONVOTO + TRES, key=lambda c: sum(abs(c['vo'][k] - RP[k]) for k in K4[:3]))
RMSE = sorted(CONVOTO, key=lambda c: math.sqrt(sum((c['vo'][k] - RP[k]) ** 2 for k in K4) / 4))
POS = {c['nom']: i + 1 for i, c in enumerate(CONVOTO)}
MEDIA = {k: st.mean(c['vo'][k] for c in CONVOTO) for k in K4}
MEDIANA = {k: st.median(c['vo'][k] for c in CONVOTO) for k in K4}
EAM_MEDIA = sum(abs(MEDIA[k] - RP[k]) for k in K4) / 4
VOX_ARRIBA = sum(1 for c in CONVOTO if c['vo']['VOX'] > RP['VOX'])
PP_ABAJO = sum(1 for c in CONVOTO if c['vo']['PP'] < RP['PP'])
PSOE_ARRIBA = sum(1 for c in CONVOTO if c['vo']['PSOE'] > RP['PSOE'])
SUMAR_CERCA = sum(1 for c in CONVOTO if abs(c['vo']['SUMAR'] - RP['SUMAR']) <= 1)
MEN1 = sum(1 for c in CONVOTO if c['eam'] < 1)
PSOE_DELANTE = [c['nom'] for c in CONVOTO if c['vo']['PSOE'] > c['vo']['PP']]
VOX_ESC_ARRIBA = sum(1 for c in CONESC if c['mid']['VOX'] > RE['VOX'])
MAYORIA = sum(1 for c in CONESC if c['ppvox'] >= 176)
PPVOX_ARRIBA = sum(1 for c in CONESC if c['ppvox'] > PPVOX)
PPVOX_CERCA = sorted(CONESC, key=lambda c: abs(c['ppvox'] - PPVOX))[0]
CIS = next(c for c in CASAS if c['nom'] == 'CIS')
CIS84 = {'PP': 25.5, 'PSOE': 33.3, 'VOX': 18.4}   # avance del estudio 3584 (preelectoral), 12-11-2026
CIS84_EAM = sum(abs(CIS84[k] - RP[k]) for k in CIS84) / 3
assert MEJOR['nom'] == 'GESOP' and PEOR['nom'] == 'CIS' and VOX_ARRIBA >= N_V - 3, (MEJOR['nom'], PEOR['nom'], VOX_ARRIBA)

# Modelo de mapaelectoral.es (media de encuestas a 23-11-2026 23.43)
HJ = json.load(open(RAIZ / 'previsiones/datos/publico/historico/2026-11-23-2343.json'))
MOD = HJ['meta']['media_encuestas']
MODV = {k: MOD[k] for k in K4}
MOD_EAM = sum(abs(MODV[k] - RP[k]) for k in K4) / 4
HEM = HJ['escenario']['hemiciclo']['congreso']
MOD_ESC = {'PP': HEM['PP'], 'PSOE': HEM['PSOE'], 'VOX': HEM['Vox'], 'SUMAR': HEM['Sumar']}
MOD_PPVOX = next(b for b in HJ['escenario']['bloques'] if b['bloque'] == 'PP + Vox')['escanos']   # [p5, p10, mediana, p90, p95]
MOD_POS = sum(1 for c in CONVOTO if c['eam'] < MOD_EAM) + 1

# --- 2019 y 2023: mismas encuestas y resultados que la pieza del 17-11 ---
G = types.SimpleNamespace()
_g = {'__name__': 'encuestas_error_2023_base'}
exec(compile((RAIZ / 'actualidad/src/resumenes/encuestas_error_2023.py').read_text(encoding='utf-8').split('# --- Hoy ---')[0],
             'encuestas_error_2023.py', 'exec'), _g)
G.__dict__.update({k: _g[k] for k in ('M19', 'M23', 'RES19', 'RES23', 'U19', 'U23', 'VAL23')})
import csv
CERA23 = int(next(r for r in csv.DictReader(open(D_ / 'voto_exterior_cera_1986_2023.csv')) if r['eleccion'] == 'congress_2023_07')['votantes_cera'])
EAM23_MEDIA = sum(abs(G.M23[k] - G.RES23[k]) for k in K4) / 4
EAM19_MEDIA = sum(abs(G.M19[k] - G.RES19[k]) for k in ('PP', 'PSOE', 'VOX')) / 3
EAM26_MEDIA3 = sum(abs(MEDIA[k] - RP[k]) for k in ('PP', 'PSOE', 'VOX')) / 3
U23 = G.U23.copy()
U23['eam'] = sum((U23[k] - G.RES23[k]).abs() for k in K4) / 4
EAM23_EMP = float(U23.eam.median())
EAM26_EMP = st.median(c['eam'] for c in CONVOTO)
NOMBRES23 = {'Cis': 'CIS', 'SigmaDos': 'Sigma Dos', 'Atlasintel': 'AtlasIntel', 'Yougov': 'YouGov', 'Data10 - Demoscopia y Servicios': 'Data10',
             'InvyMark': 'InvyMark', '40dB': '40dB', 'GESOP': 'GESOP'}
U23['nom'] = U23.encuestadora.replace(NOMBRES23)
AMBAS = []
for c in CONVOTO:
    m = U23[U23.nom.str.lower().str.replace(' ', '').str.replace('.', '') == c['nom'].lower().replace(' ', '').replace('.', '')]
    if len(m) == 1:
        AMBAS.append((c['nom'], float(m.iloc[0].eam), c['eam']))
MEJORAN = sum(1 for _, a, b in AMBAS if b < a)

# --- Estimaciones de las 20.00 ---
E20 = json.load(open(D_ / 'estimaciones_20h_29n.json'))['estimaciones']
for x in E20:
    vo = x['voto']
    x['ks'] = [k for k in K4 if k in vo]
    x['eam'] = sum(abs(vo[k] - RP[k]) for k in x['ks']) / len(x['ks'])
    x['eam3'] = sum(abs(vo[k] - RP[k]) for k in K4[:3]) / 3 if all(k in vo for k in K4[:3]) else None
    x['ppvox'] = (x['pp'][0] + x['pp'][1] + x['vox'][0] + x['vox'][1]) / 2
    lo, hi = x['pp'][0] + x['vox'][0], x['pp'][1] + x['vox'][1]
    x['ppvox_txt'] = str(lo) if lo == hi else f'{lo}-{hi}'
S20 = next(x for x in E20 if x['nom'] == 'Sigma Dos')
assert len(S20['ks']) == 4 and S20['eam'] < MEJOR['eam']
# --- Provincias: Vox frente al reparto provincial de la media de encuestas (modelo) ---
PROVM = HJ['escenario']['provincias']
VOXP, POPM = {}, {}
for k, x in R['PR'].items():
    kk = k.zfill(2)
    val = sum(c[1] for c in x['c']) + x['bl']
    real = sum(c[1] for c in x['c'] if c[0] == 'VOX') / val * 100
    mv = next(l['voto'] for l in PROVM[kk]['listas'] if l['lista'] == 'Vox')
    VOXP[kk] = (real, mv[1], real - mv[1], mv[0], mv[2], x['n'], x['esc'])
DEBAJO = sum(1 for v in VOXP.values() if v[2] < 0)
FUERA_ABAJO = sorted([k for k, v in VOXP.items() if v[0] < v[3]], key=lambda k: VOXP[k][2])
FUERA_ARRIBA = sorted([k for k, v in VOXP.items() if v[0] > v[4]], key=lambda k: -VOXP[k][2])
ANDALUCIA = ['04', '11', '14', '18', '21', '23', '29', '41']
AND_ARRIBA = sum(1 for k in ANDALUCIA if VOXP[k][2] > 0)
PEN = sorted(VOXP, key=lambda k: VOXP[k][2])
NP = lambda k: VOXP[k][5].split('/')[-1]

# --- Gráficos ---
FUENTE_E = ('Fuente: última encuesta de cada empresa publicada hasta el 23-11-2026, con el enlace a su medio en '
            f'<a href="{BASE}encuestas/">mapaelectoral.es/encuestas</a>; escrutinio provisional de Interior ({n(ESCRUTADO, 2)} % escrutado, '
            f'{CORTE}), sin voto exterior. Cálculo propio.')

g_rank = figura(f'{MEJOR["nom"]} fue la que más se acercó: {p2(MEJOR["eam"])} puntos de error medio',
                f'Error medio de la última encuesta de cada empresa en el voto de PP, PSOE, Vox y Sumar, en puntos (cuanto más corta, mejor)',
                barras([(c['nom'], c['eam'], 'var(--acc)' if c is MEJOR else 'var(--otros)', p2(c['eam'])) for c in CONVOTO],
                       math.ceil(PEOR['eam']), 'Error medio de cada encuestadora en el 29N', W=400, ml=134, alto=22, fmt=p, separar=True),
                FUENTE_E, None,
                (['Empresa', 'Medio', 'Publicada', 'PP', 'PSOE', 'Vox', 'Sumar', 'Error medio'],
                 [[c['nom'], c['medio'] or '–', f"{int(c['fecha'][8:])}-11", p(c['vo']['PP']), p(c['vo']['PSOE']), p(c['vo']['VOX']), p(c['vo']['SUMAR']), p2(c['eam'])]
                  for c in CONVOTO] + [['Resultado', '', '', p(RP['PP']), p(RP['PSOE']), p(RP['VOX']), p(RP['SUMAR']), '']]))

g_media = figura(f'Todas menos {w(N_V - VOX_ARRIBA)} dieron a Vox más de lo que sacó',
                 f'Media de las {N_V} últimas encuestas (barra clara) y resultado del 29N (barra oscura), en % del voto válido',
                 grupos([(NOM[k], [(MEDIA[k], COLS[k], .4, 'media de las encuestas'), (RP[k], COLS[k], 1, 'resultado')]) for k in K4],
                        40, 'Media de las encuestas y resultado por partido', W=400, ml=60),
                 FUENTE_E, [(NOM[k], COLS[k]) for k in K4],
                 (['Partido', 'Media de las encuestas', 'Mediana', 'Resultado', 'Diferencia'],
                  [[NOM[k], p(MEDIA[k]), p(MEDIANA[k]), p(RP[k]), pt(MEDIA[k] - RP[k])] for k in K4]))

# Dispersión: error en Vox (x) frente a error en la ventaja del PP sobre el PSOE (y), una bola por empresa
POP = {'disp': {}, 'mapa': {}, 'e20': {}}


def dispersion(pts, etiqueta, xl, yl, W=400, H=330):
    xs = [a for _, a, _ in pts]; ys = [b for _, _, b in pts]
    x0, x1 = min(-1, math.floor(min(xs))), max(1, math.ceil(max(xs)))
    y0, y1 = min(-1, math.floor(min(ys))), max(1, math.ceil(max(ys)))
    ml, mb, mt, mr = 38, 36, 10, 10
    X = lambda v: ml + (v - x0) / (x1 - x0) * (W - ml - mr)
    Y = lambda v: mt + (y1 - v) / (y1 - y0) * (H - mt - mb)
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(etiqueta)}">']
    for v in range(x0, x1 + 1):
        o.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{mt}" y2="{H - mb}" stroke="var(--grid)"/><text x="{X(v):.1f}" y="{H - mb + 14}" text-anchor="middle">{ent(v)}</text>')
    for v in range(y0, y1 + 1, 2 if y1 - y0 > 10 else 1):
        o.append(f'<line x1="{ml}" x2="{W - mr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--grid)"/><text x="{ml - 5}" y="{Y(v) + 4:.1f}" text-anchor="end">{ent(v)}</text>')
    o.append(f'<line x1="{X(0):.1f}" x2="{X(0):.1f}" y1="{mt}" y2="{H - mb}" stroke="var(--fg)" stroke-width="1.2"/>'
             f'<line x1="{ml}" x2="{W - mr}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="var(--fg)" stroke-width="1.2"/>')
    o.append(f'<text x="{W - mr}" y="{H - 4}" text-anchor="end" class="lab">{esc(xl)}</text>'
             f'<text x="{X(0) + 6:.1f}" y="{mt + 12}" class="lab">{esc(yl)}</text>')
    for nom, a, b in pts:
        dest = nom in (MEJOR['nom'], 'CIS', PEOR['nom'], 'SW Demoscopia', 'Cluster17', 'Hamalgama Métrica')
        o.append(f'<circle data-k="{esc(nom)}" cx="{X(a):.1f}" cy="{Y(b):.1f}" r="{7 if dest else 5.5}" fill="{"var(--acc)" if nom == MEJOR["nom"] else "var(--vox)"}" '
                 f'fill-opacity=".75" stroke="var(--bg)"/>')
        if dest:
            der = X(a) > W * .62
            o.append(f'<text x="{X(a) + (-9 if der else 9):.1f}" y="{Y(b) + (-10 if nom == MEJOR["nom"] else 4):.1f}"{' text-anchor="end"' if der else ''} class="lab" style="font-size:12px">{esc(nom.replace(" Métrica", ""))}</text>')
    o.append('</svg>')
    return ''.join(o)


for c in CONVOTO:
    POP['disp'][c['nom']] = (f'<b>{esc(c["nom"])}</b>{" · " + esc(c["medio"]) if c["medio"] else ""}<br>Vox {p(c["vo"]["VOX"])} % (sacó {p(RP["VOX"])}): {pt(c["err"]["VOX"])}<br>'
                             f'Ventaja PP-PSOE {pt(c["vo"]["PP"] - c["vo"]["PSOE"])} (real {pt(GAP)}): {pt(c["gap"])}<br>Error medio {p2(c["eam"])} · puesto {POS[c["nom"]]} de {N_V}')
g_disp = figura('El error que compartieron casi todas: Vox de más',
                'Cada bola es una empresa: a la derecha del cero, le dio a Vox más de lo que sacó; arriba, exageró la ventaja del PP sobre el PSOE, y abajo, la quedó corta. En puntos',
                f'<div data-pop="disp">{dispersion([(c["nom"], c["err"]["VOX"], c["gap"]) for c in CONVOTO], "Error en Vox y en la ventaja del PP", "Error en Vox", "Error en la ventaja del PP")}</div>',
                FUENTE_E + ' Toca o pasa por encima de cada bola para ver la empresa.', None,
                (['Empresa', 'Error en Vox', 'Error en la ventaja del PP'], [[c['nom'], pt(c['err']['VOX']), pt(c['gap'])] for c in sorted(CONVOTO, key=lambda c: c['err']['VOX'])]))

g_ppvox = figura(f'{w(MAYORIA).capitalize()} de {w(N_E)} empresas dieron mayoría absoluta al PP y Vox; sacaron {PPVOX}',
                 f'Escaños de PP y Vox en la última encuesta de cada empresa (punto medio de la horquilla); la línea, los {PPVOX} que sacaron, sin los {UPN} de UPN-PP',
                 barras([(c['nom'], c['ppvox'], COL['VOX'] if c['ppvox'] >= 176 else 'var(--otros)', c['ppvox_txt']) for c in sorted(CONESC, key=lambda c: -c['ppvox'])],
                        220, 'Escaños de PP y Vox por encuestadora', W=400, ml=134, alto=22, linea=(PPVOX, f'Resultado: {PPVOX}'), separar=True),
                 FUENTE_E + ' En gris, las que no les daban los 176 de la mayoría absoluta.', None,
                 (['Empresa', 'PP', 'PSOE', 'Vox', 'Sumar', 'PP + Vox', 'Error en escaños'],
                  [[c['nom']] + ['-'.join(str(v) for v in sorted(set(c['es'][k]))) for k in K4] + [c['ppvox_txt'], n(c['eesc'], 1 if c['eesc'] % 1 else 0)] for c in CONESC]
                  + [['Resultado', f"{RE['PP']} (+{UPN} UPN-PP)", str(RE['PSOE']), str(RE['VOX']), str(RE['SUMAR']), str(PPVOX), '']]))

g_esc = figura(f'En escaños, la que menos falló fue {MEJOR_E["nom"]}',
               'Suma de los escaños que cada empresa dio de más o de menos a PP, PSOE, Vox y Sumar (punto medio de la horquilla)',
               barras([(c['nom'], c['eesc'], 'var(--acc)' if c is MEJOR_E else 'var(--otros)', n(c['eesc'], 1 if c['eesc'] % 1 else 0)) for c in CONESC],
                      max(c['eesc'] for c in CONESC) + 5, 'Error en escaños por encuestadora', W=400, ml=134, alto=22, separar=True),
               FUENTE_E, None, None)

g_hist = figura(f'Las encuestas fallaron menos que en 2023',
                'Error medio de la media de las últimas encuestas con PP, PSOE y Vox, en puntos, en las tres últimas generales',
                barras([('Noviembre de 2019', EAM19_MEDIA, 'var(--otros)', p(EAM19_MEDIA)), ('Julio de 2023', sum(abs(G.M23[k] - G.RES23[k]) for k in ('PP', 'PSOE', 'VOX')) / 3, 'var(--otros)', None),
                        ('Noviembre de 2026', EAM26_MEDIA3, 'var(--acc)', p(EAM26_MEDIA3))], 3, 'Error de la media de encuestas en 2019, 2023 y 2026', W=400, ml=130, fmt=p),
                'Fuente: encuestas recopiladas por Electográfica (2019 y 2023, la última de cada empresa en las dos semanas antes de la veda) y /encuestas/ (2026); '
                'Interior: resultados de 2019 y 2023 con voto exterior y escrutinio provisional de 2026, sin él. Cálculo propio.', None, None)

# Mapa
for k, (real, mv, dif, lo, hi, nombre, escp) in VOXP.items():
    POPM = POP['mapa']
    POPM[k] = (f'<b>{esc(nombre)}</b><br>Vox: {p(real)} %<br>Media de encuestas repartida: {p(mv)} % ({p(lo)}-{p(hi)})<br>Diferencia: {pt(dif)} puntos'
               + (f'<br>Escrutado: {n(escp, 1)} %' if escp < 99.5 else ''))
MAXD = max(abs(v[2]) for k, v in VOXP.items() if k not in ('51', '52'))
colm = {k: ('var(--vox)' if v[2] < 0 else 'var(--fg)') for k, v in VOXP.items()}
opm = {k: round(min(1, .12 + .88 * abs(v[2]) / MAXD), 2) for k, v in VOXP.items()}
g_mapa = figura(f'Vox sacó menos de lo que le daban las encuestas en {DEBAJO} de las 52 provincias',
                'Voto de Vox el 29N menos el que le daba en cada provincia la media de encuestas repartida por el modelo de mapaelectoral.es (23-11). '
                'En verde, sacó menos; en oscuro, más. Cuanto más intenso, mayor la diferencia',
                f'<div data-pop="mapa">{mapa_provincias(colm, {}, "Diferencia entre el voto de Vox y lo previsto por provincia", opacidad=opm, claves=True)}</div>',
                f'Fuente: escrutinio provisional de Interior ({CORTE}) y modelo de <a href="{BASE}encuestas/">mapaelectoral.es/encuestas</a> '
                '(versión del 23-11-2026 a las 23.43, la última antes de la veda), que reparte la media nacional por provincias desde el voto de 2023. '
                'Toca o pasa por encima de cada provincia para ver sus cifras.',
                [('Vox sacó menos de lo previsto', 'var(--vox)'), ('Vox sacó más', 'var(--fg)')],
                (['Provincia', 'Vox (resultado)', 'Previsto', 'Diferencia'], [[VOXP[k][5], p(VOXP[k][0]), p(VOXP[k][1]), pt(VOXP[k][2])] for k in PEN]))

# 20.00
CERCA20 = min(E20, key=lambda x: abs(x['ppvox'] - PPVOX))   # por punto medio de la horquilla, como el gráfico (repaso del 30-11)
DIST20 = abs(CERCA20['ppvox'] - PPVOX)
g_20 = figura(f'A las 20.00, la de {CERCA20["nom"]} fue la que más se acercó a los escaños de PP y Vox: se quedó a {n(DIST20, 0 if DIST20 == int(DIST20) else 1)}',
              f'Escaños de PP y Vox en las encuestas publicadas a las 20.00 del 29N (punto medio de la horquilla); la línea, los {PPVOX} que sacaron',
              barras([(f"{x['nom']} ({x['medio']})", x['ppvox'], COL['VOX'] if x['ppvox'] >= 176 else 'var(--otros)', x['ppvox_txt']) for x in sorted(E20, key=lambda x: -x['ppvox'])],
                     220, 'Escaños de PP y Vox a las 20.00', W=400, ml=170, alto=24, linea=(PPVOX, f'Resultado: {PPVOX}'), separar=True),
              'Fuente: cada medio, con su enlace en el texto; escrutinio provisional de Interior. Sin los escaños de UPN-PP. Cálculo propio.', None,
              (['Encuesta', 'Campo', 'PP', 'PSOE', 'Vox', 'Sumar', 'Error medio en voto'],
               [[f"{x['nom']} ({x['medio']})", x['campo']] + [p(x['voto'][k]) if k in x['voto'] else '–' for k in K4]
                + [p2(x['eam']) if len(x['ks']) == 4 else (p2(x['eam3']) + ' (sin Sumar)' if x['eam3'] is not None else '–')] for x in E20]))
SW20 = next(x for x in E20 if x['nom'] == 'SW Demoscopia'); GE20 = next(x for x in E20 if x['nom'] == 'GESOP'); SO20 = next(x for x in E20 if x['nom'] == 'SocioMétrica')
_v23 = {c['nom']: c['vo']['VOX'] for c in CONVOTO}
_baj = [x for x in E20 if x['voto']['VOX'] < _v23[x['nom']] - 0.05]
_igu = [x for x in E20 if abs(x['voto']['VOX'] - _v23[x['nom']]) <= 0.05]
assert len(_baj) == 3 and [x['nom'] for x in _igu] == ['SW Demoscopia']
BAJAN20 = (f'Tres de las cuatro rebajaron a Vox frente a su propia encuesta del 23 de noviembre: '
           + ', '.join(f"{x['nom']}, del {p(_v23[x['nom']])} % al {p(x['voto']['VOX'])} %" for x in _baj[:-1])
           + f" y {_baj[-1]['nom']}, del {p(_v23[_baj[-1]['nom']])} % al {p(_baj[-1]['voto']['VOX'])} %. SW Demoscopia lo dejó igual, en el {p(_igu[0]['voto']['VOX'])} %")
TEXTO_20 = f'''<p data-tipo="contexto">A las 20.00, al cerrar los colegios, varios medios publicaron encuestas que habían seguido haciendo durante la veda. La ley impide publicarlas en los cinco días anteriores a la votación, no hacerlas. No son sondeos a pie de urna, de los que se hacen a la salida de los colegios: su trabajo de campo acabó, como tarde, el sábado 28. La de Sigma Dos para RTVE, por ejemplo, se hizo por teléfono; el 62 % de las entrevistas, del 20 al 28 de noviembre.</p>
<p data-tipo="dato">La que más se acercó fue la de Sigma Dos para RTVE y las televisiones autonómicas de la FORTA, con {S20["campo"]}, según <a href="{S20["url"]}">la ficha técnica que publicó RTVE</a>: el PP, el {p(S20["voto"]["PP"])} %; el PSOE, el {p(S20["voto"]["PSOE"])} %; Vox, el {p(S20["voto"]["VOX"])} %, y el espacio de Sumar, el {p(S20["voto"]["SUMAR"])} % ({S20["voto_nota"]}). Su error medio, {p2(S20["eam"])} puntos, es menor que el de cualquier encuesta publicada antes de la veda. En escaños, en cambio, se quedó corta con Vox ({S20["vox"][0]}-{S20["vox"][1]}, sacó {RE["VOX"]}) y larga con el PSOE ({S20["psoe"][0]}-{S20["psoe"][1]}, sacó {RE["PSOE"]}), y dejó a PP y Vox en {S20["ppvox_txt"]}, en el borde de la mayoría absoluta.</p>
<p data-tipo="dato"><a href="{SO20["url"]}">SocioMétrica, para El Español</a>, daba al PP el {p(SO20["voto"]["PP"])} % y a Vox el {p(SO20["voto"]["VOX"])} %, y {SO20["ppvox_txt"]} escaños a los dos. GESOP, para El Periódico, según Público y El Español, el {p(GE20["voto"]["PP"])} % al PP, el {p(GE20["voto"]["PSOE"])} % al PSOE y el {p(GE20["voto"]["VOX"])} % a Vox: con esos tres partidos, {p2(GE20["eam3"])} puntos de error medio. SW Demoscopia, para La Séptima, siguió dando ganador al PSOE, con el {p(SW20["voto"]["PSOE"])} % frente al {p(SW20["voto"]["PP"])} % del PP, según <a href="{SW20["url"]}">elDiario.es</a>, y {SW20["ppvox_txt"]} escaños a PP y Vox.</p>
<p data-tipo="dato">{BAJAN20}. Si el voto de Vox bajó en la última semana, eso explicaría una parte del error de las encuestas publicadas antes de la veda: no se equivocaron tanto como se quedaron viejas. Es una hipótesis, no una prueba: las encuestas de las 20.00 tampoco son las mismas que las del día 23. 40dB, para El País y la SER, y NC Report, para La Razón, también publicaron estimaciones a las 20.00, pero no he podido comprobar sus cifras en el medio y las que circulan no coinciden entre sí.</p>
'''

# --- Citas ---
C = json.load(open(D_ / 'acierto_encuestas_29n_citas.json'))['citas']
cita = lambda i: (f'<blockquote class="cita"><p>«{esc(C[i]["texto"])}»</p><footer>{esc(C[i]["quien"])}, {esc(C[i]["cargo"])}. '
                  f'<a href="{esc(C[i]["url"])}">{esc(C[i]["donde"])}</a></footer></blockquote>\n')
CI = {c['id']: i for i, c in enumerate(C)}
q = lambda k: cita(CI[k]) if k in CI else ''

_sc = [c for c in CONVOTO if c['nom'] != 'CIS']
CORR_PSOE = st.correlation([c['err']['VOX'] for c in _sc], [c['err']['PSOE'] for c in _sc])
CORR_PP = st.correlation([c['err']['VOX'] for c in _sc], [c['err']['PP'] for c in _sc])
assert CORR_PSOE < -0.6 and abs(CORR_PP) < 0.3, (CORR_PSOE, CORR_PP)
HAM = next(c for c in CONVOTO if c['nom'] == 'Hamalgama Métrica'); YOU = next(c for c in CONVOTO if c['nom'] == 'YouGov')
SINMAY = [c for c in CONESC if c['ppvox'] < 176]
# --- Texto ---
EMPATE12 = (f'empatadas con {p2(CONVOTO[1]["eam"])} puntos' if p2(CONVOTO[1]['eam']) == p2(CONVOTO[2]['eam'])
            else f'con {p2(CONVOTO[1]["eam"])} y {p2(CONVOTO[2]["eam"])} puntos')
DOS = SEGUNDO['nom']
TITULO = f'Elecciones generales: {MEJOR["nom"]} fue la encuestadora que más acertó el 29N'
DEK = (f'Con el {n(ESCRUTADO, 2)} % escrutado, la última encuesta de {MEJOR["nom"]} para Prensa Ibérica se equivocó de media en {p2(MEJOR["eam"])} puntos con PP, PSOE, Vox y Sumar. '
       f'Casi todas fallaron en lo mismo: {VOX_ARRIBA} de {N_V} dieron a Vox más del {p(RP["VOX"])} % que sacó. El CIS fue el que más se alejó.')
assert MEJOR['medio'] == 'Prensa Ibérica' and len(SINMAY) == 1

resumen = f'''<div class="resumen"><b>En resumen</b><ul>
<li>{MEJOR["nom"]} (Prensa Ibérica) fue la más precisa en votos: {p2(MEJOR["eam"])} puntos de error medio. Le siguen {CONVOTO[1]["nom"]} y {CONVOTO[2]["nom"]}, {EMPATE12}.</li>
<li>El fallo común fue Vox: la media de las encuestas le daba el {p(MEDIA["VOX"])} % y sacó el {p(RP["VOX"])} %. {VOX_ARRIBA} de {N_V} empresas le dieron más.</li>
<li>En escaños, casi todas acertaron la mayoría absoluta de PP y Vox, pero se la dieron más amplia: {PPVOX_ARRIBA} de {N_E} les dieron más de los {PPVOX} que sacaron.</li>
<li>El CIS, con el PSOE 9,7 puntos por delante del PP, se equivocó de media en {p2(CIS["eam"])} puntos: el peor de las {N_V}.</li>
<li>Las encuestas fallaron menos que en 2023: el error de su media con PP, PSOE y Vox bajó de {p(sum(abs(G.M23[k] - G.RES23[k]) for k in ("PP", "PSOE", "VOX")) / 3)} a {p(EAM26_MEDIA3)} puntos.</li>
</ul></div>
'''
assert round(CIS['vo']['PSOE'] - CIS['vo']['PP'], 1) == 9.7

cuerpo = f'''{resumen}
{q("michavila")}
<p data-tipo="contexto">Durante cinco días no se pudo publicar ninguna encuesta. La <a href="{LOREG}">ley electoral</a> lo prohíbe desde el martes 24, así que las últimas que vieron los votantes salieron el lunes 23 y el fin de semana anterior. Con el escrutinio casi terminado, ya se puede comprobar cuál se acercó más. Para hacerlo he tomado la última encuesta nacional de cada empresa publicada hasta el 23 de noviembre, las {N_V + len(TRES) + 1} que recogía <a href="{BASE}encuestas/">la página de encuestas</a> antes de la veda, y las he comparado con el escrutinio provisional de Interior: el {n(ESCRUTADO, 2)} % del voto, a las {CORTE}.</p>
<p data-tipo="contexto">La medida es la de siempre en estos casos: el error absoluto medio. Para cada encuesta, la diferencia en puntos entre lo que daba y lo que sacaron el PP, el PSOE, Vox y el espacio de Sumar, sin signo, y la media de las cuatro. Una encuesta que da al PP dos puntos de más y al PSOE dos de menos tiene un error medio de un punto. En el voto de Sumar sumo, como en la página de encuestas, Frente Amplio, sus confluencias, Compromís y la Unidad del Pueblo Canario: {p(RP["SUMAR"])} % entre todas.</p>

<h2>{MEJOR["nom"]}, primera; {DOS}, segunda</h2>
<p data-tipo="dato">La última encuesta de <a href="{MEJOR["url"]}">{MEJOR["nom"]} para Prensa Ibérica</a>, publicada el 23 de noviembre, daba al PP el {p(MEJOR["vo"]["PP"])} %, al PSOE el {p(MEJOR["vo"]["PSOE"])} %, a Vox el {p(MEJOR["vo"]["VOX"])} % y a Sumar el {p(MEJOR["vo"]["SUMAR"])} %. El PP sacó el {p(RP["PP"])} %, el PSOE el {p(RP["PSOE"])} %, Vox el {p(RP["VOX"])} % y Sumar el {p(RP["SUMAR"])} %. Su error medio fue de {p2(MEJOR["eam"])} puntos, y la ventaja del PP sobre el PSOE que daba, {p(MEJOR["vo"]["PP"] - MEJOR["vo"]["PSOE"])} puntos, se quedó a {p(abs(MEJOR["gap"]))} de la real, {p(GAP)}.</p>
<p data-tipo="dato">Detrás quedaron {CONVOTO[1]["nom"]} ({CONVOTO[1]["medio"]}) y {CONVOTO[2]["nom"]} ({CONVOTO[2]["medio"]}), {EMPATE12}, y {CONVOTO[3]["nom"]} ({CONVOTO[3]["medio"]}), con {p2(CONVOTO[3]["eam"])}. {w(MEN1).capitalize()} de las {N_V} empresas se quedaron por debajo de un punto de error medio. En el otro extremo, el CIS ({p2(CIS["eam"])} puntos), YouGov para Ara ({p2(next(c for c in CONVOTO if c["nom"] == "YouGov")["eam"])}), cuya última encuesta era del 14 de noviembre, y Public First para POLITICO ({p2(next(c for c in CONVOTO if c["nom"] == "Public First")["eam"])}).</p>
{g_rank}
{q("llaneras_error")}
<p data-tipo="contexto">Una encuesta no es una predicción del resultado, sino una foto de la intención de voto cuando se hizo. Las del 23 de noviembre estaban hechas, casi todas, en los siete días anteriores; entre el final del trabajo de campo y la votación pasaron entre seis y trece días. Una parte de la diferencia es lo que cambió en ese tiempo, y no hay manera de separarla del error de la encuesta.</p>

<h2>El fallo de casi todas: Vox</h2>
<p data-tipo="dato">La media de las {N_V} encuestas acertó al PSOE ({p(MEDIA["PSOE"])} % frente a {p(RP["PSOE"])} %) y a Sumar ({p(MEDIA["SUMAR"])} % frente a {p(RP["SUMAR"])} %), y se quedó corta con el PP ({p(MEDIA["PP"])} % frente a {p(RP["PP"])} %). Donde más falló fue con Vox: le daba el {p(MEDIA["VOX"])} % y sacó el {p(RP["VOX"])} %, {p(MEDIA["VOX"] - RP["VOX"])} puntos menos. Solo {w(N_V - VOX_ARRIBA)} de las {N_V} le dieron menos de lo que sacó. Y {w(PP_ABAJO)} de las {N_V} se quedaron cortas con el PP.</p>
{g_media}
<p data-tipo="dato">El exceso de Vox salió, sobre todo, del PSOE. Sin contar el CIS, las empresas que más le dieron a Vox fueron también las que menos le dieron al PSOE (la correlación entre los dos errores es de {('−' if CORR_PSOE < 0 else '') + n(abs(CORR_PSOE), 2)}; con el PP, de solo {('−' if CORR_PP < 0 else '') + n(abs(CORR_PP), 2)}). Hamalgama Métrica, para Vozpópuli, le daba a Vox el {p(HAM["vo"]["VOX"])} % y al PSOE el {p(HAM["vo"]["PSOE"])} %; YouGov, para Ara, el {p(YOU["vo"]["VOX"])} % y el {p(YOU["vo"]["PSOE"])} %. En el gráfico, cada empresa está donde la sitúan sus dos errores: el de Vox y el de la ventaja del PP sobre el PSOE.</p>
{g_disp}
<p data-tipo="dato">El error con la distancia entre los dos grandes partió a las empresas en dos grupos. {w(len(PSOE_DELANTE)).capitalize()} daban al PSOE por delante del PP: {", ".join(PSOE_DELANTE[:-1])} y {PSOE_DELANTE[-1]}. El PP ganó por {p(GAP)} puntos. El resto le daban ventaja al PP, y {w(sum(1 for c in CONVOTO if abs(c["gap"]) <= 1))} acertaron la distancia con menos de un punto de error.</p>
<p data-tipo="dato">Que las encuestas le dieran de más no quiere decir que a Vox le fuera mal: pasó de 33 a {RE["VOX"]} escaños{", los mismos que en noviembre de 2019, su mejor resultado" if RE["VOX"] == 52 else ""}.</p>
{q("abascal")}

<h2>En escaños: la mayoría absoluta, sí; tan amplia, no</h2>
<p data-tipo="dato">PP y Vox suman {PPVOX} diputados, {w(PPVOX - 176)} por encima de los 176 de la mayoría absoluta, más los {UPN} de UPN-PP en Navarra. {w(MAYORIA).capitalize()} de las {N_E} empresas que publicaron escaños se la daban, pero casi todas más amplia: {PPVOX_ARRIBA} les dieron más de {PPVOX}. La que más se acercó fue {PPVOX_CERCA["nom"]}, con {PPVOX_CERCA["ppvox_txt"]}. {"La única que no les daba mayoría fue " + SINMAY[0]["nom"] + ", para " + SINMAY[0]["medio"] + ", con " + SINMAY[0]["ppvox_txt"] + " en su horquilla." if len(SINMAY) == 1 else ""}</p>
{g_ppvox}
<p data-tipo="dato">El exceso viene, otra vez, de Vox. Sacó {RE["VOX"]} escaños y {w(VOX_ESC_ARRIBA)} de las {N_E} empresas le daban más; la media, {n(st.mean(c["mid"]["VOX"] for c in CONESC), 0)}. Con los escaños de PP, PSOE, Vox y Sumar, la que menos se equivocó fue {MEJOR_E["nom"]} ({MEJOR_E["medio"]}), con {n(MEJOR_E["eesc"], 1 if MEJOR_E["eesc"] % 1 else 0)} escaños de diferencia en total, seguida de {CONESC[1]["nom"]} ({n(CONESC[1]["eesc"], 1 if CONESC[1]["eesc"] % 1 else 0)}) y {CONESC[2]["nom"]} ({n(CONESC[2]["eesc"], 1 if CONESC[2]["eesc"] % 1 else 0)}). {MEJOR["nom"]}, la más precisa en votos, fue la {next(i for i, c in enumerate(CONESC) if c is MEJOR) + 1}.ª en escaños: le dio al PP {MEJOR["es"]["PP"][0]}-{MEJOR["es"]["PP"][1]} y a Vox {MEJOR["es"]["VOX"][0]}-{MEJOR["es"]["VOX"][1]}.</p>
{g_esc}
<p data-tipo="contexto">Que una empresa acierte en votos y no en escaños no es una contradicción. Los escaños se reparten provincia a provincia con la ley d'Hondt, y en muchas provincias el último diputado se decide por unos cientos de votos: una décima de más para Vox en la encuesta puede darle un escaño en cinco o seis provincias a la vez. Por eso el voto es la medida más limpia de la calidad de una encuesta, y los escaños, la que más mira el lector.</p>
{q("martin")}

<h2>A las 20.00</h2>
{q("ramon")}
{TEXTO_20}
{g_20}
{q("barbet")}
{q("pavia")}

<h2>Dónde se quedó corto Vox</h2>
<p data-tipo="dato">La media de las encuestas no dice nada de cada provincia, pero el modelo de esta web la repartía provincia a provincia desde el voto de 2023. Con ese reparto, Vox sacó menos de lo que le tocaba en {DEBAJO} de las 52 provincias. Las mayores diferencias fueron en Ceuta y Melilla, donde se le daba el {p(VOXP["51"][1])} % y el {p(VOXP["52"][1])} % y sacó el {p(VOXP["51"][0])} % y el {p(VOXP["52"][0])} %, y en {NP(PEN[2])} ({pt(VOXP[PEN[2]][2])} puntos), {NP(PEN[3])} ({pt(VOXP[PEN[3]][2])}), {NP(PEN[4])} ({pt(VOXP[PEN[4]][2])}) y {NP(PEN[5])} ({pt(VOXP[PEN[5]][2])}).</p>
<p data-tipo="dato">La excepción fue Andalucía: Vox sacó más de lo previsto en {w(AND_ARRIBA)} de sus ocho provincias, con Huelva ({pt(VOXP["21"][2])}), Málaga ({pt(VOXP["29"][2])}) y Cádiz ({pt(VOXP["11"][2])}) a la cabeza. Fuera de ella, solo en La Rioja ({pt(VOXP["26"][2])}), Santa Cruz de Tenerife, Girona y A Coruña. En {w(len(FUERA_ABAJO))} provincias, su voto quedó por debajo de la horquilla que daba el modelo.</p>
{g_mapa}
<p data-tipo="contexto">Este reparto es mío, no de las empresas, y tiene sus propios límites: supone que cada partido sube o baja en cada provincia en la misma proporción que en toda España, y no lo hizo. Sirve para ver dónde estuvo el fallo, no para medir a las encuestadoras.</p>

<h2>El CIS, el más lejano</h2>
<p data-tipo="dato">El <a href="{CIS["url"]}">último barómetro del CIS</a>, publicado el 23 de noviembre, daba al PSOE el {p(CIS["vo"]["PSOE"])} % y al PP el {p(CIS["vo"]["PP"])} %: {p(CIS["vo"]["PSOE"] - CIS["vo"]["PP"])} puntos de ventaja socialista en unas elecciones que el PP ganó por {p(GAP)}. Se equivocó en {pt(CIS["err"]["PP"])} puntos con el PP y en {pt(CIS["err"]["PSOE"])} con el PSOE. Su error medio, {p2(CIS["eam"])} puntos, fue el mayor de las {N_V} empresas. Con Vox, en cambio, se acercó más que la media: le dio el {p(CIS["vo"]["VOX"])} %. Su preelectoral, el estudio 3584 del 12 de noviembre, daba al PSOE el {p(CIS84["PSOE"])} %, al PP el {p(CIS84["PP"])} % y a Vox el {p(CIS84["VOX"])} %: con esos tres partidos, {p2(CIS84_EAM)} puntos de error medio, frente a {p2(sum(abs(CIS["err"][k]) for k in K4[:3]) / 3)} del barómetro.</p>
{q("llaneras_cis")}
{q("pp_cis")}
<p data-tipo="contexto">Una de las críticas al CIS es de método: según las empresas privadas, no ajusta su muestra con lo que cada entrevistado dice que votó en las elecciones anteriores, como hacen ellas.</p>
{q("silva")}

<h2>Mejor que en 2023</h2>
<p data-tipo="dato">En julio de 2023, la media de las 21 últimas encuestas se equivocó de media en {p(sum(abs(G.M23[k] - G.RES23[k]) for k in ("PP", "PSOE", "VOX")) / 3)} puntos con PP, PSOE y Vox; su mayor fallo fue el PSOE, al que le dieron 3,3 puntos menos. En noviembre de 2019, en {p(EAM19_MEDIA)}, con Vox por debajo. Esta vez, con los mismos tres partidos, en {p(EAM26_MEDIA3)}. La empresa típica también acertó más: la mediana del error medio con los cuatro partidos fue de {p(EAM26_EMP)} puntos, frente a {p(EAM23_EMP)} en 2023. De las {len(AMBAS)} empresas que publicaron encuesta en las dos elecciones, {w(MEJORAN)} redujeron su error.</p>
{g_hist}
<p data-tipo="contexto">La comparación tiene una salvedad: el resultado de 2023 incluye el voto de los residentes en el extranjero y el de 2026 todavía no. En 2023 votaron desde el extranjero {n(CERA23)} personas, menos del 1 % de los votantes, y su voto no basta para cambiar el orden de las empresas.</p>
{q("sancho")}

<h2>Y la media de esta web</h2>
<p data-tipo="dato">El modelo de <a href="{BASE}encuestas/">mapaelectoral.es/encuestas</a>, que pondera todas las encuestas, daba el 23 de noviembre al PP el {p(MODV["PP"])} %, al PSOE el {p(MODV["PSOE"])} %, a Vox el {p(MODV["VOX"])} % y a Sumar el {p(MODV["SUMAR"])} %. Su error medio fue de {p2(MOD_EAM)} puntos: habría quedado {MOD_POS}.º entre las {N_V} empresas. En escaños, su reparto central daba {MOD_ESC["PP"]} al PP, {MOD_ESC["PSOE"]} al PSOE, {MOD_ESC["VOX"]} a Vox y {MOD_ESC["SUMAR"]} a Sumar, y {n(MOD_PPVOX[2])} a PP y Vox juntos, con una horquilla del 80 % de {n(MOD_PPVOX[1])} a {n(MOD_PPVOX[3])}. Sacaron {PPVOX}: dentro de la horquilla, pero por debajo del centro, por lo mismo que las encuestas: le daba a Vox {MOD_ESC["VOX"] - RE["VOX"]} escaños de más.</p>

<h2>Cómo lo he calculado</h2>
<p data-tipo="contexto">Encuestas: la última nacional de cada empresa publicada hasta el 23 de noviembre, con el voto en porcentaje del voto válido, como en la página de encuestas, y con el enlace a su medio en la tabla de cada gráfico. Las de Infortécnica (La Región) y EM-Analytics (Electomanía) no están en nuestra base de encuestas: sus cifras son las que publicó cada medio, enlazado en la tabla. Se quedan fuera del ranking de voto Infortécnica, que solo publicó escaños, y Convergent Opinion, que no dio el voto de Sumar (con PP, PSOE y Vox, su error medio fue de {p2(TRES[0]["eam"])} puntos). El CIS no publica escaños.</p>
<p data-tipo="contexto">El orden no depende de la medida. Con solo PP, PSOE y Vox, sin el voto de Sumar, que cada empresa agrupa a su manera, {EAM3[0]["nom"]} sigue primera y {EAM3[1]["nom"]} pasa a segunda. Con el error cuadrático medio, que castiga más los fallos grandes, el primero es {RMSE[0]["nom"]} y le siguen {RMSE[1]["nom"]} y {RMSE[2]["nom"]}.</p>
<p data-tipo="contexto">Resultado: escrutinio provisional de Interior, al {n(ESCRUTADO, 2)} %, con los votos de PP, PSOE, Vox y el espacio de Sumar sobre el voto válido ({n(VAL)} votos, candidaturas y blancos). No incluye el voto de los residentes en el extranjero, que se cuenta el viernes 4 de diciembre. Escaños: los del escrutinio provisional; los de UPN-PP en Navarra no van al PP, salvo en el error de escaños, donde doy por bueno cualquier punto entre {RE["PP"]} y {RE["PP"] + UPN} porque unas empresas los suman y otras no. Con horquilla, cuento el punto medio.</p>
'''

preguntas = [
    ('¿Qué encuesta acertó más en las elecciones generales del 29N?',
     f'En votos, la última de {MEJOR["nom"]} para Prensa Ibérica, del 23 de noviembre: se equivocó de media en {p2(MEJOR["eam"])} puntos con PP, PSOE, Vox y Sumar. '
     f'En escaños, {MEJOR_E["nom"]} ({MEJOR_E["medio"]}). Con el {n(ESCRUTADO, 2)} % escrutado y sin el voto exterior.'),
    ('¿En qué fallaron las encuestas del 29N?',
     f'Sobre todo con Vox: la media le daba el {p(MEDIA["VOX"])} % y sacó el {p(RP["VOX"])} %. {VOX_ARRIBA} de {N_V} empresas le dieron más. '
     f'En escaños, casi todas acertaron la mayoría absoluta de PP y Vox, pero más amplia que los {PPVOX} que sacaron.'),
    ('¿Cuánto falló el CIS?',
     f'Su último barómetro antes de la veda daba al PSOE el {p(CIS["vo"]["PSOE"])} % y al PP el {p(CIS["vo"]["PP"])} %. Sacaron el {p(RP["PSOE"])} % y el {p(RP["PP"])} %. '
     f'Su error medio, {p2(CIS["eam"])} puntos, fue el mayor de las {N_V} empresas.'),
]
enlaces = (f'{L("encuestas-fallos-elecciones-espana-29n", "Cuánto fallan las encuestas en España")} · '
           f'{L("encuestas-error-2023-2019-29n", "Las encuestas de 2023 y 2019")} · '
           f'{L("sondeos-pie-de-urna-elecciones-generales-29n", "Sondeos a pie de urna")} · '
           f'<a href="{RESULTADOS}">Resultados de las elecciones generales 2026</a>')
foot = ('Datos: encuestas publicadas por cada empresa y medio hasta el 23-11-2026 (recogidas en mapaelectoral.es/encuestas, con su enlace original); '
        'estimaciones de la noche del 29N, de cada medio; Ministerio del Interior, escrutinio provisional del 29N (sin voto exterior) y resultados oficiales de 2019 y 2023. '
        'Cálculo: acierto_encuestas_29n.py, en actualidad/src/resumenes.')
D = {'POP': POP, 'ESCRUTADO': ESCRUTADO, 'VAL': VAL, 'RP': RP, 'RE': RE, 'UPN': UPN, 'PPVOX': PPVOX, 'GAP': GAP, 'MEDIA': MEDIA, 'MEDIANA': MEDIANA,
     'N_V': N_V, 'N_E': N_E, 'N_TOTAL': N_V + len(TRES) + 1, 'VOX_ARRIBA': VOX_ARRIBA, 'VOX_ABAJO': N_V - VOX_ARRIBA, 'PP_ABAJO': PP_ABAJO, 'MEN1': MEN1,
     'MAYORIA': MAYORIA, 'PPVOX_ARRIBA': PPVOX_ARRIBA, 'VOX_ESC_ARRIBA': VOX_ESC_ARRIBA, 'VOX_ESC_MEDIA': st.mean(c['mid']['VOX'] for c in CONESC),
     'GAP_1': sum(1 for c in CONVOTO if abs(c['gap']) <= 1), 'PSOE_DELANTE': len(PSOE_DELANTE), 'CORR_PSOE': CORR_PSOE, 'CORR_PP': CORR_PP,
     'C': {c['nom']: {'vo': c['vo'], 'es': c['es'], 'eam': c['eam'], 'err': c['err'], 'gap': c['gap'], 'gap_enc': (c['vo']['PP'] - c['vo']['PSOE']) if 'PSOE' in c['vo'] and 'PP' in c['vo'] else None,
                      'eesc': c.get('eesc'), 'ppvox': c.get('ppvox'), 'mid': c.get('mid'), 'pos_esc': next((i + 1 for i, x in enumerate(CONESC) if x is c), None)} for c in CASAS},
     'CIS84': CIS84, 'CIS84_EAM': CIS84_EAM, 'CIS_EAM3': sum(abs(CIS['err'][k]) for k in K4[:3]) / 3, 'CIS_VENTAJA': CIS['vo']['PSOE'] - CIS['vo']['PP'],
     'E20': {x['nom']: {k: x[k] for k in ('voto', 'pp', 'vox', 'psoe', 'eam', 'eam3', 'ppvox')} for x in E20}, 'S20_FALTAN': PPVOX - S20['pp'][1] - S20['vox'][1],
     'VOXP': {k: {'real': v[0], 'prev': v[1], 'dif': v[2], 'lo': v[3], 'hi': v[4], 'esc': v[6]} for k, v in VOXP.items()}, 'DEBAJO': DEBAJO,
     'FUERA_ABAJO': len(FUERA_ABAJO), 'AND_ARRIBA': AND_ARRIBA, 'MOD': MODV, 'MOD_EAM': MOD_EAM, 'MOD_POS': MOD_POS, 'MOD_ESC': MOD_ESC, 'MOD_PPVOX': MOD_PPVOX,
     'MOD_VOX_DE_MAS': MOD_ESC['VOX'] - RE['VOX'], 'EAM19': EAM19_MEDIA, 'EAM23_3': sum(abs(G.M23[k] - G.RES23[k]) for k in ('PP', 'PSOE', 'VOX')) / 3,
     'ERR23_PSOE': G.M23['PSOE'] - G.RES23['PSOE'], 'N23': len(G.U23), 'EAM26_3': EAM26_MEDIA3, 'EAM23_EMP': EAM23_EMP, 'EAM26_EMP': EAM26_EMP, 'AMBAS': len(AMBAS),
     'MEJORAN': MEJORAN, 'CERA23': CERA23, 'MAYORIA_SOBRA': PPVOX - 176, 'VOX_MEDIA_MENOS_REAL': MEDIA['VOX'] - RP['VOX'], 'TRES_EAM': TRES[0]['eam'], 'CERA_PCT_VAL23': CERA23 / G.VAL23 * 100}
pieza(SLUG, 'El acierto de las encuestas', TITULO, DEK, '30 de noviembre de 2026', cuerpo, preguntas, enlaces, foot,
      scripts=POP_ESTILO + '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';\n' + POP_JS + '</script>\n')
print(TITULO); print(DEK)
print('ranking', [(c['nom'], round(c['eam'], 2)) for c in CONVOTO])
print('escaños', [(c['nom'], c['eesc']) for c in CONESC][:6], 'mod', round(MOD_EAM, 2), MOD_POS, 'ambas', AMBAS, MEJORAN)
