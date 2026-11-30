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
from comun import BASE, POP_ESTILO, barras, figura, n, pieza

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

# ---------------------------------------------------------------- gráficos
EXTRA = {k: f'Vota al ganador de Cataluña en {int(NOK[k])} de las 17 generales' + ('' if NOK[k] == 17 else f'; falla en {YR(FALLO[k])}') for k in SIEMPRE + CASI}
D = {'M29': {'oh': {'modo': 'lista', 'solo': CAT, 'cods': SIEMPRE + CASI, 'marca': SIEMPRE, 'extra': EXTRA,
                    'etiqueta': 'Municipios que votan al ganador de Cataluña en todas o casi todas las generales'}}}
g_mapa = figura('Los ocho que siempre aciertan y los siete que fallaron una vez',
                'En color, el partido más votado el 29N en los ocho que han votado al ganador de Cataluña en las 17 generales, con borde oscuro, y en los siete que fallaron una vez. Pasa el dedo o el ratón por cada municipio para ver cómo votó el 29N',
                mapa29n.caja('oh'), 'Fuente: Ministerio del Interior. Cálculo propio.')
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
cuerpo = f'''<p data-tipo="dato">De los {n(NMUN)} municipios catalanes, ocho han votado al partido que ganó en Cataluña en las 17 elecciones generales desde 1977, incluido el 29N. El mayor es Reus, con {n(CEN[REUS])} electores; los otros siete son Montgat, Sant Joan de Vilatorrada, Sant Vicenç de Castellet, Ulldecona, Òdena, Vallmoll y Riba-roja d'Ebre, de {n(CEN[SIEMPRE[-1]])} a {n(CEN[SIEMPRE[1]])} electores.</p>
<p data-tipo="dato">Para eso han tenido que cambiar de partido con Cataluña, que ha tenido cuatro ganadores distintos en las generales. El PSC ganó las diez primeras generales, de 1977 a 2008; CiU, la de 2011; En Comú Podem, las de 2015 y 2016; ERC, las dos de 2019, y el PSC volvió a ganar en 2023 y el 29N, con el {p(PSC_VAL)} % del voto válido. Los ocho votaron en cada una al ganador.</p>
{g_gan}
<p data-tipo="dato">El 29N, Reus votó al PSC con el {p(V26(REUS, "PSOE"))} %, por delante de ERC ({p(V26(REUS, "ERC"))} %) y el PP ({p(V26(REUS, "PP"))} %).</p>
{g_mapa}
<h2>Los que fallaron una vez</h2>
<p data-tipo="dato">Otros siete acertaron 16 de las 17. Lleida, la mayor, solo falló en 1977, cuando ganó allí la UCD. Vilanova i la Geltrú y Olesa de Montserrat fallaron en 2011, cuando votaron al PSC y ganó CiU; Sant Feliu de Guíxols, en 2000, cuando votó a CiU; Castellbisbal y El Papiol, en 1977, cuando votaron al PSUC, y Sentmenat, ahora: el 29N votó a ERC.</p>
{g_tabla}
<p data-tipo="contexto">Que un municipio acierte siempre no quiere decir que prediga nada: con 17 elecciones y {n(NMUN)} municipios, algunos coinciden con el resultado de Cataluña por casualidad. En toda España, los pueblos que votaron al ganador en todas las generales están en {L("pueblos-que-siempre-aciertan-29n", "esta pieza")}, y cómo les fue el 29N, en {L("pueblos-que-siempre-aciertan-resultado-29n", "esta otra")}.</p>
'''
preguntas = [('¿Qué municipio catalán siempre vota al ganador de Cataluña?', 'Ocho lo han hecho en las 17 generales desde 1977: Reus, Montgat, Sant Joan de Vilatorrada, Sant Vicenç de Castellet, Ulldecona, Òdena, Vallmoll y Riba-roja d\'Ebre.'),
             ('¿Quién ganó las generales en Cataluña?', 'El PSC de 1977 a 2008, en 2023 y el 29N; CiU en 2011; En Comú Podem en 2015 y 2016, y ERC en las dos de 2019.')]
enlaces = f'{L("pueblos-que-siempre-aciertan-29n", "Los pueblos que siempre aciertan")} · {L("pueblos-que-siempre-aciertan-resultado-29n", "Los que siempre aciertan, el 29N")}'
foot = ('Datos: Ministerio del Interior, resultados por municipio de las generales de 1977 a 2023 y escrutinio provisional del 29N, sin el voto exterior. '
        'Ganador de Cataluña: el partido más votado sumando los municipios catalanes. Partidos agrupados por familias: el PSC con el PSOE; el Pacte Democràtic y CiU con Junts, y el PSUC, IC y En Comú Podem con Sumar; cada celda lleva el nombre de la lista de ese año. '
        'Un empate de los dos primeros no cuenta como acierto. Los porcentajes de Cataluña en la serie de ganadores son sobre los votos a candidaturas; los de cada municipio el 29N, sobre el voto válido. Cálculo: cataluna_aciertan_29n.py, en actualidad/src/resumenes.')
pieza(SLUG, 'Los que siempre aciertan en Cataluña', TITULO, DEK, '30 de noviembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + '</script>\n')
print(TITULO); print(DEK); print(DIST)
