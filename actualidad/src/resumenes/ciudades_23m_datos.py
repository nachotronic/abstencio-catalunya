"""Datos de las piezas de las 30 ciudades más grandes ante el 23-M (municipales del 23-5-2027).

Nacho, 11-12-2026: «Haz 30 piezas mas. De los municipios mas grandes con historia electoral, alcaldes, datos socioeconomicos y
mapas interactivos».

Fuentes (fuera del repositorio; este script deja en el repositorio solo lo que usan las piezas):
- Municipales de 1979 a 2007, por municipio, con todas las candidaturas: /mnt/project-files/generales/datos/extra/M<año>_municipios.csv
  (ficheros de Interior). En 1979 Interior no da los votos en blanco: el porcentaje va sobre los votos a candidaturas.
- Municipales de 2011 a 2023, por mesa, con todas las candidaturas: raw_*_M<año>.parquet en la misma carpeta (ficheros 09 y 10 de
  Interior). Se suman por municipio y por sección censal.
- Generales de 1977 a 2000: generales-2026/descargas/municipios_historico.csv; de 2004 a 2023: municipios.csv; 29N: el escrutinio
  provisional (resultados_29n.py), sin voto exterior en ningún año.
- Generales de julio de 2023 y del 29N por sección censal, y 30 variables del INE por sección (Atlas de Distribución de Renta de
  los Hogares, Censo anual, padrón): /mnt/project-files/cruces-29n/datos/ (resultados_2023_07.csv, resultados_2026_11.csv,
  covariables_2026.csv) y las actas con errores evidentes del 29N (salida/2026_11/raras.csv). Mismo cálculo que los reportajes
  por sección del 30-11 (PR #804).
- Padrón municipal del INE (cifras oficiales a 1 de enero, 1996-2026): tablas 2854-2909 de INEbase (servicio JSON), descargadas el
  11-12-2026 a /mnt/project-files/ciudades-23m/padron_series.json.

Salida: /mnt/project-files/ciudades-23m/datos/<cod>.json (una por ciudad; fuera del repositorio).
Uso, desde la raíz: python3 actualidad/src/resumenes/ciudades_23m_datos.py [padron_series.json]
"""
import json
import pathlib
import re
import sys

import pandas as pd

from comun import RAIZ

X = '/mnt/project-files/generales/datos/extra/'
OUT = pathlib.Path('/mnt/project-files/ciudades-23m/datos')   # fuera del repositorio: son datos de trabajo (11 MB)
PADRON = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/ciudades-23m/padron_series.json'

