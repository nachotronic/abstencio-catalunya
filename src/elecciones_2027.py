"""Páginas «Elecciones <comunidad> 2027»: /elecciones/autonomicas-2027/<comunidad>/.

Una página por cada comunidad que vota el 23 de mayo de 2027 con lo que busca quien escribe «elecciones madrid 2027»:
cuándo se vota, qué se elige y dónde está la mayoría, quién gobierna, quién se presenta (solo lo anunciado, con la
fuente y su fecha), qué dicen las encuestas (la misma mediana que /encuestas/autonomicas-2027/) y el resultado de 2023.
Las páginas de territorio (/elecciones/<comunidad>/) se quedan como están: hablan de las generales.

Decisión de Nacho del 17-12-2026 (plan «SEO y GEO para el 23-M»). Primero, muestra con Madrid y Asturias.

Las cifras de 2023 son las oficiales de cada comunidad; donde la web oficial no se puede abrir desde la nube se cotejan
dos fuentes y se dice en FUENTES_2023. Cada candidatura lleva la noticia que la anuncia: si no hay anuncio, no se pone.

Uso, desde la raíz:  python3 src/elecciones_2027.py
Escribe las páginas, las añade a elecciones/sitemap.xml y les pone iconos y tipografía de titulares (iconos.py y
titulares.py). territorios.py, que reescribe ese sitemap, también las incluye.
"""
import html, importlib.util, json, pathlib, re, sys
from datetime import date

sys.dont_write_bytecode = True
RAIZ = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('encuestas_autonomicas', RAIZ / 'encuestas/src/autonomicas.py')
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)   # mediana de las encuestas, colores y nombres de partido
c = A.c                       # cabecera, nav, estilos y fechas de /encuestas/
e = html.escape

RUTA = 'elecciones/autonomicas-2027'
URL = f'{c.BASE}/{RUTA}/'
PUBLICADO = '2026-12-21'   # Madrid y Asturias; las demás llevan su fecha en 'publicado'
ACTUALIZADO = '2026-12-28'
pc = lambda v, d=1: f'{v:.{d}f}'.replace('.', ',') + ' %'
num = lambda n: f'{n:,}'.replace(',', '.')

