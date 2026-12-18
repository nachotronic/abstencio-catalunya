"""Piezas de las provincias ante el 23-M: las municipales de 2023 municipio a municipio y la diputación que salió de ellas.

Nacho, 16-12-2026: «Hacemos locales por provincias? Como un resumen» y «Eso y añade listas alcaldes» (la lista de alcaldes
espera al registro del Ministerio de Política Territorial, concejales.redsara.es, en mantenimiento).

Fuente única de las cifras: el fichero oficial de Interior de las municipales del 28-5-2023, 04202305_MUNI.zip
(/mnt/project-files/municipales-2027/fuentes/), que trae también los partidos judiciales y las diputaciones (tipo 10):
- 05 y 06 (tipo 04): municipios de más de 250 habitantes, con sus totales y los votos y concejales de cada candidatura.
- 11 (tipo 04): municipios de hasta 250 habitantes, que votan con listas abiertas: solo totales.
- 05, 06 y 08 (tipo 10): partidos judiciales y diputaciones, con los diputados de cada candidatura (art. 204-206 LOREG).
- 03: candidaturas, con su cabecera de acumulación provincial (la que agrupa las listas de un mismo partido en la provincia).

Salida: actualidad/src/<slug>.html, actualidad/datos-provincias-23m/<prov>.json (el mapa) y
actualidad/src/resumenes/datos/provincias_23m/<slug>.json (titular, entradilla, fuentes y las variables que verifican las cifras).
Uso, desde la raíz: python3 actualidad/src/resumenes/provincias_23m.py 46 41 15
"""
import collections
import html
import json
import pathlib
import re
import sys
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from comun import RAIZ  # noqa: E402
from ciudades_23m_datos import familia  # noqa: E402
from ciudades_23m import COLF, cuadrados_esc  # noqa: E402
from provincias_23m_gob import GOB, NOMBRES, COLORES, PSOE_REG, PROV, SIN_ART_GOB, PALETA  # noqa: E402
sys.path.insert(0, str(RAIZ / 'src'))
from verificar_piezas import numeros  # noqa: E402

ZIP = '/mnt/project-files/municipales-2027/fuentes/04202305_MUNI.zip'
SRC = RAIZ / 'actualidad/src'
WEB = RAIZ / 'actualidad/datos-provincias-23m'
DAT = SRC / 'resumenes/datos/provincias_23m'
FECHA = '2026-12-16'
FECHA_TXT = '16 de diciembre de 2026'
ACTUALIZADO = '2026-12-18 01:23'   # hora de Madrid de la corrección de las listas abiertas
CORR_FECHA = '18-12-2026'
INTERIOR = ('https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/',
            'Ministerio del Interior, área de descargas: municipales de mayo de 2023 (fichero 04202305_MUNI)')
PARTIDOS = ('PP', 'PSOE', 'VOX', 'CS', 'BNG', 'ERC', 'JUNTS', 'PNV', 'BILDU', 'CC', 'UPN', 'CUP')
esc_ = lambda s: html.escape(str(s), quote=False)


def n(v, d=0):
    s = f'{v:,.{d}f}'
    return s.replace(',', '#').replace('.', ',').replace('#', '.') if v >= 10000 or d else s.replace(',', '')


def leer():
    z = zipfile.ZipFile(ZIP)
    lee = lambda f: z.read([x for x in z.namelist() if x.upper().endswith(f)][0]).decode('latin1').splitlines()
    cand = {l[8:14]: dict(siglas=l[14:64].strip(), nombre=l[64:214].strip(), cab=l[214:220]) for l in lee('03042305.DAT')}
    mun = {}
    for l in lee('05042305.DAT'):
        if l[16:18] == '99':
            mun[l[11:16]] = dict(cod=l[11:16], nombre=l[18:118].strip(), pj=l[119:122], pob=int(l[128:136]), censo=int(l[149:157]),
                                 blancos=int(l[189:197]), nulos=int(l[197:205]), acand=int(l[205:213]), n_esc=int(l[213:216]),
                                 abierta=False, listas=[])
    for l in lee('11042305.DAT'):
        # concejales de un municipio de listas abiertas (art. 179 LOREG): 3 hasta 100 habitantes (tipo 09) y 5 de 101 a 250 (tipo 08)
        mun[l[11:16]] = dict(cod=l[11:16], nombre=l[16:116].strip(), pj=l[116:119], abierta=True, listas=[], n_esc=5 if l[:2] == '08' else 3)
    elegidos = collections.Counter()
    for l in lee('12042305.DAT'):   # candidatos de los municipios de listas abiertas; l[122] = 'S' si salió elegido
        if l[122] == 'S':
            elegidos[(l[9:14], l[14:20])] += 1
    for (cod, cc), e in elegidos.items():
        c = cand[cc]
        mun[cod]['listas'].append(dict(siglas=c['siglas'], nombre=c['nombre'], cab=c['cab'], votos=0, esc=e, fam=familia(c['siglas'], c['nombre'])))
    for l in lee('06042305.DAT'):
        if l[14:16] == '99':
            c = cand[l[16:22]]
            mun[l[9:14]]['listas'].append(dict(siglas=c['siglas'], nombre=c['nombre'], cab=c['cab'], votos=int(l[22:30]),
                                               esc=int(l[30:33]), fam=familia(c['siglas'], c['nombre'])))
    pjn = {(l[11:13], l[13:16]): l[18:118].strip() for l in lee('05102305.DAT')}
    dpj = collections.defaultdict(list)
    for l in lee('06102305.DAT'):
        c = cand[l[16:22]]
        dpj[(l[9:11], l[11:14])].append(dict(siglas=c['siglas'], nombre=c['nombre'], cab=c['cab'], fam=familia(c['siglas'], c['nombre']),
                                             votos=int(l[22:30]), dip=int(l[30:33])))
    dip = collections.defaultdict(list)
    for l in lee('08102305.DAT'):
        c = cand[l[14:20]]
        dip[l[11:13]].append(dict(siglas=c['siglas'], nombre=c['nombre'], cab=c['cab'], fam=familia(c['siglas'], c['nombre']),
                                  votos=int(l[20:28]), dip=int(l[28:33])))
    return cand, mun, pjn, dpj, dip


