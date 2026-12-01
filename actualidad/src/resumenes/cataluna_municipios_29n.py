"""Cinco reportajes del 29N en los municipios de Cataluña (Nacho, 30-11-2026 11:26: «LA 1. La 4. La 6 La 10. LA 7»).

1. ERC vuelve a ganar en 390 municipios (159 en 2023).
4. Vox gana por primera vez en tres pueblos catalanes.
6. Junts baja en 764 de 946 municipios.
10. El PSC baja cinco puntos pero gana en todas las ciudades salvo Sant Cugat; donde más sube es Salt.
7. Doce empates y 31 pueblos decididos por un voto.

Datos: escrutinio provisional del Worker (datos/worker_29n_final.json, vía resultados_29n), sin el voto exterior; 2023,
resultados por mesa de Interior sumados por municipio (resultados_29n.M23). Ganadores de 2015 a 2019 por municipio:
histórico de Interior (generales/datos/historico, el mismo de actualidad/src/historia/datos.py). Porcentajes sobre voto
válido (candidaturas y blancos). Fuera, La Vansa i Fórnols (139 electores), sin escrutar al cerrar estos datos.
Uso, desde la raíz: python3 actualidad/src/resumenes/cataluna_municipios_29n.py
"""
import json

import pandas as pd

import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, barras, figura, mapa_provincias, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = lambda v: ('+' if v > 0 else '−' if v < 0 else '') + n(abs(v), 1)
CAT = ['08', '17', '25', '43']
NP = {k: R.PROV_NOMBRE[k] for k in CAT}
FECHA = '30 de noviembre de 2026'
col = R.col
nom = lambda k: 'PSC' if k == 'PSOE' else R.nom(k)   # en Cataluña, el PSC

# ---------------------------------------------------------------- datos comunes
M = R.M26[R.M26.index.str[:2].isin(CAT)].copy()
SIN = [R.MUNI.at[c, 'municipio'] for c in M.index if M.at[c, 'votantes'] == 0]
assert SIN == ['La Vansa i Fórnols'], SIN
M = M[M.votantes > 0]
M23 = R.M23.loc[M.index]
NMUN = len(M)
assert NMUN == 946
nm = lambda c: R.MUNI.at[c, 'municipio']
G26, G23, S26, MG26 = R.ganadores(M, M23)
G23 = G23.reindex(M.index)
V = lambda df, k: 100 * df[k] / df.validos                      # % sobre válidos, por municipio
VT = lambda df, k: 100 * df[k].sum() / df.validos.sum()           # % sobre válidos, en Cataluña
C23K = {'PSOE': 'PSOE', 'ERC': 'ERC', 'JUNTS': 'JUNTS', 'PP': 'PP_NAV', 'VOX': 'VOX', 'FA': 'SUMAR'}
PCT = {k: VT(M, k) for k in C23K}; PCT23 = {k: VT(M23, k23) for k, k23 in C23K.items()}
DIF = {k: V(M, k) - V(M23, k23) for k, k23 in C23K.items()}
SUBE = {k: int((DIF[k] > 0).sum()) for k in DIF}
GAN = G26.value_counts().to_dict(); GAN23 = G23.value_counts().to_dict()
PART, PART23 = 100 * M.votantes.sum() / M.censo.sum(), 100 * M23.votantes.sum() / M23.censo.sum()

# escaños en Cataluña (2026 provisional; 2023 definitivo, con el voto exterior)
C23 = json.load(open(R.RAIZ / 'actualidad/src/resumenes/datos/congreso_2023_provincias.json'))['PR']
PRW = R.W['ambitos']['PR']


def escanos(pr):
    e = {}
    for k in CAT:
        for x in pr[k]['c']:
            if x[2]:
                f = R.familia(x[0]); f = 'FA' if f.startswith('SUMAR') else f
                e[f] = e.get(f, 0) + x[2]
    return e


E26, E23 = escanos(PRW), escanos(C23)
assert E26 == {'PSOE': 15, 'ERC': 11, 'PP': 9, 'VOX': 5, 'FA': 3, 'JUNTS': 5} and E23 == {'PSOE': 19, 'FA': 7, 'PP': 6, 'ERC': 7, 'JUNTS': 7, 'VOX': 2}, (E26, E23)

# ganadores 2015-2019 por municipio (histórico de Interior, mismo criterio que la serie «Historia electoral»)
_H = pd.read_csv('/mnt/project-files/generales/datos/historico/municipios_largo.csv.gz', dtype={'mun_code': str})
_H = _H[(_H.tipo == 'generales') & _H.mun_code.isin(M.index)]
HW = _H.pivot(index='mun_code', columns='eleccion', values='gana')

PROV_POP = {k: R.pop_prov(k, f'<b>{NP[k]}</b>', filas=7) for k in CAT}


def mapa_prov(clave, colores, opac, etiqueta, rot):
    return (f'<div data-pop="{clave}">' + mapa_provincias(colores, {}, etiqueta, opacidad=opac, claves=True, solo=CAT, rotulos=rot) + '</div>')


def script(D):
    return '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS + '</script>\n'


LEY_GAN = [(nom(k), col(k)) for k in ('PSOE', 'ERC', 'JUNTS', 'PP', 'VOX', 'FA')] + [('Empate', '#8a8486')]
FOOT = ('Datos: Ministerio del Interior, escrutinio provisional del 29N (sin el voto de los residentes en el extranjero, que no se reparte por municipios) '
        'y resultados por mesa de 2023 sumados por municipio. Porcentajes sobre voto válido (candidaturas y blancos). Sumar 2023 se compara con el Frente Amplio '
        '(En Comú Podem en Cataluña) y el PP con el PP. La CUP no se presentó el 29N. Falta La Vansa i Fórnols (Alt Urgell, 139 electores), sin escrutar al cerrar estos datos. '
        'Cálculo: cataluna_municipios_29n.py, en actualidad/src/resumenes.')
CAVEAT = ('<p data-tipo="contexto">Son datos por municipio: dicen dónde sube o baja cada partido, no quién cambió su voto. '
          'Que en un pueblo suba un partido y baje otro no prueba que los mismos votantes pasaran de uno a otro.</p>\n')
CITAS = json.load(open(R.RAIZ / 'actualidad/src/resumenes/datos/citas_cataluna_29n.json', encoding='utf-8'))


def cita(k):
    c = CITAS.get(k)
    return f'<p data-tipo="contexto">{c["texto"]}</p>\n' if c else ''


