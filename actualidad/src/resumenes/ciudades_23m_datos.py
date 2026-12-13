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
    # de la 131 a la 580, por padrón de 2026
    ('18140', 'Motril', 'motril'),
    ('38017', 'Granadilla de Abona', 'granadilla-de-abona'),
    ('49275', 'Zamora', 'zamora'),
    ('05019', 'Ávila', 'avila'),
    ('08266', 'Cerdanyola del Vallès', 'cerdanyola-del-valles'),
    ('28113', 'Pinto', 'pinto'),
    ('03066', 'Elda', 'elda'),
    ('23055', 'Linares', 'linares'),
    ('28903', 'Tres Cantos', 'tres-cantos'),
    ('22125', 'Huesca', 'huesca'),
    ('07026', 'Eivissa', 'eivissa'),
    ('35019', 'San Bartolomé de Tirajana', 'san-bartolome-de-tirajana'),
    ('07011', 'Calvià', 'calvia'),
    ('12135', 'Vila-real', 'vila-real'),
    ('16078', 'Cuenca', 'cuenca'),
    ('33066', 'Siero', 'siero'),
    ('08124', 'Mollet del Vallès', 'mollet-del-valles'),
    ('40194', 'Segovia', 'segovia'),
    ('41095', 'Utrera', 'utrera'),
    ('29082', 'Rincón de la Victoria', 'rincon-de-la-victoria'),
    ('39087', 'Torrelavega', 'torrelavega'),
    ('08298', 'Vic', 'vic'),
    ('17066', 'Figueres', 'figueres'),
    ('07033', 'Manacor', 'manacor'),
    ('38001', 'Adeje', 'adeje'),
    ('46017', 'Alzira', 'alzira'),
    ('08077', 'Esplugues de Llobregat', 'esplugues-de-llobregat'),
    ('08089', 'Gavà', 'gava'),
    ('03063', 'Dénia', 'denia'),
    ('41059', 'Mairena del Aljarafe', 'mairena-del-aljarafe'),
    ('46169', 'Mislata', 'mislata'),
    ('08211', 'Sant Feliu de Llobregat', 'sant-feliu-de-llobregat'),
    ('48082', 'Santurtzi', 'santurtzi'),
    ('35017', 'Puerto del Rosario', 'puerto-del-rosario'),
    ('13071', 'Puertollano', 'puertollano'),
    ('29007', 'Alhaurín de la Torre', 'alhaurin-de-la-torre'),
    ('48078', 'Portugalete', 'portugalete'),
    ('30005', 'Alcantarilla', 'alcantarilla'),
    ('08305', 'Vilafranca del Penedès', 'vilafranca-del-penedes'),
    ('14038', 'Lucena', 'lucena'),
    ('07054', 'Santa Eulària des Riu', 'santa-eularia-des-riu'),
    ('17095', 'Lloret de Mar', 'lloret-de-mar'),
    ('17023', 'Blanes', 'blanes'),
    ('11028', 'Puerto Real', 'puerto-real'),
    ('38026', 'La Orotava', 'la-orotava'),
    ('30037', 'Torre-Pacheco', 'torre-pacheco'),
    ('08102', 'Igualada', 'igualada'),
    ('43163', 'El Vendrell', 'el-vendrell'),
    ('46078', 'Burjassot', 'burjassot'),
    ('29015', 'Antequera', 'antequera'),
    ('42173', 'Soria', 'soria'),
    ('41081', 'La Rinconada', 'la-rinconada'),
    ('03121', 'Santa Pola', 'santa-pola'),
    ('07031', 'Llucmajor', 'llucmajor'),
    ('07036', 'Marratxí', 'marratxi'),
    ('10148', 'Plasencia', 'plasencia'),
    ('15054', 'Narón', 'naron'),
    ('08180', 'Ripollet', 'ripollet'),
    ('48015', 'Basauri', 'basauri'),
    ('17114', 'Olot', 'olot'),
    ('12032', 'Borriana', 'borriana'),
    ('41039', 'Écija', 'ecija'),
    ('20067', 'Errenteria', 'errenteria'),
    ('33031', 'Langreo', 'langreo'),
    ('35006', 'Arucas', 'arucas'),
    ('31232', 'Tudela', 'tudela'),
    ('28130', 'San Fernando de Henares', 'san-fernando-de-henares'),
    ('15058', 'Oleiros', 'oleiros'),
    ('08194', 'Sant Adrià de Besòs', 'sant-adria-de-besos'),
    ('41069', 'Los Palacios y Villafranca', 'los-palacios-y-villafranca'),
    ('28015', 'Arroyomolinos', 'arroyomolinos'),
    ('06044', 'Don Benito', 'don-benito'),
    ('03139', 'La Vila Joiosa', 'la-vila-joiosa'),
    ('36060', 'Vilagarcía de Arousa', 'vilagarcia-de-arousa'),
    ('30003', 'Águilas', 'aguilas'),
    ('38031', 'Los Realejos', 'los-realejos'),
    ('08125', 'Montcada i Reixac', 'montcada-i-reixac'),
    ('43038', 'Cambrils', 'cambrils'),
    ('30035', 'San Javier', 'san-javier'),
    ('13082', 'Tomelloso', 'tomelloso'),
    ('46184', 'Ontinyent', 'ontinyent'),
    ('28061', 'Galapagar', 'galapagar'),
    ('30043', 'Yecla', 'yecla'),
    ('44216', 'Teruel', 'teruel'),
    ('33037', 'Mieres', 'mieres'),
    ('09219', 'Miranda de Ebro', 'miranda-de-ebro'),
    ('43155', 'Tortosa', 'tortosa'),
    ('07027', 'Inca', 'inca'),
    ('19046', 'Azuqueca de Henares', 'azuqueca-de-henares'),
    ('08217', 'Sant Joan Despí', 'sant-joan-despi'),
    ('30026', 'Mazarrón', 'mazarron'),
    ('30019', 'Cieza', 'cieza'),
    ('23005', 'Andújar', 'andujar'),
    ('03140', 'Villena', 'villena'),
    ('17155', 'Salt', 'salt'),
    ('46021', 'Aldaia', 'aldaia'),
    ('06011', 'Almendralejo', 'almendralejo'),
    ('15005', 'Arteixo', 'arteixo'),
    ('11033', 'San Roque', 'san-roque'),
    ('35002', 'Agüimes', 'aguimes'),
    ('45081', 'Illescas', 'illescas'),
    ('09018', 'Aranda de Duero', 'aranda-de-duero'),
    ('28096', 'Navalcarnero', 'navalcarnero'),
    ('03104', 'Petrer', 'petrer'),
    ('08252', 'Barberà del Vallès', 'barbera-del-valles'),
    ('29084', 'Ronda', 'ronda'),
    ('15002', 'Ames', 'ames'),
    ('39020', 'Castro-Urdiales', 'castro-urdiales'),
    ('23092', 'Úbeda', 'ubeda'),
    ('30039', 'Totana', 'totana'),
    ('43037', 'Calafell', 'calafell'),
    ('46159', 'Manises', 'manises'),
    ('08231', 'Sant Pere de Ribes', 'sant-pere-de-ribes'),
    ('35011', 'Ingenio', 'ingenio'),
    ('04066', 'Níjar', 'nijar'),
    ('12126', "La Vall d'Uixó", 'la-vall-d-uixo'),
    ('07015', 'Ciutadella de Menorca', 'ciutadella-de-menorca'),
    ('08270', 'Sitges', 'sitges'),
    ('48054', 'Leioa', 'leioa'),
    ('46110', 'Xirivella', 'xirivella'),
    ('15019', 'Carballo', 'carballo'),
    ('13005', 'Alcázar de San Juan', 'alcazar-de-san-juan'),
    ('43905', 'Salou', 'salou'),
    ('03050', 'El Campello', 'el-campello'),
    ('45161', 'Seseña', 'sesena'),
    ('11006', 'Arcos de la Frontera', 'arcos-de-la-frontera'),
    ('46145', 'Xàtiva', 'xativa'),
    ('03082', 'Xàbia', 'xabia'),
    ('41034', 'Coria del Río', 'coria-del-rio'),
    ('15031', 'Culleredo', 'culleredo'),
    ('03059', 'Crevillent', 'crevillent'),
    ('12138', 'Vinaròs', 'vinaros'),
    ('38028', 'Puerto de la Cruz', 'puerto-de-la-cruz'),
    ('46094', 'Catarroja', 'catarroja'),
    ('02037', 'Hellín', 'hellin'),
    ('13087', 'Valdepeñas', 'valdepenas'),
    ('28181', 'Villaviciosa de Odón', 'villaviciosa-de-odon'),
    ('39016', 'Camargo', 'camargo'),
    ('41024', 'Carmona', 'carmona'),
    ('30036', 'San Pedro del Pinatar', 'san-pedro-del-pinatar'),
    ('08163', 'Pineda de Mar', 'pineda-de-mar'),
    ('48027', 'Durango', 'durango'),
    ('46005', 'Alaquàs', 'alaquas'),
    ('35014', 'La Oliva', 'la-oliva'),
    ('07032', 'Maó', 'mao'),
    ('04102', 'Vícar', 'vicar'),
    ('24142', 'San Andrés del Rabanedo', 'san-andres-del-rabanedo'),
    ('14056', 'Puente Genil', 'puente-genil'),
    ('07046', 'Sant Antoni de Portmany', 'sant-antoni-de-portmany'),
    ('07048', 'Sant Josep de sa Talaia', 'sant-josep-de-sa-talaia'),
    ('12009', 'Almassora', 'almassora'),
    ('21044', 'Lepe', 'lepe'),
    ('12027', 'Benicarló', 'benicarlo'),
    ('11030', 'Rota', 'rota'),
    ('29038', 'Cártama', 'cartama'),
    ('46235', 'Sueca', 'sueca'),
    ('08114', 'Martorell', 'martorell'),
    ('03090', 'Mutxamel', 'mutxamel'),
    ('41021', 'Camas', 'camas'),
    ('08172', 'Premià de Mar', 'premia-de-mar'),
    ('38011', 'Candelaria', 'candelaria'),
    ('08263', 'Sant Vicenç dels Horts', 'sant-vicenc-dels-horts'),
    ('36045', 'Redondela', 'redondela'),
    ('46070', 'Bétera', 'betera'),
    ('48084', 'Sestao', 'sestao'),
    ('46029', 'Algemesí', 'algemesi'),
    ('46186', 'Paiporta', 'paiporta'),
    ('03047', 'Calp', 'calp'),
    ('28104', 'Paracuellos de Jarama', 'paracuellos-de-jarama'),
    ('29008', 'Alhaurín el Grande', 'alhaurin-el-grande'),
    ('30022', 'Jumilla', 'jumilla'),
    ('46202', 'La Pobla de Vallbona', 'la-pobla-de-vallbona'),
    ('41053', 'Lebrija', 'lebrija'),
    ('20030', 'Eibar', 'eibar'),
    ('18017', 'Almuñécar', 'almunecar'),
    ('08123', 'Molins de Rei', 'molins-de-rei'),
    ('46102', 'Quart de Poblet', 'quart-de-poblet'),
    ('03119', "Sant Joan d'Alacant", 'sant-joan-d-alacant'),
    ('46181', 'Oliva', 'oliva'),
    ('29042', 'Coín', 'coin'),
    ('08196', 'Sant Andreu de la Barca', 'sant-andreu-de-la-barca'),
    ('41065', 'Morón de la Frontera', 'moron-de-la-frontera'),
    ('39052', 'Piélagos', 'pielagos'),
    ('15073', 'Ribeira', 'ribeira'),
    ('03093', 'Novelda', 'novelda'),
    ('28040', 'Ciempozuelos', 'ciempozuelos'),
    ('12084', 'Onda', 'onda'),
    ('36008', 'Cangas', 'cangas'),
    ('02081', 'Villarrobledo', 'villarrobledo'),
    ('46013', 'Alboraia', 'alboraia'),
    ('30015', 'Caravaca de la Cruz', 'caravaca-de-la-cruz'),
    ('08260', 'Santa Perpètua de Mogoda', 'santa-perpetua-de-mogoda'),
    ('46147', 'Llíria', 'lliria'),
    ('06153', 'Villanueva de la Serena', 'villanueva-de-la-serena'),
    ('41093', 'Tomares', 'tomares'),
    ('08051', 'Castellar del Vallès', 'castellar-del-valles'),
    ('26036', 'Calahorra', 'calahorra'),
    ('43161', 'Valls', 'valls'),
    ('46105', 'Cullera', 'cullera'),
    ('04003', 'Adra', 'adra'),
    ('28152', 'Torrelodones', 'torrelodones'),
    ('28084', 'Mejorada del Campo', 'mejorada-del-campo'),
    ('18021', 'Armilla', 'armilla'),
    ('03018', 'Altea', 'altea'),
    ('08118', 'El Masnou', 'el-masnou'),
    ('21005', 'Almonte', 'almonte'),
    ('08147', 'Olesa de Montserrat', 'olesa-de-montserrat'),
    ('03079', 'Ibi', 'ibi'),
    ('35009', 'Gáldar', 'galdar'),
    ('46214', 'Riba-roja de Túria', 'riba-roja-de-turia'),
    ('15017', 'Cambre', 'cambre'),
    ('17117', 'Palafrugell', 'palafrugell'),
    ('03902', 'Pilar de la Horadada', 'pilar-de-la-horadada'),
    ('38043', 'Tacoronte', 'tacoronte'),
    ('48902', 'Erandio', 'erandio'),
    ('38035', 'San Miguel de Abona', 'san-miguel-de-abona'),
    ('38022', 'Icod de los Vinos', 'icod-de-los-vinos'),
    ('11008', 'Los Barrios', 'los-barrios'),
    ('02009', 'Almansa', 'almansa'),
    ('30008', 'Alhama de Murcia', 'alhama-de-murcia'),
    ('48036', 'Galdakao', 'galdakao'),
    ('23060', 'Martos', 'martos'),
    ('21050', 'Moguer', 'moguer'),
    ('41058', 'Mairena del Alcor', 'mairena-del-alcor'),
    ('35024', 'Teguise', 'teguise'),
    ('11014', 'Conil de la Frontera', 'conil-de-la-frontera'),
    ('43171', 'Vila-seca', 'vila-seca'),
    ('28176', 'Villanueva de la Cañada', 'villanueva-de-la-canada'),
    ('18905', 'Las Gabias', 'las-gabias'),
    ('36026', 'Marín', 'marin'),
    ('46194', 'Picassent', 'picassent'),
    ('41086', 'San Juan de Aznalfarache', 'san-juan-de-aznalfarache'),
    ('43014', 'Amposta', 'amposta'),
    ('20079', 'Zarautz', 'zarautz'),
    ('17160', 'Sant Feliu de Guíxols', 'sant-feliu-de-guixols'),
    ('03015', 'Almoradí', 'almoradi'),
    ('41017', 'Bormujos', 'bormujos'),
    ('47076', 'Laguna de Duero', 'laguna-de-duero'),
    ('47010', 'Arroyo de la Encomienda', 'arroyo-de-la-encomienda'),
    ('36042', 'Ponteareas', 'ponteareas'),
    ('21002', 'Aljaraque', 'aljaraque'),
    ('38019', 'Guía de Isora', 'guia-de-isora'),
    ('30038', 'Las Torres de Cotillas', 'las-torres-de-cotillas'),
    ('08076', 'Esparreguera', 'esparreguera'),
    ('03019', 'Aspe', 'aspe'),
    ('31086', 'Valle de Egüés', 'valle-de-egues'),
    ('11007', 'Barbate', 'barbate'),
    ('46022', 'Alfafar', 'alfafar'),
    ('29091', 'Torrox', 'torrox'),
    ('20055', 'Arrasate', 'arrasate'),
    ('46171', 'Moncada', 'moncada'),
    ('46083', 'Carcaixent', 'carcaixent'),
    ('21010', 'Ayamonte', 'ayamonte'),
    ('07003', 'Alcúdia', 'alcudia'),
    ('18127', 'Maracena', 'maracena'),
    ('14042', 'Montilla', 'montilla'),
    ('38020', 'Güímar', 'guimar'),
    ('33016', 'Castrillón', 'castrillon'),
    ('35015', 'Pájara', 'pajara'),
    ('46205', 'Puçol', 'pucol'),
    ('31060', 'Burlada', 'burlada'),
    ('35028', 'Tías', 'tias'),
    ('29075', 'Nerja', 'nerja'),
    ('14055', 'Priego de Córdoba', 'priego-de-cordoba'),
    ('30041', 'La Unión', 'la-union'),
    ('03011', "L'Alfàs del Pi", 'l-alfas-del-pi'),
    ('21021', 'Cartaya', 'cartaya'),
    ('21042', 'Isla Cristina', 'isla-cristina'),
    ('08112', 'Manlleu', 'manlleu'),
    ('23002', 'Alcalá la Real', 'alcala-la-real'),
    ('35012', 'Mogán', 'mogan'),
    ('28132', 'San Martín de la Vega', 'san-martin-de-la-vega'),
    ('18022', 'Atarfe', 'atarfe'),
    ('46213', 'Requena', 'requena'),
    ('18122', 'Loja', 'loja'),
    ('36039', 'O Porriño', 'o-porrino'),
    ('17015', 'Banyoles', 'banyoles'),
    ('28009', 'Algete', 'algete'),
    ('08219', 'Vilassar de Mar', 'vilassar-de-mar'),
    ('08035', 'Calella', 'calella'),
    ('30902', 'Los Alcázares', 'los-alcazares'),
    ('04053', 'Huércal-Overa', 'huercal-overa'),
    ('08086', 'Les Franqueses del Vallès', 'les-franqueses-del-valles'),
    ('08221', 'Sant Just Desvern', 'sant-just-desvern'),
    ('28073', 'Humanes de Madrid', 'humanes-de-madrid'),
    ('04100', 'Vera', 'vera'),
    ('38024', 'Los Llanos de Aridane', 'los-llanos-de-aridane'),
    ('18023', 'Baza', 'baza'),
    ('12028', 'Benicàssim', 'benicassim'),
    ('46230', 'Silla', 'silla'),
    ('18193', 'La Zubia', 'la-zubia'),
    ('14049', 'Palma del Río', 'palma-del-rio'),
    ('30009', 'Archena', 'archena'),
    ('50067', 'Calatayud', 'calatayud'),
    ('47085', 'Medina del Campo', 'medina-del-campo'),
    ('03049', 'Callosa de Segura', 'callosa-de-segura'),
    ('17152', 'Roses', 'roses'),
    ('08238', 'Sant Quirze del Vallès', 'sant-quirze-del-valles'),
    ('20040', 'Hernani', 'hernani'),
    ('20071', 'Tolosa', 'tolosa'),
    ('36024', 'Lalín', 'lalin'),
    ('11016', 'Chipiona', 'chipiona'),
    ('08110', 'Malgrat de Mar', 'malgrat-de-mar'),
    ('31901', 'Barañáin', 'baranain'),
    ('36017', 'A Estrada', 'a-estrada'),
    ('14013', 'Cabra', 'cabra'),
    ('46116', "L'Eliana", 'l-eliana'),
    ('18003', 'Albolote', 'albolote'),
    ('48003', 'Amorebieta-Etxano', 'amorebieta-etxano'),
    ('35018', 'San Bartolomé', 'san-bartolome'),
    ('28172', 'Villalbilla', 'villalbilla'),
    ('03076', 'Guardamar del Segura', 'guardamar-del-segura'),
    ('41011', 'Arahal', 'arahal'),
    ('20902', 'Lasarte-Oria', 'lasarte-oria'),
    ('07022', 'Felanitx', 'felanitx'),
    ('41102', 'El Viso del Alcor', 'el-viso-del-alcor'),
    ('25217', 'Tàrrega', 'tarrega'),
    ('35034', 'Yaiza', 'yaiza'),
    ('41060', 'Marchena', 'marchena'),
    ('03094', 'La Nucia', 'la-nucia'),
    ('27031', 'Monforte de Lemos', 'monforte-de-lemos'),
    ('50272', 'Utebo', 'utebo'),
    ('36029', 'Moaña', 'moana'),
    ('17118', 'Palamós', 'palamos'),
    ('08284', 'Tordera', 'tordera'),
    ('08046', 'Cardedeu', 'cardedeu'),
    ('08202', 'Sant Celoni', 'sant-celoni'),
    ('15011', 'Boiro', 'boiro'),
    ('30021', 'Fuente Álamo de Murcia', 'fuente-alamo-de-murcia'),
    ('15082', 'Teo', 'teo'),
    ('18089', 'Guadix', 'guadix'),
    ('28131', 'San Lorenzo de El Escorial', 'san-lorenzo-de-el-escorial'),
    ('08033', 'Caldes de Montbui', 'caldes-de-montbui'),
    ('08159', 'Parets del Vallès', 'parets-del-valles'),
    ('24222', 'Villaquilambre', 'villaquilambre'),
    ('22158', 'Monzón', 'monzon'),
    ('35021', 'Santa Brígida', 'santa-brigida'),
    ('29068', 'Manilva', 'manilva'),
    ('28177', 'Villanueva del Pardillo', 'villanueva-del-pardillo'),
    ('04052', 'Huércal de Almería', 'huercal-de-almeria'),
    ('46111', 'Chiva', 'chiva'),
    ('11035', 'Tarifa', 'tarifa'),
    ('39008', 'El Astillero', 'el-astillero'),
    ('14007', 'Baena', 'baena'),
    ('43153', 'Torredembarra', 'torredembarra'),
    ('30029', 'Mula', 'mula'),
    ('46238', 'Tavernes de la Valldigna', 'tavernes-de-la-valldigna'),
    ('36051', 'Sanxenxo', 'sanxenxo'),
    ('36035', 'Nigrán', 'nigran'),
    ('48069', 'Mungia', 'mungia'),
    ('08161', 'Piera', 'piera'),
    ('38032', 'El Rosario', 'el-rosario'),
    ('03113', 'Rojales', 'rojales'),
    ('41055', 'Lora del Río', 'lora-del-rio'),
    ('01036', 'Laudio', 'laudio'),
    ('08074', 'Cubelles', 'cubelles'),
    ('22048', 'Barbastro', 'barbastro'),
    ('28068', 'Guadarrama', 'guadarrama'),
    ('30033', 'Puerto Lumbreras', 'puerto-lumbreras'),
    ('25040', 'Balaguer', 'balaguer'),
    ('46007', 'Albal', 'albal'),
    ('46164', 'Massamagrell', 'massamagrell'),
    ('13039', 'Daimiel', 'daimiel'),
    ('13053', 'Manzanares', 'manzanares'),
    ('08022', 'Berga', 'berga'),
    ('07042', 'Pollença', 'pollenca'),
    ('15075', 'Sada', 'sada'),
    ('10131', 'Navalmoral de la Mata', 'navalmoral-de-la-mata'),
    ('08041', 'Canovelles', 'canovelles'),
    ('49021', 'Benavente', 'benavente'),
    ('08088', 'La Garriga', 'la-garriga'),
    ('36055', 'Tui', 'tui'),
    ('41068', 'Osuna', 'osuna'),
    ('28054', 'El Escorial', 'el-escorial'),
    ('36041', 'Poio', 'poio'),
    ('46085', 'Carlet', 'carlet'),
    ('08006', 'Arenys de Mar', 'arenys-de-mar'),
    ('46054', 'Benetússer', 'benetusser'),
    ('08136', 'Montornès del Vallès', 'montornes-del-valles'),
    ('23010', 'Bailén', 'bailen'),
    ('35030', 'Tuineje', 'tuineje'),
    ('50095', 'Ejea de los Caballeros', 'ejea-de-los-caballeros'),
    ('41029', 'Castilleja de la Cuesta', 'castilleja-de-la-cuesta'),
    ('48046', 'Gernika-Lumo', 'gernika-lumo'),
    ('18062', 'Churriana de la Vega', 'churriana-de-la-vega'),
    ('43051', 'Cunit', 'cunit'),
    ('48017', 'Bermeo', 'bermeo'),
    ('41007', 'La Algaba', 'la-algaba'),
    ('14054', 'Pozoblanco', 'pozoblanco'),
    ('16203', 'Tarancón', 'tarancon'),
    ('06158', 'Zafra', 'zafra'),
    ('20036', 'Hondarribia', 'hondarribia'),
    ('44013', 'Alcañiz', 'alcaniz'),
    ('31907', 'Zizur Mayor', 'zizur-mayor'),
    ('08107', "Lliçà d'Amunt", 'llica-d-amunt'),
    ('41040', 'Espartinas', 'espartinas'),
    ('45121', 'Ocaña', 'ocana'),
    ('30901', 'Santomera', 'santomera'),
    ('11038', 'Ubrique', 'ubrique'),
    ('43136', 'La Ràpita', 'la-rapita'),
    ('21060', 'Punta Umbría', 'punta-umbria'),
    ('41020', 'Las Cabezas de San Juan', 'las-cabezas-de-san-juan'),
    ('08295', 'Vallirana', 'vallirana'),
    ('04035', 'Cuevas del Almanzora', 'cuevas-del-almanzora'),
    ('08072', 'Corbera de Llobregat', 'corbera-de-llobregat'),
    ('28083', 'Meco', 'meco'),
    ('13056', 'Miguelturra', 'miguelturra'),
    ('50089', 'Cuarte de Huerva', 'cuarte-de-huerva'),
    ('33020', 'Corvera de Asturias', 'corvera-de-asturias'),
    ('02069', 'La Roda', 'la-roda'),
    ('28010', 'Alpedrete', 'alpedrete'),
    ('25137', 'Mollerussa', 'mollerussa'),
    ('33060', 'San Martín del Rey Aurelio', 'san-martin-del-rey-aurelio'),
    ('20064', 'Pasaia', 'pasaia'),
    ('08156', 'Palau-solità i Plegamans', 'palau-solita-i-plegamans'),
    ('18175', 'Santa Fe', 'santa-fe'),
    ('38037', 'Santa Cruz de la Palma', 'santa-cruz-de-la-palma'),
    ('22112', 'Fraga', 'fraga'),
    ('38039', 'Santa Úrsula', 'santa-ursula'),
    ('08285', 'Torelló', 'torello'),
    ('19024', 'Alovera', 'alovera'),
    ('23009', 'Baeza', 'baeza'),
    ('48034', 'Ermua', 'ermua'),
    ('33076', 'Villaviciosa', 'villaviciosa'),
    ('08040', 'Canet de Mar', 'canet-de-mar'),
    ('07044', 'Sa Pobla', 'sa-pobla'),
    ('20018', 'Azpeitia', 'azpeitia'),
    ('18145', 'Ogíjares', 'ogijares'),
    ('36033', 'Mos', 'mos'),
    ('06088', 'Montijo', 'montijo'),
    ('46031', 'Alginet', 'alginet'),
    ('27066', 'Viveiro', 'viveiro'),
    ('48085', 'Sopela', 'sopela'),
    ('13079', 'La Solana', 'la-solana'),
    ('36021', 'Gondomar', 'gondomar'),
    ('37294', 'Santa Marta de Tormes', 'santa-marta-de-tormes'),
    ('26018', 'Arnedo', 'arnedo'),
    ('43092', 'Mont-roig del Camp', 'mont-roig-del-camp'),
    ('28160', 'Valdemorillo', 'valdemorillo'),
    ('12082', 'Nules', 'nules'),
    ('41087', 'Sanlúcar la Mayor', 'sanlucar-la-mayor'),
    ('28090', 'Moralzarzal', 'moralzarzal'),
    ('28167', 'Velilla de San Antonio', 'velilla-de-san-antonio'),
    ('30017', 'Cehegín', 'cehegin'),
    ('14017', 'La Carlota', 'la-carlota'),
    ('23024', 'La Carolina', 'la-carolina'),
    ('32019', 'O Carballiño', 'o-carballino'),
    ('45173', 'Torrijos', 'torrijos'),
    ('20009', 'Andoain', 'andoain'),
    ('35023', 'Santa María de Guía de Gran Canaria', 'santa-maria-de-guia-de-gran-canaria'),
]
CODS = [c for c, *_ in CIUDADES]


