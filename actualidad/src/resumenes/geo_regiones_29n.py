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
}

if __name__ == '__main__':
    for f, (provs, lat, umbral) in REGIONES.items():
        if len(sys.argv) > 1 and f not in sys.argv[1:]:
            continue
        cam, H = caminos(provs, W=640, lat=lat, umbral=umbral)
        json.dump({'W': 640, 'H': H, 'pen': cam}, open(SALIDA / f, 'w'), separators=(',', ':'))
        print(f, len(cam), 'municipios', (SALIDA / f).stat().st_size // 1024, 'KB')
