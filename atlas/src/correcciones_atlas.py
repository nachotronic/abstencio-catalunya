"""Fe de errores del Atlas: {slug: [(fecha ISO, texto)]}. paginas.py lo muestra en la propia pieza (ficha «Correcciones»),
le pone esa fecha como «actualizado» y lo lista en atlas/correcciones/. Añadir una línea cada vez que cambie un dato
o una conclusión de una pieza publicada; las erratas que no cambian el sentido no se anotan.
"""

D = '2026-10-08'
DATOS = ('Se recalculan las cifras de 2004 con la agrupación de partidos revisada el 8 de octubre (el PSA y otros partidos '
         'con «socialista» en el nombre que no son el PSOE pasan a Otros). ')

CORRECCIONES = {
    'tias': [('2026-12-01', 'La ficha decía que las listas que solo se presentan en una comunidad sumaron el 15,3 % en España y el 10,3 % en Tías. '
                            'Esas cifras eran todo lo que no es PP, PSOE, Vox o Frente Amplio, voto en blanco incluido. Ahora se dice así, y se '
                            'añade que Coalición Canaria sacó el 5,5 % en Tías. La distancia con España y el resto de la ficha no cambian.')],
    'los-palacios-y-villafranca': [(D, DATOS + 'El PSOE de 2004 en Los Palacios pasa del 65,5 % al 65,0 % (66 % → 65 % en el titular) '
                                       'y el de la provincia de Sevilla, del 58,7 % al 58,3 %. La conclusión no cambia.')],
    'manilva': [(D, DATOS + 'La izquierda de 2004 en Manilva pasa del 65,4 % al 64,9 %, su caída de 29,3 a 28,7 puntos, la de la provincia '
                    'de 13,9 a 13,5 y la diferencia de 15,3 a 15,2. Casares pasa del 74,6 % al 74,3 % y Estepona del 56,1 % al 55,8 %. '
                    'En la tabla de las diez mayores caídas entra La Carlota y sale Requena. Manilva sigue siendo la primera. '
                    'Además, la caída del texto se calcula ahora sin redondear antes, como en la tabla.')],
    'puerto-real': [(D, DATOS + 'La izquierda de 2004 pasa del 70,8 % al 69,7 % en Puerto Real y del 58,2 % al 56,7 % en la provincia; '
                        'la distancia de 2004, de 12,6 a 13,0 puntos. La conclusión no cambia.')],
    'arahal-marchena': [(D, DATOS + 'El PSOE de 2004 pasa del 70,9 % al 70,6 % en Arahal y del 57,4 % al 53,1 % en Marchena.')],
    'cabra-montilla': [(D, DATOS + 'El PSOE de 2004 pasa del 49,4 % al 49,0 % en Cabra y del 49,2 % al 49,0 % en Montilla.')],
    'pueblos-pequenos': [(D, 'Se recalcula con los datos de participación revisados el 8 de octubre: los municipios con dato en las dos '
                             'elecciones pasan de 8.086 a 8.082, los de menos de 2.000 habitantes de 5.821 a 5.817 (en 3.494 se votó más en las '
                             'municipales, antes 3.498) y la participación municipal de los pueblos de 250 a 500 habitantes, del 78,5 % al 78,4 %. '
                             'La conclusión no cambia.')],
    'sant-cugat-badia': [(D, 'La pregunta llamaba a Sant Cugat «el municipio más rico del Vallès». Según la propia tabla, Matadepera tiene más '
                             'renta. Ahora dice «uno de los municipios más ricos del Vallès». En el gráfico, el PSC en Terrassa pasa de 36 a 37 '
                             '(36,5 redondeado).')],
    'aranda-miranda': [(D, 'Se quita la frase «Aranda se ha movido con su provincia», que los datos de la pieza no sostienen: la derecha subió '
                           '7,7 puntos en Aranda y 1,6 en la provincia. Ahora se dan las tres subidas.')],
    'cuencas-mineras-asturianas': [(D, 'El ladillo «IU, por delante del PSOE» generalizaba: IU ganó las municipales en Mieres y Langreo, y el '
                                       'PSOE en Aller. Ahora dice «IU gana en Mieres y Langreo».')],
    'lalin-vilanova-de-arousa': [(D, 'El titular decía «el PP» por encima de lo previsto, pero lo que mide el modelo es el voto a PP, Vox y Cs. '
                                     'Ahora dice «la derecha». Las cifras no cambian.')],
    'paro-renta-participacion': [(D, 'El subtítulo decía que el desempleo «pesa más que el dinero en la abstención», una afirmación causal que '
                                     'la pieza no puede sostener; ahora dice que el paro marca más diferencias en la participación. '
                                     'La frase sobre los quintiles decía que la distancia «se encoge» al subir la renta, pero en el quinto '
                                     'quintil vuelve a subir (3,2 puntos); ahora se da también ese dato.')],
    'sur-de-madrid': [(D, 'Boadilla del Monte votó a la derecha 14,6 puntos más de lo previsto, no 14,5 (se restaban cifras ya redondeadas). '
                          'La pregunta decía que Madrid es «la provincia donde más gana el PP»; lo es en diputados, no en porcentaje, y '
                          'ahora lo dice así.')],
    'capitales-municipales': [(D, '«Ninguna capital se quedó a 10 puntos de su provincia» pasa a «a más de 10 puntos», que es lo que dicen los datos.')],
    'morrazo-sanxenxo': [(D, 'El ladillo «El Morrazo frente a la otra orilla» incluía a Marín, que está en la misma orilla que Bueu. '
                             'Ahora dice «frente a sus vecinos».')],
    'a-illa-vilanova-de-arousa': [(D, 'Se quita de «Lo que no sabemos» que la fecha de la segregación no estaba documentada: la pieza ya la '
                                      'documenta (1 de enero de 1997) con el Diario Oficial de Galicia.')],
}

