"""Dos piezas sobre las municipales de mayo de 2023, de cara al 23-M de 2027 (Nacho, 14-12-2026):
1. Las rarezas de las municipales y autonómicas, con Vox y las cifras de conjunto («Hablo de temas curiosos respecto a elecciones
   municipales y AA», «Y cosas sobre Vox», «Hazlas todas», «Y cosas más agregadas»).
2. Los sorteos y las peculiaridades del sistema («Habría que hacer una pieza con el sistema de voto por sorteo y todas las peculiaridades»).

Datos: datos/rarezas_23m.json (rarezas_23m_datos.py, del fichero oficial de Interior 04202305_MUNI). Ojo: en los empates a votos, el
reparto del fichero es el provisional que asigna el sistema informático, no el del sorteo (3Cat, Rasquera); quién ganó cada sorteo
sale de la prensa enlazada. Uso, desde la raíz: python3 actualidad/src/resumenes/rarezas_23m.py
"""
import json

import mapa23m
from comun import BASE, SRC, barras, esc, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p1 = lambda v: n(v, 1)
FECHA = '14 de diciembre de 2026'
DATOS = SRC / 'resumenes' / 'datos'
D = json.load(open(DATOS / 'rarezas_23m.json', encoding='utf-8'))
C, AG, VX, MU = D['casos'], D['agregados'], D['vox'], D['municipio']
ord_ = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')

INTERIOR = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/'
LOREG = 'https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672'
LBRL = 'https://www.boe.es/buscar/act.php?id=BOE-A-1985-5392'
VILLASECA = 'https://www.vozpopuli.com/espana/elecciones-municipales-2023/pueblo-vecinos-no-votar-28-m.html'
DIPSORIA = 'https://www.dipsoria.es/sites/dipsoria/files/public/uploads/ATM/actas_nueva_comision/acta_30-01-2024.pdf'
W_CAN = 'https://es.wikipedia.org/wiki/Elecciones_al_Parlamento_de_Canarias_de_2023'
W_BAL = 'https://es.wikipedia.org/wiki/Elecciones_al_Parlamento_de_las_Islas_Baleares_de_2023'
PUBLICO = 'https://www.publico.es/politica/empates-28m-alcaldias-decidiran-moneda-aire.html'
TRESCAT = 'https://www.3cat.cat/3catinfo/dues-monedes-han-decidit-les-alcaldies-de-sant-feliu-de-buixalleu-i-rasquera/noticia/3233123/'
TRESCAT_PREVIO = 'https://www.3cat.cat/3catinfo/latzar-o-la-junta-electoral-decidiran-lalcaldia-a-rasquera-i-a-sant-feliu-de-buixalleu/noticia/3232298/'
VP_GESTALGAR = 'https://valenciaplaza.com/raul-pardos-pspv-revalida-alcaldia-gestalgar-tras-ganar-sorteo-dados'
EP_SANMATEO = 'https://www.ultimahora.es/noticias/comunidades/2023/06/02/1949399/sorteo-adjudica-alcaldia-san-mateo-gallego-tras-empate-votos-psoe.html'
DL_VILLAORNATE = 'https://www.diariodeleon.es/leon/230602/1413787/concejal-postres-villaornate-castro.html'
VOZ_ZALABI = 'https://www.vozpopuli.com/espana/pueblo-alcalde-cara-cruz.html'
W_ALCOCER = 'https://es.wikipedia.org/wiki/Alcocer_de_Planes'
W_VILLALBA = 'https://es.wikipedia.org/wiki/Villalba_del_Rey'
NCU_CORERA = 'https://nuevecuatrouno.com/2023/06/16/corera-cambio-alcalde-benjamin-ramirez-yo-no-traiciono-amigos/'

COLF = {'PP': 'var(--pp)', 'PSOE': 'var(--psoe)', 'VOX': 'var(--vox)', 'BILDU': 'var(--bildu)', 'PNV': 'var(--pnv)', 'ERC': 'var(--erc)',
        'JUNTS': 'var(--junts)', 'BNG': 'var(--bng)', 'CC': 'var(--cc)', 'CS': '#eb6109', 'IZQ': 'var(--sumar)', 'OTRO': 'var(--otros)'}
NOMF = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'BILDU': 'EH Bildu', 'PNV': 'PNV', 'ERC': 'ERC', 'JUNTS': 'Junts', 'BNG': 'BNG',
        'CC': 'Coalición Canaria', 'CS': 'Ciudadanos', 'IZQ': 'Izquierda (IU, Podemos, Compromís, Comunes…)', 'OTRO': 'Listas locales y otras'}
FUENTE = ('Fuente: Ministerio del Interior, municipales del 28 de mayo de 2023 (fichero oficial por municipio, con los concejales y los '
          'candidatos). Cálculo propio.')
nm = lambda c: MU[c][0].split('/')[0] if c in MU else c
pv = lambda c: MU[c][1].split('/')[0]


def filas(c, caso=None):
    """Filas de la ventana del mapa: votos y porcentaje de cada lista. En listas abiertas, el porcentaje es sobre la suma de votos de las
    listas (cada elector puede votar a varios candidatos)."""
    f = (caso or next(v for k, v in C.items() if c in v)[c])['filas']
    tot = sum(x[2] for x in f) or 1
    return [[esc(s), COLF.get(fm, 'var(--otros)'), v, (pc if pc >= 0 else round(1000 * v / tot)), e] for s, fm, v, pc, e in f]


