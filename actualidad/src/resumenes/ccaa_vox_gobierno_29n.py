"""El voto al PP y a Vox el 29N en las cuatro comunidades donde gobiernan juntos (Andalucía, Aragón, Castilla y León y
Extremadura, tras las autonómicas de 2025-2026), frente al resto de España.

Reportaje del 30-11-2026 (Nacho, 29-11: «Las ccaa donde gobierna VOX... Cómo ha ido el voto a vox y pp ahí»).
Fuente de los gobiernos: Infobae (5-7-2026), Euronews (9-6-2026, Castilla y León). Porcentajes sobre votos válidos
(candidaturas y blancos). 29N: resultados_29n.py (escrutinio provisional, sin voto exterior); 2023: por mesa, sin voto
exterior; el PP de 2023 en Navarra suma UPN (como UPN-PP en 2026). Escaños: Interior por provincia (2023, definitivos con CERA).
Uso, desde la raíz: python3 actualidad/src/resumenes/ccaa_vox_gobierno_29n.py
"""
import collections
import json

import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, barras, figura, mapa_provincias, n, pieza
from graficos29n import dispersion

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = lambda v: ('+' if v > 0 else '') + n(v, 1)
SLUG = 'ccaa-gobierno-pp-vox-voto-elecciones-generales-29n'
nom, col = R.nom, R.col
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')
INFOBAE = 'https://www.infobae.com/espana/2026/07/05/cuatro-vicepresidencias-nueve-consejerias-y-puestos-clave-en-medioambiente-cultura-y-ayudas-sociales-todo-lo-que-ha-sacado-vox-de-la-maraton-electoral-de-2026/'
EURONEWS = 'https://es.euronews.com/my-europe/2026/06/09/manueco-investido-presidente-de-castilla-y-leon-gracias-al-acuerdo-entre-pp-y-vox'
GOB = ['andalucia', 'aragon', 'castilla-y-leon', 'extremadura']
NOMC = {k: v[0] for k, v in R.CCAA.items()}
C26, C23 = R.CC26, R.CC23
pc = lambda df, k: 100 * df[k] / df.validos
K23 = {'PP': 'PP_NAV', 'VOX': 'VOX', 'PSOE': 'PSOE'}


def bloque(c26, c23):
    o = {}
    for k in ('PP', 'VOX', 'PSOE'):
        o[k] = pc(c26, k); o[k + '23'] = pc(c23, K23[k]); o['d' + k] = o[k] - o[k + '23']
    o['suma'] = o['PP'] + o['VOX']; o['suma23'] = o['PP23'] + o['VOX23']
    return o


# Vox no tuvo lista en Santa Cruz de Tenerife en 2023: esa provincia queda fuera de las comparaciones (Canarias, solo Las Palmas; el resto de España, sin ella)
SIN = '38'
CC = {c: bloque(C26.loc[c], C23.loc[c]) for c in C26.index}
CC['canarias'] = bloque(R.PR26.loc['35'], R.PR23.loc['35'])
G = bloque(C26.loc[GOB].sum(), C23.loc[GOB].sum())
RESTO = bloque(C26.drop(GOB).sum() - R.PR26.loc[SIN], C23.drop(GOB).sum() - R.PR23.loc[SIN])
ES = bloque(R.T26, R.T23)
# provincias
PR26, PR23 = R.PR26, R.PR23
PRV = {c: bloque(PR26.loc[c], PR23.loc[c]) | {'n': R.PROV_NOMBRE[c], 'cc': R.PROV_CCAA[c], 'gob': R.PROV_CCAA[c] in GOB, 'censo': PR26.loc[c].censo} for c in PR26.index if c != SIN}
# escaños por comunidad
esc26 = collections.defaultdict(collections.Counter); esc23 = collections.defaultdict(collections.Counter)
for cp, o in R.W['ambitos']['PR'].items():
    for s, _, e in o['c']:
        esc26[R.PROV_CCAA[cp]][R.familia(s)] += e
for cp, o in R.W['ant23']['ambitos']['PR'].items():
    for s, _, e in o['c']:
        k = R.familia(s); k = 'PP' if s in ('U.P.N.', 'UPN') else k
        esc23[R.PROV_CCAA[cp]][k] += e
EG26 = sum((esc26[c] for c in GOB), collections.Counter()); EG23 = sum((esc23[c] for c in GOB), collections.Counter())
ORD = sorted(GOB, key=lambda c: -CC[c]['dVOX'])
VOX_MAS = sorted(CC, key=lambda c: -CC[c]['dVOX'])
PP_BAJA = sorted([c for c in CC if c not in ('ceuta', 'melilla')], key=lambda c: CC[c]['dPP'])
RANK = lambda lst, c: lst.index(c) + 1

