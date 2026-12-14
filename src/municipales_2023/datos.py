"""Municipales del 28 de mayo de 2023, municipio a municipio: votos de cada candidatura y concejales.

Fuente: el fichero oficial por municipio del Ministerio del Interior, 04202305_MUNI.zip (Infoelectoral, área de
descargas; Interior no deja bajarlo desde servidores, así que lo baja Nacho y se guarda en la carpeta del proyecto).
- 03: candidaturas (siglas y nombre).
- 05: totales por municipio (censo del INE, que ya incluye a los extranjeros inscritos (CERE): no se suman; blancos, nulos y votos a candidaturas), distrito 99 = todo el municipio.
- 06: votos y concejales de cada candidatura en cada municipio (distrito 99).
- 11: municipios de hasta 250 habitantes, que votan con listas abiertas (art. 184 LOREG): solo totales.
Posiciones de los registros según FICHEROS.doc, como en generales-2026/src/otras_elecciones.py.

El número de concejales es la suma de los obtenidos (fichero 06); en los de listas abiertas se deduce de la población
oficial a 1-1-2022 (padron_2022.csv, INE tablas 2854-2909): 3 hasta 100 habitantes y 5 de 101 a 250 (art. 179).

Uso:  python3 src/municipales_2023/datos.py <ruta de 04202305_MUNI.zip>
Salida: src/municipales_2023/m2023.json
"""
import io, json, pathlib, sys, zipfile
import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent.parent / 'generales-2026' / 'src'))
from partidos import familia  # noqa: E402

# Empates a votos que se sortearon y en los que el fichero de Interior no recoge el resultado del sorteo: el fichero trae el reparto
# provisional que asigna el sistema informático (3Cat, Rasquera). Comprobado el 14-12-2026 en los diez sorteos de 2023: en los demás,
# el fichero coincide con el ganador que da la prensa (o no hay fuente que diga otra cosa).
SORTEOS = {
    # Gestalgar: PP y PSOE, 207 votos; el fichero da 4 concejales al PP, pero los dados dieron el concejal y la alcaldía al PSOE (11 a 9).
    '46133': {'conc': {'PP': 3, 'PSOE': 4}, 'gana': 'PSOE', 'como': 'con dos dados',
              'fuente': ('Valencia Plaza', 'https://valenciaplaza.com/raul-pardos-pspv-revalida-alcaldia-gestalgar-tras-ganar-sorteo-dados')},
    # San Mateo de Gállego: el fichero da PSOE 807 y PP 806, pero el escrutinio de la Junta Electoral dejó un empate a 807 y el sorteo,
    # con fichas en una bolsa ante notario, dio el concejal y la alcaldía al PP.
    '50235': {'votos': {'PP': 807}, 'conc': {'PP': 6, 'PSOE': 5}, 'gana': 'PP', 'como': 'con fichas en una bolsa ante notario',
              'fuente': ('Europa Press', 'https://www.ultimahora.es/noticias/comunidades/2023/06/02/1949399/sorteo-adjudica-alcaldia-san-mateo-gallego-tras-empate-votos-psoe.html')},
}


def campos(lineas, pos):
    return [[l[a - 1:b].strip() for a, b in pos] for l in lineas if l.strip()]


def main(ruta):
    z = zipfile.ZipFile(ruta)
    fich = {pathlib.Path(n).name[:2]: n for n in z.namelist() if n.upper().endswith('.DAT') and pathlib.Path(n).name[2:4] == '04'}
    lee = lambda k: io.TextIOWrapper(z.open(fich[k]), encoding='latin-1').read().splitlines()  # noqa: E731
    cand = {i: (s, n) for i, s, n in campos(lee('03'), [(9, 14), (15, 64), (65, 214)])}
    pob = pd.read_csv(AQUI / 'padron_2022.csv', dtype={'ine': str}).set_index('ine').pob2022
    res = {}
    for p, m, d, censo, cere, bl, nu, vc in campos(lee('05'), [(12, 13), (14, 16), (17, 18), (142, 149), (158, 165), (190, 197), (198, 205), (206, 213)]):
        if d == '99' and m != '999':
            res[p + m] = {'pob': int(pob.get(p + m, 0)), 'ab': 0, 'censo': int(censo), 'bl': int(bl), 'nu': int(nu), 'vc': int(vc), 'l': []}
    for p, m, d, i, v, c in campos(lee('06'), [(10, 11), (12, 14), (15, 16), (17, 22), (23, 30), (31, 33)]):
        if d == '99' and p + m in res and int(v) > 0:
            s, n = cand[i]
            res[p + m]['l'].append([s, n, familia(s, n), int(v), int(c)])
    for p, m, censo, cere, bl, nu, vc in campos(lee('11'), [(12, 13), (14, 16), (131, 133), (137, 139), (149, 151), (152, 154), (155, 157)]):
        if m != '999':
            n = 3 if int(pob.get(p + m, 0)) <= 100 else 5
            res[p + m] = {'pob': int(pob.get(p + m, 0)), 'ab': 1, 'n': n, 'censo': int(censo), 'bl': int(bl), 'nu': int(nu), 'vc': int(vc), 'l': []}
    for k, cor in SORTEOS.items():
        r = res[k]
        for l in r['l']:
            if l[0] in cor.get('votos', {}):
                r['vc'] += cor['votos'][l[0]] - l[3]
                l[3] = cor['votos'][l[0]]
            l[4] = cor['conc'].get(l[0], l[4])
        r['sorteo'] = {'gana': cor['gana'], 'como': cor['como'], 'fuente': list(cor['fuente'])}
    for k, r in res.items():
        r['l'].sort(key=lambda l: (-l[3], l[0]))
        if not r['ab']:
            r['n'] = sum(l[4] for l in r['l'])
            if sum(l[3] for l in r['l']) != r['vc']:
                print('aviso: la suma de las listas no cuadra con el total en', k)
    (AQUI / 'm2023.json').write_text(json.dumps(res, ensure_ascii=False, separators=(',', ':'), sort_keys=True), encoding='utf-8')
    print(len(res), 'municipios;', sum(r['ab'] for r in res.values()), 'con listas abiertas;',
          sum(r['n'] for r in res.values() if not r['ab']), 'concejales en los de listas')


if __name__ == '__main__':
    main(sys.argv[1])