# ================================================================ 1. ERC
S1 = 'erc-gana-municipios-cataluna-elecciones-generales-29n'
ERC_DE = {k: int(v) for k, v in G23[G26 == 'ERC'].value_counts().items()}
print('ERC_DE', ERC_DE)
assert GAN['ERC'] == 390 and GAN23['ERC'] == 159 and ERC_DE['PSOE'] == 119 and ERC_DE['JUNTS'] == 108 and sum(ERC_DE.values()) == 390, ERC_DE
ERC_MAS = M[G26 == 'ERC'].sort_values('censo', ascending=False)
ERC_TOP = list(ERC_MAS.index[:10])
ERC_PROV = {k: (int(((G26 == 'ERC') & (M.index.str[:2] == k)).sum()), int((M.index.str[:2] == k).sum())) for k in CAT}
ERC_SUBE_BIG = DIF['ERC'][M.censo >= 2000].sort_values(ascending=False)
ERC_NO_BIG = int(((G26 == 'ERC') & (M.censo >= 20000)).sum())
assert ERC_NO_BIG == 0
ERC_BAJA = int((DIF['ERC'] < 0).sum()); PSC_BAJA = int((DIF['PSOE'] < 0).sum()); ERC_IGUAL = NMUN - SUBE['ERC'] - ERC_BAJA; N20K = int((M.censo >= 20000).sum()); PSC20K = int(((G26 == 'PSOE') & (M.censo >= 20000)).sum())
ERC_PROV_N = {k: v[0] for k, v in ERC_PROV.items()}; ERC_PROV_T = {k: v[1] for k, v in ERC_PROV.items()}
ERC_PP = {k: VT(M[M.index.str[:2] == k], 'ERC') for k in CAT}; ERC_PP23 = {k: VT(M23[M23.index.str[:2] == k], 'ERC') for k in CAT}
D1 = {'M29': {'gan': {'modo': 'ganador', 'solo': CAT, 'etiqueta': 'Candidatura más votada en cada municipio catalán'},
              'erc': {'modo': 'dif:ERC', 'solo': CAT, 'tramos': [2, 4, 6, 8, 10], 'etiqueta': 'Cambio del voto a ERC por municipio'}},
      'POP': {'prov': PROV_POP}}
g1a = figura(f'ERC gana en {GAN["ERC"]} municipios catalanes; en 2023, en {GAN23["ERC"]}',
             'Candidatura más votada en cada municipio de Cataluña el 29N. Pasa el dedo o el ratón por cada municipio para ver los votos y el porcentaje de cada candidatura y el cambio desde 2023',
             mapa29n.caja('gan'), f'Fuente: Ministerio del Interior, escrutinio provisional del 29N. En gris oscuro, los {GAN.get("EMPATE", 0)} empates.', leyenda=LEY_GAN)
g1b = figura(f'ERC sube en {SUBE["ERC"]} de los {NMUN} municipios',
             'Cambio del voto a ERC entre 2023 y el 29N, en puntos sobre el voto válido; más intenso, más sube; en gris, donde baja',
             mapa29n.caja('erc'), 'Fuente: Ministerio del Interior; 29N, escrutinio provisional; 2023, resultados por mesa. Los dos, sin el voto exterior.')
g1c = figura('De dónde vienen los municipios que gana ERC', f'Los {GAN["ERC"]} municipios donde ERC fue la lista más votada el 29N, según quién ganó en ellos en 2023',
             barras([(t, v, c, n(v)) for t, v, c in [('Ya los ganaba en 2023', ERC_DE['ERC'], col('ERC')), ('Los ganaba el PSC', ERC_DE['PSOE'], col('PSOE')),
                                                       ('Los ganaba Junts', ERC_DE['JUNTS'], col('JUNTS')), ('Los ganaba Sumar', ERC_DE.get('FA', 0), col('FA')),
                                                       ('Los ganaba la CUP', ERC_DE.get('CUP', 0), '#e8c400'), ('Los ganaba el PP', ERC_DE.get('PP', 0), col('PP')), ('Empate en 2023', ERC_DE.get('EMPATE', 0), '#8a8486')] if v],
                    max(ERC_DE.values()), 'Municipios que gana ERC según su ganador de 2023', W=440, ml=170, separar=True),
             'Fuente: Ministerio del Interior. Cálculo propio.')
g1d = figura(f'Los más grandes que gana ERC: {nm(ERC_TOP[0])}, {nm(ERC_TOP[1])} y {nm(ERC_TOP[2])}',
             'Los diez municipios con más electores donde ERC fue la más votada el 29N, con su porcentaje',
             barras([(nm(c), V(M, 'ERC')[c], col('ERC'), f'{p(V(M, "ERC")[c])} %') for c in ERC_TOP], max(V(M, 'ERC')[c] for c in ERC_TOP),
                    'Municipios más grandes que gana ERC', W=440, ml=200, separar=True),
             'Fuente: Ministerio del Interior, escrutinio provisional del 29N.',
             tabla=(['Municipio', 'Provincia', 'Electores', 'ERC 29N', 'ERC 2023', 'Ganó en 2023'],
                    [[nm(c), NP[c[:2]], n(M.at[c, 'censo']), f'{p(V(M, "ERC")[c])} %', f'{p(V(M23, "ERC")[c])} %', nom(G23[c]) if G23[c] != 'EMPATE' else 'Empate'] for c in ERC_TOP]))
g1e = figura('ERC, provincia a provincia', 'Voto de ERC el 29N en cada provincia catalana; más intenso, más voto. Pasa el dedo o el ratón por cada provincia',
             mapa_prov('prov', {k: col('ERC') for k in CAT}, {k: max(.15, min(1, ERC_PP[k] / 26)) for k in CAT}, 'Voto de ERC por provincia', {k: f'{p(ERC_PP[k])} %' for k in CAT}),
             'Fuente: Ministerio del Interior, escrutinio provisional del 29N.',
             tabla=(['Provincia', 'ERC 29N', 'ERC 2023', 'Municipios que gana', 'Municipios'], [[NP[k], f'{p(ERC_PP[k])} %', f'{p(ERC_PP23[k])} %', str(ERC_PROV[k][0]), str(ERC_PROV[k][1])] for k in CAT]))
T1 = f'ERC vuelve a ganar en {GAN["ERC"]} municipios catalanes, frente a {GAN23["ERC"]} en 2023: le quita {ERC_DE["PSOE"]} al PSC y {ERC_DE["JUNTS"]} a Junts'
K1 = (f'Sube en {SUBE["ERC"]} de los {NMUN} municipios y pasa del {p(PCT23["ERC"])} % al {p(PCT["ERC"])} % en Cataluña, con {E26["ERC"]} diputados, '
      f'{E26["ERC"] - E23["ERC"]} más. Pero no gana en ninguna ciudad de más de 20.000 electores: la más grande es {nm(ERC_TOP[0])}.')