# ---------------------------------------------------------------- lo propio de cada provincia
# Etiquetas: la clave es la familia para los partidos de ámbito estatal o autonómico y las siglas de la cabecera provincial para el
# resto; las listas locales van juntas («Listas locales»), salvo en la diputación, donde cada una lleva su nombre.
TX = {
    '46': dict(
        nombre='Valencia', de='de Valencia', slug='provincia-valencia-municipales-23m', cap='46250',
        nombres={'PSOE': 'PSPV-PSOE', 'ACORD PER GUANYAR': 'Compromís', 'EUPV: ENDAVANT': 'EUPV', 'CONTIGO': 'Contigo',
                 'UNIDAS-PODEMOS-IZQUIERDA UNIDA': 'Podem-EUPV', 'ENS UNEIX': 'Ens Uneix'},
        colores={'ACORD PER GUANYAR': '#e5761f', 'EUPV: ENDAVANT': '#b3001b', 'UNIDAS-PODEMOS-IZQUIERDA UNIDA': '#6a3d9a', 'CONTIGO': '#6d6d9e',
                 'ENS UNEIX': '#0d7f8a'},
        gobierno=lambda f: (
            f'Con esos votos, el PP sacó 13 de los 31 diputados de la Diputación de Valencia; el PSPV-PSOE, 12; Compromís, 3; Vox, 2, y Ens Uneix, 1. '
            f'La izquierda y la derecha empataron a 15, y Ens Uneix, el partido de Ontinyent, decidió. Su diputada, Natàlia Enguix, se votó a sí misma, '
            f'y Vicent Mompó (PP) fue elegido presidente con los votos del PP y de Vox por ser la lista con más diputados ({f["vp"]}). '
            f'Después, Ens Uneix entró en el gobierno de la Diputación con el PP, con Enguix de vicepresidenta ({f["uh"]}; {f["deb"]}).'),
        fuentes=dict(vp=('https://valenciaplaza.com/izquierda-consuma-fracaso-diputacion-valencia-sera-gobernada-pp', 'Valencia Plaza'),
                     uh=('https://www.ultimahora.es/noticias/comunidades/2024/03/04/2118179/ens-uneix-esta-contento-gobierno-diputacion-dice-pspv-les-contactado-para-negociar.html', 'Europa Press en Última Hora'),
                     deb=('https://www.eldebate.com/espana/comunidad-valenciana/20260616/abstencion-vox-permite-psoe-compromis-reprobar-vicepresidenta-diputacion-valencia_429434.html', 'El Debate')),
        externas=[('La izquierda y la derecha empataron a 15', 'vp')],
        cifras=[('el PP sacó 13', '13', 'dip_PP'), ('13 de los 31 diputados', '31', 'diputados'), ('el PSPV-PSOE, 12', '12', 'dip_P_S_V_P_S_O_E'),
                ('Compromís, 3', '3', 'dip_ACORD_PER_GUANYAR'), ('Vox, 2', '2', 'dip_VOX'), ('Ens Uneix, 1', '1', 'dip_ENS_UNEIX')],
        faq_gob='Vicent Mompó (PP), elegido en julio de 2023 con los votos del PP y de Vox. Gobierna con Ens Uneix, que tiene la vicepresidencia.',
    ),
    '41': dict(
        nombre='Sevilla', de='de Sevilla', slug='provincia-sevilla-municipales-23m', cap='41091',
        nombres={'PSOE': 'PSOE', 'CON ANDALUCÍA': 'Con Andalucía', 'ADELANTE ANDALUCÍA': 'Adelante Andalucía', 'UA': 'Unión Andalucista'},
        colores={'CON ANDALUCÍA': '#a2275f', 'ADELANTE ANDALUCÍA': '#00843d', 'UA': '#3f8f4f'},
        gobierno=lambda f: (
            f'Con esos votos, el PSOE sacó 15 de los 31 diputados de la Diputación de Sevilla; el PP, 11; Con Andalucía, 4, y Vox, 1. '
            f'Por primera vez, el PSOE no tuvo mayoría absoluta en la Diputación ({f["ed"]}). Javier Fernández, alcalde de La Rinconada, '
            f'siguió de presidente: fue el único candidato y salió elegido en la segunda votación con los 15 votos del PSOE; los otros 16 diputados '
            f'votaron en blanco ({f["cs"]}; {f["dip"]}).'),
        fuentes=dict(ed=('https://www.eldiario.es/sevilla/javier-fernandez-asume-reto-presidir-primer-gobierno-minoria-psoe-diputacion-sevilla_1_10358988.html', 'elDiario.es'),
                     cs=('https://www.canalsur.es/noticias/andalucia/sevilla/javier-fernandez-elegido-presidente-de-la-diputacion-de-sevilla/1949672.html', 'Canal Sur'),
                     dip=('https://www.dipusevilla.es/comunicacion/noticias/La-Diputacion-de-Sevilla-arranca-hoy-el-Mandato-2023-2027-presidida-por-Javier-Fernandez-y-con-31-diputados-y-diputadas-de-los-que-21-son-nuevos/', 'Diputación de Sevilla')),
        externas=[('los otros 16 diputados', 'cs'), ('con los 15 votos del PSOE', 'cs')],
        cifras=[('el PSOE sacó 15', '15', 'dip_PSOE'), ('15 de los 31 diputados', '31', 'diputados'), ('el PP, 11', '11', 'dip_PP'),
                ('Con Andalucía, 4', '4', 'dip_CON_ANDALUCÍA'), ('y Vox, 1', '1', 'dip_VOX')],
        faq_gob='Javier Fernández (PSOE), alcalde de La Rinconada. En julio de 2023 salió elegido con los 15 votos del PSOE, en minoría.',
    ),
    '15': dict(
        nombre='A Coruña', de='de A Coruña', slug='provincia-a-coruna-municipales-23m', cap='15030',
        nombres={'PSOE': 'PSdeG-PSOE', 'B.N.G.': 'BNG', 'AV': 'Alternativa dos Veciños', 'MAREA': 'Marea', 'PODEMOS-IU': 'Podemos-IU', 'REC': 'REC'},
        colores={'AV': '#2e6d4f'},
        gobierno=lambda f: (
            f'Con esos votos, el PP sacó 14 de los 31 diputados de la Diputación de A Coruña; el PSdeG-PSOE, 10; el BNG, 6, y Alternativa dos Veciños, 1. '
            f'El PSdeG y el BNG suman 16, la mayoría absoluta, y gobiernan juntos: Valentín González Formoso (PSdeG) siguió de presidente, como desde 2015, '
            f'y Xosé Regueira (BNG) es el vicepresidente ({f["acta"]}).'),
        fuentes=dict(acta=('https://www.dacoruna.gal/files/3316/9529/4497/AC2707.pdf', 'acta del pleno de la Diputación del 27 de julio de 2023')),
        externas=[('como desde 2015', 'acta')],
        cifras=[('el PP sacó 14', '14', 'dip_PP'), ('14 de los 31 diputados', '31', 'diputados'), ('el PSdeG-PSOE, 10', '10', 'dip_PSDEG_PSOE'),
                ('el BNG, 6', '6', 'dip_B_N_G'), ('Veciños, 1', '1', 'dip_AV'), ('suman 16', '16', 'dip_PSDEG_PSOE+dip_B_N_G')],
        faq_gob='Valentín González Formoso (PSdeG), presidente desde 2015, con el BNG en el gobierno (Xosé Regueira es el vicepresidente).',
    ),
}