# ---------- datos de cada comunidad ----------
# r2023: votos de cada candidatura (y escaños); 'otros' = resto de candidaturas sin escaño; válidos incluye el voto en blanco.
CCAA = {
    'comunidad-de-madrid': dict(
        nombre='Comunidad de Madrid', corto='Madrid', territorio='madrid', capital='madrid',
        titulo='Elecciones Comunidad de Madrid 2027: candidatos y encuestas',
        h1='Elecciones a la Asamblea de Madrid del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 la Comunidad de Madrid elige 143 diputados; la mayoría absoluta está en 72. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='la Asamblea de Madrid', escanos=143, mayoria=72, escanos_23=135, mayoria_23=68,
        reparto='Toda la comunidad es una sola circunscripción, y solo reparten escaños las listas que pasan del 5 % de los votos válidos. '
                'La Asamblea tiene un diputado por cada 50.000 habitantes: con el padrón de 2026 pasa de 135 a 143.',
        gobierno=('Isabel Díaz Ayuso (PP), presidenta desde 2019. Gobierna sola: el PP sacó 70 de los 135 escaños en 2023, '
                  'dos por encima de la mayoría absoluta.'),
        r2023=dict(votantes=3413819, participacion=65.49, nulos=34342, blancos=35107, validos=3379477,
                   listas=[('PP', 'PP', 1599186, 70), ('MM-VQ', 'Más Madrid', 620631, 27), ('PSOE', 'PSOE', 614296, 27),
                           ('VOX', 'Vox', 248379, 11), ('PODEMOS-IU-AV', 'Podemos-IU-Alianza Verde', 161032, 0),
                           ('CS', 'Ciudadanos', 52925, 0), ('PACMA', 'PACMA', 23451, 0)]),
        fuentes_2023=[('https://es.wikipedia.org/wiki/Elecciones_a_la_Asamblea_de_Madrid_de_2023',
                       'Wikipedia, elecciones a la Asamblea de Madrid de 2023 (cita el escrutinio de la Comunidad de Madrid)'),
                      ('https://www.bocm.es/boletin/CM_Orden_BOCM/2023/06/09/BOCM-20230609-72.PDF',
                       'BOCM, 9-6-2023: resultados oficiales de la Junta Electoral')],
        candidatos=[
            ('PP', 'Isabel Díaz Ayuso', 'Presidenta desde 2019. En mayo de 2025, preguntada por 2027, dijo que «no tiene previsto dejarlo».',
             'https://www.ultimahora.es/noticias/comunidades/2025/05/31/2398777/reivindica-gestion-madrid-centrada-gobernar-horizonte-puesto-continuidad-ayuso-2027.html',
             'Europa Press, 31-5-2025'),
            ('PSOE', 'Óscar López', 'Proclamado candidato el 11 de julio de 2026, sin votación: la otra aspirante no reunió los avales.',
             'https://www.elindependiente.com/espana/2026/07/11/oscar-lopez-sera-el-candidato-del-psoe-a-la-comunidad-de-madrid-tras-no-lograr-avales-su-rival-en-las-primarias/',
             'El Independiente, 11-7-2026'),
            ('MM-VQ', 'Mónica García', 'Encabeza la candidatura «En Madrid hay partido» que la dirección de Más Madrid presentó a sus primarias el 19 de junio de 2026.',
             'https://www.eldiario.es/politica/ultima-hora-actualidad-politica-directo_6_13316688_1123661.html', 'elDiario.es, 19-6-2026'),
            ('PODEMOS', 'Ione Belarra', 'Anunció el 13 de junio de 2026 que será la candidata de Podemos a la Comunidad.',
             'https://www.eldiario.es/politica/ione-belarra-sera-candidata-comunidad-madrid_1_13299542.html', 'elDiario.es, 13-6-2026')],
        sin_candidato='De Vox no hemos encontrado ningún anuncio de candidatura.',
        piezas=[('asamblea-madrid-143-diputados-23m', 'La Asamblea'), ('madrid-mas-madrid-psoe-empate-27-23m', 'Rarezas del 23-M')],
    ),
    'asturias': dict(
        nombre='Asturias', corto='Asturias', territorio='asturias', capital='oviedo',
        titulo='Elecciones Asturias 2027: candidatos y encuestas',
        h1='Elecciones a la Junta General de Asturias del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 Asturias elige los 45 diputados de la Junta General; la mayoría absoluta está en 23. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='la Junta General del Principado', escanos=45, mayoria=23, escanos_23=45, mayoria_23=23,
        reparto='Se vota en tres circunscripciones. En 2023 la central eligió 34 diputados; la occidental, 6, y la oriental, 5.',
        gobierno=('Adrián Barbón (PSOE), presidente desde 2019. Gobierna en coalición con Convocatoria por Asturies (IU, Más País e '
                  'Izquierda Asturiana); fue investido en 2023 con 23 votos, los justos, gracias al escaño de Podemos.'),
        r2023=dict(votantes=545002, participacion=56.85, nulos=7979, blancos=9523, validos=537023,
                   listas=[('PSOE', 'PSOE', 195999, 19), ('PP', 'PP', 175131, 17), ('VOX', 'Vox', 54273, 4),
                           ('IU-MP-IAS', 'Convocatoria por Asturies', 40774, 3), ('PODEMOS', 'Podemos', 21052, 1),
                           ('FORO', 'Foro', 19652, 1)]),
        fuentes_2023=[('https://es.wikipedia.org/wiki/Elecciones_a_la_Junta_General_del_Principado_de_Asturias_de_2023',
                       'Wikipedia, elecciones a la Junta General de 2023 (cita el escrutinio del Principado)'),
                      ('https://www.idpbarcelona.net/docs/public/iccaa/2023/asturias_2023.pdf',
                       'Instituto de Derecho Público, Informe Comunidades Autónomas 2023: Asturias')],
        candidatos=[
            ('PSOE', 'Adrián Barbón', 'Presidente desde 2019. Confirmó el 12 de septiembre de 2026 que se presenta a la reelección.',
             'https://www.diariodeleon.es/nacional/260912/2097148/adrian-barbon-confirma-presentara-elecciones-autonomicas-2027.html',
             'EFE, 12-9-2026')],
        sin_candidato='Del PP, Vox, Convocatoria por Asturies, Podemos y Foro no hemos encontrado un anuncio formal de candidatura.',
        piezas=[('asturias-barbon-mayoria-escano-podemos-23m', 'Rarezas del 23-M')],
    ),
    'illes-balears': dict(
        nombre='Illes Balears', corto='Baleares', territorio='baleares', capital='palma',
        titulo='Elecciones Baleares 2027: candidatos y encuestas',
        h1='Elecciones al Parlament de las Illes Balears del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 las Illes Balears eligen los 59 diputados del Parlament; la mayoría absoluta está en 30. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='el Parlament balear', escanos=59, mayoria=30, escanos_23=59, mayoria_23=30,
        reparto='Se vota por islas: Mallorca elige 33 diputados; Menorca, 13; Eivissa, 12, y Formentera, 1.',
        gobierno=('Marga Prohens (PP), presidenta desde 2023. El PP gobierna en solitario con 25 de los 59 escaños; Vox, que lo apoyaba '
                  'desde fuera del Govern, pasó a la oposición en julio de 2024.'),
        r2023=dict(votantes=456505, participacion=55.11, nulos=5861, blancos=7207, validos=450644,
                   listas=[('PP', 'PP', 161267, 25), ('PSOE', 'PSIB-PSOE', 119540, 18), ('VOX', 'Vox', 62637, 8),
                           ('MÉS', 'Més per Mallorca', 37651, 4), ('EUIB-PODEMOS', 'Unidas Podemos', 19980, 1), ('EL PI', 'El Pi', 17089, 0),
                           ('MxME', 'Més per Menorca', 6486, 2), ('CS', 'Ciudadanos', 6097, 0), ('SA UNIÓ', 'Sa Unió de Formentera', 1747, 1)]),
        fuentes_2023=[('https://www.caib.es/sites/processoselectorals/ca/resultats_al_parlament_-64479/archivopub.do?ctrl=MCRST10385ZI550820&id=550820',
                       'Govern de les Illes Balears, resultados definitivos de las autonómicas de 2023'),
                      ('https://es.wikipedia.org/wiki/Elecciones_al_Parlamento_de_las_Islas_Baleares_de_2023', 'Wikipedia, elecciones al Parlamento balear de 2023')],
        candidatos=[
            ('PSOE', 'Rosario Sánchez', 'Proclamada candidata sin votación, como única aspirante, según el informe de primarias del PSOE del 11 de julio de 2026.',
             'https://www.elindependiente.com/wp-content/uploads/2026/07/Primarias_PSOE_procesosresueltos_pendientes_julio2026.pdf',
             'informe del PSOE publicado por El Independiente, 11-7-2026')],
        sin_candidato='Del PP, Vox y Més no hemos encontrado un anuncio formal de candidatura.',
        piezas=[], publicado='2026-12-28',
    ),
    'canarias': dict(
        nombre='Canarias', corto='Canarias', territorio='canarias', capital='las-palmas-de-gran-canaria',
        titulo='Elecciones Canarias 2027: candidatos y encuestas',
        h1='Elecciones al Parlamento de Canarias del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 Canarias elige los 70 diputados de su Parlamento; la mayoría absoluta está en 36. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='el Parlamento de Canarias', escanos=70, mayoria=36, escanos_23=70, mayoria_23=36,
        reparto=('Se vota dos veces: una lista en cada isla, que reparten 61 escaños, y una lista para toda Canarias, que reparte 9. '
                 'Los votos de 2023 de esta página son los de las listas insulares; los escaños, los totales.'),
        gobierno=('Fernando Clavijo (Coalición Canaria), presidente desde 2023. Gobierna en coalición con el PP, aunque el PSOE fue '
                  'el más votado en 2023.'),
        r2023=dict(votantes=929911, participacion=52.00, nulos=17694, blancos=15947, validos=912217,
                   listas=[('PSOE', 'PSOE', 247811, 23), ('CCa', 'Coalición Canaria', 201401, 19), ('PP', 'PP', 176308, 15),
                           ('NC-BC', 'Nueva Canarias', 72372, 5), ('VOX', 'Vox', 71740, 4), ('USP', 'Unidas Sí Podemos', 35777, 0),
                           ('DVC', 'Drago Verdes Canarias', 28899, 0), ('ASG', 'ASG', 6765, 3), ('AHI', 'AHI', 1660, 1)]),
        fuentes_2023=[('https://sede.gobiernodecanarias.org/boc/boc-a-2023-121-2027.pdf',
                       'BOC, 22-6-2023: resultados oficiales de la Junta Electoral de Canarias'),
                      ('https://es.wikipedia.org/wiki/Elecciones_al_Parlamento_de_Canarias_de_2023', 'Wikipedia, elecciones al Parlamento de Canarias de 2023')],
        candidatos=[
            ('CCa', 'Fernando Clavijo', 'Coalición Canaria anunció el 25 de septiembre de 2026 que será su candidato; lo tenía que ratificar su Consejo Político Nacional el 3 de octubre.',
             'https://rtvc.es/clavijo-concurrira-como-candidato-de-cc-a-presidir-canarias-25-septiembre-2026/', 'RTVC, 25-9-2026'),
            ('PSOE', 'Ángel Víctor Torres', 'Secretario general del PSOE canario. El 14 de septiembre de 2026 anunció que se presentaba a las primarias para ser el candidato.',
             'https://diariodeavisos.elespanol.com/2026/09/torres-presidencia-canarias-2027/', 'Diario de Avisos, 14-9-2026')],
        sin_candidato='Del PP, Nueva Canarias y Vox no hemos encontrado un anuncio formal de candidatura.',
        piezas=[], publicado='2026-12-28',
    ),
    'cantabria': dict(
        nombre='Cantabria', corto='Cantabria', territorio='cantabria', capital='santander',
        titulo='Elecciones Cantabria 2027: candidatos y encuestas',
        h1='Elecciones al Parlamento de Cantabria del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 Cantabria elige los 35 diputados de su Parlamento; la mayoría absoluta está en 18. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='el Parlamento de Cantabria', escanos=35, mayoria=18, escanos_23=35, mayoria_23=18,
        reparto='Toda Cantabria es una sola circunscripción, y solo reparten escaños las listas que pasan del 5 % de los votos válidos.',
        gobierno=('María José Sáenz de Buruaga (PP), presidenta desde 2023. El PP gobierna en solitario con 15 de los 35 escaños; '
                  'fue investida con la abstención del PRC.'),
        r2023=dict(votantes=331413, participacion=65.31, nulos=6685, blancos=5809, validos=324728,
                   listas=[('PP', 'PP', 116198, 15), ('PRC', 'PRC', 67523, 8), ('PSOE', 'PSOE', 66917, 8), ('VOX', 'Vox', 35982, 4),
                           ('PODEMOS-IU', 'Podemos-IU', 13395, 0), ('CS', 'Ciudadanos', 7527, 0)]),
        fuentes_2023=[('https://www.cantabria.es/historico-resultados-elecciones', 'Gobierno de Cantabria, resultados de las elecciones al Parlamento'),
                      ('https://www.idpbarcelona.net/docs/public/iccaa/2023/cantabria_2023.pdf', 'Instituto de Derecho Público, Informe Comunidades Autónomas 2023: Cantabria')],
        candidatos=[
            ('PRC', 'Paula Fernández', 'Ganó las primeras primarias del PRC el 4 de mayo de 2025, con el 65,3 % de los votos, y sucede a Miguel Ángel Revilla como candidata.',
             'https://www.infobae.com/espana/agencias/2025/05/04/paula-fernandez-gana-las-primarias-del-prc-con-el-653-y-sucedera-a-revilla-como-candidata-a-las-autonomicas/',
             'Europa Press, 4-5-2025'),
            ('PSOE', 'Pedro Casares', 'Proclamado candidato sin votación, como único aspirante, según el informe de primarias del PSOE del 11 de julio de 2026.',
             'https://www.elindependiente.com/wp-content/uploads/2026/07/Primarias_PSOE_procesosresueltos_pendientes_julio2026.pdf',
             'informe del PSOE publicado por El Independiente, 11-7-2026')],
        sin_candidato='Del PP y Vox no hemos encontrado un anuncio formal de candidatura.',
        piezas=[('cantabria-prc-psoe-606-votos-23m', 'Rarezas del 23-M')], publicado='2026-12-28',
    ),
    'castilla-la-mancha': dict(
        nombre='Castilla-La Mancha', corto='Castilla-La Mancha', territorio='castilla-la-mancha', capital='toledo',
        titulo='Elecciones Castilla-La Mancha 2027: candidatos y encuestas',
        h1='Elecciones a las Cortes de Castilla-La Mancha del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 Castilla-La Mancha elige los 33 diputados de sus Cortes; la mayoría absoluta está en 17. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='las Cortes de Castilla-La Mancha', escanos=33, mayoria=17, escanos_23=33, mayoria_23=17,
        reparto='Se vota por provincias: Albacete, Ciudad Real, Cuenca, Guadalajara y Toledo.',
        gobierno='Emiliano García-Page (PSOE), presidente desde 2015. Gobierna con mayoría absoluta: 17 de los 33 escaños.',
        r2023=dict(votantes=1107507, participacion=69.60, nulos=19054, blancos=15570, validos=1088453,
                   listas=[('PSOE', 'PSOE', 490288, 17), ('PP', 'PP', 366312, 12), ('VOX', 'Vox', 139607, 4)]),
        fuentes_2023=[('https://docm.jccm.es/docm/descargarArchivo.do?ruta=2023/06/16/pdf/2023_5411.pdf&tipo=rutaDocm',
                       'DOCM, 16-6-2023: resultados oficiales de la Junta Electoral de Castilla-La Mancha'),
                      ('https://es.wikipedia.org/wiki/Elecciones_a_las_Cortes_de_Castilla-La_Mancha_de_2023', 'Wikipedia, elecciones a las Cortes de Castilla-La Mancha de 2023')],
        candidatos=[],
        nota_cand=('Emiliano García-Page no ha dicho todavía si se presenta. «No tengo tomada la decisión», dijo el 3 de junio de 2026.',
                   'https://www.elespanol.com/eldigitalcastillalamancha/region/20260603/page-sigue-pensandose-optar-no-reeleccion-hijos-imaginan-castilla-la-mancha-sin/1003744271500_0.html',
                   'El Español, 3-6-2026'),
        sin_candidato='Del PP, Vox y los demás partidos no hemos encontrado un anuncio formal de candidatura.',
        piezas=[('mayorias-absolutas-un-escano-clm-la-rioja-23m', 'Rarezas del 23-M')], publicado='2026-12-28',
    ),
    'comunitat-valenciana': dict(
        nombre='Comunitat Valenciana', corto='Comunitat Valenciana', territorio='comunidad-valenciana', capital='valencia',
        titulo='Elecciones Comunidad Valenciana 2027: candidatos y encuestas',
        h1='Elecciones a las Corts Valencianes del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 la Comunitat Valenciana elige los 99 diputados de las Corts; la mayoría absoluta está en 50. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='las Corts Valencianes', escanos=99, mayoria=50, escanos_23=99, mayoria_23=50,
        reparto='Se vota por provincias: Alicante, Castellón y Valencia. Solo reparten escaños las listas que pasan del 5 % de los votos válidos de toda la comunidad.',
        gobierno=('Juanfran Pérez Llorca (PP), president desde el 27 de noviembre de 2025, cuando fue investido con los votos del PP y Vox '
                  'tras la dimisión de Carlos Mazón. El PP gobierna en solitario desde que Vox salió del Consell en julio de 2024.'),
        r2023=dict(votantes=2498090, participacion=66.96, nulos=31104, blancos=31035, validos=2466986,
                   listas=[('PP', 'PP', 881893, 40), ('PSOE', 'PSPV-PSOE', 708142, 31), ('COMPROMÍS', 'Compromís', 357989, 15),
                           ('VOX', 'Vox', 310184, 13), ('UP-EUPV', 'Unides Podem', 88152, 0), ('CS', 'Ciudadanos', 37095, 0)]),
        fuentes_2023=[('https://es.wikipedia.org/wiki/Elecciones_a_las_Cortes_Valencianas_de_2023', 'Wikipedia, elecciones a las Corts Valencianes de 2023'),
                      ('https://www.idpbarcelona.net/docs/public/iccaa/2023/cvalenciana_2023.pdf', 'Instituto de Derecho Público, Informe Comunidades Autónomas 2023: Comunitat Valenciana')],
        candidatos=[
            ('PSOE', 'Diana Morant', 'Proclamada candidata sin votación, como única aspirante, según el informe de primarias del PSOE del 11 de julio de 2026.',
             'https://www.elindependiente.com/wp-content/uploads/2026/07/Primarias_PSOE_procesosresueltos_pendientes_julio2026.pdf',
             'informe del PSOE publicado por El Independiente, 11-7-2026')],
        sin_candidato='Del PP, Compromís y Vox no hemos encontrado un anuncio formal de candidatura.',
        piezas=[('provincia-valencia-municipales-23m', 'Municipales 2023')], publicado='2026-12-28',
    ),
    'region-de-murcia': dict(
        nombre='Región de Murcia', corto='Murcia', territorio='murcia', capital='murcia',
        titulo='Elecciones Región de Murcia 2027: candidatos y encuestas',
        h1='Elecciones a la Asamblea Regional de Murcia del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 la Región de Murcia elige los 45 diputados de la Asamblea Regional; la mayoría absoluta está en 23. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='la Asamblea Regional', escanos=45, mayoria=23, escanos_23=45, mayoria_23=23,
        reparto='Toda la región es una sola circunscripción, y solo reparten escaños las listas que pasan del 3 % de los votos válidos.',
        gobierno=('Fernando López Miras (PP), presidente desde 2017. Fue investido en septiembre de 2023 con los votos de Vox, que entró '
                  'en el Gobierno; el PP gobierna en solitario desde que Vox salió en julio de 2024.'),
        r2023=dict(votantes=694906, participacion=63.26, nulos=10038, blancos=8263, validos=684817,
                   listas=[('PP', 'PP', 293051, 21), ('PSOE', 'PSOE', 175505, 13), ('VOX', 'Vox', 121321, 9),
                           ('PODEMOS-IU-AV', 'Podemos-IU-Alianza Verde', 32173, 2), ('MCR', 'MC Región', 20206, 0), ('CS', 'Ciudadanos', 10480, 0)]),
        fuentes_2023=[('https://borm.es/services/anuncio/ano/2023/numero/3692/pdf', 'BORM, 14-6-2023: resultados definitivos de la Junta Electoral'),
                      ('https://www.idpbarcelona.net/docs/public/iccaa/2023/murcia_2023.pdf', 'Instituto de Derecho Público, Informe Comunidades Autónomas 2023: Murcia')],
        candidatos=[
            ('PSOE', 'Francisco Lucas', 'Proclamado candidato sin votación, como único aspirante, según el informe de primarias del PSOE del 11 de julio de 2026.',
             'https://www.elindependiente.com/wp-content/uploads/2026/07/Primarias_PSOE_procesosresueltos_pendientes_julio2026.pdf',
             'informe del PSOE publicado por El Independiente, 11-7-2026')],
        sin_candidato='Del PP, Vox y los demás partidos no hemos encontrado un anuncio formal de candidatura.',
        piezas=[('murcia-lopez-miras-investiduras-vox-23m', 'Rarezas del 23-M')], publicado='2026-12-28',
    ),
    'navarra': dict(
        nombre='Navarra', corto='Navarra', territorio='navarra', capital='pamplona',
        titulo='Elecciones Navarra 2027: candidatos y encuestas',
        h1='Elecciones al Parlamento de Navarra del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 Navarra elige los 50 parlamentarios forales; la mayoría absoluta está en 26. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='el Parlamento de Navarra', escanos=50, mayoria=26, escanos_23=50, mayoria_23=26,
        reparto='Toda Navarra es una sola circunscripción.',
        gobierno=('María Chivite (PSN-PSOE), presidenta desde 2019. Gobierna en coalición con Geroa Bai y Contigo-Zurekin, que suman 21 '
                  'de los 50 escaños; fue reelegida en agosto de 2023 en segunda votación, con la abstención de EH Bildu.'),
        r2023=dict(votantes=334493, participacion=64.45, nulos=4632, blancos=5860, validos=329861,
                   listas=[('UPN', 'UPN', 92392, 15), ('PSOE', 'PSN-PSOE', 68247, 11), ('EH BILDU', 'EH Bildu', 56535, 9), ('GBAI', 'Geroa Bai', 43660, 7),
                           ('PP', 'PP', 24019, 3), ('CONTIGO-ZUREKIN', 'Contigo-Zurekin', 20095, 3), ('VOX', 'Vox', 14197, 2)]),
        fuentes_2023=[('https://es.wikipedia.org/wiki/Elecciones_al_Parlamento_de_Navarra_de_2023', 'Wikipedia, elecciones al Parlamento de Navarra de 2023'),
                      ('https://www.idpbarcelona.net/docs/public/iccaa/2023/navarra_2023.pdf', 'Instituto de Derecho Público, Informe Comunidades Autónomas 2023: Navarra')],
        candidatos=[
            ('PSOE', 'María Chivite', 'Anunció el 30 de mayo de 2026 que se volverá a presentar a las elecciones forales de 2027.',
             'https://orain.eus/es/politica/2026/05/30/chivite-anuncia-volvera-presentarse-las-elecciones-en-navarra/', 'Orain, 30-5-2026'),
            ('EH BILDU', 'Laura Aznal', 'Portavoz parlamentaria de EH Bildu; el partido anunció el 2 de septiembre de 2026 que repetirá como candidata.',
             'https://www.eldiario.es/1_cdb5a3', 'elDiario.es, 2-9-2026')],
        sin_candidato='De UPN, Geroa Bai, el PP, Contigo-Zurekin y Vox no hemos encontrado un anuncio formal de candidatura.',
        piezas=[('navarra-upn-gana-gobierna-chivite-23m', 'Rarezas del 23-M')], publicado='2026-12-28',
    ),
    'la-rioja': dict(
        nombre='La Rioja', corto='La Rioja', territorio='la-rioja', capital='logrono',
        titulo='Elecciones La Rioja 2027: candidatos y encuestas',
        h1='Elecciones al Parlamento de La Rioja del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 La Rioja elige los 33 diputados de su Parlamento; la mayoría absoluta está en 17. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='el Parlamento de La Rioja', escanos=33, mayoria=17, escanos_23=33, mayoria_23=17,
        reparto='Toda La Rioja es una sola circunscripción.',
        gobierno='Gonzalo Capellán (PP), presidente desde 2023. Gobierna con mayoría absoluta: 17 de los 33 escaños.',
        r2023=dict(votantes=170779, participacion=67.79, nulos=2860, blancos=2360, validos=167919,
                   listas=[('PP', 'PP', 76205, 17), ('PSOE', 'PSOE', 53562, 12), ('VOX', 'Vox', 12773, 2), ('PODEMOS-IU', 'Podemos-IU', 8543, 2)]),
        fuentes_2023=[('https://ias1.larioja.org/boletin/Bor_Boletin_visor_Servlet?referencia=25595069-1-PDF-554640-X',
                       'BOR, 20-6-2023: resultados oficiales de la Junta Electoral de La Rioja'),
                      ('https://www.parlamento-larioja.org/junta-electoral-car/proceso-electoral-2023/resultados-electorales', 'Parlamento de La Rioja, resultados electorales de 2023')],
        candidatos=[],
        sin_candidato='No hemos encontrado todavía un anuncio formal de candidatura de ningún partido.',
        piezas=[('mayorias-absolutas-un-escano-clm-la-rioja-23m', 'Rarezas del 23-M')], publicado='2026-12-28',
    ),
    'ceuta': dict(
        nombre='Ceuta', corto='Ceuta', territorio='ceuta', capital='ceuta',
        titulo='Elecciones Ceuta 2027: candidatos y encuestas',
        h1='Elecciones a la Asamblea de Ceuta del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 Ceuta elige los 25 miembros de su Asamblea; la mayoría absoluta está en 13. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='la Asamblea de Ceuta', escanos=25, mayoria=13, escanos_23=25, mayoria_23=13,
        reparto='La Asamblea se elige como un pleno municipal, y quien la preside es a la vez presidente de la Ciudad y alcalde.',
        gobierno=('Juan Jesús Vivas (PP), presidente desde 2001. En 2023 el PP sacó 9 de los 25 escaños y Vivas fue elegido como cabeza '
                  'de la lista más votada.'),
        r2023=dict(votantes=34685, participacion=57.48, nulos=403, blancos=394, validos=34282,
                   listas=[('PP', 'PP', 11774, 9), ('PSOE', 'PSOE', 7198, 6), ('VOX', 'Vox', 7073, 5), ('MDyC', 'MDyC', 3848, 3),
                           ('CY!', 'Ceuta Ya!', 3442, 2)]),
        fuentes_2023=[('https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/',
                       'Ministerio del Interior, resultados oficiales de las municipales de 2023 (Infoelectoral)')],
        candidatos=[
            ('PP', 'Juan Jesús Vivas', 'Confirmó en octubre de 2026 que volverá a ser el candidato del PP.',
             'https://www.articulo14.es/espana-por-la-igualdad/vivas-confirma-que-volvera-a-ser-candidato-del-pp-a-la-presidencia-de-ceuta-en-2027-20261019.html',
             'Artículo 14, 19-10-2026'),
            ('PSOE', 'Miguel Ángel Pérez Triano', 'Proclamado candidato sin votación, como único aspirante, según el informe de primarias del PSOE del 11 de julio de 2026.',
             'https://www.elindependiente.com/wp-content/uploads/2026/07/Primarias_PSOE_procesosresueltos_pendientes_julio2026.pdf',
             'informe del PSOE publicado por El Independiente, 11-7-2026')],
        sin_candidato='De Vox, MDyC y Ceuta Ya! no hemos encontrado un anuncio formal de candidatura.',
        piezas=[], publicado='2026-12-28',
    ),
    'melilla': dict(
        nombre='Melilla', corto='Melilla', territorio='melilla', capital='melilla',
        titulo='Elecciones Melilla 2027: candidatos y encuestas',
        h1='Elecciones a la Asamblea de Melilla del 23 de mayo de 2027',
        desc='El 23 de mayo de 2027 Melilla elige los 25 miembros de su Asamblea; la mayoría absoluta está en 13. '
             'Quién se presenta, qué dicen las encuestas y el resultado de 2023.',
        camara='la Asamblea de Melilla', escanos=25, mayoria=13, escanos_23=25, mayoria_23=13,
        reparto='La Asamblea se elige como un pleno municipal, y quien la preside es a la vez presidente de la Ciudad y alcalde.',
        gobierno=('Juan José Imbroda (PP), presidente desde julio de 2023, con mayoría absoluta: 14 de los 25 escaños. '
                  'Ya había presidido la ciudad de 2000 a 2019.'),
        r2023=dict(votantes=30239, participacion=54.79, nulos=486, blancos=394, validos=29753,
                   listas=[('PP', 'PP', 15640, 14), ('CPM', 'Coalición por Melilla', 5590, 5), ('PSOE', 'PSOE', 3206, 3), ('VOX', 'Vox', 2957, 2),
                           ('SML', 'Somos Melilla', 1524, 1)]),
        fuentes_2023=[('https://www.boe.es/boe/dias/2023/11/01/pdfs/BOE-A-2023-22387.pdf', 'BOE, 1-11-2023: resultados de las elecciones locales de la Junta Electoral Central'),
                      ('https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/',
                       'Ministerio del Interior, resultados oficiales de las municipales de 2023 (Infoelectoral)')],
        candidatos=[
            ('PSOE', 'Sabrina Moh', 'Proclamada candidata sin votación, como única aspirante, según el informe de primarias del PSOE del 11 de julio de 2026.',
             'https://www.elindependiente.com/wp-content/uploads/2026/07/Primarias_PSOE_procesosresueltos_pendientes_julio2026.pdf',
             'informe del PSOE publicado por El Independiente, 11-7-2026')],
        sin_candidato='Del PP, Coalición por Melilla, Vox y Somos Melilla no hemos encontrado un anuncio formal de candidatura.',
        piezas=[('melilla-imbroda-sexta-vez-23m', 'Rarezas del 23-M')], publicado='2026-12-28',
    ),
}