B1 = f'''<p data-tipo="dato">ERC fue la lista más votada el 29N en {GAN["ERC"]} de los {NMUN} municipios catalanes escrutados, según el escrutinio provisional de Interior. En 2023 lo fue en {GAN23["ERC"]}. De los que gana ahora, {ERC_DE["PSOE"]} eran del PSC y {ERC_DE["JUNTS"]} de Junts; {ERC_DE["ERC"]} ya eran suyos. El PSC sigue ganando en {GAN["PSOE"]} y Junts, en {GAN["JUNTS"]}.</p>
<p data-tipo="dato">En toda Cataluña, ERC pasó del {p(PCT23["ERC"])} % del voto válido al {p(PCT["ERC"])} % y subió en {SUBE["ERC"]} de los {NMUN} municipios. Saca {E26["ERC"]} diputados, frente a {E23["ERC"]} en 2023: {", ".join(f'{v} por {NP[k]}' for k, v in [(k, next((x[2] for x in PRW[k]['c'] if R.familia(x[0]) == 'ERC'), 0)) for k in CAT] if v)}.</p>
{cita('erc')}{g1a}
<h2>De dónde vienen</h2>
<p data-tipo="dato">El vuelco más repetido en Cataluña es del PSC a ERC ({ERC_DE["PSOE"]} municipios), seguido del de Junts a ERC ({ERC_DE["JUNTS"]}). ERC también gana en {ERC_DE["CUP"]} que en 2023 ganó la CUP, que esta vez no se presentaba; en {ERC_DE["FA"]} que ganó Sumar; en {ERC_DE["PP"]} del PP, y en {ERC_DE["EMPATE"]} donde en 2023 hubo empate.</p>
{g1c}
<p data-tipo="dato">Donde más sube, entre los municipios de más de 2.000 electores, es en {nm(ERC_SUBE_BIG.index[0])} ({sg(ERC_SUBE_BIG.iloc[0])} puntos), {nm(ERC_SUBE_BIG.index[1])} ({sg(ERC_SUBE_BIG.iloc[1])}) y {nm(ERC_SUBE_BIG.index[2])} ({sg(ERC_SUBE_BIG.iloc[2])}). Solo baja en {ERC_BAJA} municipios; en otros {ERC_IGUAL} repite el mismo porcentaje que en 2023.</p>
{g1b}
{CAVEAT}<h2>Un voto de pueblos y villas</h2>
<p data-tipo="dato">ERC no gana en ninguno de los {int((M.censo >= 20000).sum())} municipios catalanes de más de 20.000 electores: el PSC gana en {int(((G26 == 'PSOE') & (M.censo >= 20000)).sum())} y el PP, en Sant Cugat del Vallès. Los más grandes que gana ERC son {nm(ERC_TOP[0])} ({n(M.at[ERC_TOP[0], "censo"])} electores), {nm(ERC_TOP[1])} y {nm(ERC_TOP[2])}.</p>
{g1d}
<p data-tipo="dato">Por provincias, ERC gana en {ERC_PROV["17"][0]} de los {ERC_PROV["17"][1]} municipios de Girona, {ERC_PROV["25"][0]} de los {ERC_PROV["25"][1]} de Lleida, {ERC_PROV["43"][0]} de los {ERC_PROV["43"][1]} de Tarragona y {ERC_PROV["08"][0]} de los {ERC_PROV["08"][1]} de Barcelona.</p>
{g1e}
<p data-tipo="contexto">En 2019, ERC fue la más votada en Cataluña en las dos generales; en 2023 bajó al {p(PCT23["ERC"])} %, como contamos en {L("mapa-electoral-cataluna-29n", "el mapa electoral de Cataluña")}. Los cambios de ganador en toda España están en {L("cambios-ganador-municipios-elecciones-generales-29n", "esta pieza")}.</p>
'''
Q1 = [('¿En cuántos municipios ha ganado ERC el 29N?', f'En {GAN["ERC"]} de los {NMUN} municipios catalanes escrutados, frente a {GAN23["ERC"]} en 2023, según el escrutinio provisional de Interior.'),
      ('¿A quién le quita ERC más municipios?', f'Al PSC, {ERC_DE["PSOE"]}, y a Junts, {ERC_DE["JUNTS"]}.')]
pieza(S1, 'ERC gana en 390 municipios', T1, K1, FECHA, mapa29n.ESTILO + POP_ESTILO + B1, Q1,
      f'{L("cambios-ganador-municipios-elecciones-generales-29n", "Los cambios de ganador")} · {L("mapa-electoral-cataluna-29n", "El mapa electoral de Cataluña")}', FOOT, scripts=script(D1))
print(T1); print(K1)

# ================================================================ 4. Vox
S4 = 'vox-gana-pueblos-cataluna-elecciones-generales-29n'
VOXW = list(M[G26 == 'VOX'].sort_values('censo', ascending=False).index)
assert [nm(c) for c in VOXW] == ['La Pobla de Mafumet', 'Vilamalla', 'Sant Climent Sescebes'], [nm(c) for c in VOXW]
assert all(G23[c] == 'PSOE' for c in VOXW) and all(HW.at[c, e] != 'VOX' for c in VOXW for e in HW.columns if e >= '2015')
VOX23W = [nm(c) for c in G23[G23 == 'VOX'].index]
assert VOX23W == ['Sant Jaume de Frontanyà'] and G26[G23 == 'VOX'].iloc[0] != 'VOX'
SJF = G23[G23 == 'VOX'].index[0]
VOX_BIG = DIF['VOX'][M.censo >= 2000].sort_values(ascending=False)
VOX_TOP = V(M, 'VOX')[M.censo >= 1000].sort_values(ascending=False)
VOX_PP = {k: VT(M[M.index.str[:2] == k], 'VOX') for k in CAT}; VOX_PP23 = {k: VT(M23[M23.index.str[:2] == k], 'VOX') for k in CAT}
VOX_SEG = int((S26 == 'VOX').sum())
EXTRA4 = {c: f'Vox: {n(int(M.at[c, "VOX"]))} votos ({p(V(M, "VOX")[c])} %), {sg(DIF["VOX"][c])} puntos desde 2023' for c in M.index}
D4 = {'M29': {'vox': {'modo': 'voto:VOX', 'solo': CAT, 'tramos': [5, 10, 15, 20, 25], 'marca': VOXW, 'extra': EXTRA4, 'etiqueta': 'Voto a Vox por municipio'},
              'dvox': {'modo': 'dif:VOX', 'solo': CAT, 'tramos': [2, 4, 6, 8], 'extra': EXTRA4, 'etiqueta': 'Cambio del voto a Vox por municipio'}},
      'POP': {'prov': PROV_POP}}