# Las 130 más pobladas según las cifras oficiales a 1-1-2026 (Real Decreto 1089/2026): código, nombre corto, slug
CIUDADES = [
    ('28079', 'Madrid', 'madrid'), ('08019', 'Barcelona', 'barcelona'), ('46250', 'València', 'valencia'),
    ('50297', 'Zaragoza', 'zaragoza'), ('41091', 'Sevilla', 'sevilla'), ('29067', 'Málaga', 'malaga'),
    ('30030', 'Murcia', 'murcia'), ('07040', 'Palma', 'palma'), ('35016', 'Las Palmas de Gran Canaria', 'las-palmas-de-gran-canaria'),
    ('03014', 'Alicante', 'alicante'), ('48020', 'Bilbao', 'bilbao'), ('14021', 'Córdoba', 'cordoba'),
    ('47186', 'Valladolid', 'valladolid'), ('08101', "L'Hospitalet de Llobregat", 'hospitalet'), ('36057', 'Vigo', 'vigo'),
    ('33024', 'Gijón', 'gijon'), ('01059', 'Vitoria-Gasteiz', 'vitoria-gasteiz'), ('15030', 'A Coruña', 'a-coruna'),
    ('03065', 'Elche', 'elche'), ('18087', 'Granada', 'granada'), ('08279', 'Terrassa', 'terrassa'),
    ('08015', 'Badalona', 'badalona'), ('08187', 'Sabadell', 'sabadell'), ('33044', 'Oviedo', 'oviedo'),
    ('30016', 'Cartagena', 'cartagena'), ('28092', 'Móstoles', 'mostoles'), ('11020', 'Jerez de la Frontera', 'jerez'),
    ('38038', 'Santa Cruz de Tenerife', 'santa-cruz-de-tenerife'), ('31201', 'Pamplona', 'pamplona'), ('04013', 'Almería', 'almeria'),
    # de la 31 a la 50 (Nacho, 11-12: «Sigue con 20 mas»)
    ('28005', 'Alcalá de Henares', 'alcala-de-henares'), ('28074', 'Leganés', 'leganes'), ('28065', 'Getafe', 'getafe'),
    ('28058', 'Fuenlabrada', 'fuenlabrada'), ('20069', 'Donostia', 'donostia'), ('12040', 'Castelló de la Plana', 'castello'),
    ('09059', 'Burgos', 'burgos'), ('28007', 'Alcorcón', 'alcorcon'), ('39075', 'Santander', 'santander'),
    ('02003', 'Albacete', 'albacete'), ('38023', 'La Laguna', 'la-laguna'), ('29069', 'Marbella', 'marbella'),
    ('26089', 'Logroño', 'logrono'), ('06015', 'Badajoz', 'badajoz'), ('25120', 'Lleida', 'lleida'),
    ('37274', 'Salamanca', 'salamanca'), ('28148', 'Torrejón de Ardoz', 'torrejon-de-ardoz'), ('43148', 'Tarragona', 'tarragona'),
    ('41038', 'Dos Hermanas', 'dos-hermanas'), ('21041', 'Huelva', 'huelva'),
    # de la 51 a la 80 (Nacho, 11-12: «Otras 30»)
    ('28106', 'Parla', 'parla'), ('08121', 'Mataró', 'mataro'), ('11004', 'Algeciras', 'algeciras'),
    ('24089', 'León', 'leon'), ('28006', 'Alcobendas', 'alcobendas'), ('08245', 'Santa Coloma de Gramenet', 'santa-coloma-de-gramenet'),
    ('04079', 'Roquetas de Mar', 'roquetas-de-mar'), ('43123', 'Reus', 'reus'), ('23050', 'Jaén', 'jaen'),
    ('11012', 'Cádiz', 'cadiz'), ('17079', 'Girona', 'girona'), ('32054', 'Ourense', 'ourense'),
    ('28123', 'Rivas-Vaciamadrid', 'rivas-vaciamadrid'), ('35026', 'Telde', 'telde'), ('03133', 'Torrevieja', 'torrevieja'),
    ('48013', 'Barakaldo', 'barakaldo'), ('15078', 'Santiago de Compostela', 'santiago-de-compostela'), ('27028', 'Lugo', 'lugo'),
    ('28134', 'San Sebastián de los Reyes', 'san-sebastian-de-los-reyes'), ('30024', 'Lorca', 'lorca'),
    ('28127', 'Las Rozas', 'las-rozas'), ('08205', 'Sant Cugat del Vallès', 'sant-cugat'), ('10037', 'Cáceres', 'caceres'),
    ('29070', 'Mijas', 'mijas'), ('19130', 'Guadalajara', 'guadalajara'), ('08073', 'Cornellà de Llobregat', 'cornella'),
    ('04902', 'El Ejido', 'el-ejido'), ('46244', 'Torrent', 'torrent'), ('11031', 'San Fernando', 'san-fernando'),
    ('11015', 'Chiclana de la Frontera', 'chiclana'),
    # de la 81 a la 580 (Nacho, 12-12: «Haz otros 50» y, enseguida, «Haz 500»)
    ('28115', 'Pozuelo de Alarcón', 'pozuelo-de-alarcon'), ('11027', 'El Puerto de Santa María', 'el-puerto-de-santa-maria'), ('38006', 'Arona', 'arona'),
    ('29094', 'Vélez-Málaga', 'velez-malaga'), ('28161', 'Valdemoro', 'valdemoro'), ('45168', 'Toledo', 'toledo'), ('52001', 'Melilla', 'melilla'),
    ('08200', 'Sant Boi de Llobregat', 'sant-boi'), ('29054', 'Fuengirola', 'fuengirola'), ('03099', 'Orihuela', 'orihuela'),
    ('45165', 'Talavera de la Reina', 'talavera-de-la-reina'), ('46131', 'Gandia', 'gandia'), ('51001', 'Ceuta', 'ceuta'),
    ('36038', 'Pontevedra', 'pontevedra'), ('08184', 'Rubí', 'rubi'), ('08113', 'Manresa', 'manresa'), ('03031', 'Benidorm', 'benidorm'),
    ('29051', 'Estepona', 'estepona'), ('30027', 'Molina de Segura', 'molina-de-segura'), ('28049', 'Coslada', 'coslada'),
    ('35022', 'Santa Lucía de Tirajana', 'santa-lucia-de-tirajana'), ('29025', 'Benalmádena', 'benalmadena'), ('34120', 'Palencia', 'palencia'),
    ('41004', 'Alcalá de Guadaíra', 'alcala-de-guadaira'), ('46190', 'Paterna', 'paterna'), ('13034', 'Ciudad Real', 'ciudad-real'),
    ('33004', 'Avilés', 'aviles'), ('48044', 'Getxo', 'getxo'), ('46220', 'Sagunto', 'sagunto'), ('28080', 'Majadahonda', 'majadahonda'),
    ('08307', 'Vilanova i la Geltrú', 'vilanova-i-la-geltru'), ('29901', 'Torremolinos', 'torremolinos'), ('35004', 'Arrecife', 'arrecife'),
    ('08056', 'Castelldefels', 'castelldefels'), ('11032', 'Sanlúcar de Barrameda', 'sanlucar-de-barrameda'), ('08301', 'Viladecans', 'viladecans'),
    ('28047', 'Collado Villalba', 'collado-villalba'), ('28022', 'Boadilla del Monte', 'boadilla-del-monte'), ('08169', 'El Prat de Llobregat', 'el-prat'),
    ('08096', 'Granollers', 'granollers'), ('15036', 'Ferrol', 'ferrol'), ('11022', 'La Línea de la Concepción', 'la-linea'),
    ('20045', 'Irun', 'irun'), ('24115', 'Ponferrada', 'ponferrada'), ('28013', 'Aranjuez', 'aranjuez'), ('03009', 'Alcoy', 'alcoy'),
    ('28014', 'Arganda del Rey', 'arganda-del-rey'), ('03122', 'San Vicente del Raspeig', 'san-vicente-del-raspeig'),
    ('28045', 'Colmenar Viejo', 'colmenar-viejo'), ('06083', 'Mérida', 'merida'),
]
CODS = [c for c, *_ in CIUDADES]