# ---------------------------------------------------------------- gráficos
filas = []
for c in ORD + ['_g', '_r']:
    d = G if c == '_g' else RESTO if c == '_r' else CC[c]
    nm = 'Las cuatro, juntas' if c == '_g' else 'Resto de España' if c == '_r' else NOMC[c]
    filas.append((nm, d))
g_vox = figura('Vox sube algo más en las cuatro comunidades, sobre todo en Andalucía y Aragón', 'Cambio del voto a Vox entre 2023 y el 29N, en puntos sobre los votos válidos',
               barras([(nm, d['dVOX'], col('VOX'), sg(d['dVOX'])) for nm, d in filas], max(d['dVOX'] for _, d in filas) * 1.3, 'Cambio de Vox', W=430, ml=150),
               'Fuente: Ministerio del Interior, escrutinio provisional sin voto exterior. Cálculo propio.')
g_pp = figura('Y el PP baja, sobre todo en Andalucía', 'Cambio del voto al PP entre 2023 y el 29N, en puntos sobre los votos válidos (en gris, donde baja)',
              barras([(nm, abs(d['dPP']), col('PP') if d['dPP'] >= 0 else 'var(--otros)', sg(d['dPP'])) for nm, d in filas], max(abs(d['dPP']) for _, d in filas) * 1.4,
                     'Cambio del PP', W=430, ml=150),
              'Fuente: Ministerio del Interior, escrutinio provisional sin voto exterior. Barras en valor absoluto. Cálculo propio.',
              tabla=(['Comunidad', 'PP 29N', 'PP 2023', 'Vox 29N', 'Vox 2023', 'PSOE 29N', 'PSOE 2023', 'PP + Vox 29N', 'PP + Vox 2023'],
                     [[NOMC[c] + (' *' if c in GOB else '') + (' (solo Las Palmas)' if c == 'canarias' else ''), p(CC[c]['PP']), p(CC[c]['PP23']), p(CC[c]['VOX']), p(CC[c]['VOX23']), p(CC[c]['PSOE']), p(CC[c]['PSOE23']),
                       p(CC[c]['suma']), p(CC[c]['suma23'])] for c in sorted(CC, key=lambda c: -CC[c]['dVOX'])]))
mx = max(abs(PRV[c]['dVOX']) for c in PRV)
g_mapa = figura('Cuánto sube Vox en cada provincia', 'Cambio del voto a Vox entre 2023 y el 29N; más intenso, más sube. Pasa el dedo o el ratón por cada provincia',
                '<div data-pop="vp">' + mapa_provincias({c: col('VOX') for c in PRV}, {},
                                'Mapa del cambio de Vox por provincia', opacidad={c: max(0.1, min(1, PRV[c]['dVOX'] / 8)) for c in PRV}, claves=True) + '</div>',
                'Fuente: Ministerio del Interior. En gris, Santa Cruz de Tenerife, donde Vox no tuvo lista en 2023. Cálculo propio.')
pts = [(f['dPP'], f['dVOX'], 'var(--vox)' if f['gob'] else 'var(--otros)', c, f['censo'], f['n']) for c, f in PRV.items() if c not in ('51', '52')]
POP = {c: R.pop_prov(c, f'<b>{f["n"]}</b> · {NOMC[f["cc"]]}<br>PP {sg(f["dPP"])} · Vox {sg(f["dVOX"])} puntos') for c, f in PRV.items()}   # votos y % (Nacho, 30-11)
g_disp = figura('Provincia a provincia: lo que pierde el PP y lo que gana Vox', 'Cambio del PP (horizontal) y de Vox (vertical) entre 2023 y el 29N, en puntos. En verde, las provincias de las cuatro comunidades con Vox en el gobierno. Sin Ceuta ni Melilla',
                dispersion(pts, 'Cambio del PP y de Vox por provincia', 'PP (puntos)', 'Vox (puntos)', pop='cv', radio=11, W=430, H=430,
                           rotulos=[c for c in ('41', '29', '11', '04', '50', '47', '06', '28', '46', '38', '35', '26') if c in PRV]),
                'Fuente: Ministerio del Interior. Tamaño según electores. Cálculo propio.',
                leyenda=[('Comunidades con Vox en el gobierno', 'var(--vox)'), ('Resto', 'var(--otros)')])