TOP3 = lambda c: sorted([k for k in R.P26 if k in M], key=lambda k: -M.at[c, k])[:3]
vf = lambda c: [nom(k) + f' {p(V(M, k)[c])} %' for k in ('VOX', 'PSOE', 'PP', 'ERC', 'JUNTS')]
g4a = figura('Los tres pueblos donde gana Vox', 'Las tres listas más votadas el 29N en los tres municipios catalanes donde ganó Vox',
             barras(sum([[(f'{nm(c)}: {nom(k)}', V(M, k)[c], col(k), f'{p(V(M, k)[c])} %') for k in TOP3(c)] for c in VOXW], []),
                    max(V(M, 'VOX')[c] for c in VOXW) * 1.05, 'Voto en los tres municipios que gana Vox', W=440, ml=230, separar=True),
             'Fuente: Ministerio del Interior, escrutinio provisional del 29N.',
             tabla=(['Municipio', 'Provincia', 'Electores', 'Vox 29N', 'Vox 2023', 'Segunda lista', 'Margen (votos)', 'Ganó en 2015, 2016, 2019 (abril y noviembre) y 2023'],
                    [[nm(c), NP[c[:2]], n(M.at[c, 'censo']), f'{p(V(M, "VOX")[c])} %', f'{p(V(M23, "VOX")[c])} %', nom(S26[c]), n(int(MG26[c])),
                      ', '.join(nom({'SUMAR': 'FA', 'CS': 'CS'}.get(HW.at[c, e], HW.at[c, e])) if HW.at[c, e] not in ('CS',) else 'Ciudadanos' for e in ['2015_12', '2016_06', '2019_04', '2019_11']) + ', PSC']
                     for c in VOXW]))
g4b = figura(f'Vox sube en {SUBE["VOX"]} de los {NMUN} municipios', 'Voto a Vox el 29N en cada municipio catalán; más intenso, más voto. Con borde oscuro, los tres donde gana. Pasa el dedo o el ratón por cada municipio',
             mapa29n.caja('vox'), 'Fuente: Ministerio del Interior, escrutinio provisional del 29N. Tramos: 5, 10, 15, 20 y 25 %.')
g4c = figura('Dónde más sube', 'Cambio del voto a Vox entre 2023 y el 29N, en puntos; más intenso, más sube',
             mapa29n.caja('dvox'), 'Fuente: Ministerio del Interior; 29N, escrutinio provisional; 2023, resultados por mesa.')
g4d = figura('Vox, provincia a provincia', 'Voto a Vox el 29N en cada provincia catalana. Pasa el dedo o el ratón por cada provincia',
             mapa_prov('prov', {k: col('VOX') for k in CAT}, {k: max(.15, min(1, VOX_PP[k] / 16)) for k in CAT}, 'Voto a Vox por provincia', {k: f'{p(VOX_PP[k])} %' for k in CAT}),
             'Fuente: Ministerio del Interior, escrutinio provisional del 29N.',
             tabla=(['Provincia', 'Vox 29N', 'Vox 2023'], [[NP[k], f'{p(VOX_PP[k])} %', f'{p(VOX_PP23[k])} %'] for k in CAT]))
T4 = 'Vox gana por primera vez en tres pueblos catalanes: La Pobla de Mafumet, Vilamalla y Sant Climent Sescebes, que en 2023 votaron al PSC'
K4 = (f'Sube en {SUBE["VOX"]} de los {NMUN} municipios de Cataluña y pasa del {p(PCT23["VOX"])} % al {p(PCT["VOX"])} %, con {E26["VOX"]} diputados. '
      f'En cambio, pierde Sant Jaume de Frontanyà, el único que había ganado en 2023.')
B4 = f'''<p data-tipo="dato">Vox fue la lista más votada el 29N en tres municipios catalanes: La Pobla de Mafumet (Tarragona), con el {p(V(M, "VOX")[VOXW[0]])} %; Vilamalla (Girona), con el {p(V(M, "VOX")[VOXW[1]])} %, y Sant Climent Sescebes (Girona), con el {p(V(M, "VOX")[VOXW[2]])} %, según el escrutinio provisional de Interior. Los tres los ganó el PSC en 2023, y en ninguno había ganado Vox en las generales de 2015, 2016 y 2019.</p>
<p data-tipo="dato">Son pueblos pequeños: La Pobla de Mafumet tiene {n(M.at[VOXW[0], "censo"])} electores; Vilamalla, {n(M.at[VOXW[1], "censo"])}, y Sant Climent Sescebes, {n(M.at[VOXW[2], "censo"])}. Vox le sacó al PSC {n(int(MG26[VOXW[0]]))}, {n(int(MG26[VOXW[1]]))} y {n(int(MG26[VOXW[2]]))} votos.</p>
{g4a}
{cita('vox')}<p data-tipo="dato">En cambio, Vox pierde Sant Jaume de Frontanyà (Berguedà), el único municipio catalán que ganó en 2023, con {n(M23.at[SJF, "censo"])} electores; el 29N ganó {nom(G26[SJF])}.</p>
<h2>Sube en casi todas partes</h2>
<p data-tipo="dato">En toda Cataluña, Vox pasó del {p(PCT23["VOX"])} % del voto válido al {p(PCT["VOX"])} % y subió en {SUBE["VOX"]} de los {NMUN} municipios. Saca {E26["VOX"]} diputados, frente a {E23["VOX"]} en 2023. Es la segunda lista en {VOX_SEG} municipios.</p>
{g4b}
<p data-tipo="dato">Donde más sube, entre los municipios de más de 2.000 electores, es en {nm(VOX_BIG.index[0])} ({sg(VOX_BIG.iloc[0])} puntos), {nm(VOX_BIG.index[1])} ({sg(VOX_BIG.iloc[1])}) y {nm(VOX_BIG.index[2])} ({sg(VOX_BIG.iloc[2])}). Su porcentaje más alto entre los de más de 1.000 electores es el de {nm(VOX_TOP.index[0])} ({p(VOX_TOP.iloc[0])} %).</p>
{g4c}
{g4d}
{CAVEAT}<p data-tipo="contexto">El voto a Vox en toda España, comunidad a comunidad, está en {L("ccaa-gobierno-pp-vox-voto-elecciones-generales-29n", "esta pieza")}, y sus récords, en {L("records-municipios-elecciones-generales-29n", "la de los récords")}.</p>
'''
Q4 = [('¿En qué municipios catalanes ganó Vox el 29N?', 'En La Pobla de Mafumet (Tarragona), Vilamalla y Sant Climent Sescebes (Girona). Los tres los había ganado el PSC en 2023.'),
      ('¿Cuántos diputados saca Vox en Cataluña?', f'{E26["VOX"]}, frente a {E23["VOX"]} en 2023, según el escrutinio provisional.')]
