"""La sucesión del PSOE y el calendario de las municipales y autonómicas del 23 de mayo de 2027.

Pieza del 10-12-2026 (Nacho, 9-12 23:49: «Tenemos que hacer algún tema chulo sobre la sucesión del PSOE y cómo afecta a la
fecha y plazos de elecciones mayo»; 10-12 8:30, enfoque A: «El PSOE tiene N días para elegir líder antes de que se convoquen
las elecciones de mayo»).

- Calendario legal: LOREG (texto consolidado del BOE), arts. 42.3, 45, 47, 51 y 195. Los días se cuentan desde la publicación
  del decreto (el día siguiente a su expedición), como en 2023: elecciones el 28-5-2023, decreto publicado el 4-4-2023.
- Lo que se juega el PSOE: municipios donde la lista del PSOE (con el PSC) fue la más votada en las municipales de mayo de
  2023 (generales-2026/descargas/municipios.csv, M2023_gana: lista a lista, desde las mesas de Interior), y quién ganó en
  ellos en las generales de julio de 2023 y el 29N (resultados_29n.py). Población: padrón municipal del INE a 1-1-2023.
Uso, desde la raíz: python3 actualidad/src/resumenes/sucesion_psoe_23m.py
"""
import json
from datetime import date, timedelta

import pandas as pd

import mapa29n
import resultados_29n as R
from comun import BASE, RAIZ, SRC, barras, esc, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
SLUG = 'sucesion-psoe-calendario-23m'
HOY = date(2026, 12, 10)          # fecha de la pieza: los días se cuentan desde aquí
FECHA_LARGA = '10 de diciembre de 2026'

# ---------------------------------------------------------------- fuentes
LOREG = 'https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672'
INFOBAE_DIM = 'https://www.infobae.com/espana/2026/11/30/pedro-sanchez-dimite-deja-su-cargo-como-secretario-general-del-psoe-tras-la-derrota-electoral-del-29n/'
ELDIARIO_CF = 'https://www.eldiario.es/politica/comite-federal-psoe-aprueba-unanimidad-nueva-gestora_1_13718938.html'
SERVIMEDIA = 'https://www.diariosigloxxi.com/texto-s/mostrar/687688/gestora-psoe-aprueba-reglamento-interno-fija-como-prioridad-ganar-autonomicas-municipales-mayo'
DMADRID = 'https://eldiariodemadrid.es/politica/gestora-psoe-reglamento-primarias-municipales-2027-congreso-extraordinario/20261209170825149153.html'
ELESPANOL_CLM = 'https://www.elespanol.com/elespanol/eldigitalcastillalamancha/region/20261209/psoe-elegira-enero-candidatos-alcaldias-toledo-albacete-ciudad-real-consenso-duelo-primarias/1003744488687_0.html'
CHIVITE = 'https://www.infobae.com/america/agencias/2026/12/01/chivite-plantea-una-gestora-en-el-psoe-muy-limitada-en-el-tiempo-con-el-unico-contenido-de-organizar-unas-primarias/'
OBJECTIVE = 'https://theobjective.com/espana/politica/2026-12-02/criticos-psoe-sanchez-gestora-lider/'
TRESCAT_2016 = 'https://www.3cat.cat/324/pedro-sanchez-dimiteix-com-a-secretari-general-del-psoe-despres-dun-comite-federal-convuls/noticia/2751600/'
WIKI_2017 = 'https://en.wikipedia.org/wiki/2017_PSOE_federal_party_congress'

