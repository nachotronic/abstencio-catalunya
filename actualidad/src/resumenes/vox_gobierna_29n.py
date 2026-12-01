"""¿Sube Vox donde gobierna? El cambio del voto a Vox entre las generales de 2023 y el 29N en los ayuntamientos donde gobierna
(con el PP o con alcalde propio) desde las municipales de mayo de 2023, frente al resto de España, con controles, efectos
fijos de provincia, muestras alternativas y dos placebos (el cambio previo, 2019-2023, y municipios gemelos).

Reportaje del 1-12-2026 (Nacho, 10:26: «Podemos ver si VOX sube donde gobierna?»; 10:35: «Pero repasas tus correlaciones
mejor. Y hazlo como reportaje largo largo»).
Listas: alcaldes de Vox, Newtral (17-2-2026, datos de Datawrapper Hw44a); gobiernos PP-Vox, Público (4-4-2026, «97
municipios», unos 70 con nombre) y Newtral (Arganda del Rey); coaliciones rotas, Público (alcaldías de Vox un año después del
28M). No hay una lista oficial completa: se usan los municipios con nombre.
Porcentajes sobre votos válidos; 29N, escrutinio provisional sin voto exterior; 2023, por mesa, sin voto exterior; 2019 (nov.),
cuotas municipales de generales-2026/data/e/2019_11.json. Fuera Santa Cruz de Tenerife (Vox no tuvo lista en 2023).
Uso, desde la raíz: python3 actualidad/src/resumenes/vox_gobierna_29n.py
"""
import json
import re
import unicodedata

import numpy as np
import pandas as pd

import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, RAIZ, barras, esc, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = lambda v, d=1: ('+' if v > 0 else '') + n(v, d)
SLUG = 'vox-gobierna-ayuntamientos-29n'
SIN23 = '38'

NEWTRAL = 'https://www.newtral.es/alcaldes-vox-feijoo-factcheck/20260217/'
NEWTRAL_DATOS = 'https://datawrapper.dwcdn.net/Hw44a/1/dataset.csv'
PUBLICO = 'https://www.publico.es/politica/pp-vox-resisten-mano-97-municipios-censura-cultural-mociones-antiaborto-criminalizacion-burka.html'
PUBLICO_ROT = 'https://www.publico.es/politica/alcaldias-vox-ano-despues-28m-pasado-municipios-gobierna-extrema-derecha.html'
ABASCAL = 'https://www.elindependiente.com/espana/2026/06/27/abascal-pide-a-los-suyos-respeto-al-pp-y-a-los-acuerdos-pero-amenaza-si-no-se-cumplen-os-pido-valentia-para-salir-de-los-gobiernos/'
ELDIARIO = 'https://eldiario.es/politica/vox-rentabiliza-salida-gobiernos-autonomicos-pp-pese-polemicas-internas_1_12866056.html'
AKKERMAN = 'https://doi.org/10.1111/j.1477-7053.2012.01375.x'
HEINISCH = 'https://doi.org/10.1080/01402380312331280608'
TERUEL = 'https://agendapublica.es/noticia/18621/spain-victory-yet-not-surge'
MAZON24 = 'https://elespanol.com/valencia/20240712/mazon-resuelve-doce-horas-ruptura-unilateral-vox-nombra-nuevos-consellers-pp-reduce-gobierno/869913040_0.html'
MIRAS24 = 'https://elespanol.com/espana/murcia/20240715/lopez-miras-introduce-licenciados-derecho-gobierno-pasa-pagina-vox-murcia/870663017_0.html'
LLORCA25 = 'https://www.eldiario.es/comunitat-valenciana/politica/son-nuevos-consellers-perez-llorca-sube-mazonista-crece-influencia-catala_1_12817402.html'
BAYON = 'https://www.publico.es/politica/tocado-vox-techo-electoral.html'

ALCALDES = """Caudete|Albacete;Vadillo de la Sierra|Ávila;Berzosa de Bureba|Burgos;Cardeñuela Riopico|Burgos;Castrillo de la Vega|Burgos;Moncalvillo|Burgos;Monterrubio de la Demanda|Burgos;Rabanera del Pinar|Burgos;Puebla de Don Rodrigo|Ciudad Real;Hontecillas|Cuenca;Montalbanejo|Cuenca;Olmedilla de Eliz|Cuenca;Villas de la Ventosa|Cuenca;Arenas del Rey|Granada;Embid|Guadalajara;Robledillo de Mohernando|Guadalajara;Torrejón del Rey|Guadalajara;Puente de Génave|Jaén;Rascafría|Madrid;Boadilla de Rioseco|Palencia;Madroñal|Salamanca;Sequeros|Salamanca;Sotoserrano|Salamanca;Valdelageve|Salamanca;Valdevacas y Guijar|Segovia;Villacastín|Segovia;Santa María de las Hoyas|Soria;Valdemaluque|Soria;Velamazán|Soria;Villasayas|Soria;Santa Cruz de Nogueras|Teruel;Aldeanueva de San Bartolomé|Toledo;Nàquera|Valencia/València;Barruelo del Valle|Valladolid;La Mudarra|Valladolid;Argujillo|Zamora;Casaseca de las Chanas|Zamora;Roales|Zamora;Villanueva de las Peras|Zamora"""
COALICION = """Alcalá de Henares|Madrid;Aranjuez|Madrid;Colmenar Viejo|Madrid;Galapagar|Madrid;Guadarrama|Madrid;El Molar|Madrid;Navacerrada|Madrid;Torrelodones|Madrid;San Lorenzo de El Escorial|Madrid;Villanueva de la Cañada|Madrid;Arganda del Rey|Madrid;Toledo|Toledo;Talavera de la Reina|Toledo;Torrijos|Toledo;Quintanar de la Orden|Toledo;Camarena|Toledo;Hellín|Albacete;Guadalajara|Guadalajara;El Casar|Guadalajara;Trijueque|Guadalajara;Socuéllamos|Ciudad Real;Tomelloso|Ciudad Real;Miguelturra|Ciudad Real;Valencia|Valencia/València;Algemesí|Valencia/València;Genovés, El|Valencia/València;Rocafort|Valencia/València;Torrent|Valencia/València;Xirivella|Valencia/València;Elche|Alicante;Jávea|Alicante;Orihuela|Alicante;San Vicente del Raspeig|Alicante;Castelló de la Plana|Castellón/Castelló;Oropesa del Mar|Castellón/Castelló;Vinaròs|Castellón/Castelló;Aguilafuente|Segovia;Cantalejo|Segovia;Benavente|Zamora;Pereruela|Zamora;Laguna de Duero|Valladolid;Renedo de Esgueva|Valladolid;Viana de Cega|Valladolid;Valladolid|Valladolid;Aguilar de Campoo|Palencia;Burgo de Osma-Ciudad de Osma|Soria;Alcañiz|Teruel;Alfajarín|Zaragoza;Cucalón|Teruel;Jaca|Huesca;Utebo|Zaragoza;Villel|Teruel;Alfambra|Teruel;Bormujos|Sevilla;La Palma del Condado|Huelva;Mijas|Málaga;Níjar|Almería;Santa Fe|Granada;Chercos|Almería;La Unión|Murcia;Las Torres de Cotillas|Murcia;Lorca|Murcia;Molina de Segura|Murcia;Puerto Lumbreras|Murcia;Torre-Pacheco|Murcia;Alcúdia|Illes Balears;Calvià|Illes Balears;Llucmajor|Illes Balears;Marratxí|Illes Balears;El Gordo|Cáceres;Losar de la Vera|Cáceres;Navalmoral de la Mata|Cáceres;Talayuela|Cáceres;Santa Cruz de Bezana|Cantabria"""
ROTOS = """Ponferrada|León;Ciudad Real|Ciudad Real;Móstoles|Madrid;Burgos|Burgos;Burriana|Castellón/Castelló;Chiva|Valencia/València;Béjar|Salamanca;Maracena|Granada"""

