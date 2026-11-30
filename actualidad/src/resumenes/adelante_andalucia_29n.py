"""Adelante Andalucía en el 29N: cuatro diputados, el mejor resultado de un partido andalucista en el Congreso desde 1979
(Nacho, 30-11-2026 7:41: «Las cuatro»).

Datos: escrutinio provisional del Worker (datos/worker_29n_final.json, vía resultados_29n), sin el voto exterior; 2023,
resultados por mesa de Interior sumados por municipio (resultados_29n.M23). Historia del andalucismo en el Congreso
(PSA 5 diputados en 1979, PA 2 en 1989 y 1 en 2000): Canal Sur (29-11-2026). Porcentajes sobre voto válido.
Uso, desde la raíz: python3 actualidad/src/resumenes/adelante_andalucia_29n.py
"""
import json
import math

import numpy as np
import pandas as pd

import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, barras, figura, mapa_provincias, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
SLUG = 'adelante-andalucia-diputados-elecciones-generales-29n'
AND = ['04', '11', '14', '18', '21', '23', '29', '41']
NP = {k: R.PROV_NOMBRE[k] for k in AND}
CANALSUR = 'https://www.canalsur.es/noticias/elecciones/elecciones-generales-29n-2026/garcia-andalucismo-historia-llega-congreso_1_1457319.html'
INFOBAE = 'https://www.infobae.com/espana/2026/11/29/la-novedad-del-congreso-es-adelante-andalucia-que-consigue-representacion-por-primera-vez-este-29-n-el-andalucismo-ha-llegado-cuando-mas-lo-necesitabamos/'
AA_COL = R.col('AA')
INDEP = 'https://www.elindependiente.com/espana/andalucia/2026/05/17/quien-lidera-adelante-andalucia-sorpresa-elecciones-17-m/'
SALTO = 'https://www.elsaltodiario.com/politica/adelante-andalucia-busca-poner-una-voz-andalucista-congreso-22-anos-despues'

PRW = R.W['ambitos']['PR']
ESC = {k: next((x[2] for x in PRW[k]['c'] if R.familia(x[0]) == 'AA'), 0) for k in AND}
assert ESC == {'04': 0, '11': 1, '14': 0, '18': 0, '21': 0, '23': 0, '29': 1, '41': 2}, ESC
TO = R.W['ambitos']['TO']
VOT = next(x[1] for x in TO['c'] if R.familia(x[0]) == 'AA')
VTO = sum(x[1] for x in TO['c']) + TO['bl']


def fila(r26, r23):
    v, w = r26.validos, r23.candidaturas + r23.blancos
    return dict(aa=100 * r26.AA / v, fa=100 * r26.FA / v, pod=100 * r26.PODEMOS / v, izq=100 * (r26.AA + r26.FA + r26.PODEMOS) / v,
                sum23=100 * r23.SUMAR / w, psoe=100 * r26.PSOE / v, psoe23=100 * r23.PSOE / w, votos=int(r26.AA))


PRV = {k: fila(R.PR26.loc[k], R.PR23.loc[k]) for k in AND}
TOT = fila(R.PR26.loc[AND].sum(), R.PR23.loc[AND].sum())
ES26, ES23 = R.T26, R.T23
IZQ_ES26 = 100 * (ES26.AA + ES26.FA + ES26.PODEMOS) / ES26.validos
SUM_ES23 = 100 * ES23.SUMAR / (ES23.candidaturas + ES23.blancos)
for k in PRV:
    PRV[k]['dpsoe'] = PRV[k]['psoe'] - PRV[k]['psoe23']
ORD = sorted(AND, key=lambda k: -PRV[k]['aa'])
TOP3, BOT2 = ORD[:3], ORD[-2:]
assert TOP3 == ['11', '41', '29'] and set(BOT2) == {'23', '04'}, ORD
assert all(PRV[k]['dpsoe'] < -6.5 for k in TOP3) and all(PRV[k]['dpsoe'] > -2.5 for k in BOT2)

# municipios
M = R.M26[R.M26.index.str[:2].isin(AND)].copy()
M['aa'] = 100 * M.AA / M.validos
GR = M[M.censo >= 20000].sort_values('aa', ascending=False)
TOPM = list(GR.index[:10])
nm = lambda c: R.MUNI.at[c, 'municipio'] if c in R.MUNI.index else c
assert nm(TOPM[0]) == 'Puerto Real' and nm(TOPM[1]) == 'Cádiz'
PRIMERA = int((M[R.P26].idxmax(axis=1) == 'AA').sum())
assert PRIMERA == 0
SEV = M.loc['41091', 'aa']
AA23 = int(R.PR23.AA.sum())
assert AA23 == int(R.PR23.loc['11', 'AA'])