CODS_GOB = [c for c in R.PROV_CCAA if R.PROV_CCAA[c] in GOB]
D = {'M29': {'vg': {'modo': 'dif:VOX', 'solo': CODS_GOB, 'tramos': [2, 4, 6, 8, 10], 'etiqueta': 'Cambio del voto a Vox en las cuatro comunidades'}}, 'POP': {'cv': POP, 'vp': POP}}
g_mun = figura('Municipio a municipio', 'Cambio del voto a Vox entre 2023 y el 29N en Andalucía, Aragón, Castilla y León y Extremadura, en puntos; en gris, donde baja',
               mapa29n.caja('vg'), 'Fuente: Ministerio del Interior. Cálculo propio.')

# ---------------------------------------------------------------- texto
A_ = CC['andalucia']
cuerpo = f'''
<p data-tipo="dato">En las cuatro comunidades donde el PP gobierna con Vox, Andalucía, Aragón, Castilla y León y Extremadura, Vox subió el 29N {p(G["dVOX"])} puntos sobre las generales de 2023, hasta el {p(G["VOX"])} % de los votos válidos. En el resto de España, sin Santa Cruz de Tenerife, donde Vox no tuvo lista en 2023, subió {p(RESTO["dVOX"])}. El PP, en cambio, {"bajó" if G["dPP"] < 0 else "subió"} {p(abs(G["dPP"]))} puntos en esas cuatro comunidades, hasta el {p(G["PP"])} %, mientras en ese resto de España {"apenas se movió" if abs(RESTO["dPP"]) < 0.25 else ("subió" if RESTO["dPP"] > 0 else "bajó")} ({sg(RESTO["dPP"])}).</p>
<p data-tipo="dato">La diferencia en el PP la marca Andalucía, la mayor de las cuatro: allí el PP bajó {p(-A_["dPP"])} puntos y Vox subió {p(A_["dVOX"])}. En las otras tres, el PP subió: {ord_([f"{NOMC[c]} ({sg(CC[c]['dPP'])})" for c in GOB if c != "andalucia"])}.</p>
<div class="resumen"><b>En corto</b><ul>
<li>Vox sube {p(G["dVOX"])} puntos en las cuatro comunidades con gobierno PP-Vox y {p(RESTO["dVOX"])} en el resto (sin Santa Cruz de Tenerife).</li>
<li>El PP baja {p(-G["dPP"]) if G["dPP"] < 0 else "–"} puntos en las cuatro, por Andalucía ({sg(A_["dPP"])}); sube en Aragón, Castilla y León y Extremadura.</li>
<li>Juntos, PP y Vox suman el {p(G["suma"])} % en las cuatro ({sg(G["suma"] - G["suma23"])} puntos) y el {p(RESTO["suma"])} % en el resto, sin Santa Cruz de Tenerife.</li>
<li>En escaños, las cuatro eligen {sum(EG26.values())} diputados: el PP saca {EG26["PP"]} ({EG23["PP"]} en 2023) y Vox, {EG26["VOX"]} ({EG23["VOX"]}).</li>
</ul></div>
{g_vox}
<h2>Un año de gobiernos con Vox</h2>
<p data-tipo="contexto">Las autonómicas encadenadas entre diciembre de 2025 y la primavera de 2026 terminaron con Vox dentro de cuatro gobiernos del PP. Según el recuento de <a href="{INFOBAE}">Infobae</a> del 5 de julio, el partido de Santiago Abascal sacó de esa «maratón electoral» cuatro vicepresidencias y nueve consejerías, en Extremadura, Aragón, Castilla y León y Andalucía. En Castilla y León, Alfonso Fernández Mañueco fue investido presidente en junio «gracias al acuerdo entre PP y Vox», como tituló <a href="{EURONEWS}">Euronews</a>.</p>
<p data-tipo="contexto">Las generales del domingo eran la primera prueba de esos acuerdos en las urnas. Vox llegaba a ellas como socio de gobierno en cuatro de las diecisiete comunidades.</p>
<p data-tipo="contexto">Los dos socios del Gobierno andaluz leyeron la noche en clave propia. El presidente de la Junta, Juanma Moreno (PP): «Andalucía ha votado cambio y España ha votado cambio». Su vicepresidente, Manuel Gavira (Vox), escribió en X: «El amor a la Patria ha vencido a la corrupción, a la traición y a la mentira». Las dos frases, según el directo de <a href="https://www.elmira.es/articulo/nacional/elecciones-29n-2026-directo-votaciones-ultima-hora-feijoo-abascal-pedro-sanchez/20261129132439631590.html">El MIRA</a>.</p>
{g_pp}
<h2>Andalucía, el caso aparte</h2>
<p data-tipo="dato">En Andalucía, el PP sacó el {p(A_["PP"])} % de los votos válidos, frente al {p(A_["PP23"])} % de 2023, y Vox pasó del {p(A_["VOX23"])} % al {p(A_["VOX"])} %. El PSOE bajó {p(-A_["dPSOE"])} puntos. Es {f"la {RANK(PP_BAJA, 'andalucia')}.ª comunidad donde más baja el PP" if RANK(PP_BAJA, 'andalucia') > 1 else "la comunidad donde más baja el PP"}, sin contar Ceuta y Melilla{f", después de {ord_([NOMC[c] for c in PP_BAJA[:RANK(PP_BAJA, 'andalucia') - 1]])}" if RANK(PP_BAJA, 'andalucia') > 1 else ""}.</p>
<p data-tipo="patron">En Andalucía compitió también Adelante Andalucía, que el 29N sacó escaños, y la comparación con 2023 mezcla cambios entre muchos partidos a la vez. Que el PP baje donde gobierna con Vox no prueba que la coalición le reste votos: también baja en comunidades donde Vox no está en el gobierno, como {ord_([NOMC[c] for c in PP_BAJA if c not in GOB][:3])}.</p>
{g_disp}
{g_mapa}
<h2>Aragón, Castilla y León y Extremadura</h2>
<p data-tipo="dato">En las otras tres, el PP mejoró: {ord_([f"en {NOMC[c]} pasó del {p(CC[c]['PP23'])} % al {p(CC[c]['PP'])} %" for c in GOB if c != "andalucia"])}. Vox también subió en las tres: {ord_([f"{sg(CC[c]['dVOX'])} puntos en {NOMC[c]}" for c in GOB if c != "andalucia"])}.</p>
<p data-tipo="dato">Donde más subió Vox de toda España fue en {ord_([f"{NOMC[c]} ({sg(CC[c]['dVOX'])})" for c in VOX_MAS[:3]])}, ninguna de ellas con Vox en el gobierno{"" if not set(VOX_MAS[:3]) & set(GOB) else " (revisar)"}.</p>
{g_mun}
<p data-tipo="contexto">Cómo cambió el voto de cada partido en todos los municipios está en {L("vuelcos-municipios-elecciones-generales-29n", "la pieza de los vuelcos")}, y los resultados de cada comunidad, en la <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">página de resultados</a>.</p>
'''
if set(VOX_MAS[:3]) & set(GOB):
    raise SystemExit('Revisar la frase de las comunidades donde más sube Vox')
