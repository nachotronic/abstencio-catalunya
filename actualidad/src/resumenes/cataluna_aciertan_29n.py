"""Los municipios catalanes que siempre votan al ganador de Cataluña en las generales (Nacho, 30-11-2026 11:26: «Hay algún
municipio que siempre acierte el resultado de catalunya en las generales?»; 11:29: «Hazme una pieza rápida»).

Mismo criterio que pueblos_aciertan.py y actualidad/src/historia/datos.py (D['ohio']), aplicado a Cataluña: ganador de
Cataluña = familia con más votos sumando los municipios catalanes (sin voto exterior); acierta el municipio cuyo partido más
votado es esa familia; un empate de los dos primeros no cuenta como acierto. Familias del histórico de Interior: el PSC va
con el PSOE, CiU con Junts y En Comú Podem con Sumar. 1977-2023: generales/datos/historico (municipios_largo y
candidaturas_municipio). 29N: escrutinio provisional del Worker (resultados_29n), con el Frente Amplio como Sumar.
Uso, desde la raíz: python3 actualidad/src/resumenes/cataluna_aciertan_29n.py
"""
import json

import numpy as np
import pandas as pd

import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, RAIZ, barras, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
CAT = ['08', '17', '25', '43']
NP = {k: R.PROV_NOMBRE[k] for k in CAT}
SLUG = 'municipios-aciertan-ganador-cataluna-elecciones-generales-29n'

# ---------------------------------------------------------------- histórico (como historia/datos.py)
H = '/mnt/project-files/generales/datos/historico/'
d = pd.read_csv(H + 'municipios_largo.csv.gz', dtype={'mun_code': str})
c = pd.read_csv(H + 'candidaturas_municipio.csv.gz', dtype={'mun_code': str})
fam = ['PP', 'PSOE', 'VOX', 'SUMAR', 'CS', 'UPYD', 'ERC', 'JUNTS', 'PNV', 'BILDU', 'BNG', 'CC', 'UCD', 'CDS', 'OTROS']
fams = [f for f in fam if f != 'OTROS']
G = d[(d.tipo == 'generales') & d.mun_code.str[:2].isin(CAT)].copy()
cg = c[c.eleccion.str.match(r'^\d') & c.mun_code.str[:2].isin(CAT)]
top = cg.sort_values('votos').groupby(['eleccion', 'mun_code']).tail(1).set_index(['eleccion', 'mun_code'])
emp_pre = cg.sort_values('votos', ascending=False).groupby(['eleccion', 'mun_code']).votos.apply(lambda v: len(v) > 1 and v.iloc[0] == v.iloc[1])
G = G.set_index(['eleccion', 'mun_code']); G['win'] = G.gana
pre = G.index.get_level_values(0) < '2004'; G.loc[pre, 'win'] = top.familia.reindex(G.index[pre]).values
_s = np.sort(G[fams].fillna(0).values, axis=1); G['emp'] = _s[:, -1] == _s[:, -2]
G.loc[pre, 'emp'] = emp_pre.reindex(G.index[pre]).fillna(False).astype(bool).values
G = G.reset_index()
W = G.pivot(index='mun_code', columns='eleccion', values='win')
EM = G.pivot(index='mun_code', columns='eleccion', values='emp').fillna(False).astype(bool)
TOT = G.groupby('eleccion')[fam].sum()
CW = TOT[fams].idxmax(axis=1)
CWP = {e: 100 * TOT.at[e, CW[e]] / TOT.loc[e, fam].sum() for e in TOT.index}