def familia(a, nombre=''):
    """Familia de una candidatura municipal, de 1979 a 2023. Lo que no encaja es «local»: lleva sus propias siglas."""
    a, nm = str(a).upper().strip().replace('.', ''), str(nombre).upper()
    # Las siglas solas engañan (CP = Contigo Pódese, Convergencia Poblera…; AP-EP-And = Partido Andalucista): si hay nombre, tiene que ser del PP
    nm_pp = not nm or bool(re.search(r'\bPP\b', nm)) or bool(re.search(r'(PARTIDO|PARTIT|ALIANZA|COALICIÓN|COALICION|GRUPO|PARTIDU) POPULAR', nm)) \
        or any(k in nm for k in ('COALICIÓN DEMOCRÁTICA', 'COALICION DEMOCRATICA'))
    if (re.match(r'^(PP\b|PP-|AP\b|AP-|CD\b|CP\b|AP-PDP)', a) and nm_pp) or 'PARTIDO POPULAR' in nm or 'ALIANZA POPULAR' in nm or 'COALICIÓN POPULAR' in nm:
        return 'PP'
    if a == 'UPN' or 'UNIÓN DEL PUEBLO NAVARRO' in nm or 'UNION DEL PUEBLO NAVARRO' in nm:
        return 'UPN'
    if 'PSOE' in a or re.match(r'^PSC|^PSE|^PSDEG|^PSIB|^PSN', a) or 'PARTIT DELS SOCIALISTES' in nm or 'PARTIDO SOCIALISTA OBRERO' in nm \
            or 'CANDIDATURA DE PROGR' in nm:  # «X - Candidatura de Progrés»: Interior las acumula con el PSC-CP (código 000923)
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
    if (a.startswith('ERC') or a.startswith('ESQUERRA') or 'ESQUERRA REPUBLICANA' in nm) and not a.startswith('EUPV'):
        return 'ERC'   # «EUPV-ERPV» (Riba-roja 2019) la encabeza Esquerra Unida
    if a.startswith('JUNTS') and nm.startswith('JUNTS') and 'ESQUER' in nm.upper().replace('ESQUERRA UNIDA', ''):
        return 'ERC'   # «Junts x Sant Vicenç = Vicentins pel Canvi + Esquerra» (2011-2019), la lista de ERC, no Junts
    if nm.startswith('JUNTS') and 'ESQUERRA -' in nm and 'ACORD MUNICIPAL' in nm:
        return 'ERC'   # «Junts per Alboraia: Esquerra-SI-Iniciativa-Acord Municipal» (2011): Acord Municipal es la marca de ERC
    if 'PACTE LOCAL' in nm:
        return 'LOCAL'   # Ara Pacte Local (2023), la plataforma del espacio del PDeCAT, no Junts: «Junts per Esparreguera - Ara Pacte Local», Cubelles
    if a == 'EA' or a.startswith('EA-') or 'EUSKO ALKARTASUNA' in nm:
        return 'EA'
    if a.startswith('CIU') or a.startswith('JUNTS') or a.startswith('JXCAT') or a.startswith('TRIAS') or nm.startswith('JUNTS') or 'CONVERGÈNCIA I UNIÓ' in nm \
            or re.search(r'(^|[-–] ?)JUNTS( PER CATALUNYA)?( ?[-–]|$)', nm) \
            or (a == 'CM' and re.search(r'COMPROM[IÍ]S MUNICIPAL', nm)):   # Compromís Municipal = la marca municipal de Junts (Vila-seca, Molins, Cunit…)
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


DESCUADRES = []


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
            dif = sum(f[2] for f in listas) - t.party_ballots
            if abs(dif) > {2015: 200, 2011: 10}.get(y, 0):
                assert c not in CODS[:130], (c, y)   # en las 130 primeras cuadra; de la 131 en adelante se anota y se revisa a mano
                DESCUADRES.append((c, y, int(dif), int(t.party_ballots)))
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
    json.dump(DESCUADRES, open('/mnt/project-files/ciudades-23m/descuadres.json', 'w'))
    print('descuadres:', len(DESCUADRES))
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