preguntas = [
    ('¿Cómo le fue a Vox en las comunidades donde gobierna con el PP?', f'Subió {p(G["dVOX"])} puntos sobre 2023 en Andalucía, Aragón, Castilla y León y Extremadura juntas, hasta el {p(G["VOX"])} %; en el resto de España, sin Santa Cruz de Tenerife (donde no tuvo lista en 2023), subió {p(RESTO["dVOX"])}.'),
    ('¿Y al PP?', f'Bajó {p(-G["dPP"])} puntos en esas cuatro comunidades, por Andalucía ({sg(A_["dPP"])}); en Aragón, Castilla y León y Extremadura subió.'),
    ('¿En qué comunidades gobierna Vox con el PP?', 'En Andalucía, Aragón, Castilla y León y Extremadura, tras las autonómicas de 2025 y 2026.'),
]
enlaces = (f'<a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026</a> · '
           f'{L("vuelcos-municipios-elecciones-generales-29n", "Los vuelcos del 29N, pueblo a pueblo")}')
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados por mesa de 2023, sin voto exterior. Porcentajes sobre los votos válidos. '
        'Script: actualidad/src/resumenes/ccaa_vox_gobierno_29n.py.')
titulo = (f'Donde gobiernan juntos, Vox sube {p(G["dVOX"])} puntos y el PP baja {p(-G["dPP"])}: '
          f'el 29N en Andalucía, Aragón, Castilla y León y Extremadura')
dek = (f'En el resto de España, sin Santa Cruz de Tenerife, Vox sube {p(RESTO["dVOX"])} y el PP {"apenas se mueve" if abs(RESTO["dPP"]) < 0.25 else ("sube" if RESTO["dPP"] > 0 else "baja")}. '
       f'La bajada del PP se concentra en Andalucía ({sg(A_["dPP"])}); en las otras tres comunidades, sube.')
datos_js = '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS + '</script>\n'
pieza(SLUG, 'Las comunidades de PP y Vox, el 29N', titulo, dek, '30 de noviembre de 2026', mapa29n.ESTILO + POP_ESTILO + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(titulo); print(dek); print(dict(EG26), dict(EG23)); print([(c, round(CC[c]['dVOX'], 1)) for c in VOX_MAS[:5]], PP_BAJA[:6])