# ---------------------------------------------------------------- ampliación (Nacho, 30-11 8:24: «más grande y con un mapa de Andalucía
# solo con provincias y otro con municipios»; 8:26: mapas con ventanas para explorarlos)
C23 = json.load(open(R.RAIZ / 'actualidad/src/resumenes/datos/congreso_2023_provincias.json'))['PR']   # 2023 definitivo, con CERA
def escanos(pr):
    e = {}
    for k in AND:
        for x in pr[k]['c']:
            if x[2]:
                f = R.familia(x[0]); e[f] = e.get(f, 0) + x[2]
    return e
E26, E23 = escanos(PRW), escanos(C23)
EL26, EL23 = sum(PRW[k]['el'] for k in AND), sum(C23[k]['el'] for k in AND)
assert (EL26, EL23) == (60, 61) and PRW['11']['el'] == 8 and C23['11']['el'] == 9
assert E26 == {'PP': 23, 'PSOE': 19, 'VOX': 14, 'AA': 4} and E23 == {'PP': 25, 'PSOE': 21, 'VOX': 9, 'SUMAR': 6}, (E26, E23)
# votos que le faltaron para un escaño (o para el siguiente), con el mismo d'Hondt de resultados_29n.reparto (barrera del 3 %)
FALTA = {}
for k in AND:
    c = [(x[0], x[1]) for x in PRW[k]['c']]
    sa = next(x[0] for x in PRW[k]['c'] if R.familia(x[0]) == 'AA')
    V, e, ult, _ = R.reparto(c, PRW[k]['bl'], PRW[k]['el'])
    assert e.get(sa, 0) == ESC[k]
    v = dict(c)[sa]
    FALTA[k] = (max(math.floor(ult[1] * (ESC[k] + 1) - v) + 1, math.ceil((0.03 * V - v) / 0.97)), R.nom(R.familia(ult[0])))
assert [k for k in sorted(FALTA, key=lambda k: FALTA[k][0]) if ESC[k] == 0][:2] == ['14', '18'], FALTA
CAD23 = 100 * R.PR23.loc['11', 'AA'] / R.PR23.loc['11', 'validos']
# municipios: tamaño, puesto, capitales
TRAMOS = [(0, 1000, 'Menos de 1.000 electores'), (1000, 5000, 'De 1.000 a 5.000'), (5000, 20000, 'De 5.000 a 20.000'),
          (20000, 100000, 'De 20.000 a 100.000'), (100000, 10**9, 'Más de 100.000')]
TAM = []
for a, b, et in TRAMOS:
    t = M[(M.censo > a) & (M.censo <= b)]
    TAM.append((et, 100 * t.AA.sum() / t.validos.sum(), len(t)))
assert all(TAM[i][1] < TAM[i + 1][1] for i in range(4))
PUESTO = M[R.P26].rank(axis=1, ascending=False, method='min')['AA'].astype(int)
SEG, TER = int((PUESTO == 2).sum()), int((PUESTO == 3).sum())
SEG_N = [nm(c) for c in PUESTO[PUESTO == 2].index]
CAPS = [c for c in R.CAPITALES if c[:2] in AND]
CAP = sorted(CAPS, key=lambda c: -M.at[c, 'aa'])
M20, M15, M5 = int((M.aa > 20).sum()), int((M.aa > 15).sum()), int((M.aa < 5).sum())
TOP_ALL = list(M.sort_values('aa', ascending=False).index[:6])
# coincidencia municipal con la caída del PSOE (ponderada por votos válidos); correlación, no transferencia
J = M.join(R.M23[['PSOE', 'validos']].rename(columns={'PSOE': 'PSOE23', 'validos': 'val23'}), how='inner')
J['dpsoe'] = 100 * J.PSOE / J.validos - 100 * J.PSOE23 / J.val23
_cw = np.cov(J.aa, J.dpsoe, aweights=J.validos)
R_MUN = _cw[0, 1] / math.sqrt(_cw[0, 0] * _cw[1, 1])
assert R_MUN < -0.5 and len(J) == len(M)
G26 = R.ganador(M, [k for k in R.P26 if k in M])[0]
GAN = G26.value_counts().to_dict()