DUDOSOS = {'Villanueva de la Cañada', 'Arganda del Rey', 'Mijas', 'Valencia', 'Vinaròs', 'Torre-Pacheco'}

# ---------------------------------------------------------------- municipios de cada lista
MU = R.MUNI


def nz(s):
    s = unicodedata.normalize('NFKD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z]', '', re.sub(r'\b(el|la|las|los|de|del)\b', '', s))


IDX = {}
for c, r in MU.iterrows():
    for parte in r['municipio'].split('/'):
        IDX.setdefault((nz(parte), r['provincia']), c)
        m = re.match(r'(.*), (.*)', parte)
        if m:
            IDX.setdefault((nz(m.group(2) + ' ' + m.group(1)), r['provincia']), c)
GRUPO, DUD = {}, set()
for g, txt in (('ALC', ALCALDES), ('COA', COALICION), ('ROT', ROTOS)):
    for it in txt.split(';'):
        mu, pr = it.split('|')
        c = IDX[(nz(mu), pr)]
        assert c not in GRUPO, mu
        GRUPO[c] = g
        if mu in DUDOSOS:
            DUD.add(c)
assert len(DUD) == len(DUDOSOS)
N_LISTA = {g: sum(v == g for v in GRUPO.values()) for g in ('ALC', 'COA', 'ROT')}
assert N_LISTA == {'ALC': 39, 'COA': 74, 'ROT': 8}, N_LISTA

# ---------------------------------------------------------------- tabla municipal
M26, M23 = R.M26, R.M23
mj = json.load(open(RAIZ / 'generales-2026/data/municipios.json'))
e19 = json.load(open(RAIZ / 'generales-2026/data/e/2019_11.json'))
PRE = pd.DataFrame({'v19': 100 * np.array(e19['2019_11_VOX'], float), 'v23f': 100 * np.array(mj['2023_07_VOX'], float)}, index=mj['cod'])
df = pd.DataFrame(index=M26.index)
df['vox'], df['val'] = M26['VOX'], M26['validos']
df['vox23'], df['val23'] = M23['VOX'].reindex(df.index), M23['validos'].reindex(df.index)
df['pp'], df['pp23'] = M26['PP'], M23['PP'].reindex(df.index)
df['v26'] = 100 * df.vox / df.val
df['v23'] = 100 * df.vox23 / df.val23
df['p23'] = 100 * df.pp23 / df.val23
df['dv'] = df.v26 - df.v23
df['dp'] = 100 * df.pp / df.val - df.p23
df = df.join(PRE)
df['pre'] = df.v23f - df.v19
df['el'] = M26['censo']
for k in ('renta_uc', 'estudios_sup_2021', 'paro_2021', 'edad_media', 'extranjeros'):
    df[k] = MU[k].reindex(df.index)
df['est'] = 100 * df.estudios_sup_2021
df['lr'] = np.log(df.renta_uc)
df['le'] = np.log(df.el)
df['prov'] = df.index.str[:2]
CCAA_DE = {c: k for k, (_, _, cs) in R.CCAA.items() for c in cs}
df['ccaa'] = df.prov.map(CCAA_DE)
df['g'] = pd.Series(GRUPO).reindex(df.index).fillna('RESTO')
df['cap'] = df.index.isin(R.CAPITALES)
df['dud'] = df.index.isin(DUD)
df = df[(df.prov != SIN23) & (df.el > 0)].dropna(subset=['dv'])
assert (df.g != 'RESTO').sum() == 121, (df.g != 'RESTO').sum()
NOMM = {c: MU.at[c, 'municipio'].split('/')[-1] if c != '03065' else 'Elche' for c in df.index if df.at[c, 'g'] != 'RESTO'}
NOMM.update({'46250': 'Valencia', '12040': 'Castellón de la Plana', '03122': 'San Vicente del Raspeig'})


def suma(d):
    """Cambio del voto a Vox con los votos sumados del grupo (suma de votos entre suma de válidos)."""
    a, b = 100 * d.vox.sum() / d.val.sum(), 100 * d.vox23.sum() / d.val23.sum()
    return {'v26': a, 'v23': b, 'd': a - b, 'n': len(d), 'el': int(d.el.sum()), 'vox': int(d.vox.sum()), 'vox23': int(d.vox23.sum())}


GR = {g: suma(df[df.g == g]) for g in ('COA', 'ALC', 'ROT', 'RESTO')}
COA, RESTO, ALC, ROT = GR['COA'], GR['RESTO'], GR['ALC'], GR['ROT']
assert round(COA['d'], 1) == 3.3 and round(RESTO['d'], 1) == 3.4, (COA, RESTO)