CSS = """<style>
.claves{display:grid;grid-template-columns:repeat(auto-fill,minmax(12.5rem,1fr));gap:.7rem;margin:1.2rem 0 1.6rem;font-family:var(--ui)}
.claves div{border:1px solid var(--rule);border-radius:8px;padding:.7rem .85rem;background:var(--surface)}
.claves b{display:block;font-size:1.35rem;line-height:1.15}
.claves span{display:block;color:var(--muted);font-size:.88rem;line-height:1.3;margin-top:.2rem}
.cand{font-family:var(--ui);list-style:none;padding:0;margin:1rem 0}
.cand li{display:grid;grid-template-columns:6px 1fr;gap:.75rem;padding:.65rem 0;border-top:1px solid var(--rule)}
.cand li i{border-radius:3px}
.cand b{font-size:1.05rem}
.cand small{display:block;color:var(--muted);font-size:.9rem;line-height:1.4;margin-top:.15rem}
.res{font-family:var(--ui);margin:1rem 0}
.res .f{display:grid;grid-template-columns:11rem 1fr 7.2rem;align-items:center;gap:.5rem;margin:.35rem 0;font-size:.93rem}
.res .b{position:relative;height:18px;background:var(--grid);border-radius:3px}
.res .b i{position:absolute;left:0;top:0;bottom:0;border-radius:3px}
.res .v{text-align:right;font-variant-numeric:tabular-nums}
.res .v small{display:block;color:var(--muted);font-size:.78rem}
@media (max-width:520px){.res .f{grid-template-columns:7.4rem 1fr 6rem}}
</style>"""


