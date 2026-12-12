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

if __name__ == '__main__':
    for s in sys.argv[1:]:
        rellenar(s)