# ---------------------------------------------------------------- regresiones
def reg(d, y='dv', wt=True, ctrl=('v23', 'est', 'lr', 'le'), fe='prov', treat=('ALC', 'COA', 'ROT'), grupo='g'):
    """MCO (ponderado por electores si wt) con dummies de grupo, controles y efectos fijos; errores agrupados por provincia (CR1)."""
    d = d.dropna(subset=[y, *ctrl])
    X, nm = [np.ones(len(d))], ['c']
    for g in treat:
        X.append((d[grupo] == g).astype(float).values); nm.append(g)
    for c in ctrl:
        X.append(d[c].values.astype(float)); nm.append(c)
    if fe:
        for v in sorted(d[fe].unique())[1:]:
            X.append((d[fe] == v).astype(float).values); nm.append('_fe')
    X = np.column_stack(X)
    yy = d[y].values
    w = d.el.values.astype(float) if wt else np.ones(len(d))
    sw = np.sqrt(w)
    Xw = X * sw[:, None]
    b, *_ = np.linalg.lstsq(Xw, yy * sw, rcond=None)
    e = (yy - X @ b) * sw
    XtX = np.linalg.pinv(Xw.T @ Xw)
    meat = np.zeros((X.shape[1],) * 2)
    for _, ix in d.groupby('prov').indices.items():
        s = (Xw[ix] * e[ix][:, None]).sum(0); meat += np.outer(s, s)
    G, k, N = d.prov.nunique(), X.shape[1], len(d)
    se = np.sqrt(np.diag(XtX @ meat @ XtX * G / (G - 1) * (N - 1) / (N - k)))
    out = {nm[i]: (float(b[i]), float(se[i])) for i in range(len(nm)) if nm[i] in treat or nm[i] in ctrl}
    out['n'] = {g: int((d[grupo] == g).sum()) for g in treat}
    return out


C3 = ('v23', 'est', 'lr', 'le')
C4 = C3 + ('paro_2021', 'edad_media', 'extranjeros')
PRINCIPAL = reg(df)
ESPEC = [  # (etiqueta, resultado, bloque)
    ('Sin ajustes', reg(df, ctrl=(), fe=None), 'a'),
    ('Dentro de cada provincia', reg(df, ctrl=()), 'a'),
    ('+ voto a Vox en 2023', reg(df, ctrl=('v23',)), 'a'),
    ('+ estudios', reg(df, ctrl=('v23', 'est')), 'a'),
    ('+ renta y tamaño (principal)', PRINCIPAL, 'a'),
    ('+ paro, edad y extranjeros', reg(df, ctrl=C4), 'a'),
    ('Dentro de cada comunidad', reg(df, fe='ccaa'), 'b'),
    ('Cada municipio pesa igual', reg(df, wt=False), 'b'),
    ('Sin capitales de provincia', reg(df[~df.cap]), 'b'),
    ('Solo 1.000 electores o más', reg(df[df.el >= 1000]), 'b'),
    ('Solo 5.000 electores o más', reg(df[df.el >= 5000]), 'b'),
    ('Sin los seis dudosos', reg(df[~df.dud]), 'b'),
]
B, SE = PRINCIPAL['COA']
for et, r, _ in ESPEC:
    b, se = r['COA']
    assert -1 < b < 0.6 and abs(b) < 2 * se + 0.35, (et, b, se)   # ninguna especificación da una subida mayor clara
TODAS = [reg(dd, wt=wt, ctrl=c, fe=fe) for dd in (df, df[~df.cap], df[df.el >= 1000], df[~df.dud]) for wt in (True, False)
         for fe in (None, 'ccaa', 'prov') for c in ((), ('v23',), ('v23', 'est'), C3, C4)]
N_ESP = len(TODAS)
B_MIN = min(r['COA'][0] for r in TODAS); B_MAX = max(r['COA'][0] for r in TODAS)
N_POS_SIG = sum(r['COA'][0] - 1.96 * r['COA'][1] > 0 for r in TODAS)
N_NEG = sum(r['COA'][0] < 0 for r in TODAS)
POS_SIG = [r for r in TODAS if r["COA"][0] - 1.96 * r["COA"][1] > 0]
assert len(POS_SIG) == 1   # sin capitales, sin ponderar, provincia y solo voto previo: +0,68 (0,34)
POS1 = POS_SIG[0]["COA"]
SUP = B + 1.96 * SE    # techo del intervalo del modelo principal
EST_B = PRINCIPAL['est'][0]
# placebo 1: el cambio de 2019 a 2023, antes de que gobernaran
PRE_R = reg(df, y='pre', ctrl=('v19', 'est', 'lr', 'le'))
PRE_BRUTO = {g: float(np.average(x.pre.dropna(), weights=x.dropna(subset=['pre']).el)) for g, x in df.groupby('g')}
# el PP
PP_R = reg(df, y='dp', ctrl=('p23', 'est', 'lr', 'le'))
# placebo 2: municipios gemelos (misma provincia, entre la mitad y el doble de electores), 5.000 sorteos
rng = np.random.default_rng(29)
coa, pool = df[df.g == 'COA'], df[df.g == 'RESTO']
cand = {}
for c, r in coa.iterrows():
    q = pool[(pool.prov == r.prov) & pool.el.between(r.el / 2, r.el * 2)]
    if len(q) < 3:
        q = pool[(pool.ccaa == r.ccaa) & pool.el.between(r.el / 2, r.el * 2)]
    if len(q) < 3:
        q = pool[pool.el.between(r.el / 3, r.el * 3)]
    cand[c] = q.index.values
SIMS = []
pesos = coa.el.values
for _ in range(5000):
    x = pool.loc[[rng.choice(cand[c]) for c in coa.index]]
    SIMS.append(float(np.average(x.dv.values, weights=pesos)))
SIMS = np.array(SIMS)
COA_POND = float(np.average(coa.dv, weights=coa.el))
GEM, GEM5, GEM95 = float(SIMS.mean()), *map(float, np.percentile(SIMS, [5, 95]))
GEM_PCT = 100 * float((SIMS < COA_POND).mean())
assert GEM5 < COA_POND < GEM95
# cada ayuntamiento frente al resto de su provincia
RPROV = {pr: suma(pool[pool.prov == pr])['d'] for pr in coa.prov.unique()}
coa = coa.assign(rp=coa.prov.map(RPROV))
N_MENOS = int((coa.dv < coa.rp).sum())
# alcaldías de Vox
ALC_R = reg(df, ctrl=('v23', 'le'))
ALC_PRE = reg(df, y='pre', ctrl=('v19', 'le'))
alc = df[df.g == 'ALC']
ALC_MED_EL = int(alc.el.median())
assert ALC['el'] < 30000

