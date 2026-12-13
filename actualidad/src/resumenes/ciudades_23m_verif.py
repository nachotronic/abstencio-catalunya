"""Rellena la declaración de verificación (actualidad/verificacion/<slug>.json) de las piezas de ciudades_23m.py.

Cada cifra del texto se busca entre las variables que guardó el generador (resumenes/datos/ciudades_23m/<slug>.json):
si una coincide con la cifra a su precisión, el cálculo es esa variable. Los años y los artículos de ley van a «ignorar»;
las cifras sacadas de una fuente citada, a «externas» (EXTERNAS, abajo). Lo que no encaja queda POR HACER y se imprime.
Uso: python3 src/verificar_piezas.py --plantilla <slug>; python3 actualidad/src/resumenes/ciudades_23m_verif.py <slug> [...]
"""
import json, re, sys, pathlib

RAIZ = pathlib.Path(__file__).resolve().parents[3]
VER = RAIZ / 'actualidad/verificacion'
DAT = 'actualidad/src/resumenes/datos/ciudades_23m'
# por pieza: fragmento del texto -> ('c', cálculo con {V} = variables de la pieza) | ('e', fuente enlazada en la pieza) | ('i', motivo).
# Va antes que la búsqueda automática.
WIKI = 'https://es.wikipedia.org/wiki/Anexo:Alcaldes_de_'
GANA = "len([y for y in {V}['gana_mun'] if {V}['gana_mun'][y] == '%s'])"
LISTAS = "[k for k in {V} if k.startswith('m23_') and k.endswith('_%s') and not k.startswith(('m23_g1_', 'm23_g2_'))]"
CUENTA = "len([k for k in " + LISTAS % '{X}' + " if {V}[k] {OP}])"
COMUNES = {'cinco grupos de secciones': ('i', 'método: quintiles de secciones por renta'),
           'Seis meses antes': ('i', 'intervalo entre el 29N y el 23-M'),
           'Lo que se juega el 23-M': ('i', 'fecha: 23-M (23 de mayo)'),
           'las 30 ciudades más pobladas': ('i', 'las 30 ciudades de la serie'),
           'mayores de 15 años': ('i', 'definición del INE (población de 15 años o más)'),
           'veces de 17': {'17': ('c', "{V}['gen_n']")},
           'de las 17 generales': {'17': ('c', "{V}['gen_n']")},
           'de las 12 elecciones': {'12': ('c', "{V}['n_mun']")},
           'las 12 municipales': {'12': ('c', "{V}['n_mun']")},
           'generales desde 1977': {'17': ('c', "{V}['gen_n']")},
           'en las 12 elecciones': {'12': ('c', "{V}['part_n']")}}