# ---------------------------------------------------------------- 29N
M = R.M26[R.M26.index.str[:2].isin(CAT)]; M = M[M.votantes > 0]
G26 = R.ganadores(M, R.M23.loc[M.index])[0]
T26 = M[[k for k in R.P26 if k in M]].sum()
assert T26.idxmax() == 'PSOE'
W['2026_11'] = G26.reindex(W.index).replace({'FA': 'SUMAR'}); EM['2026_11'] = (G26.reindex(W.index) == 'EMPATE')
CW['2026_11'] = 'PSOE'; CWP['2026_11'] = 100 * T26['PSOE'] / M.candidaturas.sum()
PSC_VAL = 100 * T26['PSOE'] / M.validos.sum()   # % sobre voto válido, como las demás piezas del 29N
EL = list(W.columns)
assert len(EL) == 17 and EL[0] == '1977_06' and EL[-1] == '2026_11'
assert list(CW[EL]) == ['PSOE'] * 10 + ['JUNTS', 'SUMAR', 'SUMAR', 'ERC', 'ERC', 'PSOE', 'PSOE'], list(CW[EL])
OK = W[EL].eq(CW[EL], axis=1) & ~EM[EL]
NOK = OK.sum(axis=1)
CEN = M.censo.reindex(W.index)
nm = lambda k: R.MUNI.at[k, 'municipio'] if k in R.MUNI.index else k
SIEMPRE = list(CEN[NOK == 17].sort_values(ascending=False).index)
CASI = list(CEN[NOK == 16].sort_values(ascending=False).index)
assert [nm(k) for k in SIEMPRE] == ['Reus', 'Montgat', 'Sant Joan de Vilatorrada', 'Sant Vicenç de Castellet', 'Ulldecona', 'Òdena', 'Vallmoll', "Riba-roja d'Ebre"], [nm(k) for k in SIEMPRE]
assert len(CASI) == 7
FALLO = {k: next(e for e in EL if not OK.at[k, e]) for k in CASI}
NMUN = int(W.index.isin(M.index).sum())
DIST = NOK[W.index.isin(M.index)].value_counts().to_dict()
REUS = SIEMPRE[0]
YR = lambda e: {'2019_04': 'abril de 2019', '2019_11': 'noviembre de 2019', '2015_12': '2015', '2016_06': '2016'}.get(e, e[:4])
NOMF = {'PSOE': 'PSC', 'JUNTS': 'CiU', 'SUMAR': 'En Comú Podem', 'ERC': 'ERC', 'UCD': 'UCD', 'PP': 'PP'}
def NE(f, e):   # nombre de la familia en cada elección: el PSUC en 1977-1986, el Pacte Democràtic en 1977
    if f == 'SUMAR' and e < '1989': return 'PSUC'
    if f == 'SUMAR' and e < '2015': return 'IC'
    if f == 'JUNTS' and e < '1979': return 'Pacte Democràtic'
    if f == 'JUNTS' and e >= '2016_06': return 'Junts'
    return NOMF.get(f, f)
assert top.at[('1977_06', '08054'), 'siglas'] == 'PSUC-PCE' and top.at[('1977_06', '08158'), 'siglas'] == 'PSUC-PCE'
COLF = {'PSOE': R.col('PSOE'), 'JUNTS': R.col('JUNTS'), 'SUMAR': R.col('FA'), 'ERC': R.col('ERC'), 'UCD': '#2e7d32', 'PP': R.col('PP')}
V26 = lambda k, f: 100 * M.at[k, f] / M.at[k, 'validos']

# ---------------------------------------------------------------- perfil de los ocho y parecido del voto con Cataluña
PF = pd.read_csv(RAIZ / 'generales-2026/descargas/municipios.csv', dtype={'mun_code': str},
                 usecols=['mun_code', 'poblacion', 'renta_uc', 'edad_media', 'extranjeros', 'estudios_sup_2021', 'paro_2021']).set_index('mun_code')
PC = PF[PF.index.str[:2].isin(CAT)]
POND = lambda c: float((PC[c] * PC.poblacion)[PC[c].notna()].sum() / PC.poblacion[PC[c].notna()].sum())
CATP = {c: POND(c) for c in ['renta_uc', 'edad_media', 'extranjeros', 'estudios_sup_2021', 'paro_2021']}
fam26 = lambda k: R.familia(k) or k
FV = {}
for k in R.P26:
    if k in M:
        FV[fam26(k)] = FV.get(fam26(k), 0) + M[k]
