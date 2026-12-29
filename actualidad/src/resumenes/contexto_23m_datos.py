"""Datos de las siete piezas de contexto del 23-M (municipales del 23 de mayo de 2027).

Nacho, 28-12-2026, sobre los siete titulares propuestos: «Hazas todas. Alargadas. Reportaje y con gráficos dinámicos y mapas».

Fuentes (fuera del repositorio; este script deja en él solo lo que usan las piezas):
- Ficheros oficiales de Interior de las municipales del 28-5-2023 (04202305_MUNI.zip) y del 26-5-2019 (04201905_MUNI.zip).
  Fichero 05 (municipios de más de 250 habitantes): censo de escrutinio (cols. 150-157), censo de extranjeros residentes, CERE
  (158-165), votantes del primer y del segundo avance de participación (174-181 y 182-189), blancos, nulos y votos a
  candidaturas (190-213). Fichero 11 (250 habitantes o menos): censo (134-136) y CERE (137-139). Los avances de los pueblos de
  250 o menos no se usan: en ese fichero hay municipios con más votantes que censo.
- ISPA 2025 (retribuciones de 2024), Secretaría de Estado de Función Pública: retribuciones_alcaldes.xlsx y
  ayuntamientos_sin_remitir.xlsx (digital.gob.es, espacio ISPA, estadísticas 2024).
- Población y concejales: datos/municipales_23m.csv (municipales_23m_datos.py), padrón oficial del INE a 1-1-2022 y 1-1-2026.

Salida: actualidad/src/resumenes/datos/contexto_23m.json
Uso, desde la raíz: python3 actualidad/src/resumenes/contexto_23m_datos.py [zip_2023] [zip_2019] [carpeta_ispa]
"""
import io
import json
import re
import sys
import unicodedata
import zipfile

import pandas as pd

from comun import RAIZ

Z23 = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/municipales-2027/fuentes/04202305_MUNI.zip'
Z19 = sys.argv[2] if len(sys.argv) > 2 else '/mnt/project-files/uploads/hearth/bd91ea58-bcea-4f5e-8609-caeb829e27e0'
ISPA = sys.argv[3] if len(sys.argv) > 3 else '/mnt/project-files/municipales-2027/fuentes/ispa2025'
DATOS = RAIZ / 'actualidad/src/resumenes/datos'
OUT = DATOS / 'contexto_23m.json'
M = pd.read_csv(DATOS / 'municipales_23m.csv', dtype={'cod': str}).set_index('cod')


def lee(ruta, yy):
    """Una fila por municipio: censo, CERE, avances y votantes. yy = '2305' o '1905'."""
    z = zipfile.ZipFile(ruta)
    txt = lambda k: io.TextIOWrapper(z.open(f'{k}04{yy}.DAT'), encoding='latin-1')
    g = lambda l, a, b: int(l[a - 1:b])
    F = {}
    for l in txt('05'):
        if l[16:18] != '99':
            continue
        cod = l[11:16]
        F[cod] = dict(censo=g(l, 150, 157), censo_ine=g(l, 142, 149), cere=g(l, 158, 165), a1=g(l, 174, 181), a2=g(l, 182, 189),
                      votantes=g(l, 190, 197) + g(l, 198, 205) + g(l, 206, 213), pob=g(l, 129, 136), peq=False)
    for l in txt('11'):
        if len(l) < 150:
            continue
        cod = l[11:16]
        F[cod] = dict(censo=g(l, 134, 136), censo_ine=g(l, 131, 133), cere=g(l, 137, 139), a1=None, a2=None,
                      votantes=None, pob=g(l, 126, 128), peq=True)
    return F