pieza(S4, 'Vox gana en tres pueblos catalanes', T4, K4, FECHA, mapa29n.ESTILO + POP_ESTILO + B4, Q4,
      f'{L("ccaa-gobierno-pp-vox-voto-elecciones-generales-29n", "Vox en las comunidades")} · {L("records-municipios-elecciones-generales-29n", "Los récords del 29N")}', FOOT, scripts=script(D4))
print(T4); print(K4)

# ================================================================ 6. Junts
S6 = 'junts-baja-municipios-cataluna-elecciones-generales-29n'
J_BAJA = NMUN - SUBE['JUNTS'] - int((DIF['JUNTS'] == 0).sum())
assert J_BAJA == 764
JW = M[G26 == 'JUNTS'].sort_values('censo', ascending=False)
J_MAX = int(JW.censo.max())
assert nm(JW.index[0]) == 'Matadepera' and J_MAX < 8000
J_PIERDE = {k: int(((G23 == 'JUNTS') & (G26 == k)).sum()) for k in ('ERC', 'PSOE', 'PP', 'VOX', 'EMPATE')}
J_BIG = DIF['JUNTS'][M.censo >= 2000].sort_values()
AMER = next(c for c in M.index if nm(c) == 'Amer')
J_PP = {k: VT(M[M.index.str[:2] == k], 'JUNTS') for k in CAT}; J_PP23 = {k: VT(M23[M23.index.str[:2] == k], 'JUNTS') for k in CAT}
J23_BIG = M23[G23 == 'JUNTS'].censo.sort_values(ascending=False)
EXTRA6 = {c: f'Junts: {n(int(M.at[c, "JUNTS"]))} votos ({p(V(M, "JUNTS")[c])} %), {sg(DIF["JUNTS"][c])} puntos desde 2023' for c in M.index}
D6 = {'M29': {'dj': {'modo': 'dif:JUNTS', 'solo': CAT, 'tramos': [2, 4, 6, 8, 10], 'extra': EXTRA6, 'etiqueta': 'Cambio del voto a Junts por municipio'},
              'jw': {'modo': 'lista', 'solo': CAT, 'cods': list(JW.index), 'extra': EXTRA6, 'etiqueta': 'Municipios donde gana Junts'}},
      'POP': {'prov': PROV_POP}}
g6a = figura(f'Junts baja en {J_BAJA} de los {NMUN} municipios', 'Cambio del voto a Junts entre 2023 y el 29N, en puntos. En color, donde sube; en gris, donde baja, más oscuro cuanto más baja. Pasa el dedo o el ratón por cada municipio',
             mapa29n.caja('dj'), 'Fuente: Ministerio del Interior; 29N, escrutinio provisional; 2023, resultados por mesa.')
g6b = figura(f'Los {GAN["JUNTS"]} municipios que gana Junts', 'Municipios donde Junts fue la lista más votada el 29N; en 2023 ganó en ' + str(GAN23['JUNTS']),
             mapa29n.caja('jw'), 'Fuente: Ministerio del Interior, escrutinio provisional del 29N.')
g6c = figura('A quién pierde Junts sus municipios', f'Los {GAN23["JUNTS"]} municipios que ganó Junts en 2023, según quién gana en ellos el 29N',
             barras([(t, v, c, n(v)) for t, v, c in [('Sigue ganando Junts', int(((G23 == 'JUNTS') & (G26 == 'JUNTS')).sum()), col('JUNTS')), ('Gana ERC', J_PIERDE['ERC'], col('ERC')),
                                                       ('Gana el PSC', J_PIERDE['PSOE'], col('PSOE')), ('Gana el PP', J_PIERDE['PP'], col('PP')), ('Empate', J_PIERDE['EMPATE'], '#8a8486')] if v],
                    GAN23['JUNTS'], 'Municipios de Junts en 2023 según su ganador del 29N', W=440, ml=170, separar=True),
             'Fuente: Ministerio del Interior. Cálculo propio.')
g6d = figura('Junts, provincia a provincia', 'Voto a Junts el 29N en cada provincia catalana. Pasa el dedo o el ratón por cada provincia',
             mapa_prov('prov', {k: col('JUNTS') for k in CAT}, {k: max(.15, min(1, J_PP[k] / 22)) for k in CAT}, 'Voto a Junts por provincia', {k: f'{p(J_PP[k])} %' for k in CAT}),
             'Fuente: Ministerio del Interior, escrutinio provisional del 29N.',
             tabla=(['Provincia', 'Junts 29N', 'Junts 2023'], [[NP[k], f'{p(J_PP[k])} %', f'{p(J_PP23[k])} %'] for k in CAT]))
T6 = f'Junts baja en {J_BAJA} de los {NMUN} municipios catalanes y ya no gana en ninguno de más de 8.000 electores'
K6 = (f'Pasa del {p(PCT23["JUNTS"])} % al {p(PCT["JUNTS"])} % y de {E23["JUNTS"]} a {E26["JUNTS"]} diputados. Gana en {GAN["JUNTS"]} municipios, frente a {GAN23["JUNTS"]} en 2023; '
      f'el mayor es Matadepera. En Amer, el pueblo de Puigdemont, baja del {p(V(M23, "JUNTS")[AMER])} % al {p(V(M, "JUNTS")[AMER])} %, pero sigue ganando.')
