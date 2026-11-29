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
         'CUP-PR': 'CUP', 'PRC': 'PRC', 'D21': 'D21', 'ALHORA': 'ALHORA'}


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