SIN_ART = ('Vox', 'Podemos-IU', 'Unión Andalucista', 'Compromís', 'Con Andalucía', 'Contigo', 'Listas locales', 'Alternativa dos Veciños',
           'Junts', 'ERC', 'Comuns', 'Teruel Existe', 'Por Ávila', 'La Línea 100x100', 'Sentir Aranda', 'Zamora Sí', 'Toma la Palabra',
           'Vamos Palencia', 'Democracia Ourensana', 'Tot per Terrassa', 'Ara Pacte Local', 'Para la Gente', 'Ciudadanos', 'IU', 'CHA', 'UPL',
           'Independents de la Selva', "Tots per l'Empordà", 'Adelante Andalucía', 'CUP', 'Podemos', 'Más Madrid')


def tx_auto(p):
    """La ficha de una provincia sin texto a mano: nombres, colores y quién gobierna (provincias_23m_gob.py)."""
    nombre, sl = PROV[p]
    G = GOB[p]
    return dict(nombre=nombre, de=f'de {nombre}', slug=f'provincia-{sl}-municipales-23m', auto=True,
                nombres={**NOMBRES, 'PSOE': PSOE_REG.get(p, 'PSOE')}, colores=dict(COLORES), gob=G['gob'], fuentes=G['fuentes'],
                faq_gob=G['faq'], externas=[], cifras=[])


def externas_auto(plantilla):
    """[(frase, clave de la fuente)] de cada cifra del párrafo de gobierno: la fuente es el primer enlace que viene después."""
    out = []
    for ini, fin, txt, *_ in numeros(plantilla):
        a = max(plantilla.rfind('. ', 0, ini) + 2, plantilla.rfind('}', 0, ini) + 1, ini - 28)
        while a < ini and a > 0 and plantilla[a - 1] not in ' (':
            a += 1
        b = fin
        while b < len(plantilla) and b < fin + 12 and plantilla[b] not in ',;.:({':
            b += 1
        m = re.search(r'\{f\[(\w+)\]\}', plantilla[fin:])
        k = m.group(1) if m else re.findall(r'\{f\[(\w+)\]\}', plantilla)[-1]
        out.append((plantilla[a:b].strip(), k))
    return out


def fix(s):
    """Quita el artículo a los nombres que no lo llevan («el Compromís» → «Compromís»)."""
    for k in tuple(SIN_ART) + SIN_ART_GOB:
        s = s.replace(f'del {k}', f'de {k}').replace(f'el {k}', k).replace(f'El {k}', k)
    return s