FV = pd.DataFrame(FV)
FP = FV.div(M.validos, axis=0) * 100
CATV = FV.sum() / M.validos.sum() * 100
DIS = ((FP - CATV).abs().sum(axis=1) / 2).sort_values()      # índice de disimilitud con el voto de Cataluña el 29N, todas las candidaturas
PUESTO = {k: int(list(DIS.index).index(k)) + 1 for k in SIEMPRE + CASI}
MED_DIS = float(DIS.median())
REUS_DIS, REUS_PUESTO = float(DIS[REUS]), PUESTO[REUS]
N_DIS_MENOS_REUS = int((DIS < DIS[REUS]).sum())
OCHO_MEJOR_MEDIANA = sum(1 for k in SIEMPRE if DIS[k] < MED_DIS)
G26V = lambda k: sorted([(f, float(FP.at[k, f])) for f in FP.columns if FP.at[k, f] > 0], key=lambda x: -x[1])
SENT = next(k for k in CASI if nm(k) == 'Sentmenat')
PAPIOL = next(k for k in CASI if nm(k) == 'El Papiol')
CBISBAL = next(k for k in CASI if nm(k) == 'Castellbisbal')
MARG = lambda k: G26V(k)[0][1] - G26V(k)[1][1]
N_MARG_10 = sum(1 for k in SIEMPRE if MARG(k) < 10)
assert max(G26V(k)[0][1] for k in SIEMPRE) < 40 and N_MARG_10 == 7 and min(SIEMPRE, key=MARG) == SIEMPRE[1]
DV = lambda k: int(FV.at[k, 'PSOE'] - FV.at[k, 'ERC'])
assert G26V(PAPIOL)[0][0] == 'PSOE' and G26V(CBISBAL)[0][0] == 'PSOE' and DV(PAPIOL) == 3 and DV(CBISBAL) == 4
SENT_ERC, SENT_PSC = int(FV.at[SENT, 'ERC']), int(FV.at[SENT, 'PSOE'])
assert SENT_ERC > SENT_PSC
REUS_V = {f: float(FP.at[REUS, f]) for f in ['PSOE', 'ERC', 'PP', 'VOX', 'JUNTS', 'FA']}
assert 9 < REUS_V["PSOE"] - REUS_V["ERC"] < 9.5           # El Nacional: «poc més de nou punts»
REUS23 = {f: float(100 * R.M23.at[REUS, c] / R.M23.at[REUS, 'validos']) for f, c in (('PSOE', 'PSOE'), ('ERC', 'ERC'), ('JUNTS', 'JUNTS'), ('PP', 'PP_NAV'), ('VOX', 'VOX'), ('FA', 'SUMAR'))}
HR = G[G.mun_code == REUS].set_index('eleccion')
HRP = {e: float(100 * HR.at[e, CW[e]] / HR.loc[e, fam].sum()) for e in HR.index}   # % del ganador de Cataluña en Reus, sobre candidaturas
HRP['2026_11'] = float(100 * FV.at[REUS, 'PSOE'] / M.at[REUS, 'candidaturas'])
DIF_REUS = {e: HRP[e] - CWP[e] for e in EL}
MAXD = max(EL, key=lambda e: abs(DIF_REUS[e]))
N_DIF_3 = sum(1 for e in EL if abs(DIF_REUS[e]) < 3)
assert REUS_PUESTO == 21 and OCHO_MEJOR_MEDIANA == 7 and N_DIF_3 == 14 and MAXD == "2015_12" and SENT_ERC - SENT_PSC == 38

# ---------------------------------------------------------------- gráficos
EXTRA = {k: f'Vota al ganador de Cataluña en {int(NOK[k])} de las 17 generales' + ('' if NOK[k] == 17 else f'; falla en {YR(FALLO[k])}') for k in SIEMPRE + CASI}
FUERTE, TENUE = R.col('PSOE'), 'color-mix(in srgb,var(--psoe) 28%,var(--bg))'
D = {'M29': {'oh': {'modo': 'lista', 'solo': CAT, 'geo': 'geo-cataluna.json', 'cods': SIEMPRE + CASI, 'marca': SIEMPRE, 'extra': EXTRA,
                    'colores': {**{k: FUERTE for k in SIEMPRE}, **{k: TENUE for k in CASI}},
                    'etiqueta': 'Municipios que votan al ganador de Cataluña en todas o casi todas las generales'}}}
g_mapa = figura('Los ocho que siempre aciertan y los siete que fallaron una vez',
                'En rojo intenso y con borde, los ocho que han votado al ganador de Cataluña en las 17 generales; en rosa claro, los siete que solo fallaron una. Toca o pasa el ratón por cada municipio para ver cómo votó el 29N',
                mapa29n.caja('oh'), 'Fuente: Ministerio del Interior. Cálculo propio.',
                leyenda=[('Los ocho que han votado al ganador de Cataluña en las 17 generales', FUERTE), ('Los siete que fallaron una vez (Sentmenat, el 29N)', TENUE)])
