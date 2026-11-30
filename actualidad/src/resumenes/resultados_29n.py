"""Datos comunes de las piezas de resultados del 29N (reportajes del 30-11-2026).

Fuente única del 29N: la copia del escrutinio provisional que sirve nuestro Worker (generales-directo.nachotronic.workers.dev/
resultados.json), guardada al terminar el escrutinio en datos/worker_29n_final.json. Es lo que da el Ministerio del Interior en
su servicio de descargas para medios: municipios (sin el voto exterior, que va a cada provincia como municipio 999 y no se
cuenta hasta el escrutinio general), totales de España, comunidades y provincias (con escaños) y Senado.
2023: resultados por mesa de Interior sumados por municipio (generales-2026/descargas/resultados_secciones_largo.csv), con
las listas que pueden ganar un municipio por separado (UPN, CUP, Teruel Existe…). Votos válidos = candidaturas + blancos.

Familias: como grupoSiglas() del Worker. PP con UPN-PP; PSOE con PSC, PSE-EE, PSdeG, PSIB y PSN; Frente Amplio con sus
listas de cada comunidad (Comuns, CHA-IU, Aramés, Compromís-EUPV-Podem). Podemos, aparte. En 2023, el PP de Navarra
suma PP y UPN (que fueron por separado), para comparar con la lista conjunta UPN-PP del 29N.
"""
import json
import math
import re
import sys

import pandas as pd

from comun import RAIZ, n

sys.path.insert(0, str(RAIZ / 'src'))
from territorios_rutas import CCAA, PROV_CCAA, PROV_NOMBRE, ruta_municipio, ruta_provincia  # noqa: E402

DATOS = RAIZ / 'actualidad/src/resumenes/datos/worker_29n_final.json'
W = json.load(open(DATOS, encoding='utf-8'))
ESCRUTADO = W['ambitos']['TO']['esc']

MISMO = [('FA', re.compile(r'FRENTE AMPLIO|FRONT AMPLI|FRONTE AMPLA|FRONTE ZABALA|^FA$|^COMUNS|^ARAM[EÉ]S|PODEMOS, IU, SUMAR|^COMPROM')),
         ('PP', re.compile(r'^(PP\b|PP-|P\.P\.|UPN-PP)')),
         ('PSOE', re.compile(r'PSOE(?! ?\(?H)|^PSC\b|^PSC-|^PSE-EE|^PSDEG|^PSIB|^PSN'))]
OTRAS = {'VOX': 'VOX', 'PODEMOS': 'PODEMOS', 'ERC': 'ERC', 'JXCAT': 'JUNTS', 'JXCAT - JUNTS': 'JUNTS', 'EAJ-PNV': 'PNV',
         'EH BILDU': 'BILDU', 'B.N.G.': 'BNG', 'BNG': 'BNG', 'ADELANTE ANDALUCÍA': 'AA', 'SALF': 'SALF', 'TERUEL EXISTE': 'TE',
         'SY': 'SY', 'GBAI': 'GBAI', 'PACMA': 'PACMA', 'FO': 'FO', 'CCA': 'CC', 'CC': 'CC', 'NC-BC': 'NC', 'UPL': 'UPL', 'XAV': 'XAV',
         'CUP-PR': 'CUP', 'PRC': 'PRC', 'CCA-1ºCAN': 'CC', '1.ºCAN-CCA': 'CC', 'CCA': 'CC', 'NC-BC': 'NC', 'FRENTE OBRERO': 'FO', 'F.I.A.': 'FIA', 'PCTE/ELAK': 'PCTE', 'ELAK/PCTE': 'PCTE', 'D21': 'D21', 'ALHORA': 'ALHORA'}


def familia(s):
    a = (s or '').upper().strip()
    for g, r in MISMO:
        if r.search(a):
            return g
    return OTRAS.get(a, a)