D = {'VOT': VOT, 'PCT_ES': 100 * VOT / VTO, 'ESC': ESC, 'PRV': PRV, 'TOT': TOT, 'IZQ_ES26': IZQ_ES26, 'SUM_ES23': SUM_ES23,
     'NMUN': len(M), 'TOPM': [[nm(c), M.loc[c, 'aa'], int(M.loc[c, 'censo'])] for c in TOPM], 'SEV': SEV, 'AA23': AA23, 'HIST': {'1979': 5, '1989': 2, '2000': 1}}

g1 = figura(f'Adelante Andalucía sacó el {p(PRV["11"]["aa"])} % en Cádiz y el {p(PRV["04"]["aa"])} % en Almería',
            'Porcentaje de voto válido de Adelante Andalucía en cada provincia andaluza el 29N y diputados que saca',
            barras([(NP[k] + (f' ({ESC[k]} dip.)' if ESC[k] else ''), PRV[k]['aa'], AA_COL, f'{p(PRV[k]["aa"])} %') for k in ORD],
                   max(PRV[k]['aa'] for k in AND), 'Voto de Adelante Andalucía por provincia', W=440, ml=140, separar=True),
            'Fuente: Ministerio del Interior, escrutinio provisional del 29N, sin el voto exterior.',
            tabla=(['Provincia', 'Adelante Andalucía', 'Votos', 'Diputados'], [[NP[k], f'{p(PRV[k]["aa"])} %', n(PRV[k]['votos']), str(ESC[k])] for k in ORD]))
g2 = figura('Donde más sacó Adelante Andalucía, más cayó el PSOE',
            'Caída del PSOE entre 2023 y el 29N, en puntos de voto válido, en cada provincia andaluza, ordenadas por el voto de Adelante Andalucía',
            barras([(f'{NP[k]} ({p(PRV[k]["aa"])} %)', -PRV[k]['dpsoe'], 'var(--psoe)', f'−{p(-PRV[k]["dpsoe"])}') for k in ORD],
                   max(-PRV[k]['dpsoe'] for k in AND), 'Caída del PSOE por provincia', W=440, ml=150, separar=True),
            'Fuente: Ministerio del Interior; 29N, escrutinio provisional, y 2023, resultados por mesa sumados; los dos sin el voto exterior.',
            tabla=(['Provincia', 'Adelante 29N', 'FA + Podemos 29N', 'Sumar 2023', 'PSOE 29N', 'PSOE 2023'],
                   [[NP[k], f'{p(PRV[k]["aa"])} %', f'{p(PRV[k]["fa"] + PRV[k]["pod"])} %', f'{p(PRV[k]["sum23"])} %', f'{p(PRV[k]["psoe"])} %', f'{p(PRV[k]["psoe23"])} %'] for k in ORD]
                   + [['Andalucía', f'{p(TOT["aa"])} %', f'{p(TOT["fa"] + TOT["pod"])} %', f'{p(TOT["sum23"])} %', f'{p(TOT["psoe"])} %', f'{p(TOT["psoe23"])} %']]))
g3 = figura(f'En Puerto Real, el {p(M.loc[TOPM[0], "aa"])} %',
            'Los diez municipios andaluces de más de 20.000 electores donde más votó a Adelante Andalucía el 29N',
            barras([(nm(c), M.loc[c, 'aa'], AA_COL, f'{p(M.loc[c, "aa"])} %') for c in TOPM], M.loc[TOPM[0], 'aa'],
                   'Municipios de más de 20.000 electores con más voto a Adelante Andalucía', W=440, ml=170, separar=True),
            'Fuente: Ministerio del Interior, escrutinio provisional del 29N, por municipio.',
            tabla=(['Municipio', 'Provincia', 'Adelante Andalucía', 'Electores'], [[nm(c), NP[c[:2]], f'{p(M.loc[c, "aa"])} %', n(M.loc[c, 'censo'])] for c in TOPM]))

sg = lambda v: ('+' if v > 0 else '−' if v < 0 else '') + n(abs(v), 1)
POD1 = [nm(c) for c in G26[G26 == 'PODEMOS'].index]
POPP = {k: R.pop_prov(k, f'<b>{NP[k]}</b><br>Adelante Andalucía: {p(PRV[k]["aa"])} %<br>{n(PRV[k]["votos"])} votos · '
                         f'{ESC[k]} {"diputado" if ESC[k] == 1 else "diputados"}', filas=7) for k in AND}