cab = ['Municipio', 'Electores'] + [YR(e) for e in EL]
fila = lambda k: [nm(k), n(CEN[k])] + [('✓ ' if OK.at[k, e] else '✗ ') + ('Empate' if EM.at[k, e] else NE(W.at[k, e], e)) for e in EL]
g_tabla = figura('Lo que votó cada uno', 'Partido más votado en cada municipio en las 17 generales; ✓ si coincide con el ganador de Cataluña',
                 barras([(nm(k), int(NOK[k]), COLF['PSOE'], f'{int(NOK[k])} de 17') for k in SIEMPRE + CASI], 17, 'Aciertos de cada municipio', W=440, ml=210, separar=True),
                 'Fuente: Ministerio del Interior; 29N, escrutinio provisional. En la tabla, el historial completo.',
                 tabla=(cab, [['Cataluña', ''] + [f'{NE(CW[e], e)} ({p(CWP[e])} %)' for e in EL]] + [fila(k) for k in SIEMPRE + CASI]))
g_gan = figura('Quién ganó en Cataluña en cada generales', 'Partido más votado en Cataluña y su porcentaje del voto a candidaturas, sin el voto exterior',
               barras([(YR(e), CWP[e], COLF[CW[e]], f'{NE(CW[e], e)} {p(CWP[e])} %') for e in EL], max(CWP.values()), 'Ganador de cada generales en Cataluña', W=440, ml=150, separar=True),
               'Fuente: Ministerio del Interior, suma de los municipios catalanes. Cálculo propio. Porcentajes sobre los votos a candidaturas, sin blancos, porque la serie desde 1977 no tiene el voto en blanco de cada municipio; sobre el voto válido, el PSC tuvo el 29N el ' + p(PSC_VAL) + ' %.')

TITULO = 'Reus y otros siete municipios catalanes han votado al ganador de Cataluña en las 17 elecciones generales'
DEK = (f'Montgat, Sant Joan de Vilatorrada, Sant Vicenç de Castellet, Ulldecona, Òdena, Vallmoll y Riba-roja d\'Ebre también acertaron del PSC de 1977 al del 29N, '
       f'pasando por CiU, En Comú Podem y ERC. Lleida solo falló en 1977.')
CITAS = json.load(open(RAIZ / 'actualidad/src/resumenes/datos/citas_cataluna_29n.json', encoding='utf-8'))
U_CRUSET = 'https://www.diaridetarragona.com/reus/183688/teoria-i-practica-de-la-comunicacio-politica-ce13537959.html'
U_ELNAC = 'https://elnacional.cat/ca/politica/psc-guanya-dinou-vint-ciutats-mes-grans-catalunya-excepcio-es-sant-cugat_1733213_102.html'
U_ILLA = 'https://www.diaridetarragona.com/tarragona/273967/illa-pide-penalti-decisivo-29-n-tire-veterano-nunca-falla-evitar-involucion.html'
U_3CAT = 'https://www.3cat.cat/3catinfo/lescrutini-en-directe-els-resultats-de-les-eleccions-generals-2026-a-catalunya/noticia/3442642/'
U_ORRIOLS = 'https://www.publico.es/politica/29-50-ohios-espanoles-sobreviven-23j.html'
pc = lambda x: p(100 * x)
NF = {'PSOE': 'PSC', 'ERC': 'ERC', 'PP': 'PP', 'VOX': 'Vox', 'JUNTS': 'Junts', 'FA': 'Comuns-Front Ampli'}
t3 = lambda k: ', '.join(f'{NF.get(a, a)} {p(b)} %' for a, b in G26V(k)[:3])
cabp = ['Municipio', 'Habitantes', 'Renta por unidad de consumo (€)', 'Edad media', 'Extranjeros (%)', 'Con estudios superiores (%)', 'Parados (%)']
filap = lambda nmb, r: [nmb, n(r['poblacion']), n(r['renta_uc']), p(r['edad_media']), pc(r['extranjeros']), pc(r['estudios_sup_2021']), pc(r['paro_2021'])]
g_perfil = figura('Ocho municipios muy distintos', 'Población, renta, edad, extranjeros, estudios y paro de los ocho que siempre aciertan, frente a la media de Cataluña',
                  barras([(nm(k), float(PF.at[k, 'renta_uc']), COLF['PSOE'], n(PF.at[k, 'renta_uc']) + ' €') for k in SIEMPRE] + [('Cataluña', CATP['renta_uc'], '#8a8486', n(CATP['renta_uc']) + ' €')],
                         max(float(PF.loc[SIEMPRE, 'renta_uc'].max()), CATP['renta_uc']), 'Renta por unidad de consumo', W=440, ml=210, separar=True),
                  'Fuente: INE, Atlas de Distribución de Renta de los Hogares (2023) y Censo de 2021 (estudios, paro y extranjeros); padrón de 2023. Media de Cataluña ponderada por población.',
                  tabla=(cabp, [filap(nm(k), PF.loc[k]) for k in SIEMPRE] + [['Media de Cataluña', '—', n(CATP['renta_uc']), p(CATP['edad_media']), pc(CATP['extranjeros']), pc(CATP['estudios_sup_2021']), pc(CATP['paro_2021'])]]))