NOMBRE = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'FA': 'Frente Amplio', 'PODEMOS': 'Podemos', 'ERC': 'ERC', 'JUNTS': 'Junts',
          'PNV': 'PNV', 'BILDU': 'EH Bildu', 'BNG': 'BNG', 'AA': 'Adelante Andalucía', 'SALF': 'Se Acabó la Fiesta', 'TE': 'Teruel Existe',
          'SY': 'Soria ¡Ya!', 'GBAI': 'Geroa Bai', 'PACMA': 'PACMA', 'FO': 'Frente Obrero', 'CC': 'Coalición Canaria', 'NC': 'Nueva Canarias',
          'UPL': 'UPL', 'XAV': 'Por Ávila', 'CUP': 'CUP', 'PRC': 'PRC', 'D21': 'Democracia21', 'ALHORA': 'Alhora', 'SUMAR': 'Sumar',
          'UPN': 'UPN', 'EMPATE': 'Empate', 'CS': 'Ciudadanos'}
COLOR = {'PP': 'var(--pp)', 'PSOE': 'var(--psoe)', 'VOX': 'var(--vox)', 'FA': 'var(--sumar)', 'SUMAR': 'var(--sumar)',
         'PODEMOS': 'var(--pod)', 'ERC': 'var(--erc)', 'JUNTS': 'var(--junts)', 'PNV': 'var(--pnv)', 'BILDU': 'var(--bildu)',
         'BNG': 'var(--bng)', 'CC': 'var(--cc)', 'AA': '#00843d', 'SALF': '#6b4c9a', 'TE': '#0d7f8a', 'SY': '#2f9e62', 'GBAI': '#e05b2b',
         'UPN': '#0f4c8a', 'CUP': '#e8c400', 'XAV': '#2e6d4f', 'UPL': '#b0124a', 'PACMA': '#8fbf3f', 'FO': '#7a1f1f', 'EMPATE': '#8a8486',
         'OTROS': 'var(--otros)'}
nom = lambda k: NOMBRE.get(k, k)
col = lambda k: COLOR.get(k, 'var(--otros)')

# ------------------------------------------------------------------ 29N por municipio
SIG = W['siglas']
FAM26 = [familia(s) for s in SIG]
_f = []
for c, a in W['mun'].items():
    r = {'mun_code': c, 'censo': a[0], 'censo_esc': a[1], 'votantes': a[2], 'blancos': a[3], 'nulos': a[4]}
    for s, k, v in zip(SIG, FAM26, a[5:]):
        if v:
            r[k] = r.get(k, 0) + v
    _f.append(r)
M26 = pd.DataFrame(_f).set_index('mun_code').fillna(0)
P26 = [k for k in M26.columns if k not in ('censo', 'censo_esc', 'votantes', 'blancos', 'nulos')]
M26[P26] = M26[P26].astype(int)
M26['candidaturas'] = M26[P26].sum(axis=1)
M26['validos'] = M26.candidaturas + M26.blancos

# nombres y datos del municipio (padrón y Atlas de Renta 2023)
MUNI = pd.read_csv(RAIZ / 'generales-2026/descargas/municipios.csv', dtype={'mun_code': str},
                   usecols=['mun_code', 'municipio', 'provincia', 'poblacion', 'renta_uc', 'edad_media', 'mayores65', 'extranjeros',
                            'estudios_sup_2021', 'paro_2021']).set_index('mun_code')

# ------------------------------------------------------------------ 2023 por municipio (por mesa, sin CERA)
_r = pd.read_csv(RAIZ / 'generales-2026/descargas/resultados_secciones_largo.csv', dtype={'tract_code': str, 'mun_code': str}, low_memory=False)
_r = _r[_r.eleccion == '2023_07']
_FIJ = {'tract_code', 'censo', 'blancos', 'nulos', 'candidaturas', 'votantes', 'eleccion', 'mun_code'}
P23 = [c for c in _r.columns if c not in _FIJ and _r[c].fillna(0).sum() > 0]
M23 = _r.groupby('mun_code')[['censo', 'blancos', 'nulos', 'candidaturas', 'votantes'] + P23].sum()
M23['validos'] = M23.candidaturas + M23.blancos
NAV = M23.index.str[:2] == '31'
if 'UPN' in M23:
    M23['PP_NAV'] = M23.PP + M23.UPN.where(NAV, 0)   # PP comparable con UPN-PP