def color(sigla):
    return A.COLOR.get(sigla, '#9a9396')


def barras_2023(cc):
    r = cc['r2023']
    top = max(v for _, _, v, _ in r['listas'])
    out = '<div class="res">'
    for sigla, nombre, votos, esc in r['listas']:
        p = votos / r['validos'] * 100
        out += (f'<div class="f"><span>{e(nombre)}</span><span class="b"><i style="width:{votos / top * 100:.1f}%;background:{color(sigla)}"></i></span>'
                f'<span class="v">{pc(p)}<small>{esc} escaño{"s" if esc != 1 else ""}</small></span></div>')
    return out + '</div>'


def tabla_2023(cc):
    r = cc['r2023']
    suma = sum(v for _, _, v, _ in r['listas'])
    otros = r['validos'] - r['blancos'] - suma
    filas = ''.join(f'<tr><td><i class="pt" style="background:{color(s)}"></i>{e(n)}</td><td class="n">{num(v)}</td>'
                    f'<td class="n">{pc(v / r["validos"] * 100, 2)}</td><td class="n">{esc}</td></tr>' for s, n, v, esc in r['listas'])
    filas += (f'<tr><td>Otras candidaturas</td><td class="n">{num(otros)}</td><td class="n">{pc(otros / r["validos"] * 100, 2)}</td><td class="n">0</td></tr>'
              f'<tr><td>En blanco</td><td class="n">{num(r["blancos"])}</td><td class="n">{pc(r["blancos"] / r["validos"] * 100, 2)}</td><td class="n">–</td></tr>'
              f'<tr class="mayoria"><td><b>Votos válidos</b></td><td class="n"><b>{num(r["validos"])}</b></td><td class="n">100 %</td><td class="n"><b>{cc["escanos_23"]}</b></td></tr>')
    return ('<div class="tbl"><table><thead><tr><th>Candidatura</th><th class="n">Votos</th><th class="n">% válidos</th><th class="n">Escaños</th></tr></thead>'
            f'<tbody>{filas}</tbody></table></div>')