A23, A19 = lee(Z23, '2305'), lee(Z19, '1905')
O = {'m23': A23, 'm19': A19}
for k, A in O.items():
    gr = [v for v in A.values() if not v['peq']]
    print(k, len(A), 'municipios;', 'CERE', sum(v['cere'] for v in A.values()),
          '14 h', round(100 * sum(v['a1'] for v in gr) / sum(v['censo'] for v in gr), 2),
          '18 h', round(100 * sum(v['a2'] for v in gr) / sum(v['censo'] for v in gr), 2),
          'final', round(100 * sum(v['votantes'] for v in gr) / sum(v['censo'] for v in gr), 2))


# ---------------------------------------------------------------- ISPA: retribuciones de los alcaldes en 2024
def nz(s):
    s = unicodedata.normalize('NFKD', str(s).lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s)


def variantes(nombre):
    """«Coruña, A» -> «A Coruña»; «Alacant/Alicante» -> las dos; sin artículo."""
    out = set()
    for p in re.split(r'/', str(nombre)):
        p = p.strip()
        m = re.match(r'^(.*), (.+)$', p)
        if m:
            out.add(nz(m.group(2) + ' ' + m.group(1)))
            out.add(nz(m.group(1)))
        out.add(nz(p))
        out.add(nz(re.sub(r"^(el|la|los|las|l'|o|a|as|os|es|sa|ses) ", '', p, flags=re.I)))
    return out


PROV = {}
for c, r in M.iterrows():
    if isinstance(r.provincia, str):
        for v in variantes(r.provincia):
            PROV[v] = c[:2]
PROV.update({nz('Araba/Alava'): '01', nz('Rioja, La'): '26', nz('Palmas, Las'): '35', nz('Coruña, A'): '15'})
IDX = {}
for c, r in M.iterrows():
    for v in variantes(r.municipio):
        IDX.setdefault((c[:2], v), set()).add(c)


MANUAL = {'Mieres (Asturias)': '33037', 'Mieres (Girona)': '17105', 'Bigues I Riells': '08023', 'Calonge': '17034',
          "Castell d'Aro, Platja d'Aro I s'Agaró": '17048', 'Masarac I Vilarnadal': '17100', 'Píñar': '18159', 'Pinar, El': '18910',
          'Maó-Mahón': '07032', 'Valle de Elorz / Elortzibar': '31088'}   # Usansolo y Valle de Ancares no existían en 2023


def busca(nombre, prov):
    if nombre in MANUAL:
        return MANUAL[nombre]
    p = next((PROV[v] for v in variantes(prov) if v in PROV), None)
    if p is None:
        return None
    cands = set()
    for v in variantes(nombre):
        cands |= IDX.get((p, v), set())
    return next(iter(cands)) if len(cands) == 1 else None


x = pd.read_excel(f'{ISPA}/retribuciones_alcaldes.xlsx', header=None, skiprows=10).iloc[:, 1:6]
x.columns = ['ayto', 'prov', 'ccaa', 'ded', 'total']
x = x.dropna(subset=['ayto'])
x['cod'] = [busca(a, p) for a, p in zip(x.ayto, x.prov)]
print('ISPA alcaldes', len(x), 'sin casar', int(x.cod.isna().sum()), list(x[x.cod.isna()].ayto.head(15)))
s = pd.read_excel(f'{ISPA}/ayuntamientos_sin_remitir.xlsx', header=None, skiprows=8).iloc[:, 1:5]
s.columns = ['ayto', 'prov', 'ccaa', 'hab']
s = s.dropna(subset=['prov'])
s = s[~s.ayto.astype(str).str.startswith('(')]
ALC = {c: dict(ded=d, total=round(float(t), 2), nombre=a) for c, d, t, a in zip(x.cod, x.ded, x.total, x.ayto) if c}
O['ispa'] = dict(alcaldes=ALC, n_filas=len(x), n_casados=len(ALC), sin_remitir=len(s),
                 sin_casar=[[a, p, d, float(t)] for a, p, d, t, c in zip(x.ayto, x.prov, x.ded, x.total, x.cod) if not c])
OUT.write_text(json.dumps(O, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print('escrito', OUT, OUT.stat().st_size // 1024, 'KB')