def familia(a, nombre=''):
    """Familia de una candidatura municipal, de 1979 a 2023. Lo que no encaja es «local»: lleva sus propias siglas."""
    a, nm = str(a).upper().strip().replace('.', ''), str(nombre).upper()
    if re.match(r'^(PP\b|PP-|AP\b|AP-|CD\b|CP\b|AP-PDP)', a) or 'PARTIDO POPULAR' in nm or 'ALIANZA POPULAR' in nm or 'COALICIÓN POPULAR' in nm:
        return 'PP'
    if a == 'UPN' or 'UNIÓN DEL PUEBLO NAVARRO' in nm or 'UNION DEL PUEBLO NAVARRO' in nm:
        return 'UPN'
    if 'PSOE' in a or re.match(r'^PSC|^PSE|^PSDEG|^PSIB|^PSN', a) or 'PARTIT DELS SOCIALISTES' in nm or 'PARTIDO SOCIALISTA OBRERO' in nm:
        return 'PSOE'
    if a == 'VOX' or a.startswith('VOX '):
        return 'VOX'
    if a == 'UCD' or re.search(r'(^|-)UCD\b', a) or 'UNIÓN DE CENTRO DEMOCRÁTICO' in nm or 'UNION DE CENTRO DEMOCRATICO' in nm:
        return 'UCD'
    if a.startswith('CDS') or 'CENTRO DEMOCRÁTICO Y SOCIAL' in nm or 'CENTRO DEMOCRATICO Y SOCIAL' in nm:
        return 'CDS'
    # «Ciudadanos por Jávea», «Ciudadanos de Lorca»… son listas locales; C.S. en 1991 era «Ciutadellencs a la Sala»
    cs_sig = a in ('CS', "C'S", 'CS-') or a.startswith('CS-')
    cs_nm = (nm.lstrip('0123456789- ').startswith(('CIUDADANOS', 'CIUTADANS', 'CITADANS'))
             and any(k in nm for k in ('PARTIDO DE LA CIUDADAN', 'PARTIT DE LA CIUTADAN', 'PARTIDO CIUDADANIA'))) or nm.startswith('CIUDADANOS-TÚ ARAGÓN') \
        or (nm.startswith('CIUDADANOS') and ('BALEARES' in nm or 'BALEARS' in nm))
    if (cs_sig and (not nm or any(k in nm for k in ('CIUDADAN', 'CIUTADAN', 'CITADAN')))) or cs_nm:
        return 'CS'
    if nm.lstrip('0123456789- ').startswith(('CIUDADAN', 'CIUTADAN', 'CITADAN')):
        return 'LOCAL'   # CIUCA, CiudaLor, C.U.PO.… no son CiU, ni la CUP, ni CC
    if a.startswith('UPYD') or 'UNIÓN PROGRESO Y DEMOCRACIA' in nm:
        return 'UPYD'
    if re.search(r'BILDU|^HB$|^EH$|^EHB|BATASUNA', a) or 'BILDU' in nm:
        return 'BILDU'
    if 'PNV' in a or a.startswith('EAJ'):
        return 'PNV'
    if a.startswith('ERC') or a.startswith('ESQUERRA') or 'ESQUERRA REPUBLICANA' in nm:
        return 'ERC'
    if a == 'EA' or a.startswith('EA-') or 'EUSKO ALKARTASUNA' in nm:
        return 'EA'
    if a.startswith('CIU') or a.startswith('JUNTS') or a.startswith('JXCAT') or a.startswith('TRIAS') or nm.startswith('JUNTS') or 'CONVERGÈNCIA I UNIÓ' in nm:
        return 'JUNTS'
    if a.startswith('CUP'):
        return 'CUP'
    if a in ('BNG', 'BNPG') or 'BLOQUE NACIONALISTA GALEGO' in nm:
        return 'BNG'
    if a in ('CCA', 'CC', 'CC-PNC', 'ATI') or a.startswith('CC-') or 'COALICIÓN CANARIA' in nm:
        return 'CC'
    if re.search(r'^IPC$|^PCE|^PSUC|^IU\b|^IU-|IZQUIERDA UNIDA|^IC\b|^IC-|^ICV|^EUIA|^EB-|^EB$|^EUPV|^EU\b|^ESQUERRA UNIDA|^EZKER|^PCPV|^PCPE\b|^PCIB', a + ' ' + nm[:1] ) \
            or 'IZQUIERDA UNIDA' in nm or 'EZKER ANITZA' in nm or 'EZKER BATUA' in nm or 'PARTIDO COMUNISTA DE ESPAÑA' in nm or 'INICIATIVA PER CATALUNYA' in nm or 'PARTIT COMUNISTA' in nm:
        return 'IU'
    if re.search(r'PODEMOS|^PODEM\b|^PODEM-|UNIDES PODEM|^COMUNS|^BCOMU|^BCN EN COM|EN COMÚ|MÁS MADRID|MAS MADRID|^MM\b|COMPROMÍS\b|COMPROMIS\b|\bPUEDE\b|^SUMAR|AHORA MADRID|^AM$|ZARAGOZA EN COMÚN|^ZEC|^VTLP|TOMA LA PALABRA|MAREA|ADELANTE|CON MÁLAGA|CONMÁLAGA|CONTIGO(?! AVANZAMOS)|^EUSKAL HERRIA$|^DRAGO|NUEVA CANARIAS|^NC\b|^NC-|^MÉS|^MES\b|^MES-|GUANYEM|^ELKARREKIN', a + ' ' + nm):
        return 'IZQ'
    return 'LOCAL'


