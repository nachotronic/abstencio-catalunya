"""Municipales del 28 de mayo de 2023, municipio a municipio: votos de cada candidatura y concejales.

Entrada (fuera del repositorio, en la carpeta del proyecto): los microdatos por mesa de Interior en el formato de
dadosdelaplace/pollspaindata, los mismos que usa generales-2026/src/otras_elecciones.py:
  raw_candidacies_M2023.parquet, raw_candidacies_poll_M2023.parquet, raw_poll_stations_M2023.parquet
y padron_2022.csv (cifras oficiales del padrón a 1-1-2022, INE tablas 2854-2909), que es la población que fijó el
número de concejales de 2023.

Concejales: art. 179 de la LOREG (número según población) y art. 180 (D'Hondt entre las listas con al menos el 5 % de
los votos válidos, candidaturas más blancos). En los municipios de hasta 250 habitantes se vota con listas abiertas
(art. 184) y no se calcula el reparto. Los empates en el último puesto se marcan para revisarlos a mano.
Pendiente: cotejar el reparto con el fichero oficial por municipio de Interior (04202305_MUNI.zip).

Uso:  python3 src/municipales_2023/datos.py <carpeta con los parquet>
Salida: src/municipales_2023/m2023.json
"""
import json, math, pathlib, sys
import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent.parent / 'generales-2026' / 'src'))
from partidos import familia  # noqa: E402


def n_concejales(p):
    for lim, n in ((100, 3), (250, 5), (1000, 7), (2000, 9), (5000, 11), (10000, 13), (20000, 17), (50000, 21), (100000, 25)):
        if p <= lim:
            return n
    n = 25 + math.ceil((p - 100000) / 100000)
    return n + 1 if n % 2 == 0 else n


def dhondt(votos, n, valido):
    ok = {k: v for k, v in votos.items() if v >= 0.05 * valido}
    coc = sorted(((v / d, v, k) for k, v in ok.items() for d in range(1, n + 1)), reverse=True)
    out = {k: 0 for k in votos}
    for _, _, k in coc[:n]:
        out[k] += 1
    empate = len(coc) > n and abs(coc[n - 1][0] - coc[n][0]) < 1e-9
    return out, empate


def main(carpeta):
    d = pathlib.Path(carpeta)
    v = pd.read_parquet(d / 'raw_candidacies_poll_M2023.parquet')
    s = pd.read_parquet(d / 'raw_poll_stations_M2023.parquet')
    c = pd.read_parquet(d / 'raw_candidacies_M2023.parquet').set_index('id_candidacies')
    for x in (v, s):
        x['ine'] = x.cod_INE_prov + x.cod_INE_mun
    pob = pd.read_csv(AQUI / 'padron_2022.csv', dtype={'ine': str}).set_index('ine').pob2022
    vm = v.groupby(['ine', 'id_candidacies']).ballots.sum()
    sm = s.groupby('ine')[['census_INE', 'blank_ballots', 'invalid_ballots', 'party_ballots']].sum()
    res, empates = {}, []
    for ine, g in vm.groupby(level=0):
        g = g.droplevel(0).sort_values(ascending=False)
        t = sm.loc[ine]
        p = int(pob.get(ine, 0))
        valido = int(t.party_ballots + t.blank_ballots)
        # En las listas abiertas la suma por candidatura no es el número de papeletas; en 4 municipios con listas
        # difiere en 3-7 votos del total de la mesa: se avisa para cotejarlo con el fichero oficial
        if not (p <= 250) and int(g.sum()) != int(t.party_ballots):
            print('aviso: suma de listas distinta del total de mesas en', ine, int(g.sum()), int(t.party_ballots))
        abiertas = p <= 250
        n = n_concejales(p)
        seats, emp = ({}, False) if abiertas else dhondt(g.to_dict(), n, valido)
        if emp:
            empates.append(ine)
        res[ine] = {'pob': p, 'n': n, 'ab': int(abiertas), 'censo': int(t.census_INE),
                    'bl': int(t.blank_ballots), 'nu': int(t.invalid_ballots), 'vc': int(t.party_ballots), 'emp': int(emp),
                    'l': [[c.abbrev_candidacies.get(k, ''), c.name_candidacies.get(k, ''),
                           familia(c.abbrev_candidacies.get(k, ''), c.name_candidacies.get(k, '')), int(x), int(seats.get(k, 0))]
                          for k, x in g.items() if x > 0]}
    (AQUI / 'm2023.json').write_text(json.dumps(res, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(len(res), 'municipios;', len(empates), 'con empate en el último concejal:', ' '.join(empates))


if __name__ == '__main__':
    main(sys.argv[1])