def js(datos):
    for o in datos['M23'].values():
        mapa23m.compacta(o)
    return '<script>const D=' + json.dumps(datos, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa23m.JS + '</script>\n'


def capa(categorias, etiqueta):
    """categorias: [(clave de casos, color, nota)] por orden de prioridad (la primera gana si un municipio está en dos)."""
    col, pop = {}, {}
    for k, color, nota in categorias:
        for c, v in C.get(k, {}).items():
            if c in col:
                continue
            col[c] = color
            pop[c] = [nota(c, v) if callable(nota) else nota, filas(c, v)]
    return {'colores': col, 'pop': pop, 'etiqueta': etiqueta}


CIF = {}

# ======================================================================================= pieza 1: rarezas
S1 = 'rarezas-municipales-autonomicas-2023-23m'
VS = C['nadie_voto']['42213']
assert VS['votantes'] == 0 and VS['censo'] == 21
LSV = D['lista_sin_votos']
N0 = LSV['n']
CERO = sorted(C['lista_sin_votos'].items(), key=lambda t: -t[1]['pob'])
cero_txt = lambda c, v: [s for s, f, vt, *_ in v['filas'] if vt == 0]
VOX0 = [nm(c) for c in VX['cero']]
VOX1 = [nm(c) for c in VX['uno']]
MAXL = AG['listas_max']
HORN = C['mas_listas']['05100']
SMUJ = sorted(C['sin_mujeres'].items(), key=lambda t: -t[1]['pob'])
SMUJ_CER = [(c, v) for c, v in SMUJ if not v['listas_abiertas']]
SOLOM = sorted(C['solo_mujeres'].items(), key=lambda t: -t[1]['pob'])
PB, PA = C['part_baja_ciudad'], C['part_alta']
PBC = sorted(PB.items(), key=lambda t: t[1]['part'])
PAL = sorted(PA.items(), key=lambda t: -t[1]['part'])
PAC = sorted(C['part_alta_ciudad'].items(), key=lambda t: -t[1]['part'])
CE = sorted(C['cere'].items(), key=lambda t: -t[1]['pct_cere'])
CE_MAX = max(((c, v) for c, v in C['cere'].items() if v['pob'] > 1000), key=lambda t: t[1]['pct_cere'])   # en los muy pequeños, censos de decenas
CE_GR = [(c, v) for c, v in CE if v['pob'] > 20000]
LUZ = C['blanco_gana']['31248']
NUL = sorted(C['nulos'].items(), key=lambda t: -t[1]['pct_nulos'])
BARR = sorted(D['barrera'], key=lambda b: -b['votos'])
MAD_B = next(b for b in BARR if b['ine'] == '28079' and b['votos'] > 80000)
N_BARR = len(D['barrera'])
N_BARR_VOX = sum(b['fam'] == 'VOX' for b in D['barrera'])
CS_G = sorted(C['gana_cs'].items(), key=lambda t: -t[1]['pob'])
VOX_G = sorted(C['gana_vox'].items(), key=lambda t: -t[1]['pob'])
XAV = C['gana_xav']
MV = D['mas_votada']
N_CERR = AG['municipios_cerradas']

assert N0 == 23 and AG['concejales'] == 66976 and VX['municipios'] == 1921 and N_BARR == 247

# mapa 1: el mapa de las rarezas
cat1 = [('nadie_voto', '#111111', 'Nadie fue a votar: 0 votantes de 21 electores'),
        ('lista_sin_votos', '#8a4fb3', lambda c, v: 'Una lista sin un solo voto: ' + ', '.join(esc(x) for x in cero_txt(c, v))),
        ('sorteo', '#d4a017', 'Dos listas empatadas a votos: el último concejal se sorteó'),
        ('blanco_gana', '#555555', 'Hubo más votos nulos y en blanco que a la única lista'),
        ('gana_vox', 'var(--vox)', 'Vox, la lista más votada'),
        ('gana_cs', '#eb6109', 'Ciudadanos, la lista más votada'),
        ('cere', '#2f6db5', lambda c, v: f'Uno de cada cuatro electores, o más, es europeo: el {p1(v["pct_cere"])} % del censo'),
        ('vox_un_voto', '#b8a3cc', 'Vox sacó un solo voto')]
M1 = capa(cat1, 'Las rarezas de las municipales de 2023, municipio a municipio')
g1 = figura('El mapa de las rarezas', 'Cada color es una rareza de las municipales de mayo de 2023. Pasa el dedo o el ratón para ver los votos, el porcentaje y los concejales de cada lista',
            mapa23m.caja('r'), FUENTE,
            leyenda=[('Nadie votó', '#111111'), ('Lista sin un voto', '#8a4fb3'), ('Concejal a sorteo', '#d4a017'), ('Más nulos y blancos que votos a la lista', '#555555'),
                     ('Vox, la más votada', 'var(--vox)'), ('Ciudadanos, la más votada', '#eb6109'), ('25 % o más de electores europeos', '#2f6db5'), ('Vox, un voto', '#b8a3cc')],
            tabla=(['Rareza', 'Municipios'], [['Nadie votó', '1'], ['Una lista sin un solo voto', n(len(C['lista_sin_votos']))], ['Concejal a sorteo', n(len(C['sorteo']))],
                                             ['Vox, lista más votada', n(len(C['gana_vox']))], ['Ciudadanos, lista más votada', n(len(C['gana_cs']))],
                                             ['25 % o más del censo, europeos', n(len(C['cere']))], ['Vox, un solo voto', n(len(C['vox_un_voto']))]]))
# mapa 2: ayuntamientos sin concejalas y solo con concejalas
M2 = capa([('sin_mujeres', '#3b3b3b', 'Ninguna mujer entre los concejales elegidos'), ('solo_mujeres', '#c2185b', 'Todos los concejales elegidos son mujeres')],
          'Ayuntamientos sin concejalas o solo con concejalas tras las municipales de 2023')
g2 = figura(f'{n(len(C["sin_mujeres"]))} ayuntamientos sin una concejala', 'En gris oscuro, ayuntamientos donde no salió elegida ninguna mujer en 2023; en rosa, donde todos los elegidos son mujeres. Pasa el dedo o el ratón para ver los votos y los concejales',
            mapa23m.caja('w'), FUENTE + ' Concejales elegidos según el fichero de candidatos, que indica el sexo.',
            leyenda=[('Sin concejalas', '#3b3b3b'), ('Solo concejalas', '#c2185b')],
            tabla=(['Municipio', 'Provincia', 'Habitantes', 'Concejales'], [[v['nombre'], v['prov'], n(v['pob']), str(v['concejales'])] for c, v in SMUJ[:30]]))
FAMS = ['PSOE', 'BILDU', 'ERC', 'PNV', 'CC', 'IZQ', 'JUNTS', 'BNG', 'OTRO', 'PP', 'CS', 'VOX']
FM = sorted([f for f in FAMS if f in AG['muj_fam']], key=lambda f: -AG['muj_fam'][f])
g3 = figura('Cuántas mujeres hay entre los concejales de cada partido', 'Porcentaje de mujeres entre los concejales elegidos en 2023, listas cerradas y abiertas',
            barras([(NOMF[f] if f != 'IZQ' else 'Izquierda (IU, Podemos…)', AG['muj_fam'][f], COLF[f], p1(AG['muj_fam'][f]) + ' %') for f in FM], 60, 'Mujeres por partido', W=640, ml=200,
                   linea=(AG['pct_concejalas'], f"Media: {p1(AG['pct_concejalas'])} %"), separar=True),
            FUENTE + ' La línea es la media de todos los concejales.',
            tabla=(['Partido', 'Concejales', '% de mujeres'], [[NOMF[f], n(AG['conc_fam'][f]), p1(AG['muj_fam'][f]) + ' %'] for f in FM]))
CF = sorted(AG['conc_fam'].items(), key=lambda t: -t[1])
g4 = figura('Los 66.976 concejales, por partido', 'Concejales elegidos en las municipales de mayo de 2023 en toda España',
            barras([(NOMF[f] if f != 'IZQ' else 'Izquierda (IU, Podemos…)', v, COLF[f], n(v)) for f, v in CF], CF[0][1], 'Concejales por partido', W=640, ml=200),
            FUENTE + ' Cada lista, en la familia de su partido; las coaliciones locales con siglas propias, en «listas locales y otras».',
            tabla=(['Partido', 'Concejales', 'Ayuntamientos donde fue la lista más votada'], [[NOMF[f], n(v), n(MV.get(f, 0))] for f, v in CF]))
VC = VX['cmp']
g5 = figura('Vox, en los mismos municipios', f'Votos de Vox en los {n(VC["n"])} municipios donde presentó lista cerrada en las municipales de 2023, sin la provincia de Santa Cruz de Tenerife',
            barras([('Municipales, mayo de 2023', VC['m23'], 'var(--vox)', n(VC['m23'])), ('Generales, julio de 2023', VC['g23'], 'var(--vox)', n(VC['g23'])),
                    ('Generales, 29 de noviembre de 2026', VC['g26'], 'var(--vox)', n(VC['g26']))], VC['g26'], 'Votos de Vox', W=640, ml=230),
            'Fuente: Ministerio del Interior (municipales de 2023, generales de 2023 y escrutinio del 29N sin el voto exterior). Cálculo propio. Sin Santa Cruz de Tenerife, donde Vox no tuvo lista al Congreso en 2023.')
VSL = VX['sin_lista']
VSL_G = sorted(C['vox_29n_sin_lista_votos'].items(), key=lambda t: -t[1]['vox_29n'])
DON = C['vox_29n_sin_lista_votos']['06044']
PCT_SL = 100 * VSL['votos_29n'] / VSL['votos_29n_total']
M3 = capa([('vox_absoluta', 'var(--vox)', 'Vox, mayoría absoluta de concejales'),
           ('gana_vox', '#7fbf3f', 'Vox, la lista más votada sin mayoría absoluta'),
           ('vox_29n_sin_lista', '#c9c27a', lambda c, v: f'Sin lista de Vox en 2023; el 29N, Vox fue primero aquí con {n(v["vox_29n"])} votos ({p1(v["pct_29n"])} %)'),
           ('solo_pp_vox', 'var(--pp)', 'Solo se presentaron el PP y Vox'),
           ('lista_sin_votos', '#8a4fb3', lambda c, v: 'Lista sin un solo voto: ' + ', '.join(esc(x) for x in cero_txt(c, v)))],
          'Los municipios más raros de Vox en las municipales de 2023')
g6 = figura('El mapa raro de Vox', 'Dónde Vox sacó la mayoría absoluta o fue la lista más votada en 2023, dónde no se presentó y ganó el 29N, y dónde no sacó ni un voto. Pasa el dedo o el ratón para ver los votos, el porcentaje y los concejales de cada lista de 2023',
            mapa23m.caja('v'), FUENTE + ' El 29N, escrutinio de Interior sin el voto exterior.',
            leyenda=[('Vox, mayoría absoluta', 'var(--vox)'), ('Vox, la más votada', '#7fbf3f'), ('Sin lista en 2023, Vox primero el 29N', '#c9c27a'), ('Solo PP y Vox', 'var(--pp)'), ('Una lista sin votos', '#8a4fb3')])

ABS_C = [nm(c) for c in VX['absoluta_cerradas']]
ROA, PUE = C['vox_top']['49178'], C['vox_absoluta']['23071']
SPV = [nm(c) for c in VX['solo_pp_vox']]
PAL_V = VX['mas_en_municipales'][0]
assert MU[PAL_V[0]][0] == 'Palma'

T1 = f'Un pueblo donde no votó nadie, {N0} listas sin un solo voto y {n(len(C["sin_mujeres"]))} ayuntamientos sin concejalas: las rarezas de las municipales'
K1 = (f'Lo que casi nadie cuenta de las elecciones municipales de 2023, con los datos oficiales: el pueblo que se quedó sin ayuntamiento, '
      f'las listas que no sacaron ni un voto, los concejales sorteados, las {n(N_BARR)} listas que dejó fuera la barrera del 5 % y la cara menos conocida de Vox.')
C1 = f'''
<p data-tipo="contexto">El 23 de mayo de 2027 se eligen otra vez todos los ayuntamientos de España y doce parlamentos autonómicos. Antes de que empiece el ruido, repasamos las rarezas de las últimas municipales, las del 28 de mayo de 2023, con el fichero oficial del Ministerio del Interior, que trae los votos de cada lista, los concejales y los nombres y el sexo de cada candidato. Las cifras de conjunto van al final.</p>
{g1}
<h2>El pueblo donde no votó nadie</h2>
<p data-tipo="dato">En Villaseca de Arciel (Soria) había {VS['censo']} electores y fueron a votar 0. El PP y el PSOE habían presentado candidatos, pero los vecinos se quedaron en casa: «No queremos votar a 'paracaidistas', no hay otro motivo», explicó uno de ellos a EFE, según <a href="{VILLASECA}">Vozpópuli</a>. Sin ningún voto, no salió elegido nadie. La Diputación de Soria nombró en enero de 2024 una comisión gestora para gobernar el municipio, como prevé la Ley Electoral (art. 182) cuando no hay concejales (<a href="{DIPSORIA}">acta de la Diputación</a>).</p>
<h2>{N0} listas sin un solo voto</h2>
<p data-tipo="dato">En {N0} municipios hubo una lista que no sacó ni un voto, ni siquiera el de sus propios candidatos, que pueden estar empadronados en otro sitio. El PP tuvo {LSV['por_siglas'].get('PP', 0)} listas a cero, casi todas en pueblos de Gipuzkoa y Bizkaia; Vox, {LSV['por_siglas'].get('VOX', 0)} ({ord_(VOX0)}), y el PSOE y el PSC, {LSV['por_siglas'].get('PSOE', 0)}. Vox sacó un solo voto en {len(VOX1)} municipios más: {ord_(VOX1)}. Y otras {n(LSV['n_menos_que_candidatos_con_votos'])} listas sacaron menos votos que candidatos llevaban.</p>
<h2>Seis listas para 270 vecinos</h2>
<p data-tipo="dato">Barcelona tuvo {MAXL['08019']} candidaturas y Madrid, {MAXL['28079']}. Pero la rareza está en El Hornillo (Ávila), con {n(HORN['pob'])} habitantes: se presentaron {len(HORN['filas'])} listas para siete concejales, y ganó Vox con {HORN['filas'][0][2]} votos, dos más que la segunda.</p>
<h2>Más votos nulos y en blanco que a la única lista</h2>
<p data-tipo="dato">En Luzaide/Valcarlos (Navarra) solo se presentó una candidatura, que sacó {LUZ['filas'][0][2]} votos y los siete concejales. Hubo {LUZ['blancos']} votos en blanco y {LUZ['nulos']} nulos: {LUZ['blancos'] + LUZ['nulos']} papeletas que no fueron a la lista. En Villafranca del Campo (Teruel), también con una sola lista, el {p1(NUL[0][1]['pct_nulos'])} % de los votos fue nulo.</p>
<h2>Las listas que dejó fuera el 5 %</h2>
<p data-tipo="dato">En las municipales, una lista necesita el 5 % de los votos válidos para entrar en el reparto (<a href="{LOREG}">Ley Electoral</a>, art. 180); en el Congreso basta el 3 % de la provincia. Con nuestro cálculo, {n(N_BARR)} listas habrían sacado al menos un concejal sin esa barrera; {N_BARR_VOX} eran de Vox. La más votada fue Podemos-IU en Madrid: {n(MAD_B['votos'])} votos, el {n(MAD_B['pct'], 2)} %, que habrían sido {MAD_B['conc']} concejales. Sin la barrera, el PP no habría tenido mayoría absoluta en Madrid: habría sacado 27 concejales de 57, no 29. En Zaragoza se quedaron fuera la CHA ({n(BARR[3]['pct'], 2)} %) y Podemos ({n(BARR[5]['pct'], 2)} %).</p>
<h2>Ganó Ciudadanos, ganó Vox</h2>
<p data-tipo="dato">De los {n(N_CERR)} municipios con listas cerradas, el PP fue la lista más votada en {n(MV['PP'])} y el PSOE, en {n(MV['PSOE'])}. Ciudadanos, en plena caída, todavía fue la más votada en {len(C['gana_cs'])}, el mayor {CS_G[0][1]['nombre']} ({CS_G[0][1]['prov']}). Vox lo fue solo en {MV['VOX']}, el mayor {VOX_G[0][1]['nombre']} ({VOX_G[0][1]['prov'].split('/')[0]}). En Ávila, la agrupación Por Ávila (XAV) fue la más votada en la capital y en otros {len(XAV) - 1} pueblos.</p>
<h2>Participación: de Arona a Fuente la Lancha</h2>
<p data-tipo="dato">Entre las ciudades de más de 20.000 habitantes con listas cerradas, la participación más baja fue la de {PBC[0][1]['nombre']} ({p1(PBC[0][1]['part'])} %), seguida de {PBC[1][1]['nombre']} ({p1(PBC[1][1]['part'])} %) y {PBC[2][1]['nombre']} ({p1(PBC[2][1]['part'])} %); la más alta, {PAC[0][1]['nombre']} ({p1(PAC[0][1]['part'])} %). En el otro extremo, en {PAL[0][1]['nombre']} (Córdoba) votaron {PAL[0][1]['votantes']} de sus {PAL[0][1]['censo']} electores, el {p1(PAL[0][1]['part'])} %. Los pueblos de listas abiertas no entran en esta cuenta: allí cada elector puede votar a varios candidatos y el fichero no da bien el número de votantes.</p>
<h2>Donde uno de cada cuatro electores es europeo</h2>
<p data-tipo="dato">En las municipales votan también los ciudadanos de la Unión Europea empadronados que se inscriben en el censo. En {len(C['cere'])} municipios son uno de cada cuatro electores o más; {D['cere']['n25_prov'].get('03', 0)} están en Alicante. Entre los de más de 1.000 habitantes, el récord es {CE_MAX[1]['nombre']} ({CE_MAX[1]['prov']}), con el {p1(CE_MAX[1]['pct_cere'])} %, y entre los de más de 20.000, {CE_GR[0][1]['nombre']}, con el {p1(CE_GR[0][1]['pct_cere'])} %.</p>
<h2>{n(len(C['sin_mujeres']))} ayuntamientos sin una mujer</h2>
<p data-tipo="dato">De los {n(AG['concejales'])} concejales elegidos en 2023, {n(AG['concejalas'])} son mujeres, el {p1(AG['pct_concejalas'])} %. Pero en {n(len(C['sin_mujeres']))} ayuntamientos no salió elegida ninguna. Casi todos son pueblos de listas abiertas, donde no rige la ley de paridad; con listas cerradas, {len(SMUJ_CER)}. El mayor es {SMUJ[0][1]['nombre']} ({SMUJ[0][1]['prov']}), con {n(SMUJ[0][1]['pob'])} habitantes. Al revés, en {len(C['solo_mujeres'])} todos los concejales son mujeres; el mayor, {SOLOM[0][1]['nombre']} ({SOLOM[0][1]['prov']}).</p>
{g2}
{g3}
<h2>La cara menos conocida de Vox</h2>
<p data-tipo="dato">Vox presentó lista en {n(VX['municipios'])} municipios, donde vive el {p1(VX['pob_cubierta'])} % de la población, y sacó {n(VX['concejales'])} concejales. Es el partido con menos mujeres entre sus concejales: el {p1(VX['mujeres'])} %, frente al {p1(VX['mujeres_pp'])} % del PP y el {p1(VX['mujeres_psoe'])} % del PSOE. Tuvo mayoría absoluta en {len(VX['absoluta_cerradas']) + len(VX['absoluta_abiertas'])} ayuntamientos, solo dos de listas cerradas: Roales (Zamora), con el {p1(ROA['filas'][0][3] / 10)} % de los votos y {ROA['filas'][0][4]} de 9 concejales, y Puente de Génave (Jaén), con {PUE['filas'][0][4]} de 11. En tres pueblos de Burgos, {ord_(SPV)}, solo se presentaron el PP y Vox; ganó el PP en los tres.</p>
<p data-tipo="dato">En los mismos municipios, Vox sacó muchos menos votos en las municipales que dos meses después en las generales: {n(VC['m23'])} frente a {n(VC['g23'])}, y {n(VC['g26'])} el 29N. Solo en {VC['mas_en_municipales']} sacó más votos en las municipales; el mayor, Palma ({n(PAL_V[1])} frente a {n(PAL_V[2])}). Y donde no se presentó en 2023, {n(VSL['municipios'])} municipios, sacó el 29N {n(VSL['votos_29n'])} votos, el {p1(PCT_SL)} % de los suyos. Fue el partido más votado el 29N en {VSL['gana_29n_total']} municipios; en {VSL['gana_29n']} de ellos no tenía lista municipal en 2023. El que más votos le dio sin tener lista es {DON['nombre']} ({n(DON['vox_29n'])}).</p>
{g5}
{g6}
<h2>Las rarezas de las autonómicas</h2>
<p data-tipo="dato">Las autonómicas de 2023 dejaron su propia rareza en Canarias, donde cada isla elige sus diputados y además hay nueve de lista regional. La Agrupación Socialista Gomera sacó 3 escaños con 6.765 votos, porque las barreras son del 15 % en la isla o del 4 % en el archipiélago; Vox, con 71.738 votos, sacó 4 (<a href="{W_CAN}">Wikipedia</a>). En Baleares, El Pi se quedó sin ningún diputado con 16.927 votos, el 3,79 %, por debajo de la barrera del 5 % (<a href="{W_BAL}">Wikipedia</a>).</p>
<h2>Las cifras de conjunto</h2>
<p data-tipo="dato">Las municipales de 2023 eligieron {n(AG['concejales'])} concejales en {n(AG['municipios'])} municipios: {n(AG['municipios_cerradas'])} con listas cerradas y {n(AG['municipios_abiertas'])} pequeños, de 250 habitantes o menos, con listas abiertas. Se presentaron {n(AG['candidaturas_cerradas'] + AG['candidaturas_abiertas'])} candidaturas (una por municipio y partido), con {n(AG['candidatos_titulares_cerradas'])} candidatos titulares en las listas cerradas. El censo era de {n(AG['censo'])} electores, {n(AG['cere'])} de ellos europeos. En los municipios de listas cerradas votó el {p1(AG['participacion_cerradas'])} %.</p>
<p data-tipo="dato">El PP sacó {n(AG['conc_fam']['PP'])} concejales y el PSOE, {n(AG['conc_fam']['PSOE'])}. Las listas locales y otras, {n(AG['conc_fam']['OTRO'])}. A Vox cada concejal le costó, de media, {n(AG['votos_por_concejal']['VOX'])} votos, y al PP, {n(AG['votos_por_concejal']['PP'])}: Vox tuvo más votos en las ciudades, donde un concejal necesita muchos más votos, y menos en los pueblos, donde sale con pocos.</p>
{g4}
<p data-tipo="contexto">Los empates y los sorteos tienen su propia pieza: {L('sorteos-empates-concejales-alcaldes-23m', 'monedas, dados y bolsas: cómo resuelve la ley un empate')}.</p>
'''
Q1 = [('¿Dónde no votó nadie en las municipales de 2023?', f'En Villaseca de Arciel (Soria): de {VS["censo"]} electores votaron 0, en protesta por los candidatos de fuera del pueblo. La Diputación de Soria nombró una comisión gestora.'),
      ('¿Cuántos concejales tiene Vox?', f'En las municipales de 2023 sacó {n(VX["concejales"])} concejales, el {p1(VX["mujeres"])} % mujeres, y mayoría absoluta en {len(VX["absoluta_cerradas"]) + len(VX["absoluta_abiertas"])} ayuntamientos.'),
      ('¿Cuántas concejalas hay en España?', f'{n(AG["concejalas"])} de {n(AG["concejales"])} concejales elegidos en 2023, el {p1(AG["pct_concejalas"])} %. En {n(len(C["sin_mujeres"]))} ayuntamientos no hay ninguna.')]
F1 = ('Ministerio del Interior, fichero oficial de las municipales del 28-5-2023 (04202305_MUNI: candidaturas, candidatos con su sexo, votos y concejales por municipio). '
      'Generales de 2023 y del 29N: Interior. Autonómicas de Canarias y Baleares: Wikipedia. Script: actualidad/src/resumenes/rarezas_23m.py (datos de rarezas_23m_datos.py).')
CIF[S1] = dict(N0=N0, N_BARR=N_BARR, N_BARR_VOX=N_BARR_VOX, sin_mujeres=len(C['sin_mujeres']), solo_mujeres=len(C['solo_mujeres']), cere25=len(C['cere']), **{f'vox_{k}': v for k, v in VX['cmp'].items()})

# ======================================================================================= pieza 2: sorteos
S2 = 'sorteos-empates-concejales-alcaldes-23m'
SO = {s['ine']: s for s in D['sorteo']}
assert len(SO) == 9
# quién ganó cada sorteo según la prensa (el reparto del fichero de Interior en los empates es el provisional del sistema informático)
PRENSA = {
    '03007': ('PSOE', f'Una moneda dio la alcaldía al PSOE (<a href="{W_ALCOCER}">Wikipedia</a>)'),
    '16246': (None, f'No hemos encontrado la crónica del sorteo; el alcalde desde 2023 es del PSOE (<a href="{W_VILLALBA}">Wikipedia</a>)'),
    '17159': ('ERC', f'Una moneda de dos euros dio el cuarto concejal y la alcaldía a ERC (<a href="{TRESCAT}">3Cat</a>)'),
    '18067': ('PP', f'Una moneda dio la alcaldía al PP (<a href="{VOZ_ZALABI}">Vozpópuli</a>)'),
    '18907': ('PSOE', f'Una moneda dio el concejal y la alcaldía al PSOE (<a href="{VOZ_ZALABI}">Vozpópuli</a>)'),
    '24902': ('Pueblos Unidos', f'Una moneda dio el concejal a la agrupación independiente (<a href="{DL_VILLAORNATE}">Diario de León</a>)'),
    '28155': (None, 'No hemos encontrado la crónica del sorteo'),
    '43121': ('Junts', f'Una moneda de 50 céntimos dio el tercer concejal a Junts (<a href="{TRESCAT}">3Cat</a>)'),
    '46133': ('PSOE', f'Dos dados dieron la alcaldía al PSOE: 11 a 9 (<a href="{VP_GESTALGAR}">Valencia Plaza</a>)'),
}
NOMLISTA = {'PSOE-A': 'PSOE', 'ERC-AM': 'ERC', 'CM': 'Junts', 'SI-SOLIDARITAT': 'Solidaritat', 'XPU': 'Pueblos Unidos'}
nl = lambda s: NOMLISTA.get(s, s)
FILAS_SO = [[nm(c), pv(c), n(s['votos']), f'{nl(s["gana"])} y {nl(s["pierde"])}', str(s['n']),
             (PRENSA[c][0] or 'Sin confirmar')] for c, s in sorted(SO.items(), key=lambda t: -t[1]['votos'])]
COC = D['cociente']
TAH = next(c for c in COC if c['ine'] == '04090')
UNV = D['unvoto']
UNV_G = sorted(UNV, key=lambda u: -MU[u['ine']][2])
EAB = D['empate_abiertas']
assert nm(UNV_G[0]['ine']) == 'Vallirana' and UNV_G[0]['barrera']
VAL_PP = next(f[2] for f in C['unvoto'][UNV_G[0]['ine']]['filas'] if f[0] == 'PP')
VAL_VAL = sum(f[2] for f in C['unvoto'][UNV_G[0]['ine']]['filas']) + C['unvoto'][UNV_G[0]['ine']]['blancos']
assert VAL_PP == 295 and VAL_VAL == 5914
EAL = D['empate_alcaldia']
SM = C['san_mateo']['50235']
assert [f[2] for f in SM['filas'][:2]] == [807, 806]

M4 = capa([('sorteo', '#d4a017', lambda c, v: f'Empate a {v["votos"]} votos entre dos listas: el último concejal fue a sorteo. {PRENSA[c][1]}'),
           ('san_mateo', '#d4a017', f'En el recuento de Interior, 807 a 806; el escrutinio de la Junta dejó un empate a 807 y un sorteo dio el concejal y la alcaldía al PP (<a href="{EP_SANMATEO}">Europa Press</a>)'),
           ('empate_alcaldia', '#e0712b', 'Las dos listas más votadas empataron a votos y a concejales: sin mayoría absoluta, la alcaldía se decide por sorteo'),
           ('cociente', '#5b8fd1', 'Dos listas empataron en el último cociente: el concejal fue a la que tenía más votos, sin sorteo'),
           ('empate_abiertas', '#9a7bc0', 'Listas abiertas: el último candidato elegido empató a votos con el primero que se quedó fuera'),
           ('unvoto', '#b9b9b9', lambda c, v: f'Un voto más habría dado otro concejal a {esc(v["siglas_un_voto"])}')],
          'Empates y sorteos en las municipales de 2023')
g7 = figura('Los empates de 2023', 'Municipios donde un empate decidió un concejal o la alcaldía, y donde un solo voto más habría cambiado el reparto. Pasa el dedo o el ratón para ver los votos, el porcentaje y los concejales de cada lista',
            mapa23m.caja('s'), FUENTE + ' Quién ganó cada sorteo, según la prensa enlazada en la ventana.',
            leyenda=[('Concejal a sorteo', '#d4a017'), ('Alcaldía empatada', '#e0712b'), ('Empate de cocientes', '#5b8fd1'), ('Empate en listas abiertas', '#9a7bc0'), ('Un voto más, un concejal más', '#b9b9b9')],
            tabla=(['Municipio', 'Provincia', 'Votos de cada una', 'Listas empatadas', 'Concejales', 'Ganó el sorteo'], FILAS_SO))
TIPOS = [('Concejal a sorteo (empate a votos)', len(SO) + 1, '#d4a017'), ('Alcaldía empatada a votos y concejales', len(EAL), '#e0712b'),
         ('Empate de cocientes, resuelto por votos', len(COC), '#5b8fd1'), ('Empate en el último puesto, listas abiertas', len(EAB), '#9a7bc0'),
         ('Un voto más habría dado otro concejal', len(UNV), '#b9b9b9')]
g8 = figura('Los empates de las municipales de 2023', 'Municipios con cada tipo de empate o de margen mínimo',
            barras([(t, v, c, n(v)) for t, v, c in TIPOS], max(v for _, v, _ in TIPOS), 'Empates por tipo', W=640, ml=290),
            FUENTE + ' El concejal a sorteo incluye San Mateo de Gállego, cuyo empate salió del escrutinio de la Junta Electoral.',
            tabla=(['Tipo', 'Municipios'], [[t, n(v)] for t, v, _ in TIPOS]))
T2 = 'Monedas, dados y bolsas: cómo resuelve la ley un empate en unas municipales, y los sorteos de 2023'
K2 = (f'En diez ayuntamientos, dos listas empataron a votos en 2023 y un sorteo decidió un concejal, y casi siempre la alcaldía. La ley manda sortear, '
      f'pero no dice cómo: hubo monedas, dados y fichas en una bolsa. Repasamos todas las reglas peculiares del sistema.')
C2 = f'''
<p data-tipo="contexto">Unas municipales se deciden a veces por un voto, y a veces ni eso. La <a href="{LOREG}">Ley Electoral</a> prevé tres tipos de empate y los resuelve de forma distinta: con los votos, con un sorteo o con la persona más votada. En las municipales del 28 de mayo de 2023 pasaron los tres. Esta pieza los repasa, con el resto de las peculiaridades del sistema que vuelven el 23 de mayo de 2027.</p>
{g8}
<h2>Primera regla: a igual cociente, gana quien tiene más votos</h2>
<p data-tipo="dato">Los concejales se reparten con la ley D'Hondt: los votos de cada lista se dividen entre 1, 2, 3… y los concejales van a los cocientes más altos. Si el último concejal se lo disputan dos cocientes iguales, la ley (art. 163.1.d) se lo da a la lista con más votos totales. No hay sorteo. Pasó en {len(COC)} municipios en 2023. En {nm('04090')} (Almería), el PSOE sacó {TAH['votos_gana']} votos y el PP, {TAH['votos_pierde']}: el tercer cociente del PSOE ({TAH['votos_gana']} entre 3) era igual al primero del PP, y el concejal fue al PSOE.</p>
<h2>Segunda regla: a igual número de votos, sorteo</h2>
<p data-tipo="dato">Solo cuando las dos listas tienen exactamente los mismos votos, el empate se resuelve «por sorteo», y los siguientes, de forma alternativa (art. 163.1.d). En el fichero oficial de Interior hay {len(SO)} municipios donde dos listas empataron a votos y se jugaron un concejal. En {sum(1 for s in SO.values() if s['absoluta'])} de ellos ese concejal daba la mayoría absoluta. A esos se suma San Mateo de Gállego (Zaragoza): el recuento dio 807 votos al PSOE y 806 al PP, pero el escrutinio de la Junta Electoral dejó un empate a 807, y una ficha sacada de una bolsa ante notario dio el concejal y la alcaldía al PP (<a href="{EP_SANMATEO}">Europa Press</a>).</p>
<p data-tipo="dato">La ley no dice cómo se sortea, y cada Junta Electoral eligió su método. En Sant Feliu de Buixalleu (Girona) y Rasquera (Tarragona), una moneda (<a href="{TRESCAT}">3Cat</a>); en Gestalgar (Valencia), dos dados: el candidato del PSOE sacó un 11 y el representante del PP, un 9 (<a href="{VP_GESTALGAR}">Valencia Plaza</a>). En el Valle del Zalabí y en Diezma (Granada), otra moneda, con resultados opuestos: ganó el PSOE en el primero y el PP en el segundo (<a href="{VOZ_ZALABI}">Vozpópuli</a>).</p>
<p data-tipo="contexto">Un aviso para quien use los datos: en estos empates, el reparto del fichero de Interior es el provisional que asigna el sistema informático, no el resultado del sorteo, como explicó <a href="{TRESCAT_PREVIO}">3Cat</a> en Rasquera. En Gestalgar, el fichero da cuatro concejales al PP; los dados dieron la alcaldía al PSOE. La tabla del mapa recoge quién ganó cada sorteo según la prensa, y dónde no lo hemos podido confirmar.</p>
{g7}
<h2>Tercera regla: la alcaldía empatada</h2>
<p data-tipo="dato">El alcalde lo eligen los concejales. Si ningún cabeza de lista consigue la mayoría absoluta, es alcalde el de la lista más votada, y si hay empate a votos, otra vez sorteo (art. 196). En {len(EAL)} municipios las dos listas más votadas empataron en votos y en concejales: Freila (Granada), con {EAL[0]['votos']} votos y tres concejales cada una, y Corera (La Rioja), con {EAL[1]['votos']}. En los dos había un séptimo concejal de un tercer partido que podía decidir con su voto; en Corera, fue el del PP (<a href="{NCU_CORERA}">NueveCuatroUno</a>).</p>
<h2>Listas abiertas: se vota a personas</h2>
<p data-tipo="dato">En los municipios de 250 habitantes o menos no se votan listas, sino personas (art. 184). Cada partido presenta hasta tres candidatos en los de hasta 100 habitantes y hasta cinco en los de 101 a 250, y cada elector puede marcar hasta dos o hasta cuatro nombres, de cualquier partido. Salen elegidos los más votados, y los empates, también a sorteo. En 2023 hubo {len(EAB)} municipios donde el último elegido empató a votos con el primero que se quedó fuera. <a href="{PUBLICO}">Público</a> contó tres antes del escrutinio: Sarroca de Bellera (Lleida), Padrones de Bureba (Burgos) y Campelles (Girona).</p>
<h2>Concejo abierto: sin concejales</h2>
<p data-tipo="contexto">En los municipios que funcionan en concejo abierto, los vecinos no eligen concejales: votan directamente al alcalde, por el sistema mayoritario (art. 179.2), y el gobierno es la asamblea de vecinos. Según la <a href="{LBRL}">Ley de Bases de Régimen Local</a> (art. 29), funcionan así los municipios que lo tienen por tradición y los que lo piden la mayoría de los vecinos, con el voto de dos tercios del ayuntamiento y la aprobación de la comunidad autónoma. Hasta la reforma de 2011, la ley lo imponía a los municipios de menos de 100 habitantes; pueden mantenerlo si lo acuerdan por unanimidad sus tres concejales y la mayoría de los vecinos.</p>
<h2>Sin candidatos o sin votantes</h2>
<p data-tipo="dato">Si en un municipio no se presenta ninguna candidatura, se celebran elecciones parciales en seis meses (art. 181). Si tampoco hay entonces, o si no queda elegido nadie, la Diputación nombra una comisión gestora (art. 182). Es lo que pasó en Villaseca de Arciel (Soria), donde no votó ninguno de sus 21 electores en 2023 (<a href="{DIPSORIA}">acta de la Diputación de Soria</a>).</p>
<h2>Un voto, un concejal</h2>
<p data-tipo="dato">La barrera para entrar en el reparto es el 5 % de los votos válidos, contados los blancos (art. 180), frente al 3 % de la provincia en el Congreso. El número de concejales no lo elige el ayuntamiento: sale de la población oficial (art. 179), de 3 a 25 hasta los 100.000 habitantes; a partir de ahí, uno más por cada 100.000 o fracción, y otro si el total sale par. Y los márgenes son mínimos: según nuestro cálculo, en {len(UNV)} municipios un solo voto más a una lista le habría dado un concejal más. El mayor es {nm(UNV_G[0]['ine'])} ({pv(UNV_G[0]['ine'])}): el PP sacó {n(VAL_PP)} votos de {n(VAL_VAL)} válidos, cuando el 5 % eran {n(VAL_VAL * 0.05, 1)}; con uno más habría pasado la barrera y habría tenido concejal. Le siguen {nm(UNV_G[1]['ine'])} ({pv(UNV_G[1]['ine'])}) y {nm(UNV_G[2]['ine'])} ({pv(UNV_G[2]['ine'])}).</p>
<p data-tipo="contexto">Las rarezas que no son empates están en {L(S1, 'la otra pieza de esta serie')}.</p>
'''
Q2 = [('¿Qué pasa si dos partidos empatan en unas elecciones municipales?', 'Si empatan en el cociente del último concejal, se lo lleva la lista con más votos. Si tienen exactamente los mismos votos, se sortea (Ley Electoral, art. 163.1.d). Si empatan por la alcaldía sin mayoría absoluta, también se sortea (art. 196).'),
      ('¿Cómo se hace el sorteo de un empate electoral?', 'La ley no fija el método: lo decide la Junta Electoral. En 2023 hubo monedas (Sant Feliu de Buixalleu, Rasquera, Diezma), dados (Gestalgar) y fichas en una bolsa (San Mateo de Gállego).'),
      ('¿Cuántos sorteos hubo en las municipales de 2023?', f'En el fichero oficial hay {len(SO)} municipios donde dos listas empataron a votos y se jugaron un concejal; a ellos se suma San Mateo de Gállego, donde el empate salió del escrutinio de la Junta. Además, hubo {len(EAB)} empates en el último puesto de pueblos con listas abiertas.')]
F2 = ('Ley Orgánica 5/1985 del Régimen Electoral General, arts. 163, 179, 180, 181, 182, 184 y 196; Ley 7/1985 de Bases de Régimen Local, art. 29. '
      "Ministerio del Interior, fichero oficial de las municipales del 28-5-2023 (04202305_MUNI). Empates de cociente y «un voto más»: ley D'Hondt con la regla del art. 163.1.d, cálculo propio. "
      'Quién ganó cada sorteo: prensa enlazada. Script: actualidad/src/resumenes/rarezas_23m.py.')
CIF[S2] = dict(sorteos=len(SO), cociente=len(COC), unvoto=len(UNV), abiertas=len(EAB), alcaldia=len(EAL))

# ======================================================================================= escribir
ENL = (f'{L("mayorias-absolutas-ayuntamientos-23m", "Mayorías absolutas")} · {L("listas-abiertas-pueblos-23m", "Listas abiertas")} · '
       f'{L("municipios-una-sola-lista-23m", "Municipios sin elección")}')
PIEZAS = [
    (S1, 'Rarezas del 23-M', T1, K1, C1, Q1, F1, js({'M23': {'r': M1, 'w': M2, 'v': M3}})),
    (S2, 'Sorteos y empates', T2, K2, C2, Q2, F2, js({'M23': {'s': M4}})),
]
for slug, corto, t, k, c, q, f, sc in PIEZAS:
    pieza(slug, corto, t, k, FECHA, mapa23m.ESTILO + c, q, ENL, f, scripts=sc)
for s, _, t, k, *_ in PIEZAS:
    print(f'\n{s}\n  {t}\n  {k}')
print(json.dumps(CIF, ensure_ascii=False, default=float))