def frase_2023(cc):
    r = cc['r2023']
    l = r['listas']
    g, s = l[0], l[1]
    t = (f'En las autonómicas del 28 de mayo de 2023 ganó el {g[1]} con el {pc(g[2] / r["validos"] * 100)} de los votos válidos y {g[3]} '
         f'de los {cc["escanos_23"]} escaños; ')
    t += ('mayoría absoluta, que estaba en ' + str(cc['mayoria_23'])) if g[3] >= cc['mayoria_23'] else f'la mayoría absoluta estaba en {cc["mayoria_23"]}'
    t += f'. Segundo fue el {s[1]} ({pc(s[2] / r["validos"] * 100)}, {s[3]} escaños). Votó el {pc(r["participacion"], 2)} del censo.'
    for p in ('Más Madrid', 'Vox', 'Coalición Canaria', 'Compromís', 'EH Bildu', 'Geroa Bai', 'Coalición por Melilla', 'MDyC', 'Ceuta Ya!'):
        t = t.replace(f'el {p}', p)
    return t


def pagina(slug, cc, res, vecinas):
    url = f'{URL}{slug}/'
    pre = '../../../'
    r = res[slug]
    encuestas = A.frase(dict(cc, slug=slug, escanos=cc['escanos_23'], mayoria=cc['mayoria_23']), r)
    n_enc = len(r['encs'])
    claves = [(f'{cc["escanos"]}', f'diputados de {cc["camara"]}'.replace(' de el ', ' del ') + (f' ({cc["escanos_23"]} en 2023)' if cc['escanos'] != cc['escanos_23'] else '')),
              (f'{cc["mayoria"]}', 'escaños para la mayoría absoluta'),
              ('23 de mayo', f'de 2027, el mismo día que las municipales'),
              (pc(cc['r2023']['participacion']), 'votó en 2023')]
    cand = ''.join(f'<li><i style="background:{color(s)}"></i><div><b>{e(nombre)}</b> · {e(A.NOMBRE.get(s, s))}<small>{e(texto)} '
                   f'<a href="{u}">{e(fu)}</a></small></div></li>' for s, nombre, texto, u, fu in cc['candidatos'])
    sigue = ''.join(f'<li><a href="{pre}actualidad/{p}/"><span class="kicker">{e(k)}</span><b>{e(A.titular_pieza(p) or p)}</b></a></li>'
                    for p, k in cc['piezas'] if A.titular_pieza(p))
    hist = A.PIEZAS[slug][0]
    sigue += (f'<li><a href="{pre}actualidad/{cc["capital"]}-municipales-23m/"><span class="kicker">Municipales 2023</span><b>{e(A.titular_pieza(cc["capital"] + "-municipales-23m"))}</b></a></li>'
              f'<li><a href="{pre}actualidad/calendario-elecciones-mayo-2027-23m/"><span class="kicker">Calendario</span><b>{e(A.titular_pieza("calendario-elecciones-mayo-2027-23m"))}</b></a></li>'
              f'<li><a href="{pre}actualidad/{hist}-historia-electoral/"><span class="kicker">Las comunidades en las urnas</span><b>Toda la historia electoral {e(A.de(slug, cc["nombre"]))}</b></a></li>'
              f'<li><a href="{pre}elecciones/{cc["territorio"]}/"><span class="kicker">Por territorio</span><b>{e(cc["nombre"])} en las elecciones generales del 29N</b></a></li>')
    nom = A.con_art(slug, cc['nombre'])
    nota = (f'<p>{e(cc["nota_cand"][0])} <a href="{cc["nota_cand"][1]}">{e(cc["nota_cand"][2])}</a></p>' if cc.get('nota_cand') else '')
    faq = [(f'¿Cuándo son las próximas elecciones {A.de(slug, cc["nombre"])}?',
            f'El domingo 23 de mayo de 2027, el mismo día que las municipales en toda España. Se eligen los {cc["escanos"]} diputados de {cc["camara"]}.'.replace(' de el ', ' del ')),
           (f'¿Cuántos escaños hacen falta para la mayoría absoluta en {cc["camara"]}?',
            f'{cc["mayoria"]} de {cc["escanos"]}.' + (f' En 2023, con {cc["escanos_23"]} diputados, eran {cc["mayoria_23"]}.' if cc['escanos'] != cc['escanos_23'] else '')),
           (f'¿Quién se presenta a las elecciones {A.de(slug, cc["nombre"])} de 2027?',
            ' '.join([f'{A.NOMBRE.get(s, s)}: {n}.' for s, n, *_ in cc['candidatos']] + ([cc['nota_cand'][0]] if cc.get('nota_cand') else []) + [cc['sin_candidato']])),
           (f'¿Quién gobierna en {nom}?', cc['gobierno']),
           (f'¿Quién ganó las elecciones de 2023 en {nom}?', frase_2023(cc)),
           ('¿Qué dicen las encuestas?', encuestas)]
    jsonld = [{'@context': 'https://schema.org', '@type': 'Article', '@id': url + '#articulo', 'headline': cc['h1'], 'description': cc['desc'],
               'url': url, 'mainEntityOfPage': url, 'inLanguage': 'es', 'datePublished': cc.get('publicado', PUBLICADO), 'dateModified': ACTUALIZADO,
               'image': [f'{c.BASE}/img/compartir/encuestas.jpg'],
               'about': [{'@type': 'Thing', 'name': f'Elecciones autonómicas {A.de(slug, cc["nombre"])} de 2027'},
                         {'@type': 'AdministrativeArea', 'name': cc['nombre']}],
               'author': {'@type': 'Person', 'name': c.AUTOR, 'url': c.BASE + '/sobre-mi.html'}, 'publisher': c.MEDIO, 'isAccessibleForFree': True},
              {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                  {'@type': 'ListItem', 'position': 1, 'name': 'Por territorio', 'item': f'{c.BASE}/elecciones/'},
                  {'@type': 'ListItem', 'position': 2, 'name': cc['nombre'], 'item': f'{c.BASE}/elecciones/{cc["territorio"]}/'},
                  {'@type': 'ListItem', 'position': 3, 'name': 'Elecciones de 2027', 'item': url}]},
              {'@context': 'https://schema.org', '@type': 'FAQPage', '@id': url + '#preguntas', 'inLanguage': 'es',
               'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]
    fuentes = ' · '.join(f'<a href="{u}">{e(t)}</a>' for u, t in cc['fuentes_2023'])
    actual = c.fecha_larga(ACTUALIZADO)
    cuerpo = f"""<main>
<p class="kicker"><a href="{pre}elecciones/">Por territorio</a> · <a href="{pre}elecciones/{cc['territorio']}/">{e(cc['nombre'])}</a> · Elecciones de 2027</p>
<h1 data-miga="{e(cc['corto'])} 2027">{e(cc['h1'])}</h1>
<p class="dek">{e(nom[0].upper() + nom[1:])} {'votan' if nom.startswith(('las ', 'los ')) else 'vota'} el domingo 23 de mayo de 2027. Lo que se sabe hoy: quién se presenta, qué dicen las encuestas y qué pasó en 2023.</p>
<p class="firma">Por <a href="{pre}sobre-mi.html">{c.AUTOR}</a> · Actualizado el <time datetime="{ACTUALIZADO}">{actual}</time></p>
<div class="claves">{''.join(f'<div><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in claves)}</div>
{f'<p>{e(cc["reparto"])}</p>' if cc.get('reparto') else ''}
<h2>Quién gobierna</h2>
<p>{e(cc['gobierno'])}</p>
<h2>Quién se presenta</h2>
<p class="src">Solo las candidaturas anunciadas, con la noticia que lo cuenta. Las listas oficiales se proclaman a finales de abril de 2027.</p>
{f'<ul class="cand">{cand}</ul>' if cand else ''}
{nota}<p>{e(cc['sin_candidato'])}</p>
<h2>Qué dicen las encuestas</h2>
<p>{e(encuestas)}</p>
<figure><figcaption><span class="t">Mediana de las encuestas del último año y resultado de 2023</span><span class="s">La barra es la mediana; la raya vertical, el resultado de 2023.</span></figcaption>
{A.barras(r, r['encs'])}</figure>
<p><a href="{pre}encuestas/autonomicas-2027/{slug}/">Las {n_enc} encuestas publicadas desde 2023, una a una y con su fuente</a></p>
<h2>El resultado de 2023</h2>
<p>{e(frase_2023(cc))}</p>
<figure><figcaption><span class="t">Autonómicas del 28 de mayo de 2023 {e(A.de(slug, cc['nombre']))}</span><span class="s">Porcentaje sobre votos válidos y escaños de cada candidatura.</span></figcaption>
{barras_2023(cc)}</figure>
{tabla_2023(cc)}
<p class="src">Fuentes: {fuentes}. Votos válidos = votos a candidaturas + votos en blanco.</p>
<h2>Preguntas frecuentes</h2>
<div class="faq">{''.join(f'<details><summary><h3>{e(q)}</h3></summary><p>{e(a)}</p></details>' for q, a in faq)}</div>
<h2>Las otras elecciones autonómicas del 23 de mayo</h2>
<ul class="casas">{''.join(f'<li><a href="{pre}elecciones/autonomicas-2027/{s}/">{e(n)}</a></li>' for s, n in vecinas)}</ul>
<h2>Sigue leyendo</h2><ul class="sigue">{sigue}</ul>
<footer>Mapa Electoral · Datos con licencia <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> · <a href="{pre}atlas/politica-editorial/">Política editorial</a></footer>
</main>"""
    estilos = c.ESTILOS + A.CSS + CSS + '<style>.casas{columns:2;font-family:var(--ui);font-size:.95rem;padding-left:1.1rem}@media (max-width:520px){.casas{columns:1}}</style>'
    pag = (c.cabecera(cc['titulo'], cc['desc'], url, f'{c.BASE}/img/compartir/encuestas.jpg', jsonld)
           .replace('<title>' + e(cc['titulo']) + '</title>', '<title>' + e(cc['titulo'] + ' · Mapa Electoral') + '</title>', 1)
           + estilos + c.CSS_SITIO + '\n</head>\n<body>\n' + c.nav(pre, 'Por territorio') + '\n' + cuerpo + '\n</body>\n</html>\n')
    return c.fechas_meta(pag, cc.get('publicado', PUBLICADO), ACTUALIZADO)


def rutas():
    """Rutas (relativas a la raíz) de las páginas escritas, para el sitemap de elecciones/."""
    return sorted(f'{RUTA}/{p.parent.name}/' for p in (RAIZ / RUTA).glob('*/index.html'))


def sitemap():
    f = RAIZ / 'elecciones/sitemap.xml'
    t = f.read_text(encoding='utf-8')
    t = re.sub(rf'  <url><loc>{re.escape(URL)}[^<]*</loc>(<lastmod>[^<]*</lastmod>)?</url>\n', '', t)
    nuevas = ''.join(f'  <url><loc>{c.BASE}/{r}</loc><lastmod>{ACTUALIZADO}</lastmod></url>\n' for r in rutas())
    f.write_text(t.replace('</urlset>', nuevas + '</urlset>'), encoding='utf-8')


def main():
    datos = json.loads(A.DATOS.read_text(encoding='utf-8'))
    hoy = date.fromisoformat(ACTUALIZADO)
    res = {}
    for slug in CCAA:
        cc = dict(datos['ccaa'][slug], slug=slug)
        res[slug] = A.resumen(slug, cc, hoy)
    nombres = [(s, x['nombre']) for s, x in datos['ccaa'].items()]
    sys.path.insert(0, str(RAIZ / 'src'))
    import iconos, titulares
    for slug, cc in CCAA.items():
        f = RAIZ / RUTA / slug / 'index.html'
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(pagina(slug, cc, res, [x for x in nombres if x[0] != slug]), encoding='utf-8')
        iconos.procesa(f)
        titulares.procesa(f)
        print(f.relative_to(RAIZ))
    sitemap()


if __name__ == '__main__':
    main()