# ---------------------------------------------------------------- comunidades
GOB = ['andalucia', 'aragon', 'castilla-y-leon', 'extremadura']; FUERA24 = ['comunidad-valenciana', 'murcia']
dc = df.assign(gc=np.where(df.ccaa.isin(GOB), 'GOB', np.where(df.ccaa.isin(FUERA24), 'F24', 'RESTO')))
CC = {g: suma(dc[dc.gc == g]) for g in ('GOB', 'F24', 'RESTO')}
CC_R = reg(dc, ctrl=C3, fe=None, treat=('GOB', 'F24'), grupo='gc')
CC_R0 = reg(dc, ctrl=(), fe=None, treat=('GOB', 'F24'), grupo='gc')
CC_PRE = reg(dc, y='pre', ctrl=('v19', 'est', 'lr', 'le'), fe=None, treat=('GOB', 'F24'), grupo='gc')
assert abs(CC_R['GOB'][0] - CC_R['F24'][0]) < 0.3


# ---------------------------------------------------------------- gráficos
def intervalos(filas, etiqueta, W=420, ml=190, lo=-2.0, hi=1.5, alto=24):
    """Estimación y su intervalo del 95 %: filas = [(nombre, b, se, bloque)]; una raya entre bloques."""
    H = alto * len(filas) + 34
    x = lambda v: ml + (v - lo) / (hi - lo) * (W - ml - 12)
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(etiqueta)}">']
    for t in np.arange(lo, hi + 0.01, 0.5):
        o.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="0" y2="{H - 22}" stroke="var(--grid)"/>'
                 f'<text x="{x(t):.1f}" y="{H - 8}" text-anchor="middle" font-size="11">{sg(t) if t else "0"}</text>')
    o.append(f'<line x1="{x(0):.1f}" x2="{x(0):.1f}" y1="0" y2="{H - 22}" stroke="var(--fg)" stroke-dasharray="3 3"/>')
    prev = None
    for i, (nom, b, se, bl) in enumerate(filas):
        y = 6 + i * alto + alto / 2
        if prev is not None and bl != prev:
            o.append(f'<line x1="0" x2="{W}" y1="{y - alto / 2:.1f}" y2="{y - alto / 2:.1f}" stroke="var(--grid)"/>')
        prev = bl
        a, z = max(lo, b - 1.96 * se), min(hi, b + 1.96 * se)
        o.append(f'<text x="{ml - 8}" y="{y + 4:.1f}" text-anchor="end" class="lab" font-size="12">{esc(nom)}</text>'
                 f'<line x1="{x(a):.1f}" x2="{x(z):.1f}" y1="{y:.1f}" y2="{y:.1f}" stroke="var(--vox)" stroke-width="3" stroke-linecap="round"/>'
                 f'<circle cx="{x(b):.1f}" cy="{y:.1f}" r="5" fill="var(--vox)" stroke="var(--bg)" stroke-width="1.5"><title>{esc(nom)}: {sg(b, 2)} puntos (de {sg(b - 1.96 * se, 2)} a {sg(b + 1.96 * se, 2)})</title></circle>')
    o.append('</svg>')
    return ''.join(o)


g_bruto = figura(f'Vox sube {p(COA["d"])} puntos donde gobierna con el PP y {p(RESTO["d"])} en el resto',
                 'Cambio del voto a Vox entre las generales de 2023 y el 29N, en puntos sobre los votos válidos, sumando los votos de cada grupo de municipios',
                 barras([(f'Gobiernos PP-Vox ({COA["n"]})', COA['d'], 'var(--vox)', sg(COA['d'])),
                         (f'Alcaldes de Vox ({ALC["n"]})', ALC['d'], 'var(--vox)', sg(ALC['d'])),
                         (f'Coaliciones rotas ({ROT["n"]})', ROT['d'], 'color-mix(in srgb,var(--vox) 55%,var(--bg))', sg(ROT['d'])),
                         ('Resto de España', RESTO['d'], 'var(--otros)', sg(RESTO['d']))],
                        5, 'Cambio de Vox por grupo de municipios', W=420, ml=170),
                 'Fuente: Ministerio del Interior, escrutinio provisional del 29N y resultados de 2023, sin voto exterior. Listas: Newtral y Público. Sin Santa Cruz de Tenerife, donde Vox no se presentó en 2023. Cálculo propio.',
                 tabla=(['Grupo', 'Municipios', 'Electores', 'Vox 2023', 'Vox 29N', 'Cambio'],
                        [[nm, n(d['n']), n(d['el']), p(d['v23']) + ' %', p(d['v26']) + ' %', sg(d['d'])] for nm, d in
                         (('Gobiernos PP-Vox', COA), ('Alcaldes de Vox', ALC), ('Coaliciones rotas', ROT), ('Resto de España', RESTO))]))
TOP = coa.sort_values('el', ascending=False).head(20)
g_tabla = figura('Las ciudades donde gobiernan PP y Vox', 'Voto a Vox en 2023 y el 29N y cambio en puntos, frente al cambio en el resto de su provincia. Los veinte municipios con más electores',
                 '', 'Fuente: Ministerio del Interior, sin voto exterior. «Resto de la provincia»: los municipios de la provincia fuera de las tres listas. Cálculo propio.',
                 tabla=(['Municipio', 'Electores', 'Vox 2023', 'Vox 29N', 'Cambio', 'Resto de la provincia'],
                        [[NOMM[c] + (' *' if c in DUD else ''), n(int(r.el)), p(r.v23) + ' %', p(r.v26) + ' %', sg(r.dv), sg(r.rp)] for c, r in TOP.iterrows()]))
filas_f = [(et, *r['COA'], bl) for et, r, bl in ESPEC]
g_int = figura('Lo mires como lo mires, la diferencia ronda el cero',
               'Cuántos puntos más (o menos) sube Vox en los ayuntamientos que gobierna con el PP que en municipios comparables. El punto es la estimación; la raya, el margen del 95 %. Si la raya cruza el cero, no hay diferencia demostrable',
               intervalos(filas_f, 'Diferencia de la subida de Vox en los gobiernos PP-Vox según el modelo'),
               'Regresión del cambio de Vox (2023-29N) por municipio, ponderada por electores salvo donde se indica, con errores agrupados por provincia. Controles acumulados de arriba abajo; en el segundo bloque, el modelo principal cambiando una cosa. Fuente: Interior e INE. Cálculo propio.',
               tabla=(['Especificación', 'Diferencia (puntos)', 'Margen del 95 %', 'Ayuntamientos PP-Vox'],
                      [[et, sg(r['COA'][0], 2), f'{sg(r["COA"][0] - 1.96 * r["COA"][1], 2)} a {sg(r["COA"][0] + 1.96 * r["COA"][1], 2)}', n(r['n']['COA'])] for et, r, _ in ESPEC]))