# ---------------------------------------------------------------- calendario
ELECCION = date(2027, 5, 23)
CONVOCA = ELECCION - timedelta(days=54)            # publicación del decreto (art. 42.3: se expide el día 55 antes y se publica al siguiente)
EXPIDE = CONVOCA - timedelta(days=1)
LISTAS_INI, LISTAS_FIN = CONVOCA + timedelta(days=15), CONVOCA + timedelta(days=20)   # art. 45
PROCLAMA = CONVOCA + timedelta(days=27)            # art. 47.3
CAMP_INI = CONVOCA + timedelta(days=38)            # art. 51
CAMP_FIN = ELECCION - timedelta(days=2)            # termina a las 0.00 del día anterior: último día, el viernes
CONSTITUYE = ELECCION + timedelta(days=20)         # art. 195.1
assert (EXPIDE, CONVOCA, LISTAS_INI, LISTAS_FIN, PROCLAMA, CAMP_INI, CAMP_FIN, CONSTITUYE) == (
    date(2027, 3, 29), date(2027, 3, 30), date(2027, 4, 14), date(2027, 4, 19), date(2027, 4, 26), date(2027, 5, 7), date(2027, 5, 21), date(2027, 6, 12))
assert date(2023, 5, 28) - timedelta(days=54) == date(2023, 4, 4)   # comprobación con 2023 (decreto publicado el 4-4-2023)

DIMISION = date(2026, 11, 30)
DIAS_CONVOCA = (CONVOCA - HOY).days
DIAS_LISTAS = (LISTAS_FIN - HOY).days
DIAS_ELECCION = (ELECCION - HOY).days
DIAS_CHIVITE = 90                                  # «en 90 días es posible» (Chivite, 1-12-2026)
CHIVITE_FECHA = date(2026, 12, 1) + timedelta(days=DIAS_CHIVITE)
assert CHIVITE_FECHA == date(2027, 3, 1)
# 2016-2017: Sánchez dimite el 1-10-2016; primarias el 21-5-2017; 39.º Congreso, 16-18 de junio de 2017
DIAS_2016 = (date(2017, 5, 21) - date(2016, 10, 1)).days
SI_2016 = DIMISION + timedelta(days=DIAS_2016)
assert DIAS_2016 == 232 and SI_2016 > CONSTITUYE

MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
fl = lambda d: f'{d.day} de {MESES[d.month - 1]}'
DSEM = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']

# ---------------------------------------------------------------- lo que se juega: municipios donde el PSOE fue primero en mayo de 2023
MU = pd.read_csv(RAIZ / 'generales-2026/descargas/municipios.csv', dtype={'mun_code': str}, low_memory=False,
                 usecols=['mun_code', 'municipio', 'poblacion', 'M2023_gana', 'M2023_PSOE', 'M2023_vPSOE']).set_index('mun_code')
g26, g23, _, _ = R.ganadores(R.M26, R.M23)
MU['g26'], MU['g23'] = g26, g23
# Ganador de mayo de 2023 con TODAS las candidaturas, listas locales incluidas (municipales_23m_datos.py, familia(): las
# listas «… - Candidatura de Progrés» cuentan como PSC). Corrección del 17-12-2026: M2023_gana de municipios.csv no tenía en
# cuenta las listas locales y daba 2.740. Se excluyen los empates a votos en la primera plaza.
M23 = pd.read_csv(SRC / 'resumenes/datos/municipales_23m.csv', dtype={'cod': str}).set_index('cod')
GANA_PSOE = M23[(M23.gana_fam == 'PSOE') & ~((M23.listas > 1) & (M23.gana_votos == M23.segundo_votos))].index
PS = MU[MU.index.isin(GANA_PSOE)]
UMBRAL = 20000
GR = PS[PS.poblacion >= UMBRAL].copy()
N_PSOE_M23 = len(PS)
N_GR = len(GR)
N_GR_TODOS = int((MU.poblacion >= UMBRAL).sum())
G23 = GR.g23.value_counts().to_dict()
G26 = GR.g26.value_counts().to_dict()
N23_PSOE, N26_PSOE, N26_PP = G23.get('PSOE', 0), G26.get('PSOE', 0), G26.get('PP', 0)
N_PSOE_A_PP = int(((GR.g23 == 'PSOE') & (GR.g26 == 'PP')).sum())
N_PP_A_PSOE = int(((GR.g23 == 'PP') & (GR.g26 == 'PSOE')).sum())
N_TODOS_26 = int((PS.g26 == 'PSOE').sum())
N_TODOS_23 = int((PS.g23 == 'PSOE').sum())
POB_GR = int(GR.poblacion.sum())
assert N_PSOE_M23 == 2427, (N_PSOE_M23, N_GR, N23_PSOE, N26_PSOE, N26_PP)
assert set(GR.index) <= set(R.M26.index)
CAP = MU.loc[R.CAPITALES]
CAP_PS = CAP[CAP.index.isin(GANA_PSOE)]
N_CAP = len(CAP_PS)
N_CAP_26 = int((CAP_PS.g26 == 'PSOE').sum())
CORTO = {'35016': 'Las Palmas de Gran Canaria', '03065': 'Elche', '46131': 'Gandia'}
nom = lambda c: CORTO.get(c, MU.at[c, 'municipio'].split('/')[-1] if '/' in MU.at[c, 'municipio'] else MU.at[c, 'municipio'])
PASAN = GR[(GR.g23 == 'PSOE') & (GR.g26 == 'PP')].sort_values('poblacion', ascending=False)
MAYORES = [nom(c) for c in PASAN.index[:6]]