def mun_antiguas():
    out = {}
    for y in (1979, 1983, 1987, 1991, 1995, 1999, 2003, 2007):
        d = pd.read_csv(X + f'M{y}_municipios.csv', dtype={'mun_code': str})
        d = d[d.mun_code.isin(CODS)]
        for c, g in d.groupby('mun_code'):
            r = g.iloc[0]
            listas = [[str(s), str(nm), int(v), familia(s, nm)] for s, nm, v in zip(g.siglas, g.nombre, g.votos)]
            out.setdefault(c, {})[str(y)] = dict(censo=int(r.censo), votantes=int(r.votantes), blancos=int(r.blancos), nulos=int(r.nulos),
                                                listas=sorted(listas, key=lambda f: -f[2]))
    return out


def mun_mesas(y):
    ps = pd.read_parquet(X + f'raw_poll_stations_M{y}.parquet')
    cp = pd.read_parquet(X + f'raw_candidacies_poll_M{y}.parquet')
    cn = pd.read_parquet(X + f'raw_candidacies_M{y}.parquet')
    for d in (ps, cp):
        d['mun'] = d.cod_INE_prov + d.cod_INE_mun
        d['sec'] = d.mun + d.cod_mun_district + d.cod_sec
    ps, cp = ps[ps.mun.isin(CODS)], cp[cp.mun.isin(CODS)]
    return ps, cp.merge(cn, on='id_candidacies')