GANAN23 = [c for c in P23 if c != 'OTROS']   # OTROS agrupa listas: no gana


def ganador(df, listas):
    """Primero, segundo y margen (votos) de cada fila; empate si los dos primeros sacan los mismos votos."""
    v = df[listas]
    o = v.apply(lambda r: r.sort_values(ascending=False).index[:2].tolist(), axis=1)
    g1 = o.str[0]; g2 = o.str[1]
    v1 = v.max(axis=1)
    v2 = pd.Series([df.at[i, b] for i, b in zip(df.index, g2)], index=df.index)
    g = g1.where(v1 != v2, 'EMPATE')
    return g, g2, v1 - v2


ESC_OK = M26.censo_esc >= M26.censo * 0.999   # municipios escrutados del todo


def pct(df, k, base='validos'):
    return 100 * df[k] / df[base]


def enlace_mun(cod, texto=None):
    """Enlace a la página del municipio si existe (municipios de más de 1.000 habitantes y capitales)."""
    nombre = MUNI.at[cod, 'municipio'] if cod in MUNI.index else cod
    ruta = ruta_municipio(cod[:2], nombre)
    if (RAIZ / ruta / 'index.html').exists():
        return f'<a href="https://mapaelectoral.es/{ruta}">{texto or nombre}</a>'
    return texto or nombre


def prov(cod):
    return PROV_NOMBRE[cod[:2]]


def ccaa(cod):
    return CCAA[PROV_CCAA[cod[:2]]][0]


p1 = lambda v: n(v, 1)


def reparto(c, bl, el):
    """D'Hondt con barrera del 3 % del voto válido (candidaturas y blancos); empate de cocientes, la de más votos.
    Igual que ultimo_escano_29n.py. Devuelve votos válidos, escaños, último escaño (siglas, cociente) y la candidatura que
    menos votos necesita para quitárselo (siglas, votos)."""
    V = sum(v for _, v in c) + bl
    ok = [(s, v) for s, v in c if v > 0 and v >= 0.03 * V]
    e = {s: 0 for s, _ in ok}
    ult = None
    for _ in range(el):
        s, v = max(ok, key=lambda x: (x[1] / (e[x[0]] + 1), x[1]))
        ult = (s, v / (e[s] + 1)); e[s] += 1
    riv = None
    for s, v in c:
        if s == ult[0] or not v:
            continue
        sp = e.get(s, 0)
        need = max(math.floor(ult[1] * (sp + 1) - v) + 1, math.ceil((0.03 * V - v) / 0.97))
        if riv is None or need < riv[1]:
            riv = (s, need)
    return V, e, ult, riv


# ------------------------------------------------------------------ derivados comunes (los dos años sin voto exterior)
COLS = ['censo', 'votantes', 'blancos', 'nulos', 'candidaturas', 'validos']
T26 = M26[COLS + P26].sum()
T23 = M23[COLS + P23 + (['PP_NAV'] if 'PP_NAV' in M23 else [])].sum()
PR26 = M26.groupby(M26.index.str[:2])[COLS + P26].sum()
PR23 = M23.groupby(M23.index.str[:2])[COLS + P23 + ['PP_NAV']].sum()
CC26 = PR26.groupby(PR26.index.map(PROV_CCAA)).sum()
CC23 = PR23.groupby(PR23.index.map(PROV_CCAA)).sum()
C23 = [c for c in GANAN23 if c not in ('PP', 'UPN')] + ['PP_NAV']   # listas de 2023 que pueden ganar (PP de Navarra con UPN)
COMP23 = {'PP': 'PP_NAV', 'PSOE': 'PSOE', 'VOX': 'VOX', 'FA': 'SUMAR', 'ERC': 'ERC', 'JUNTS': 'JUNTS', 'PNV': 'PNV', 'BILDU': 'BILDU',
          'BNG': 'BNG', 'CC': 'CC', 'TE': 'TE', 'SY': 'SY', 'UPL': 'UPL', 'XAV': 'XAV', 'CUP': 'CUP', 'NC': 'NC', 'FO': 'FO', 'AA': 'AA'}