# ---------------------------------------------------------------- gráficos
gris, rojo = 'var(--otros)', 'var(--psoe)'
g_reloj = figura(f'Quedan {DIAS_CONVOCA} días para la convocatoria',
                 f'Días que faltan, desde el {fl(HOY)} de 2026, para cada fecha fija del calendario electoral, y lo que tardó en 2016 la gestora del PSOE en llegar a las primarias',
                 barras([('Convocatoria (30-3)', DIAS_CONVOCA, 'var(--fg)', f'{DIAS_CONVOCA} días'),
                         ('Cierre de listas (19-4)', DIAS_LISTAS, 'var(--fg)', f'{DIAS_LISTAS} días'),
                         ('Elecciones (23-5)', DIAS_ELECCION, 'var(--fg)', f'{DIAS_ELECCION} días'),
                         ('Gestora de 2016 a primarias', DIAS_2016, rojo, f'{DIAS_2016} días')],
                        DIAS_2016, 'Días que quedan hasta cada fecha del calendario electoral', W=640, ml=190),
                 f'Fuente: Ley Orgánica del Régimen Electoral General (arts. 42.3 y 45) y, para 2016, la dimisión de Pedro Sánchez (1-10-2016) y las primarias del 21-5-2017. Cálculo propio.')

HITOS = [  # (fecha, quién, texto)
    (DIMISION, 'psoe', 'Pedro Sánchez deja la secretaría general del PSOE, al día siguiente del 29N.'),
    (date(2026, 12, 5), 'psoe', 'El Comité Federal aprueba la gestora presidida por Francina Armengol.'),
    (date(2026, 12, 9), 'psoe', 'Primera reunión de la gestora: abre las primarias en los municipios de 20.000 habitantes o más. El congreso, sin fecha.'),
    (date(2027, 1, 7), 'psoe', 'Empiezan esas primarias en Castilla-La Mancha.'),
    (CHIVITE_FECHA, 'psoe', 'Noventa días después de su propuesta: María Chivite pide el congreso «a principios de marzo».'),
    (EXPIDE, 'ley', 'Se firman los decretos de convocatoria de las municipales y de las autonómicas sin adelanto.'),
    (CONVOCA, 'ley', 'Se publican y entran en vigor: empieza el calendario electoral.'),
    (LISTAS_INI, 'ley', 'Se abre la presentación de candidaturas.'),
    (LISTAS_FIN, 'ley', 'Último día para presentar las listas.'),
    (date(2027, 4, 27), 'ley', 'Se publican las candidaturas proclamadas.'),
    (CAMP_INI, 'ley', 'Empieza la campaña.'),
    (CAMP_FIN, 'ley', 'Último día de campaña.'),
    (ELECCION, 'ley', 'Municipales y autonómicas.'),
    (CONSTITUYE, 'ley', 'Se constituyen los ayuntamientos y se eligen los alcaldes.'),
    (SI_2016, 'psoe', f'Si la gestora durase lo que la de 2016 ({DIAS_2016} días hasta las primarias), el PSOE elegiría líder por estas fechas.'),
]
assert HITOS == sorted(HITOS, key=lambda h: h[0])
ESTILO_T = '''<style>
.crono{list-style:none;margin:.6rem 0 0;padding:0;font-family:var(--ui);border-left:2px solid var(--rule);margin-left:.45rem}
.crono li{position:relative;padding:.15rem 0 .7rem 1.1rem;line-height:1.35}
.crono li::before{content:"";position:absolute;left:-.5rem;top:.45rem;width:.8rem;height:.8rem;border-radius:50%;background:var(--fg);border:2px solid var(--bg)}
.crono li.psoe::before{background:var(--psoe)} .crono li.hip::before{background:var(--bg);border:2px dashed var(--psoe)}
.crono time{display:block;font-weight:600;font-size:1rem} .crono span{color:var(--muted);font-size:.98rem}
.crono li.psoe time{color:var(--psoe)}
</style>
'''


