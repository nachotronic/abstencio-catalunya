"""Medios que han citado Mapa Electoral, insertado su mapa o usado sus imágenes (página atlas/nos-citan/).

Solo entra lo comprobado en el código de la propia página del medio: el iframe de /insertar/, el enlace o la cita.
Titular literal (el H1 o el og:title del medio), fecha de publicación y qué usaron.
Orden: de lo más reciente a lo más antiguo; dentro del mismo día, por alcance del medio.
Registro de trabajo con visitas y pistas sin confirmar: /mnt/project-files/audiencia/enlaces-medios.md.
"""

# uso: 'cita' (declaraciones o trabajo citado), 'mapa' (mapa insertado con /insertar/), 'imagen' (captura con crédito), 'enlace'
CITAS = [
    dict(fecha='2026-11-30', medio='Cadena SER (Radio Bilbao)', uso='imagen',
         titular='Un Getxo, dos realidades: el mapa electoral que refleja las diferencias sociales del municipio',
         url='https://cadenaser.com/euskadi/2026/11/30/un-getxo-dos-realidades-el-mapa-electoral-que-refleja-las-diferencias-sociales-del-municipio-radio-bilbao/',
         nota='Ilustra la pieza con nuestro mapa de Getxo, con el crédito «FOTO: mapaelectoral.es».'),
    dict(fecha='2026-11-30', medio='El Periódico', uso='cita', firma='Roberto Bécares',
         titular="De Reus a Riba-roja d'Ebre: los ocho municipios que llevan 17 elecciones generales acertando el ganador en Cataluña",
         url='https://www.elperiodico.com/es/politica/20261130/reus-acierta-ganador-elecciones-generales-catalunya-137021284',
         nota='Cita y enlaza «el portal especializado en elecciones mapaelectoral.es» para los ocho municipios catalanes que siempre aciertan.'),
    dict(fecha='2026-11-30', medio='El Periódico', uso='cita', firma='Jose Rico',
         titular='Artículo sobre el acierto de las encuestas de GESOP para El Periódico en las generales del 29N',
         url='https://www.elperiodico.com/es/politica/20261130/encuestas-gesop-el-periodico-acertaron-resultado-elecciones-generales-137011632',
         nota='Cita y enlaza «el portal web Mapa Electoral, del periodista Nacho G. del Álamo» y su cálculo del error medio de las encuestas: GESOP, la que menos falló (0,48 puntos).'),
    dict(fecha='2026-11-30', medio='Madrid es Noticia', uso='mapa',
         titular='El mapa de los resultados del 29-N en Madrid: descubre qué partido ha ganado calle a calle',
         url='https://www.madridesnoticia.es/2026/11/mapa-de-los-resultados-calles/',
         nota='Inserta el mapa del 29N de la ciudad de Madrid.'),
    dict(fecha='2026-11-30', medio='Tele Elx', uso='mapa',
         titular='El PP se impone en el centro y las pedanías, mientras el PSOE pierde terreno y resiste en Carrús',
         url='https://teleelx.es/2026/11/30/el-pp-se-impone-en-el-centro-y-las-pedanias-mientras-el-psoe-pierde-terreno-y-resiste-en-carrus/',
         nota='Inserta el mapa del 29N de Elche.'),
    dict(fecha='2026-11-30', medio='Huelva Hoy', uso='mapa',
         titular='Así queda el mapa político de la provincia de Huelva tras las Elecciones Generales del 29N',
         url='https://www.huelvahoy.com/provincia/asi-queda-mapa-politico-provincia-huelva-elecciones-generales-29n/20261130003004408333.html',
         nota='Inserta el mapa del 29N de la provincia de Huelva.'),
    dict(fecha='2026-11-30', medio='Leganés Activo', uso='mapa',
         titular='Así se ha dividido el voto en los barrios de Leganés en las elecciones generales del 29N',
         url='https://leganesactivo.com/2026/11/30/voto-barrios-leganes-elecciones-generales-29n/',
         nota='Inserta el mapa del 29N de Leganés.'),
    dict(fecha='2026-11-30', medio='Gente de la Safor', uso='mapa',
         titular='Els resultats de les eleccions generals a la Safor, municipi a municipi',
         url='https://gentedelasafor.es/resultats-eleccions-generals-safor-29n-2026',
         nota='Inserta el mapa del 29N de Gandia.'),
    dict(fecha='2026-11-29', medio='El Español', uso='cita', firma='Alejandra Inza',
         titular='Los termómetros electorales más fiables: 24 municipios donde siempre gana el vencedor de las generales desde 1977',
         url='https://www.elespanol.com/reportajes/20261129/termometros-electorales-fiables-municipios-siempre-gana-vencedor-generales/1003744472356_0.html',
         nota='Recoge declaraciones de Nacho G. del Álamo, «editor de Mapa Electoral, un medio de datos sobre elecciones en España», sobre los municipios que siempre aciertan.'),
    dict(fecha='2026-11-28', medio='O Barbanza', uso='enlace',
         titular='Máis de 2,73 millóns de galegos están chamados ás urnas este 29N nun censo marcado polo pulo metropolitano e o peso da diáspora',
         url='https://obarbanza.gal/2026/11/mais-de-273-millons-de-galegos-estan-chamados-as-urnas-este-29n-nun-censo-marcado-polo-pulo-metropolitano-e-o-peso-da-diaspora/',
         nota='Recomienda el mapa de las generales y enlaza la portada.'),
    dict(fecha='2026-11-07', medio='ABC (Galicia)', uso='enlace',
         titular='Artículo sobre las encuestas de las elecciones generales en Galicia',
         url='https://web.archive.org/web/20261125214325/https://www.abc.es/espana/galicia/encuestas-elecciones-generales-galicia-resultados-pp-psoe-20261107050017-nt.html',
         nota='Enlaza nuestras encuestas por provincias (Galicia, A Coruña y Pontevedra). ABC ha retirado después la pieza, que ahora redirige a su directo de resultados; el enlace lleva a la copia guardada en archive.org.'),
    dict(fecha='2026-11-03', medio='El Mundo (Crónica)', uso='cita', firma='Gonzalo Suárez',
         titular="Así es el misterio demoscópico de Plasencia, la ciudad que siempre 'acierta' el ganador de las elecciones generales",
         url='https://www.elmundo.es/cronica/2026/11/03/6ae4d9ffe9cf4af6438b4577.html',
         nota='Cita nuestro trabajo sobre los municipios que siempre aciertan y enlaza la pieza de Plasencia.'),
]

USOS = {'cita': 'Cita', 'mapa': 'Mapa insertado', 'imagen': 'Imagen', 'enlace': 'Enlace'}