g_prov = figura(f'El mapa de Adelante Andalucía: del {p(PRV["11"]["aa"])} % de Cádiz al {p(PRV["04"]["aa"])} % de Almería',
                'Voto de Adelante Andalucía en cada provincia el 29N; más intenso, más voto. Pasa el dedo o el ratón por cada provincia para ver los votos y el porcentaje de cada candidatura y el cambio desde 2023',
                '<div data-pop="prov">' + mapa_provincias({k: AA_COL for k in AND}, {}, 'Mapa del voto de Adelante Andalucía por provincia',
                                                          opacidad={k: max(.12, min(1, PRV[k]['aa'] / 16)) for k in AND}, claves=True, solo=AND,
                                                          rotulos={k: f'{p(PRV[k]["aa"])} %' for k in AND}) + '</div>',
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N, sin el voto exterior. En la ventana, el cambio en puntos desde 2023; Adelante Andalucía solo se presentó en Cádiz.',
                tabla=(['Provincia', 'Adelante Andalucía', 'Votos', 'Diputados', 'Votos que le faltaron para un escaño más', 'Quién se llevó el último'],
                       [[NP[k], f'{p(PRV[k]["aa"])} %', n(PRV[k]['votos']), str(ESC[k]), n(FALTA[k][0]), FALTA[k][1]] for k in ORD]))
EXTRA = {c: f'Adelante Andalucía: {n(int(M.at[c, "AA"]))} votos ({p(M.at[c, "aa"])} %), {PUESTO[c]}.ª lista' for c in M.index}
g_mun = figura('Municipio a municipio', 'Voto de Adelante Andalucía en cada municipio andaluz el 29N, en porcentaje del voto válido; más intenso, más voto. Pasa el dedo o el ratón por cada municipio',
               mapa29n.caja('aa'), 'Fuente: Ministerio del Interior, escrutinio provisional del 29N. Tramos: 2, 5, 8, 11, 14, 17 y 20 %. En la ventana, las seis candidaturas más votadas, con sus votos, su porcentaje y el cambio desde 2023.')
g_gan = figura(f'Quién ganó en cada municipio andaluz: el PSOE en {n(GAN["PSOE"])}, el PP en {n(GAN["PP"])}',
               'Candidatura más votada en cada municipio de Andalucía el 29N. Pasa el dedo o el ratón para ver cómo votó cada uno',
               mapa29n.caja('gan'), f'Fuente: Ministerio del Interior, escrutinio provisional del 29N. Vox ganó en {GAN.get("VOX", 0)} municipios y Podemos, en {GAN.get("PODEMOS", 0)}.',
               leyenda=[(R.nom(k), R.col(k)) for k in ('PSOE', 'PP', 'VOX', 'PODEMOS')])
g_tam = figura('Cuanto más grande el municipio, más voto a Adelante Andalucía',
               'Voto de Adelante Andalucía el 29N por tamaño del municipio (electores), en porcentaje del voto válido de todos los municipios de cada grupo',
               barras([(f'{et} ({nn})', v, AA_COL, f'{p(v)} %') for et, v, nn in TAM], max(v for _, v, _ in TAM), 'Voto de Adelante Andalucía por tamaño de municipio', W=440, ml=190),
               'Fuente: Ministerio del Interior, escrutinio provisional del 29N. Entre paréntesis, número de municipios.')
D['M29'] = {'aa': {'modo': 'voto:AA', 'tramos': [2, 5, 8, 11, 14, 17, 20], 'solo': AND, 'extra': EXTRA, 'etiqueta': 'Voto de Adelante Andalucía por municipio'},
            'gan': {'modo': 'ganador', 'solo': AND, 'extra': EXTRA, 'etiqueta': 'Candidatura más votada en cada municipio andaluz'}}
D['POP'] = {'prov': POPP}

TITULO = f'Adelante Andalucía entra en el Congreso con 4 diputados y el {p(TOT["aa"])} % en Andalucía: el andalucismo no tenía tantos desde 1979'
DEK = (f'Sacó {n(VOT)} votos, dos diputados en Sevilla, uno en Cádiz y otro en Málaga. En las tres provincias donde más votos tuvo, el PSOE cayó entre {p(-PRV["29"]["dpsoe"])} y {p(-PRV["41"]["dpsoe"])} puntos; '
       f'en Almería y Jaén, donde menos, {p(-PRV["04"]["dpsoe"])} y {p(-PRV["23"]["dpsoe"])}.')