MANUAL = {
    'valladolid-municipales-23m': {
        'más de 241.000 electores': ('c', "{V}['m23_censo']"),
        'ocho años de Óscar Puente': ('e', WIKI + 'Valladolid'),
        'cuatro alcaldes desde 1979': ('e', WIKI + 'Valladolid'),
        'Cuatro alcaldes en 44 años': ('e', WIKI + 'Valladolid'),
        'gobernó dieciséis años': ('e', WIKI + 'Valladolid'),
        'veinte años y cinco mayorías': ('e', WIKI + 'Valladolid'),
        'los ocho concejales del PSOE': ('c', "{V}['hist']['2015']['l2_esc']"),
        'los tres de Sí Se Puede': ('e', 'https://elfarodeceuta.es/el-alcalde-de-valladolid/'),
        'las siete de 1991 a 2015': ('c', GANA % 'PP'),
        'supera en cuatro a la de España': ('c', "{V}['edad_dif']"),
        'pasar de 300.000': ('i', 'umbral de la escala del artículo 179 de la Ley Electoral'),
        'se quedaban en 13': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_TLP_esc']"),
        '17 concejales de 29': {'17': ('c', "{V}['hist']['2011']['l1_esc']"), '29': ('c', "{V}['hist']['2011']['n_esc']")},
        'en 1 empataron. Generales': ('c', "{V}['sec_gana_g26']['EMPATE']"),
        'el PP en 103': ('c', "{V}['sec_gana_m23']['PP']"),
        'en 1 empataron': ('c', "{V}['sec_gana_m23']['EMPATE']"),
        'El PP ganó en 149': ('c', "{V}['sec_gana_g26']['PP']"),
        'en 11 de las 17 generales': {'11': ('c', "{V}['gen_n_pp']")},
        'en 11 de las 12 elecciones': {'11': ('c', "{V}['part_m_menos']")},
    },
    'vitoria-gasteiz-municipales-23m': {
        'Cuatro listas quedaron': ('c', CUENTA.replace('{X}', 'pct').replace('{OP}', '> 19')),
        'Cuatro partidos en 3,1': {'Cuatro': ('c', CUENTA.replace('{X}', 'pct').replace('{OP}', '> 19')), '3,1': ('c', "{V}['dif_1_4']")},
        'los otros tres, 6 cada uno': {'tres': ('c', CUENTA.replace('{X}', 'esc').replace('{OP}', '== 6')),
                                       '6': ('c', "{V}['m23_PP_esc']")},
        'los seis votos de su grupo': ('e', 'https://www.ondavasca.com/maider-etxebarria-pse-proclamada-alcaldesa-de-vitoria-con-el-apoyo-de-pnv-y-pp/'),
        'seis del PNV': ('e', 'https://www.ondavasca.com/maider-etxebarria-pse-proclamada-alcaldesa-de-vitoria-con-el-apoyo-de-pnv-y-pp/'),
        'los seis del PP': ('e', 'https://www.ondavasca.com/maider-etxebarria-pse-proclamada-alcaldesa-de-vitoria-con-el-apoyo-de-pnv-y-pp/'),
        'alcalde veinte años': ('e', 'https://es.wikipedia.org/wiki/Jos%C3%A9_%C3%81ngel_Cuerda'),
        'los tres al frente de la lista': ('e', WIKI + 'Vitoria'),
        'con el 29,8 % y nueve concejales': {'29,8': ('c', "{V}['hist']['2015']['l1_pct']"), 'nueve': ('c', "{V}['hist']['2015']['l1_esc']")},
        'cinco partidos distintos': ('c', "len(set({V}['gana_mun'].values()))"),
        'Cinco partidos han ganado': ('c', "len(set({V}['gana_mun'].values()))"),
        'Seis alcaldes y dos pactos': ('e', WIKI + 'Vitoria'),
        'no llegaban: 9': ('c', "{V}['m23_EH BILDU_esc'] + {V}['m23_PODEMOS, EZKER ANITZA / IU, BERDEAK EQUO, ALIANZA_esc']"),
        'de 1987 (32,3 %)': ('c', "{V}['hist']['1987']['l1_pct']"),
        'alcalde con 14 votos': ('e', 'https://orain.eus/es/politica/elecciones/municipales-forales/2015/06/13/urtaran-alcalde-vitoria--el-candidato-jeltzale-gobernara-gasteiz/'),
        'nunca ha pasado del 35,4': ('c', "{V}['max_g1_pct']"),
        'secciones; en 1 hubo empate. Generales': {'1': ('c', "{V}['sec_gana_g26']['EMPATE']"), '170': ('c', "{V}['secciones_g26']")},
        'en 1 hubo empate': ('c', "{V}['sec_gana_m23']['EMPATE']"),
        'El PP ganó en 31': ('c', "{V}['sec_gana_m23']['PP']"),
        'PNV solo en 9': ('c', "{V}['sec_gana_m23']['PNV']"),
        'a 0,4 puntos del PP': ('c', "{V}['m23_PP_pct'] - {V}['m23_EAJ-PNV_pct']"),
        'Vitoria 11 veces': {'11': ('c', "{V}['gen_n_psoe']")},
        'el PP, 3; Podemos': {'3': ('c', "{V}['gen_n_pp']")},
        'segunda vez en tres elecciones': {'tres': ('e', WIKI + 'Vitoria')},
        'tan cerca las cuatro primeras listas': ('i', 'definición de la comparación: distancia entre la primera y la cuarta lista'),
        'el 11,4 %, 8,3 puntos menos': {'8,3': ('c', "{V}['m23_EAJ-PNV_pct'] - {V}['g26_PNV_pct']")},
    },
    'badalona-municipales-23m': {
        'se le escaparon cuatro': ('c', "{V}['secciones'] - {V}['sec_gana_m23']['PP']"),
        'durante tres décadas': ('e', WIKI + 'Badalona'),
        'ganó las siete municipales': ('c', GANA % 'PSOE'),
        'las cuatro últimas': ('c', GANA % 'PP'),
        'sacó seis escaños en la provincia': ('c', "[c[2] for c in json('actualidad/src/resumenes/datos/worker_29n_final.json')['ambitos']['PR']['08']['c'] if c[0] == 'PP'][0]"),
        'más de 20.000 habitantes': ('e', 'https://www.moncloa.com/2026/11/03/albiol-alcalde-badalona-diputado-3460462/'),
        'Cinco cambios de alcalde': {'Cinco': ('e', WIKI + 'Badalona'), 'ocho': ('e', WIKI + 'Badalona')},
        'Uno de cada cuatro vecinos': ('c', "100 / {V}['ciudad_nacidos_fuera_pct']"),
        'el PP del 29N, en 8': ('c', "{V}['sec_gana_g26']['PP']"),
        'El PSC ganó en 121 de las 149': {'149': ('c', "{V}['secciones_g26']")},
        'secciones; el PP, en 8': ('c', "{V}['sec_gana_g26']['PP']"),
        'en 15 de las 17 generales': {'15': ('c', "{V}['gen_n_psoe']")},
    },
}
LPAW = 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Las_Palmas_de_Gran_Canaria'
SEVS = 'https://vivirediciones.es/destacado/jose-luis-sanz-es-investido-alcalde-obteniendo-la-mayoria-de-votos/'
LPA23 = 'https://diariodeavisos.elespanol.com/2023/06/los-ayuntamientos-canarios-se-constituyen-menos-uno-y-sin-sorpresa-en-las-grandes-ciudades/'
MANUAL.update({
    'madrid-municipales-23m': {
        'Ocho alcaldes desde 1979': ('e', WIKI + 'Madrid'),
        'los 29 concejales del PP': {'29': ('c', "{V}['m23_PP_esc']")},
        'el 44,5 % y 29 de los 57': {'29': ('c', "{V}['m23_PP_esc']")},
    },
    'barcelona-municipales-23m': {
        'tres listas quedaron entre': ('c', "len([k for k in {V} if k.startswith('m23_') and k.endswith('_pct') and not k.startswith(('m23_g1_', 'm23_g2_')) and 19.5 <= {V}[k] <= 22.5])"),
        'elegido con 23 votos': {'23': ('c', "{V}['m23_PSC-CP_esc'] + {V}['m23_BARCELONA EN COMÚ - C_esc'] + {V}['m23_PP_esc']"), '10': ('c', "{V}['m23_PSC-CP_esc']")},
        'los 10 de su grupo': {'10': ('c', "{V}['m23_PSC-CP_esc']"), '9': ('c', "{V}['m23_BARCELONA EN COMÚ - C_esc']"), '23': ('c', "{V}['m23_PSC-CP_esc'] + {V}['m23_BARCELONA EN COMÚ - C_esc'] + {V}['m23_PP_esc']")},
        'los 9 de Barcelona en Comú': {'9': ('c', "{V}['m23_BARCELONA EN COMÚ - C_esc']"), '10': ('c', "{V}['m23_PSC-CP_esc']"), '4': ('c', "{V}['m23_PP_esc']")},
        'los 4 del PP': {'4': ('c', "{V}['m23_PP_esc']")},
        'los de ERC, 16': {'16': ('c', "{V}['m23_TRIASXBCN-CM_esc'] + {V}['m23_ERC - AM_esc']")},
        'pasa de 41 a': {'41': ('c', "{V}['m23_esc']")},
        'Barcelona en Comú (19,8 %': {'19,8': ('c', "{V}['m23_BARCELONA EN COMÚ - C_pct']")},
    },
    'valencia-municipales-23m': {
        'con 13 concejales de 33': {'13': ('c', "{V}['m23_PP_esc']"), '33': ('c', "{V}['m23_esc']")},
        'concejales de 33: el PP': {'33': ('c', "{V}['m23_esc']")},
        '4 concejales menos': {'4': ('c', "{V}['m23_may'] - {V}['m23_PP_esc']")},
        'con los 13 votos de su grupo': {'13': ('c', "{V}['m23_PP_esc']")},
        'los 4 concejales de Vox': {'4': ('c', "{V}['m23_VOX_esc']")},
        'pleno sigue en 33': {'33': ('c', "{V}['n_esc27']")},
    },
    'zaragoza-municipales-23m': {
        '37,9 % y 15 de 31': {'15': ('c', "{V}['m23_PP_esc']"), '31': ('c', "{V}['m23_esc']")},
        'y 15 de 31 concejales': {'15': ('c', "{V}['m23_PP_esc']"), '31': ('c', "{V}['m23_esc']")},
        'con 15 votos, los de su grupo': {'15': ('c', "{V}['m23_PP_esc']")},
        'los 10 de Lola Ranera': {'10': ('c', "{V}['m23_PSOE_esc']")},
        'los 2 de Elena Tomás': {'2': ('c', "{V}['m23_ZEC_esc']")},
        'tres elecciones seguidas': ('e', 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Zaragoza'),
        'Tres elecciones seguidas': ('e', 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Zaragoza'),
    },
    'sevilla-municipales-23m': {
        'con los 14 votos de su grupo': {'14': ('c', "{V}['m23_PP_esc']")},
        'recibió 12': {'12': ('e', SEVS)},
        'Peláez (Vox), 3': {'3': ('e', SEVS)},
        '(Con Andalucía), 1': {'1': ('e', SEVS)},
        'cinco veces sin la alcaldía': ('e', WIKI + 'Sevilla'),
        'Cinco veces sin la lista': ('e', WIKI + 'Sevilla'),
    },
    'malaga-municipales-23m': {
        'y 17 de los 31': {'17': ('c', "{V}['m23_PP_esc']"), '31': ('c', "{V}['m23_esc']")},
        'tres alcaldes desde 1979': ('e', WIKI + 'Málaga'),
        'Tres alcaldes en 44 años': {'Tres': ('e', WIKI + 'Málaga'), '44': ('i', 'de 1979 a 2023')},
    },
    'murcia-municipales-23m': {
        '45,4 % y 15 de 29': {'15': ('c', "{V}['m23_PP_esc']"), '29': ('c', "{V}['m23_esc']")},
        'y 15 de 29 concejales': {'15': ('c', "{V}['m23_PP_esc']"), '29': ('c', "{V}['m23_esc']")},
        'alcalde 20 años': ('e', 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Murcia'),
    },
    'palma-municipales-23m': {
        'con 11 de 29 concejales': {'11': ('c', "{V}['m23_PP_esc']"), '29': ('c', "{V}['m23_esc']")},
        'Palma con 11 de 29': {'11': ('c', "{V}['m23_PP_esc']"), '29': ('c', "{V}['m23_esc']")},
        'los 11 votos de su grupo': {'11': ('c', "{V}['m23_PP_esc']")},
        'Vox, con 6': {'6': ('c', "{V}['m23_VOX_esc']")},
        'Tres veces sin la lista': ('e', 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Palma'),
        'el PSOE, en 87': {'87': ('c', "{V}['sec_gana_m23']['PSOE']")},
    },
    'las-palmas-de-gran-canaria-municipales-23m': {
        'y 12 de 29 concejales': {'12': ('c', "{V}['m23_PSOE_esc']"), '29': ('c', "{V}['m23_esc']")},
        '33,1 % y 12 de 29': {'12': ('c', "{V}['m23_PSOE_esc']"), '29': ('c', "{V}['m23_esc']")},
        'más votado por 529 votos': {'529': ('c', "{V}['g26_PP_votos'] - {V}['g26_PSOE_votos']")},
        'PSOE ganó en 175 de las 283': {'175': ('c', "{V}['sec_gana_g26']['PSOE']"), '283': ('c', "{V}['secciones_g26']")},
        'los 12 concejales del PSOE': {'12': ('c', "{V}['m23_PSOE_esc']")},
        'los 2 de Nueva Canarias': {'2': ('e', LPA23)},
        'Podemos: 15, la mayoría': {'15': ('c', "{V}['m23_may']")},
        'pasó por 7 alcaldes de 5 partidos': ('e', LPAW),
        'Gran Canaria en 8;': {'8': ('c', "{V}['gen_cuenta']['PP']")},
        'alcaldes en los primeros 16 años': {'16': ('i', 'de 1979 a 1995')},
        'Siete alcaldes en los primeros': {'Siete': ('e', LPAW), '16': ('i', 'de 1979 a 1995')},
    },
})


def planas(d, ruta=''):
    """Todas las variables numéricas, con la ruta para leerlas."""
    if isinstance(d, dict):
        for k, v in d.items():
            yield from planas(v, f'{ruta}[{json.dumps(k, ensure_ascii=False)}]')
    elif isinstance(d, list):
        for i, v in enumerate(d):
            yield from planas(v, f'{ruta}[{i}]')
    elif isinstance(d, (int, float)) and not isinstance(d, bool):
        yield ruta, float(d)


def preferidas(t, c, V):
    """Prefijos de variable que encajan con el contexto de la cifra, de más a menos probable."""
    pre = []
    ce = re.escape(c)
    # reglas finas primero: el contexto inmediato manda sobre las palabras sueltas de la ventana
    if re.search(rf'(?<![\d.,]){ce} de (?:los )?\d+ concejales', t):
        pre += ['["m23_g1_esc"]', r'\["m23_(?!g1_|g2_).*_esc"\]']
    if re.search(rf'\d de (?:los )?{ce} concejales|pleno de {ce}\b|\({ce} en total\)', t):
        pre += ['["m23_esc"]']
    if re.search(rf'en \d{{4}}: el {ce} %', t):
        pre += ['["hist"]']
    if re.search(rf', en {ce} \((?:\d{{4}}|29N|abr|nov)', t) or re.search(rf'en [\w ]+ en {ce};', t) or (re.search(rf'en \d+; [\w\- ]+, en {ce}\b', t) and 'secciones' not in t and 'empate' not in t):
        pre += ['["gen_cuenta"]']
    if re.search(rf'\({ce} %', t):
        pre += ([r'\["g26_(?!g1_|g2_).*_pct"\]'] if ('29N' in t or 'generales' in t.lower()) else []) + [r'\["m23_(?!g1_|g2_).*_pct"\]', r'\["g26_(?!g1_|g2_).*_pct"\]']
    if re.search(rf'(?<![\d.,]){ce} de las \d+ elecciones', t):
        pre += ['["part_m_menos"]']
    if re.search(rf'de las {ce} elecciones|en las {ce} elecciones', t):
        pre += ['["part_n"]', '["n_mun"]']
    if re.search(rf"votado en [\w'’ ]+ en {ce}\b", t):
        pre += ['["gen_cuenta"]']
    if re.search(rf', en {ce}\. Generales', t):
        pre += ['["sec_gana_g26"]']
    if 'de los mayores' in t:
        pre += ['["ciudad_est_superior_pct"]']
    if 'vecinos nació' in t:
        pre += ['["ciudad_nacidos_fuera_pct"]']
    if 'hubo empate' in t and 'Generales' in t:
        pre += ['["sec_gana_g26"]']
    if re.search(rf'%, {re.escape(c)}\)', t):
        pre += [r'\["m23_(?!g1_|g2_).*_esc"\]']
    if 'más votado en' in t:
        pre += [re.escape('["gen_cuenta"]')]
    if 'del censo' in t:
        pre += [re.escape('["part_q'), re.escape('["m23_part"]')]
    m = re.search(rf'(?<![\d.,]){re.escape(c)} de las ([\d.]+)(?: secciones)? de ', t) or re.search(rf'de las {re.escape(c)}(?: secciones)? de ', t)
    if m:
        pre += ['["barrios_m23"]', '["barrios_g26"]']
    if 'hubo empate' in t or 'secci' in t or re.search(rf', en {re.escape(c)}\b', t):
        pre += ['["sec_gana_m23"]', '["sec_gana_g26"]', '["secciones', '["barrios']
    if 'generales' in t or re.search(r'\(\d{4}', t):
        pre += ['["gen_cuenta"]', '["gen_', '["g26_', '["g23_']
    if 'puntos' in t:
        pre += ['["dif_part', '["dif_']
    if 'España' in t:
        pre += ['["espana_']
    if 'habitantes' in t or 'padrón' in t:
        pre += ['["pob']
    if 'concejal' in t or 'pleno' in t or 'mayoría absoluta' in t:
        pre += ['["n_esc27"]', '["may27"]', '["m23_may"]', '["m23_esc"]']
    return [q if q.startswith('\\') or q.startswith('\\[') else q for q in pre]


def barrio_par(t, c, V):
    """«N de las M secciones de <barrio>»: la ruta exacta de N o M en barrios_*."""
    cands = []
    for el in ('barrios_m23', 'barrios_g26'):
        for k, bs in V.get(el, {}).items():
            for i, (b, g, tot) in enumerate(bs):
                if (f'{g} de las {tot}' in t or (g == tot and re.search(rf'las {tot}(?: secciones)? de', t))) and str(c) in (str(g), str(tot)):
                    m = re.search(rf'(?:{g} de )?las {tot}(?: secciones)? de {re.escape(b)}', t)
                    cands.append((0 if m else 1, 0 if el == 'barrios_m23' else 1, f'[{json.dumps(el)}][{json.dumps(k, ensure_ascii=False)}][{i}][{1 if str(c) == str(g) and g != tot else 2}]'))
    return min(cands)[2] if cands else None


def valor(c):
    s = c.replace('.', '').replace(',', '.').replace('−', '-')
    try:
        return float(s), (len(s.split('.')[1]) if '.' in s else 0)
    except ValueError:
        return None, 0


def rellenar(slug):
    p = VER / f'{slug}.json'
    D = json.loads(p.read_text(encoding='utf-8'))
    V = json.loads((RAIZ / DAT / f'{slug}.json').read_text(encoding='utf-8'))['variables']
    vs = list(planas(V))
    man = {**MANUAL.get(slug, {}), **COMUNES}
    VEXP = f"json('{DAT}/{slug}.json')['variables']"
    cifras, pend = [], []
    for e in D['cifras']:
        if not str(e.get('calculo', '')).startswith('POR HACER'):
            cifras.append(e)
            continue
        t, c = e['texto'], e['cifra']
        spec = None
        if re.search(rf'(?<![\d.,]){re.escape(c)} más que en 2023', t):
            spec = ('c', "{V}['n_esc27'] - {V}['m23_esc']")
        for k, sp in ({} if spec else man).items():
            if k not in t:
                continue
            if isinstance(sp, dict):
                spec = sp.get(c) or sp.get('*')
            elif re.search(rf'(?<![\w,.]){re.escape(c)}(?![\w]|[,.]\d)', k, re.I):
                spec = sp
            if spec:
                break
        if spec:
            tipo, x = spec
            if tipo == 'c':
                cifras.append({'texto': t, 'cifra': c, 'calculo': x.replace('{V}', VEXP)})
            elif tipo == 'e':
                D['externas'].append({'texto': t, 'fuente': x})
            else:
                D['ignorar'].append({'texto': t, 'motivo': x})
            continue
        v, dec = valor(c)
        if v is not None and dec == 0 and 1975 <= v <= 2027 and re.search(rf'(\b(en|de|desde|hasta|del|y|a|las|los|el|que|entre)\s+){re.escape(c)}\b|\b{re.escape(c)}\b\s*(,|y|a|\)|-|\.)|\({re.escape(c)}', t):
            D['ignorar'].append({'texto': t, 'motivo': 'año'})
            continue
        if re.search(rf'art[íi]culo\s+{re.escape(c)}\b', t):
            D['ignorar'].append({'texto': t, 'motivo': 'artículo de la Ley Electoral, no un dato calculado'})
            continue
        hit = barrio_par(t, c, V) if v is not None and dec == 0 else None
        if v is not None and not hit:
            tol = 0.5 * 10 ** -dec + 1e-9
            pre = preferidas(t, c, V)
            orden = sorted(vs, key=lambda rx: next((i for i, q in enumerate(pre) if (re.match(q, rx[0]) if q.startswith('\\') else rx[0].startswith(q))), len(pre)))
            for ruta, x in orden:
                if abs(abs(x) - v) <= tol:
                    hit = ruta
                    break
        if hit:
            e = {k: e[k] for k in ('texto', 'cifra')}
            e['calculo'] = f"abs(json('{DAT}/{slug}.json')['variables']{hit})"
            cifras.append(e)
        else:
            cifras.append(e)
            pend.append((c, t, e.get('_donde')))
    D['cifras'] = cifras
    p.write_text(json.dumps(D, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(slug, len(cifras) - len(pend), 'con cálculo,', len(D['externas']), 'externas,', len(D['ignorar']), 'ignoradas,', len(pend), 'POR HACER')
    for c, t, d in pend:
        print(f'   {c!r:>10}  {t}  [{d}]')



# ===== TANDA 2
HOS_WIKI = "https://ca.wikipedia.org/wiki/Llista_d'alcaldes_de_l'Hospitalet_de_Llobregat"
MANUAL.update({
    'bilbao-municipales-23m': {
        'Ocho alcaldes, todos del': ('e', WIKI + 'Bilbao'),
    },
    'cordoba-municipales-23m': {
        'tres veces sin la lista': ('e', WIKI + 'Córdoba'),
    },
    'hospitalet-municipales-23m': {
        'con cuatro alcaldes': ('e', HOS_WIKI),
        'Cuatro alcaldes, todos del': ('e', HOS_WIKI),
    },
    'vigo-municipales-23m': {
        'en las seis municipales': ('e', WIKI + 'Vigo'),
        'Seis veces sin la lista': ('e', WIKI + 'Vigo'),
    },
    'a-coruna-municipales-23m': {
        'Tres veces sin la lista': ('e', WIKI + 'La_Coruña'),
    },
    'elche-municipales-23m': {
        'Tres veces sin la lista': ('e', WIKI + 'Elche'),
    },
    'granada-municipales-23m': {
        'a los seis meses': ('e', WIKI + 'Granada'),
        'Cuatro veces sin la lista': ('e', WIKI + 'Granada'),
    },
})

MANUAL['bilbao-municipales-23m'].update({'el PP, en 1 (2000)': {'1': ('c', "{V}['gen_cuenta']['PP']")}})
MANUAL['hospitalet-municipales-23m'].update({
    'después de casi 16 años': ('e', 'https://es.ara.cat/politica/nuria-marin-dejara-alcaldia-hospitalet-llobregat_1_5037530.html'),
    'investido con 11 votos': ('e', 'https://www.elindependiente.com/espana/cataluna/2024/06/15/david-quiros-investido-nuevo-alcalde-de-lhospitalet-de-llobregat/'),
})
MANUAL['a-coruna-municipales-23m'].update({
    'con 15 votos de 27': {'15': ('c', "{V}['m23_PSDEG-PSOE_esc'] + {V}['m23_B.N.G._esc']"), '27': ('c', "{V}['m23_esc']"), '11': ('c', "{V}['m23_PSDEG-PSOE_esc']")},
    'votos de 27: los 11': {'15': ('c', "{V}['m23_PSDEG-PSOE_esc'] + {V}['m23_B.N.G._esc']"), '27': ('c', "{V}['m23_esc']"), '11': ('c', "{V}['m23_PSDEG-PSOE_esc']")},
})


# ===== TANDA 3
MANUAL.update({
    'terrassa-municipales-23m': {
        'Cuarenta años del PSC': ('e', 'https://xifres.terrassa.cat/A2020/dades/A20_19-07.pdf'),
        '15 votos de 27': {'15': ('c', "{V}['m23_g1_esc'] + {V}['m23_ERC - AM_esc'] + {V}['m23_CM_esc']"), '27': ('c', "{V}['m23_esc']")},
    },
    'sabadell-municipales-23m': {
        'Ocho años antes': ('c', "2023 - 2015"),
    },
    'mostoles-municipales-23m': {
        'Tres veces sin la lista': ('e', 'https://es.wikipedia.org/wiki/Ayuntamiento_de_M%C3%B3stoles'),
    },
    'santa-cruz-de-tenerife-municipales-23m': {
        'Tres veces sin la lista': ('e', WIKI + 'Santa_Cruz_de_Tenerife'),
    },
    'pamplona-municipales-23m': {
        'con cinco concejales': ('e', 'https://es.wikipedia.org/wiki/Juli%C3%A1n_Balduz'),
        '15 votos a favor y 11': ('e', 'https://www.pamplona.es/en/node/63977'),
    },
})

# Tanda 3: correcciones de variable
MANUAL['terrassa-municipales-23m'] = {
    '6,6 %, 2). La mayoría': {'2': ('c', "{V}['m23_PP_esc']")},
    'Junts (7,2 %, 2) y el PP': {'2': ('c', "{V}['m23_CM_esc']")},
    'los 2 de Junts per Terrassa': {'2': ('c', "{V}['m23_CM_esc']")},
    'Candela (PSC) tuvo 7': {'7': ('c', "{V}['m23_PSC-CP_esc']")},
    'Marta Giménez (PP), 2': {'2': ('c', "{V}['m23_PP_esc']")},
    'en 2 hubo empate. Generales': {'2': ('c', "{V}['sec_gana_g26']['EMPATE']")},
    'Vox, en 2, y en 2 hubo': {'2': ('c', "{V}['sec_gana_g26']['VOX']")},
    'y en 1 hubo empate. El PSC': {'1': ('c', "{V}['sec_gana_m23']['EMPATE']")},
    **MANUAL['terrassa-municipales-23m'],
}
MANUAL['sabadell-municipales-23m'].update({
    'Crida per Sabadell (10,3 %, 3)': {'3': ('c', "{V}['m23_CPS - AMUNT_esc']")},
    'Crida per Sabadell, en 3': {'3': ('c', "{V}['sec_gana_m23']['CPS - AMUNT']")},
})
MANUAL['cartagena-municipales-23m'] = {
    'Vox tenía 4, 14 de 27': {'4': ('c', "{V}['m23_VOX_esc']"), '14': ('c', "{V}['m23_g1_esc'] + {V}['m23_VOX_esc']"), '27': ('c', "{V}['m23_esc']")},
    'del PSOE (25,7 %), Vox': {'25,7': ('c', "{V}['g26_PSOE_pct']")},
    'Vox, en 1 (nov. 2019)': {'1': ('c', "{V}['gen_cuenta']['VOX']")},
    'en 11 de las 12 elecciones': {'11': ('c', "{V}['part_m_menos']"), '12': ('c', "{V}['n_mun']")},
}
MANUAL['jerez-municipales-23m'] = {'gobernó la ciudad 24 años': {'24': ('c', "2003 - 1979")}}
MANUAL['santa-cruz-de-tenerife-municipales-23m'].update({
    'del 29N, el PSOE ganó en 98': {'98': ('c', "{V}['sec_gana_g26']['PSOE']"), '166': ('c', "{V}['secciones_g26']")},
    'El PSOE ganó en 98 de las 166': {'98': ('c', "{V}['sec_gana_g26']['PSOE']"), '166': ('c', "{V}['secciones_g26']")},
    '14 de los 27 concejales, 9 de CC': {'14': ('c', "{V}['m23_g2_esc'] + {V}['m23_PP_esc']"), '27': ('c', "{V}['m23_esc']"), '9': ('c', "{V}['m23_g2_esc']")},
    'se quedó en el 32,0 %': {'32,0': ('c', "{V}['part_sec_min']")},
})
MANUAL['pamplona-municipales-23m'].update({
    'en 11 de las 12 elecciones': {'11': ('c', "{V}['part_m_menos']"), '12': ('c', "{V}['n_mun']")},
})

# ===== TANDA 4
MANUAL.update({
    'alcala-de-henares-municipales-23m': {'Tres veces sin la lista': ('e', 'https://es.wikipedia.org/wiki/Anexo:Alcaldes_de_Alcalá_de_Henares')},
    'fuenlabrada-municipales-23m': {'Cuatro alcaldes': ('e', 'https://es.wikipedia.org/wiki/Fuenlabrada')},
    'burgos-municipales-23m': {'con tres siglas': ('e', 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Burgos')},
})

MANUAL['alcala-de-henares-municipales-23m'].update({'el PP (35,5 %, 11)': {'11': ('c', "{V}['m23_PP_esc']")}})
MANUAL['leganes-municipales-23m'] = {
    'alcaldesa 23 días': ('e', 'https://es.wikipedia.org/wiki/Legan%C3%A9s'),
    '2015 y 23 días de 2007': ('e', 'https://es.wikipedia.org/wiki/Legan%C3%A9s'),
    'Más Madrid (10,6 %, 3)': {'3': ('c', "{V}['m23_MM-VQ LEGANÉS_esc']")},
    'Podemos-IU (6,6 %, 2). La': {'2': ('c', "{V}['m23_PODEMOS-IU-AV_esc']")},
    'del PSOE (33,0 %)': {'33,0': ('c', "{V}['g26_PSOE_pct']")},
}
MANUAL['getafe-municipales-23m'] = {
    'con 15 de los 27 votos': {'15': ('e', 'https://vivirediciones.es/?p=347859'), '27': ('c', "{V}['m23_esc']")},
    '28 años de alcalde': ('c', "2011 - 1983"),
    'el PP (33,6 %, 10)': {'10': ('c', "{V}['m23_PP_esc']")},
    'Vox (7,9 %, 2). La': {'2': ('c', "{V}['m23_VOX_esc']")},
}
MANUAL['fuenlabrada-municipales-23m'].update({
    'Frente Amplio (11,1 %)': {'11,1': ('c', "{V}['g26_FA_pct']")},
    'ganó en 80 de las 119': {'119': ('c', "{V}['secciones_g26']")},
})
MANUAL['donostia-municipales-23m'] = {
    '72 secciones y el PNV, en 2': {'2': ('c', "{V}['sec_gana_g26']['PNV']")},
    'el PP, en 2 (1996 y 2000)': {'2': ('c', "{V}['gen_cuenta']['PP']")},
    'EH Bildu, en 2 (2011 y 29N)': {'2': ('c', "{V}['gen_cuenta']['BILDU']")},
}
MANUAL['burgos-municipales-23m'].update({
    'por 16 votos a 11': ('e', 'https://www.eldiario.es/castilla-y-leon/provincias/burgos/alcaldesa-burgos-pierde-cuestion-confianza-comprobar-gobernar-minoria_1_11858465.html'),
    'se quedó en el 46,0 %': {'46,0': ('c', "{V}['part_sec_min']")},
    'el PSOE, en 2 (abr. 2019': {'2': ('c', "{V}['gen_cuenta']['PSOE']")},
    'con los 11 del PP': {'11': ('c', "{V}['m23_PP_esc']")},
})
MANUAL['alcorcon-municipales-23m'] = {
    'Más Madrid (7,3 %, 2)': {'2': ('c', "{V}['m23_MM-VQ ALCORCÓN_esc']")},
    'los 2 de Más Madrid': {'2': ('c', "{V}['m23_MM-VQ ALCORCÓN_esc']")},
    'la izquierda sumó 14 de 27': {'14': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_G. ALCORCÓN_esc'] + {V}['m23_MM-VQ ALCORCÓN_esc']"), '27': ('c', "{V}['m23_esc']")},
}
MANUAL['santander-municipales-23m'] = {'el PRC (11,1 %, 3) y IU': {'3': ('c', "{V}['m23_P.R.C._esc']")}}


# ===== TANDA 5
MANUAL['la-laguna-municipales-23m'] = {'Cuatro veces sin la lista': ('e', 'https://es.wikipedia.org/wiki/San_Crist%C3%B3bal_de_La_Laguna')}
MANUAL['lleida-municipales-23m'] = {'cuatro años después de que': ('c', "2023 - 2019")}
MANUAL['torrejon-de-ardoz-municipales-23m'] = {'tres meses después dejó': ('e', 'https://elespanol.com/madrid/20240331/navarro-alcalde-torrejon-universidad-llegara-ciudad-grados-formacion-adultos/842415800_0.html')}
MANUAL['huelva-municipales-23m'] = {'tras ocho años de gobierno': ('c', "2023 - 2015")}

MANUAL['la-laguna-municipales-23m'].update({'Unidas Se Puede (7,3 %, 2)': {'2': ('c', "{V}['m23_USP_esc']")},
    'Verdes Canarias (6,2 %, 2)': {'2': ('c', "{V}['m23_DVC_esc']")}})
MANUAL['logrono-municipales-23m'] = {'Partido Riojano (5,1 %, 1)': {'5,1': ('c', "{V}['m23_PR+E_pct']"), '1': ('c', "{V}['m23_PR+E_esc']")}}
MANUAL['lleida-municipales-23m'].update({'ERC (15,2 %, 5)': {'5': ('c', "{V}['m23_ERC - AM_esc']")},
    'Junts (14,5 %, 5)': {'5': ('c', "{V}['m23_CM_esc']")}, 'el PP, en 13; ERC, en 4': {'4': ('c', "{V}['sec_gana_g26']['ERC']")}})
MANUAL['tarragona-municipales-23m'] = {'Junts (8,7 %, 3)': {'3': ('c', "{V}['m23_CM_esc']")}}
MANUAL['huelva-municipales-23m'].update({'votado en Huelva, con el 35,0': {'35,0': ('c', "{V}['g26_g1_pct']")}})


# ===== TANDA 6
MANUAL['mataro-municipales-23m'] = {'Cinco alcaldes, cuatro': ('e', "https://ca.wikipedia.org/wiki/Llista_d'alcaldes_de_Mataró")}
MANUAL['leon-municipales-23m'] = {'Diez': ('i', 'apellido de José Antonio Diez, no una cifra')}
MANUAL['reus-municipales-23m'] = {'tras doce años de CiU': ('c', "2023 - 2011")}
MANUAL['jaen-municipales-23m'] = {'con 14 votos a favor y 13 en contra': ('e', 'https://www.eldebate.com/espana/andalucia/20250102/mocion-censura-psoe-sale-adelante-jaen-respalda-gobierno-central-diputacion_257723.html'),
                                  'Cuatro veces sin la lista': ('e', 'https://es.wikipedia.org/wiki/Anexo:Alcaldes_de_Jaén')}
MANUAL['cadiz-municipales-23m'] = {'tras los ocho años de Kichi': ('c', "2023 - 2015")}

MANUAL['algeciras-municipales-23m'] = {'el 29N, Vox ganó en 29': {'29': ('c', "{V}['sec_gana_g26']['VOX']")},
                                      'la UCD, en 1': {'1': ('c', "{V}['gen_cuenta']['UCD']")}, 'Vox, en 1 (nov': {'1': ('c', "{V}['gen_cuenta']['VOX']")},
                                      'dimitir; doce de los concejales': ('e', 'https://www.vozpopuli.com/espana/andalucia/el-alcalde-de-algeciras-dimite-tras-la-imputacion-por-agresion-sexual-y-no-pasara-por-la-mocion-de-censura.html'), 'de dos militantes del PP': ('e', 'https://www.vozpopuli.com/espana/andalucia/el-alcalde-de-algeciras-dimite-tras-la-imputacion-por-agresion-sexual-y-no-pasara-por-la-mocion-de-censura.html'),
                                      'con 15 votos y la abstención': ('e', 'https://www.articulo14.es/espana-por-la-igualdad/andalucia/jacinto-munoz-pp-se-convierte-en-nuevo-alcalde-de-algeciras-tras-salir-adelante-la-mocion-de-censura-contra-landaluce-20261028.html'), 'el 28 de octubre': ('i', 'fecha de la moción de censura')}
MANUAL['santa-coloma-de-gramenet-municipales-23m'] = {'El PSC ganó en las 88 secciones. Generales': {'88': ('c', "{V}['sec_gana_g26']['PSOE']")}}

# Tanda 7
MANUAL['telde-municipales-23m'] = {'pacto de cuatro partidos': ('e', 'https://www.eldiario.es/canariasahora/politica/juan-antonio-pena-ciuca-nuevo-alcalde-telde-gobernara-cuatripartito_1_10304216.html')}
MANUAL['barakaldo-municipales-23m'] = {'PSE-EE: 18 de 27': {'18': ('c', "{V}['m23_EAJ-PNV_esc'] + {V}['m23_PSE-EE (PSOE)_esc']")}}
MANUAL['santiago-de-compostela-municipales-23m'] = {'con tres alcaldes': ('e', 'https://es.wikipedia.org/wiki/Anexo:Alcaldes_de_Santiago_de_Compostela')}
MANUAL['lugo-municipales-23m'] = {'alcaldía tres años después': ('c', "2026 - 2023"),
                                  'Cuatro alcaldes en este mandato': ('e', 'https://gl.wikipedia.org/wiki/Lista_de_alcaldes_de_Lugo')}
MANUAL['san-sebastian-de-los-reyes-municipales-23m'] = {'Cuatro años antes': ('c', "2023 - 2019")}

MANUAL['girona-municipales-23m'] = {
    'Junts y ERC sumaron 17': {'17': ('c', "{V}['m23_GGI-AMUNT_esc'] + {V}['m23_CM_esc'] + {V}['m23_ERC - AM_esc']")},
    'pactaron con 17 de los 27': {'17': ('c', "{V}['m23_GGI-AMUNT_esc'] + {V}['m23_CM_esc'] + {V}['m23_ERC - AM_esc']")},
    'Guanyem Girona (23,3 %, 8)': {'8': ('c', "{V}['m23_GGI-AMUNT_esc']")},
    'el PP (5,2 %, 1) y': {'1': ('c', "{V}['m23_PP_esc']")},
    'Vox (5,1 %, 1). La': {'1': ('c', "{V}['m23_VOX_esc']")}}
MANUAL['ourense-municipales-23m'] = {'otros 10, con el BNG': {'10': ('c', "{V}['m23_PSDEG-PSOE_esc'] + {V}['m23_B.N.G._esc']")}}
MANUAL['rivas-vaciamadrid-municipales-23m'] = {
    'IU-Más Madrid-Equo (30,0 %, 9)': {'9': ('c', "{V}['m23_IU-MÁSMADRID-EQUO_esc']")},
    'aliados, en 4, y el PP, en 3 (2011': {'4': ('c', "{V}['gen_cuenta']['SUMAR']")}}
MANUAL['telde-municipales-23m'].update({
    'el PP (13,5 %, 4), Coalición': {'4': ('c', "{V}['m23_PP_esc']")},
    'Más por Telde (5,9 %, 2). La': {'2': ('c', "{V}['m23_+XT_esc']")},
    'Coalición Canaria, en 1, y en 1 hubo empate. Toca': {'1': ('c', "{V}['sec_gana_m23']['EMPATE']")},
    'el PSOE, en 32, y Vox, en 4. Generales': {'32': ('c', "{V}['sec_gana_g26']['PSOE']")}})
MANUAL['torrevieja-municipales-23m'] = {'ganó en 23 de las 33 secciones; el PSOE': {'33': ('c', "{V}['secciones_g26']")}}
MANUAL['barakaldo-municipales-23m'].update({
    'el PP (7,2 %, 2). La': {'2': ('c', "{V}['m23_PP_esc']")},
    'los 32 años siguientes': ('c', "2015 - 1983")})
MANUAL['santiago-de-compostela-municipales-23m'].update({
    'el PSdeG (21,7 %, 6) y': {'6': ('c', "{V}['m23_PSDEG-PSOE_esc']")},
    'y los 6 del PSdeG': {'6': ('c', "{V}['m23_PSDEG-PSOE_esc']")},
    'secciones; el BNG, en 4': {'4': ('c', "{V}['sec_gana_g26']['BNG']")},
    'BNG, en 4, y el PSdeG, en 4. Generales': {'4': ('c', "{V}['sec_gana_g26']['PSOE']")}})
MANUAL['lugo-municipales-23m'].update({
    'PSdeG y BNG sumaron 13': {'13': ('c', "{V}['m23_PSDEG-PSOE_esc'] + {V}['m23_B.N.G._esc']")},
    'en 73 de las 74 secciones, y en 1': {'74': ('c', "{V}['secciones_g26']")}})
MANUAL['san-sebastian-de-los-reyes-municipales-23m'].update({
    'Independiente (12,2 %, 3)': {'3': ('c', "{V}['m23_II-ISSR_esc']")},
    'Vox (10,1 %, 3), Más': {'3': ('c', "{V}['m23_VOX_esc']")},
    'Sanse-Ciudadanos (5,5 %, 1). La': {'1': ('c', "{V}['m23_VXSSR-CS_esc']")}})
MANUAL['lorca-municipales-23m'] = {
    'Vox, en 1, y en 1 hubo empate. Toca': {'1': ('c', "{V}['sec_gana_m23']['EMPATE']")},
    'el PSOE, en 24; Vox, en 1, y en 1 hubo empate.': {'1': ('c', "{V}['sec_gana_m23']['VOX']")},
    'en 8, y la UCD, en 1 (1977)': {'8': ('c', "{V}['gen_cuenta']['PP']")}}

# Tanda 8
MANUAL['caceres-municipales-23m'] = {'Cuatro años antes había ganado': ('c', "2023 - 2019")}
MANUAL['mijas-municipales-23m'] = {'Cuatro alcaldes desde 2011': ('e', 'https://es.wikipedia.org/wiki/Mijas')}
MANUAL['cornella-municipales-23m'] = {'Tres alcaldes desde 1979': ('e', "https://ca.wikipedia.org/wiki/Llista_d'alcaldes_de_Cornellà_de_Llobregat")}
MANUAL['el-ejido-municipales-23m'] = {'15 de los 24 votos emitidos': ('e', 'https://www.andaluciainformacion.es/articulo/almeria/andalucia-almeria-julia-ibanez-toma-posesion-como-alcaldesa-ejido-seremos-cercanos-humildes-ambiciosos/202607311611053446429.html')}
MANUAL['torrent-municipales-23m'] = {'a tres concejales de la mayoría': ('c', "{V}['m23_may'] - {V}['m23_g1_esc']")}

MANUAL['sant-cugat-municipales-23m'] = {
    'el PP (10,6 %, 3), la': {'3': ('c', "{V}['m23_PP_esc']")},
    'la CUP (8,7 %, 2), Vox': {'2': ('c', "{V}['m23_CUP - AMUNT_esc']")},
    'Vox (6,2 %, 2) y Sant': {'2': ('c', "{V}['m23_VOX_esc']")},
    'Sant Cugat en Comú (5,9 %, 2). La': {'2': ('c', "{V}['m23_SCECP - C_esc']")},
    'el PSC, en 3; el PP, en 1; la CUP,': {'1': ('c', "{V}['sec_gana_m23']['PP']")},
    '3; el PP, en 1; la CUP, en 1, y Sant Cugat en Comú,': {'1': ('c', "{V}['sec_gana_m23']['CUP']")},
    'y Sant Cugat en Comú, en 1. Toca': {'1': ('c', "{V}['sec_gana_m23']['COMUNS']")},
    'ERC, en 2; Frente Amplio, en 2, y en 1 hubo empate.': {'2': ('c', "{V}['sec_gana_g26']['SUMAR']")},
    'El PP ganó en 29 de las 52 secciones; el PSC': {'52': ('c', "{V}['secciones_g26']")}}
MANUAL['caceres-municipales-23m'].update({'y Unidas Podemos (6,7 %, 2). La': {'2': ('c', "{V}['m23_PODEMOS-IU-AV -UNIDAS_esc']")}})
MANUAL['mijas-municipales-23m'].update({
    'Por Mi Pueblo, 13 de 25': {'13': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc'] + {V}['m23_POR MI PUEBLO_esc']")},
    'en 11; el PSOE, en 1, y en 1 hubo empate. Generales': {'1': ('c', "{V}['sec_gana_g26']['EMPATE']")}})
MANUAL['guadalajara-municipales-23m'] = {'con sus 13 concejales': {'13': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")}}
MANUAL['cornella-municipales-23m'].update({
    'el PP (9,6 %, 3) y Vox': {'3': ('c', "{V}['m23_PP_esc']")},
    'El PSC ganó en las 66 secciones. Generales': {'66': ('c', "{V}['sec_gana_g26']['PSOE']")}})
MANUAL['el-ejido-municipales-23m'].update({
    'en 1; Almería Avanza, en 1, y el PSOE': {'1': ('c', "{V}['sec_gana_m23']['ALMERÍA AVANZA']")},
    'Almería Avanza, en 1, y el PSOE, en 1. Toca': {'1': ('c', "{V}['sec_gana_m23']['PSOE']")},
    'el PSOE, en 2 (1986 y 1989)': {'2': ('c', "{V}['gen_cuenta']['PSOE']")}})
MANUAL['chiclana-municipales-23m'] = {'alcalde con 13 votos': {'13': ('c', "{V}['m23_PSOE-A_esc'] + {V}['m23_IU ANDALUCIA_esc']")}}

# Tanda 9
MANUAL['el-puerto-de-santa-maria-municipales-23m'] = {'con quince años de Hernán': ('e', 'https://es.wikipedia.org/wiki/El_Puerto_de_Santa_Mar%C3%ADa')}
MANUAL['arona-municipales-23m'] = {'con tres alcaldes': ('e', 'https://es.wikipedia.org/wiki/Arona_(Santa_Cruz_de_Tenerife)')}
MANUAL['valdemoro-municipales-23m'] = {'tuvo tres alcaldes': ('e', 'https://es.wikipedia.org/wiki/Valdemoro'), 'hubo tres alcaldes': ('e', 'https://es.wikipedia.org/wiki/Valdemoro'),
                                       'Nueve alcaldes desde': ('e', 'https://es.wikipedia.org/wiki/Valdemoro')}
MANUAL['toledo-municipales-23m'] = {'dieciséis años': ('e', 'https://es.wikipedia.org/wiki/Toledo')}
MANUAL['sant-boi-municipales-23m'] = {'Cuatro alcaldes': ('e', 'https://es.wikipedia.org/wiki/Sant_Boi_de_Llobregat')}
MANUAL['orihuela-municipales-23m'] = {'cuatro años de Los Verdes': ('e', 'https://es.wikipedia.org/wiki/Orihuela')}

MANUAL['arona-municipales-23m'].update({'Coalición Canaria (16,4 %, 5)': {'5': ('c', "{V}['m23_CCA_esc']")},
                                        'con 12 de los 25': ('e', 'https://tenerifeweekly.com/2025/01/30/pp-and-cc-put-vox-for-the-first-time-in-a-government-in-tenerife')})
MANUAL['velez-malaga-municipales-23m'] = {'Torre del Mar: 15 de los 25': {'15': ('c', "{V}['m23_PP_esc'] + {V}['m23_GIPMTM_esc']"), '25': ('c', "{V}['m23_esc']")},
                                          'Andalucía por Sí (20,4 %, 6)': {'6': ('c', "{V}['m23_UA_esc']")}}
MANUAL['sant-boi-municipales-23m'].update({'el PP (8,0 %, 2)': {'2': ('c', "{V}['m23_PP_esc']")}, 'Vox (7,5 %, 2)': {'2': ('c', "{V}['m23_VOX_esc']")}, 'Comú (6,3 %, 2)': {'2': ('c', "{V}['m23_SBECP-C_esc']")}})
MANUAL['valdemoro-municipales-23m'].update({'Vox, en 1 (nov': {'1': ('c', "{V}['gen_cuenta']['VOX']")}})


# Tanda 10
MANUAL['talavera-de-la-reina-municipales-23m'] = {'tres años del CDS': ('e', 'https://es.wikipedia.org/wiki/Talavera_de_la_Reina')}
MANUAL['gandia-municipales-23m'] = {'cuatro años del PP': ('e', 'https://es.wikipedia.org/wiki/Gandia')}
MANUAL['manresa-municipales-23m'] = {'Siete partidos entraron': ('i', 'listas con concejales en la tabla de resultados de la pieza: ERC, Junts, PSC, Fem, Impulsem, FNC y Vox')}
MANUAL['benidorm-municipales-23m'] = {'seis años del PSOE': ('e', 'https://es.wikipedia.org/wiki/Benidorm')}
MANUAL['molina-de-segura-municipales-23m'] = {'con cuatro alcaldes': ('e', 'https://es.wikipedia.org/wiki/Molina_de_Segura')}

MANUAL['talavera-de-la-reina-municipales-23m'].update({'2023 con 13 votos: los 9': {'13': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")}})
MANUAL['gandia-municipales-23m'].update({'Més Gandia: 14 de los 25': {'14': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_ACORD PER GUANYAR_esc']")}})
MANUAL['ceuta-municipales-23m'] = {'es el del PP en 2011: el 65,2': {'65,2': ('c', "{V}['hist']['2011']['l1_pct']")}}
MANUAL['pontevedra-municipales-23m'] = {'2023 con 14 votos: los 9': {'14': ('c', "{V}['m23_BNG_esc'] + {V}['m23_PSDEG-PSOE_esc']")}}
MANUAL['manresa-municipales-23m'].update({'2023 con 13 votos, la mayoría': {'13': ('c', "{V}['m23_ERC-AM_esc'] + {V}['m23_PSC-CP_esc'] + {V}['m23_ARA PL_esc']")}})
MANUAL['estepona-municipales-23m'] = {'en el de más renta, el 49,7': {'49,7': ('c', "{V}['part_q5']")}}
MANUAL['molina-de-segura-municipales-23m'].update({'2023 con 14 votos: los 9': {'14': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")}})
MANUAL['coslada-municipales-23m'] = {'2023 con 13 votos: los 7': {'13': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_MM-VQ COSLADA_esc'] + {V}['m23_PODEMOS-IU-AV_esc']")},
                                     'los 2 de Podemos-IU': {'2': ('c', "{V}['m23_PODEMOS-IU-AV_esc']")},
                                     'Podemos-IU (7,3 %, 2)': {'2': ('c', "{V}['m23_PODEMOS-IU-AV_esc']")},
                                     'Podemos-IU: 13 concejales': {'13': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_MM-VQ COSLADA_esc'] + {V}['m23_PODEMOS-IU-AV_esc']")}}


# Tanda 11
MANUAL['santa-lucia-de-tirajana-municipales-23m'] = {
    'Gran Canaria: 15 de los 25': {'15': ('c', "{V}['m23_NC-FAC_esc'] + {V}['m23_PSOE_esc'] + {V}['m23_UXGC_esc']")},
    'con otros cinco concejales': ('e', 'https://rtvc.es/alcalde-santa-lucia-tirajana-abandona-nueva-canarias/'),
    'competencias a tres concejales': ('e', 'https://rtvc.es/alcalde-santa-lucia-tirajana-revoca-tres-concejales-nc-29-enero-2026/'),
    'Seis alcaldes desde': ('e', 'https://es.wikipedia.org/wiki/Santa_Luc%C3%ADa_de_Tirajana'),
    'CDS, en 2 (1986': {'2': ('c', "{V}['gen_cuenta']['CDS']")}}
MANUAL['palencia-municipales-23m'] = {'cuatro años de Ciudadanos': ('e', 'https://es.wikipedia.org/wiki/Palencia')}
MANUAL['alcala-de-guadaira-municipales-23m'] = {
    '2023 con 13 votos: los 11': {'13': ('c', "{V}['m23_PSOE-A_esc'] + {V}['m23_UA_esc']")},
    'los 2 de Andalucía por Sí': {'2': ('c', "{V}['m23_UA_esc']")},
    'ha ganado las doce municipales': {'doce': ('c', "{V}['mun_cuenta']['PSOE']")},
    'Cinco alcaldes, todos': ('e', 'https://es.wikipedia.org/wiki/Alcal%C3%A1_de_Guada%C3%ADra')}
MANUAL['ciudad-real-municipales-23m'] = {
    'pacto con Vox: 15 de los 25': {'15': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    'cesó a los cuatro concejales': {'cuatro': ('c', "{V}['m23_VOX_esc']")},
    'salvo ocho años de PSOE': ('e', 'https://es.wikipedia.org/wiki/Ciudad_Real'),
    'la UCD, en 2 (1977': {'2': ('c', "{V}['gen_cuenta']['UCD']")}}
MANUAL['aviles-municipales-23m'] = {
    'suman 13 de los 25': {'13': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_PODEMOS - IU - CXASTURIES_esc']")},
    'salvo cuatro años del PP': ('e', 'https://es.wikipedia.org/wiki/Avil%C3%A9s')}
MANUAL['getxo-municipales-23m'] = {
    'en minoría: 12 de los 25': {'12': ('c', "{V}['m23_EAJ-PNV_esc'] + {V}['m23_PSE-EE (PSOE)_esc']")},
    'ha ganado las doce municipales': {'doce': ('c', "{V}['mun_cuenta']['PNV']")},
    'Ocho alcaldes, todos': ('e', 'https://es.wikipedia.org/wiki/Guecho')}
MANUAL['sagunto-municipales-23m'] = {'cuatro años de Compromís': ('e', 'https://es.wikipedia.org/wiki/Sagunto')}
MANUAL['majadahonda-municipales-23m'] = {'con tres alcaldes, y el CDS': ('e', 'https://es.wikipedia.org/wiki/Majadahonda')}


# Tanda 12
MANUAL['vilanova-i-la-geltru-municipales-23m'] = {
    'Transformem Vilanova (9,4 %, 3)': {'3': ('c', "{V}['m23_TRANSFORMEM-VNG_esc']")},
    'la CUP (7,6 %, 2)': {'2': ('c', "{V}['m23_CUP-AMUNT_esc']")},
    'Comú Podem (6,7 %, 2)': {'2': ('c', "{V}['m23_VECP - C_esc']")},
    'el PP (6,6 %, 2)': {'2': ('c', "{V}['m23_PP_esc']")},
    'a dos de la mayoría': {'dos': ('c', "{V}['m23_may'] - {V}['m23_g1_esc']")},
    'ERC, en 2 (abr': {'2': ('c', "{V}['gen_cuenta']['ERC']")}}
MANUAL['torremolinos-municipales-23m'] = {'Tres alcaldes desde 1991': ('e', 'https://es.wikipedia.org/wiki/Torremolinos')}
MANUAL['arrecife-municipales-23m'] = {
    'fue elegida con 14 votos': {'14': ('c', "{V}['m23_PP_esc'] + {V}['m23_CCA_esc']")},
    'alcaldesa con 13 votos': ('e', 'https://es.wikipedia.org/wiki/Arrecife_(Las_Palmas)'),
    'número tres de la lista': ('e', 'https://www.lavozdelanzarote.com/en/news/politics/yonathan-de-leon-the-new-mayor-of-arrecife-i-face-with-enthusiasm-the-great-challenge-of-being-mayor-of-the-city_219858_102.html'),
    'la UCD, en 2 (1977': {'2': ('c', "{V}['gen_cuenta']['UCD']")}}
MANUAL['sanlucar-de-barrameda-municipales-23m'] = {
    'ha ganado siete de las doce': {'siete': ('c', "{V}['mun_cuenta']['PSOE']"), 'doce': ('c', "{V}['n_mun']")}}
MANUAL['viladecans-municipales-23m'] = {
    'en 2023 con 14 votos': {'14': ('c', "{V}['m23_PSC-CP_esc'] + {V}['m23_VECP-C_esc']")},
    'Cinco alcaldes, cuatro': ('e', 'https://es.wikipedia.org/wiki/Viladecans')}
MANUAL['collado-villalba-municipales-23m'] = {
    'a tres de la mayoría': {'tres': ('c', "{V}['m23_may'] - {V}['m23_g1_esc']")},
    'Amplio (12,7 %). El PP ganó en 25': {'25': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['boadilla-del-monte-municipales-23m'] = {
    'con ocho alcaldes': ('e', 'https://es.wikipedia.org/wiki/Boadilla_del_Monte'),
    'el PSOE (11,8 %, 3)': {'3': ('c', "{V}['m23_PSOE_esc']")}}
MANUAL['el-prat-municipales-23m'] = {
    'concejales; el PSC, 6.': {'6': ('c', "{V}['m23_PSC-CP_esc']")},
    'con 15 votos': {'15': ('c', "{V}['m23_EPCP-C_esc'] + {V}['m23_PSC-CP_esc']")},
    'PSC: 9 y 6 concejales': {'9': ('c', "{V}['m23_EPCP-C_esc']"), '6': ('c', "{V}['m23_PSC-CP_esc']")},
    'Decidimos (7,5 %, 2)': {'2': ('c', "{V}['m23_JPD_esc']")},
    'Vox (7,4 %, 2)': {'2': ('c', "{V}['m23_VOX_esc']")},
    'Tejedor, 37 años': ('e', 'https://es.wikipedia.org/wiki/El_Prat_de_Llobregat')}
MANUAL['granollers-municipales-23m'] = {
    'En Comú Podem, en 2 (2015': {'2': ('c', "{V}['gen_cuenta']['SUMAR']")},
    'el PP (6,4 %, 2)': {'2': ('c', "{V}['m23_PP - PARTIT POPULAR_esc']")}}


# Tanda 13
MANUAL['la-linea-municipales-23m'] = {'con cuatro alcaldes': ('e', 'https://es.wikipedia.org/wiki/La_L%C3%ADnea_de_la_Concepci%C3%B3n')}
MANUAL['irun-municipales-23m'] = {'ha ganado las doce municipales': {'doce': ('c', "{V}['mun_cuenta']['PSOE']")}}
MANUAL['ponferrada-municipales-23m'] = {
    'alcalde con 14 votos': {'14': ('c', "{V}['m23_PP_esc'] + {V}['m23_C. BIERZO_esc'] + {V}['m23_VOX_esc']")},
    'votos: los 10 del PP': {'10': ('c', "{V}['m23_PP_esc']")},
    'los 2 de Vox': {'2': ('c', "{V}['m23_VOX_esc']")}}
MANUAL['aranjuez-municipales-23m'] = {'suman 13 de los 25': {'13': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")}}
MANUAL['alcoy-municipales-23m'] = {
    'suman 12 de los 25': {'12': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_ACORD PER GUANYAR_esc']")},
    'el PP, en 2 (2000': {'2': ('c', "{V}['gen_cuenta']['PP']")},
    'Cuatro alcaldes desde': ('e', 'https://es.wikipedia.org/wiki/Alcoy')}
MANUAL['san-vicente-del-raspeig-municipales-23m'] = {
    'de Vox, 14 de los 25': {'14': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    'con cuatro alcaldes': ('e', 'https://es.wikipedia.org/wiki/San_Vicente_del_Raspeig')}

# Tanda 14
MANUAL['motril-municipales-23m'] = {
    'con 15 votos': {'15': ('c', "{V}['m23_PP_esc'] + {V}['m23_PMAS_esc']")},
    'las cinco últimas': {'cinco': ('c', "{V}['mun_cuenta']['PP']")}}
MANUAL['granadilla-de-abona-municipales-23m'] = {
    'los 10 concejales de CC': {'10': ('c', "{V}['m23_CCA_esc']")},
    'los 2 de Vox': {'2': ('c', "{V}['m23_VOX_esc']")},
    'mociones de censura en nueve': ('e', 'https://es.wikipedia.org/wiki/Granadilla_de_Abona')}
MANUAL['zamora-municipales-23m'] = {
    'los 8 concejales de IU': {'*': ('e', 'https://es.wikipedia.org/wiki/Francisco_Guarido')},
    'los 3 del PSOE y 2 no adscritos': {'*': ('e', 'https://es.wikipedia.org/wiki/Francisco_Guarido')},
    'siete de las doce': {'siete': ('c', "{V}['mun_cuenta']['PP']"), 'doce': ('c', "{V}['n_mun']")}}
MANUAL['cerdanyola-del-valles-municipales-23m'] = {
    '5 más que en 2019': {'5': ('c', "{V}['m23_g1_esc'] - {V}['hist']['2019']['l1_esc']")},
    'ganado las doce municipales': {'doce': ('c', "{V}['n_mun']")}}
MANUAL['elda-municipales-23m'] = {
    'con 14 votos': {'14': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_ACUERDO PARA GANAR_esc']")},
    'los 12 del PSOE': {'12': ('c', "{V}['m23_PSOE_esc']")},
    'los 2 de Elda para Todas': {'2': ('c', "{V}['m23_ACUERDO PARA GANAR_esc']")},
    'nueve de las doce': {'nueve': ('c', "{V}['mun_cuenta']['PSOE']"), 'doce': ('c', "{V}['n_mun']")}}
MANUAL['linares-municipales-23m'] = {
    'diez de las doce': {'diez': ('c', "{V}['mun_cuenta']['PSOE']"), 'doce': ('c', "{V}['n_mun']")}}
MANUAL['tres-cantos-municipales-23m'] = {
    'Tres Cantos': {'Tres': ('i', 'nombre de la ciudad')},
    'con siete alcaldes': ('e', 'https://es.wikipedia.org/wiki/Tres_Cantos'),
    'años noventa': {'noventa': ('i', 'década')}}

# Tanda 15
MANUAL['eivissa-municipales-23m'] = {'tres alcaldesas del PP': ('e', 'https://es.wikipedia.org/wiki/Ibiza_(ciudad)')}
MANUAL['san-bartolome-de-tirajana-municipales-23m'] = {
    'gobierno: 14 de los 25': {'14': ('c', "{V}['m23_PP-AV_esc'] + {V}['m23_CCA_esc']")},
    'empataron a 7': {'7': ('c', "{V}['m23_CCA_esc']")},
    'en las cuatro municipales desde 2011': {'cuatro': ('c', "len([y for y in {V}['gana_mun'] if y >= '2011' and {V}['gana_mun'][y] == 'PP'])")}}
MANUAL['calvia-municipales-23m'] = {
    'alcalde con 13 votos': {'13': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    'los 8 del PP': {'8': ('c', "{V}['m23_PP_esc']")}}
MANUAL['cuenca-municipales-23m'] = {
    'concejales, 12 de los 25': {'12': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_CNU_esc']"), '25': ('c', "{V}['m23_esc']")},
    'y 2 concejales, 12 de los 25': {'25': ('c', "{V}['m23_esc']")}}
MANUAL['siero-municipales-23m'] = {'con tres paréntesis': ('e', 'https://es.wikipedia.org/wiki/Siero')}
MANUAL['segovia-municipales-23m'] = {'seis alcaldes de 1979': ('e', 'https://es.wikipedia.org/wiki/Segovia'), 'Once alcaldes desde': ('e', 'https://es.wikipedia.org/wiki/Segovia')}
MANUAL['utrera-municipales-23m'] = {'Cuatro alcaldes desde': ('e', 'https://es.wikipedia.org/wiki/Utrera')}
MANUAL['rincon-de-la-victoria-municipales-23m'] = {
    'de manos siete veces': ('e', 'https://es.wikipedia.org/wiki/Rinc%C3%B3n_de_la_Victoria'), 'Salado, tres veces': ('e', 'https://es.wikipedia.org/wiki/Rinc%C3%B3n_de_la_Victoria')}

# Tanda 16
_ALZ = "{V}['m23_ACORD PER GUANYAR_esc'] + {V}['m23_PSOE_esc'] + {V}['m23_UCIN_esc']"
_DEN = "{V}['m23_PSOE_esc'] + {V}['m23_ACORD PER GUANYAR_esc']"
MANUAL['torrelavega-municipales-23m'] = {'del PRC y el PSOE, 7 y 6': {'7': ('c', "{V}['m23_P.R.C._esc']")}}
MANUAL['vic-municipales-23m'] = {'Ha ganado las doce municipales': {'doce': ('c', "{V}['n_mun']")}}
MANUAL['esplugues-de-llobregat-municipales-23m'] = {
    'ha ganado las doce municipales': {'doce': ('c', "{V}['n_mun']")},
    'Cuatro alcaldes, todos': ('e', 'https://es.wikipedia.org/wiki/Esplugas_de_Llobregat')}
MANUAL['gava-municipales-23m'] = {
    'ha ganado las doce municipales': {'doce': ('c', "{V}['n_mun']")},
    'Cinco alcaldes, todos': ('e', 'https://es.wikipedia.org/wiki/Gav%C3%A1')}
MANUAL['manacor-municipales-23m'] = {'Doce alcaldes desde 1979': ('e', 'https://es.wikipedia.org/wiki/Manacor')}
MANUAL['adeje-municipales-23m'] = {'ha tenido tres alcaldes desde 1979': ('e', 'https://es.wikipedia.org/wiki/Adeje')}
MANUAL['alzira-municipales-23m'] = {
    'UCIN: 6, 4 y 2 concejales, 12 de los 21': {'6': ('c', "{V}['m23_ACORD PER GUANYAR_esc']"), '4': ('c', "{V}['m23_PSOE_esc']"),
                                               '2': ('c', "{V}['m23_UCIN_esc']"), '12': ('c', _ALZ), '21': ('c', "{V}['m23_esc']")}}
MANUAL['denia-municipales-23m'] = {
    'Compromís: 9 y 3 concejales, 12 de los 21': {'9': ('c', "{V}['m23_PSOE_esc']"), '3': ('c', "{V}['m23_ACORD PER GUANYAR_esc']"),
                                                  '12': ('c', _DEN), '21': ('c', "{V}['m23_esc']")},
    'con tres años de alcaldía': ('e', 'https://alicanteplaza.es/el-pspv-de-grimalt-tendra-la-alcaldia-de-denia-tres-anos-y-compromis-el-ultimo-de-legislatura'),
    'elegido alcalde con 12 votos': ('e', 'https://alicanteplaza.es/alicanteplaza/marina-alta/rafa-carrio-compromis-tiende-la-mano-a-la-oposicion-en-su-investidura-como-nuevo-alcalde-de-denia'),
    'Diez alcaldes y cinco partidos': ('e', 'https://es.wikipedia.org/wiki/Denia')}

# Tanda 17
_STZ_POD = "{V}['m23_ELKARREKIN PODEMOS - EZKER ANITZA / IU - BERDEAK E_esc']"
MANUAL['santurtzi-municipales-23m'] = {
    'EH Bildu, 6, y el PSE-EE': {'6': ('c', "{V}['m23_EH BILDU_esc']")},
    'Matanzas, que sacó 8 (los 6 de EH Bildu y los 2': {'8': ('c', "{V}['m23_EH BILDU_esc'] + " + _STZ_POD), '6': ('c', "{V}['m23_EH BILDU_esc']"),
                                                      '2': ('c', _STZ_POD)},
    'con los 7 votos de su grupo': {'7': ('c', "{V}['m23_EAJ-PNV_esc']")}}
MANUAL['puerto-del-rosario-municipales-23m'] = {
    'PSOE: 7 y 4 concejales, 11 de los 21': {'7': ('c', "{V}['m23_CCA_esc']"), '4': ('c', "{V}['m23_PSOE_esc']"),
                                            '11': ('c', "{V}['m23_CCA_esc'] + {V}['m23_PSOE_esc']"), '21': ('c', "{V}['m23_esc']")}}
MANUAL['puertollano-municipales-23m'] = {'con ocho alcaldes': ('e', 'https://es.wikipedia.org/wiki/Puertollano')}
MANUAL['portugalete-municipales-23m'] = {'Cinco alcaldes, todos': ('e', 'https://es.wikipedia.org/wiki/Portugalete')}

# Tanda 18
MANUAL['blanes-municipales-23m'] = {
    'alcalde con 11 votos: los 6 del PSC, los 3 de Junts': {
        '11': ('c', "{V}['m23_PSC-CP_esc'] + {V}['m23_CM_esc'] + {V}['m23_GRUP BLANES_esc'] + {V}['m23_BLANES, SÍ - ARA PL_esc']"),
        '6': ('c', "{V}['m23_PSC-CP_esc']"), '3': ('c', "{V}['m23_CM_esc']")}}
MANUAL['puerto-real-municipales-23m'] = {
    'investida con 9 votos: los 8 de su lista': {'9': ('c', "{V}['m23_PARA LA GENTE_esc'] + {V}['m23_ADELANTE ANDALUCÍA_esc']"),
                                                 '8': ('c', "{V}['m23_PARA LA GENTE_esc']")},
    'Barroso, alcalde con cuatro siglas': ('e', 'https://es.wikipedia.org/wiki/Puerto_Real')}
MANUAL['la-orotava-municipales-23m'] = {'Tres alcaldes desde 1979': ('e', 'https://es.wikipedia.org/wiki/La_Orotava')}
MANUAL['torre-pacheco-municipales-23m'] = {
    'el PITP, 6, y Vox, 4': {'6': ('c', "{V}['m23_PITP_esc']"), '4': ('c', "{V}['m23_VOX_esc']")},
    'a 1999 con cuatro siglas': ('e', 'https://es.wikipedia.org/wiki/Torre-Pacheco')}
MANUAL['el-vendrell-municipales-23m'] = {
    'con 11 votos: los 9 del PSC y los 2 del PP': {'11': ('c', "{V}['m23_PSC-CP_esc'] + {V}['m23_PP_esc']"), '9': ('c', "{V}['m23_PSC-CP_esc']"),
                                                   '2': ('c', "{V}['m23_PP_esc']")}}
MANUAL['igualada-municipales-23m'] = {'Poble Actiu-CUP (12,0 %, 3)': {'3': ('c', "{V}['m23_PA-CUP- AMUNT_esc']")}}

# Tanda 19
MANUAL['soria-municipales-23m'] = {
    'fue elegido alcalde con 11 votos': ('e', 'https://www.eldebate.com/espana/castilla-y-leon/20260428/soria-tiene-nuevo-alcalde-despues-dedazo-psoe-hecho-renunciar-11-concejales_411401.html'),
    'Diecinueve años de Carlos Martínez': ('e', 'https://es.wikipedia.org/wiki/Soria')}
MANUAL['llucmajor-municipales-23m'] = {
    'Fue elegida con 11 votos, la mayoría absoluta': {'11': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc'] + {V}['m23_ASI_esc']")}}
MANUAL['marratxi-municipales-23m'] = {
    'que tiene 4: juntos suman 12': {'4': ('c', "{V}['m23_VOX_esc']"), '12': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    'Nueve batles desde 1979': ('e', 'https://es.wikipedia.org/wiki/Marratx%C3%AD')}
MANUAL['ripollet-municipales-23m'] = {
    'de los 21 concejales; ERC, 2.': {'2': ('c', "{V}['m23_ERC - AM_esc']")}}
MANUAL['plasencia-municipales-23m'] = {
    'Quince años de Fernando Pizarro': ('e', 'https://www.juntaex.es/w/abel-bautista-asiste-a-la-toma-de-posesion-alcalde-plasencia')}
MANUAL['olot-municipales-23m'] = {
    'CiU y Junts, salvo doce años del PSC': ('e', 'https://es.wikipedia.org/wiki/Olot')}

# Tanda 20
MANUAL['arucas-municipales-23m'] = {
    'Nueva Canarias: 15 de los 21 concejales': {'15': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_PP_esc'] + {V}['m23_NC-FAC_esc']")}}
MANUAL['sant-adria-de-besos-municipales-23m'] = {'El PSC, salvo tres años': ('e', 'https://es.wikipedia.org/wiki/San_Adri%C3%A1n_de_Bes%C3%B3s')}

# Tanda 21
MANUAL['montcada-i-reixac-municipales-23m'] = {
    'Vivim Montcada i Reixac, 7 y 2': {'7': ('c', "{V}['m23_PSC-CP_esc']"), '2': ('c', "{V}['m23_VIVIMIR_esc']")}}
MANUAL['cambrils-municipales-23m'] = {
    'fue elegido alcalde con 11 votos': {'11': ('c', "{V}['m23_NMC_esc'] + {V}['m23_PSC-CP_esc'] + {V}['m23_PP_esc']")}}

# Tanda 22
MANUAL['galapagar-municipales-23m'] = {
    'PP y de Vox, 10 y': {'10': ('c', "{V}['m23_PP_esc']")}, 'Vox, 10 y 4, y Vox': {'4': ('c', "{V}['m23_VOX_esc']")}}
MANUAL['miranda-de-ebro-municipales-23m'] = {
    'reelegida con 13 votos': {'13': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_IU-PODEMOS_esc']")}, 'los 9 del PSOE y': {'9': ('c', "{V}['m23_PSOE_esc']")},
    'PSOE y los 4 de IU-Podemos': {'4': ('c', "{V}['m23_IU-PODEMOS_esc']")},
    'El PP votó a su candidato, 7': {'7': ('c', "{V}['m23_PP_esc']")}}
MANUAL['tortosa-municipales-23m'] = {
    'Los tres últimos eligieron alcalde': ('i', 'palabra: las tres listas citadas'),
    '1979); En Comú Podem, en 2 (2015 y 2016)': {'2': ('c', "{V}['gen_cuenta']['SUMAR']")},
    '2016); ERC, en 2 (abr. 2019 y nov. 2019)': {'2': ('c', "{V}['gen_cuenta']['ERC']")},
    'el PP, en 1 (1993)': {'1': ('c', "{V}['gen_cuenta']['PP']")}}
MANUAL['inca-municipales-23m'] = {
    'los votos de sus 10 concejales': {'10': ('c', "{V}['m23_PSIB-PSOE_esc']")}}
MANUAL['azuqueca-de-henares-municipales-23m'] = {
    'Unidas IU-Podemos: 9 y 2 concejales': {'9': ('c', "{V}['m23_PSOE_esc']"), '2': ('c', "{V}['m23_UNIDAS-IU-PODEMOS_esc']")}}

# Tanda 23
MANUAL['mazarron-municipales-23m'] = {'el PSOE, en 5, y Vox, en 2': {'5': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['cieza-municipales-23m'] = {
    'PP y de Vox, 9 y 3': {'9': ('c', "{V}['m23_PP_esc']")},
    'en Cieza seis veces seguidas': {'seis': ('c', "{V}['mun_cuenta']['PP']")},
    'secciones; el PSOE, en 4; Vox': {'1': ('c', "{V}['sec_gana_g26']['VOX']")},
    'hubo empate. Generales': {'1': ('c', "{V}['sec_gana_g26']['EMPATE']")}}
MANUAL['villena-municipales-23m'] = {
    'reelegido alcalde con 11 votos': {'11': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_ACUERDO PARA GANAR_esc']")}}
MANUAL['salt-municipales-23m'] = {
    'fue investida con 9 votos': ('e', 'https://www.infosalt.cat/cristina-alarcon-investida-com-a-nova-alcaldessa-de-salt/'),
    'Joan Martín (PSC) sacó 5': ('e', 'https://www.infosalt.cat/cristina-alarcon-investida-com-a-nova-alcaldessa-de-salt/'),
    'Sergi Fabri (Vox), 4': ('e', 'https://www.infosalt.cat/cristina-alarcon-investida-com-a-nova-alcaldessa-de-salt/'),
    'Àlex Sarrado (IpS-CUP), 2': ('e', 'https://www.infosalt.cat/cristina-alarcon-investida-com-a-nova-alcaldessa-de-salt/')}
MANUAL['san-roque-municipales-23m'] = {'en el 29N, el PP ganó en 10': {'10': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['aguimes-municipales-23m'] = {'Los cuatro alcaldes de Agüimes': ('e', 'https://es.wikipedia.org/wiki/Ag%C3%BCimes')}

# Tanda 24
MANUAL['aranda-de-duero-municipales-23m'] = {
    'alcalde con 9 votos: los 6': {'9': ('c', "{V}['m23_SA_esc'] + {V}['m23_PODEMOS-IU_esc'] + {V}['m23_CS_esc']")}}
MANUAL['castro-urdiales-municipales-23m'] = {'CastroVerde, 7 y 4, que': {'4': ('c', "{V}['m23_CASTROVERDE_esc']")}}
MANUAL['totana-municipales-23m'] = {'y Marcos Cano (Vox), 4.': {'4': ('c', "{V}['m23_VOX_esc']")}}
MANUAL['navalcarnero-municipales-23m'] = {
    'con el mismo alcalde de los ochenta': ('i', 'palabra: década, no cifra'),
    'el PSOE tiene 10 de 21.': {'21': ('c', "{V}['m23_esc']")}}
MANUAL['barbera-del-valles-municipales-23m'] = {
    'Ciutadana per Barberà) sacó 3.': ('e', 'https://www.bdv.cat/es/noticies/xavier-garces-trillo-investido-nuevo-alcalde-de-barbera-del-valles-0')}

MANUAL['aranda-de-duero-municipales-23m']['22 secciones; el PSOE, en 11.'] = {'11': ('c', "{V}['sec_gana_g26']['PSOE']")}
MANUAL['ames-municipales-23m'] = {'el PSOE, en 2 (abr. 2019': {'2': ('c', "{V}['gen_cuenta']['PSOE']")}}

# Tanda 25
MANUAL['manises-municipales-23m'] = {
    'PSOE) para los tres primeros años': ('e', 'https://www.manises.es/es/noticia/un-gobierno-progresista-para-mandato-20232027-manises'),
    'tras los tres años de Javier Mansilla': ('e', 'https://www.manises.es/es/noticia/un-gobierno-progresista-para-mandato-20232027-manises')}
MANUAL['ingenio-municipales-23m'] = {'Diez victorias seguidas del': {'Diez': ('c', "{V}['mun_cuenta']['PSOE']")}}
MANUAL['ciutadella-de-menorca-municipales-23m'] = {
    'censura de los tres, con 11 votos': {'tres': ('i', 'los tres partidos firmantes, no una cifra')},
    'Tres alcaldes en un mandato': ('e', 'https://www.menorca.info/menorca/local/2026/01/31/2560545/maria-jesus-bagur-nueva-alcaldesa-ciutadella.html')}

MANUAL['calafell-municipales-23m'] = {
    'reelegido con 11 votos: los 10': {'11': ('c', "{V}['m23_PSC-CP_esc'] + {V}['m23_CM_esc']")},
    'y En Comú Podem, en 2 (2015': {'2': ('c', "{V}['gen_cuenta']['SUMAR']")}}
MANUAL['manises-municipales-23m']['Podemos sumaron 11 de los 21'] = {
    '11': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_ACORD PER GUANYAR_esc'] + {V}['m23_PODEMOS - AV (PODEM)_esc']")}
MANUAL['sant-pere-de-ribes-municipales-23m'] = {
    'El PSC ganó en 16 de las 18 secciones': {'16': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['ingenio-municipales-23m']['de Fórum Drago, con 14 votos'] = ('e', 'https://rtvc.es/vanesa-martin-nueva-alcaldesa-de-ingenio/')
MANUAL['nijar-municipales-23m'] = {
    'alcalde con 11 votos: los de su': {'11': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    'El PP ganó en 8 de las 12 secciones; Vox': {'12': ('c', "{V}['secciones_g26']")},
    '%). El PP ganó en 8 de las': {'8': ('c', "{V}['sec_gana_g26']['PP']")},
    'y Vox, en 2 (abr. 2019': {'2': ('c', "{V}['gen_cuenta']['VOX']")}}
MANUAL['la-vall-d-uixo-municipales-23m'] = {
    'cargo con 12 votos: los 9': {'12': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_ACORD PER GUANYAR_esc'] + {V}['m23_EUPV - PODEM: UNIDAS_esc']")},
    'El PP ganó en 13 de las 23 secciones; el PSOE': {'23': ('c', "{V}['secciones_g26']")},
    '%). El PP ganó en 13 de las': {'13': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['ciutadella-de-menorca-municipales-23m']['tres, con 11 votos, hizo'] = {
    '11': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_PSM MXM_esc'] + {V}['m23_CIUTADELLA ENDAVANT_esc']")}
MANUAL['ciutadella-de-menorca-municipales-23m']['El PP ganó en 17 de las 18'] = {'17': ('c', "{V}['sec_gana_g26']['PP']")}
MANUAL['sitges-municipales-23m'] = {
    'en el 29N, el PSC ganó en 11': {'11': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'cargo con 11 votos: ERC': {'11': ('c', "{V}['m23_ERC - AM_esc'] + {V}['m23_SITGES-GI_esc'] + {V}['m23_VECPS - C_esc'] + {V}['m23_FETS PER SITGES_esc'] + {V}['m23_GS-AMUNT_esc']")},
    '(Junts) sacó 8, con los': {'8': ('c', "{V}['m23_CM_esc'] + {V}['m23_PSC-MARGALLÓ X SITGES-CP_esc']")},
    'El PSC ganó en 11 de las 16 secciones; el PP': {'16': ('c', "{V}['secciones_g26']")},
    '%). El PSC ganó en 11 de las': {'11': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'En Comú Podem, en 2 (2015 y 2016), y ERC': {'2': ('c', "{V}['gen_cuenta']['SUMAR']")}}
MANUAL['leioa-municipales-23m'] = {
    'el 29N, el PSE-EE ganó en 17': {'17': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'ganó en 17 de las 22 secciones; EH': {'22': ('c', "{V}['secciones_g26']")},
    'el PSE-EE, en 2 (2008 y 29N)': {'2': ('c', "{V}['gen_cuenta']['PSOE']")}}
MANUAL['xirivella-municipales-23m'] = {
    'suman 11 de los 21 concejales': {'11': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    'ganó en 12 de las 21 secciones; el PP': {'12': ('c', "{V}['sec_gana_g26']['PSOE']"), '21': ('c', "{V}['secciones_g26']")}}

MANUAL['carballo-municipales-23m'] = {
    'en octubre de 2025, tras 22 años': ('e', 'https://www.galiciapress.es/articulo/politica-galicia/2025-10-01/5450918-evencio-ferrero-bng-deja-alcaldia-carballo-22-anos-cargo-diputado-daniel-perez-sera-relevo'),
    'por tres listas distintas': ('e', 'https://es.wikipedia.org/wiki/Carballo_(La_Coru%C3%B1a)')}
MANUAL['xativa-municipales-23m'] = {'Veinte años de Alfonso Rus': ('e', 'https://es.wikipedia.org/wiki/J%C3%A1tiva')}
MANUAL['xabia-municipales-23m'] = {'Cuatro partidos en la alcaldía': ('e', 'https://es.wikipedia.org/wiki/J%C3%A1vea')}
MANUAL['culleredo-municipales-23m'] = {
    'durante 33 años': ('e', 'https://www.laopinioncoruna.es/gran-coruna/2017/10/25/julio-sacristan-abandona-alcaldia-33-24180471.html'),
    'Once victorias seguidas del': {'Once': ('c', "{V}['mun_cuenta']['PSOE']")}}

MANUAL['carballo-municipales-23m'].update({
    'en el 29N, el PP ganó en 25': {'25': ('c', "{V}['sec_gana_g26']['PP']")},
    '%). El PP ganó en 25': {'25': ('c', "{V}['sec_gana_g26']['PP']")}})
MANUAL['alcazar-de-san-juan-municipales-23m'] = {
    'en el 29N, el PP ganó en 15': {'15': ('c', "{V}['sec_gana_g26']['PP']")},
    'ganó en 15 de las 23': {'23': ('c', "{V}['secciones_g26']")}}
MANUAL['salou-municipales-23m'] = {
    'Salou-PSC ganó en 11 de las 12': {'12': ('c', "{V}['secciones']")},
    'más votada en 11 de las 12': {'12': ('c', "{V}['secciones']")}}
MANUAL['sesena-municipales-23m'] = {
    'en el 29N, Vox ganó en 6': {'6': ('c', "{V}['sec_gana_g26']['VOX']")},
    'Vox ganó en 6 de las 13': {'13': ('c', "{V}['secciones_g26']")}}
MANUAL['arcos-de-la-frontera-municipales-23m'] = {
    'el PP sacó 11': {'11': ('c', "{V}['m23_dif_votos']")},
    'con 11 votos menos': {'11': ('c', "{V}['m23_dif_votos']")}}
MANUAL['xativa-municipales-23m'].update({
    'en el 29N, el PP ganó en 12': {'12': ('c', "{V}['sec_gana_g26']['PP']")},
    '%). El PP ganó en 12': {'12': ('c', "{V}['sec_gana_g26']['PP']")}})
MANUAL['xabia-municipales-23m'].update({
    'en el 29N, el PP ganó en 11': {'11': ('c', "{V}['sec_gana_g26']['PP']")},
    'ganó en 11 de las 12 secciones; el PSOE': {'12': ('c', "{V}['secciones_g26']")}})
MANUAL['coria-del-rio-municipales-23m'] = {'en el 29N, el PSOE ganó en 13': {'13': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['culleredo-municipales-23m'].update({
    'en el 29N, el PP ganó en 16': {'16': ('c', "{V}['sec_gana_g26']['PP']")},
    'ganó en 16 de las 20 secciones; el PSOE': {'20': ('c', "{V}['secciones_g26']")}})

MANUAL['xabia-municipales-23m']['en 13; la UCD, en 2'] = {'2': ('c', "{V}['gen_cuenta']['UCD']")}
MANUAL['sesena-municipales-23m']['fue elegido alcalde con 13 votos'] = ('e', 'https://ayto-sesena.org/esta-manana-en-la-casa-de-la-cultura-de-sesena-se-celebraba-el-pleno-ordinario-en-el-que-ha-quedado-constituido-el-ayuntamiento-de-sesena-para-los-proximos-4-anos/')
MANUAL['arcos-de-la-frontera-municipales-23m']['con 12 de los 21 votos'] = {'12': ('c', "{V}['m23_PP_esc'] + {V}['m23_AI-PRO_esc']")}

MANUAL['vinaros-municipales-23m'] = {
    'Los tres partidos suman': {'tres': ('i', 'los tres partidos de la moción, no una cifra')},
    'Cuatro partidos en la alcaldía': ('e', 'https://es.wikipedia.org/wiki/Vinaroz')}
MANUAL['puerto-de-la-cruz-municipales-23m'] = {
    'Marcos Brito, tres veces': ('e', 'https://es.wikipedia.org/wiki/Puerto_de_la_Cruz'),
    'Marcos Brito, tres veces alcalde': ('e', 'https://es.wikipedia.org/wiki/Puerto_de_la_Cruz')}
MANUAL['hellin-municipales-23m'] = {'Solo se presentaron tres listas': {'tres': ('c', "{V}['m23_n_listas']")}}

MANUAL['crevillent-municipales-23m'] = {'PP y Vox suman 11 de los 21': {'11': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']"), '21': ('c', "{V}['m23_esc']")}}
MANUAL['vinaros-municipales-23m']['Los tres partidos suman'] = {'tres': ('i', 'los tres partidos de la moción, no una cifra'), '11': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc'] + {V}['m23_P.V.I_esc']"), '21': ('c', "{V}['m23_esc']")}
MANUAL['valdepenas-municipales-23m'] = {
    'en el 29N, el PP ganó en 18': {'18': ('c', "{V}['sec_gana_g26']['PP']")},
    'PP y Vox suman 9': {'9': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    '%). El PP ganó en 18': {'18': ('c', "{V}['sec_gana_g26']['PP']")},
    'El PP ganó en 18 de las 21 secciones; el PSOE': {'21': ('c', "{V}['secciones_g26']")}}
MANUAL['carmona-municipales-23m'] = {'El PP ganó en 14 de las 23': {'23': ('c', "{V}['secciones_g26']")}}
MANUAL['san-pedro-del-pinatar-municipales-23m'] = {
    'en el 29N, en 18': {'18': ('c', "{V}['sec_gana_g26']['PP']")},
    '%). El PP ganó en 18': {'18': ('c', "{V}['sec_gana_g26']['PP']")},
    'El PP ganó en 18 de las 20': {'20': ('c', "{V}['secciones_g26']")}}
MANUAL['catarroja-municipales-23m'] = {'votado en Catarroja en 8': {'8': ('c', "{V}['gen_cuenta']['PSOE']")}, '; el PP, en 8, y Podemos': {'8': ('c', "{V}['gen_cuenta']['PP']")}}

MANUAL['pineda-de-mar-municipales-23m'] = {'%). El PSC ganó en las 14': {'14': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['durango-municipales-23m'] = {'en el 29N, Bildu ganó en 20': {'20': ('c', "{V}['sec_gana_g26']['BILDU']")}}
MANUAL['alaquas-municipales-23m'] = {
    'pero el PSOE ganó en 12': {'12': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'El PSOE ganó en 12 de las 21': {'21': ('c', "{V}['secciones_g26']")}}
MANUAL['la-oliva-municipales-23m'] = {
    'tras tres años en la oposición': ('e', 'https://rtvc.es/mapa-ayuntamientos-fuerteventura-2023/'),
    'suman 13 de los 21': {'13': ('c', "{V}['m23_CCA_esc'] + {V}['m23_PSOE_esc']"), '21': ('c', "{V}['m23_esc']")},
    'en el 29N, el PP ganó en 7': {'7': ('c', "{V}['sec_gana_g26']['PP']")},
    'la UCD, en 2 (1977': {'2': ('c', "{V}['gen_cuenta']['UCD']")},
    'el PSOE, en 2 (abr': {'2': ('c', "{V}['gen_cuenta']['PSOE']")},
    'Coalición Canaria, en 1 (1993': {'1': ('c', "{V}['gen_cuenta']['CC']")}}
MANUAL['mao-municipales-23m'] = {
    'en el 29N, el PSOE ganó en 11': {'11': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'Ara Maó: 12 de los 21': {'12': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_ARA MAÓ_esc']"), '21': ('c', "{V}['m23_esc']")},
    'El PSOE ganó en 11 de las 16': {'16': ('c', "{V}['secciones_g26']")}}
MANUAL['vicar-municipales-23m'] = {
    'desde finales de los noventa': {'noventa': ('i', 'década, no una cifra')},
    'Antonio Bonilla, desde los noventa': {'noventa': ('i', 'década, no una cifra')},
    'en el 29N, Vox ganó en 6': {'6': ('c', "{V}['sec_gana_g26']['VOX']")},
    'Vox ganó en 6 de las 13': {'13': ('c', "{V}['secciones_g26']")}}
MANUAL['san-andres-del-rabanedo-municipales-23m'] = {
    'en el 29N, el PSOE ganó en 10': {'10': ('c', "{V}['sec_gana_g26']['PSOE']")},
    '%). El PSOE ganó en 10': {'10': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'El PSOE ganó en 10 de las 19': {'19': ('c', "{V}['secciones_g26']")},
    'Rabanedo en 11': {'11': ('c', "{V}['gen_cuenta']['PSOE']")}}
MANUAL['puente-genil-municipales-23m'] = {
    'al PSOE; en el 29N, en 13': {'13': ('c', "{V}['sec_gana_g26']['PP']")},
    '%). El PP ganó en 13': {'13': ('c', "{V}['sec_gana_g26']['PP']")},
    'El PP ganó en 13 de las 22 secciones; el PSOE, en 7': {'22': ('c', "{V}['secciones_g26']")},
    'el PSOE, en 7; Vox, en 1': {'1': ('c', "{V}['sec_gana_g26']['VOX']")},
    'y en 1 hubo empate. Generales': {'1': ('c', "{V}['sec_gana_g26']['EMPATE']")}}
MANUAL['sant-antoni-de-portmany-municipales-23m'] = {'Sant Antoni de Portmany en 9': {'9': ('c', "{V}['gen_cuenta']['PP']")}}
MANUAL['sant-josep-de-sa-talaia-municipales-23m'] = {
    'otra vez en 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")},
    '%). El PP ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")},
    'El PP ganó en 8 de las 13 secciones; el PSOE, en 5. Generales': {'13': ('c', "{V}['secciones_g26']")},
    'Talaia en 10': {'10': ('c', "{V}['gen_cuenta']['PP']")}}

MANUAL['la-oliva-municipales-23m']['censales; el PP, en 1'] = {'1': ('c', "{V}['sec_gana_m23']['PP']")}
MANUAL['la-oliva-municipales-23m']['y el PSOE, en 1. Toca'] = {'1': ('c', "{V}['sec_gana_m23']['PSOE']")}
MANUAL['vicar-municipales-23m']['la UCD, en 2 (1977'] = {'2': ('c', "{V}['gen_cuenta']['UCD']")}

MANUAL['almassora-municipales-23m'] = {'alcaldía; en el 29N, en 9': {'9': ('c', "{V}['sec_gana_g26']['PP']")},
    '%). El PP ganó en 9': {'9': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['benicarlo-municipales-23m'] = {'El PSOE ganó en 10 de las 14': {'14': ('c', "{V}['secciones_g26']")}}
MANUAL['rota-municipales-23m'] = {'más votado en Rota en 8': {'8': ('c', "{V}['gen_cuenta']['PSOE']")}, '; el PP, en 8, y la UCD': {'8': ('c', "{V}['gen_cuenta']['PP']")}}
MANUAL['cartama-municipales-23m'] = {'el PP ganó en 11 y Vox': {'11': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['sueca-municipales-23m'] = {'El PSOE ganó en 9 de las 16': {'16': ('c', "{V}['secciones_g26']")}}
MANUAL['martorell-municipales-23m'] = {'%). El PSC ganó en las 15': {'15': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['mutxamel-municipales-23m'] = {'votado en Mutxamel en 8': {'8': ('c', "{V}['gen_cuenta']['PSOE']")}, '; el PP, en 8, y la UCD': {'8': ('c', "{V}['gen_cuenta']['PP']")}}
MANUAL['camas-municipales-23m'] = {'El PSOE ganó en 12 de las 19': {'19': ('c', "{V}['secciones_g26']")}}
MANUAL['premia-de-mar-municipales-23m'] = {
    'Mar en cinco de las seis municipales': {'cinco': ('c', "len([y for y in {V}['gana_mun'] if y <= '1999' and {V}['gana_mun'][y] == 'PSOE'])"),
                                             'seis': ('c', "len([y for y in {V}['gana_mun'] if y <= '1999'])")},
    'El PSC ganó en 14 de las 16': {'16': ('c', "{V}['secciones_g26']")}}

# ---- tanda 30
PJA_WIKI = 'https://es.wikipedia.org/wiki/Paracuellos_de_Jarama'
MANUAL['candelaria-municipales-23m'] = {
    'en el 29N, el PP ganó en 11': {'11': ('c', "{V}['sec_gana_g26']['PP']")},
    'Podemos (6,6 %, 1)': {'1': ('c', "{V}['m23_USP_esc']")},
    'otros tres alcaldes': ('i', 'alcaldes de ATI y CC según Wikipedia: Antonio Acacio Hernández, José Antonio López y Lorenzo Suárez')}
MANUAL['sant-vicenc-dels-horts-municipales-23m'] = {
    'Vox (8,6 %, 2)': {'2': ('c', "{V}['m23_VOX_esc']")},
    'En Comú Podem, en 4': {'4': ('c', "{V}['gen_cuenta']['SUMAR']")}}
MANUAL['redondela-municipales-23m'] = {
    'Gobierna con AER: 8': {'8': ('c', "{V}['m23_PSDEG-PSOE_esc'] + {V}['m23_AER_esc']")}}
MANUAL['sestao-municipales-23m'] = {
    'el PSE-EE ganó en 25': {'25': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'EH Bildu (24,3 %, 6)': {'6': ('c', "{V}['m23_EH BILDU_esc']")},
    'PSE-EE: 13 de los 21': {'13': ('c', "{V}['m23_EAJ-PNV_esc'] + {V}['m23_PSE-EE (PSOE)_esc']")}}
MANUAL['algemesi-municipales-23m'] = {
    'en el 29N, Vox ganó en 7': {'7': ('c', "{V}['sec_gana_g26']['VOX']")},
    'y Vox ganó en 7 secciones': {'7': ('c', "{V}['sec_gana_g26']['VOX']")},
    'secciones; Vox, en 7': {'7': ('c', "{V}['sec_gana_g26']['VOX']")},
    'Vox, 11 de los 21': {'11': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    'la UCD, en 1 (1979)': {'1': ('c', "{V}['gen_cuenta']['UCD']")}}
MANUAL['paiporta-municipales-23m'] = {
    'gobierno: 12 de los 21': {'12': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_ACORD PER GUANYAR_esc']")}}
MANUAL['calp-municipales-23m'] = {
    'Defendamos Calpe (9,1 %, 2)': {'2': ('c', "{V}['m23_DEFENDAMOS CALPE_esc']")},
    'secciones; el PSOE, en 3, y en': {'3': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['paracuellos-de-jarama-municipales-23m'] = {
    'pasó de 2 concejales a 11': {'2': ('e', PJA_WIKI), '11': ('c', "{V}['m23_PP_esc']")},
    'en 2019 había sacado 2': {'2': ('e', PJA_WIKI)},
    'Somos Más Madrid (9,5 %, 2)': {'2': ('c', "{V}['m23_SMM_esc']")},
    'Paracuellos (8,4 %, 2)': {'2': ('c', "{V}['m23_ICXP_esc']")},
    '%). El PP ganó en las 14': {'14': ('c', "{V}['sec_gana_g26']['PP']")},
    'la UCD, en 1 (1979)': {'1': ('c', "{V}['gen_cuenta']['UCD']")},
    'Ciudadanos, en 1 (abr': {'1': ('c', "{V}['gen_cuenta']['CS']")}}
MANUAL['alhaurin-el-grande-municipales-23m'] = {
    '100% Alhaurín': ('i', 'nombre de la lista'),
    '; el PSOE, en 1, y Vox': {'1': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'y Vox, en 1. Generales': {'1': ('c', "{V}['sec_gana_g26']['VOX']")},
    'y Vox, en 1 (nov': {'1': ('c', "{V}['gen_cuenta']['VOX']")}}
MANUAL['jumilla-municipales-23m'] = {
    'IU-Podemos (5,7 %, 1)': {'1': ('c', "{V}['m23_IU - PODEMOS - AV_esc']")},
    'El PP ganó en 17 de las 22': {'22': ('c', "{V}['secciones_g26']")}}

# ---- tanda 31
SJA_21_V = 'https://alicanteplaza.es/alicanteplaza/noticia18912'
MANUAL['la-pobla-de-vallbona-municipales-23m'] = {
    'Centrats en La Pobla (8,8 %, 2)': {'2': ('c', "{V}['m23_CELP_esc']")},
    '(CUPO) (7,9 %, 2)': {'2': ('c', "{V}['m23_C.U.PO._esc']")},
    'CUPO: 7 + 2 + 2, los 11': {'11': ('c', "{V}['m23_PP_esc'] + {V}['m23_CELP_esc'] + {V}['m23_C.U.PO._esc']")},
    'la UCD, en 2 (1977': {'2': ('c', "{V}['gen_cuenta']['UCD']")}}
MANUAL['lebrija-municipales-23m'] = {
    'El PP ganó en 12 de las 18': {'18': ('c', "{V}['secciones_g26']")}}
MANUAL['eibar-municipales-23m'] = {
    'el PNV (25,7 %, 6)': {'6': ('c', "{V}['m23_EAJ-PNV_esc']")},
    'coalición: 14 de los 21': {'14': ('c', "{V}['m23_PSE-EE (PSOE)_esc'] + {V}['m23_EAJ-PNV_esc']")},
    'ganó en 13 de las 23 secciones; EH': {'23': ('c', "{V}['secciones_g26']")}}
MANUAL['almunecar-municipales-23m'] = {
    'votado en Almuñécar en 8;': {'8': ('c', "{V}['gen_cuenta']['PSOE']")},
    '%). El PP ganó en 14 de las 15': {'14': ('c', "{V}['sec_gana_g26']['PP']"), '15': ('c', "{V}['secciones_g26']")}}
MANUAL['molins-de-rei-municipales-23m'] = {
    'Le sacó 9 votos': {'9': ('c', "{V}['g26_PSOE_votos'] - {V}['g26_ERC_votos']")},
    'ganó en 7 de las 12 secciones; ERC': {'12': ('c', "{V}['secciones_g26']")},
    'En Comú Podem, en 3': {'3': ('c', "{V}['gen_cuenta']['SUMAR']")}}
MANUAL['quart-de-poblet-municipales-23m'] = {
    'ganó en 19 de las 21 secciones; el PP': {'21': ('c', "{V}['secciones_g26']")}}
MANUAL['sant-joan-d-alacant-municipales-23m'] = {
    'El PP ganó en 9 de las 14 secciones de': {'14': ('c', "{V}['secciones']")},
    'en 9 de las 14 secciones censales': {'14': ('c', "{V}['secciones']")},
    "en el 29N, en las 14": {'14': ('c', "{V}['sec_gana_g26']['PP']")},
    'Compromís (8,2 %, 2)': {'2': ('c', "{V}['m23_ACORD PER GUANYAR_esc']")},
    'investido con 11 votos': {'11': ('e', SJA_21_V)}}
MANUAL['oliva-municipales-23m'] = {
    'en el 29N, el PP ganó en 10': {'10': ('c', "{V}['sec_gana_g26']['PP']")},
    'Independientes (8,3 %, 2)': {'2': ('c', "{V}['m23_UCIN_esc']")},
    'Independientes: 10 + 2, 12': {'2': ('c', "{V}['m23_UCIN_esc']"), '12': ('c', "{V}['m23_PRO OLIVA_esc'] + {V}['m23_UCIN_esc']")},
    'Independientes, en 1.': {'1': ('c', "{V}['sec_gana_m23']['UCIN']")},
    'ganó en 10 de las 18 secciones; el PSOE': {'18': ('c', "{V}['secciones_g26']")}}
MANUAL['coin-municipales-23m'] = {
    'Vox (6,2 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    'ganó en 12 de las 14 secciones; el PSOE': {'14': ('c', "{V}['secciones_g26']")},
    'y Vox, en 1. Generales': {'1': ('c', "{V}['sec_gana_g26']['VOX']")}}
MANUAL['sant-andreu-de-la-barca-municipales-23m'] = {
    'el PP (6,0 %, 1)': {'1': ('c', "{V}['m23_PP_esc']")},
    'En Comú Podem (5,1 %, 1)': {'1': ('c', "{V}['m23_ECPSAB-C_esc']")},
    'Podem: 10 + 1, 11 de 21': {'1': ('c', "{V}['m23_ECPSAB-C_esc']"), '11': ('c', "{V}['m23_FEM SANT ANDREU - AM_esc'] + {V}['m23_ECPSAB-C_esc']")},
    'ganó en 13 de las 14 secciones; el PP': {'14': ('c', "{V}['secciones_g26']")}}

# ---- tanda 32
PIE_WIKI_V = 'https://es.wikipedia.org/wiki/Pi%C3%A9lagos'
RIB_25_V = 'https://www.eldebate.com/espana/galicia/20251013/mariola-sampedro-elegida-alcaldesa-ribeira-coruna-prosperar-nueva-mocion-censura-galicia_344102.html'
NOV_WIKI_V = 'https://es.wikipedia.org/wiki/Novelda'
CAN_23_V = 'https://vigoe.es/comarcas/morrazo/cangas/araceli-gestido-logra-la-investidura-en-cangas-al-reunir-todos-los-votos-de-la-izquierda-en-el-pleno'
MANUAL['moron-de-la-frontera-municipales-23m'] = {
    'AMA-Morón (20,5 %, 5)': {'5': ('c', "{V}['m23_AMA-MORON_esc']")},
    'ganó en 15 de las 21 secciones; el PP': {'21': ('c', "{V}['secciones_g26']")}}
MANUAL['pielagos-municipales-23m'] = {
    'Vox (6,9 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    'el PRC (5,1 %, 1)': {'1': ('c', "{V}['m23_P.R.C._esc']")},
    'cuatro alcaldes': {'cuatro': ('e', PIE_WIKI_V)},
    '%). El PP ganó en las 15': {'15': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['ribeira-municipales-23m'] = {
    'en 20 de las 22 secciones de': {'22': ('c', "{V}['secciones']")},
    'en 20 de las 22 secciones censales': {'22': ('c', "{V}['secciones']")},
    'en el 29N, en las 22': {'22': ('c', "{V}['sec_gana_g26']['PP']")},
    'Independiente (21,0 %, 5)': {'5': ('c', "{V}['m23_PBBI_esc']")},
    'tres del PBBI': {'tres': ('e', RIB_25_V)}}
MANUAL['novelda-municipales-23m'] = {
    'Compromís (5,7 %, 1)': {'1': ('c', "{V}['m23_ACORD PER GUANYAR_esc']")},
    'en tres etapas': {'tres': ('e', NOV_WIKI_V)}}
MANUAL['ciempozuelos-municipales-23m'] = {
    'en el 29N, el PP ganó en 7': {'7': ('c', "{V}['sec_gana_g26']['PP']")},
    'ganó en 7 de las 11 secciones; el PSOE': {'11': ('c', "{V}['secciones_g26']")}}
MANUAL['onda-municipales-23m'] = {
    'ganó en 8 de las 14 secciones; el PSOE': {'14': ('c', "{V}['secciones_g26']")}}
MANUAL['cangas-municipales-23m'] = {
    'el PSdeG ganó en 9': {'9': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'La izquierda sumó 11': {'11': ('c', "{V}['m23_BNG_esc'] + {V}['m23_PSDEG-PSOE_esc'] + {V}['m23_AV_esc'] + {V}['m23_EU_esc']")},
    'con 11 votos': {'11': ('e', CAN_23_V)},
    'Esquerda Unida (5,0 %, 1)': {'1': ('c', "{V}['m23_EU_esc']")},
    'ganó en 9 de las 18 secciones; el PP': {'18': ('c', "{V}['secciones_g26']")},
    'la UCD, en 2 (1977': {'2': ('c', "{V}['gen_cuenta']['UCD']")}}
MANUAL['villarrobledo-municipales-23m'] = {
    'ganó en 12 de las 15 secciones; el PSOE': {'15': ('c', "{V}['secciones_g26']")}}
MANUAL['alboraia-municipales-23m'] = {
    'en 11 de las 14 secciones de': {'14': ('c', "{V}['secciones']")},
    'en 11 de las 14 secciones censales': {'14': ('c', "{V}['secciones']")},
    'el PP ganó en las 14': {'14': ('c', "{V}['sec_gana_g26']['PP']")},
    'el PP (29,1 %, 7)': {'7': ('c', "{V}['m23_PP_esc']")},
    'EUPV-Podem (5,8 %, 1)': {'1': ('c', "{V}['m23_EUPV - PODEM: UNIDAS_esc']")}}
MANUAL['caravaca-de-la-cruz-municipales-23m'] = {
    'ganó en 23 de las 26 secciones; el PSOE': {'26': ('c', "{V}['secciones_g26']")}}

# ---- tanda 33
TOR3_23_V = 'https://www.masvive.com/pdf/MasVive224p.pdf'
MANUAL['santa-perpetua-de-mogoda-municipales-23m'] = {
    'en 15 de las 16 secciones de': {'16': ('c', "{V}['secciones']")},
    'en 15 de las 16 secciones censales': {'16': ('c', "{V}['secciones']")},
    'el PSC ganó en las 16': {'16': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'el PSC (16,9 %, 4)': {'4': ('c', "{V}['m23_PSC-CP_esc']")},
    'Vox (6,6 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    'Ciudadanos (6,2 %, 1)': {'1': ('c', "{V}['m23_CS_esc']")}}
MANUAL['lliria-municipales-23m'] = {
    'y el PSOE, 5. Los dos': {'5': ('c', "{V}['m23_PSOE_esc']")},
    'Los dos suman 11': {'11': ('c', "{V}['m23_ACORD PER GUANYAR_esc'] + {V}['m23_PSOE_esc']")},
    'coalición: 6': {'6': ('c', "{V}['m23_ACORD PER GUANYAR_esc']")},
    'coalición: 6 + 5': {'5': ('c', "{V}['m23_PSOE_esc']")},
    '6 + 5, 11': {'11': ('c', "{V}['m23_ACORD PER GUANYAR_esc'] + {V}['m23_PSOE_esc']")},
    'ganó en 13 de las 17 secciones; el PSOE': {'17': ('c', "{V}['secciones_g26']")},
    'y Vox, en 2. Generales': {'2': ('c', "{V}['sec_gana_g26']['VOX']")}}
MANUAL['villanueva-de-la-serena-municipales-23m'] = {
    'ganó en 13 de las 19 secciones; el PSOE': {'19': ('c', "{V}['secciones_g26']")}}
MANUAL['tomares-municipales-23m'] = {
    'Vox (5,9 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    '%). El PP ganó en las 14': {'14': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['castellar-del-valles-municipales-23m'] = {
    'Ara Castellar (6,3 %, 1)': {'1': ('c', "{V}['m23_ARA PL_esc']")},
    'ganó en 9 de las 14 secciones; ERC': {'14': ('c', "{V}['secciones_g26']")},
    'Podemos y sus aliados, en 2': {'2': ('c', "{V}['gen_cuenta']['SUMAR']")}}
MANUAL['valls-municipales-23m'] = {
    'el PSC ganó en 9': {'9': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'y el PSC, en 1. Toca': {'1': ('c', "{V}['sec_gana_m23']['PSOE']")},
    'y ERC, en 4.': {'4': ('c', "{V}['gen_cuenta']['ERC']")}}
MANUAL['cullera-municipales-23m'] = {
    'ganó en 8 de las 15 secciones.': {'15': ('c', "{V}['secciones_g26']")},
    'ganó en 8 de las 15 secciones; el PP': {'15': ('c', "{V}['secciones_g26']")},
    'Vox (7,1 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")}}
MANUAL['adra-municipales-23m'] = {
    'PlataformADRA (9,6 %, 2)': {'2': ('c', "{V}['m23_PLATAFORMADRA_esc']")},
    'ganó en 11 de las 16 secciones; Vox': {'16': ('c', "{V}['secciones_g26']")}}
MANUAL['torrelodones-municipales-23m'] = {
    '9 + 4, 13': {'13': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    'tras doce años': {'doce': ('e', TOR3_23_V)}}

# ---- arreglo Los Realejos (entradilla 29N)
MANUAL.setdefault('los-realejos-municipales-23m', {})['ganó en 14 de las 25 secciones.'] = {'25': ('c', "{V}['secciones_g26']")}

# ---- tanda 34 (332-341)
AMN_WIKI = 'https://es.wikipedia.org/wiki/Almonte'
OLS_WIKI = 'https://es.wikipedia.org/wiki/Olesa_de_Montserrat'
CMB_25 = 'https://elespanol.com/quincemil/a-coruna/20250421/derecha-recupera-cambre-coruna-anos-union-intento-izquierdas/1003743721230_0.html'
MANUAL['almonte-municipales-23m'] = {
    'en el 29N, el PP ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")},
    'Almonte tuvo tres alcaldes en tres mandatos': {'tres': ('e', AMN_WIKI)},
    'el PP, en 1 (2023)': {'1': ('c', "{V}['gen_cuenta']['PP']")}}
MANUAL['olesa-de-montserrat-municipales-23m'] = {
    'Bloc Olesà-CUP (22,7 %, 6)': {'6': ('c', "{V}['m23_BO - AMUNT_esc']")},
    'En Comú Podem (7,2 %, 1)': {'1': ('c', "{V}['m23_OOECP - C_esc']")},
    'Ciudadanos (7,1 %, 1)': {'1': ('c', "{V}['m23_CS_esc']")},
    'en tres etapas': {'tres': ('e', OLS_WIKI)},
    '%). El PSC ganó en 10': {'10': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'ganó en 10 de las 12 secciones; ERC': {'12': ('c', "{V}['secciones_g26']")},
    'Podemos y sus aliados, en 2': {'2': ('c', "{V}['gen_cuenta']['SUMAR']")}}
MANUAL['cambre-municipales-23m'] = {
    'en el 29N, el PP ganó en 12': {'12': ('c', "{V}['sec_gana_g26']['PP']")},
    'Tres alcaldes en un mandato': {'Tres': ('e', CMB_25)},
    'ganó en 12 de las 15 secciones; el PSdeG': {'15': ('c', "{V}['secciones_g26']")}}
MANUAL['mejorada-del-campo-municipales-23m'] = {
    'Más Madrid (5,7 %, 1)': {'1': ('c', "{V}['m23_MM-VQ MEJORADA DEL CAMPO_esc']")}}
MANUAL['armilla-municipales-23m'] = {
    'en el 29N, el PP ganó en 10': {'10': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['altea-municipales-23m'] = {
    'en el 29N, el PP ganó en 10': {'10': ('c', "{V}['sec_gana_g26']['PP']")},
    '9 + 3, 12': {'12': ('c', "{V}['m23_g1_esc'] + {V}['m23_PSOE_esc']")},
    '%). El PP ganó en 10': {'10': ('c', "{V}['sec_gana_g26']['PP']")},
    'ganó en 10 de las 14 secciones; el PSOE': {'14': ('c', "{V}['secciones_g26']")}}
MANUAL['el-masnou-municipales-23m'] = {
    'en el 29N, el PSC ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'Fem Masnou (17,3 %, 4)': {'4': ('c', "{V}['m23_FMM_esc']")},
    'el PSC (16,8 %, 4)': {'4': ('c', "{V}['m23_PSC-CP_esc']")},
    'Junts (14,7 %, 4)': {'4': ('c', "{V}['m23_CM_esc']")},
    'ganó en 8 de las 14 secciones; ERC': {'14': ('c', "{V}['secciones_g26']")},
    'hubo empate. Generales': {'1': ('c', "{V}['sec_gana_g26']['EMPATE']")},
    'ERC, en 4; el PP, en 1': {'1': ('c', "{V}['sec_gana_g26']['PP']")},
    'Podemos y sus aliados, en 2': {'2': ('c', "{V}['gen_cuenta']['SUMAR']")}}
MANUAL['ibi-municipales-23m'] = {
    'Los dos últimos sumaron 11': {'11': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_ACORD PER GUANYAR_esc']")},
    'ganó en 16 de las 19 secciones; el PSOE': {'19': ('c', "{V}['secciones_g26']")}}
MANUAL['galdar-municipales-23m'] = {
    'Gran Canaria (6,0 %, 1)': {'1': ('c', "{V}['m23_UXGC_esc']")},
    'Coalición Canaria ganó en las 16': {'16': ('c', "{V}['sec_gana_g26']['CC']")},
    'En 2023 votó el 69,1': {'69,1': ('c', "{V}['m23_part']")},
    'Coalición Canaria, en 1 (29N)': {'1': ('c', "{V}['gen_cuenta']['CC']")}}
MANUAL['riba-roja-de-turia-municipales-23m'] = {
    'ganó en 10 de las 11 secciones de': {'11': ('c', "{V}['secciones']")},
    'en el 29N, el PP ganó en 11': {'11': ('c', "{V}['sec_gana_g26']['PP']")},
    'EUPV-Podem (5,7 %, 1)': {'1': ('c', "{V}['m23_EUPV - PODEM: UNIDAS_esc']")},
    'Compromís (5,7 %, 1)': {'5,7': ('c', "{V}['m23_ACORD PER GUANYAR_pct']"), '1': ('c', "{V}['m23_ACORD PER GUANYAR_esc']")},
    'en 10 de las 11 secciones censales': {'11': ('c', "{V}['secciones']")}}

# ---- tanda 35 (342-351; Galdakao aplazada)
PIL_WIKI = 'https://es.wikipedia.org/wiki/Pilar_de_la_Horadada'
ERA_WIKI = 'https://es.wikipedia.org/wiki/Erandio'
ALH_WIKI = 'https://es.wikipedia.org/wiki/Alhama_de_Murcia'
MANUAL['palafrugell-municipales-23m'] = {
    'En Comú Podem (9,2 %, 2)': {'2': ('c', "{V}['m23_PECP - C_esc']")},
    '9 + 2, 11': {'11': ('c', "{V}['m23_g1_esc'] + {V}['m23_SGDP - TE_esc']")},
    '%). El PSC ganó en las 11': {'11': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['pilar-de-la-horadada-municipales-23m'] = {
    'Ignacio Ramos, tres veces': {'tres': ('e', PIL_WIKI)},
    '%). El PP ganó en las 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['tacoronte-municipales-23m'] = {
    'Nueva Canarias (17,1 %, 4)': {'4': ('c', "{V}['m23_NC-FAC_esc']")},
    'Ciudadanos (5,4 %, 1)': {'1': ('c', "{V}['m23_CS_esc']")},
    'Vox (5,3 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    '5 + 4 + 3, 12': {'12': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_CCA_esc'] + {V}['m23_PP_esc']")},
    'Coalición Canaria, en 3, y': {'3': ('c', "{V}['sec_gana_m23']['CC']")},
    'hubo empate. Generales': {'1': ('c', "{V}['sec_gana_g26']['EMPATE']")},
    'el PP, en 5; Vox, en 1': {'1': ('c', "{V}['sec_gana_g26']['VOX']")},
    '7; Coalición Canaria, en 4;': {'4': ('c', "{V}['gen_cuenta']['CC']")},
    'en 4; el PP, en 4, y la UCD': {'4': ('c', "{V}['gen_cuenta']['PP']")}}
MANUAL['erandio-municipales-23m'] = {
    'Tres alcaldes del PNV': {'Tres': ('e', ERA_WIKI)},
    'ganó en 15 de las 20 secciones; EH Bildu': {'20': ('c', "{V}['secciones_g26']")},
    'EH Bildu, en 3, y el PNV': {'3': ('c', "{V}['sec_gana_g26']['BILDU']")}}
MANUAL['san-miguel-de-abona-municipales-23m'] = {
    'en el 29N, el PP ganó en 5': {'5': ('c', "{V}['sec_gana_g26']['PP']")},
    'hubo empate. Generales': {'1': ('c', "{V}['sec_gana_g26']['EMPATE']")},
    'Vox, en 3; el PSOE, en 1': {'1': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'la UCD, en 3 (1977': {'3': ('c', "{V}['gen_cuenta']['UCD']")}}
MANUAL['icod-de-los-vinos-municipales-23m'] = {
    '8 + 2, 10': {'10': ('c', "{V}['m23_g1_esc'] + {V}['m23_PSOE_esc']")},
    'en el 29N, el PP ganó en 17': {'17': ('c', "{V}['sec_gana_g26']['PP']")},
    'secciones; Vox, en 1, y': {'1': ('c', "{V}['sec_gana_g26']['VOX']")},
    'y el PSOE, en 1. Generales': {'1': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['los-barrios-municipales-23m'] = {
    'en el 29N, el PP ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")},
    'hubo empate. Generales': {'1': ('c', "{V}['sec_gana_g26']['EMPATE']")},
    'Vox, en 4; el PSOE, en 1': {'1': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['almansa-municipales-23m'] = {
    '%, pero el PSOE ganó en 9': {'9': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'el PSOE ganó en 9 de las 17 secciones.': {'17': ('c', "{V}['secciones_g26']")},
    'el PP, 10, e Izquierda': {'10': ('c', "{V}['m23_PP_esc']")},
    'el PP (41,5 %, 10)': {'10': ('c', "{V}['m23_PP_esc']")},
    '%). El PSOE ganó en 9': {'9': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'ganó en 9 de las 17 secciones; el PP, en 8. Generales': {'17': ('c', "{V}['secciones_g26']")}}
MANUAL['alhama-de-murcia-municipales-23m'] = {
    'cambiado de partido cinco veces': {'cinco': ('e', ALH_WIKI)},
    'el PSOE (34,6 %, 8)': {'8': ('c', "{V}['m23_PSOE_esc']")},
    'IU-Verdes (10,2 %, 2)': {'2': ('c', "{V}['m23_IUV_esc']")},
    'Vox (8,9 %, 2)': {'2': ('c', "{V}['m23_VOX_esc']")},
    '8 + 2 + 1, 11': {'2': ('c', "{V}['m23_VOX_esc']"), '11': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc'] + {V}['m23_ALHAM@UNA_esc']")},
    'censales; el PP, en 9': {'9': ('c', "{V}['sec_gana_m23']['PP']")},
    'ganó en 11 de las 18 secciones; el PSOE': {'18': ('c', "{V}['secciones_g26']")},
    'empataron a 8 concejales en': {'8': ('c', "{V}['m23_PP_esc']")}}

# ---- tanda 36 (352-361)
VSE_WIKI = 'https://es.wikipedia.org/wiki/Vila-seca'
MANUAL['martos-municipales-23m'] = {
    'el PP, 6, y Vox, 4': {'4': ('c', "{V}['m23_VOX_esc']")},
    'en las doce municipales': {'doce': ('c', "{V}['mun_cuenta']['PSOE']")},
    'ganó en 10 de las 14 secciones; el PSOE': {'14': ('c', "{V}['secciones_g26']")}}
MANUAL['moguer-municipales-23m'] = {
    'secciones; el PSOE, en 2, y Vox': {'2': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'ganó en 7 de las 10 secciones; el PSOE': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['mairena-del-alcor-municipales-23m'] = {
    'la UCD, en 1 (1977)': {'1': ('c', "{V}['gen_cuenta']['UCD']")},
    'ganó en 11 de las 16 secciones; el PSOE': {'16': ('c', "{V}['secciones_g26']")}}
MANUAL['teguise-municipales-23m'] = {
    'Vox sumaron 11': {'11': ('c', "{V}['m23_CCA_esc'] + {V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    'Primero Teguise (6,8 %, 1)': {'1': ('c', "{V}['m23_PTG_esc']")},
    'Vox (5,1 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    '7 + 3 + 1, 11': {'1': ('c', "{V}['m23_VOX_esc']"), '11': ('c', "{V}['m23_CCA_esc'] + {V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    '%). El PP ganó en 8 de las': {'8': ('c', "{V}['sec_gana_g26']['PP']")},
    'Coalición Canaria, en 2 (1993': {'2': ('c', "{V}['gen_cuenta']['CC']")},
    'sus aliados, en 1 (2015)': {'1': ('c', "{V}['gen_cuenta']['SUMAR']")}}
MANUAL['conil-de-la-frontera-municipales-23m'] = {
    'Siempre Conil sumaron 11': {'11': ('c', "{V}['m23_UA_esc'] + {V}['m23_PP_esc'] + {V}['m23_SIEMPRE_esc']")},
    '5 + 4 + 2, 11': {'11': ('c', "{V}['m23_UA_esc'] + {V}['m23_PP_esc'] + {V}['m23_SIEMPRE_esc']")},
    'ganó en 15 de las 16 secciones; el PSOE': {'16': ('c', "{V}['secciones_g26']")}}
MANUAL['vila-seca-municipales-23m'] = {
    'Cuarenta años de CiU': {'Cuarenta': ('e', VSE_WIKI)},
    'en el 29N, el PSC ganó en 12': {'12': ('c', "{V}['sec_gana_g26']['PSOE']")},
    '%). El PSC ganó en 12': {'12': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'Vila-seca en Comú (9,7 %, 2)': {'2': ('c', "{V}['m23_VSEC-ECP-C_esc']")},
    'el PP, en 1 (2011)': {'1': ('c', "{V}['gen_cuenta']['PP']")},
    'sus aliados, en 1 (2016)': {'1': ('c', "{V}['gen_cuenta']['SUMAR']")}}
MANUAL['las-gabias-municipales-23m'] = {
    'ganó en 12 de las 14 secciones; el PSOE': {'14': ('c', "{V}['secciones_g26']")},
    'secciones; el PSOE, en 1': {'1': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'y Vox, en 1. Generales': {'1': ('c', "{V}['sec_gana_g26']['VOX']")}}
MANUAL['marin-municipales-23m'] = {
    'y el BNG, 4. En el': {'4': ('c', "{V}['m23_BNG_esc']")},
    '%). El PP ganó en las 16': {'16': ('c', "{V}['sec_gana_g26']['PP']")},
    'la UCD, en 2 (1977': {'2': ('c', "{V}['gen_cuenta']['UCD']")}}
MANUAL['picassent-municipales-23m'] = {
    'ganó en 9 de las 14 secciones; el PSOE': {'14': ('c', "{V}['secciones_g26']")}}

# ---- tanda 37 (362-371)
AMP_25 = 'https://www.diaridetarragona.com/ebre/231988/adam-tomas-deu-anys-com-a-alcalde-d-amposta-i-amb-corda-per-a-mes-gh24231034.html'
BMJ_23 = 'https://www.ultimahora.es/noticias/elecciones-28m/2023/06/16/1958117/incluye-vox-gobierno-bormujos-sevilla-pese-necesitarlo.html'
LGD_23 = 'https://www.diariodevalladolid.es/valladolid/230617/28797/acuerdo-tres-bandas-pp-independientes-vox-entrega-avelino-alvarez-alcaldia-laguna.html'
ARE_23 = 'https://elnuevoarroyo.es/sarbelio-fernandez-afronta-su-segunda-legislatura-como-alcalde-con-el-compromiso-de-defender-los-intereses-de-arroyo/'
MANUAL['san-juan-de-aznalfarache-municipales-23m'] = {
    'en el 29N, el PSOE ganó en 14': {'14': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['amposta-municipales-23m'] = {
    'en el 29N, el PSC ganó en 12': {'12': ('c', "{V}['sec_gana_g26']['PSOE']")},
    '%). El PSC ganó en 12': {'12': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'encadena tres mayorías': {'tres': ('e', AMP_25)},
    'ERC, en 4, y la UCD': {'4': ('c', "{V}['gen_cuenta']['ERC']")}}
MANUAL['zarautz-municipales-23m'] = {
    'ganó en 13 de las 15 secciones': {'15': ('c', "{V}['secciones_g26']")}}
MANUAL['sant-feliu-de-guixols-municipales-23m'] = {
    'en el 29N, el PSC ganó en 11': {'11': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'Guíxols (6,1 %, 1)': {'1': ('c', "{V}['m23_MÉSSFG - SOMMESCAT_esc']")},
    'ganó en 11 de las 12 secciones; Junts': {'12': ('c', "{V}['secciones_g26']")},
    'CiU, en 2 (2000': {'2': ('c', "{V}['gen_cuenta']['JUNTS']")},
    'sus aliados, en 2 (2015': {'2': ('c', "{V}['gen_cuenta']['SUMAR']")}}
MANUAL['almoradi-municipales-23m'] = {
    'en el 29N, en 11': {'11': ('c', "{V}['sec_gana_g26']['PP']")},
    '%). El PP ganó en 11 de las': {'11': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['bormujos-municipales-23m'] = {
    'Derecho (5,9 %, 1)': {'1': ('c', "{V}['m23_BXD_esc']")},
    '9 + 2 + 1, 12': {'1': ('c', "{V}['m23_BXD_esc']"), '12': ('c', "{V}['m23_g1_esc'] + {V}['m23_VOX_esc'] + {V}['m23_BXD_esc']")},
    'programático de ocho puntos': {'ocho': ('e', BMJ_23)},
    'cambió seis veces': {'seis': ('i', 'cambios de lista más votada en la serie 1987-2023 que da la propia pieza: 1991, 2003, 2007, 2011, 2015 y 2023')},
    'ganó en 11 de las 13 secciones; el PSOE': {'13': ('c', "{V}['secciones_g26']")}}
MANUAL['laguna-de-duero-municipales-23m'] = {
    'el PSOE (25,1 %, 6)': {'6': ('c', "{V}['m23_PSOE_esc']")},
    'Vox (10,1 %, 2)': {'2': ('c', "{V}['m23_VOX_esc']")},
    'Duero (10,0 %, 2)': {'2': ('c', "{V}['m23_XLD_esc']")},
    'acuerdo a tres bandas': {'tres': ('e', LGD_23)},
    '6 + 3 + 2, 11': {'2': ('c', "{V}['m23_VOX_esc']"), '11': ('c', "{V}['m23_g1_esc'] + {V}['m23_IL_esc'] + {V}['m23_VOX_esc']")},
    'ganó en 11 de las 18 secciones; el PSOE': {'18': ('c', "{V}['secciones_g26']")}}
MANUAL['arroyo-de-la-encomienda-municipales-23m'] = {
    'el PSOE (12,9 %, 3)': {'3': ('c', "{V}['m23_PSOE_esc']")},
    'sacaron 3 cada uno': {'3': ('e', ARE_23)}}
MANUAL['ponteareas-municipales-23m'] = {
    'Común (6,6 %, 1)': {'1': ('c', "{V}['m23_PEC_esc']")},
    '7 + 4, 11': {'11': ('c', "{V}['m23_g1_esc'] + {V}['m23_ACIP_esc']")},
    'la UCD, en 2 (1977': {'2': ('c', "{V}['gen_cuenta']['UCD']")},
    'ganó en 10 de las 16 secciones; el PSdeG': {'16': ('c', "{V}['secciones_g26']")}}
MANUAL['aljaraque-municipales-23m'] = {
    'Con Andalucía (12,5 %, 3)': {'3': ('c', "{V}['m23_CON ANDALUCÍA_esc']")},
    '10 + 1, 11': {'11': ('c', "{V}['m23_g1_esc'] + {V}['m23_AHORA INDEPENDIENTES_esc']")}}

# ---- tanda 38 (372-381)
GIS_23 = 'https://diariodeavisos.elespanol.com/2023/06/cc-y-pp-acaban-con-28-anos-de-hegemonia-del-psoe-en-guia-de-isora/'
TCO_WIKI = 'https://es.wikipedia.org/wiki/Las_Torres_de_Cotillas'
MANUAL['guia-de-isora-municipales-23m'] = {
    'en el 29N, el PP ganó en 4': {'4': ('c', "{V}['sec_gana_g26']['PP']")},
    'y el PP, 4. En el 29N': {'4': ('c', "{V}['m23_PP_esc']")},
    'con 28 años': {'28': ('e', GIS_23)},
    '7 + 4, 11': {'7': ('c', "{V}['m23_CCA_esc']"), '4': ('c', "{V}['m23_PP_esc']"), '11': ('c', "{V}['m23_CCA_esc'] + {V}['m23_PP_esc']")},
    'ganó en 4 de las 10 secciones; Vox': {'10': ('c', "{V}['secciones_g26']")},
    'y el PSOE, en 3. Generales': {'3': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['las-torres-de-cotillas-municipales-23m'] = {
    '7 + 4, 11': {'11': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    'durante 14 años': {'14': ('e', TCO_WIKI)},
    '%). El PP ganó en 18 de las 20': {'18': ('c', "{V}['sec_gana_g26']['PP']"), '20': ('c', "{V}['secciones_g26']")}}
MANUAL['esparreguera-municipales-23m'] = {
    'Comú Podem (9,7 %, 2)': {'2': ('c', "{V}['m23_EECP - C_esc']")},
    'la CUP (9,3 %, 2)': {'2': ('c', "{V}['m23_CUP-AMUNT_esc']")},
    'Pacte Local (7,8 %, 2)': {'2': ('c', "{V}['m23_JPE- ARA PL_esc']")},
    'el PP (5,7 %, 1)': {'1': ('c', "{V}['m23_PP_esc']")},
    '8 + 3, 11': {'3': ('c', "{V}['m23_ERC - AM_esc']"), '11': ('c', "{V}['m23_g1_esc'] + {V}['m23_ERC - AM_esc']")},
    '%). El PSC ganó en las 11': {'11': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['aspe-municipales-23m'] = {
    'Ciudadanos (6,1 %, 1)': {'1': ('c', "{V}['m23_CS_esc']")}}
MANUAL['valle-de-egues-municipales-23m'] = {
    'el PSN (11,0 %, 3)': {'3': ('c', "{V}['m23_PSN-PSOE_esc']")},
    'el PP (6,8 %, 1)': {'1': ('c', "{V}['m23_PP_esc']")},
    'Zurekin (6,2 %, 1)': {'1': ('c', "{V}['m23_CONTIGO-ZUREKIN_esc']")},
    'cinco menos que la mayoría': {'cinco': ('c', "{V}['m23_may'] - {V}['m23_g1_esc']")},
    'la UCD, en 2 (1977': {'2': ('c', "{V}['gen_cuenta']['UCD']")}}
MANUAL['barbate-municipales-23m'] = {
    '8 + 4, 12': {'12': ('c', "{V}['m23_g1_esc'] + {V}['m23_PP_esc']")},
    'ganó en 9 de las 16 secciones; el PSOE': {'16': ('c', "{V}['secciones_g26']")}}
MANUAL['alfafar-municipales-23m'] = {
    'ganó en 10 de las 17 secciones; el PP': {'17': ('c', "{V}['secciones_g26']")}}
MANUAL['torrox-municipales-23m'] = {
    'ganó en 7 de las 8 secciones de': {'8': ('c', "{V}['secciones']")},
    'en 7 de las 8 secciones censales': {'8': ('c', "{V}['secciones']")}}
MANUAL['arrasate-municipales-23m'] = {
    'el PSE-EE, en 1, y': {'1': ('c', "{V}['sec_gana_m23']['PSOE']")},
    '10 + 1, 11': {'11': ('c', "{V}['m23_g1_esc'] + {V}['m23_ELKARREKIN PODEMOS-EZKER ANITZA/IU-ALIANZA VERDE_esc']")},
    'ganó en 14 de las 18 secciones; el PSE-EE': {'18': ('c', "{V}['secciones_g26']")}}
MANUAL['moncada-municipales-23m'] = {
    'en el 29N, el PP ganó en 12': {'12': ('c', "{V}['sec_gana_g26']['PP']")},
    '7 + 4, 11': {'11': ('c', "{V}['m23_g1_esc'] + {V}['m23_ACORD PER GUANYAR_esc']")},
    'ganó en 12 de las 17 secciones; el PSOE': {'17': ('c', "{V}['secciones_g26']")}}

MANUAL['carcaixent-municipales-23m'] = {
    'mayo de 2023; en el 29N, en 10': {'10': ('c', "{V}['sec_gana_g26']['PP']")},
    'el PSOE (16,1 %, 4)': {'4': ('c', "{V}['m23_PSOE_esc']")},
    'y Compromís y el PSOE, 4 cada uno': {'4': ('c', "{V}['m23_ACORD PER GUANYAR_esc']")},
    '%). El PP ganó en 10 de las 15': {'10': ('c', "{V}['sec_gana_g26']['PP']"), '15': ('c', "{V}['secciones_g26']")}}
MANUAL['ayamonte-municipales-23m'] = {
    '%). El PP ganó en 8 de las 14': {'14': ('c', "{V}['secciones_g26']")}}
MANUAL['alcudia-municipales-23m'] = {
    'mayo de 2023; en el 29N, en 10': {'10': ('c', "{V}['sec_gana_g26']['PP']")},
    'per Alcúdia (9,5 %, 2)': {'2': ('c', "{V}['m23_UPERA_esc']")},
    'Unidas Podemos (6,5 %, 1)': {'1': ('c', "{V}['m23_EUIB - UNIDAS PODEMOS_esc']")},
    '7 + 3 + 2, 12': {'2': ('c', "{V}['m23_UPERA_esc']"), '12': ('c', "{V}['m23_g1_esc'] + {V}['m23_VOX_esc'] + {V}['m23_UPERA_esc']")},
    '%). El PP ganó en 10 de las 11': {'10': ('c', "{V}['sec_gana_g26']['PP']"), '11': ('c', "{V}['secciones_g26']")}}
MANUAL['maracena-municipales-23m'] = {
    'Quiero Maracena (9,3 %, 2)': {'2': ('c', "{V}['m23_QM_esc']")},
    '6 + 2 + 2 + 1, 11': {'6': ('c', "{V}['m23_PP_esc']"),
                          '11': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc'] + {V}['m23_QM_esc'] + {V}['m23_MC23_esc']")},
    '(7 + 3 + 1)': {'7': ('c', "{V}['m23_PSOE-A_esc']")},
    'y el PP, en 2 (2011': {'2': ('c', "{V}['gen_cuenta']['PP']")},
    '%). El PP ganó en 8 de las 14': {'14': ('c', "{V}['secciones_g26']")}}
MANUAL['montilla-municipales-23m'] = {
    'en el 29N, el PP ganó en 11': {'11': ('c', "{V}['sec_gana_g26']['PP']")},
    'y el PP, en 2 (2011': {'2': ('c', "{V}['gen_cuenta']['PP']")},
    '%). El PP ganó en 11 de las 18': {'18': ('c', "{V}['secciones_g26']")}}
MANUAL['guimar-municipales-23m'] = {
    'en el 29N, el PSOE ganó en 9': {'9': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'el PSOE (20,0 %, 5)': {'5': ('c', "{V}['m23_PSOE_esc']")},
    'NC-FAC (5,2 %, 1)': {'1': ('c', "{V}['m23_NC-FAC_esc']")},
    '5 + 5 + 1, 11': {'11': ('c', "{V}['m23_CCA_esc'] + {V}['m23_PSOE_esc'] + {V}['m23_USP_esc']")},
    'ganó en 9 de las 15 secciones': {'15': ('c', "{V}['secciones_g26']")}}
MANUAL['castrillon-municipales-23m'] = {
    'el PSOE (22,0 %, 5)': {'5': ('c', "{V}['m23_PSOE_esc']")},
    'los 2 de Vox, 11': {'2': ('c', "{V}['m23_VOX_esc']"), '11': ('c', "{V}['m23_g1_esc'] + {V}['m23_VOX_esc']")},
    '%). El PP ganó en 10 de las 17': {'17': ('c', "{V}['secciones_g26']")}}
MANUAL['pajara-municipales-23m'] = {
    'el PP (8,0 %, 2)': {'2': ('c', "{V}['m23_PP_esc']")},
    '8 + 6, 14': {'14': ('c', "{V}['m23_g1_esc'] + {V}['m23_CCA_esc']")},
    'ganó en 9 de las 10 secciones': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['pucol-municipales-23m'] = {
    '12 secciones; el PSOE, en 6': {'6': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'ganó en 6 de las 12 secciones': {'12': ('c', "{V}['secciones_g26']")}}
MANUAL['burlada-municipales-23m'] = {
    'EH Bildu ganó en 10 de las 13': {'13': ('c', "{V}['secciones']")},
    'el PSN ganó en 13 de 14': {'13': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'cinco menos que la mayoría': {'cinco': ('c', "{V}['m23_may'] - {V}['m23_g1_esc']")},
    'en 10 de las 13 secciones censales': {'13': ('c', "{V}['secciones']")},
    'la UCD, en 2 (1977': {'2': ('c', "{V}['gen_cuenta']['UCD']")},
    'y Podemos y sus aliados, en 2': {'2': ('c', "{V}['gen_cuenta']['SUMAR']")}}

TIA_WIKI = 'https://es.wikipedia.org/wiki/T%C3%ADas_(Las_Palmas)'
ARL_WIKI = 'https://es.wikipedia.org/wiki/Alcal%C3%A1_la_Real'
MANUAL['tias-municipales-23m'] = {
    'y Vox (5,2 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    '10 + 1, 11': {'11': ('c', "{V}['m23_g1_esc'] + {V}['m23_USP_esc']")},
    'el PP ganó en 6 de 9': {'6': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['nerja-municipales-23m'] = {
    '%). El PP ganó en las 10 secciones': {'10': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['priego-de-cordoba-municipales-23m'] = {
    'y IU (6,2 %, 1)': {'1': ('c', "{V}['m23_IU ANDALUCIA_esc']")},
    '%). El PP ganó en 16 de las 17': {'17': ('c', "{V}['secciones_g26']")}}
MANUAL['la-union-municipales-23m'] = {
    'el PSOE, otros 9': {'9': ('c', "{V}['m23_PSOE_esc']")},
    'el PSOE (34,9 %, 9)': {'9': ('c', "{V}['m23_PSOE_esc']")},
    'empataron a 9 concejales, y': {'9': ('c', "{V}['m23_PSOE_esc']")},
    '9 + 2, 11': {'11': ('c', "{V}['m23_g1_esc'] + {V}['m23_VOX_esc']")},
    '%). El PP ganó en 8 de las 15': {'8': ('c', "{V}['sec_gana_g26']['PP']"), '15': ('c', "{V}['secciones_g26']")},
    'en 5; Vox, en 1': {'1': ('c', "{V}['sec_gana_g26']['VOX']")}}
MANUAL['l-alfas-del-pi-municipales-23m'] = {
    'en el 29N, el PP ganó en 5': {'5': ('c', "{V}['sec_gana_g26']['PP']")},
    '%). El PP ganó en 5 de las 8': {'8': ('c', "{V}['secciones_g26']")}}
MANUAL['cartaya-municipales-23m'] = {
    'en el 29N, el PP ganó en 10': {'10': ('c', "{V}['sec_gana_g26']['PP']")},
    '8 + 3, 11': {'11': ('c', "{V}['m23_g1_esc'] + {V}['m23_ICAR_esc']")}}
MANUAL['isla-cristina-municipales-23m'] = {
    '7 + 4, 11': {'11': ('c', "{V}['m23_g1_esc'] + {V}['m23_ANDALUCÍA POR SI_esc']")},
    '%). El PP ganó en 8 de las 12': {'12': ('c', "{V}['secciones_g26']")}}
MANUAL['manlleu-municipales-23m'] = {
    'en el 29N, el PSC ganó en 11': {'11': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'el PSC (17,1 %, 4)': {'4': ('c', "{V}['m23_PSC-CP_esc']")},
    'Pacte Local (7,5 %, 2)': {'2': ('c', "{V}['m23_AGM - ARA PL_esc']")},
    'con el PSC (8 + 4)': {'4': ('c', "{V}['m23_PSC-CP_esc']")},
    'con ERC: 8 + 4, 12': {'4': ('c', "{V}['m23_ERC - AM_esc']"), '12': ('c', "{V}['m23_g1_esc'] + {V}['m23_ERC - AM_esc']")},
    '%). El PSC ganó en 11 de las 12': {'12': ('c', "{V}['secciones_g26']")}}
MANUAL['alcala-la-real-municipales-23m'] = {
    'y Vox (5,3 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    'con siete alcaldes': {'siete': ('e', ARL_WIKI)},
    'Cuarenta años del PSOE': {'Cuarenta': ('e', ARL_WIKI)}}
MANUAL['mogan-municipales-23m'] = {
    'el PSOE (9,6 %, 2)': {'2': ('c', "{V}['m23_PSOE_esc']")},
    '%). El PP ganó en las 11 secciones': {'11': ('c', "{V}['sec_gana_g26']['PP']")},
    'CDS, en 2 (1986': {'2': ('c', "{V}['gen_cuenta']['CDS']")}}

MANUAL['san-martin-de-la-vega-municipales-23m'] = {
    'en el 29N, el PP ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")},
    '%). El PP ganó en 8 de las 11': {'8': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['atarfe-municipales-23m'] = {
    'Gente (12,2 %, 2)': {'2': ('c', "{V}['m23_PARA LA GENTE_esc']")},
    'y Vox (10,5 %, 2)': {'2': ('c', "{V}['m23_VOX_esc']")},
    '7 + 2, 9': {'9': ('c', "{V}['m23_g1_esc'] + {V}['m23_PARA LA GENTE_esc']")},
    'censales; el PP, en 6': {'6': ('c', "{V}['sec_gana_m23']['PP']")}}
MANUAL['requena-municipales-23m'] = {
    'el PP, otros 8': {'8': ('c', "{V}['m23_PP_esc']")},
    'el PP (34,8 %, 8)': {'8': ('c', "{V}['m23_PP_esc']")},
    'Aldeas: 8': {'8': ('c', "{V}['m23_PP_esc']")},
    '8 + 3, 11': {'11': ('c', "{V}['m23_PP_esc'] + {V}['m23_PRYA_esc']")},
    'con 11 votos': {'11': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_PRYA_esc']")}}
MANUAL['o-porrino-municipales-23m'] = {
    '%). El PP ganó en 8 de las 14': {'14': ('c', "{V}['secciones_g26']")}}
MANUAL['banyoles-municipales-23m'] = {
    'pero ganó en solo 3': {'3': ('c', "{V}['sec_gana_g26']['ERC']")}}
MANUAL['algete-municipales-23m'] = {
    'Independientes (10,1 %, 2)': {'2': ('c', "{V}['m23_UCIN_esc']")},
    'Domingo: 7 + 2': {'2': ('c', "{V}['m23_UCIN_esc']")},
    'en 6 de las 9': {'9': ('c', "{V}['secciones']")},
    'Santo Domingo (8,9 %, 2)': {'2': ('c', "{V}['m23_USD_esc']")},
    '+ 2 + 2': {'2': ('c', "{V}['m23_USD_esc']")},
    '2 + 2, 11': {'11': ('c', "{V}['m23_g1_esc'] + {V}['m23_UCIN_esc'] + {V}['m23_USD_esc']")}}
MANUAL['vilassar-de-mar-municipales-23m'] = {
    'el PSC (14,7 %, 3)': {'3': ('c', "{V}['m23_PSC-CP_esc']")},
    'Babord (3': {'3': ('c', "{V}['m23_PSC-CP_esc']")},
    'ERC (11,7 %, 3)': {'3': ('c', "{V}['m23_ERC - VDMFUTUR - AM_esc']")},
    '(3 + 3': {'3': ('c', "{V}['m23_ERC - VDMFUTUR - AM_esc']")},
    '+ 5, 11': {'11': ('c', "{V}['m23_PSC-CP_esc'] + {V}['m23_ERC - VDMFUTUR - AM_esc'] + {V}['m23_BABORD_esc']")},
    'Junts, en 1': {'1': ('c', "{V}['sec_gana_g26']['JUNTS']")}}
MANUAL['calella-municipales-23m'] = {
    'ERC (16,6 %, 3)': {'3': ('c', "{V}['m23_ERC - AM_esc']")},
    'Podem (7,6 %, 1)': {'1': ('c', "{V}['m23_CECP - C_esc']")},
    'el PSC (15,0 %, 3)': {'3': ('c', "{V}['m23_PSC-CP_esc']")},
    'el PP (7,0 %, 1)': {'1': ('c', "{V}['m23_PP_esc']")},
    'la CUP (6,1 %, 1)': {'1': ('c', "{V}['m23_CUP-AMUNT_esc']")},
    'el PSC: 6 + 3': {'3': ('c', "{V}['m23_PSC-CP_esc']")},
    '6 + 3, 9': {'9': ('c', "{V}['m23_g1_esc'] + {V}['m23_PSC-CP_esc']")},
    'El PSC ganó en las 9': {'9': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['huercal-overa-municipales-23m'] = {
    '%). El PP ganó en 9 de las 10': {'10': ('c', "{V}['secciones_g26']")},
    'votado en Huércal-Overa en 8': {'8': ('c', "{V}['gen_cuenta']['PSOE']")}}
MANUAL['les-franqueses-del-valles-municipales-23m'] = {
    '+ 2, 12': {'12': ('c', "{V}['m23_PSC-CP_esc'] + {V}['m23_ERC+LFI - AM_esc'] + {V}['m23_SPLF - C_esc']")},
    'aliados, en 2': {'2': ('c', "{V}['gen_cuenta']['SUMAR']")}}
MANUAL['sant-just-desvern-municipales-23m'] = {
    'Pacte Local (10,0 %, 2)': {'2': ('c', "{V}['m23_ESJD - ARA PL_esc']")},
    'pero ganó en solo 2': {'2': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'Junts (9,9 %, 2)': {'2': ('c', "{V}['m23_CM_esc']")},
    'Comú Podem (8,4 %, 1)': {'1': ('c', "{V}['m23_SJECP - C_esc']")},
    'el PP (7,3 %, 1)': {'1': ('c', "{V}['m23_PP_esc']")},
    'la CUP (7,2 %, 1)': {'1': ('c', "{V}['m23_CUP-AMUNT_esc']")},
    'Vox (5,4 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    'Podem: 8 + 1': {'1': ('c', "{V}['m23_SJECP - C_esc']")},
    '+ 1, 9': {'9': ('c', "{V}['m23_g1_esc'] + {V}['m23_SJECP - C_esc']")},
    '%). El PP ganó en 5 de las 10': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['vera-municipales-23m'] = {
    '%). El PP ganó en 7 de las 10': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['los-llanos-de-aridane-municipales-23m'] = {
    'en el 29N, el PP ganó en 12': {'12': ('c', "{V}['sec_gana_g26']['PP']")},
    'el PP, otros 9': {'9': ('c', "{V}['m23_PP_esc']")},
    '(35,8 %, 9)': {'9': ('c', "{V}['m23_PP_esc']")}}
MANUAL['baza-municipales-23m'] = {
    'IU-Para la Gente (6,6 %, 1)': {'1': ('c', "{V}['m23_PARA LA GENTE_esc']")},
    'en el 29N, el PP ganó en 11': {'11': ('c', "{V}['sec_gana_g26']['PP']")},
    'el PP, otros 9': {'9': ('c', "{V}['m23_PP_esc']")},
    '(40,0 %, 9)': {'9': ('c', "{V}['m23_PP_esc']")},
    'Vox (6,3 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    'Baza (5,3 %, 1)': {'1': ('c', "{V}['m23_IAG_esc']")},
    'con 11 votos': {'11': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc'] + {V}['m23_IAG_esc']")},
    'los 9 del PP': {'9': ('c', "{V}['m23_PP_esc']")},
    'secciones; Vox, en 2': {'2': ('c', "{V}['sec_gana_g26']['VOX']")},
    'y el PSOE, en 2': {'2': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['benicassim-municipales-23m'] = {
    'el PSOE (17,6 %, 3)': {'3': ('c', "{V}['m23_PSOE_esc']")},
    '%). El PP ganó en las 11': {'11': ('c', "{V}['sec_gana_g26']['PP']")},
    'el PSOE, en 2': {'2': ('c', "{V}['gen_cuenta']['PSOE']")}}
MANUAL['silla-municipales-23m'] = {
    '%). El PSOE ganó en 6 de las 12': {'12': ('c', "{V}['secciones_g26']")}}
MANUAL['la-zubia-municipales-23m'] = {
    'Gente (11,3 %, 2)': {'2': ('c', "{V}['m23_PARA LA GENTE_esc']")},
    'Vox (10,5 %, 2)': {'2': ('c', "{V}['m23_VOX_esc']")},
    '7 + 2, 9': {'9': ('c', "{V}['m23_g1_esc'] + {V}['m23_PARA LA GENTE_esc']")},
    'en el 29N, el PP ganó en 10': {'10': ('c', "{V}['sec_gana_g26']['PP']")},
    '%). El PP ganó en 10 de las 11': {'10': ('c', "{V}['sec_gana_g26']['PP']"), '11': ('c', "{V}['secciones_g26']")}}
MDC_GOB = ('https://www.valladolidplural.com/articulo/provincia/el-gobierno-municipal-de-medina-del-campo-se-constituye-con-un-acuerdo-tripartito-entre-'
           'pp-medina-primero-y-vox/20230717165528041044.html')
ROS_26 = 'https://en.ara.cat/politics/silvia-ripoll-junts-new-mayor-of-roses_25_5767798.html'
MANUAL['palma-del-rio-municipales-23m'] = {
    '%). El PSOE ganó en 8 de las 15': {'15': ('c', "{V}['secciones_g26']")}}
MANUAL['archena-municipales-23m'] = {
    'IU-Verdes (5,1 %, 1)': {'1': ('c', "{V}['m23_IU-V-RM_esc']")},
    '%). El PP ganó en las 11': {'11': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['calatayud-municipales-23m'] = {
    'Ciudadanos (5,3 %, 1)': {'1': ('c', "{V}['m23_CS-TÚ ARAGÓN_esc']")},
    '%). El PP ganó en 11 de las 14': {'14': ('c', "{V}['secciones_g26']")}}
MANUAL['medina-del-campo-municipales-23m'] = {
    'gobierno de los tres': {'tres': ('e', MDC_GOB)},
    'Primero (12,0 %, 2)': {'2': ('c', "{V}['m23_M1º-TV_esc']")},
    'Vox (8,6 %, 2)': {'2': ('c', "{V}['m23_VOX_esc']")},
    'con 14 votos': {'14': ('c', "{V}['m23_g1_esc'] + {V}['m23_M1º-TV_esc'] + {V}['m23_VOX_esc']")},
    '%). El PP ganó en 11 de las 14': {'14': ('c', "{V}['secciones_g26']")}}
MANUAL['callosa-de-segura-municipales-23m'] = {
    'en el 29N, en 9': {'9': ('c', "{V}['sec_gana_g26']['PP']")},
    'EUPV-Podem (7,7 %, 1)': {'1': ('c', "{V}['m23_EUPV - PODEM: UNIDAS_esc']")},
    '%). El PP ganó en 9 de las 11': {'9': ('c', "{V}['sec_gana_g26']['PP']"), '11': ('c', "{V}['secciones_g26']")},
    'secciones; Vox, en 1': {'1': ('c', "{V}['sec_gana_g26']['VOX']")},
    'y el PSOE, en 1': {'1': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'la UCD, en 1': {'1': ('c', "{V}['gen_cuenta']['UCD']")},
    'y Vox, en 1 (nov': {'1': ('c', "{V}['gen_cuenta']['VOX']")},
    'con 11 votos': {'11': ('e', 'https://www.esdiario.com/comunidad-valenciana/alicante/260625/191606/juan-antonio-franco-recupera-alcaldia-callosa-segura-pp-prosperar-mocion-censura-pspv.html')}}
MANUAL['roses-municipales-23m'] = {
    'el PSC, otros 4': {'4': ('c', "{V}['m23_PSC-CP_esc']")},
    'el PSC (21,7 %, 4)': {'4': ('c', "{V}['m23_PSC-CP_esc']")},
    'de Roses (9,6 %, 2)': {'2': ('c', "{V}['m23_GDPR-TE_esc']")},
    'Vox (8,5 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    'el PP (8,0 %, 1)': {'1': ('c', "{V}['m23_PP_esc']")},
    'alcaldía: 4': {'4': ('c', "{V}['m23_PSC-CP_esc']")},
    '+ 3 + 2': {'2': ('c', "{V}['m23_GDPR-TE_esc']")},
    '+ 2, 9 de los 17': {'9': ('c', "{V}['m23_PSC-CP_esc'] + {V}['m23_CM_esc'] + {V}['m23_GDPR-TE_esc']")},
    '%). El PSC ganó en 10 de las 11': {'11': ('c', "{V}['secciones_g26']")},
    'y ERC, en 1 (nov': {'1': ('c', "{V}['gen_cuenta']['ERC']")},
    'el PP, en 1 (2016)': {'1': ('c', "{V}['gen_cuenta']['PP']")},
    'Ciudadanos, en 1 (2015)': {'1': ('c', "{V}['gen_cuenta']['CS']")}}
MANUAL['sant-quirze-del-valles-municipales-23m'] = {
    'pero ERC ganó en 7': {'7': ('c', "{V}['sec_gana_g26']['ERC']")},
    'Som Sant Quirze (8,0 %, 2)': {'2': ('c', "{V}['m23_SOM SQV - ARA PL_esc']")},
    'Vox (7,8 %, 2)': {'2': ('c', "{V}['m23_VOX_esc']")},
    'Comú (6,7 %, 1)': {'1': ('c', "{V}['m23_SQVEC - C_esc']")},
    'el PP (6,4 %, 1)': {'1': ('c', "{V}['m23_PP_esc']")},
    '%). ERC ganó en 7 de las 12': {'12': ('c', "{V}['secciones_g26']")},
    'en 3; Junts, en 1': {'1': ('c', "{V}['sec_gana_g26']['JUNTS']")},
    'y el PP, en 1. Generales': {'1': ('c', "{V}['sec_gana_g26']['PP']")},
    'en Sant Quirze en 5': {'5': ('c', "{V}['gen_cuenta']['PSOE']")},
    'CiU, en 5': {'5': ('c', "{V}['gen_cuenta']['JUNTS']")}}
MANUAL['hernani-municipales-23m'] = {
    'Podemos-IU (10,5 %, 2)': {'2': ('c', "{V}['m23_ELKARREKIN PODEMOS-EZKER ANITZA/IU-ALIANZA VERDE_esc']")},
    '%). EH Bildu ganó en las 16': {'16': ('c', "{V}['sec_gana_g26']['BILDU']")}}
MANUAL['tolosa-municipales-23m'] = {
    'alcaldía; en el 29N, ganó en 14': {'14': ('c', "{V}['sec_gana_g26']['BILDU']")},
    'en 10 de las 14': {'14': ('c', "{V}['secciones']")},
    'Bildu, en 5': {'5': ('c', "{V}['gen_cuenta']['BILDU']")}}
MANUAL['lalin-municipales-23m'] = {
    '%). El PP ganó en las 13': {'13': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['chipiona-municipales-23m'] = {
    'Vox (10,8 %, 2)': {'2': ('c', "{V}['m23_VOX_esc']")}}
MANUAL['malgrat-de-mar-municipales-23m'] = {
    'Malgrat ens Mou (15,4 %, 3)': {'3': ('c', "{V}['m23_MEM - ARA PL_esc']")},
    'la CUP (8,3 %, 1)': {'1': ('c', "{V}['m23_C.U.P-AMUNT_esc']")},
    'CiU y Junts, en 5': {'5': ('c', "{V}['gen_cuenta']['JUNTS']")}}
MANUAL['baranain-municipales-23m'] = {
    'el PSN (19,9 %, 4)': {'4': ('c', "{V}['m23_PSN-PSOE_esc']")},
    'Geroa Bai (8,4 %, 1)': {'1': ('c', "{V}['m23_GBAI_esc']")},
    'el PP (6,9 %, 1)': {'1': ('c', "{V}['m23_PP_esc']")}}
MANUAL['a-estrada-municipales-23m'] = {
    '%). El PP ganó en las 18': {'18': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['cabra-municipales-23m'] = {
    'Egabrense (14,3 %, 3)': {'3': ('c', "{V}['m23_UVEGA_esc']")},
    '%). El PP ganó en 13 de las 15': {'15': ('c', "{V}['secciones_g26']")}}
MANUAL['l-eliana-municipales-23m'] = {
    "l'Eliana (6,1 %, 1)": {'1': ('c', "{V}['m23_ACORD PER GUANYAR_esc']")},
    'Compromís: 8': {'8': ('c', "{V}['m23_g1_esc']")},
    '8 + 1, 9 de los 17': {'1': ('c', "{V}['m23_ACORD PER GUANYAR_esc']"), '9': ('c', "{V}['m23_g1_esc'] + {V}['m23_ACORD PER GUANYAR_esc']")},
    'El PSPV ganó en 6 de las 10': {'10': ('c', "{V}['secciones']")},
    'más votada en 6 de las 10': {'10': ('c', "{V}['secciones']")}}
MANUAL['albolote-municipales-23m'] = {
    'IU-Para la Gente (10,2 %, 2)': {'2': ('c', "{V}['m23_PARA LA GENTE_esc']")},
    'Acude (9,5 %, 2)': {'2': ('c', "{V}['m23_ACUDE_esc']")}}
MANUAL['amorebieta-etxano-municipales-23m'] = {
    'Podemos-IU (5,2 %, 1)': {'1': ('c', "{V}['m23_PODEMOS, EZKER ANITZA / IU, EQUO BERDEAK, ALIANZA_esc']")}}

MANUAL['guardamar-del-segura-municipales-23m'] = {
    'EUPV (5,5 %, 1)': {'1': ('c', "{V}['m23_EUPV: ENDAVANT_esc']")}}
MANUAL['arahal-municipales-23m'] = {
    'y el PSOE, en 1. Toca': {'1': ('c', "{V}['sec_gana_m23']['PSOE']")},
    '6 + 3, 9 de 17': {'9': ('c', "{V}['m23_PSOE-A_esc'] + {V}['m23_PP_esc']")}}
MANUAL['lasarte-oria-municipales-23m'] = {
    'el PP (5,7 %, 1)': {'1': ('c', "{V}['m23_PP_esc']")},
    '(Txintxarri): 7': {'7': ('c', "{V}['m23_g1_esc']")},
    '7 + 3, 10 de los 17': {'10': ('c', "{V}['m23_g1_esc'] + {V}['m23_EAJ-PNV_esc']")}}
MANUAL['felanitx-municipales-23m'] = {
    'El Pi (10,3 %, 2)': {'2': ('c', "{V}['m23_EL PI_esc']")},
    'El Pi: 8 + 2, 10': {'2': ('c', "{V}['m23_EL PI_esc']"), '10': ('c', "{V}['m23_g1_esc'] + {V}['m23_EL PI_esc']")},
    '%). El PP ganó en 9 de las 11': {'11': ('c', "{V}['secciones_g26']")},
    'y Vox, en 1. Generales': {'1': ('c', "{V}['sec_gana_g26']['VOX']")}}
MANUAL['el-viso-del-alcor-municipales-23m'] = {
    'el PP (12,3 %, 2)': {'2': ('c', "{V}['m23_PP_esc']")},
    '%). El PP ganó en 8 de las 12': {'12': ('c', "{V}['secciones_g26']")},
    'la UCD, en 1 (1979)': {'1': ('c', "{V}['gen_cuenta']['UCD']")}}
MANUAL['tarrega-municipales-23m'] = {
    '+ 1, 9 de los 17': {'9': ('c', "{V}['m23_ERC - AM_esc'] + {V}['m23_CUP-AMUNT_esc'] + {V}['m23_PSC-CP_esc']")},
    'alcaldía: 8 + 3, 11': {'8': ('c', "{V}['m23_CM_esc']"), '11': ('c', "{V}['m23_CM_esc'] + {V}['m23_CUP-AMUNT_esc']")}}
MANUAL['yaiza-municipales-23m'] = {
    'Yaiza Siempre (9,8 %, 2)': {'2': ('c', "{V}['m23_YAS_esc']")},
    'Coalición Canaria, en 2 (1993': {'2': ('c', "{V}['gen_cuenta']['CC']")}}
MANUAL['marchena-municipales-23m'] = {
    'Vox (7,7 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    'Con Andalucía (6,7 %, 1)': {'1': ('c', "{V}['m23_CON ANDALUCIA_esc']")},
    '%). El PP ganó en 7 de las 12': {'12': ('c', "{V}['secciones_g26']")}}
MANUAL['la-nucia-municipales-23m'] = {
    'PSPV (13,2 %, 2)': {'2': ('c', "{V}['m23_PSOE_esc']")},
    '%). El PP ganó en las 7': {'7': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['monforte-de-lemos-municipales-23m'] = {
    '%). El PP ganó en las 14': {'14': ('c', "{V}['sec_gana_g26']['PP']")}}

MOA_23 = 'https://www.vigoe.es/comarcas/morrazo/moana/el-bng-de-ledicia-santos-se-alza-con-la-mayoria-absoluta-en-moana/'
MANUAL['utebo-municipales-23m'] = {
    'Aragón (10,9 %, 2)': {'2': ('c', "{V}['m23_FIA_esc']")},
    'IU (9,8 %, 2)': {'2': ('c', "{V}['m23_IU_esc']")},
    'Local: 7 + 2, 9': {'2': ('c', "{V}['m23_VOX_esc']"), '9': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")}}
MANUAL['moana-municipales-23m'] = {
    'tres más que en 2019': {'tres': ('e', MOA_23)},
    '%). El PP ganó en 13 de las 15': {'15': ('c', "{V}['secciones_g26']")}}
MANUAL['palamos-municipales-23m'] = {
    'Junts (15,7 %, 3)': {'3': ('c', "{V}['m23_CM_esc']")},
    'Vox (5,1 %, 1)': {'1': ('c', "{V}['m23_VOX_esc']")},
    'y Som-hi per Palamós, en 1. Toca': {'1': ('c', "{V}['sec_gana_m23']['SOM-HI - TE']")},
    'y ERC, en 4.': {'4': ('c', "{V}['gen_cuenta']['ERC']")},
    'el PSC y Junts, 3 cada uno': {'3': ('c', "{V}['m23_CM_esc']")}}
MANUAL['tordera-municipales-23m'] = {
    'Més Tordera (9,2 %, 2)': {'2': ('c', "{V}['m23_MT -IDC_esc']")},
    '+ 3 + 2, 10 de los 17': {'2': ('c', "{V}['m23_MT -IDC_esc']"), '10': ('c', "{V}['m23_CM_esc'] + {V}['m23_PSC-CP_esc'] + {V}['m23_MT -IDC_esc']")},
    'y ERC, en 2 (abr': {'2': ('c', "{V}['gen_cuenta']['ERC']")}}
MANUAL['cardedeu-municipales-23m'] = {
    'Junts (18,1 %, 4)': {'4': ('c', "{V}['m23_CM_esc']")},
    '5 + 1 + 4, 10': {'4': ('c', "{V}['m23_CM_esc']"), '10': ('c', "{V}['m23_PSC-CP_esc'] + {V}['m23_F.I.C._esc'] + {V}['m23_CM_esc']")},
    'ERC y Junts, 4 cada uno': {'4': ('c', "{V}['m23_CM_esc']")}}
MANUAL['sant-celoni-municipales-23m'] = {
    '6 + 3, 9 de los 17': {'9': ('c', "{V}['m23_PSC-CP_esc'] + {V}['m23_ATSC - AMUNT_esc']")},
    'y ERC, en 1. Generales': {'1': ('c', "{V}['sec_gana_g26']['ERC']")},
    'CiU y Junts, en 6': {'6': ('c', "{V}['gen_cuenta']['JUNTS']")}}
MANUAL['boiro-municipales-23m'] = {
    'con el 41,8 %, y ganó': {'41,8': ('c', "{V}['g26_g1_pct']")},
    'en Boiro, con el 41,8 %': {'41,8': ('c', "{V}['g26_g1_pct']")},
    'El PSdeG ganó en 14 de las 15': {'15': ('c', "{V}['secciones']")},
    'más votada en 14 de las 15': {'15': ('c', "{V}['secciones']")}}
MANUAL['teo-municipales-23m'] = {
    'el BNG (15,2 %, 3)': {'3': ('c', "{V}['m23_B.N.G._esc']")},
    '%). El PP ganó en las 13': {'13': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['guadix-municipales-23m'] = {
    'Gana Guadix (7,8 %, 1)': {'1': ('c', "{V}['m23_AGX_esc']")},
    'IU-Para la Gente (5,3 %, 1)': {'1': ('c', "{V}['m23_PARA LA GENTE_esc']")},
    '%). El PP ganó en 8 de las 15': {'15': ('c', "{V}['secciones_g26']")}}

CLD_23 = 'https://naciodigital.cat/granollers/politica/erc-i-junts-signen-un-acord-de-govern-a-caldes-de-montbui-pel-proxim-mandat.html'
MANUAL['caldes-de-montbui-municipales-23m'] = {
    'votado, pero ERC ganó en 5': {'5': ('c', "{V}['sec_gana_g26']['ERC']")},
    '(de 9 a 7 concejales)': {'9': ('e', CLD_23)},
    'Junts: 7 + 2 = 9 de los': {'9': ('c', "{V}['m23_ERC - AM_esc'] + {V}['m23_CM_esc']")}}
MANUAL['parets-del-valles-municipales-23m'] = {
    'el PSC (30,9 %, 7)': {'7': ('c', "{V}['m23_PSC-CP_esc']")}}
MANUAL['villaquilambre-municipales-23m'] = {
    'con 5 + 3 + 1 = 9 de los': {'5': ('c', "{V}['m23_PSOE_esc']"), '1': ('c', "{V}['m23_PODEMOS-IU_esc']"),
                                 '9': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_U.P.L._esc'] + {V}['m23_PODEMOS-IU_esc']")},
    'el PSOE (26,0 %, 5)': {'5': ('c', "{V}['m23_PSOE_esc']")}}
MANUAL['santa-brigida-municipales-23m'] = {
    'con 5 + 3 + 2 = 10 de los': {'5': ('c', "{V}['m23_ANDO_esc']"),
                                  '10': ('c', "{V}['m23_ANDO_esc'] + {V}['m23_PSOE_esc'] + {V}['m23_UXGC_esc']")},
    'con 10 votos frente a los 5': {'10': ('c', "{V}['m23_ANDO_esc'] + {V}['m23_PSOE_esc'] + {V}['m23_UXGC_esc']"),
                                    '5': ('c', "{V}['m23_PP_esc']")},
    'Ando Sataute (25,4 %, 5)': {'5': ('c', "{V}['m23_ANDO_esc']")}}
MANUAL['chiva-municipales-23m'] = {
    'en el 29N ganó en 6 de las': {'6': ('c', "{V}['sec_gana_g26']['PP']")},
    'El PP ganó en 6 de las 12': {'6': ('c', "{V}['sec_gana_g26']['PP']")},
    '+ 2 + 2 = 9 votos': {'9': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_COMPROMIS_esc'] + {V}['m23_ACTIVA CHIVA_esc'] + {V}['m23_ADUC_esc']")},
    '+ 1 + 1 = 8 (PP': {'8': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc'] + {V}['m23_VINCHI_esc']")}}

MANUAL['tarifa-municipales-23m'] = {
    'Nuevos Aires Tarifa: 7 + 2 = 9': {'9': ('c', "{V}['m23_PP_esc'] + {V}['m23_NAT_esc']")},
    'el PP (34,4 %, 7)': {'7': ('c', "{V}['m23_PP_esc']")}}
MANUAL['el-astillero-municipales-23m'] = {
    'el PSOE ganó en 9': {'9': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['baena-municipales-23m'] = {
    'ha ganado las 11 municipales': {'11': ('c', "{V}['mun_cuenta']['PSOE']")},
    'IU, 3, y Vox, 2. En': {'2': ('c', "{V}['m23_VOX_esc']")},
    'concejales, 2 menos de la mayoría': {'2': ('c', "{V}['m23_may'] - {V}['m23_g1_esc']")}}
MANUAL['tavernes-de-la-valldigna-municipales-23m'] = {
    'el PSPV ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PSOE']")},
    'se quedó a 1 de la mayoría': {'1': ('c', "{V}['m23_may'] - {V}['m23_g1_esc']")},
    '+ 3 + 1 = 9 de los 17': {'9': ('c', "{V}['m23_PSOE_esc'] + {V}['m23_ACORD PER GUANYAR_esc'] + {V}['m23_EUPV: ENDAVANT_esc']")}}
MANUAL['sanxenxo-municipales-23m'] = {
    'ha ganado 10 de las 12 municipales': {'10': ('c', "{V}['mun_cuenta']['PP']"), '12': ('c', "{V}['n_mun']")},
    'El PP, en 10 de 12': {'10': ('c', "{V}['mun_cuenta']['PP']"), '12': ('c', "{V}['n_mun']")}}
MANUAL['mungia-municipales-23m'] = {
    'concejales, 1 menos de la mayoría': {'1': ('c', "{V}['m23_may'] - {V}['m23_g1_esc']")},
    'secciones; el PP, en 2': {'2': ('c', "{V}['sec_gana_g26']['PP']")},
    'el PNV, en 1, y en': {'1': ('c', "{V}['sec_gana_g26']['PNV']")}}
MANUAL['piera-municipales-23m'] = {
    'Som Piera y Vox, 2 cada uno': {'2': ('c', "{V}['m23_VOX_esc']")},
    'en 6 de las 9 secciones censales': {'9': ('c', "{V}['secciones']")}}
MANUAL['torredembarra-municipales-23m'] = {
    '+ 5 + 2 = 13 de los': {'13': ('c', "{V}['m23_ERC - AM_esc'] + {V}['m23_PSC-CP_esc'] + {V}['m23_CM_esc']")}}


MANUAL['el-rosario-municipales-23m'] = {'en el 29N, el PP ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['laudio-municipales-23m'] = {
    'Omnia; en el 29N ganó en 7': {'7': ('c', "{V}['sec_gana_g26']['BILDU']")},
    'el PSE-EE ganó en 6 secciones': {'6': ('c', "{V}['sec_gana_g26']['PSOE']")},
    '%). EH Bildu ganó en 7 de las': {'7': ('c', "{V}['sec_gana_g26']['BILDU']")},
    'al PNV y 1 concejal más': {'1': ('c', "{V}['m23_g1_esc'] - {V}['m23_g2_esc']")},
    'Omnia: 7 + 3 = 10 de los': {'10': ('c', "{V}['m23_g1_esc'] + {V}['m23_OMNIA_esc']")}}
MANUAL['cubelles-municipales-23m'] = {
    'Cubellenca-11': {'11': ('i', 'nombre de la lista: Unitat Cubellenca-11')},
    'ganó en 8 de las 10 secciones de Cubelles': {'10': ('c', "{V}['secciones']")},
    'en 8 de las 10 secciones censales': {'10': ('c', "{V}['secciones']")}}
MANUAL['guadarrama-municipales-23m'] = {
    'ha ganado 9 de las 12 municipales': {'9': ('c', "{V}['mun_cuenta']['PP']"), '12': ('c', "{V}['n_mun']")},
    'El PP, en 9 de 12': {'9': ('c', "{V}['mun_cuenta']['PP']"), '12': ('c', "{V}['n_mun']")}}
MANUAL['puerto-lumbreras-municipales-23m'] = {
    'con 8 + 1 = 9 votos': {'9': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc']")},
    'María Rosa García sacó 8': {'8': ('c', "{V}['m23_PSOE_esc']")}}
MANUAL['balaguer-municipales-23m'] = {'en el 29N ganó en 7': {'7': ('c', "{V}['sec_gana_g26']['PSOE']")}, '%). El PSC ganó en 7 de las': {'7': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['albal-municipales-23m'] = {'la alcaldía tras 20 años': {'20': ('e', 'https://valenciaplaza.com/fin-de-la-era-socialista-en-albal')}, '6 + 2 + 1 = 9 e hicieron': {'9': ('c', "{V}['m23_PP_esc'] + {V}['m23_AVANT - DECIDIX_esc'] + {V}['m23_VOX_esc']")}}

MANUAL['massamagrell-municipales-23m'] = {'en el 29N, el PP ganó en 5': {'5': ('c', "{V}['sec_gana_g26']['PP']")}, '%). El PP ganó en 5 de las 8 secciones': {'5': ('c', "{V}['sec_gana_g26']['PP']"), '8': ('c', "{V}['secciones_g26']")}, '6 + 2 + 1 = 9': {'6': ('c', "{V}['m23_PP_esc']")}}
MANUAL['manzanares-municipales-23m'] = {'en el 29N, el PP ganó en 12': {'12': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PSOE, en 11 de 12': {'12': ('c', "{V}['n_mun']")}, '%). El PP ganó en 12 de las 16': {'16': ('c', "{V}['secciones_g26']")}}
MANUAL['berga-municipales-23m'] = {'en el 29N, el PSC ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'El PSC ganó en 8 de las 13': {'8': ('c', "{V}['sec_gana_g26']['PSOE']"), '13': ('c', "{V}['secciones_g26']")}, '3 menos de la mayoría': {'3': ('c', "{V}['m23_may'] - {V}['m23_g1_esc']")}, 'con ERC: 6 + 2 = 8': {'2': ('c', "{V}['m23_ERC - AM_esc']"), '8': ('c', "{V}['m23_g1_esc'] + {V}['m23_ERC - AM_esc']")}}
MANUAL['pollenca-municipales-23m'] = {'en el 29N ganó en 5': {'5': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'PSIB-PSOE ganó en 5 de las 8 secciones; el PP': {'5': ('c', "{V}['sec_gana_g26']['PSOE']"), '8': ('c', "{V}['secciones_g26']")}, 'alcalde con 6 + 4 = 10': {'4': ('c', "{V}['m23_MÉS_esc']"), '10': ('c', "{V}['m23_g1_esc'] + {V}['m23_MÉS_esc']")}}
MANUAL['sada-municipales-23m'] = {'votación 7 + 1 = 8 votos': {'1': ('c', "{V}['m23_B.N.G._esc']"), '8': ('c', "{V}['m23_g1_esc'] + {V}['m23_B.N.G._esc']")}, 'BNG, a 1 de la mayoría': {'1': ('c', "{V}['m23_may'] - {V}['m23_g1_esc'] - {V}['m23_B.N.G._esc']")}}
MANUAL['navalmoral-de-la-mata-municipales-23m'] = {'el 29N volvió a ganar en 9': {'9': ('c', "{V}['sec_gana_g26']['PP']")}, 'con 7 + 2 = 9 votos': {'2': ('c', "{V}['m23_VOX_esc']"), '9': ('c', "{V}['m23_g1_esc'] + {V}['m23_VOX_esc']")}, '%). El PP ganó en 9 de las 12 secciones; el PSOE': {'9': ('c', "{V}['sec_gana_g26']['PP']"), '12': ('c', "{V}['secciones_g26']")}}
MANUAL['benavente-municipales-23m'] = {'en el 29N ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")}, 'con 8 + 1 = 9 votos': {'9': ('c', "{V}['m23_g1_esc'] + {V}['m23_VOX_esc']")}}
MANUAL['la-garriga-municipales-23m'] = {'100% la Garriga': ('i', 'nombre de la lista'), 'con 10 votos, los 8': {'10': ('c', "{V}['m23_CM_esc'] + {V}['m23_PSC-CP_esc']"), '8': ('c', "{V}['m23_CM_esc']")}, 'y los 2 del PSC': {'2': ('c', "{V}['m23_PSC-CP_esc']")}, 'ganó en 5 de las 10 secciones; el PSC': {'10': ('c', "{V}['secciones_g26']")}}

MANUAL['tui-municipales-23m'] = {'Converxencia 21': ('i', 'nombre de la lista'), 'El PP, en 7 de 12': {'12': ('c', "{V}['n_mun']")}}
MANUAL['osuna-municipales-23m'] = {'y en 9 el 29N': {'9': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'El PSOE ganó en 9 de las 13 secciones; el PP': {'9': ('c', "{V}['sec_gana_g26']['PSOE']"), '13': ('c', "{V}['secciones_g26']")}, 'El PSOE, en 11 de 12': {'12': ('c', "{V}['n_mun']")}}
MANUAL['el-escorial-municipales-23m'] = {'aprobada por 9 votos a 8': {'9': ('e', 'https://es.wikipedia.org/wiki/El_Escorial'), '8': ('e', 'https://es.wikipedia.org/wiki/El_Escorial')}, 'el PSOE, 3 (1987': {'3': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PP ganó en las 9 secciones. Generales': {'9': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP, en 7 de 12': {'12': ('c', "{V}['n_mun']")}}
MANUAL['poio-municipales-23m'] = {'y el BNG, 4: las de 1999': {'4': ('c', "{V}['mun_cuenta']['BNG']")}, 'El PP ganó en las 11 secciones. Generales': {'11': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['carlet-municipales-23m'] = {'en el 29N ganó en 7': {'7': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP ganó en 7 de las 10 secciones; el PSPV': {'7': ('c', "{V}['sec_gana_g26']['PP']"), '10': ('c', "{V}['secciones_g26']")}, 'con el 44 %, pero': {'44': ('e', 'https://valenciaplaza.com/la-alcaldesa-con-manton-de-manila-que-organiza-las-cuentas-de-diputacion')}}
MANUAL['arenys-de-mar-municipales-23m'] = {'El PSC ganó en las 9 secciones. Generales': {'9': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'CiU y Junts, en 11 de 12': {'12': ('c', "{V}['n_mun']")}}
MANUAL['benetusser-municipales-23m'] = {'en el 29N, el PP ganó en 6': {'6': ('c', "{V}['sec_gana_g26']['PP']")}, 'EUPV: 7 + 2 + 1 = 10': {'1': ('c', "{V}['m23_EUPV: ENDAVANT_esc']"), '10': ('c', "{V}['m23_g1_esc'] + {V}['m23_ACORD PER GUANYAR_esc'] + {V}['m23_EUPV: ENDAVANT_esc']")}, 'El PSPV ha ganado 10 de las 12': {'10': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PP ganó en 6 de las 10 secciones; el PSPV': {'6': ('c', "{V}['sec_gana_g26']['PP']"), '10': ('c', "{V}['secciones_g26']")}, 'El PSPV, en 10 de 12': {'10': ('c', "{V}['mun_cuenta']['PSOE']"), '12': ('c', "{V}['n_mun']")}}
MANUAL['montornes-del-valles-municipales-23m'] = {'en 9 de las 10 secciones de Montornès': {'10': ('c', "{V}['secciones']")}, 'más votada en 9 de las 10 secciones censales': {'10': ('c', "{V}['secciones']")}, '17 concejales, 2 menos de la mayoría': {'2': ('c', "{V}['m23_may'] - {V}['m23_g1_esc']")}, 'han ganado 9 de las 12 municipales': {'9': ('c', "{V}['mun_cuenta']['PSUC'] + {V}['mun_cuenta']['IC'] + {V}['mun_cuenta']['MEC - C']")}}
MANUAL['bailen-municipales-23m'] = {'Independiente de Bailén, 1. En el 29N': {'1': ('c', "{V}['m23_AIBAILEN_esc']")}}
MANUAL['tuineje-municipales-23m'] = {'en el 29N, el PP ganó en 6': {'6': ('c', "{V}['sec_gana_g26']['PP']")}, 'y el PSOE, 6 + 3 = 9': {'6': ('c', "{V}['m23_CCA_esc']"), '9': ('c', "{V}['m23_CCA_esc'] + {V}['m23_PSOE_esc']")}, 'Coalición Canaria ganó 7 de las 12': {'7': ('c', "{V}['mun_cuenta']['CC']")}, 'Coalición Canaria, en 7 de 12': {'7': ('c', "{V}['mun_cuenta']['CC']"), '12': ('c', "{V}['n_mun']")}}

MANUAL['ejea-de-los-caballeros-municipales-23m'] = {'Teresa Ladrero (PSOE) sacó 8 votos': {'8': ('e', 'https://st1.ejea.es/media/2023/06/230617-Acta-Pleno-Sesion-Constitutiva.pdf')}, 'y se quedó a 1 de la mayoría': {'1': ('e', 'https://st1.ejea.es/media/2023/06/230617-Acta-Pleno-Sesion-Constitutiva.pdf')}, 'la candidata del PP sacó 3, y hubo 3': {'3': ('e', 'https://st1.ejea.es/media/2023/06/230617-Acta-Pleno-Sesion-Constitutiva.pdf')}, 'y hubo 3 abstenciones': {'3': ('e', 'https://st1.ejea.es/media/2023/06/230617-Acta-Pleno-Sesion-Constitutiva.pdf')}, 'El PSOE, en 10 de 12': {'12': ('c', "{V}['n_mun']")}, 'El PSOE ganó en 7 de las 12 secciones; el PP': {'12': ('c', "{V}['secciones_g26']")}}
MANUAL['castilleja-de-la-cuesta-municipales-23m'] = {'en el 29N, el PP ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")}, 'de su grupo, a 1 de la mayoría': {'1': ('c', "{V}['m23_may'] - {V}['m23_g1_esc']")}, 'El PP ganó en 8 de las 12 secciones; el PSOE': {'12': ('c', "{V}['secciones_g26']")}, 'El PSOE, en 11 de 12': {'12': ('c', "{V}['n_mun']")}}
MANUAL['gernika-lumo-municipales-23m'] = {'en el cargo con 11 votos': {'11': ('c', "{V}['m23_GUZTIONTZAKO HERRIA_esc'] + {V}['m23_EAJ-PNV_esc']")}, 'los 6 de su nueva lista': {'6': ('c', "{V}['m23_GUZTIONTZAKO HERRIA_esc']")}, 'de EH Bildu sacó 6': {'6': ('e', 'https://es.wikipedia.org/wiki/Gernika-Lumo')}, 'secciones de Gernika en mayo': {'12': ('c', "{V}['secciones']")}, 'más votada en 5 de las 12 secciones censales': {'12': ('c', "{V}['secciones']")}}
MANUAL['churriana-de-la-vega-municipales-23m'] = {'y otra vez en 9 el 29N': {'9': ('c', "{V}['sec_gana_g26']['PP']")}, 'desde 1987: 10 de 12': {'12': ('c', "{V}['n_mun']")}, 'El PP ganó en 9 de las 10 secciones; el PSOE': {'9': ('c', "{V}['sec_gana_g26']['PP']"), '10': ('c', "{V}['secciones_g26']")}, 'El PP, en 10 de 12': {'10': ('c', "{V}['mun_cuenta']['PP']"), '12': ('c', "{V}['n_mun']")}}
MANUAL['cunit-municipales-23m'] = {'6 + 5 = 11 de los 17': {'5': ('c', "{V}['m23_PSC_esc']"), '11': ('c', "{V}['m23_CM_esc'] + {V}['m23_PSC_esc']")}, 'han ganado 7 de las 12': {'7': ('c', "{V}['mun_cuenta']['JUNTS']")}}
MANUAL['bermeo-municipales-23m'] = {'el 29N, EH Bildu ganó en 12': {'12': ('c', "{V}['sec_gana_g26']['BILDU']")}, 'con los 5 votos de EH Bildu': {'5': ('c', "{V}['m23_EH BILDU_esc']")}, 'de Guzan, 9, la mayoría': {'9': ('c', "{V}['m23_EH BILDU_esc'] + {V}['m23_GUZAN_esc']")}, 'EA, 4, y Bildu, 2 (2011': {'4': ('c', "{V}['mun_cuenta']['EA']"), '2': ('c', "{V}['mun_cuenta']['BILDU']")}, 'EH Bildu ganó en 12 de las 13 secciones; el PNV': {'13': ('c', "{V}['secciones_g26']")}, 'concejales; EH Bildu, 5, y Guzan': {'5': ('c', "{V}['m23_EH BILDU_esc']")}}
MANUAL['la-algaba-municipales-23m'] = {'en el 29N ganó en 9': {'9': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'PCE e IU ganaron 7 de las 12': {'7': ('c', "{V}['mun_cuenta']['PCE'] + {V}['mun_cuenta']['IULV-CA']")}, 'y el PSOE, 5: la de 2003': {'5': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PSOE ganó en 9 de las 10 secciones; el PP': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['pozoblanco-municipales-23m'] = {'en el 29N ganó en 10': {'10': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP ganó en 10 de las 12 secciones; el PSOE': {'12': ('c', "{V}['secciones_g26']")}}
MANUAL['tarancon-municipales-23m'] = {'en el 29N ganó en 5': {'5': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'y el PP, 4: las de 1987': {'4': ('c', "{V}['mun_cuenta']['PP']")}, 'El PSOE ganó en 5 de las 8 secciones; el PP': {'8': ('c', "{V}['secciones_g26']")}}
MANUAL['zafra-municipales-23m'] = {'aunque el PP ganó en 6': {'6': ('c', "{V}['sec_gana_g26']['PP']")}, '7 + 3 = 10 de los 17': {'10': ('c', "{V}['m23_g1_esc'] + {V}['m23_A.Z.P.I._esc']")}, 'El PSOE ha ganado 6 de las 12': {'6': ('c', "{V}['mun_cuenta']['PSOE']")}}
MANUAL['hondarribia-municipales-23m'] = {'más votado y el PNV ganó en 6': {'6': ('c', "{V}['sec_gana_g26']['PNV']")}, 'de EH Bildu: 7 + 2 = 9 de los 17': {'2': ('c', "{V}['m23_EH BILDU_esc']"), '9': ('c', "{V}['m23_g1_esc'] + {V}['m23_EH BILDU_esc']")}, 'El PNV ha ganado 9 de las 12': {'9': ('c', "{V}['mun_cuenta']['PNV']")}, 'El PNV ganó en 6 de las 12 secciones; EH Bildu': {'6': ('c', "{V}['sec_gana_g26']['PNV']"), '12': ('c', "{V}['secciones_g26']")}}
MANUAL['alcaniz-municipales-23m'] = {'en el 29N ganó en 7': {'7': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP ha ganado 7 de las 12': {'7': ('c', "{V}['mun_cuenta']['PP']")}, 'El PP ganó en 7 de las 11 secciones; el PSOE': {'11': ('c', "{V}['secciones_g26']")}}
MANUAL['zizur-mayor-municipales-23m'] = {'el PSOE ganaron en 5 cada uno': {'5': ('c', "{V}['sec_gana_g26']['PP']")}, 'el PSOE ganan en 5 cada uno': {'5': ('c', "{V}['sec_gana_g26']['PP']")}, 'UPN ganó 4 de sus 8 municipales': {'4': ('c', "{V}['mun_cuenta']['UPN']"), '8': ('c', "len({V}['gana_mun'])")}}
MANUAL['llica-d-amunt-municipales-23m'] = {'en el 29N ganó en 7, y ERC': {'7': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'el PP: 8 + 1 = 9 de los 17': {'1': ('c', "{V}['m23_PP_esc']"), '9': ('c', "{V}['m23_g1_esc'] + {V}['m23_PP_esc']")}, 'el PSC, las 4 últimas': {'4': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PSC ganó en 7 de las 10 secciones; ERC': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['espartinas-municipales-23m'] = {'en 8 de las 9 secciones de Espartinas': {'9': ('c', "{V}['secciones']")}}
MANUAL['ocana-municipales-23m'] = {'fue el más votado y ganó en 4': {'4': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP ha ganado 7 de las 12': {'7': ('c', "{V}['mun_cuenta']['PP']")}}
MANUAL['santomera-municipales-23m'] = {'El PSOE ha ganado 6 de las 12': {'6': ('c', "{V}['mun_cuenta']['PSOE']")}}
MANUAL['ubrique-municipales-23m'] = {'en 8 de las 14 secciones de Ubrique': {'14': ('c', "{V}['secciones']")}, 'en 8 de las 14 secciones censales': {'14': ('c', "{V}['secciones']")}, 'Andalucía por Sí, 7 + 2 = 9 de los 17': {'7': ('c', "{V}['m23_PP_esc']"), '9': ('c', "{V}['m23_PP_esc'] + {V}['m23_UA_esc']")}}
MANUAL['la-rapita-municipales-23m'] = {'Ràpita: 8 + 2 + 1 + 1 = 12 de los': {'12': ('c', "{V}['m23_g1_esc'] + {V}['m23_CM_esc'] + {V}['m23_LRXXI-ARA PL_esc'] + {V}['m23_FR-MTE - C_esc']")}, 'El PSC ha ganado 5 de las 12': {'5': ('c', "{V}['mun_cuenta']['PSOE']")}, 'CiU ganó 4: las de 1987': {'4': ('c', "{V}['mun_cuenta']['JUNTS']")}}
MANUAL['punta-umbria-municipales-23m'] = {'en el 29N, el PP ganó en 9': {'9': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PSOE ha ganado 8 de las 12': {'8': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PP ganó en 9 de las 10 secciones; el PSOE': {'9': ('c', "{V}['sec_gana_g26']['PP']"), '10': ('c', "{V}['secciones_g26']")}}
MANUAL['las-cabezas-de-san-juan-municipales-23m'] = {'en el 29N, el PSOE ganó en 7': {'7': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'El PSOE ha ganado 7 de las 12': {'7': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PSOE ganó en 7 de las 10 secciones; el PP': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['vallirana-municipales-23m'] = {'en el 29N ganó en 8, y ERC': {'8': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'Junts: 8 + 1 = 9 de los 17': {'9': ('c', "{V}['m23_g1_esc'] + {V}['m23_CM_esc']")}, 'CiU ganó 6 de las 12': {'6': ('c', "{V}['mun_cuenta']['JUNTS']")}, 'y el PSC, las 4 últimas': {'4': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PSC ganó en 8 de las 10 secciones; ERC': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['cuevas-del-almanzora-municipales-23m'] = {'El PSOE ha ganado 6 de las 12': {'6': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PP ganó en 4 de las 7 secciones; el PSOE': {'7': ('c', "{V}['secciones_g26']")}}
MANUAL['corbera-de-llobregat-municipales-23m'] = {'CiU ganó 5, de 1979 a 1995': {'5': ('c', "{V}['mun_cuenta']['JUNTS']")}, 'ERC ganó en 7 de las 11 secciones; el PSC': {'11': ('c', "{V}['secciones_g26']")}}
MANUAL['miguelturra-municipales-23m'] = {'fue el más votado y ganó en 6': {'6': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'Miguelturra: 6 + 2 + 1 = 9 de los 17': {'9': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc'] + {V}['m23_DCM_esc']")}, 'El PSOE ganó en 6 de las 9 secciones; el PP': {'9': ('c', "{V}['secciones_g26']")}, 'Después de 44 años de alcaldes': {'44': ('e', 'https://vivirediciones.es/?p=345701')}}
MANUAL['cuarte-de-huerva-municipales-23m'] = {'Ciudadanos: 5 + 2 + 2 = 9 de los 17': {'9': ('c', "{V}['m23_PP_esc'] + {V}['m23_VOX_esc'] + {V}['m23_CS-TÚ ARAGÓN_esc']")}}
MANUAL['corvera-de-asturias-municipales-23m'] = {'El PSOE ha ganado 9 de las 11': {'9': ('c', "{V}['mun_cuenta']['PSOE']"), '11': ('c', "len({V}['gana_mun'])")}, 'El PSOE ganó en 12 de las 13 secciones; el PP': {'13': ('c', "{V}['secciones_g26']")}}
MANUAL['la-roda-municipales-23m'] = {'fue el más votado y ganó en 9': {'9': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PSOE ganó 3: las de 1987': {'3': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PP ganó en 9 de las 10 secciones; el PSOE': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['alpedrete-municipales-23m'] = {'Vox: 7 + 3 = 10 de los 17': {'3': ('c', "{V}['m23_VOX_esc']"), '10': ('c', "{V}['m23_g1_esc'] + {V}['m23_VOX_esc']")}, 'El PP ha ganado 9 de las 12': {'9': ('c', "{V}['mun_cuenta']['PP']")}}

MANUAL['mollerussa-municipales-23m'] = {'Junts ganó en 3 de las 6 secciones; en': {'6': ('c', "{V}['secciones']")}, 'CiU y Junts ganaron 9 de las 12': {'9': ('c', "{V}['mun_cuenta']['JUNTS']")}, 'el nuevo gobierno tiene 10 de los 17': {'10': ('e', 'https://www.naciodigital.cat/lleida/politica/marc-solsona-consolida-un-govern-de-majoria-a-mollerussa-amb-la-incorporacio-de-junts.html')}}
MANUAL['san-martin-del-rey-aurelio-municipales-23m'] = {'El PSOE ganó en 11 de las 13 secciones de San': {'13': ('c', "{V}['secciones']")}}
MANUAL['pasaia-municipales-23m'] = {'ser el más votado y ganó en 9': {'9': ('c', "{V}['sec_gana_g26']['BILDU']")}, 'Verde: 8 + 1 = 9 de los 17': {'1': ('c', "{V}['m23_PODEMOS-AV_esc']"), '9': ('c', "{V}['m23_g1_esc'] + {V}['m23_PODEMOS-AV_esc']")}, 'EH Bildu) ha ganado 9 de las 12': {'9': ('c', "{V}['mun_cuenta']['BILDU'] + {V}['mun_cuenta']['EAE-ANV']")}}
MANUAL['palau-solita-i-plegamans-municipales-23m'] = {'fue el más votado y ganó en 5': {'5': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'El PSC ganó en 5 de las 9 secciones; ERC': {'9': ('c', "{V}['secciones_g26']")}, 'CiU ganó las 5 primeras': {'5': ('c', "{V}['mun_cuenta']['JUNTS']")}, 'el PSC, las 5 siguientes': {'5': ('c', "{V}['mun_cuenta']['PSOE']")}, 'Plegamans en 7; el PSC': {'7': ('c', "{V}['gen_cuenta']['JUNTS']")}}
MANUAL['santa-fe-municipales-23m'] = {'el PP y el PSOE ganaron en 5 cada uno': {'5': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP ganó en 5 de las 10 secciones; el PSOE': {'10': ('c', "{V}['secciones_g26']")}, 'secciones; el PSOE, en 5. Generales': {'5': ('c', "{V}['sec_gana_g26']['PSOE']")}}
MANUAL['santa-cruz-de-la-palma-municipales-23m'] = {'PP y CC: 7 + 4 = 11 de los 17': {'11': ('c', "{V}['m23_PP_esc'] + {V}['m23_CCA_esc']")}, 'El PSOE ganó en 8 de las 12 secciones; el PP': {'12': ('c', "{V}['secciones_g26']")}}
MANUAL['fraga-municipales-23m'] = {'El PSOE ganó 9 de las 12': {'9': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PP ganó en 8 de las 10 secciones; el PSOE': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['santa-ursula-municipales-23m'] = {'fue el más votado y ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")}, 'ha ganado 11 municipales seguidas': {'11': ('c', "{V}['mun_cuenta']['A.I.S.U.']")}, 'El PP ganó en 8 de las 9 secciones; Vox': {'8': ('c', "{V}['sec_gana_g26']['PP']"), '9': ('c', "{V}['secciones_g26']")}}
MANUAL['torello-municipales-23m'] = {'fue el más votado y ganó en 5': {'5': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'El PSC ganó en 5 de las 8 secciones; Junts': {'8': ('c', "{V}['secciones_g26']")}}
MANUAL['alovera-municipales-23m'] = {'El PP ganó 6 de las 12': {'6': ('c', "{V}['mun_cuenta']['PP']")}, 'más votado y ganó en 8 de 9': {'8': ('c', "{V}['sec_gana_g26']['PP']"), '9': ('c', "{V}['secciones_g26']")}}

MANUAL['baeza-municipales-23m'] = {'El PP ganó en 7 de las 13 secciones de': {'13': ('c', "{V}['secciones']")}, 'El PSOE ha ganado 8 de las 12': {'8': ('c', "{V}['mun_cuenta']['PSOE']")}}
MANUAL['ermua-municipales-23m'] = {'El PSE-EE ganó en 6 de las 11 secciones de': {'11': ('c', "{V}['secciones']")}}
MANUAL['villaviciosa-municipales-23m'] = {'El PP ganó 9 municipales seguidas': {'9': ('c', "{V}['mun_cuenta']['PP']")}}
MANUAL['canet-de-mar-municipales-23m'] = {'y otra vez en 7 en el 29N': {'7': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'Independents, ERC, Junts y Som Canet: 4 +': {'4': ('c', "{V}['m23_CANETENCS_esc']")}, 'Som Canet: 4 + 3 + 2 + 1 = 10 de': {'1': ('c', "{V}['m23_SC - C_esc']"), '10': ('c', "{V}['m23_CANETENCS_esc'] + {V}['m23_ERC / ESQUERRA_esc'] + {V}['m23_CM_esc'] + {V}['m23_SC - C_esc']")}, '%). El PSC ganó en 7 de las': {'7': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'El PSC ganó en 7 de las 10 secciones; ERC': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['sa-pobla-municipales-23m'] = {'pacto del mandato anterior: 5 +': {'5': ('c', "{V}['m23_IXSP_esc']")}, 'anterior: 5 + 3 + 1 + 1 = 10 de': {'1': ('c', "{V}['m23_PSOE_esc']"), '10': ('c', "{V}['m23_IXSP_esc'] + {V}['m23_MÉS_esc'] + {V}['m23_PSOE_esc'] + {V}['m23_EL PI_esc']")}, 'El PP ha ganado 9 municipales seguidas': {'9': ('c', "{V}['mun_cuenta']['PP']")}}
MANUAL['azpeitia-municipales-23m'] = {'EH Bildu ganó en 9 de las 10 secciones de': {'10': ('c', "{V}['secciones']")}}
MANUAL['ogijares-municipales-23m'] = {'votado en Ogíjares en 8': {'8': ('c', "{V}['gen_cuenta']['PSOE']")}, '; el PP, en 8, y la UCD': {'8': ('c', "{V}['gen_cuenta']['PP']")}}
MANUAL['mos-municipales-23m'] = {'El PP ganó en 7 de las 10 secciones; el PSOE': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['montijo-municipales-23m'] = {'fue el más votado y ganó en 6': {'6': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'El PSOE ha ganado 6 de las 12': {'6': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PSOE ganó en 6 de las 11 secciones; el PP': {'11': ('c', "{V}['secciones_g26']")}}
MANUAL['alginet-municipales-23m'] = {'ser el más votado y ganó en 5': {'5': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP ganó en 5 de las 9 secciones; el PSOE': {'9': ('c', "{V}['secciones_g26']")}}

MANUAL['viveiro-municipales-23m'] = {'ser el más votado y ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")}}
MANUAL['sopela-municipales-23m'] = {'EH Bildu ganó en 7 de las 8 secciones de': {'8': ('c', "{V}['secciones']")}, '2023 con 10 votos, 2 más': {'10': ('e', 'https://udala.sopela.eus/wp-content/uploads/sites/3/2023/07/Ekainaren-17koa-Udalaren-eraketa.pdf'), '2': ('e', 'https://udala.sopela.eus/wp-content/uploads/sites/3/2023/07/Ekainaren-17koa-Udalaren-eraketa.pdf')}, 'Landaluze sacó 6': {'6': ('e', 'https://udala.sopela.eus/wp-content/uploads/sites/3/2023/07/Ekainaren-17koa-Udalaren-eraketa.pdf')}}
MANUAL['la-solana-municipales-23m'] = {'y otra vez en 9 en el 29N': {'9': ('c', "{V}['sec_gana_g26']['PP']")}, '%). El PP ganó en 9 de las': {'9': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP ganó en 9 de las 13 secciones; el PSOE': {'13': ('c', "{V}['secciones_g26']")}}
MANUAL['gondomar-municipales-23m'] = {'fue el más votado y ganó en 9': {'9': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP ganó 6 de las 12': {'6': ('c', "{V}['mun_cuenta']['PP']")}, '%). El PP ganó en 9 de las': {'9': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP ganó en 9 de las 10 secciones; el PSOE': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['santa-marta-de-tormes-municipales-23m'] = {'ser el más votado y ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP ha ganado 8 de las 12': {'8': ('c', "{V}['mun_cuenta']['PP']")}, 'El PP ganó en 8 de las 10 secciones; el PSOE': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['arnedo-municipales-23m'] = {'fue el más votado y ganó en 6': {'6': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PSOE ha ganado 9 de las 12': {'9': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PP ganó en 6 de las 10 secciones; el PSOE': {'10': ('c', "{V}['secciones_g26']")}}
MANUAL['mont-roig-del-camp-municipales-23m'] = {'y otra vez en 5 en el 29N': {'5': ('c', "{V}['sec_gana_g26']['PSOE']")}, '%). El PSC ganó en 5 de las': {'5': ('c', "{V}['sec_gana_g26']['PSOE']")}, 'El PSC ganó en 5 de las 8 secciones; ERC': {'8': ('c', "{V}['secciones_g26']")}}
MANUAL['nules-municipales-23m'] = {'fue el más votado y ganó en 8': {'8': ('c', "{V}['sec_gana_g26']['PP']")}, '2023 con 11 votos: los 7': {'11': ('c', "{V}['m23_CEN_esc'] + {V}['m23_PSOE_esc'] + {V}['m23_MN-EUPV:ENDAVANT_esc']")}, 'El PP ganó en 8 de las 9 secciones; el PSOE': {'9': ('c', "{V}['secciones_g26']")}}
MANUAL['sanlucar-la-mayor-municipales-23m'] = {'fue el más votado y ganó en 7': {'7': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PSOE ha ganado 5 de las 12': {'5': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PP ganó en 7 de las 9 secciones; el PSOE': {'9': ('c', "{V}['secciones_g26']")}}
MANUAL['moralzarzal-municipales-23m'] = {'más votado y ganó en las 7': {'7': ('c', "{V}['secciones_g26']")}, 'El PP ha ganado 7 de las 12': {'7': ('c', "{V}['mun_cuenta']['PP'] - 1")}}
MANUAL['velilla-de-san-antonio-municipales-23m'] = {'concejales y Más Madrid, 2.': {'2': ('c', "{V}['m23_MM-VQ VELILLA DE SAN ANTONIO_esc']")}, 'El PSOE ha ganado 9 de las 12': {'9': ('c', "{V}['mun_cuenta']['PSOE']")}, 'El PP ganó en 6 de las 7 secciones; el PSOE': {'7': ('c', "{V}['secciones_g26']")}}
MANUAL['la-carlota-municipales-23m'] = {'fue el más votado y ganó en 6': {'6': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP ganó en 6 de las 9 secciones; el PSOE': {'9': ('c', "{V}['secciones_g26']")}}
MANUAL['la-carolina-municipales-23m'] = {'El PP ganó en 8 de las 11 secciones; el PSOE': {'11': ('c', "{V}['secciones_g26']")}}
MANUAL['o-carballino-municipales-23m'] = {'El PSdeG ganó en 8 de las 10 secciones de O': {'10': ('c', "{V}['secciones']")}, 'más votado y ganó en las 10': {'10': ('c', "{V}['secciones_g26']")}, 'votada en 8 de las 10 secciones censales': {'10': ('c', "{V}['secciones']")}, 'y Espazo Común, en 1.': {'1': ('c', "{V}['sec_gana_m23']['ESCO']")}}
MANUAL['torrijos-municipales-23m'] = {'El PP ganó en 7 de las 8 secciones; el PSOE': {'8': ('c', "{V}['secciones_g26']")}, 'fue el más votado y ganó en 7': {'7': ('c', "{V}['sec_gana_g26']['PP']")}, 'El PP ha ganado 7 de las 12': {'7': ('c', "{V}['mun_cuenta']['PP']")}}
MANUAL['andoain-municipales-23m'] = {'EH Bildu ganó en 7 de las 11 secciones; el PSOE': {'11': ('c', "{V}['secciones_g26']")}, 'fue el más votado y ganó en 7': {'7': ('c', "{V}['sec_gana_g26']['BILDU']")}, '8 + 1 = 9 de 17': {'9': ('c', "{V}['m23_EH BILDU_esc'] + {V}['m23_ELKARREKIN PODEMOS-EZKER ANITZA/IU-ALIANZA VERDE_esc']")}}
MANUAL['santa-maria-de-guia-de-gran-canaria-municipales-23m'] = {'ganó en 11 de las 12 secciones de Santa': {'12': ('c', "{V}['secciones']")}, 'más votada y ganó en las 12': {'12': ('c', "{V}['secciones_g26']")}, 'votada en 11 de las 12 secciones censales': {'12': ('c', "{V}['secciones']")}, 'Coalición Canaria, en 2 (2008': {'2': ('c', "{V}['gen_cuenta']['CC']")}}

MANUAL['cehegin-municipales-23m'] = {'El PP ganó en 14 de las 15 secciones; el PSOE': {'15': ('c', "{V}['secciones_g26']")}}
if __name__ == '__main__':
    for s in sys.argv[1:]:
        rellenar(s)
