"""La izquierda en el Consejo Europeo, de 1975 a la investidura de Feijóo: reportaje del 30-11-2026.

Encargo de Nacho (30-11-2026, 19.17): una pieza sobre un texto que circula en redes («Avec la défaite de Pedro Sánchez…»)
con contexto, datos, citas de medios internacionales y de la academia. Cada cifra de ese texto se ha comprobado:
- «Solo 2 de 27, Malta y Dinamarca, el 1,5 % de la población»: correcto cuando Feijóo sea investido (hoy son 3, con Sánchez en funciones).
- «En 2006 los socialdemócratas eran mayoría en el Consejo»: no. En 2006 eran entre 7 y 9 de 25. Fueron mayoría hasta diciembre de 2001.
- «La derecha, 12 de 27, el máximo en casi 15 años»: el PPE tendrá 12 con Feijóo, el máximo desde 2013 (salvo tres semanas de mayo de 2025).
- «28 % de las formaciones a la derecha de la derecha en los cinco países más poblados, récord desde 1945»: Le Grand Continent
  da 27,9 % (media ponderada por población, que aquí se recalcula) y lo llama récord de su serie; «desde la Segunda Guerra
  Mundial» lo dice de otra cifra, la del conjunto de la Unión.
- «2027: Francia, Italia, Grecia, Polonia, Estonia, Eslovaquia y Finlandia, 1 de cada 4 Estados y más del 40 % de la población»: correcto.
Datos: consejo_europeo_datos.py (cronología de miembros), europa_geo.py (contornos), Eurostat (población, tps00001),
resultados_29n.py (29N). Uso, desde la raíz: python3 actualidad/src/resumenes/izquierda_europa_29n.py
"""
import collections
import csv
import datetime as dt
import json
import pathlib

import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, barras, esc, figura, n, pieza

AQUI = pathlib.Path(__file__).parent
SLUG = 'izquierda-europa-consejo-europeo-29n'
A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)

# ---------------------------------------------------------------- fuentes
LGC27 = 'https://legrandcontinent.eu/fr/2026/11/27/une-defaite-de-sanchez-en-espagne-laisserait-seulement-deux-dirigeants-de-gauche-au-conseil-europeen/'
LGC30 = 'https://legrandcontinent.eu/fr/2026/11/30/lextreme-droite-atteint-un-niveau-record-dans-les-cinq-pays-les-plus-peuples-de-lunion/'
EURONEWS = 'https://www.euronews.com/2026/11/30/a-bad-day-a-big-loss-europes-socialists-in-mourning-over-sanchezs-defeat'
CNN = 'https://www.cnn.com/2026/11/30/europe/spain-right-wing-vox-peoples-party-europe-intl'
TIME = 'https://time.com/article/2026/11/30/spain-election-results-conservatives-pp-far-right-vox-sanchez-feijoo-abascal-explainer/'
PRINT = 'https://theprint.in/talk-point/pedro-sanchezs-loss-in-spain-doesnt-mean-europes-left-is-in-terminal-decline/3113636/'
APSR = 'https://doi.org/10.1017/S0003055420000234'
RIKSDAG = 'https://www.riksdagen.se/sv/dokument-och-lagar/dokument/omrostning/omrostning-provning-av-talmannens-forslag-till_he191130-1/'
SUECIA_WIKI = 'https://en.wikipedia.org/wiki/2026_Swedish_government_formation'
LITUANIA = 'https://www.euronews.com/2026/06/30/lithuanias-parliament-approves-sinkevicius-as-prime-minister'
DINAMARCA = 'https://www.internazionale.it/ultime-notizie-reuters/2026/06/01/denmark-s-frederiksen-secures-third-term-as-prime-minister'
MALTA = 'https://www.internazionale.it/ultime-notizie-reuters/2026/05/31/malta-s-labour-party-wins-record-fourth-term-in-parliamentary-election'
EUROSTAT = 'https://ec.europa.eu/eurostat/databrowser/view/tps00001/default/table'
WIKI_TL = 'https://en.wikipedia.org/wiki/Template:European_Council_Members_Timeline'
WIKI_2027 = 'https://en.wikipedia.org/wiki/2027_elections_in_the_European_Union'

# ---------------------------------------------------------------- datos
FAM = ['izq', 'lib', 'ind', 'epp', 'dra']   # orden de abajo arriba en el gráfico de áreas
NOMF = {'izq': 'Izquierda', 'lib': 'Liberales', 'ind': 'Independientes', 'epp': 'Partido Popular Europeo', 'dra': 'Conservadores y derecha radical'}
LARGO = {'izq': 'izquierda', 'lib': 'liberales', 'ind': 'independiente o tecnócrata', 'epp': 'Partido Popular Europeo', 'dra': 'conservadores y derecha radical'}
COLF = {f: f'var(--f-{f})' for f in FAM}
PAIS = {'AT': 'Austria', 'BE': 'Bélgica', 'BG': 'Bulgaria', 'HR': 'Croacia', 'CY': 'Chipre', 'CZ': 'Chequia', 'DK': 'Dinamarca', 'EE': 'Estonia',
        'FI': 'Finlandia', 'FR': 'Francia', 'DE': 'Alemania', 'GR': 'Grecia', 'HU': 'Hungría', 'IE': 'Irlanda', 'IT': 'Italia', 'LV': 'Letonia',
        'LT': 'Lituania', 'LU': 'Luxemburgo', 'MT': 'Malta', 'NL': 'Países Bajos', 'PL': 'Polonia', 'PT': 'Portugal', 'RO': 'Rumanía',
        'SK': 'Eslovaquia', 'SI': 'Eslovenia', 'ES': 'España', 'SE': 'Suecia', 'GB': 'Reino Unido'}