def crono():
    o = ['<ol class="crono">']
    for d, q, t in HITOS:
        cls = 'hip' if d == SI_2016 else q
        dia = f'{DSEM[d.weekday()]} {fl(d)} de {d.year}'
        o.append(f'<li class="{cls}"><time datetime="{d.isoformat()}">{esc(dia[0].upper() + dia[1:])}</time><span>{esc(t)}</span></li>')
    return ''.join(o) + '</ol>'


g_crono = figura('Dos calendarios: el que fija la ley y el que no tiene el PSOE',
                 'En rojo, las fechas del PSOE; en negro, las de la Ley Electoral, que no se mueven. El círculo discontinuo es una hipótesis, no un plan',
                 crono(),
                 f'Fuentes: LOREG (arts. 42.3, 45, 47, 51 y 195), Servimedia, elDiario.es, El Español e Infobae. Cálculo propio de las fechas legales.',
                 leyenda=[('PSOE', rojo), ('Ley Electoral', 'var(--fg)')])

_o = lambda G: [f'{R.nom(k)} {"uno" if v == 1 else n(v)}' for k, v in G.items() if k not in ('PSOE', 'PP')]
OTROS = ' '.join(x for x in (f'En julio de 2023 ganó {", ".join(_o(G23))}.' if _o(G23) else '',
                             f'El 29N ganó {", ".join(_o(G26))}.' if _o(G26) else '') if x) + (' ' if _o(G23) or _o(G26) else '')
g_barras = figura(f'De {N23_PSOE} a {N26_PSOE}: dónde sigue ganando el PSOE',
                  f'Los {N_GR} municipios de {n(UMBRAL)} habitantes o más donde la lista del PSOE fue la más votada en las municipales de mayo de 2023: cuántos ganó el PSOE y cuántos el PP en las generales de julio de 2023 y en las del 29N',
                  barras([('PSOE, julio de 2023', N23_PSOE, rojo, n(N23_PSOE)), ('PP, julio de 2023', G23.get('PP', 0), 'var(--pp)', n(G23.get('PP', 0))),
                          ('PSOE, 29N', N26_PSOE, rojo, n(N26_PSOE)), ('PP, 29N', N26_PP, 'var(--pp)', n(N26_PP))],
                         N_GR, 'Municipios ganados por PSOE y PP en las generales', W=640, ml=170),
                  'Fuente: Ministerio del Interior (municipales de 2023 lista a lista, por mesa; generales de 2023 sin voto exterior; 29N, escrutinio provisional sin voto exterior) e INE (padrón a 1-1-2023). ' + OTROS + 'Cálculo propio.',
                  tabla=(['Ganador en las generales', 'Julio de 2023', '29N'],
                         [[R.nom(k), n(G23.get(k, 0)), n(G26.get(k, 0))] for k in ('PSOE', 'PP', 'VOX', 'CC', 'NC')]))