g_plac = figura('Antes de gobernar, tampoco se distinguían',
                'Diferencia frente a municipios comparables, en puntos, con el modelo principal: lo que pasa entre 2023 y el 29N, con Vox ya en el gobierno, lo que pasó entre 2019 y 2023, antes, y el cambio del PP',
                intervalos([('2023-29N, Vox (gobernando)', *PRINCIPAL['COA'], 'a'), ('2019-2023, Vox (antes)', *PRE_R['COA'], 'a'),
                            ('2023-29N, PP (gobernando)', *PP_R['COA'], 'b')], 'Placebo: la diferencia antes de gobernar', lo=-1.0, hi=1.0),
                'Regresión ponderada por electores con efectos fijos de provincia, controles de voto previo, estudios, renta y tamaño; errores agrupados por provincia. 2019: generales de noviembre. Fuente: Interior e INE. Cálculo propio.')
g_gem = figura('Frente a sus pueblos gemelos',
               f'Subida media de Vox en los {coa.shape[0]} ayuntamientos PP-Vox y en 5.000 sorteos de municipios de la misma provincia y tamaño parecido, sin Vox en el gobierno',
               barras([('Ayuntamientos PP-Vox', COA_POND, 'var(--vox)', sg(COA_POND, 2)), ('Gemelos (media)', GEM, 'var(--otros)', sg(GEM, 2)),
                       ('Gemelos (5 % más bajo)', GEM5, 'color-mix(in srgb,var(--otros) 50%,var(--bg))', sg(GEM5, 2)),
                       ('Gemelos (5 % más alto)', GEM95, 'color-mix(in srgb,var(--otros) 50%,var(--bg))', sg(GEM95, 2))], 5, 'Placebo de municipios gemelos', W=420, ml=170),
               'Media ponderada por electores del cambio de Vox, en puntos. Cada gemelo: un municipio de la misma provincia con entre la mitad y el doble de electores, fuera de las listas. Fuente: Interior. Cálculo propio.')
g_cc = figura('En las comunidades, la misma subida donde Vox gobierna que donde se fue en 2024',
              'Cambio del voto a Vox entre 2023 y el 29N, en puntos, sumando los votos de cada grupo; la diferencia frente a municipios comparables, en la tabla',
              barras([(f'PP-Vox, 2026 (4): bruto', CC['GOB']['d'], 'var(--vox)', sg(CC['GOB']['d'])),
                      ('Vox salió en 2024 (2): bruto', CC['F24']['d'], 'color-mix(in srgb,var(--vox) 55%,var(--bg))', sg(CC['F24']['d'])),
                      ('Resto: bruto', CC['RESTO']['d'], 'var(--otros)', sg(CC['RESTO']['d']))], 5.5, 'Cambio de Vox por grupo de comunidades', W=420, ml=190),
              'Las cuatro con Vox en el gobierno: Andalucía, Aragón, Castilla y León y Extremadura; donde salió en julio de 2024 y no ha vuelto: Comunitat Valenciana y Región de Murcia. Sin Santa Cruz de Tenerife. Fuente: Interior. Cálculo propio.',
              tabla=(['Grupo', 'Cambio bruto', 'Diferencia ajustada frente al resto', 'Margen del 95 %'],
                     [['Gobierno PP-Vox (4)', sg(CC['GOB']['d']), sg(CC_R['GOB'][0], 2), f'{sg(CC_R["GOB"][0] - 1.96 * CC_R["GOB"][1], 2)} a {sg(CC_R["GOB"][0] + 1.96 * CC_R["GOB"][1], 2)}'],
                      ['Vox salió en 2024 (2)', sg(CC['F24']['d']), sg(CC_R['F24'][0], 2), f'{sg(CC_R["F24"][0] - 1.96 * CC_R["F24"][1], 2)} a {sg(CC_R["F24"][0] + 1.96 * CC_R["F24"][1], 2)}']]))

# mapa: los municipios de las tres listas, según suban más o menos que el resto de su provincia
RPROV_T = {pr: suma(pool[pool.prov == pr])['d'] for pr in df.prov.unique()}
lst = df[df.g != 'RESTO'].assign(rp=lambda x: x.prov.map(RPROV_T))
COLM, EXTRA = {}, {}
GNOM = {'COA': 'Gobierno PP-Vox', 'ALC': 'Alcalde de Vox', 'ROT': 'Coalición PP-Vox rota'}
for c, r in lst.iterrows():
    COLM[c] = 'var(--d1)' if r.dv > r.rp else 'var(--d0)'
    EXTRA[c] = f'{GNOM[r.g]}{" (dudoso)" if c in DUD else ""}. Vox {sg(r.dv)} puntos; resto de la provincia, {sg(r.rp)}'
ESTILO_M = '<style>[data-m29="vg"]{--d1:var(--vox);--d0:#6b6b6b}[data-m29="vg"] path.mk{stroke:var(--fg);stroke-width:.6}</style>'
D = {'M29': {'vg': {'modo': 'lista', 'cods': list(lst.index), 'colores': COLM, 'extra': EXTRA, 'marca': list(lst.index), 'solo': sorted(set(R.PROV_NOMBRE) - {'35', '38'}),
                    'etiqueta': 'Municipios donde gobierna o gobernó Vox'}}}
N_MAS_T = int((lst.dv > lst.rp).sum())
g_mapa = figura(f'Donde gobierna Vox, sube más que su provincia en {N_MAS_T} municipios y menos en {len(lst) - N_MAS_T}',
                'Los 121 municipios de las tres listas: en verde, Vox sube más que en el resto de su provincia; en gris oscuro, menos. Pasa el dedo o el ratón para ver los votos y el porcentaje de cada candidatura',
                mapa29n.caja('vg'),
                'Fuente: Ministerio del Interior, sin voto exterior. Listas: Newtral (alcaldes de Vox) y Público (gobiernos PP-Vox y coaliciones rotas). Muchos son pueblos muy pequeños y apenas se ven: la tabla de arriba da los mayores. Cálculo propio.',
                leyenda=[('Vox sube más que su provincia', 'var(--vox)'), ('Sube menos', '#6b6b6b')])