B6 = f'''<p data-tipo="dato">Junts bajó el 29N en {J_BAJA} de los {NMUN} municipios catalanes escrutados, según el escrutinio provisional de Interior. En toda Cataluña pasó del {p(PCT23["JUNTS"])} % del voto válido al {p(PCT["JUNTS"])} % y de {E23["JUNTS"]} a {E26["JUNTS"]} diputados.</p>
{cita('junts')}{g6a}
<h2>Menos municipios, y más pequeños</h2>
<p data-tipo="dato">Junts es la lista más votada en {GAN["JUNTS"]} municipios, frente a {GAN23["JUNTS"]} en 2023. De los que ganó entonces, {J_PIERDE["ERC"]} son ahora de ERC y {J_PIERDE["PSOE"]} del PSC; {J_PIERDE["PP"]} pasan al PP. El mayor que gana es Matadepera, con {n(J_MAX)} electores, seguido de {nm(JW.index[1])} y {nm(JW.index[2])}: no gana en ninguno de más de 8.000. En 2023, el mayor de los suyos era {nm(J23_BIG.index[0])}, con {n(J23_BIG.iloc[0])}.</p>
{g6c}
{g6b}
<p data-tipo="dato">Donde más baja, entre los municipios de más de 2.000 electores, es en {nm(J_BIG.index[0])} ({sg(J_BIG.iloc[0])} puntos), {nm(J_BIG.index[1])} ({sg(J_BIG.iloc[1])}) y {nm(J_BIG.index[2])} ({sg(J_BIG.iloc[2])}). En L'Aldea, donde más cae, Vox sube {p(DIF["VOX"][next(c for c in M.index if nm(c) == "L'Aldea")])} puntos. Sube en {SUBE["JUNTS"]} municipios; donde más, entre los de más de 2.000 electores, en {nm(DIF["JUNTS"][M.censo >= 2000].idxmax())} ({sg(DIF["JUNTS"][M.censo >= 2000].max())}).</p>
<p data-tipo="dato">En Amer (Girona), el pueblo de Carles Puigdemont, Junts sigue siendo la más votada, pero baja del {p(V(M23, "JUNTS")[AMER])} % al {p(V(M, "JUNTS")[AMER])} %. ERC sube allí del {p(V(M23, "ERC")[AMER])} % al {p(V(M, "ERC")[AMER])} %.</p>
{g6d}
{CAVEAT}<p data-tipo="contexto">Antes del 29N contamos {L("junts-girona-puigdemont-29n", "cuánto pesaba Junts en Girona")} y {L("mapa-electoral-cataluna-29n", "el mapa electoral de Cataluña")}.</p>
'''
Q6 = [('¿En cuántos municipios ha bajado Junts el 29N?', f'En {J_BAJA} de los {NMUN} municipios catalanes escrutados, según el escrutinio provisional de Interior.'),
      ('¿Cuántos diputados tiene Junts tras el 29N?', f'{E26["JUNTS"]}, frente a {E23["JUNTS"]} en 2023.')]
pieza(S6, 'Junts baja en 764 municipios', T6, K6, FECHA, mapa29n.ESTILO + POP_ESTILO + B6, Q6,
      f'{L("junts-girona-puigdemont-29n", "Junts en Girona")} · {L("mapa-electoral-cataluna-29n", "El mapa electoral de Cataluña")}', FOOT, scripts=script(D6))
print(T6); print(K6)

# ================================================================ 10. PSC
S10 = 'psc-baja-sube-salt-elecciones-generales-29n'
BIG = M.censo >= 20000
P_BIG = int(((G26 == 'PSOE') & BIG).sum()); NBIG = int(BIG.sum())
assert (P_BIG, NBIG) == (50, 51)
SALT = next(c for c in M.index if nm(c) == 'Salt'); STC = next(c for c in M.index if nm(c) == 'Sant Cugat del Vallès')
P_SUBE_BIG = DIF['PSOE'][M.censo >= 2000].sort_values(ascending=False)
assert V(M, 'PSOE')[M.censo >= 2000].idxmax() == SALT
P_BAJA_BIG = DIF['PSOE'][M.censo >= 2000].sort_values()
assert P_SUBE_BIG.index[0] == SALT
P_PP = {k: VT(M[M.index.str[:2] == k], 'PSOE') for k in CAT}; P_PP23 = {k: VT(M23[M23.index.str[:2] == k], 'PSOE') for k in CAT}
CIU = M[BIG].sort_values('censo', ascending=False)
EXTRA10 = {c: f'PSC: {n(int(M.at[c, "PSOE"]))} votos ({p(V(M, "PSOE")[c])} %), {sg(DIF["PSOE"][c])} puntos desde 2023' for c in M.index}
D10 = {'M29': {'dp': {'modo': 'dif:PSOE', 'solo': CAT, 'tramos': [2, 4, 6, 8, 10], 'marca': [SALT], 'extra': EXTRA10, 'etiqueta': 'Cambio del voto al PSC por municipio'},
               'pv': {'modo': 'voto:PSOE', 'solo': CAT, 'tramos': [10, 20, 30, 40], 'extra': EXTRA10, 'etiqueta': 'Voto al PSC por municipio'}},
       'POP': {'prov': PROV_POP}}
g10a = figura(f'El PSC sube en {SUBE["PSOE"]} municipios y baja en {PSC_BAJA}', 'Cambio del voto al PSC entre 2023 y el 29N, en puntos. En rojo, donde sube; en gris, donde baja. Con borde, Salt. Pasa el dedo o el ratón por cada municipio',
              mapa29n.caja('dp'), 'Fuente: Ministerio del Interior; 29N, escrutinio provisional; 2023, resultados por mesa.')
g10b = figura(f'El PSC gana en {P_BIG} de las {NBIG} ciudades de más de 20.000 electores', 'Voto al PSC el 29N y cambio desde 2023 en los municipios catalanes de más de 20.000 electores, de mayor a menor',
              barras([(nm(c), V(M, 'PSOE')[c], col('PSOE') if G26[c] == 'PSOE' else col(G26[c]), f'{p(V(M, "PSOE")[c])} % ({sg(DIF["PSOE"][c])})') for c in CIU.index[:20]],
                     max(V(M, 'PSOE')[c] for c in CIU.index[:20]), 'Voto al PSC en las 20 ciudades más grandes', W=440, ml=200, separar=True),
              'Fuente: Ministerio del Interior, escrutinio provisional del 29N. Las 20 más grandes; las 51, en la tabla.',
              tabla=(['Municipio', 'Electores', 'PSC 29N', 'Cambio (puntos)', 'Más votado'], [[nm(c), n(M.at[c, 'censo']), f'{p(V(M, "PSOE")[c])} %', sg(DIF['PSOE'][c]), nom(G26[c])] for c in CIU.index]))
g10c = figura('El PSC, municipio a municipio', 'Voto al PSC el 29N; más intenso, más voto. Pasa el dedo o el ratón por cada municipio', mapa29n.caja('pv'),
              'Fuente: Ministerio del Interior, escrutinio provisional del 29N. Tramos: 10, 20, 30 y 40 %.')