def mun_nuevas():
    out, secc = {}, {}
    for y in (2011, 2015, 2019, 2023):
        ps, cp = mun_mesas(y)
        T = ps.groupby('mun')[['census_INE', 'blank_ballots', 'invalid_ballots', 'party_ballots']].sum()
        V = cp.groupby(['mun', 'id_candidacies', 'abbrev_candidacies', 'name_candidacies']).ballots.sum().reset_index()
        for c, g in V.groupby('mun'):
            t = T.loc[c]
            listas = [[str(s), str(nm), int(v), familia(s, nm)] for s, nm, v in zip(g.abbrev_candidacies, g.name_candidacies, g.ballots) if v > 0]
            # En 2015 los ficheros de Interior no cuadran del todo: la suma de las listas difiere del total de votos a candidaturas
            # de las mesas en hasta 179 votos (Sevilla); en 2011, en hasta 4 (Guadalajara y Santiago). Mandan los votos de cada lista.
            assert abs(sum(f[2] for f in listas) - t.party_ballots) <= {2015: 200, 2011: 10}.get(y, 0), (c, y)
            out.setdefault(c, {})[str(y)] = dict(censo=int(t.census_INE), votantes=int(t.blank_ballots + t.invalid_ballots + sum(f[2] for f in listas)),
                                                blancos=int(t.blank_ballots), nulos=int(t.invalid_ballots), listas=sorted(listas, key=lambda f: -f[2]))
        if y in (2019, 2023):   # por sección: censo, votantes, blancos y votos de cada lista
            S = ps.groupby('sec')[['census_INE', 'blank_ballots', 'invalid_ballots', 'party_ballots']].sum()
            SV = cp.groupby(['sec', 'abbrev_candidacies']).ballots.sum().unstack(fill_value=0)
            secc[y] = (S, SV)
    return out, secc


GEN_FAM = ['PP', 'PSOE', 'VOX', 'SUMAR', 'CS', 'UPYD', 'ERC', 'JUNTS', 'PNV', 'BILDU', 'BNG', 'CC', 'UCD', 'CDS', 'OTROS']


def generales():
    out = {}
    h = pd.read_csv(RAIZ / 'generales-2026/descargas/municipios_historico.csv', dtype={'mun_code': str}, low_memory=False).set_index('mun_code')
    m = pd.read_csv(RAIZ / 'generales-2026/descargas/municipios.csv', dtype={'mun_code': str}, low_memory=False).set_index('mun_code')
    for c in CODS:
        g = {}
        for df in (h, m):
            for e in sorted({k[:7] for k in df.columns if re.match(r'^\d{4}_\d\d_part$', k)}):
                if f'{e}_vPP' not in df or c not in df.index or pd.isna(df.at[c, f'{e}_votantes']):
                    continue
                g[e] = dict(censo=int(df.at[c, f'{e}_censo']), votantes=int(df.at[c, f'{e}_votantes']),
                            pct={f: round(100 * float(df.at[c, f'{e}_{f}']), 3) for f in GEN_FAM if df.at[c, f'{e}_{f}'] == df.at[c, f'{e}_{f}'] and df.at[c, f'{e}_{f}'] > 0},
                            votos={f: int(df.at[c, f'{e}_v{f}']) for f in GEN_FAM if df.at[c, f'{e}_v{f}'] == df.at[c, f'{e}_v{f}'] and df.at[c, f'{e}_v{f}'] > 0},
                            gana=str(df.at[c, f'{e}_gana']))
        out[c] = g
    return out