# Eurostat, población a 1 de enero de 2026 (tps00001, consultada el 30-11-2026)
POB = {'BE': 11955308, 'BG': 6423207, 'CZ': 10915839, 'DK': 6025603, 'DE': 83467117, 'EE': 1360745, 'IE': 5510565, 'GR': 10366586,
       'ES': 49590099, 'FR': 69112309, 'HR': 3876002, 'IT': 58942828, 'CY': 996571, 'LV': 1845096, 'LT': 2887592, 'LU': 690959,
       'HU': 9488428, 'MT': 588254, 'NL': 18130208, 'AT': 9215956, 'PL': 36332765, 'PT': 11424031, 'RO': 19041322, 'SI': 2135107,
       'SK': 5409407, 'FI': 5652881, 'SE': 10605529}
POB_UE = 451990314   # EU27_2020 en la misma tabla
assert sum(POB.values()) == POB_UE
HOY = dt.date(2026, 11, 30)
MIEMBROS = list(csv.DictReader(open(AQUI / 'datos' / 'consejo_europeo_miembros.csv', encoding='utf-8')))
for m in MIEMBROS:
    m['d'], m['h'] = dt.date.fromisoformat(m['desde']), dt.date.fromisoformat(m['hasta'])
    m['nombre'] = m['lider'].split(' (')[0]


def en(fecha):
    """Quién se sentaba por cada Estado en esa fecha."""
    o = {}
    for m in MIEMBROS:
        if m['d'] <= fecha < m['h'] or (m['h'] == HOY and m['d'] <= fecha):
            o[m['pais']] = m
    return o


def cuenta(o):
    return collections.Counter(m['familia'] for m in o.values())


AHORA = en(HOY)
assert len(AHORA) == 27 and AHORA['ES']['nombre'] == 'Pedro Sánchez'
CON_F = {k: v for k, v in AHORA.items()}
CON_F['ES'] = dict(AHORA['ES'], nombre='Alberto Núñez Feijóo', familia='epp', d=None)   # escenario: Feijóo investido
C_HOY, C_F = cuenta(AHORA), cuenta(CON_F)
assert (C_HOY['epp'], C_HOY['ind'], C_HOY['lib'], C_HOY['dra'], C_HOY['izq']) == (11, 6, 4, 3, 3)   # = Le Grand Continent, 27-11
IZQ_F = sorted(k for k, m in CON_F.items() if m['familia'] == 'izq')
assert IZQ_F == ['DK', 'MT']
POB_IZQ_F = sum(POB[k] for k in IZQ_F)
PCT_IZQ_F = 100 * POB_IZQ_F / POB_UE
PCT_IZQ_HOY = 100 * sum(POB[k] for k, m in AHORA.items() if m['familia'] == 'izq') / POB_UE

# serie mensual (día 15) desde la creación del Consejo, en marzo de 1975
SERIE = []
f = dt.date(1975, 3, 15)
while f <= HOY:
    o = en(f)
    SERIE.append((f, len(o), cuenta(o)))
    f = dt.date(f.year + (f.month == 12), f.month % 12 + 1, 15)
SERIE.append((HOY, 27, C_HOY))
cuota = lambda s: s[2]['izq'] / s[1]
MIN_PREVIA = min(SERIE, key=cuota)          # la menor proporción antes de Feijóo
PCT_F = 100 * C_F['izq'] / 27
assert C_F['izq'] / 27 < cuota(MIN_PREVIA)
# antes de 2025, la menor proporción
MIN_ANTES_2025 = min((s for s in SERIE if s[0].year < 2025), key=cuota)
# última vez con mayoría absoluta de líderes de izquierda, y el máximo
MAYORIA = [s for s in SERIE if s[2]['izq'] * 2 > s[1]]
ULT_MAYORIA = MAYORIA[-1]
MAX_IZQ = max(SERIE, key=lambda s: (cuota(s), -s[0].toordinal()))
S2006 = [s for s in SERIE if s[0].year == 2006]
IZQ06_MIN, IZQ06_MAX = min(s[2]['izq'] for s in S2006), max(s[2]['izq'] for s in S2006)
EPP06 = collections.Counter(max(s[2], key=s[2].get) for s in S2006)
assert set(EPP06) == {'epp'} or set(EPP06) <= {'epp'} | {'izq'}
assert all(s[1] == 25 for s in S2006)
P2006 = en(dt.date(2006, 6, 15)); C2006 = cuenta(P2006)
S2015 = max((s for s in SERIE if 2014 <= s[0].year <= 2016), key=lambda s: s[2]['izq'])
# PPE: cuándo tuvo por última vez tantos (12) y cuándo más
ULT_EPP_MAS = max(s[0] for s in SERIE if s[2]['epp'] > C_F['epp'])
ULT_EPP_IGUAL = max(s[0] for s in SERIE if s[2]['epp'] == C_F['epp'])
EPP_IGUAL_ANOS = sorted({s[0].year for s in SERIE if s[2]['epp'] == C_F['epp'] and s[0] > ULT_EPP_MAS})
assert C_F['epp'] == 12 and ULT_EPP_MAS.year == 2013 and EPP_IGUAL_ANOS == [2013, 2014, 2015, 2020, 2025]
DRA_F = sorted(k for k, m in CON_F.items() if m['familia'] == 'dra')
assert DRA_F == ['BE', 'CZ', 'IT']