# mapa: los N_GR, del color del ganador del 29N; el resto, gris
EXTRA = {}
for c, r in GR.iterrows():
    EXTRA[c] = (f'Municipales de mayo de 2023: el PSOE, lista más votada, con {n(int(r.M2023_vPSOE))} votos ({p(100 * r.M2023_PSOE)} %). '
                f'Generales: ganó {R.nom(r.g23)} en julio de 2023 y {R.nom(r.g26)} el 29N')
D = {'M29': {'ps': {'modo': 'lista', 'cods': list(GR.index), 'extra': EXTRA, 'marca': list(GR.index),
                    'etiqueta': 'Municipios de 20.000 habitantes o más donde el PSOE fue la lista más votada en las municipales de 2023'}}}
g_mapa = figura(f'Los {N_GR} municipios grandes donde el PSOE fue el más votado en las municipales: el 29N, {N26_PP} fueron del PP',
                f'Municipios de {n(UMBRAL)} habitantes o más donde la lista del PSOE fue la más votada en mayo de 2023, del color del partido que ganó en ellos el 29N. Pasa el dedo o el ratón para ver los votos y el porcentaje de cada candidatura el 29N, el cambio desde julio de 2023 y el resultado del PSOE en las municipales',
                mapa29n.caja('ps'),
                'Fuente: Ministerio del Interior, sin voto exterior, e INE (padrón a 1-1-2023). Muchos se ven pequeños: la tabla de abajo da los mayores. Cálculo propio.',
                leyenda=[('Ganó el PSOE el 29N', rojo), ('Ganó el PP', 'var(--pp)'), ('Vox', 'var(--vox)'), ('Coalición Canaria', 'var(--cc)')],
                tabla=(['Municipio', 'Habitantes', 'PSOE en mayo de 2023', 'Julio de 2023', '29N'],
                       [[nom(c), n(int(r.poblacion)), p(100 * r.M2023_PSOE) + ' %', R.nom(r.g23), R.nom(r.g26)] for c, r in GR.sort_values('poblacion', ascending=False).head(30).iterrows()]))