def padron():
    """Las tablas del INE dan el nombre, no el código: cada serie se casa con su municipio por las cifras oficiales de 2022 y 2026,
    que tienen que coincidir con las de municipales_23m.csv (comprobado en las 30)."""
    P = json.load(open(PADRON, encoding='utf-8'))
    M = pd.read_csv(RAIZ / 'actualidad/src/resumenes/datos/municipales_23m.csv', dtype={'cod': str}).set_index('cod')
    out = {}
    for filas in P.values():
        for nombre, serie in filas:
            for c in CODS:
                if serie.get('2026') == M.at[c, 'pob26'] and serie.get('2022') == M.at[c, 'pob22']:
                    d = {int(k): int(v) for k, v in serie.items() if v is not None}
                    assert out.get(c, d) == d, c   # Ceuta y Melilla salen dos veces (la provincia y el municipio), con la misma serie
                    out[c] = d
    assert len(out) == len(CODS), sorted(set(CODS) - set(out))
    return out


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    MA = mun_antiguas()
    MN, SECC = mun_nuevas()
    GE = generales()
    PA = padron()
    CR = '/mnt/project-files/cruces-29n/'
    G23 = pd.read_csv(CR + 'datos/resultados_2023_07.csv', dtype={'tract_code': str, 'mun_code': str})
    G26 = pd.read_csv(CR + 'datos/resultados_2026_11.csv', dtype={'tract_code': str, 'mun_code': str})
    COV = pd.read_csv(CR + 'datos/covariables_2026.csv', dtype={'tract_code': str, 'mun_code': str}, low_memory=False)
    VARS = ['renta_anyo', 'renta_uc', 'pobreza', 'edad_media', 'mayores65', 'menores18', 'poblacion', 'nacidos_fuera', 'extranjeros',
            'est_superior', 'est_primaria', 'censo_est_anyo', 'ocup_alta', 'ocup_elemental', 'paro', 'alq_m2_pisos']
    RARAS = set(pd.read_csv(CR + 'salida/2026_11/raras.csv', dtype=str).tract_code)
    SOLO = sys.argv[2:] or CODS
    for c, corto, slug in CIUDADES:
        if c not in SOLO:
            continue
        mun = {**MA.get(c, {}), **MN.get(c, {})}
        d = dict(cod=c, nombre=corto, slug=slug, municipales=mun, generales=GE[c], padron=PA.get(c, {}))
        # secciones de las municipales de 2019 y 2023
        for y, (S, SV) in SECC.items():
            s = S[S.index.str[:5] == c]
            v = SV.loc[SV.index.str[:5] == c]
            v = v.loc[:, v.sum() > 0]
            d[f'secciones_M{y}'] = {t: [int(r.census_INE), int(r.blank_ballots + r.invalid_ballots + r.party_ballots), int(r.blank_ballots),
                                        {k: int(x) for k, x in v.loc[t].items() if x > 0} if t in v.index else {}] for t, r in s.iterrows()}
        for k, df in (('secciones_G2023', G23), ('secciones_G2026', G26)):
            sub = df[df.mun_code == c].drop(columns=['mun_code']).set_index('tract_code')
            sub = sub.loc[:, (sub != 0).any()]
            d[k] = {t: {a: int(b) for a, b in r.items() if b} for t, r in sub.iterrows()}
        cv = COV[COV.mun_code == c].set_index('tract_code')[VARS]
        d['covariables'] = {t: {a: (round(float(b), 4) if b == b else None) for a, b in r.items()} for t, r in cv.iterrows()}
        d['raras_29n'] = sorted(t for t in RARAS if t[:5] == c)
        (OUT / f'{c}.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        print(c, corto, sorted(mun), len(d['generales']), len(d['padron']), len(d['secciones_M2023']))
