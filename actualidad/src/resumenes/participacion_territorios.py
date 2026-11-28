"""Participación del 29N por comunidad: la lista de las 18 piezas y sus títulos fijos. Lo importan participacion_ccaa_29n.py
(que escribe las piezas) y construir.py (que las registra), sin cargar datos."""

# nombre, slug, «en …», provincias, slug de «El mapa electoral de…»
CCAA = [
    ('Andalucía', 'andalucia', 'en Andalucía', ['04', '11', '14', '18', '21', '23', '29', '41'], 'mapa-electoral-andalucia-29n'),
    ('Aragón', 'aragon', 'en Aragón', ['22', '44', '50'], 'mapa-electoral-aragon-29n'),
    ('Asturias', 'asturias', 'en Asturias', ['33'], 'mapa-electoral-asturias-29n'),
    ('Baleares', 'baleares', 'en Baleares', ['07'], 'mapa-electoral-baleares-29n'),
    ('Canarias', 'canarias', 'en Canarias', ['35', '38'], 'mapa-electoral-canarias-29n'),
    ('Cantabria', 'cantabria', 'en Cantabria', ['39'], 'mapa-electoral-cantabria-29n'),
    ('Castilla y León', 'castilla-y-leon', 'en Castilla y León', ['05', '09', '24', '34', '37', '40', '42', '47', '49'], 'mapa-electoral-castilla-y-leon-29n'),
    ('Castilla-La Mancha', 'castilla-la-mancha', 'en Castilla-La Mancha', ['02', '13', '16', '19', '45'], 'mapa-electoral-castilla-la-mancha-29n'),
    ('Cataluña', 'cataluna', 'en Cataluña', ['08', '17', '25', '43'], 'mapa-electoral-cataluna-29n'),
    ('Comunitat Valenciana', 'comunitat-valenciana', 'en la Comunitat Valenciana', ['03', '12', '46'], 'mapa-electoral-comunitat-valenciana-29n'),
    ('Extremadura', 'extremadura', 'en Extremadura', ['06', '10'], 'mapa-electoral-extremadura-29n'),
    ('Galicia', 'galicia', 'en Galicia', ['15', '27', '32', '36'], 'mapa-electoral-galicia-29n'),
    ('Madrid', 'madrid', 'en la Comunidad de Madrid', ['28'], 'mapa-electoral-madrid-29n'),
    ('Murcia', 'murcia', 'en la Región de Murcia', ['30'], 'mapa-electoral-murcia-29n'),
    ('Navarra', 'navarra', 'en Navarra', ['31'], 'mapa-electoral-navarra-29n'),
    ('País Vasco', 'pais-vasco', 'en el País Vasco', ['01', '20', '48'], 'mapa-electoral-pais-vasco-29n'),
    ('La Rioja', 'la-rioja', 'en La Rioja', ['26'], 'mapa-electoral-la-rioja-29n'),
    ('Ceuta y Melilla', 'ceuta-y-melilla', 'en Ceuta y Melilla', ['51', '52'], 'mapa-electoral-ceuta-melilla-29n'),
]
assert sorted(c for x in CCAA for c in x[3]) == [f'{i:02d}' for i in range(1, 53)]
slug_de = lambda c: f'participacion-elecciones-generales-2026-{c[1]}'


def titulos(c):
    """Título y entradilla fijos (Nacho, 28-11: se publican por la mañana y no cambian con los avances). construir.py los copia."""
    return (f'Participación {c[2]} en las elecciones generales 2026: a las 14.00 y a las 18.00',
            f'Los avances de Interior {c[2]}, ' + ('en cada ciudad' if c[1] == 'ceuta-y-melilla' else ('provincia a provincia, ' if len(c[3]) > 1 else '') + 'municipio a municipio')
            + ' y por secciones, frente a la misma hora de 2023, '
            'y lo que votaron en 2023 los barrios donde más sube y más baja la participación.')



def registro(fecha, actualizado):
    """Las 18 entradas de construir.py (más la de España, aparte)."""
    out = []
    for c in CCAA:
        t, d = titulos(c)
        out.append(dict(slug=slug_de(c), fecha=fecha, actualizado=actualizado, titulo=t, descripcion=d, serie='29n', figura=0, lugar=c[0],
                        mapa=c[4], nombre=c[0], en=c[2], pluri=len(c[3]) > 1))
    return out