# población gobernada por cada familia
pob_fam = lambda o: {fa: 100 * sum(POB[k] for k, m in o.items() if m['familia'] == fa) / POB_UE for fa in FAM}
PF_HOY, PF_F = pob_fam(AHORA), pob_fam(CON_F)

# 2027 (Wikipedia, 2027 elections in the European Union; Le Grand Continent, 27-11)
E27 = [('EE', 'marzo', 'legislativas'), ('FI', 'abril', 'legislativas'), ('FR', 'abril', 'presidenciales'), ('GR', 'antes de agosto', 'legislativas'),
       ('SK', 'antes de octubre', 'legislativas'), ('PL', 'otoño', 'legislativas'), ('IT', 'antes de fin de año', 'legislativas')]
POB27 = 100 * sum(POB[k] for k, _, _ in E27) / POB_UE
# escenario de Le Grand Continent si ganan los que encabezan los sondeos
SONDEO = {'FR': 'dra', 'EE': 'epp', 'FI': 'izq', 'SK': 'lib'}
C_27 = cuenta({k: dict(m, familia=SONDEO.get(k, m['familia'])) for k, m in CON_F.items()})
assert (C_27['izq'], C_27['dra'], C_27['epp']) == (3, 4, 12)

# voto a la derecha radical en los cinco más poblados (Le Grand Continent, 30-11; España, Interior: Vox + SALF + FE de las JONS)
T = R.T26
VOX = 100 * T['VOX'] / T['validos']; SALF = 100 * T['SALF'] / T['validos']; FE = 100 * T['FE DE LAS JONS'] / T['validos']
PSOE = 100 * T['PSOE'] / T['validos']
DR5 = {'PL': 42.5, 'IT': 34.8, 'FR': 30.2, 'DE': 20.8, 'ES': VOX + SALF + FE}
MEDIA5 = sum(POB[k] * v for k, v in DR5.items()) / sum(POB[k] for k in DR5)
assert round(MEDIA5, 1) == 27.9
POB5 = 100 * sum(POB[k] for k in DR5) / POB_UE
ESC = collections.Counter()
for o in R.W['ambitos']['PR'].values():
    for s, _, e in o['c']:
        ESC[s] += e
PPVOX = ESC['PP'] + ESC['UPN-PP'] + ESC['VOX']
assert PPVOX == 186 and ESC['VOX'] == 52

# escalares con nombre, para la declaración de cifras (actualidad/verificacion/<slug>.json)
N_UE = len(AHORA); N_ESC = sum(ESC.values())
MAX_IZQ_N, MAX_IZQ_T = MAX_IZQ[2]['izq'], MAX_IZQ[1]
ULT_MAY_N, ULT_MAY_T = ULT_MAYORIA[2]['izq'], ULT_MAYORIA[1]
MIN25_N, MIN25_T, MIN25_PCT = MIN_ANTES_2025[2]['izq'], MIN_ANTES_2025[1], 100 * cuota(MIN_ANTES_2025)
S2015_N, S2015_T = S2015[2]['izq'], S2015[1]
ULT_EPP_MAS_ANO = ULT_EPP_MAS.year
POB_IZQ_F_M = POB_IZQ_F / 1e6
POB27_HAB = sum(POB[k] for k, _, _ in E27)
N_E27 = len(E27)
_ini = {m['nombre']: m['d'] for m in MIEMBROS if m['nombre'] in ('Friedrich Merz', 'Nicușor Dan')}
DIAS_EPP12_2025 = (_ini['Nicușor Dan'] - _ini['Friedrich Merz']).days   # de Merz (6-5-2025) a Dan, que sustituye al interino Bolojan (26-5-2025)
assert DIAS_EPP12_2025 == 20

# ---------------------------------------------------------------- gráficos
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
mes = lambda d: f'{MESES[d.month - 1]} de {d.year}'
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')