g10d = figura('El PSC, provincia a provincia', 'Voto al PSC el 29N en cada provincia catalana. Pasa el dedo o el ratón por cada provincia',
              mapa_prov('prov', {k: col('PSOE') for k in CAT}, {k: max(.15, min(1, P_PP[k] / 32)) for k in CAT}, 'Voto al PSC por provincia', {k: f'{p(P_PP[k])} %' for k in CAT}),
              'Fuente: Ministerio del Interior, escrutinio provisional del 29N.',
              tabla=(['Provincia', 'PSC 29N', 'PSC 2023'], [[NP[k], f'{p(P_PP[k])} %', f'{p(P_PP23[k])} %'] for k in CAT]))
T10 = f'El PSC baja {p(PCT23["PSOE"] - PCT["PSOE"])} puntos en Cataluña pero gana en {P_BIG} de las {NBIG} ciudades de más de 20.000 electores; donde más sube es Salt'
K10 = (f'Pasa del {p(PCT23["PSOE"])} % al {p(PCT["PSOE"])} % y de {E23["PSOE"]} a {E26["PSOE"]} diputados, y sigue siendo la lista más votada en Cataluña. '
       f'Solo se le escapa Sant Cugat, que gana el PP. En Salt sube {p(DIF["PSOE"][SALT])} puntos, hasta el {p(V(M, "PSOE")[SALT])} %.')
B10 = f'''<p data-tipo="dato">El PSC fue la lista más votada en Cataluña el 29N, con el {p(PCT["PSOE"])} % del voto válido, pero {p(PCT23["PSOE"] - PCT["PSOE"])} puntos por debajo del {p(PCT23["PSOE"])} % de 2023, según el escrutinio provisional de Interior. Saca {E26["PSOE"]} diputados, {E23["PSOE"] - E26["PSOE"]} menos. Baja en {PSC_BAJA} de los {NMUN} municipios y gana en {GAN["PSOE"]}, frente a {GAN23["PSOE"]} en 2023.</p>
{cita('psc')}{g10a}
<h2>Las ciudades siguen siendo suyas</h2>
<p data-tipo="dato">Aun así, el PSC es el más votado en {P_BIG} de los {NBIG} municipios catalanes de más de 20.000 electores. La excepción es Sant Cugat del Vallès, donde gana el PP con el {p(V(M, "PP")[STC])} %, frente al {p(V(M, "PSOE")[STC])} % del PSC, que baja {p(-DIF["PSOE"][STC])} puntos. En Barcelona saca el {p(V(M, "PSOE")[CIU.index[0]])} % ({sg(DIF["PSOE"][CIU.index[0]])}), y en L'Hospitalet, el {p(V(M, "PSOE")[next(c for c in CIU.index if nm(c).startswith("L'Hospitalet"))])} %.</p>
{g10b}
<h2>Salt, a contracorriente</h2>
<p data-tipo="dato">Donde más sube el PSC, entre los municipios de más de 2.000 electores, es en Salt (Girona): {sg(DIF["PSOE"][SALT])} puntos, hasta el {p(V(M, "PSOE")[SALT])} %, su mejor resultado en un municipio de ese tamaño. Le siguen {nm(P_SUBE_BIG.index[1])} ({sg(P_SUBE_BIG.iloc[1])}) y {nm(P_SUBE_BIG.index[2])} ({sg(P_SUBE_BIG.iloc[2])}). En Salt, ERC saca el {p(V(M, "ERC")[SALT])} %, Vox el {p(V(M, "VOX")[SALT])} % y el PP el {p(V(M, "PP")[SALT])} %; la participación fue del {p(100 * M.at[SALT, "votantes"] / M.at[SALT, "censo"])} %, frente al {p(PART)} % de Cataluña.</p>
<p data-tipo="dato">Donde más baja, entre los de más de 2.000 electores, es en {nm(P_BAJA_BIG.index[0])} ({sg(P_BAJA_BIG.iloc[0])} puntos), {nm(P_BAJA_BIG.index[1])} ({sg(P_BAJA_BIG.iloc[1])}) y {nm(P_BAJA_BIG.index[2])} ({sg(P_BAJA_BIG.iloc[2])}), en el Vallès.</p>
{g10c}
{g10d}
{CAVEAT}<p data-tipo="contexto">Antes del 29N contamos {L("girona-barri-a-barri-29n", "cómo vota Girona barrio a barrio")} y {L("mapa-electoral-cataluna-29n", "el mapa electoral de Cataluña")}.</p>
'''
Q10 = [('¿Cuánto ha bajado el PSC el 29N?', f'Del {p(PCT23["PSOE"])} % al {p(PCT["PSOE"])} % del voto válido en Cataluña, y de {E23["PSOE"]} a {E26["PSOE"]} diputados, según el escrutinio provisional.'),
       ('¿Dónde ha subido más el PSC?', f'En Salt (Girona), {sg(DIF["PSOE"][SALT])} puntos, hasta el {p(V(M, "PSOE")[SALT])} %.')]
pieza(S10, 'El PSC y Salt', T10, K10, FECHA, mapa29n.ESTILO + POP_ESTILO + B10, Q10,
      f'{L("girona-barri-a-barri-29n", "Girona, barrio a barrio")} · {L("mapa-electoral-cataluna-29n", "El mapa electoral de Cataluña")}', FOOT, scripts=script(D10))
print(T10); print(K10)

# ================================================================ 7. Empates y un voto
S7 = 'empates-un-voto-cataluna-elecciones-generales-29n'
EMP = list(M[G26 == 'EMPATE'].sort_values('censo', ascending=False).index)
UNO = list(M[(MG26 == 1) & (G26 != 'EMPATE')].sort_values('censo', ascending=False).index)
assert (len(EMP), len(UNO)) == (12, 31), (len(EMP), len(UNO))
MG23 = R.ganador(M23, [k for k in R.C23 if k in M23])[2].reindex(M.index)   # margen de 2023 con las listas de 2023 (Sumar, la CUP...), no con las de 2026
EMP23, UNO23 = int((G23 == 'EMPATE').sum()), int(((MG23 == 1) & (G23 != 'EMPATE')).sum())
assert (EMP23, UNO23) == (15, 30), (EMP23, UNO23)


def dos(c):
    v = M.loc[c, [k for k in R.P26 if k in M]].astype(int).sort_values(ascending=False)
    return v.index[0], v.index[1], int(v.iloc[0]), int(v.iloc[1])