# ---------------------------------------------------------------- texto
cuerpo = f'''
<p data-tipo="dato">Las elecciones municipales y autonómicas del 23 de mayo tienen fecha desde hace años: la Ley Electoral las fija el cuarto domingo de mayo. El PSOE, que va a ellas sin secretario general, todavía no tiene la suya. Desde hoy quedan {DIAS_CONVOCA} días hasta que el Boletín Oficial del Estado publique la convocatoria, el {fl(CONVOCA)}, y {DIAS_LISTAS} hasta el {fl(LISTAS_FIN)}, el último día para presentar las listas.</p>
<p data-tipo="dato">Pedro Sánchez anunció el 30 de noviembre, en una reunión de la dirección del partido, que dejaba la secretaría general, horas después de perder las elecciones generales (<a href="{INFOBAE_DIM}">Infobae</a>). El Comité Federal aprobó el 5 de diciembre una gestora presidida por Francina Armengol, con Rebeca Torró de coordinadora (<a href="{ELDIARIO_CF}">elDiario.es</a>). Su primera reunión, el miércoles en Ferraz, terminó sin fecha para el congreso extraordinario que debe elegir al sucesor: según fuentes socialistas citadas por <a href="{SERVIMEDIA}">Servimedia</a>, no se fijará hasta que Armengol escuche a los secretarios generales de las federaciones en el Consejo de Política Federal.</p>
<blockquote class="cita"><p>«Vamos a trabajar para que estas elecciones las gane el PSOE».</p><footer>Francina Armengol, presidenta de la gestora del PSOE, el 9 de diciembre (<a href="{SERVIMEDIA}">Servimedia</a>)</footer></blockquote>
<p data-tipo="dato">Lo que sí aprobó la gestora fue abrir las primarias para elegir candidatos en los municipios de 20.000 habitantes o más (<a href="{DMADRID}">El Diario de Madrid</a>). En Castilla-La Mancha empezarán el 7 de enero, en los municipios grandes que aún no tienen candidato (<a href="{ELESPANOL_CLM}">El Español</a>).</p>
{g_reloj}

<h2>El calendario que no se mueve</h2>
<p data-tipo="contexto">La fecha del 23 de mayo no depende de ningún partido. El artículo 42.3 de la <a href="{LOREG}">Ley Orgánica del Régimen Electoral General</a> dice que las municipales y las autonómicas de las comunidades sin adelanto «se realizan el cuarto domingo de mayo del año que corresponda». Los decretos de convocatoria se firman 55 días antes, el {DSEM[EXPIDE.weekday()]} {fl(EXPIDE)}, y se publican al día siguiente. Desde ahí, la ley cuenta los plazos en días: las candidaturas se presentan «entre el decimoquinto y el vigésimo día posteriores a la convocatoria» (artículo 45), del {fl(LISTAS_INI)} al {fl(LISTAS_FIN)}; las juntas electorales las proclaman el {fl(PROCLAMA)}; la campaña va del {fl(CAMP_INI)} al {fl(CAMP_FIN)}, y los ayuntamientos se constituyen y eligen alcalde el {fl(CONSTITUYE)}. Son las mismas cuentas que en 2023, cuando el decreto se publicó el 4 de abril para votar el 28 de mayo.</p>
<p data-tipo="contexto">Para los partidos, la fecha que importa es la del cierre de las listas. Un congreso o unas primarias pueden celebrarse en cualquier momento, pero una lista presentada solo puede cambiarse por fallecimiento o renuncia de un candidato o para corregir errores (artículo 48). Un nuevo secretario general que llegara después del {fl(LISTAS_FIN)} iría a la campaña con los candidatos que eligió la gestora.</p>
{g_crono}

<h2>Tres relojes dentro del PSOE</h2>
<p data-tipo="contexto">La presidenta de Navarra, María Chivite, pidió el 1 de diciembre una gestora «muy limitada en el tiempo y con el único contenido de organizar unas primarias», y un congreso antes de mayo: «No podemos estar con este frente abierto durante seis meses». Sobre el plazo, dijo que «en 90 días es posible», lo que sitúa el congreso a principios de marzo, antes de la convocatoria (<a href="{CHIVITE}">Infobae</a>). En la misma línea, el secretario general del PSE-EE, Eneko Andueza, avisó de que «no podemos perder tiempo» (<a href="{OBJECTIVE}">The Objective</a>).</p>
<p data-tipo="contexto">En el Comité Federal, el líder de los socialistas canarios, Ángel Víctor Torres, pidió que el partido saliera «en unas semanas con una fecha acordada entre todos» (<a href="{ELDIARIO_CF}">elDiario.es</a>). Desde Castilla-La Mancha, Sergio Gutiérrez, número dos de Emiliano García-Page, rechazó «un apaño rápido sin un proceso de reflexión política». Según <a href="{OBJECTIVE}">The Objective</a>, la mayoría de las federaciones prefiere dejar la decisión para el verano, aunque el diario no dice cuáles son.</p>
<p data-tipo="patron">Las dos posturas chocan con el mismo calendario. Un congreso a principios de marzo dejaría unas cuatro semanas al nuevo líder antes de la convocatoria y unas siete antes de que se cierren las listas. Esperar al verano supone hacer toda la campaña con una gestora y elegir al secretario general después de que se constituyan los ayuntamientos, el {fl(CONSTITUYE)}.</p>

<h2>El precedente de 2016</h2>
<p data-tipo="dato">El PSOE ya tuvo una gestora. Sánchez dimitió el 1 de octubre de 2016, tras perder una votación en un Comité Federal (<a href="{TRESCAT_2016}">3Cat</a>), y la gestora presidida por Javier Fernández dirigió el partido hasta las primarias del 21 de mayo de 2017, que volvió a ganar Sánchez; el congreso se celebró del 16 al 18 de junio (<a href="{WIKI_2017}">Wikipedia</a>). Fueron {DIAS_2016} días hasta las primarias.</p>
<p data-tipo="patron">Si la gestora de Armengol durase lo mismo desde la dimisión del 30 de noviembre, las primarias caerían hacia el {fl(SI_2016)} de 2027: dos meses después de las municipales y autonómicas. No es un plan de nadie, solo la medida del precedente. En 2016 no había elecciones a la vista y la gestora tenía por delante una investidura; ahora tiene una campaña.</p>

<h2>Lo que se juega el PSOE en mayo</h2>
<div class="caja"><p data-tipo="dato"><b>Corrección del 17 de diciembre.</b> La primera versión de esta pieza decía que la lista del PSOE había sido la más votada en 2.740 municipios, 170 de ellos de 20.000 habitantes o más. Ese cálculo no tenía en cuenta las listas locales, las que solo se presentan en un municipio. Con todas las candidaturas, son {n(N_PSOE_M23)} municipios y {N_GR} de esos grandes, y hemos rehecho con ellos todas las cifras y los gráficos de este apartado.</p></div>
<p data-tipo="dato">En las municipales de mayo de 2023, la lista del PSOE (con el PSC en Cataluña) fue la más votada en {n(N_PSOE_M23)} municipios. De ellos, {N_GR} tienen {n(UMBRAL)} habitantes o más, el tamaño en el que la gestora acaba de abrir las primarias; suman {n(POB_GR)} habitantes. Que una lista sea la más votada no quiere decir que gobierne: los pactos deciden muchas alcaldías.</p>
<p data-tipo="dato">Las generales no son unas municipales, y el voto al alcalde suele ir por su lado. Pero la comparación da la medida del desgaste. En las generales de julio de 2023, dos meses después de esas municipales, el PSOE fue el partido más votado en {N23_PSOE} de esos {N_GR} municipios. El 29N lo fue en {N26_PSOE}, y el PP, en {N26_PP}. En {N_PSOE_A_PP} el ganador pasó del PSOE al PP entre unas generales y otras, como en {", ".join(MAYORES[:-1])} y {MAYORES[-1]}; en {N_PP_A_PSOE}, del PP al PSOE.</p>
{g_barras}
<p data-tipo="dato">Entre las capitales de provincia, el PSOE fue la lista más votada en {N_CAP} en las municipales de 2023, y el 29N solo ganó en {N_CAP_26} de ellas. En el conjunto de los {n(N_PSOE_M23)} municipios, fue primero en {n(N_TODOS_23)} en julio de 2023 y en {n(N_TODOS_26)} el 29N.</p>
{g_mapa}

<h2>Lo que no se sabe</h2>
<p data-tipo="contexto">No hay fecha para el congreso ni para unas primarias a la secretaría general, y no hay candidatos declarados. Tampoco se sabe si el nuevo líder, si llega antes de mayo, querrá cambiar candidatos ya elegidos, ni qué pasará con las primarias municipales que se celebren antes del congreso. Lo único fijo es el calendario de la ley: el {fl(CONVOCA)} se convocan las elecciones, el {fl(LISTAS_FIN)} se cierran las listas y el {fl(ELECCION)} se vota.</p>
<p data-tipo="contexto">Cómo le fue al PSOE el 29N, capital a capital, en {L("psoe-capitales-ranking-29n", "esta pieza")}; los 116 diputados de Sánchez, en {L("sanchez-116-diputados-psoe-29n", "esta otra")}. Las encuestas de las autonómicas de 2027 están en <a href="{BASE}encuestas/">la página de encuestas</a>.</p>
'''
preguntas = [
    ('¿Puede la sucesión del PSOE cambiar la fecha de las elecciones de mayo?',
     f'No. La Ley Electoral fija las municipales y las autonómicas sin adelanto el cuarto domingo de mayo: el {fl(ELECCION)} de 2027. La convocatoria se publica el {fl(CONVOCA)}.'),
    ('¿Hasta cuándo tiene el PSOE para presentar sus candidatos?',
     f'Las listas se presentan entre el {fl(LISTAS_INI)} y el {fl(LISTAS_FIN)}. Después solo se pueden cambiar por fallecimiento o renuncia de un candidato o para corregir errores.'),
    ('¿Quién dirige ahora el PSOE?',
     'Una gestora presidida por Francina Armengol, aprobada por el Comité Federal el 5 de diciembre, hasta que un congreso extraordinario elija a un nuevo secretario general. Ese congreso no tiene fecha.'),
    ('¿Cuánto duró la gestora de 2016?',
     f'Desde la dimisión de Pedro Sánchez, el 1 de octubre de 2016, hasta las primarias del 21 de mayo de 2017 pasaron {DIAS_2016} días.'),
]
enlaces = (f'{L("psoe-capitales-ranking-29n", "Dónde cae el PSOE")} · {L("sanchez-116-diputados-psoe-29n", "Los 116 diputados de Sánchez")} · '
           f'<a href="{BASE}encuestas/">Encuestas</a>')