def areas():
    """Reparto del Consejo Europeo por familias, en proporción de sus miembros, mes a mes desde 1975, y la columna de Feijóo."""
    W, H, ml, mr, mt, mb = 430, 260, 32, 44, 10, 26
    x0, x1 = SERIE[0][0].toordinal(), HOY.toordinal()
    X = lambda d: ml + (d.toordinal() - x0) / (x1 - x0) * (W - ml - mr)
    Y = lambda v: mt + (1 - v) * (H - mt - mb)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Reparto de los miembros del Consejo Europeo por familia política, 1975-2026">']
    base = [0.0] * len(SERIE)
    for fa in FAM:
        top = [b + s[2][fa] / s[1] for b, s in zip(base, SERIE)]
        pts = []
        for i, s in enumerate(SERIE):   # escalones: cada mes vale hasta el siguiente
            xa = X(s[0]); xb = X(SERIE[i + 1][0]) if i + 1 < len(SERIE) else X(HOY)
            pts += [(xa, Y(top[i])), (xb, Y(top[i]))]
        low = []
        for i, s in enumerate(SERIE):
            xa = X(s[0]); xb = X(SERIE[i + 1][0]) if i + 1 < len(SERIE) else X(HOY)
            low += [(xa, Y(base[i])), (xb, Y(base[i]))]
        d = 'M' + 'L'.join(f'{a:.1f},{b:.1f}' for a, b in pts + low[::-1]) + 'Z'
        out.append(f'<path d="{d}" fill="{COLF[fa]}"><title>{esc(NOMF[fa])}</title></path>')
        base = top
    # columna «con Feijóo»
    xb0 = W - mr + 8; acc = 0
    for fa in FAM:
        v = C_F[fa] / 27
        out.append(f'<rect x="{xb0}" y="{Y(acc + v):.1f}" width="22" height="{(Y(acc) - Y(acc + v)):.1f}" fill="{COLF[fa]}"><title>Con Feijóo: {esc(NOMF[fa])}, {C_F[fa]} de 27</title></rect>')
        acc += v
    out.append(f'<text x="{xb0 + 11}" y="{H - 8}" text-anchor="middle" class="lab">Con</text><text x="{xb0 + 11}" y="{H + 6}" text-anchor="middle" class="lab">Feijóo</text>')
    for y in (0, .25, .5, .75, 1):
        out.append(f'<text x="{ml - 4}" y="{Y(y) + 4:.1f}" text-anchor="end">{int(y * 100)} %</text>')
    out.append(f'<line x1="{ml}" x2="{W - mr}" y1="{Y(.5):.1f}" y2="{Y(.5):.1f}" stroke="var(--bg)" stroke-dasharray="4 3" stroke-width="1.2"/>')
    for a in range(1975, 2030, 10):
        if a <= 2025:
            out.append(f'<text x="{X(dt.date(a, 1, 1)):.1f}" y="{H - 8}" text-anchor="middle">{a}</text>')
    # rótulos sobre la banda roja
    for f_, txt, dy in ((MAX_IZQ[0], f'{MAX_IZQ[2]["izq"]} de {MAX_IZQ[1]}', -6), (dt.date(2006, 6, 15), f'{C2006["izq"]} de 25', -6),
                        (S2015[0], f'{S2015[2]["izq"]} de {S2015[1]}', -6), (HOY, f'{C_HOY["izq"]} de 27', -4)):
        s = min(SERIE, key=lambda s: abs((s[0] - f_).days))
        out.append(f'<text x="{X(s[0]):.1f}" y="{Y(cuota(s)) + dy:.1f}" text-anchor="{"end" if f_ == HOY else "middle"}" fill="var(--fg)" '
                   f'stroke="var(--bg)" stroke-width="3" paint-order="stroke" class="lab">{txt}</text>')
    out.append(f'<text x="{xb0 + 11}" y="{Y(C_F["izq"] / 27) - 4:.1f}" text-anchor="middle" fill="var(--fg)" stroke="var(--bg)" stroke-width="3" paint-order="stroke" class="lab">2</text>')
    out.append('</svg>')
    return ''.join(out)


def pares_pct(filas, maximo, etiqueta, nombres, W=430, ml=150):
    alto = 40; H = alto * len(filas) + 6
    x = lambda v: ml + v / maximo * (W - ml - 70)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(etiqueta)}">']
    for i, (nom, a, b, col) in enumerate(filas):
        y = 4 + i * alto
        out.append(f'<text x="{ml - 8}" y="{y + 22}" text-anchor="end" class="lab">{esc(nom)}</text>')
        for k, (v, op) in enumerate(((a, .38), (b, 1))):
            yy = y + 4 + k * 16
            out.append(f'<rect x="{ml}" y="{yy}" width="{max(1.5, x(v) - ml):.1f}" height="13" fill="{col}" fill-opacity="{op}" rx="2"><title>{esc(nom)}, {esc(nombres[k])}: {p(v)} %</title></rect>')
            out.append(f'<text x="{x(v) + 6:.1f}" y="{yy + 11}">{p(v)} %{" (" + nombres[k] + ")" if i == 0 else ""}</text>')
    out.append('</svg>')
    return ''.join(out)


g_areas = figura('De dos de cada tres a menos de uno de cada diez',
                 'Proporción de los miembros del Consejo Europeo (un jefe de Estado o de Gobierno por país) según la familia de su partido, mes a mes desde marzo de 1975',
                 areas(), f'Fuente: cronología de miembros del Consejo Europeo (<a href="{WIKI_TL}">Wikipedia</a>), revisada y agrupada por familias. La columna de la derecha, cuando Feijóo sea investido. Cálculo propio.',
                 leyenda=[(NOMF[f_], COLF[f_]) for f_ in reversed(FAM)])
g_pob = figura('Quién gobierna a cuántos europeos',
               'Porcentaje de la población de la Unión que vive en un país cuyo representante en el Consejo Europeo es de cada familia: hoy y cuando Feijóo sea investido',
               pares_pct([(NOMF[f_], PF_HOY[f_], PF_F[f_], COLF[f_]) for f_ in sorted(FAM, key=lambda f_: -PF_F[f_])], max(PF_F.values()) * 1.15,
                         'Población gobernada por cada familia', ['hoy', 'con Feijóo']),
               f'Fuente: Eurostat, población a 1 de enero de 2026; Consejo Europeo. Cálculo propio.')
g_dr = figura('La derecha radical, en los cinco países más poblados',
              'Voto en las últimas legislativas a los partidos a la derecha de la derecha tradicional, según Le Grand Continent; en España, Vox, Se Acabó La Fiesta y FE de las JONS',
              barras([(PAIS[k], v, COLF['dra'], p(v) + ' %') for k, v in sorted(DR5.items(), key=lambda kv: -kv[1])], 50, 'Voto a la derecha radical',
                     W=430, ml=80, linea=(MEDIA5, f'Media ponderada: {p(MEDIA5)} %'), separar=True),
              f'Fuente: <a href="{LGC30}">Le Grand Continent</a> (Polonia, 2023; Italia, 2022; Francia, primera vuelta de 2024; Alemania, 2025) y Ministerio del Interior (España, 29N, sobre votos válidos). '
              'Media ponderada por la población de 2026 (Eurostat). Cálculo propio.')