g_dis = figura('No solo aciertan el ganador', 'Distancia entre el voto de cada municipio y el de Cataluña el 29N, en puntos: el porcentaje de votantes que tendría que cambiar de papeleta para que votaran igual',
               barras([(nm(k), float(DIS[k]), COLF['PSOE'] if k in SIEMPRE else TENUE, f'{p(DIS[k])} · puesto {PUESTO[k]}') for k in SIEMPRE + CASI] + [('Mediana de Cataluña', MED_DIS, '#8a8486', p(MED_DIS))],
                      max(float(DIS[SIEMPRE + CASI].max()), MED_DIS), 'Distancia con el voto de Cataluña', W=440, ml=210, separar=True),
               f'Fuente: Ministerio del Interior, escrutinio provisional. Índice de disimilitud con todas las candidaturas; el puesto, entre los {n(NMUN)} municipios catalanes (1, el que más se parece).')
cuerpo = f"""<p data-tipo="dato">De los {n(NMUN)} municipios catalanes, ocho han votado al partido que ganó en Cataluña en las 17 elecciones generales desde 1977, incluido el 29N. El mayor es Reus, con {n(CEN[REUS])} electores; los otros siete son Montgat, Sant Joan de Vilatorrada, Sant Vicenç de Castellet, Ulldecona, Òdena, Vallmoll y Riba-roja d'Ebre, de {n(CEN[SIEMPRE[-1]])} a {n(CEN[SIEMPRE[1]])} electores.</p>
<p data-tipo="dato">Para eso han tenido que cambiar de partido con Cataluña, que ha tenido cuatro ganadores distintos en las generales. El PSC ganó las diez primeras generales, de 1977 a 2008; CiU, la de 2011; En Comú Podem, las de 2015 y 2016; ERC, las dos de 2019, y el PSC volvió a ganar en 2023 y el 29N, con el {p(PSC_VAL)} % del voto válido. Los ocho votaron en cada una al ganador.</p>
{g_gan}
<p data-tipo="contexto">{CITAS['psc']['texto']} Según <a href="{U_3CAT}">3Cat</a>, fue una victoria que al PSC no le sirvió de «consol», pero que asumió como una «responsabilitat», y Illa se comprometió a trabajar por «l'estabilitat, la fermesa i la unitat» de Cataluña.</p>
{g_mapa}
<h2>Reus, el termómetro del Baix Camp</h2>
<p data-tipo="dato">El 29N, Reus votó al PSC con el {p(REUS_V["PSOE"])} %, por delante de ERC ({p(REUS_V["ERC"])} %), el PP ({p(REUS_V["PP"])} %), Vox ({p(REUS_V["VOX"])} %) y Junts ({p(REUS_V["JUNTS"])} %). En 2023 el PSC había sacado allí el {p(REUS23["PSOE"])} % y ERC, el {p(REUS23["ERC"])} %: el PSC baja y ERC sube, como en el conjunto de Cataluña.</p>
<p data-tipo="contexto">«També al Prat de Llobregat i a Reus els republicans han estat la segona força, si bé la distància amb els socialistes ha estat ben diferent», escribió <a href="{U_ELNAC}">El Nacional</a> la noche del 29N. «A la capital del Baix Camp, l'avantatge socialista ha estat de poc més de nou punts.»</p>
<p data-tipo="dato">Reus no solo acierta el ganador: el porcentaje que da a ese partido se parece mucho al de Cataluña. En {N_DIF_3} de las 17 generales, la diferencia entre el voto del ganador en Reus y en Cataluña fue de menos de 3 puntos. La mayor fue en 2015, cuando En Comú Podem sacó en Reus {p(abs(DIF_REUS["2015_12"]))} puntos menos que en el conjunto de Cataluña; el 29N, la diferencia fue de {p(abs(DIF_REUS["2026_11"]))} puntos.</p>
<p data-tipo="contexto">Hace casi cuatro años, en una columna sobre la precampaña de las municipales, el periodista Josep Cruset ya lo apuntaba en el <a href="{U_CRUSET}">Diari de Tarragona</a>: «el comportament electoral de Reus cada cop és més similar al de la mitjana catalana».</p>
<p data-tipo="contexto">El PSC eligió la zona para uno de sus actos de campaña. En Tarragona, con la alcaldesa de Reus, Sandra Guaita, entre el público, Salvador Illa pidió el voto para Pedro Sánchez con un símil deportivo: «En las grandes citas, lo mejor es confiar en los veteranos», recogió el <a href="{U_ILLA}">Diari de Tarragona</a>.</p>
<h2>Un voto parecido, no solo un ganador</h2>
<p data-tipo="dato">Para saber si los ocho se parecen de verdad a Cataluña o solo coinciden en el primer puesto, comparamos el reparto completo de su voto con el de Cataluña el 29N. La medida es el porcentaje de votantes que tendría que cambiar de papeleta para que el municipio votara exactamente igual que el conjunto de Cataluña.</p>
<p data-tipo="dato">Reus está a {p(REUS_DIS)} puntos y es el {REUS_PUESTO}.º municipio catalán que más se parece a Cataluña de los {n(NMUN)}. Sant Joan de Vilatorrada es el {PUESTO[SIEMPRE[2]]}.º. Siete de los ocho están por debajo de la mediana de Cataluña ({p(MED_DIS)} puntos). La excepción es Riba-roja d'Ebre, el más pequeño, donde el PSC sacó el {p(FP.at[SIEMPRE[-1], "PSOE"])} %: acierta el ganador, pero con un voto mucho más concentrado ({p(DIS[SIEMPRE[-1]])} puntos, puesto {PUESTO[SIEMPRE[-1]]}).</p>
{g_dis}
<h2>Ocho municipios distintos</h2>
<p data-tipo="patrón">Los ocho no comparten un perfil. Reus tiene {n(PF.at[REUS, "poblacion"])} habitantes y Riba-roja d'Ebre, {n(PF.at[SIEMPRE[-1], "poblacion"])}. Montgat, en el Maresme, tiene una renta de {n(PF.at[SIEMPRE[1], "renta_uc"])} euros por unidad de consumo, por encima de la media catalana ({n(CATP["renta_uc"])}); Ulldecona, en el sur de Tarragona, de {n(PF.at[SIEMPRE[4], "renta_uc"])}, por debajo. En Ulldecona el {pc(PF.at[SIEMPRE[4], "extranjeros"])} % de los vecinos es extranjero; en Òdena, el {pc(PF.at[SIEMPRE[5], "extranjeros"])} %.</p>
<p data-tipo="patrón">Reus es el que más se acerca a la media en casi todo: {n(PF.at[REUS, "renta_uc"])} euros de renta (Cataluña, {n(CATP["renta_uc"])}), {p(PF.at[REUS, "edad_media"])} años de edad media ({p(CATP["edad_media"])}) y un {pc(PF.at[REUS, "extranjeros"])} % de extranjeros ({pc(CATP["extranjeros"])} %). Pero también tiene más paro: el censo de 2021 contaba un {pc(PF.at[REUS, "paro_2021"])} % de parados, frente al {pc(CATP["paro_2021"])} % de Cataluña.</p>
{g_perfil}
<h2>Por qué aciertan unos municipios y otros no</h2>
<p data-tipo="contexto">El politólogo Lluís Orriols (Universidad Carlos III) explicó a <a href="{U_ORRIOLS}">Público</a>, tras las generales de 2023, qué tienen en común los municipios que aciertan el resultado de España: son lugares «en los que ni el PP ni el PSOE ganan con mayorías apabullantes», donde «hay más competitividad [entre fuerzas políticas] y [la población] es más sensibles a los ciclos: cuando un partido está fuerte consigue más votos y esto le hace ganar». Y añadió que, cuando unas elecciones están muy reñidas, el número de municipios que aciertan se reduce.</p>
<p data-tipo="patrón">Los ocho catalanes encajan en esa descripción el 29N: en ninguno el ganador pasa del 40 %, y en { {6: "seis", 7: "siete", 8: "los ocho"}[N_MARG_10]} de ellos los dos primeros están a menos de 10 puntos. Montgat es el más ajustado: {t3(SIEMPRE[1])}.</p>
<p data-tipo="dato">Así votaron los demás el 29N. Sant Joan de Vilatorrada: {t3(SIEMPRE[2])}. Sant Vicenç de Castellet: {t3(SIEMPRE[3])}. Ulldecona: {t3(SIEMPRE[4])}. Òdena: {t3(SIEMPRE[5])}. Vallmoll: {t3(SIEMPRE[6])}. Riba-roja d'Ebre: {t3(SIEMPRE[7])}.</p>
<h2>Los que fallaron una vez</h2>
<p data-tipo="dato">Otros siete acertaron 16 de las 17. Lleida, la mayor, solo falló en 1977, cuando ganó allí la UCD. Vilanova i la Geltrú y Olesa de Montserrat fallaron en 2011, cuando votaron al PSC y ganó CiU; Sant Feliu de Guíxols, en 2000, cuando votó a CiU; Castellbisbal y El Papiol, en 1977, cuando votaron al PSUC, y Sentmenat, ahora.</p>
<p data-tipo="dato">Sentmenat llevaba 16 aciertos seguidos. El 29N votó a ERC por {SENT_ERC - SENT_PSC} votos: {n(SENT_ERC)} frente a {n(SENT_PSC)} del PSC ({t3(SENT)}). En El Papiol y en Castellbisbal el PSC ganó el 29N por {DV(PAPIOL)} y {DV(CBISBAL)} votos: {n(FV.at[PAPIOL, "PSOE"])} frente a {n(FV.at[PAPIOL, "ERC"])} de ERC en El Papiol, y {n(FV.at[CBISBAL, "PSOE"])} frente a {n(FV.at[CBISBAL, "ERC"])} en Castellbisbal.</p>
<p data-tipo="contexto">ERC fue la segunda fuerza en Cataluña. {CITAS['erc']['texto']}</p>
{g_tabla}
<p data-tipo="contexto">Que un municipio acierte siempre no quiere decir que prediga nada: con 17 elecciones y {n(NMUN)} municipios, algunos coinciden con el resultado de Cataluña por casualidad. En toda España, los pueblos que votaron al ganador en todas las generales están en {L("pueblos-que-siempre-aciertan-29n", "esta pieza")}, y cómo les fue el 29N, en {L("pueblos-que-siempre-aciertan-resultado-29n", "esta otra")}.</p>
"""
preguntas = [('¿Qué municipio catalán siempre vota al ganador de Cataluña?', 'Ocho lo han hecho en las 17 generales desde 1977: Reus, Montgat, Sant Joan de Vilatorrada, Sant Vicenç de Castellet, Ulldecona, Òdena, Vallmoll y Riba-roja d\'Ebre.'),
             ('¿Quién ganó las generales en Cataluña?', 'El PSC de 1977 a 2008, en 2023 y el 29N; CiU en 2011; En Comú Podem en 2015 y 2016, y ERC en las dos de 2019.')]
enlaces = f'{L("pueblos-que-siempre-aciertan-29n", "Los pueblos que siempre aciertan")} · {L("pueblos-que-siempre-aciertan-resultado-29n", "Los que siempre aciertan, el 29N")}'
foot = ('Datos: Ministerio del Interior, resultados por municipio de las generales de 1977 a 2023 y escrutinio provisional del 29N, sin el voto exterior. '
        'Ganador de Cataluña: el partido más votado sumando los municipios catalanes. Partidos agrupados por familias: el PSC con el PSOE; el Pacte Democràtic y CiU con Junts, y el PSUC, IC y En Comú Podem con Sumar; cada celda lleva el nombre de la lista de ese año. '
        'Un empate de los dos primeros no cuenta como acierto. Los porcentajes de Cataluña en la serie de ganadores son sobre los votos a candidaturas; los de cada municipio el 29N, sobre el voto válido. Cálculo: cataluna_aciertan_29n.py, en actualidad/src/resumenes.')
pieza(SLUG, 'Los que siempre aciertan en Cataluña', TITULO, DEK, '30 de noviembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + '</script>\n')
print(TITULO); print(DEK); print(DIST)