def provincia(p, cand, mun, pjn, dpj, dip, ciudades):
    T = TX[p] if p in TX else tx_auto(p)
    ms = [m for c, m in sorted(mun.items()) if c[:2] == p]
    V = {}   # las variables que verifican las cifras del texto

    sig_cab = lambda x: cand.get(x['cab'], x)['siglas']
    ncab = collections.Counter(sig_cab(x) for m in ms for x in m['listas'])   # municipios con listas de esa cabecera provincial
    # Interior acumula en la cabecera de un partido las listas que se presentan con su marca aunque lleven nombre local
    # («Con Andalucía, con Bollullos»): cuentan con ese partido si la cabecera agrupa listas de 3 o más municipios.

    ncod = collections.Counter(x['cab'] for m in ms for x in m['listas'])

    def clave(x):
        if x['fam'] == 'JUNTS' and p not in ('08', '17', '25', '43'):
            return 'LOCAL'   # fuera de Cataluña, «Junts per…» son listas de pueblo
        if T.get('auto'):   # la cabecera de acumulación manda: si agrupa listas de 3 o más municipios, es un partido
            if ncod[x['cab']] >= 3 and x['cab'] in cand:
                c = cand[x['cab']]
                f = familia(c['siglas'], c['nombre'])
                if f == 'JUNTS' and p not in ('08', '17', '25', '43'):
                    return c['siglas']
                return f if f in PARTIDOS else c['siglas']
            return x['fam'] if x['fam'] in PARTIDOS else 'LOCAL'
        if x['fam'] in PARTIDOS:
            return x['fam']
        if ncab[sig_cab(x)] <= 1 or (x['fam'] == 'LOCAL' and ncab[sig_cab(x)] < 3):
            return 'LOCAL'   # unas siglas que solo se presentan en un municipio son una lista local
        return sig_cab(x)   # mismas siglas en varios municipios = mismo partido (p. ej. «Con Andalucía, con X»)

    def nom(k):
        return {'LOCAL': 'Listas locales', 'EMPATE': 'Empate', 'ABIERTA': 'Listas abiertas', 'SINLISTA': 'Sin elección'}.get(k) or T['nombres'].get(k) or \
            {'PP': 'PP', 'VOX': 'Vox', 'CS': 'Ciudadanos', 'BNG': 'BNG'}.get(k, k)

    def col(k):
        return T['colores'].get(k) or {'ABIERTA': '#cfcac3', 'SINLISTA': '#ece8e1', 'EMPATE': COLF['EMPATE']}.get(k) or COLF.get(k) or COLF['LOCAL']

    gan, may, esc, vot, gan_ab = (collections.Counter() for _ in range(5))
    validos = votantes = censo = 0
    abiertas, ajust, mapa_v, mapa_t = [], [], {}, {}
    for m in ms:
        if m['abierta']:
            # listas abiertas: se vota a personas; gana la candidatura con más concejales elegidos (fichero 12), empates en gris
            abiertas.append(m)
            L = sorted(m['listas'], key=lambda x: -x['esc'])
            for x in L:
                esc[clave(x)] += x['esc']
            if not L:
                mapa_v[m['cod']] = 'SINLISTA'
                mapa_t[m['cod']] = 'Listas abiertas (hasta 250 habitantes). No salió elegido ningún candidato.'
                continue
            g = 'EMPATE' if len(L) > 1 and L[0]['esc'] == L[1]['esc'] else clave(L[0])
            gan[g] += 1
            gan_ab[g] += 1
            if L[0]['esc'] * 2 > m['n_esc']:
                may[clave(L[0])] += 1
            mapa_v[m['cod']] = g
            mapa_t[m['cod']] = ('Listas abiertas (hasta 250 habitantes): se vota a personas. Concejales elegidos\n'
                                + ('Empate a concejales\n' if g == 'EMPATE' else '')
                                + '\n'.join(f'{nom(clave(x)) if clave(x) != "LOCAL" else x["siglas"]}: {x["esc"]} de {m["n_esc"]}' for x in L[:3]))
            continue
        L = sorted(m['listas'], key=lambda x: -x['votos'])
        val = m['acand'] + m['blancos']
        validos += val; votantes += val + m['nulos']; censo += m['censo']
        for x in L:
            esc[clave(x)] += x['esc']; vot[clave(x)] += x['votos']
        if len(L) > 1 and L[0]['votos'] == L[1]['votos']:
            g = 'EMPATE'
        else:
            g = clave(L[0])
        gan[g] += 1
        if L[0]['esc'] * 2 > m['n_esc']:
            may[clave(L[0])] += 1
        if len(L) > 1:
            ajust.append((L[0]['votos'] - L[1]['votos'], m, L))
        mapa_v[m['cod']] = g
        lin = [f'{nom(clave(x)) if clave(x) != "LOCAL" else x["siglas"]}: {n(x["votos"] / val * 100, 1)} %, {x["esc"]} de {m["n_esc"]}'
               for x in L[:3]]
        mapa_t[m['cod']] = ('Empate a votos\n' if g == 'EMPATE' else '') + '\n'.join(lin)
    orden = sorted((set(vot) | set(esc) | set(gan)) - {'EMPATE'}, key=lambda k: (-vot[k], -esc[k], -gan[k], k))
    if T.get('auto'):   # un color propio para cada candidatura sin color que gane algún municipio
        libres = iter(c for c in PALETA if c not in T['colores'].values())
        for k, _ in gan.most_common():
            if k not in ('EMPATE', 'LOCAL') and k not in T['colores'] and k not in COLF:
                T['colores'][k] = next(libres, COLF['LOCAL'])
    nm = len(ms)
    V.update(municipios=nm, abiertas=len(abiertas), participacion=votantes / censo * 100)
    for k in orden + ['EMPATE']:
        s = re.sub(r'\W+', '_', k).strip('_')
        V.update({f'gan_{s}': gan[k], f'may_{s}': may[k], f'esc_{s}': esc[k], f'votos_{s}': vot[k], f'pct_{s}': vot[k] / validos * 100})
    V['esc_total'] = sum(esc.values())
    sv = lambda k: re.sub(r'\W+', '_', k).strip('_')
    top = [k for k, _ in gan.most_common() if k not in ('EMPATE', 'LOCAL')]
    g1, g2 = top[0], top[1]
    # diputación
    D = sorted(dip[p], key=lambda x: (-x['dip'], -x['votos']))
    D = [x for x in D if x['dip']]
    ndip = sum(x['dip'] for x in D)
    V['diputados'] = ndip
    for x in D:
        V[f'dip_{sv(x["siglas"])}'] = x['dip']
    pjs = sorted([(k[1], v) for k, v in pjn.items() if k[0] == p], key=lambda kv: kv[1])
    # ---------------------------------------------------------------- textos
    cifras = []   # (frase, cifra, variable)

    def C(frase, cifra, var):
        cifras.append((frase, cifra, var))
        return frase

    de = T['de']; pv = f'la provincia {de}'
    t_g1, t_g2 = nom(g1), nom(g2)
    nmc = nm - len(abiertas)
    V['cerradas'] = nmc
    # 18-12-2026: los municipios de listas abiertas cuentan (gana el partido con más concejales elegidos), así que se habla de todos
    de_mun = f'de los {nm} municipios de {pv}'
    C(de_mun, str(nm), 'municipios')
    nm_t, de_nm = nm, f'de {nm}'
    if abiertas:
        V['umbral250'] = 250
    titulo = (f'El {t_g1} ganó en {gan[g1]} {de_mun} en mayo de 2023; el {t_g2}, en {gan[g2]}'
              if not T.get('titulo') else T['titulo'])
    if gan[g1] == gan[g2]:   # empate en municipios ganados (Toledo: 99 y 99)
        titulo = f'El {t_g1} y el {t_g2} ganaron en {gan[g1]} {de_mun} cada uno en mayo de 2023'
        C(f'ganaron en {gan[g1]} de los', str(gan[g1]), f'gan_{sv(g2)}')
    if gan[g1] != gan[g2]:
        C(f'ganó en {gan[g1]} de los', str(gan[g1]), f'gan_{sv(g1)}')
    k_dip = D[0]
    v1, v2 = ([k for k in orden if k != 'LOCAL'] + [None, None])[:2] if T.get('auto') else (g1, g2)
    if not abiertas:
        entr = (f'Sumando todos los votos, el {nom(v1)} sacó el {n(V["pct_" + sv(v1)], 1)} % de los votos y {n(esc[v1])} concejales; '
                f'el {nom(v2)}, el {n(V["pct_" + sv(v2)], 1)} % y {n(esc[v2])}. Así quedó la diputación, y así se juega el 23-M.')
        C(f'y {n(esc[v1])} concejales;', n(esc[v1]), f'esc_{sv(v1)}')
    else:   # los votos de las listas abiertas son a personas: el porcentaje es solo de los municipios de listas cerradas
        e1, e2 = sorted((k for k in esc if k != 'LOCAL'), key=lambda k: -esc[k])[:2]
        entr = (f'En toda la provincia, el {nom(e1)} sacó {n(esc[e1])} concejales y el {nom(e2)}, {n(esc[e2])}. En los municipios de más de '
                f'250 habitantes, que votan con listas cerradas, el {nom(v1)} sacó el {n(V["pct_" + sv(v1)], 1)} % de los votos y el {nom(v2)}, '
                f'el {n(V["pct_" + sv(v2)], 1)} %. Así quedó la diputación, y así se juega el 23-M.')
        C(f'sacó {n(esc[e1])} concejales y', n(esc[e1]), f'esc_{sv(e1)}')
        C(f'{nom(e2)}, {n(esc[e2])}. En', n(esc[e2]), f'esc_{sv(e2)}')
        C('municipios de más de 250 habitantes, que votan', '250', 'umbral250')
        C(f'sacó el {n(V["pct_" + sv(v1)], 1)} % de los votos y', n(V['pct_' + sv(v1)], 1), f'pct_{sv(v1)}')
        C(f'el {n(V["pct_" + sv(v2)], 1)} %. Así', n(V['pct_' + sv(v2)], 1), f'pct_{sv(v2)}')
    if orden[0] != g1:   # el que más municipios gana no es el más votado
        pass
    P = []
    lista_gan = [(k, gan[k]) for k, _ in gan.most_common() if k != 'EMPATE']
    frase_gan = '; '.join(f'el {nom(k)}, en {v}' if k not in ('LOCAL',) else f'una lista local, en {v}' for k, v in lista_gan[1:5])
    if not abiertas:
        p1 = (f'En las municipales del 28 de mayo de 2023 se votó en los {nm} municipios de {pv}. La lista más votada fue la del {t_g1} en {gan[g1]}; '
              f'{frase_gan}.')
        C(f'fue la del {t_g1} en {gan[g1]}', str(gan[g1]), f'gan_{sv(g1)}')
    else:
        p1 = (f'En las municipales del 28 de mayo de 2023 se votó en los {nm} municipios de {pv}. El {t_g1} ganó en {gan[g1]}; '
              f'{frase_gan}.')
        C(f'{t_g1} ganó en {gan[g1]};', str(gan[g1]), f'gan_{sv(g1)}')
    for k, v in lista_gan[1:5]:
        C((f'el {nom(k)}, en {v}' if k != 'LOCAL' else f'una lista local, en {v}'), str(v), f'gan_{sv(k)}')
    C(f'se votó en los {nm} municipios', str(nm), 'municipios')
    if abiertas:
        if len(abiertas) == 1:
            p1 += (f' En {abiertas[0]["nombre"]}, de hasta 250 habitantes, se vota con listas abiertas, a personas, y cuenta como ganador '
                   f'el partido que sacó más concejales.')
            C('de hasta 250 habitantes, se vota', '250', 'umbral250')
        else:
            p1 += (f' En los {len(abiertas)} municipios de hasta 250 habitantes se vota con listas abiertas, a personas: allí cuenta como ganador '
                   f'el partido que sacó más concejales.')
            C(f'En los {len(abiertas)} municipios de hasta 250', str(len(abiertas)), 'abiertas')
            C('municipios de hasta 250 habitantes se vota', '250', 'umbral250')
    if gan['EMPATE']:
        if gan_ab['EMPATE']:
            p1 += (f' En {gan["EMPATE"]} hubo empate entre las dos primeras, a votos o, con listas abiertas, a concejales.')
        else:
            p1 += f' En {gan["EMPATE"]} hubo empate a votos entre las dos primeras.'
        C(f'En {gan["EMPATE"]} hubo empate', str(gan['EMPATE']), 'gan_EMPATE')
    nsin = sum(1 for v in mapa_v.values() if v == 'SINLISTA')
    if nsin:
        V['sin_eleccion'] = nsin
        p1 += (f' En {"uno" if nsin == 1 else nsin} no salió elegido ningún concejal.')
        if nsin > 1:
            C(f'En {nsin} no salió', str(nsin), 'sin_eleccion')
    P.append(('dato', p1))
    tv = [k for k in orden if k != 'LOCAL' and esc[k]][:4]
    if abiertas:
        te = sorted([k for k in esc if k != 'LOCAL' and esc[k]], key=lambda k: -esc[k])[:4]
        p2 = ('Sumando todos los municipios, ' + '; '.join(
            (f'el {nom(k)} sacó {n(esc[k])} concejales' if i == 0 else f'el {nom(k)}, {n(esc[k])}') for i, k in enumerate(te))
            + (f'. Las listas locales se llevaron {n(esc["LOCAL"])}' if esc['LOCAL'] else '')
            + f'. En los {nmc} municipios de más de 250 habitantes, que votan con listas cerradas, ' + '; '.join(
            (f'el {nom(k)} sacó el {n(V["pct_" + sv(k)], 1)} % de los votos válidos' if i == 0 else
             f'el {nom(k)}, el {n(V["pct_" + sv(k)], 1)} %') for i, k in enumerate(tv))
            + (f', y las listas locales, el {n(V["pct_LOCAL"], 1)} %' if vot['LOCAL'] else '')
            + f'. Votó el {n(V["participacion"], 1)} % de su censo.')
        for i, k in enumerate(te):
            C(f'el {nom(k)} sacó {n(esc[k])} concejales' if i == 0 else f'el {nom(k)}, {n(esc[k])}', n(esc[k]), f'esc_{sv(k)}')
        if esc['LOCAL']:
            C(f'locales se llevaron {n(esc["LOCAL"])}', n(esc['LOCAL']), 'esc_LOCAL')
        C(f'En los {nmc} municipios de más de 250', str(nmc), 'cerradas')
        C('más de 250 habitantes, que votan con listas cerradas,', '250', 'umbral250')
        for i, k in enumerate(tv):
            C(f'el {nom(k)} sacó el {n(V["pct_" + sv(k)], 1)} %' if i == 0 else f'el {nom(k)}, el {n(V["pct_" + sv(k)], 1)} %',
              n(V['pct_' + sv(k)], 1), f'pct_{sv(k)}')
        if vot['LOCAL']:
            C(f'locales, el {n(V["pct_LOCAL"], 1)} %', n(V['pct_LOCAL'], 1), 'pct_LOCAL')
        C(f'Votó el {n(V["participacion"], 1)} % de su censo', n(V['participacion'], 1), 'participacion')
        P.append(('dato', p2))
    else:
        p2 = ('Sumando todos los municipios, ' + '; '.join(
            (f'el {nom(k)} sacó el {n(V["pct_" + sv(k)], 1)} % de los votos válidos y {n(esc[k])} concejales' if i == 0 else
             f'el {nom(k)}, el {n(V["pct_" + sv(k)], 1)} % y {n(esc[k])}') for i, k in enumerate(tv))
            + (f'. Las listas locales se llevaron el {n(V["pct_LOCAL"], 1)} % y {n(esc["LOCAL"])} concejales' if 'pct_LOCAL' in V else '')
            + f'. Votó el {n(V["participacion"], 1)} % del censo.')
        for i, k in enumerate(tv):
            a = f'el {nom(k)} sacó el {n(V["pct_" + sv(k)], 1)} %' if i == 0 else f'el {nom(k)}, el {n(V["pct_" + sv(k)], 1)} %'
            C(a, n(V['pct_' + sv(k)], 1), f'pct_{sv(k)}')
            b = (f'{n(V["pct_" + sv(k)], 1)} % de los votos válidos y {n(esc[k])} concejales' if i == 0 else f'{n(V["pct_" + sv(k)], 1)} % y {n(esc[k])}')
            C(b, n(esc[k]), f'esc_{sv(k)}')
        if 'pct_LOCAL' in V:
            C(f'locales se llevaron el {n(V["pct_LOCAL"], 1)} %', n(V['pct_LOCAL'], 1), 'pct_LOCAL')
            C(f'% y {n(esc["LOCAL"])} concejales. Votó', n(esc['LOCAL']), 'esc_LOCAL')
        C(f'Votó el {n(V["participacion"], 1)} % del censo', n(V['participacion'], 1), 'participacion')
        P.append(('dato', p2))
    # ---------------------------------------------------------------- HTML
    fu = {k: f'<a href="{u}">{esc_(t)}</a>' for k, (u, t) in T['fuentes'].items()}
    h = []
    for tipo, t in P:
        h.append(f'<p data-tipo="{tipo}">{t}</p>')
    # mapa
    leyenda_k = [k for k, _ in gan.most_common()] + (['SINLISTA'] if 'SINLISTA' in mapa_v.values() else [])
    json.dump(dict(prov=p, v=mapa_v, t=mapa_t, col={k: col(k) for k in set(mapa_v.values())}), open(WEB / f'{p}.json', 'w'), ensure_ascii=False,
              separators=(',', ':'))
    h.append(f'<figure><figcaption><span class="t">Quién ganó en cada municipio {de}</span><span class="s">Lista más votada en las municipales '
             f'del 28 de mayo de 2023{"; en los municipios de listas abiertas, la que sacó más concejales" if abiertas else ""}. '
             f'Toca un municipio para ver sus resultados</span></figcaption>'
             f'<div class="mapa-mun" data-src="../datos-provincias-23m/{p}.json" data-alt="Mapa de {pv} por municipios con la lista más votada en '
             f'las municipales de 2023: el {t_g1} en {gan[g1]} municipios y el {t_g2} en {gan[g2]}."></div>'
             '<div class="legend">' + ''.join(f'<span><i class="sw" style="background:{col(k)}"></i>{esc_(nom(k))}</span>' for k in leyenda_k) + '</div>'
             '<div class="src">Fuente: Ministerio del Interior (municipales de 2023, datos oficiales por municipio). Cálculo propio. '
             'Empates en gris.</div></figure>')
    # tabla por partido
    filas = ''.join(f'<tr><td><i class="sw" style="background:{col(k)};display:inline-block;width:.7em;height:.7em;margin-right:.35em"></i>{esc_(nom(k))}</td>'
                    f'<td class="n">{gan[k]}</td><td class="n">{may[k]}</td><td class="n">{n(esc[k])}</td><td class="n">{n(vot[k])}</td>'
                    f'<td class="n">{n(vot[k] / validos * 100, 1)}</td></tr>' for k in orden if vot[k] / validos >= .005 or gan[k])
    h.append(f'<figure><figcaption><span class="t">Los partidos en los {nm} municipios {de}</span><span class="s">Municipios donde ganó, mayorías '
             f'absolutas, concejales y votos en mayo de 2023</span></figcaption><div class="tbl"><table><thead><tr><th>Candidatura</th>'
             '<th class="n">Gana en</th><th class="n">Mayoría absoluta</th><th class="n">Concejales</th><th class="n">Votos</th><th class="n">%</th></tr></thead>'
             f'<tbody>{filas}</tbody></table></div><div class="src">Fuente: Ministerio del Interior. ' + (
             'Municipios ganados, mayorías absolutas y concejales: todos los municipios; en los de listas abiertas, gana el partido con más '
             'concejales elegidos. Votos y porcentaje: solo los municipios de más de 250 habitantes, de listas cerradas, sobre los votos '
             'válidos (candidaturas y blancos), porque con listas abiertas se vota a personas. ' if abiertas else
             'Porcentaje sobre los votos válidos (candidaturas y blancos). ')
             + 'Las listas locales van juntas; los partidos, con todas sus marcas en la provincia.</div></figure>')
    C(f'Los partidos en los {nm} municipios', str(nm), 'municipios')
    # diputación
    h.append(f'<h2>La Diputación {de}</h2>')
    if T.get('auto'):
        nomd = lambda x: nom(clave(x)) if clave(x) != 'LOCAL' else T['nombres'].get(x['siglas'], x['siglas'])
        art = lambda x: fix(f'el {nomd(x)}')
        partes = [f'{art(x)}, {x["dip"]}' for x in D[1:]]
        if len(partes) > 1:
            resto = '; ' + '; '.join(partes[:-1]) + ', y ' + partes[-1]
        else:
            resto = ''.join('; ' + x for x in partes)
        frase = f'Con esos votos, {art(D[0])} sacó {D[0]["dip"]} de los {ndip} diputados de la Diputación {de}{resto}.'
        T['cifras'] = [(f'{art(D[0])} sacó {D[0]["dip"]}', str(D[0]['dip']), f'dip_{sv(D[0]["siglas"])}'),
                       (f'{D[0]["dip"]} de los {ndip} diputados', str(ndip), 'diputados')]
        for x, pt in zip(D[1:], partes):
            T['cifras'].append((pt, str(x['dip']), f'dip_{sv(x["siglas"])}'))
        mayoria = ndip // 2 + 1
        V['mayoria'] = mayoria
        if D[0]['dip'] >= mayoria:
            frase += f' La mayoría absoluta es de {mayoria}, y {art(D[0])} la tiene.'
        else:
            frase += f' Nadie llegó a la mayoría absoluta, que es de {mayoria}.'
        T['cifras'].append((f'absoluta, que es de {mayoria}' if D[0]['dip'] < mayoria else f'absoluta es de {mayoria}', str(mayoria), 'mayoria'))
        g = fix(frase) + ' ' + T['gob'].format(f=fu)
        T['externas'] = externas_auto(T['gob'])
    else:
        g = T['gobierno'](fu)
    for fr, ci, va in T['cifras']:
        if '+' in va:
            V[va] = sum(V[x] for x in va.split('+'))
        C(fr, ci, va)
    h.append(f'<p data-tipo="contexto">La diputación no se vota en una urna propia: sus diputados salen de los votos de las municipales, partido '
             f'judicial a partido judicial. Cada partido judicial tiene un número fijo de diputados, según su población, y se los reparten, con la ley '
             f'D\'Hondt, los partidos que sacaron algún concejal en él (<a href="https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672">artículos 204 '
             f'a 206 de la Ley Electoral</a>). En {pv} hay {len(pjs)} partidos judiciales y {ndip} diputados.</p>')
    C(f'hay {len(pjs)} partidos judiciales y {ndip} diputados', str(len(pjs)), 'n_pj')
    C(f'partidos judiciales y {ndip} diputados', str(ndip), 'diputados')
    V['n_pj'] = len(pjs)
    h.append(f'<p data-tipo="contexto">{g}</p>')
    grupos = [(nom(clave(x)) if clave(x) != 'LOCAL' else T['nombres'].get(x['siglas'], x['siglas']), x['dip'],
               col(clave(x)) if clave(x) != 'LOCAL' else col(x['siglas'])) for x in D]
    h.append(f'<figure><figcaption><span class="t">Así quedó la Diputación {de}</span><span class="s">Diputados de cada partido, elegidos tras las '
             f'municipales de 2023 ({ndip} en total)</span></figcaption><div class="chart">{cuadrados_esc(grupos, "diputados", ndip // 2 + 1)}</div>'
             '<div class="legend">' + ''.join(f'<span><i class="sw" style="background:{c}"></i>{esc_(a)}</span>' for a, _, c in grupos) + '</div>'
             '<div class="src">Fuente: Ministerio del Interior (resultados oficiales de los partidos judiciales y las diputaciones).</div></figure>')
    C(f'municipales de 2023 ({ndip} en total)', str(ndip), 'diputados')
    filas = ''
    for cpj, nombre in pjs:
        xs = [x for x in sorted(dpj[(p, cpj)], key=lambda x: -x['votos']) if x['dip']]
        tot = sum(x['dip'] for x in xs)
        filas += (f'<tr><td>{esc_(nombre)}</td><td class="n">{tot}</td><td>' +
                  ', '.join(f'{esc_(nom(clave(x)) if clave(x) != "LOCAL" else T["nombres"].get(x["siglas"], x["siglas"]))} {x["dip"]}' for x in xs)
                  + '</td></tr>')
    h.append(f'<figure><figcaption><span class="t">Los diputados de cada partido judicial</span><span class="s">Reparto de los {ndip} diputados '
             f'provinciales {de}, en 2023</span></figcaption><div class="tbl"><table><thead><tr><th>Partido judicial</th><th class="n">Diputados</th>'
             f'<th>Reparto</th></tr></thead><tbody>{filas}</tbody></table></div><div class="src">Fuente: Ministerio del Interior.</div></figure>')
    C(f'Reparto de los {ndip} diputados', str(ndip), 'diputados')
    # los más ajustados
    aj = sorted(ajust, key=lambda a: (a[0], a[1]['nombre']))[:10]
    h.append('<h2>Los municipios que se decidieron por menos votos</h2>')
    a0 = aj[0]
    V['ajuste_1'] = a0[0]
    lab = lambda x: nom(clave(x)) if clave(x) != 'LOCAL' else x['siglas']
    dl = lambda x: ('el ' if clave(x) != 'LOCAL' else '') + lab(x)
    de_l = lambda x: ('del ' if clave(x) != 'LOCAL' else 'de ') + lab(x)
    if a0[0] == 0:
        t1 = f'En {a0[1]["nombre"]}, {dl(a0[2][0])} y {dl(a0[2][1])} empataron a votos.'
    else:
        t1 = (f'En {a0[1]["nombre"]}, la lista más votada, la {de_l(a0[2][0])}, sacó {a0[0]} '
              f'{"voto" if a0[0] == 1 else "votos"} más que la {de_l(a0[2][1])}.')
        C(f'sacó {a0[0]} {"voto" if a0[0] == 1 else "votos"} más', str(a0[0]), 'ajuste_1')
    menos20 = sum(1 for a in ajust if a[0] < 20)
    V['menos20'] = menos20
    if menos20 > 1:
        h.append(f'<p data-tipo="dato">{t1} En {menos20} {"municipio" if menos20 == 1 else "municipios"} {de} la diferencia entre las dos primeras listas fue de menos de 20 votos.</p>')
        C(f'En {menos20} {"municipio" if menos20 == 1 else "municipios"} {de} la diferencia', str(menos20), 'menos20')
        C('fue de menos de 20 votos', '20', 'umbral20')
    else:
        h.append(f'<p data-tipo="dato">{t1}</p>')
    V['umbral20'] = 20
    filas = ''.join(f'<tr><td>{esc_(m["nombre"])}</td><td>{esc_(lab(L[0]))}</td><td>{esc_(lab(L[1]))}</td><td class="n">{d}</td></tr>'
                    for d, m, L in aj)
    h.append('<figure><figcaption><span class="t">Los 10 municipios más ajustados</span><span class="s">Diferencia de votos entre las dos listas '
             f'más votadas en mayo de 2023</span></figcaption><div class="tbl"><table><thead><tr><th>Municipio</th><th>Primera</th><th>Segunda</th>'
             f'<th class="n">Votos</th></tr></thead><tbody>{filas}</tbody></table></div><div class="src">Fuente: Ministerio del Interior. '
             'Sin los municipios de listas abiertas.</div></figure>')
    C('Los 10 municipios más ajustados', '10', 'diez')
    V['diez'] = 10
    # las ciudades con pieza propia
    cs = [c for c in ciudades if c['cod'][:2] == p]
    if cs:
        h.append(f'<h2>Las ciudades {de}, una a una</h2>')
        V['ciudades'] = len(cs)
        h.append(f'<p data-tipo="contexto">{len(cs)} municipios {de} tienen su propia pieza, con su historia electoral, sus alcaldes y el voto '
                 f'sección a sección: ' + ', '.join(f'<a href="../{c["slug"]}/">{esc_(c["nombre"])}</a>' for c in cs) + '.</p>')
        C(f'{len(cs)} municipios {de} tienen su propia pieza', str(len(cs)), 'ciudades')
    # 23-M
    h.append('<h2>Lo que se juega el 23-M</h2>')
    h.append(f'<p data-tipo="contexto">El 23 de mayo de 2027 se vuelven a elegir los {nm} ayuntamientos {de}, y con sus votos, la diputación: '
             f'los partidos judiciales y el número de diputados se fijan después de la convocatoria, con el padrón. '
             f'La lista de los alcaldes de cada municipio se añadirá aquí cuando el Ministerio de Política Territorial vuelva a publicar su registro.</p>')
    C(f'se vuelven a elegir los {nm} ayuntamientos', str(nm), 'municipios')
    # preguntas
    h.append('<h2>Preguntas frecuentes</h2><div class="faq">')
    faq = [(f'¿Quién gobierna la Diputación {de}?', T['faq_gob']),
           (f'¿Cuántos diputados tiene la Diputación {de}?',
            f'{ndip}. El PP, el PSOE y los demás partidos se los reparten partido judicial a partido judicial con los votos de las municipales.'),
           (f'¿Quién ganó las municipales de 2023 en {pv}?',
            (f'Sumando los votos de todos los municipios, el {nom(orden[0])}, con el {n(V["pct_" + sv(orden[0])], 1)} %. '
             f'Por municipios, el {t_g1} fue la lista más votada en {gan[g1]} {de_nm}.' if not abiertas else
             f'Por municipios, el {t_g1} ganó en {gan[g1]} {de_nm}, contando en los de listas abiertas el partido con más concejales. '
             f'En concejales, el {nom(max((k for k in esc if k != "LOCAL"), key=lambda k: esc[k]))}, con {n(max(v for k, v in esc.items() if k != "LOCAL"))}. '
             f'En votos, que solo se pueden sumar en los municipios de más de 250 habitantes, el {nom(orden[0])}, con el '
             f'{n(V["pct_" + sv(orden[0])], 1)} %.'))]
    for q, a in faq:
        h.append(f'<h3>{esc_(q)}</h3><p>{a}</p>')
    h.append('</div>')
    # ---------------------------------------------------------------- piezas
    plantilla = (SRC / 'viveiro-municipales-23m.html').read_text(encoding='utf-8')
    cabeza = plantilla[:plantilla.find('</style>') + len('</style>')].replace('<title>Viveiro ante el 23-M</title>', f'<title>{esc_(T["nombre"])} ante el 23-M</title>')
    cuerpo = (f'\n<main>\n<span class="draft">Borrador para revisión · no publicado</span>\n<h1>{esc_(titulo)}</h1>\n<p class="dek">{esc_(entr)}</p>\n'
              f'<div class="byline">Nacho G. del Álamo · {FECHA_TXT}</div>\n' + '\n'.join(h) + '\n<div class="foot">Fuente: Ministerio del Interior, municipales del 28 de mayo de 2023.</div>\n</main>\n<script>/* Mapa interactivo en graficos.js (.mapa-mun) */</script>\n')
    slug = T['slug']
    titulo, entr = fix(titulo), fix(entr)
    cuerpo = fix(cuerpo)
    (SRC / f'{slug}.html').write_text(cabeza + cuerpo, encoding='utf-8')
    tuit = fix((f'{T["nombre"]}, mayo de 2023: el {t_g1} gana en {gan[g1]} de los {nm_t} municipios; el {t_g2}, en {gan[g2]}.\n\n'
                if gan[g1] != gan[g2] else
                f'{T["nombre"]}, mayo de 2023: empate. El {t_g1} gana en {gan[g1]} de los {nm_t} municipios, y el {t_g2}, en otros {gan[g2]}.\n\n')
            + f'Y así quedó la Diputación. El mapa, municipio a municipio:\n\nhttps://mapaelectoral.es/actualidad/{T["slug"]}/')
    fuentes = [INTERIOR] + [tuple(v) for v in T['fuentes'].values()]
    meta = dict(slug=slug, prov=p, nombre=T['nombre'], titulo=titulo, entradilla=entr, tuit=tuit, lugar=f'provincia {de}',
                antetitulo=f'Provincia {de}, ante el 23-M', fecha=FECHA, fuentes=fuentes, variables=V)
    previo = DAT / f'{slug}.json'
    if abiertas and previo.exists():   # corrección del 18-12-2026: los municipios de listas abiertas entran en las cuentas
        A = json.loads(previo.read_text(encoding='utf-8'))
        if A.get('correcciones'):
            meta.update(actualizado=A['actualizado'], correcciones=A['correcciones'])
        else:
            O = A['variables']
            antes = lambda var: O.get(var, 0)
            cambios = [f'el {nom(k)} gana en {gan[k]} municipios, no en {antes("gan_" + sv(k))}' for k in (g1, g2)
                       if gan[k] != antes('gan_' + sv(k))]
            cambios += [f'el {nom(k)} tiene {n(esc[k])} concejales, no {n(antes("esc_" + sv(k)))}' for k in (v1, v2)
                        if esc[k] != antes('esc_' + sv(k))]
            meta.update(actualizado=ACTUALIZADO, correcciones=fix(
                f'{CORR_FECHA}: {"el municipio" if len(abiertas) == 1 else f"los {len(abiertas)} municipios"} de hasta 250 habitantes, que votan '
                f'con listas abiertas, no entraban en las cuentas por partido, aunque el texto hablaba de todos los municipios. Ahora cuentan '
                f'sus concejales elegidos y, en cada uno, gana el partido con más concejales (los empates, en gris). '
                + (('Con ello, ' + '; '.join(cambios) + '. ') if cambios else '')
                + 'Cambian el titular, la entradilla, el mapa y la tabla. Los votos y los porcentajes siguen siendo los de los municipios de más '
                'de 250 habitantes, porque con listas abiertas se vota a personas, no a listas. La diputación no cambia.'))
    (DAT / f'{slug}.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    # declaración de las cifras para verificar_piezas.py
    ruta = f'actualidad/src/resumenes/datos/provincias_23m/{slug}.json'
    decl = dict(pieza=slug, cifras=[dict(texto=fix(f), cifra=c, calculo=f"json('{ruta}')['variables']['{v}']") for f, c, v in cifras],
                externas=[dict(texto=fix(t), fuente=T['fuentes'][k][0] if k else INTERIOR[0]) for t, k in T['externas']],
                ignorar=[dict(texto='el 23-M', motivo='nombre de la elección del 23 de mayo de 2027'),
                         dict(texto='artículos 204 a 206', motivo='artículos de la Ley Electoral')])
    (RAIZ / f'actualidad/verificacion/{slug}.json').write_text(json.dumps(decl, ensure_ascii=False, indent=2), encoding='utf-8')
    print(slug, '|', titulo, '|', entr)


if __name__ == '__main__':
    WEB.mkdir(exist_ok=True)
    DAT.mkdir(exist_ok=True)
    datos = leer()
    ciudades = [json.loads(f.read_text(encoding='utf-8')) for f in sorted((SRC / 'resumenes/datos/ciudades_23m').glob('*.json'))]
    ciudades = sorted(({'cod': c['cod'], 'slug': c['slug'], 'nombre': c['nombre']} for c in ciudades), key=lambda c: c['nombre'])
    for p in sys.argv[1:]:
        provincia(p, *datos, ciudades)