g_27 = figura('Siete elecciones en 2027',
              'Los países que votan en 2027 y el porcentaje de la población de la Unión que vive en cada uno, con el color de la familia de quien los representa hoy en el Consejo',
              barras([(PAIS[k], 100 * POB[k] / POB_UE, COLF[AHORA[k]['familia']], f'{p(100 * POB[k] / POB_UE)} % · {cuando}') for k, cuando, _ in sorted(E27, key=lambda e: -POB[e[0]])],
                     30, 'Elecciones de 2027', W=430, ml=80),
              f'Fuente: <a href="{WIKI_2027}">calendario de elecciones de 2027</a> y Eurostat. En Francia, presidenciales; en el resto, legislativas.',
              leyenda=[(NOMF[f_], COLF[f_]) for f_ in ('epp', 'lib', 'dra', 'ind')])

# ---------------------------------------------------------------- mapa con botones
GEO = json.load(open(AQUI / 'datos' / 'europa_paises.json', encoding='utf-8'))
CORTES = {'2000': dt.date(2000, 1, 15), '2006': dt.date(2006, 6, 15), '2016': dt.date(2016, 6, 15), 'hoy': HOY, 'feijoo': HOY}
ETQ = {'2000': '2000', '2006': '2006', '2016': '2016', 'hoy': 'Hoy', 'feijoo': 'Con Feijóo'}
MAPA, POP = {}, {}
for c, fecha in CORTES.items():
    o = CON_F if c == 'feijoo' else en(fecha)
    MAPA[c] = {k: m['familia'] for k, m in o.items() if k != 'GB'}
    pops = {}
    for k, m in o.items():
        if k == 'GB':
            continue
        h = f'<b>{PAIS[k]}</b><br>{esc(m["nombre"])}<br><i style="background:{COLF[m["familia"]]}"></i>{LARGO[m["familia"]]}'
        if c in ('hoy', 'feijoo'):
            if m.get('d'):
                h += f'<br>En el Consejo desde {mes(m["d"])}'
            h += f'<br>{p(POB[k] / 1e6)} millones de habitantes ({p(100 * POB[k] / POB_UE)} % de la UE)'
            if any(k == e[0] for e in E27):
                h += '<br>Vota en 2027'
        pops[k] = h
    POP['m_' + c] = pops
assert len(MAPA['2000']) == 14 and len(MAPA['2006']) == 24 and len(MAPA['2016']) == 27   # sin el Reino Unido, que no se dibuja
paths = ''
for iso, nombre, d in GEO['paises']:
    if iso:
        paths += f'<path data-k="{iso}" d="{d}" fill="{COLF[MAPA["hoy"][iso]]}"/>'
    else:
        paths += f'<path d="{d}" fill="var(--fuera)"/>'
for iso, (x, y) in GEO['puntos'].items():
    paths += f'<circle data-k="{iso}" cx="{x}" cy="{y}" r="{6 if iso == "MT" else 5}" fill="{COLF[MAPA["hoy"][iso]]}" stroke="var(--bg)" stroke-width="1.2"/>'
botones = ''.join(f'<button type="button" data-m="{c}" aria-pressed="{"true" if c == "hoy" else "false"}">{ETQ[c]}</button>' for c in CORTES)
mapa = (f'<div class="botones" role="group" aria-label="Fecha del mapa">{botones}</div>'
        f'<div data-pop="m_hoy" id="mapa-ue"><svg viewBox="0 0 {GEO["W"]} {GEO["H"]}" role="img" aria-label="Mapa de la Unión Europea por la familia política de su representante en el Consejo Europeo">'
        f'<g stroke="var(--bg)" stroke-width=".6" stroke-linejoin="round">{paths}</g></svg></div>')
g_mapa = figura('El mapa del Consejo Europeo, de 2000 a Feijóo',
                'Cada país, con el color de la familia política de quien lo representa en el Consejo Europeo. Toca o pasa el ratón por un país; los botones cambian la fecha (1 de enero de 2000, 15 de junio de 2006 y de 2016, hoy y con Feijóo investido)',
                mapa, f'Fuente: cronología de miembros del Consejo Europeo (<a href="{WIKI_TL}">Wikipedia</a>), revisada; población, Eurostat. En 2000 y 2006, en gris oscuro los países que aún no eran miembros. El Reino Unido, miembro hasta 2020, queda sin color. Contornos: Natural Earth.',
                leyenda=[(NOMF[f_], COLF[f_]) for f_ in reversed(FAM)])
MAPA_JS = """
(()=>{const box=document.getElementById('mapa-ue');if(!box)return;const bs=box.parentNode.querySelectorAll('.botones button');
 bs.forEach(b=>b.addEventListener('click',()=>{const m=b.dataset.m;bs.forEach(x=>x.setAttribute('aria-pressed',x===b?'true':'false'));box.dataset.pop='m_'+m;
  box.querySelectorAll('[data-k]').forEach(e=>{const f=D.MAPA[m][e.dataset.k];e.setAttribute('fill',f?'var(--f-'+f+')':'var(--fuera2)')});
  const t=box.querySelector('.tip');if(t)t.hidden=true}))})();
"""
ESTILO = ('<style>\n:root{--f-izq:var(--psoe);--f-lib:#d9a400;--f-epp:var(--pp);--f-dra:#4b2e83;--f-ind:#9c969a;--fuera:#e6e2e4;--fuera2:#c9c3c6}\n'
          '@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--f-lib:#f0c43a;--f-dra:#a48ee0;--f-ind:#7d777b;--fuera:#2c282e;--fuera2:#4a454c}}\n'
          ':root[data-theme="dark"]{--f-lib:#f0c43a;--f-dra:#a48ee0;--f-ind:#7d777b;--fuera:#2c282e;--fuera2:#4a454c}\n'
          '.botones{display:flex;flex-wrap:wrap;gap:.35rem;margin:.2rem 0 .6rem}.botones button{font:inherit;font-size:.95rem;padding:.25rem .7rem;border:1px solid var(--rule);'
          'border-radius:999px;background:var(--bg);color:var(--fg);cursor:pointer}.botones button[aria-pressed="true"]{background:var(--fg);color:var(--bg);border-color:var(--fg)}\n'
          '#mapa-ue .tip{white-space:normal;width:14.5rem}\n</style>\n')

