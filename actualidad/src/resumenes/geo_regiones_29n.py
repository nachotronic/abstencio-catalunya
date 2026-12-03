"""Geometrías más finas que geo.json para los mapas de mapa29n que muestran solo unas provincias.

geo.json simplifica toda España con un umbral de 3,5; para una comunidad o dos provincias se ve tosco.
Cada fichero sale de mapa_ccaa.caminos() con un umbral menor y se usa con la opción geo de mapa29n.
Uso: python3 geo_regiones_29n.py  (escribe en actualidad/datos-29n/)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from mapa_ccaa import caminos

SALIDA = Path(__file__).resolve().parents[2] / 'datos-29n'
REGIONES = {
    'geo-cataluna.json': (['08', '17', '25', '43'], 41.7, .8),    # pieza de los municipios que aciertan en Cataluña
    'geo-caceres.json': (['10'], 39.7, .6),                       # Atlas: Cáceres
    'geo-cadiz-sevilla.json': (['11', '41'], 37.0, .6),           # Atlas: Trebujena y Jerez
    'geo-andalucia.json': (['04', '11', '14', '18', '21', '23', '29', '41'], 37.4, 1.6),   # Atlas: Vícar y Almonte
    'geo-gran-canaria.json': (['35001', '35002', '35005', '35006', '35008', '35009', '35011', '35012', '35013', '35016', '35019', '35020',
                               '35021', '35022', '35023', '35025', '35026', '35027', '35031', '35032', '35033'], 28.0, .4),   # Atlas: Gáldar
    'geo-gipuzkoa.json': (['20', '31250', '31153'], 43.1, .5),    # Atlas: Irun (Gipuzkoa, más Bera y Lesaka, en Navarra)
}

if __name__ == '__main__':
    for f, (provs, lat, umbral) in REGIONES.items():
        if len(sys.argv) > 1 and f not in sys.argv[1:]:
            continue
        cam, H = caminos(provs, W=640, lat=lat, umbral=umbral)
        json.dump({'W': 640, 'H': H, 'pen': cam}, open(SALIDA / f, 'w'), separators=(',', ':'))
        print(f, len(cam), 'municipios', (SALIDA / f).stat().st_size // 1024, 'KB')