# ---------------------------------------------------------------- texto
CINCO = 100 * coa.loc[["46250", "47186", "03065", "28005", "12040"]].el.sum() / COA["el"]
assert 45 < CINCO < 50
VLL, TOL, ELX, TAL = (coa.loc[c] for c in ('47186', '45168', '03065', '45165'))
CAP_R = reg(df[~df.cap])
# cifras del texto, con nombre (para la verificación)
B_LO = B - 1.96 * SE
SIN_DUD_B = reg(df[~df.dud])['COA'][0]
CAP_B = CAP_R['COA'][0]
B5000 = reg(df[df.el >= 5000])['COA'][0]
VLL_DV, VLL_RP, TOL_DV, TOL_RP, ELX_DV, TAL_DV = VLL.dv, VLL.rp, TOL.dv, TOL.rp, ELX.dv, TAL.dv
N_MAS = coa.shape[0] - N_MENOS
N_POS = N_ESP - N_NEG
POS1_B, POS1_LO, POS1_HI = POS1[0], POS1[0] - 1.96 * POS1[1], POS1[0] + 1.96 * POS1[1]
EST10 = abs(EST_B * 10)
PRE_B = PRE_R['COA'][0]
PRE_COA, PRE_RESTO = PRE_BRUTO['COA'], PRE_BRUTO['RESTO']
PP_B, PP_LO, PP_HI = PP_R['COA'][0], PP_R['COA'][0] - 1.96 * PP_R['COA'][1], PP_R['COA'][0] + 1.96 * PP_R['COA'][1]
ALC_PRE_B = ALC_PRE['ALC'][0]
CCG_B, CCG_LO, CCG_HI = CC_R['GOB'][0], CC_R['GOB'][0] - 1.96 * CC_R['GOB'][1], CC_R['GOB'][0] + 1.96 * CC_R['GOB'][1]
CCF_B = CC_R['F24'][0]
N_GOB = len(GOB)
N_TOP = len(TOP)
cuerpo = f'''
<p data-tipo="dato">En los {COA["n"]} ayuntamientos donde el PP gobierna con Vox desde las municipales de 2023, con nombre y apellidos en las listas publicadas, Vox pasó del {p(COA["v23"])} % de los votos válidos en las generales de 2023 al {p(COA["v26"])} % el 29N: {p(COA["d"])} puntos más. En el resto de España, sin Santa Cruz de Tenerife, donde Vox no se presentó en 2023, subió {p(RESTO["d"])}. Los ayuntamientos donde Vox gobierna no se distinguen del resto en su voto: ni más subida ni menos.</p>
<p data-tipo="dato">La comparación aguanta todo lo que le hemos echado. Frente a municipios de la misma provincia, con el mismo voto previo a Vox, los mismos estudios, la misma renta y el mismo tamaño, la diferencia es de {sg(B, 2)} puntos, con un margen que va de {sg(B - 1.96 * SE, 2)} a {sg(SUP, 2)}. Probamos {N_ESP} variantes del cálculo: la diferencia va de {sg(B_MIN, 2)} a {sg(B_MAX, 2)} puntos y solo en una, la más pobre en controles, asoma una subida mayor.</p>
<div class="resumen"><b>En corto</b><ul>
<li>Ayuntamientos PP-Vox: Vox sube {p(COA["d"])} puntos; resto de España, {p(RESTO["d"])}.</li>
<li>Con controles (misma provincia, voto previo, estudios, renta y tamaño): {sg(B, 2)} puntos, entre {sg(B - 1.96 * SE, 2)} y {sg(SUP, 2)}.</li>
<li>De {coa.shape[0]} ayuntamientos, Vox sube menos que el resto de su provincia en {N_MENOS} y más en {coa.shape[0] - N_MENOS}: como a cara o cruz.</li>
<li>Antes de gobernar (2019-2023), esos municipios tampoco se distinguían: {sg(PRE_R["COA"][0], 2)} puntos.</li>
<li>En las comunidades, Vox sube lo mismo donde gobierna desde 2026 que donde dejó el gobierno en 2024.</li>
</ul></div>
{g_bruto}
<h2>Qué se compara</h2>
<p data-tipo="contexto">No existe un registro oficial de los gobiernos municipales con Vox. Hemos reunido tres listas. La primera, los 39 alcaldes de Vox del recuento de <a href="{NEWTRAL}">Newtral</a> del 17 de febrero de 2026 (<a href="{NEWTRAL_DATOS}">datos</a>). La segunda, los ayuntamientos que PP y Vox gobiernan juntos según <a href="{PUBLICO}">Público</a>, que el 4 de abril de 2026 los cifraba en 97 y daba el nombre de unos setenta; añadimos Arganda del Rey, que cita Newtral. Son {COA["n"]}. La tercera, ocho coaliciones que se rompieron después de 2023, según <a href="{PUBLICO_ROT}">Público</a>: {", ".join(NOMM[c] for c in lst[lst.g == "ROT"].index)}.</p>
<p data-tipo="contexto">La lista no está completa: Público habla de 23 municipios en la Comunidad de Madrid y nombra 10, y de 9 en Aragón con 6 nombres. Seis casos tienen dudas, porque solo los recoge una fuente o el nombre no es claro (Público escribe «Villanueva de Odón»; hemos tomado Villanueva de la Cañada): {", ".join(sorted(NOMM[c] for c in DUD))}. Sacarlos no cambia nada: la diferencia queda en {sg(reg(df[~df.dud])["COA"][0], 2)} puntos.</p>
<p data-tipo="contexto">Medimos el cambio del voto a Vox entre las generales del 23 de julio de 2023, un mes después de que se formaran esos gobiernos, y las del 29 de noviembre de 2026: tres años largos de gestión. Los gobiernos PP-Vox suman {n(COA["el"])} electores, casi la mitad en cinco ciudades: Valencia, Valladolid, Elche, Alcalá de Henares y Castellón de la Plana.</p>
{g_tabla}
<h2>Ni en las ciudades ni en los pueblos</h2>
<p data-tipo="dato">Entre las ciudades no hay una pauta. En Valladolid, donde Vox comparte gobierno con el PP, subió {p(VLL.dv)} puntos, frente a {p(VLL.rp)} en el resto de la provincia; en Toledo, {p(TOL.dv)}, frente a {p(TOL.rp)}. En Elche, en cambio, ganó {p(ELX.dv)}, y en Talavera de la Reina, {p(TAL.dv)}, por encima de sus provincias. De los {coa.shape[0]} ayuntamientos PP-Vox, Vox sube menos que el resto de su provincia en {N_MENOS} y más en {coa.shape[0] - N_MENOS}.</p>
<p data-tipo="dato">Las capitales tiran algo hacia abajo, pero sin ellas la diferencia es casi nula: {sg(CAP_R["COA"][0], 2)} puntos. Con solo los municipios de 5.000 electores o más, {sg(reg(df[df.el >= 5000])["COA"][0], 2)}.</p>
{g_mapa}
<h2>{n(N_ESP)} formas de mirarlo</h2>
<p data-tipo="patron">Comparar sin más los ayuntamientos de Vox con el resto engaña, porque no son municipios cualquiera: Vox ya sacaba en ellos el {p(COA["v23"])} % en 2023, frente al {p(RESTO["v23"])} % del resto, y son, de media, más grandes. Por eso el cálculo compara cada ayuntamiento con municipios de su provincia parecidos en voto previo a Vox, estudios, renta y tamaño. Los estudios pesan: con lo demás igual, cada diez puntos más de población con estudios superiores van con {p(abs(EST_B * 10))} puntos menos de subida de Vox, como ya vimos {L("vox-renta-estudios-29n", "sección a sección")}.</p>
<p data-tipo="patron">El gráfico muestra doce de esas variantes: añadiendo los controles de uno en uno y cambiando, sobre el modelo principal, una cosa cada vez: comparar dentro de la comunidad en vez de la provincia, dar a cada municipio el mismo peso, quitar las capitales, los pueblos pequeños o los casos dudosos. En total hemos probado {N_ESP}. La diferencia es negativa en {N_NEG} y positiva en {N_ESP - N_NEG}, casi siempre a pocas décimas del cero. Solo en una sale una subida mayor que el margen de error: sin capitales, dando a cada municipio el mismo peso y controlando solo el voto previo, {sg(POS1[0], 2)} puntos (margen de {sg(POS1[0] - 1.96 * POS1[1], 2)} a {sg(POS1[0] + 1.96 * POS1[1], 2)}). En cuanto se añaden los estudios y la renta, desaparece. Con tantas pruebas, que alguna roce el límite es lo esperable por puro azar.</p>
{g_int}
<p data-tipo="patron">Lo que sí se puede decir es cuánto, como mucho: con el modelo principal, gobernar con el PP no se asocia con más de {n(SUP, 1)} puntos de subida adicional de Vox. Y tampoco con un castigo grande: el margen llega a {sg(B - 1.96 * SE, 2)}.</p>
<h2>La prueba del antes</h2>
<p data-tipo="patron">Si esos municipios ya iban por su cuenta antes de que Vox entrara a gobernar, la comparación no valdría. Lo comprobamos con el cambio entre las generales de noviembre de 2019 y las de julio de 2023, antes de que Vox gobernara allí (los gobiernos municipales se formaron en junio de 2023). En bruto, Vox bajó más en ellos ({sg(PRE_BRUTO["COA"])} puntos, frente a {sg(PRE_BRUTO["RESTO"])} en el resto), porque partía más alto. Con los mismos controles, la diferencia es de {sg(PRE_R["COA"][0], 2)} puntos: se movían igual que sus vecinos.</p>
<p data-tipo="patron">Tampoco se ve nada en el socio. El PP, en esos mismos ayuntamientos, cambió {sg(PP_R["COA"][0], 2)} puntos respecto a municipios comparables, con un margen de {sg(PP_R["COA"][0] - 1.96 * PP_R["COA"][1], 2)} a {sg(PP_R["COA"][0] + 1.96 * PP_R["COA"][1], 2)}.</p>
{g_plac}
<h2>Frente a sus gemelos</h2>
<p data-tipo="patron">Una última prueba, sin modelo: a cada ayuntamiento PP-Vox le buscamos un gemelo al azar en su provincia, con entre la mitad y el doble de electores, y repetimos el sorteo 5.000 veces. En los gemelos, Vox sube de media {p(GEM)} puntos; en el 90 % de los sorteos, entre {p(GEM5)} y {p(GEM95)}. En los ayuntamientos de Vox, {p(COA_POND)}: dentro de lo normal. Un {n(GEM_PCT, 0)} % de los sorteos da una subida menor.</p>
{g_gem}
<h2>Las alcaldías de Vox: demasiado pequeñas para saberlo</h2>
<p data-tipo="dato">Los 39 municipios con alcalde de Vox suman {n(ALC["el"])} electores; la mitad tiene menos de {n(ALC_MED_EL)}. Vox subió en ellos {p(ALC["d"])} puntos, del {p(ALC["v23"])} % al {p(ALC["v26"])} %. Son pueblos donde un puñado de votos mueve varios puntos, y no se comportaban como sus vecinos ya antes: entre 2019 y 2023, a Vox le fue {p(ALC_PRE["ALC"][0])} puntos mejor en ellos que a municipios comparables. Con estos datos no se puede decir si tener alcalde ayuda a Vox o no.</p>
<p data-tipo="dato">En las ocho coaliciones rotas, Vox subió {p(ROT["d"])} puntos, también como el resto. Cómo se rompieron y cuándo varía mucho de un caso a otro, y ocho municipios no dan para más.</p>
<h2>Las comunidades: lo mismo donde gobierna que donde se fue</h2>
<p data-tipo="dato">En {L("ccaa-gobierno-pp-vox-voto-elecciones-generales-29n", "las cuatro comunidades donde gobierna con el PP")}, Andalucía, Aragón, Castilla y León y Extremadura, Vox subió {p(CC["GOB"]["d"])} puntos, más que en el resto de España ({p(CC["RESTO"]["d"])}). Pero subió casi lo mismo ({p(CC["F24"]["d"])}) en la Comunitat Valenciana y la Región de Murcia, de cuyos gobiernos salió en julio de 2024 (<a href="{MAZON24}">Valencia</a>, <a href="{MIRAS24}">Murcia</a>) y a los que no ha vuelto: el Consell de Juanfran Pérez Llorca, formado en diciembre de 2025, es todo del PP, con Vox apoyando desde fuera (<a href="{LLORCA25}">elDiario.es</a>).</p>
<p data-tipo="patron">Con los mismos controles, municipio a municipio, la diferencia de las cuatro es de {sg(CC_R["GOB"][0], 2)} puntos (margen de {sg(CC_R["GOB"][0] - 1.96 * CC_R["GOB"][1], 2)} a {sg(CC_R["GOB"][0] + 1.96 * CC_R["GOB"][1], 2)}), y la de las dos que dejó, {sg(CC_R["F24"][0], 2)}. Si el gobierno explicara la subida, las dos comunidades donde Vox se fue no deberían parecerse a las cuatro donde está. Además, Vox entró en esos gobiernos en 2026, pocos meses antes del 29N, y con cuatro comunidades no se puede separar el efecto de gobernar del de la región.</p>
{g_cc}
<h2>Lo que dicen los partidos y la investigación</h2>
<p data-tipo="contexto">Santiago Abascal lo planteó como un examen en la asamblea de Vox del 27 de junio: «ahora llega la hora de la verdad, de gobernar». «Las miradas van a estar puestas en nosotros», añadió, según <a href="{ABASCAL}">El Independiente</a>. En la misma intervención avisó al PP: «os pido valentía para que si llega el momento, seamos capaces de abandonar».</p>
<p data-tipo="contexto">En el PP, la lectura era la contraria. La presidenta de Extremadura, María Guardiola (PP), dijo de Vox en la Cope: «Ya han estado en el Gobierno y la verdad es que no aguantaron ni un año». Y el presidente de Aragón, Jorge Azcón (PP): «Si quisiera entrar no se hubiera ido». Las dos frases, en <a href="{ELDIARIO}">elDiario.es</a>, que el 27 de diciembre de 2025 tituló que Vox «rentabiliza su salida de los gobiernos autonómicos».</p>
<p data-tipo="contexto">La ciencia política lleva veinte años con la pregunta. Reinhard Heinisch la resumió en el título de un artículo de 2003, «<a href="{HEINISCH}">Success in opposition – failure in government</a>» (éxito en la oposición, fracaso en el gobierno). Tjitske Akkerman y Sarah de Lange revisaron después los partidos de derecha radical que entraron en gobiernos de Europa occidental y concluyeron que «they do not run a higher risk of losing votes after government participation than other parties» (no corren más riesgo de perder votos tras gobernar que otros partidos) y que «some radical right parties experienced great losses, while others won additional support» (<a href="{AKKERMAN}">Government and Opposition, 2012</a>).</p>
<p data-tipo="contexto">Tras las municipales de 2023, el politólogo Juan Rodríguez Teruel ya advertía de que la expansión institucional de Vox no tenía por qué ir pareja a la electoral: «It is not so clear that his institutional expansion indicates in the same way an electoral expansion» (<a href="{TERUEL}">Agenda Pública</a>). Y Eduardo Bayón apuntaba en 2022 que, «allí donde el PP tiene candidatos sólidos», «que sustentan el poder y compiten bien contra Vox», a Vox «les cuesta» (<a href="{BAYON}">Público</a>). El 29N, en los ayuntamientos que comparten, ni una cosa ni otra: el PP y Vox se movieron como en municipios parecidos.</p>
<h2>Lo que no se puede decir</h2>
<p data-tipo="patron">Que gobernar no le cambie el voto a Vox es lo que se ve en estos municipios, no una ley. Con {COA["n"]} ayuntamientos, una diferencia de medio punto arriba o abajo podría pasar desapercibida. Las generales se deciden sobre todo por la campaña nacional, y el voto municipal puede moverse de otra forma: las municipales de 2027 serán la prueba de verdad. Tampoco sabemos qué pasa en los ayuntamientos PP-Vox que las listas no nombran. Y son datos por municipio, no por persona: no dicen qué votó cada vecino.</p>
<p data-tipo="contexto">La metodología, los controles y las {N_ESP} variantes están al pie. Cómo cambió el voto de cada partido en todos los municipios, en {L("vuelcos-municipios-elecciones-generales-29n", "la pieza de los vuelcos")}; de dónde salen los votos nuevos de Vox, en {L("de-donde-salen-votos-vox-29n", "esta otra")}.</p>
'''
preguntas = [
    ('¿Sube más Vox donde gobierna?', f'No de forma medible. En los {COA["n"]} ayuntamientos que gobierna con el PP, subió {p(COA["d"])} puntos entre 2023 y el 29N; en el resto de España, {p(RESTO["d"])}. Con controles, la diferencia es de {sg(B, 2)} puntos.'),
    ('¿Y donde tiene alcalde?', f'Son 39 pueblos con {n(ALC["el"])} electores en total: subió {p(ALC["d"])} puntos, pero son demasiado pequeños para sacar conclusiones.'),
    ('¿Y en las comunidades con gobierno PP-Vox?', f'Subió {p(CC["GOB"]["d"])} puntos, más que en el resto, pero casi lo mismo ({p(CC["F24"]["d"])}) en la Comunitat Valenciana y Murcia, de cuyos gobiernos salió en 2024.'),
]
enlaces = (f'{L("ccaa-gobierno-pp-vox-voto-elecciones-generales-29n", "Las comunidades de PP y Vox, el 29N")} · '
           f'{L("vox-renta-estudios-29n", "Vox crece más donde hay menos universitarios")} · '
           f'<a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026</a>')