PAR = {c: dos(c) for c in EMP + UNO}
CAMBIA_UNO = [c for c in UNO if G26[c] != G23[c]]
FIG = next(c for c in UNO if nm(c) == 'Fígols')
assert PAR[FIG][:2] == ('PP', 'PSOE') and G23[FIG] == 'JUNTS'
EXTRA7 = {c: (f'Empate: {nom(PAR[c][0])} y {nom(PAR[c][1])}, {n(PAR[c][2])} votos cada uno' if c in EMP else f'{nom(PAR[c][0])} gana por un voto: {n(PAR[c][2])} a {n(PAR[c][3])} ({nom(PAR[c][1])})') for c in EMP + UNO}
D7 = {'M29': {'ajus': {'modo': 'lista', 'solo': CAT, 'cods': EMP + UNO, 'extra': EXTRA7, 'etiqueta': 'Municipios con empate o ganados por un voto'}}}
filas7 = [[nm(c), NP[c[:2]], n(M.at[c, 'censo']), 'Empate' if c in EMP else 'Un voto', f'{nom(PAR[c][0])} {n(PAR[c][2])}', f'{nom(PAR[c][1])} {n(PAR[c][3])}',
           'Empate' if G23[c] == 'EMPATE' else nom(G23[c])] for c in EMP + UNO]
g7a = figura(f'{len(EMP)} empates y {len(UNO)} municipios ganados por un voto', 'En color, el partido que gana por un voto; en gris oscuro, los empates. Pasa el dedo o el ratón por cada municipio',
             mapa29n.caja('ajus'), 'Fuente: Ministerio del Interior, escrutinio provisional del 29N.', leyenda=LEY_GAN)
g7b = figura('Todos, uno a uno', 'Municipios catalanes donde los dos primeros empataron el 29N o el primero ganó por un voto, de mayor a menor',
             barras([(nm(c), M.at[c, 'censo'], '#8a8486' if c in EMP else col(PAR[c][0]), n(M.at[c, 'censo'])) for c in (EMP + UNO)[:15]],
                    max(M.at[c, 'censo'] for c in EMP + UNO), 'Electores de los municipios más ajustados', W=440, ml=200, separar=True),
             'Fuente: Ministerio del Interior, escrutinio provisional del 29N. Barras: electores; los 15 más grandes. Todos, en la tabla.',
             tabla=(['Municipio', 'Provincia', 'Electores', 'Resultado', 'Primero', 'Segundo', 'Ganó en 2023'], filas7))
T7 = f'{ {12: "Doce"}[len(EMP)]} empates y {len(UNO)} pueblos decididos por un solo voto: los municipios catalanes más ajustados del 29N'
K7 = (f'El mayor empate es el de {nm(EMP[0])}, con {n(M.at[EMP[0], "censo"])} electores, y el mayor ganado por un voto, {nm(UNO[0])}. '
      f'En Fígols, de {n(M.at[FIG, "censo"])} electores, el PP gana al PSC por {n(PAR[FIG][2])} votos a {n(PAR[FIG][3])}; en 2023 ganó Junts. En 2023 hubo {EMP23} empates y {UNO23} municipios ganados por un voto.')
B7 = f'''<p data-tipo="dato">En {len(EMP)} municipios catalanes, los dos primeros sacaron el 29N exactamente los mismos votos, y en otros {len(UNO)} el primero ganó por un solo voto, según el escrutinio provisional de Interior. Casi todos son pueblos pequeños: solo {sum(1 for c in EMP + UNO if M.at[c, "censo"] >= 1000)} tienen más de 1.000 electores.</p>
<p data-tipo="dato">El mayor empate es el de {nm(EMP[0])} ({NP[EMP[0][:2]]}), con {n(M.at[EMP[0], "censo"])} electores: {nom(PAR[EMP[0]][0])} y {nom(PAR[EMP[0]][1])} sacaron {n(PAR[EMP[0]][2])} votos cada uno. Le siguen {nm(EMP[1])} ({nom(PAR[EMP[1]][0])} y {nom(PAR[EMP[1]][1])}, {n(PAR[EMP[1]][2])}) y {nm(EMP[2])} ({nom(PAR[EMP[2]][0])} y {nom(PAR[EMP[2]][1])}, {n(PAR[EMP[2]][2])}).</p>
{g7a}
<h2>Por un voto</h2>
<p data-tipo="dato">El mayor municipio ganado por un voto es {nm(UNO[0])} ({NP[UNO[0][:2]]}, {n(M.at[UNO[0], "censo"])} electores), donde {nom(PAR[UNO[0]][0])} sacó {n(PAR[UNO[0]][2])} votos y {nom(PAR[UNO[0]][1])}, {n(PAR[UNO[0]][3])}. En {len(CAMBIA_UNO)} de los {len(UNO)}, ese voto cambió el ganador de 2023. En Fígols (Berguedà), de {n(M.at[FIG, "censo"])} electores, el PP ganó al PSC por {n(PAR[FIG][2])} votos a {n(PAR[FIG][3])}; en 2023 había ganado Junts.</p>
<p data-tipo="dato">Los duelos más repetidos son entre ERC y Junts y entre ERC y el PSC. En 2023 hubo {EMP23} empates y {UNO23} municipios ganados por un voto.</p>
{g7b}
<p data-tipo="contexto">Son resultados del escrutinio provisional. El escrutinio general, que hacen las juntas electorales desde el 2 de diciembre con las actas de las mesas, puede mover algún voto y, en estos pueblos, cambiar el ganador. Los pueblos que se ganaron por un voto en toda España en 2023 están en {L("ganar-por-un-voto-29n", "esta pieza")}, y los empates y unanimidades, en {L("pueblos-unanimes-empates-29n", "esta otra")}.</p>
'''
Q7 = [('¿Cuántos municipios catalanes empataron el 29N?', f'{len(EMP)}, según el escrutinio provisional de Interior; el mayor, {nm(EMP[0])}.'),
      ('¿Cuántos se ganaron por un voto?', f'{len(UNO)}; el mayor, {nm(UNO[0])}.')]
pieza(S7, 'Empates y un voto en Cataluña', T7, K7, FECHA, mapa29n.ESTILO + POP_ESTILO + B7, Q7,
      f'{L("ganar-por-un-voto-29n", "Ganar por un voto")} · {L("records-municipios-elecciones-generales-29n", "Los récords del 29N")}', FOOT, scripts=script(D7))
print(T7); print(K7)
