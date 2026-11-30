"""Adelante Andalucía en el 29N: cuatro diputados, el mejor resultado de un partido andalucista en el Congreso desde 1979
(Nacho, 30-11-2026 7:41: «Las cuatro»).

Datos: escrutinio provisional del Worker (datos/worker_29n_final.json, vía resultados_29n), sin el voto exterior; 2023,
resultados por mesa de Interior sumados por municipio (resultados_29n.M23). Historia del andalucismo en el Congreso
(PSA 5 diputados en 1979, PA 2 en 1989 y 1 en 2000): Canal Sur (29-11-2026). Porcentajes sobre voto válido.
Uso, desde la raíz: python3 actualidad/src/resumenes/adelante_andalucia_29n.py
"""
import json

import resultados_29n as R
from comun import BASE, barras, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
SLUG = 'adelante-andalucia-diputados-elecciones-generales-29n'
AND = ['04', '11', '14', '18', '21', '23', '29', '41']
NP = {k: R.PROV_NOMBRE[k] for k in AND}
CANALSUR = 'https://www.canalsur.es/noticias/elecciones/elecciones-generales-29n-2026/garcia-andalucismo-historia-llega-congreso_1_1457319.html'
INFOBAE = 'https://www.infobae.com/espana/2026/11/29/la-novedad-del-congreso-es-adelante-andalucia-que-consigue-representacion-por-primera-vez-este-29-n-el-andalucismo-ha-llegado-cuando-mas-lo-necesitabamos/'
AA_COL = R.col('AA')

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

TITULO = f'Adelante Andalucía entra en el Congreso con 4 diputados y el {p(TOT["aa"])} % en Andalucía: el andalucismo no tenía tantos desde 1979'
DEK = (f'Sacó {n(VOT)} votos, dos diputados en Sevilla, uno en Cádiz y otro en Málaga. En las tres provincias donde más votos tuvo, el PSOE cayó entre {p(-PRV["29"]["dpsoe"])} y {p(-PRV["41"]["dpsoe"])} puntos; '
       f'en Almería y Jaén, donde menos, {p(-PRV["04"]["dpsoe"])} y {p(-PRV["23"]["dpsoe"])}.')
cuerpo = f'''<p data-tipo="dato">Adelante Andalucía sacó el 29N {n(VOT)} votos, el {p(TOT["aa"])} % del voto válido en Andalucía y el {p(100 * VOT / VTO)} % en toda España, y cuatro diputados: dos por Sevilla, uno por Cádiz y otro por Málaga, según el escrutinio provisional de Interior. En 2023 solo se presentó en Cádiz, donde sacó {n(AA23)} votos. Ningún partido andalucista tenía tantos escaños en el Congreso desde 1979, cuando el Partido Socialista de Andalucía de Alejandro Rojas-Marcos sacó cinco; después, el Partido Andalucista tuvo dos entre 1989 y 1993 y uno entre 2000 y 2004, según recuerda <a href="{CANALSUR}">Canal Sur</a>.</p>
<p data-tipo="contexto">«El andalucismo ha llegado al Congreso de los Diputados cuando más lo necesitábamos», dijo en la noche electoral su portavoz, José Ignacio García, según <a href="{INFOBAE}">Infobae</a>, que añadió que llega «en un momento muy difícil, muy duro». Adelante Andalucía se negó desde el principio a integrarse en el Frente Amplio y fue en solitario, recuerda <a href="{CANALSUR}">Canal Sur</a>.</p>
<h2>Dónde sacó los votos</h2>
<p data-tipo="dato">El voto de Adelante Andalucía se concentra en el oeste: el {p(PRV["11"]["aa"])} % en Cádiz, el {p(PRV["41"]["aa"])} % en Sevilla y el {p(PRV["29"]["aa"])} % en Málaga, las tres provincias donde saca diputado. En Jaén se quedó en el {p(PRV["23"]["aa"])} % y en Almería, en el {p(PRV["04"]["aa"])} %.</p>
{g1}
<p data-tipo="patron">El mapa coincide con el de la caída del PSOE. En Cádiz, Sevilla y Málaga, el PSOE perdió {p(-PRV["11"]["dpsoe"])}, {p(-PRV["41"]["dpsoe"])} y {p(-PRV["29"]["dpsoe"])} puntos respecto a 2023; en Almería y Jaén, donde Adelante Andalucía sacó menos, {p(-PRV["04"]["dpsoe"])} y {p(-PRV["23"]["dpsoe"])}. Es una coincidencia entre provincias, no prueba que esos votantes pasaran de un partido a otro: el PSOE también cayó en el resto de España y en estas provincias cambió el voto de todos los partidos.</p>
{g2}
<p data-tipo="dato">Sumados, Adelante Andalucía, el Frente Amplio y Podemos tuvieron en Andalucía el {p(TOT["izq"])} % del voto válido, más que el {p(TOT["sum23"])} % de Sumar en 2023. En toda España, en cambio, ese espacio cayó del {p(SUM_ES23)} % de Sumar al {p(IZQ_ES26)} %. En Andalucía, el Frente Amplio se quedó en el {p(TOT["fa"])} % y sin ningún diputado.</p>
<h2>Los municipios</h2>
<p data-tipo="dato">Entre los municipios andaluces de más de 20.000 electores, donde más votó a Adelante Andalucía fue en Puerto Real ({p(M.loc[TOPM[0], "aa"])} %) y en Cádiz capital ({p(M.loc[TOPM[1], "aa"])} %). En Sevilla capital sacó el {p(SEV)} %. No fue la lista más votada en ninguno de los {n(len(M))} municipios andaluces.</p>
{g3}
<p data-tipo="contexto">La pieza {L("adelante-andalucia-psoe-29n", "sobre de dónde venían los votantes de Adelante Andalucía")}, publicada antes del 29N, cruzaba los datos del CIS y el mapa andaluz.</p>
'''
preguntas = [('¿Cuántos diputados ha sacado Adelante Andalucía el 29N?',
              f'Cuatro: dos por Sevilla, uno por Cádiz y otro por Málaga, con {n(VOT)} votos y el {p(TOT["aa"])} % del voto válido en Andalucía, según el escrutinio provisional de Interior.'),
             ('¿Cuándo tuvo el andalucismo más diputados en el Congreso?',
              'En 1979, cuando el Partido Socialista de Andalucía sacó cinco. Después, el Partido Andalucista tuvo dos entre 1989 y 1993 y uno entre 2000 y 2004.')]
enlaces = f'{L("adelante-andalucia-psoe-29n", "Adelante Andalucía y el PSOE")} · {L("escanos-votos-sin-escano-elecciones-generales-29n", "Lo que cuesta cada escaño")}'
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados por mesa de 2023, los dos sin el voto exterior; Canal Sur, diputados andalucistas desde 1979. '
        'Porcentajes sobre voto válido (candidaturas y blancos). Cálculo: adelante_andalucia_29n.py, en actualidad/src/resumenes.')
pieza(SLUG, 'Adelante Andalucía en el Congreso', TITULO, DEK, '30 de noviembre de 2026', cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';</script>\n')
print(TITULO); print(DEK)