# ---------------------------------------------------------------- texto
ult_may = ULT_MAYORIA[0]
cuerpo = f'''
<p data-tipo="contexto">Pedro Sánchez llevaba ocho años sentado en el Consejo Europeo, la mesa en la que se reúnen los jefes de Estado o de Gobierno de la Unión. El domingo, el PP y Vox sumaron {PPVOX} de los 350 escaños del Congreso, contando los dos de UPN-PP en Navarra, y el lunes Sánchez dejó la secretaría general del PSOE. Seguirá en funciones hasta que haya nuevo Gobierno: las Cortes se constituyen el 23 de diciembre, según <a href="{TIME}">Time</a>.</p>
<p data-tipo="dato">Cuando Alberto Núñez Feijóo sea investido, en el Consejo Europeo solo quedarán dos líderes de izquierdas de 27: la danesa Mette Frederiksen y el maltés Robert Abela. Entre Dinamarca y Malta suman {p(POB_IZQ_F / 1e6)} millones de habitantes, el {p(PCT_IZQ_F)} % de la población de la Unión. Hoy, con España, ese porcentaje es del {p(PCT_IZQ_HOY)} %.</p>
<p data-tipo="dato">Dos de 27 es el {p(PCT_F)} % de los miembros del Consejo. Es la proporción más baja desde que se creó, en 1975. El mínimo anterior es el actual, {C_HOY["izq"]} de 27, y antes de 2025 nunca había bajado del {p(100 * cuota(MIN_ANTES_2025))} %, los {MIN_ANTES_2025[2]["izq"]} de {MIN_ANTES_2025[1]} de {MIN_ANTES_2025[0].year}.</p>
<blockquote class="cita"><p>«Hemos perdido a nuestro líder más destacado. Es un día muy malo, una gran pérdida para la familia socialista».</p><footer>Kathleen Van Brempt, vicepresidenta del grupo socialista del Parlamento Europeo, en <a href="{EURONEWS}">Euronews</a> (30-11-2026, traducción propia)</footer></blockquote>
<div class="resumen"><b>En corto</b><ul>
<li>Con Feijóo, la izquierda tendrá {C_F["izq"]} de los 27 líderes del Consejo Europeo: Dinamarca y Malta, el {p(PCT_IZQ_F)} % de la población de la UE.</li>
<li>Es la menor proporción desde 1975. Fueron mayoría hasta {mes(ult_may)}; en 2006, ya no: eran entre {IZQ06_MIN} y {IZQ06_MAX} de 25.</li>
<li>El Partido Popular Europeo tendrá {C_F["epp"]}, tantos como en 2020; más, solo hasta {ULT_EPP_MAS.year}. Conservadores y derecha radical, {C_F["dra"]}: más que la izquierda.</li>
<li>En 2027 votan {len(E27)} de los 27 países, con el {p(POB27)} % de la población de la Unión.</li>
</ul></div>
<h2>De la Europa de la tercera vía a dos sillas</h2>
<p data-tipo="dato">El Consejo Europeo reúne a un representante por país: el primer ministro en casi todos, y el presidente en Francia, Chipre, Lituania y Rumanía. Clasificado cada uno por la familia europea de su partido, el máximo de la izquierda llegó en {mes(MAX_IZQ[0])}: {MAX_IZQ[2]["izq"]} de {MAX_IZQ[1]}, dos de cada tres. Los socialdemócratas siguieron siendo mayoría hasta {mes(ult_may)}, con {ULT_MAYORIA[2]["izq"]} de {ULT_MAYORIA[1]}.</p>
<p data-tipo="dato">Estos días se ha repetido en redes que en 2006 aún eran mayoría. No lo eran. Tras la ampliación de 2004, el Consejo pasó a 25 miembros, y en 2006 la izquierda tuvo entre {IZQ06_MIN} y {IZQ06_MAX}, según el mes; la familia más numerosa era ya el Partido Popular Europeo, con {C2006["epp"]} a mitad de año. Hubo un repunte en {S2015[0].year}, con {S2015[2]["izq"]} de {S2015[1]}, y desde entonces la cuenta ha ido a menos, hasta los {C_HOY["izq"]} de hoy.</p>
{g_areas}
<p data-tipo="contexto">Fuera del Consejo, la caída se nota también en los votos. En el estudio más amplio sobre la familia, cien años de elecciones en 31 países, los politólogos Giacomo Benedetto, Simon Hix y Nicola Mastrorocco concluyeron que «la mayor parte de la caída del apoyo a los partidos socialdemócratas en los últimos años está correlacionada con un descenso del número de trabajadores industriales» y con una menor propensión de sus votantes de siempre, obreros industriales y empleados públicos, a seguir votándolos (<a href="{APSR}">American Political Science Review, 2020</a>, traducción propia).</p>
{g_mapa}
<h2>La derecha recupera la mesa</h2>
<p data-tipo="dato">Con Feijóo, el Partido Popular Europeo tendrá {C_F["epp"]} de los 27 líderes. Solo ha tenido tantos unos meses de 2020, con el húngaro Viktor Orbán aún en sus filas, y tres semanas de mayo de 2025, con un presidente interino del PPE en Rumanía; más, no tenía desde {ULT_EPP_MAS.year}. Hoy son {C_HOY["epp"]}: {ord_(sorted(PAIS[k] for k, m in AHORA.items() if m["familia"] == "epp"))}. Con España, los países con un líder del PPE reunirán al {p(PF_F["epp"])} % de los habitantes de la Unión, más de la mitad.</p>
<p data-tipo="dato">A la derecha del PPE se sientan otros {C_F["dra"]}: la italiana Giorgia Meloni y el belga Bart De Wever, cuyos partidos están en el grupo de los Conservadores y Reformistas Europeos, y el checo Andrej Babiš, de Patriotas por Europa. Son más que la izquierda. Le Grand Continent cuenta {C_HOY["ind"]} independientes, entre ellos el eslovaco Robert Fico, y otros recuentos, como el de Euronews, ponen en el PPE al chipriota Nikos Christodoulides; aquí se le cuenta como independiente.</p>
{g_pob}
<p data-tipo="dato">Con Feijóo, los países de líder liberal seguirán sumando el {p(PF_F["lib"])} % de la población, sobre todo por Francia; los de conservadores y derecha radical, el {p(PF_F["dra"])} %, con Italia a la cabeza, y los de izquierda, el {p(PF_F["izq"])} %.</p>
<h2>Ganar las elecciones y no gobernar</h2>
<p data-tipo="dato">El mismo lunes en que Sánchez dimitía, el Parlamento sueco devolvió el cargo a Ulf Kristersson, del PPE. En septiembre, la oposición de centroizquierda había ganado 176 de los 349 escaños, pero el Partido del Centro se negó a gobernar con el Partido de la Izquierda, que exigía ministerios, y la socialdemócrata Magdalena Andersson no logró formar gobierno. El Centro acabó entrando en la coalición de Kristersson, que fue reelegido con 127 votos a favor, 158 en contra y 63 abstenciones, entre ellas las de los Demócratas de Suecia: en Suecia basta con que no haya 175 votos en contra (<a href="{RIKSDAG}">Riksdag</a>; <a href="{SUECIA_WIKI}">cronología de la negociación</a>).</p>
<p data-tipo="contexto">«Las esperanzas de volver al poder en Suecia tras la victoria por la mínima de Magdalena Andersson en septiembre se evaporaron justo cuando dimitía Sánchez», resumía <a href="{EURONEWS}">Euronews</a> (traducción propia).</p>
<p data-tipo="contexto">La cuenta del Consejo deja fuera otro matiz. En Lituania gobierna un socialdemócrata, Mindaugas Sinkevičius, primer ministro desde el verano (<a href="{LITUANIA}">Euronews</a>), pero al Consejo Europeo va el presidente, Gitanas Nausėda, independiente. Por eso <a href="{CNN}">CNN</a> habla de «solo tres» gobiernos de centroizquierda además del español, Dinamarca, Lituania y Malta, y Le Grand Continent, de dos líderes en el Consejo.</p>
<h2>Los votos de la derecha radical</h2>
<p data-tipo="dato">El domingo, Vox sacó el {p(VOX)} % de los votos válidos, su mejor resultado en unas generales, y {ESC["VOX"]} escaños. Con él, la derecha radical supera el 15 % en los cinco países más poblados de la Unión, Alemania, Francia, Italia, Polonia y España, que reúnen el {p(POB5)} % de su población. Según el cálculo de <a href="{LGC30}">Le Grand Continent</a>, en las últimas legislativas de esos cinco países las formaciones «a la derecha de la derecha tradicional» sacaron de media el {p(MEDIA5)} % de los votos, un récord: el anterior, el 27 %, se alcanzó tras las alemanas de febrero de 2025, y hace diez años la media rondaba el 11 %.</p>
<p data-tipo="dato">Ese {p(MEDIA5)} % es una media ponderada por la población de cada país, y sale igual con los datos de Eurostat de 2026: el {p(DR5["PL"])} % de Polonia y el {p(DR5["IT"])} % de Italia pesan menos que Alemania, con el {p(DR5["DE"])} %. En España se suman Vox, Se Acabó La Fiesta ({p(SALF)} %) y FE de las JONS. El texto que circula en redes lo da como récord «desde 1945»; la revista dice otra cosa: que con el 29N la extrema derecha vuelve, en el conjunto del continente, a su nivel más alto desde la Segunda Guerra Mundial.</p>
{g_dr}
<p data-tipo="contexto">La líder del Reagrupamiento Nacional francés, Marine Le Pen, leyó el resultado en esa clave: «una ola patriótica recorre Europa», según recogió <a href="{TIME}">Time</a> (traducción propia).</p>
<p data-tipo="contexto">El voto de la izquierda española no se hundió: el PSOE sacó el {p(PSOE)} % de los votos válidos. «El declive de los partidos socialdemócratas no debe confundirse con un declive de la demanda de políticas socialdemócratas», escribía Swasti Rao en el diario indio <a href="{PRINT}">ThePrint</a> (traducción propia). Para Javier Lorenzo Rodríguez, profesor de Ciencia Política de la Universidad Carlos III de Madrid, el caso español encaja en una tendencia: «Como hemos visto en toda Europa, la izquierda está en clara retirada» (<a href="{CNN}">CNN</a>, traducción propia).</p>
<h2>2027, el año que puede rematarlo o darle la vuelta</h2>
<p data-tipo="dato">En 2027 votan {len(E27)} de los 27 países, uno de cada cuatro: Estonia, Finlandia, Francia, Grecia, Eslovaquia, Polonia e Italia. Viven en ellos {p(sum(POB[k] for k, _, _ in E27) / 1e6)} millones de personas, el {p(POB27)} % de la población de la Unión. Ninguno tiene hoy un líder de izquierdas en el Consejo.</p>
{g_27}
<p data-tipo="contexto">Si ganan quienes encabezan hoy los sondeos, el Reagrupamiento Nacional llegaría al Elíseo, el Isamaa del PPE se haría con Estonia, Eslovaquia Progresista (Renew) sustituiría a Fico y los socialdemócratas finlandeses recuperarían una silla para la izquierda, según el repaso de <a href="{LGC27}">Le Grand Continent</a>. Con esas cuatro sustituciones, la izquierda tendría {C_27["izq"]} líderes y los conservadores y la derecha radical, {C_27["dra"]}. Son sondeos, no resultados: en Suecia, la izquierda ganó y no gobierna.</p>
<blockquote class="cita"><p>«Esperamos recuperar terreno en Europa el año que viene, pero no será fácil».</p><footer>Kathleen Van Brempt, en <a href="{EURONEWS}">Euronews</a> (traducción propia)</footer></blockquote>
<p data-tipo="contexto">El vuelco tiene además una lectura en Bruselas. El presidente del Consejo Europeo, el socialista portugués António Costa, buscará un segundo mandato de dos años y medio en 2027, y lo decidirán esos mismos líderes, recuerda <a href="{EURONEWS}">Euronews</a>. László Andor, secretario general de la Fundación Europea de Estudios Progresistas, el laboratorio de ideas de los socialistas europeos, despidió a Sánchez con una advertencia en <a href="{EURONEWS}">Euronews</a>: «Los socialistas europeos tendrán que sacar lecciones de la experiencia de gobierno del PSOE y de los mensajes de este resultado electoral» (traducción propia).</p>
<p data-tipo="contexto">Cómo cambió el voto en cada municipio está en {L("vuelcos-municipios-elecciones-generales-29n", "la pieza de los vuelcos")}, y las mayorías que salen del 29N, en {L("mayorias-congreso-senado-elecciones-generales-29n", "la del Congreso y el Senado")}. Otras elecciones del mundo, en la sección <a href="{BASE}internacional/">Internacional</a>.</p>
'''
preguntas = [
    ('¿Cuántos líderes de izquierdas quedan en el Consejo Europeo?',
     f'Hoy, {C_HOY["izq"]} de 27: Pedro Sánchez, en funciones, Mette Frederiksen (Dinamarca) y Robert Abela (Malta). Cuando Feijóo sea investido, {C_F["izq"]}, que gobiernan al {p(PCT_IZQ_F)} % de la población de la Unión.'),
    ('¿Eran mayoría los socialdemócratas en el Consejo Europeo en 2006?',
     f'No. En 2006 eran entre {IZQ06_MIN} y {IZQ06_MAX} de los 25 miembros. Fueron mayoría hasta {mes(ult_may)}, y su máximo fue {MAX_IZQ[2]["izq"]} de {MAX_IZQ[1]}, en {mes(MAX_IZQ[0])}.'),
    ('¿Qué países votan en 2027?', f'Estonia, Finlandia, Francia (presidenciales), Grecia, Eslovaquia, Polonia e Italia: {len(E27)} de 27, con el {p(POB27)} % de la población de la Unión.'),
]
enlaces = (f'{L("mayorias-congreso-senado-elecciones-generales-29n", "Las mayorías del 29N en el Congreso y el Senado")} · '
           f'<a href="{BASE}internacional/">Elecciones internacionales</a>')