def ganadores(df26, df23):
    g26, s26, m26 = ganador(df26, [k for k in P26 if k in df26])
    g23, s23, m23 = ganador(df23, [k for k in C23 if k in df23])
    return g26, g23.replace({'PP_NAV': 'PP', 'SUMAR': 'FA'}), s26, m26   # Sumar 2023 y Frente Amplio 2026, el mismo espacio


CAPITALES = ['01059', '02003', '03014', '04013', '05019', '06015', '07040', '08019', '09059', '10037', '11012', '12040', '13034', '14021',
             '15030', '16078', '17079', '18087', '19130', '20069', '21041', '22125', '23050', '24089', '25120', '26089', '27028', '28079',
             '29067', '30030', '31201', '32054', '33044', '34120', '35016', '36038', '37274', '38038', '39075', '40194', '41091', '42173',
             '43148', '44216', '45168', '46250', '47186', '48020', '49275', '50297', '51001', '52001']


def historico_participacion():
    """Participación en las generales desde 1977 sobre el censo de residentes en España (sin voto exterior): 1977-2000 de
    municipios_historico.csv (Interior por municipio); 2004-2023, de los ficheros por mesa; 2026, del escrutinio."""
    h = pd.read_csv(RAIZ / 'generales-2026/descargas/municipios_historico.csv', dtype={'mun_code': str})
    out = {}
    for y in sorted({c[:7] for c in h.columns if c.endswith('_censo') and c[:2] in ('19', '20')}):
        if y < '2004':
            out[y] = (float(h[y + '_censo'].sum()), float(h[y + '_votantes'].sum()))
    g = _r0.groupby('eleccion')[['censo', 'votantes']].sum()
    for y, f in g.iterrows():
        out[y] = (float(f.censo), float(f.votantes))
    out['2026_11'] = (float(T26.censo), float(T26.votantes))
    return out


_r0 = pd.read_csv(RAIZ / 'generales-2026/descargas/resultados_secciones_largo.csv', dtype={'tract_code': str, 'mun_code': str},
                  usecols=['eleccion', 'censo', 'votantes', 'blancos', 'nulos', 'candidaturas'], low_memory=False)
_r0 = _r0[_r0.eleccion.str[:2].isin(['20'])]
HIST_BN = _r0.groupby('eleccion')[['blancos', 'nulos', 'candidaturas', 'votantes']].sum()
ANIO = {'1977_06': 'jun. 1977', '1979_03': '1979', '1982_10': '1982', '1986_06': '1986', '1989_10': '1989', '1993_06': '1993', '1996_03': '1996',
        '2000_03': '2000', '2004_03': '2004', '2008_03': '2008', '2011_11': '2011', '2015_12': '2015', '2016_06': '2016', '2019_04': 'abr. 2019',
        '2019_11': 'nov. 2019', '2023_07': '2023', '2026_11': '2026'}


# ------------------------------------------------------------------ ventanas de los mapas de provincias
def _f(x, d=0):
    return f'{x:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def pop_prov(c, cab='', filas=5):
    """HTML de la ventana de una provincia: votos y % de las primeras candidaturas el 29N y el cambio en puntos desde 2023
    (Nacho, 30-11-2026: «en los pop ups tanto el % como el num de votos»)."""
    r26, r23 = PR26.loc[c], PR23.loc[c]
    top = sorted([k for k in P26 if r26[k] > 0], key=lambda k: -r26[k])[:filas]
    h = cab + '<table>'
    for k in top:
        a = 100 * r26[k] / r26.validos
        k23 = COMP23.get(k)
        dif = '' if not k23 or k23 not in r23 or r23[k23] == 0 else f'{100 * r26[k] / r26.validos - 100 * r23[k23] / r23.validos:+.1f}'.replace('.', ',').replace('-', '−')
        h += (f'<tr><td><i style="background:{col(k)}"></i>{nom(k)}</td><td class="n">{_f(r26[k])}</td>'
              f'<td class="n">{_f(a, 1)} %</td><td class="n s">{dif}</td></tr>')
    return h + '</table>'