cuerpo = f'''<p data-tipo="dato">Adelante Andalucía sacó el 29N {n(VOT)} votos, el {p(TOT["aa"])} % del voto válido en Andalucía y el {p(100 * VOT / VTO)} % en toda España, y cuatro diputados: dos por Sevilla, uno por Cádiz y otro por Málaga, según el escrutinio provisional de Interior. En 2023 solo se presentó en Cádiz, donde sacó {n(AA23)} votos. Ningún partido andalucista tenía tantos escaños en el Congreso desde 1979, cuando el Partido Socialista de Andalucía de Alejandro Rojas-Marcos sacó cinco; después, el Partido Andalucista tuvo dos entre 1989 y 1993 y uno entre 2000 y 2004, según recuerda <a href="{CANALSUR}">Canal Sur</a>.</p>
<p data-tipo="contexto">«El andalucismo ha llegado al Congreso de los Diputados cuando más lo necesitábamos», dijo en la noche electoral su portavoz, José Ignacio García, según <a href="{INFOBAE}">Infobae</a>, que añadió que llega «en un momento muy difícil, muy duro». Adelante Andalucía se negó desde el principio a integrarse en el Frente Amplio y fue en solitario, recuerda <a href="{CANALSUR}">Canal Sur</a>.</p>
<p data-tipo="contexto">El salto llega seis meses después de las autonómicas del 17 de mayo, en las que Adelante Andalucía pasó de dos a ocho diputados en el Parlamento andaluz y superó a Por Andalucía, según contó <a href="{INDEP}">El Independiente</a>. En octubre, al anunciar que iría a las generales, García ya había avisado: «Sabemos que es difícil y que hay mucha gente que quiere que no haya una voz andalucista en el congreso», recogió <a href="{SALTO}">El Salto</a>.</p>
<h2>El mapa de Andalucía</h2>
<p data-tipo="dato">Andalucía elegía el 29N {EL26} diputados, uno menos que en 2023, porque Cádiz pasa de {C23["11"]["el"]} a {PRW["11"]["el"]}. El PP sacó {E26["PP"]} ({E23["PP"]} en 2023), el PSOE {E26["PSOE"]} ({E23["PSOE"]}), Vox {E26["VOX"]} ({E23["VOX"]}) y Adelante Andalucía {E26["AA"]}. Sumar tenía {E23["SUMAR"]} en Andalucía; el Frente Amplio no saca ninguno.</p>
{g_prov}
<p data-tipo="dato">Se quedó cerca de más escaños. En Córdoba le faltaron {n(FALTA["14"][0])} votos para quitarle el último diputado al {FALTA["14"][1]}, y en Granada, {n(FALTA["18"][0])} para quitárselo a {FALTA["18"][1]}. En Huelva necesitaba {n(FALTA["21"][0])} más. En Jaén ({p(PRV["23"]["aa"])} %) estaba lejos, a {n(FALTA["23"][0])} votos, y en Almería ni siquiera llegó al 3 % que la ley exige para entrar en el reparto. Donde ya tenía escaño, el siguiente le habría costado {n(FALTA["11"][0])} votos más en Cádiz, {n(FALTA["29"][0])} en Málaga y {n(FALTA["41"][0])} en Sevilla.</p>
<h2>Dónde sacó los votos</h2>
<p data-tipo="dato">El voto de Adelante Andalucía se concentra en el oeste: el {p(PRV["11"]["aa"])} % en Cádiz, el {p(PRV["41"]["aa"])} % en Sevilla y el {p(PRV["29"]["aa"])} % en Málaga, las tres provincias donde saca diputado. En Jaén se quedó en el {p(PRV["23"]["aa"])} % y en Almería, en el {p(PRV["04"]["aa"])} %.</p>
{g1}
<p data-tipo="dato">Cádiz es la única provincia donde se puede comparar con 2023, porque fue la única donde se presentó: pasó del {p(CAD23)} % al {p(PRV["11"]["aa"])} %.</p>
<p data-tipo="patron">El mapa coincide con el de la caída del PSOE. En Cádiz, Sevilla y Málaga, el PSOE perdió {p(-PRV["11"]["dpsoe"])}, {p(-PRV["41"]["dpsoe"])} y {p(-PRV["29"]["dpsoe"])} puntos respecto a 2023; en Almería y Jaén, donde Adelante Andalucía sacó menos, {p(-PRV["04"]["dpsoe"])} y {p(-PRV["23"]["dpsoe"])}. Es una coincidencia entre provincias, no prueba que esos votantes pasaran de un partido a otro: el PSOE también cayó en el resto de España y en estas provincias cambió el voto de todos los partidos.</p>
{g2}
<p data-tipo="dato">Sumados, Adelante Andalucía, el Frente Amplio y Podemos tuvieron en Andalucía el {p(TOT["izq"])} % del voto válido, más que el {p(TOT["sum23"])} % de Sumar en 2023. En toda España, en cambio, ese espacio cayó del {p(SUM_ES23)} % de Sumar al {p(IZQ_ES26)} %. En Andalucía, el Frente Amplio se quedó en el {p(TOT["fa"])} % y sin ningún diputado.</p>
<h2>Los municipios</h2>
<p data-tipo="dato">Entre los municipios andaluces de más de 20.000 electores, donde más votó a Adelante Andalucía fue en Puerto Real ({p(M.loc[TOPM[0], "aa"])} %) y en Cádiz capital ({p(M.loc[TOPM[1], "aa"])} %). En Sevilla capital sacó el {p(SEV)} %. No fue la lista más votada en ninguno de los {n(len(M))} municipios andaluces.</p>
{g3}
<p data-tipo="dato">Superó el 20 % en {M20} municipios y el 15 % en {M15}; en {M5}, casi todos pequeños, se quedó por debajo del 5 %. Los porcentajes más altos son los de Puerto Real ({p(M.loc[TOP_ALL[0], "aa"])} %), Gilena ({p(M.loc[TOP_ALL[1], "aa"])} %), en la Sierra Sur de Sevilla, Cádiz ({p(M.loc[TOP_ALL[2], "aa"])} %) y Trebujena ({p(M.loc[TOP_ALL[3], "aa"])} %). Fue la segunda lista en {SEG}: {", ".join(SEG_N[:-1])} y {SEG_N[-1]}; la tercera, en {TER}, y la cuarta en la mayoría.</p>
{g_mun}
<p data-tipo="patron">Es un voto más urbano que rural: sacó el {p(TAM[0][1])} % en los municipios de menos de 1.000 electores y el {p(TAM[-1][1])} % en los de más de 100.000. Entre las capitales, del {p(M.at[CAP[0], "aa"])} % de Cádiz y el {p(M.at[CAP[1], "aa"])} % de Sevilla al {p(M.at[CAP[-2], "aa"])} % de Jaén y el {p(M.at[CAP[-1], "aa"])} % de Almería.</p>
{g_tam}
<p data-tipo="patron">La coincidencia con la caída del PSOE también se ve municipio a municipio: cuanto más votó a Adelante Andalucía, más bajó el PSOE desde 2023 (correlación de {n(R_MUN, 2)}, ponderada por votos, en los {n(len(J))} municipios). Como entre provincias, es una coincidencia de mapas, no una prueba de que los mismos votantes cambiaran de papeleta.</p>
<p data-tipo="dato">Aun así, el PSOE sigue siendo el más votado en más municipios andaluces que nadie: en {n(GAN["PSOE"])}, frente a {n(GAN["PP"])} del PP, {GAN.get("VOX", 0)} de Vox y {GAN.get("PODEMOS", 0)} de Podemos ({", ".join(POD1)}).</p>
{g_gan}
<p data-tipo="contexto">La pieza {L("adelante-andalucia-psoe-29n", "sobre de dónde venían los votantes de Adelante Andalucía")}, publicada antes del 29N, cruzaba los datos del CIS y el mapa andaluz.</p>
'''
preguntas = [('¿Cuántos diputados ha sacado Adelante Andalucía el 29N?',
              f'Cuatro: dos por Sevilla, uno por Cádiz y otro por Málaga, con {n(VOT)} votos y el {p(TOT["aa"])} % del voto válido en Andalucía, según el escrutinio provisional de Interior.'),
             ('¿Cuándo tuvo el andalucismo más diputados en el Congreso?',
              'En 1979, cuando el Partido Socialista de Andalucía sacó cinco. Después, el Partido Andalucista tuvo dos entre 1989 y 1993 y uno entre 2000 y 2004.')]
enlaces = f'{L("adelante-andalucia-psoe-29n", "Adelante Andalucía y el PSOE")} · {L("escanos-votos-sin-escano-elecciones-generales-29n", "Lo que cuesta cada escaño")}'
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados por mesa de 2023, los dos sin el voto exterior; Canal Sur, diputados andalucistas desde 1979. '
        'Porcentajes sobre voto válido (candidaturas y blancos). Cálculo: adelante_andalucia_29n.py, en actualidad/src/resumenes.')
pieza(SLUG, 'Adelante Andalucía en el Congreso', TITULO, DEK, '30 de noviembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS + '</script>\n')
print(TITULO); print(DEK)