foot = (f'Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados por mesa de 2023 y por municipio de las generales de noviembre de 2019, sin voto exterior; '
        f'INE (renta 2023 del Atlas de Renta, estudios superiores, paro, edad y extranjeros del Censo 2021). Sin Santa Cruz de Tenerife. '
        f'Modelo principal: regresión del cambio de Vox por municipio, ponderada por electores, con efectos fijos de provincia y como controles el voto a Vox en 2023, '
        f'el % con estudios superiores, el logaritmo de la renta por unidad de consumo y el de los electores; errores agrupados por provincia. '
        f'{PRINCIPAL["n"]["COA"]} de los {COA["n"]} ayuntamientos PP-Vox y {PRINCIPAL["n"]["ALC"]} de las 39 alcaldías tienen datos de renta. '
        'Script: actualidad/src/resumenes/vox_gobierna_29n.py.')
TITULO = f'Vox no sube más donde gobierna: en los ayuntamientos que comparte con el PP ganó {p(COA["d"])} puntos el 29N y {p(RESTO["d"])} en el resto'
DEK = (f'Con controles, la diferencia es de {sg(B, 2)} puntos, y solo una de las {N_ESP} variantes del cálculo da una subida mayor que el margen de error. '
       f'En las comunidades, Vox sube lo mismo donde gobierna que donde dejó el gobierno en 2024.')
datos_js = '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS + '</script>\n'
pieza(SLUG, 'Vox, donde gobierna', TITULO, DEK, '1 de diciembre de 2026', mapa29n.ESTILO + POP_ESTILO + ESTILO_M + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(TITULO); print(DEK)
print({k: (round(v['d'], 2), v['n'], v['el']) for k, v in GR.items()})
print('principal', PRINCIPAL); print('rango', N_ESP, B_MIN, B_MAX, N_NEG, 'pre', PRE_R['COA'], 'pp', PP_R['COA'], 'gem', COA_POND, GEM, GEM5, GEM95, GEM_PCT, 'menos', N_MENOS, 'mapa', N_MAS_T)
print('cc', {k: round(v['d'], 2) for k, v in CC.items()}, CC_R, CC_PRE, 'alc', ALC_R['ALC'], ALC_PRE['ALC'], 'est', EST_B)