foot = ('Calendario: Ley Orgánica 5/1985, del Régimen Electoral General, texto consolidado del BOE (arts. 42.3, 45, 47, 48, 51 y 195), '
        'con los días contados desde la publicación de la convocatoria. Municipios: Ministerio del Interior (municipales de mayo de 2023, lista a lista y con las listas locales, '
        'por mesa; generales de julio de 2023, sin voto exterior; 29N, escrutinio provisional sin voto exterior) e INE (padrón a 1-1-2023). '
        'Partido más votado en las generales: con las candidaturas de cada familia sumadas (PSC con el PSOE). '
        'Script: actualidad/src/resumenes/sucesion_psoe_23m.py.')
TITULO = f'El PSOE tiene {DIAS_CONVOCA} días para elegir líder antes de que se convoquen las elecciones de mayo'
DEK = (f'La gestora de Francina Armengol no ha puesto fecha al congreso que elegirá al sucesor de Pedro Sánchez. La ley sí tiene fechas: '
       f'las municipales y autonómicas del 23 de mayo se convocan el {fl(CONVOCA)} y las listas se cierran el {fl(LISTAS_FIN)}. '
       f'En 2016, la última gestora socialista tardó {DIAS_2016} días en llegar a las primarias.')

# cifras para la verificación
CIF = {k: v for k, v in dict(DIAS_CONVOCA=DIAS_CONVOCA, DIAS_LISTAS=DIAS_LISTAS, DIAS_ELECCION=DIAS_ELECCION, DIAS_2016=DIAS_2016,
                              N_PSOE_M23=N_PSOE_M23, N_GR=N_GR, POB_GR=POB_GR, N23_PSOE=N23_PSOE, N23_PP=G23.get('PP', 0), N26_PSOE=N26_PSOE,
                              N26_PP=N26_PP, N_PSOE_A_PP=N_PSOE_A_PP, N_PP_A_PSOE=N_PP_A_PSOE, N_CAP=N_CAP, N_CAP_26=N_CAP_26,
                              N_TODOS_23=N_TODOS_23, N_TODOS_26=N_TODOS_26, UMBRAL=UMBRAL, N_GR_TODOS=N_GR_TODOS).items()}
(SRC / 'resumenes' / 'datos' / 'sucesion_psoe_23m.json').write_text(json.dumps({'variables': CIF, 'mayores_psoe_a_pp': MAYORES}, ensure_ascii=False, indent=1), encoding='utf-8')

datos_js = '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + '</script>\n'
pieza(SLUG, 'La sucesión del PSOE', TITULO, DEK, FECHA_LARGA, mapa29n.ESTILO + ESTILO_T + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(TITULO); print(DEK); print(CIF); print(MAYORES)