C = '2026-12-14'
CERE = ('El censo de las municipales sumaba dos veces a los extranjeros de la Unión Europea inscritos: el «censo del INE» que publica '
        'Interior ya los incluye y se volvían a añadir. Con el censo correcto, la participación municipal sube algo, sobre todo donde viven '
        'muchos europeos. ')
for _slug, _txt in {
    'capitales-municipales': CERE + 'Las capitales que votaron menos que el resto de su provincia en mayo de 2023 pasan de 45 a 46 (en 2015, de 44 a 45). '
        'Las de más distancia son ahora Zamora (−14,9), Soria (−14,4), Cuenca (−13,7), Huelva (−12,4), Salamanca (−11,7) y, empatadas, Ávila y Badajoz (−11,6). '
        'Las que votaron más que su provincia son cuatro y no cinco: Toledo queda 0,4 puntos por debajo.',
    'pueblos-pequenos': CERE + 'La participación municipal de España pasa del 63,2 % al 63,9 %. En los pueblos de 250 a 1.000 habitantes votaron más '
        'en mayo casi tres de cada cuatro (antes, dos de cada tres); en los de menos de 100, el 54,4 % (antes, la mitad). En los de 2.000 a 5.000 la '
        'participación municipal pasa a ser algo mayor que la de las generales (72,8 % frente a 72,6 %). De menos de 2.000 habitantes, 3.858 municipios '
        'votaron más en mayo (antes 3.494), y de más de 20.000, 7 (antes 4). El titular no cambia.',
    'jodar': CERE + 'La participación municipal de la provincia de Jaén pasa del 69,4 % al 69,5 % en 2023 y del 68,9 % al 69,0 % en 2019. En la tabla también suben una décima la provincia en 2007, 2011 y 2015 y Jódar en 2011 y 2015. La conclusión no cambia.',
    'vigo': CERE + 'La participación de Vigo en las municipales de mayo de 2023 pasa del 57,3 % al 57,5 %.',
    'los-palacios-y-villafranca': CERE + 'La participación de Los Palacios en las municipales de mayo de 2023 pasa del 63,4 % al 63,6 %.',
    'sant-cugat-badia': CERE + 'La participación en las municipales de mayo de 2023 pasa del 57,4 % al 58,5 % en Sant Cugat y del 48,2 % al 48,3 % en Badia.',
    'badalona': CERE + 'La participación de Badalona en las municipales pasa del 57,9 % al 58,1 % en 2023, del 57,4 % al 57,5 % en 2015 y del 63,6 % al 63,9 % en 2019.',
}.items():
    CORRECCIONES.setdefault(_slug, []).append((C, _txt))