foot = ('Datos: cronología de miembros del Consejo Europeo de Wikipedia, revisada (Orbán, en el PPE hasta marzo de 2021; Christodoulides, independiente; '
        'Papadopoulos, liberal); Eurostat, población a 1 de enero de 2026; Ministerio del Interior, escrutinio del 29N; Le Grand Continent, voto a la derecha radical. '
        'Scripts: actualidad/src/resumenes/izquierda_europa_29n.py, consejo_europeo_datos.py y europa_geo.py.')
titulo = f'Elecciones generales: con Feijóo, la izquierda se queda con 2 de los 27 líderes de la UE'
dek = (f'Mette Frederiksen y Robert Abela gobiernan Dinamarca y Malta, el {p(PCT_IZQ_F)} % de la población de la Unión. '
       f'Es la menor proporción de líderes de izquierdas desde que existe el Consejo Europeo, en 1975.')
D = {'MAPA': MAPA, 'POP': POP}
datos_js = '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';' + POP_JS + MAPA_JS + '</script>\n'
pieza(SLUG, 'La izquierda en el Consejo Europeo', titulo, dek, '30 de noviembre de 2026', POP_ESTILO + ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek)
print('max', MAX_IZQ[0], MAX_IZQ[2]['izq'], MAX_IZQ[1], 'ult mayoria', ULT_MAYORIA[0], ULT_MAYORIA[2]['izq'], ULT_MAYORIA[1])
print('2006', IZQ06_MIN, IZQ06_MAX, C2006, '2015', S2015[0], S2015[2]['izq'], S2015[1], 'min previo', MIN_PREVIA[0], 'antes 2025', MIN_ANTES_2025[0], MIN_ANTES_2025[2]['izq'], MIN_ANTES_2025[1])
print('pob', PF_HOY, PF_F, 'pob27', POB27, 'pob5', POB5, 'C27', C_27)
