"""Textos de las piezas de las 30 ciudades (ciudades_23m.py): alcaldes con sus fuentes, contexto y titular de cada ciudad.

Cada cifra del texto sale de ctx['C'] (calculada en ciudades_23m.py desde los votos de Interior y el padrón del INE); los hechos de
fuera (alcaldes, investiduras, mociones de censura, candidatos) llevan su enlace a la fuente. Redacción descriptiva: los mapas por
sección describen barrios, no personas.
"""

A = 'https://mapaelectoral.es/actualidad/'
WIKI_ALC = 'https://es.wikipedia.org/wiki/Anexo:Alcaldes_de_'


def par(tipo, t):
    return f'<p data-tipo="{tipo}">{t}</p>\n'


def h2(t):
    return f'<h2>{t}</h2>\n'


def lk(u, t):
    return f'<a href="{u}">{t}</a>'


def num_palabra(k):
    return {1: 'una', 2: 'dos', 3: 'tres', 4: 'cuatro', 5: 'cinco', 6: 'seis', 7: 'siete', 8: 'ocho', 9: 'nueve', 10: 'diez', 11: 'once',
            12: 'doce', 13: 'trece', 14: 'catorce', 15: 'quince', 16: 'dieciséis', 17: 'diecisiete'}.get(k, str(k))


TEXTOS = {}

# =====================================================================================================================
# VALLADOLID
# =====================================================================================================================
VA_DEBATE_23 = 'https://www.eldebate.com/espana/20230617/nacionalismo-gallego-hace-alcaldia-santiago-compostela_122380.html'
VA_PACTO_23 = 'https://vivirediciones.es/vivir-ultima-hora/pp-y-vox-llegan-a-un-acuerdo-para-gobernar-en-coalicion-el-ayuntamiento-de-valladolid/'
VA_EFE_15 = 'https://elfarodeceuta.es/el-alcalde-de-valladolid/'
VA_BOLANOS = 'https://www.elespanol.com/castilla-y-leon/region/20181103/adios-rodriguez-bolanos-primer-alcalde-democracia-valladolid/350465682_0.html'
VA_CARNERO_26 = 'https://www.eldebate.com/espana/castilla-y-leon/20260722/carnero-busca-seguir-siendo-dique-contra-sanchismo-valladolid-reta-puente-venga-le-espero_442148.html'


def valladolid(x):
    C, G, n, p1, sg = x['C'], x['G'], x['n'], x['p1'], x['sg']
    s23, s26 = C['sec_gana_m23'], C['sec_gana_g26']
    titulo = f'El PSOE ganó Valladolid por {n(C["m23_dif_votos"])} votos y gobierna el PP'
    entradilla = (f'En mayo de 2023, socialistas y populares empataron a {C["m23_PSOE_esc"]} concejales. El PSOE ganó en {s23["PSOE"]} de las '
                  f'{C["secciones"]} secciones censales, pero Jesús Julio Carnero es alcalde con los votos de Vox. En 2027 el pleno pasa de '
                  f'{C["m23_esc"]} a {C["n_esc27"]} concejales.')
    c = ''
    c += par('dato', f'Valladolid eligió alcalde en mayo de 2023 casi a cara o cruz. La lista del PSOE sacó {n(C["m23_PSOE_votos"])} votos, el {p1(C["m23_PSOE_pct"])} %; '
                     f'la del PP, {n(C["m23_PP_votos"])}, el {p1(C["m23_PP_pct"])} %. Fueron {n(C["m23_dif_votos"])} votos de diferencia en una ciudad de más de '
                     f'{n(C["m23_censo"] // 1000 * 1000)} electores, y los dos se quedaron con {C["m23_PSOE_esc"]} concejales cada uno. Vox, con el {p1(C["m23_VOX_pct"])} %, '
                     f'sacó {C["m23_VOX_esc"]}, y Valladolid Toma la Palabra, que había gobernado con los socialistas, {C["m23_TLP_esc"]}.')
    c += par('contexto', f'La suma decidió. PP y Vox llegaban a {C["m23_PP_esc"] + C["m23_VOX_esc"]}, justo la mayoría absoluta de un pleno de {C["m23_esc"]}; '
                         f'PSOE y Toma la Palabra se quedaban en {C["m23_PSOE_esc"] + C["m23_TLP_esc"]}. El 17 de junio de 2023 Jesús Julio Carnero (PP) fue '
                         f'investido alcalde con el apoyo de los concejales de Vox, {lk(VA_DEBATE_23, "según contó El Debate")}, y los dos partidos '
                         f'{lk(VA_PACTO_23, "pactaron un gobierno de coalición")} con Irene Carvajal, de Vox, como vicealcaldesa. Se acababan ocho años de Óscar Puente.')
    c += G['esc']
    c += h2('Cuatro alcaldes en 44 años')
    c += par('contexto', f'Valladolid ha tenido cuatro alcaldes desde 1979. Tomás Rodríguez Bolaños, socialista, ganó las primeras '
                         f'municipales y necesitó {lk(VA_BOLANOS, "un acuerdo con el PCE")} para ser investido; gobernó dieciséis años. En 1991 el PP ya fue la lista '
                         f'más votada, con el {p1(x["H"][3]["listas"][0]["pct"])} %, pero Rodríguez Bolaños revalidó el mandato. El vuelco llegó en 1995 con '
                         f'Francisco Javier León de la Riva, que encadenó veinte años y cinco mayorías absolutas del PP.')
    c += par('contexto', f'En 2015 la lista de León de la Riva volvió a ser la más votada ({p1(x["H"][9]["listas"][0]["pct"])} %), pero perdió la mayoría. Óscar Puente fue '
                         f'investido con {lk(VA_EFE_15, "los votos de los ocho concejales del PSOE, los de Valladolid Toma la Palabra y los tres de Sí Se Puede")}, '
                         f'según la crónica de Efe. Es la tercera vez desde 1979 que la lista más votada en Valladolid no se queda con la alcaldía: 1991, 2015 y 2023.')
    c += G['alcaldes']
    c += h2('De rojo a azul, y vuelta')
    c += par('dato', f'El PSOE fue la lista más votada en las municipales de 1979, 1983 y 1987, y otra vez en 2019 y 2023. El PP lo fue en las siete de 1991 a 2015. '
                     f'El techo está en 1983: el {p1(x["H"][1]["listas"][0]["pct"])} % para la candidatura de Rodríguez Bolaños. El del PP, en 2011, con el '
                     f'{p1(x["H"][8]["listas"][0]["pct"])} % y {x["H"][8]["listas"][0]["esc"]} concejales de {x["H"][8]["n_esc"]}.')
    c += G['hist']
    c += h2('La ciudad, sección a sección')
    c += par('dato', f'El mapa de 2023 enseña dos Valladolid casi del mismo tamaño. El PSOE fue el más votado en {s23["PSOE"]} secciones y el PP en {s23["PP"]}; '
                     f'en {C["empates_m23"]} empataron a votos. Los socialistas ganaron en casi todas las secciones de Delicias, Rondilla, Pajarillos, '
                     f'La Victoria y San Isidro, y también en la mayoría de Parquesol; el PP, en todo el centro, de la Plaza Mayor a Campo Grande, y en '
                     f'Huerta del Rey, Covaresa y Las Villas. Cada sección enseña los votos y el porcentaje de cada lista y cuánto cambió desde 2019 allí '
                     f'donde la sección no cambió de límites ni de tamaño.')
    c += G['mapa_m23']
    c += h2('El 29N, otra ciudad')
    c += par('dato', f'Seis meses antes de las municipales, las generales del 29N dibujaron otro reparto. El PP fue el más votado en Valladolid con el '
                     f'{p1(C["g26_PP_pct"])} % y el PSOE se quedó en el {p1(C["g26_PSOE_pct"])} %; Vox sacó el {p1(C["g26_VOX_pct"])} %. El PP ganó en {s26["PP"]} '
                     f'de las {C["secciones_g26"]} secciones y el PSOE en {s26["PSOE"]}' + (f'; en {s26["EMPATE"]} empataron' if s26.get("EMPATE") else '') + '. Generales y municipales no son comparables uno a uno: el voto al alcalde va por su lado. Pero es la '
                     f'foto más reciente de la ciudad.')
    c += G['mapa_g26']
    c += par('dato', f'En las generales, Valladolid lleva décadas inclinada a la derecha. El PP (y antes AP) fue el más votado en {C["gen_n_pp"]} de las '
                     f'{C["gen_n"]} generales desde 1977; el PSOE, en {C["gen_n_psoe"]}: 1982, 1986 y las dos de 2019. La UCD ganó las dos primeras.')
    c += G['gen']
    c += h2('Quién vota y quién no')
    c += par('dato', f'En Valladolid se vota menos al alcalde que al Gobierno. La participación de las municipales quedó por debajo de la de las generales más '
                     f'cercanas en {C["part_m_menos"]} de las {C["part_n"]} elecciones desde 1979; en 2023, {p1(C["dif_part_23"])} puntos menos que en las generales '
                     f'de julio. Solo en 1987 votaron prácticamente los mismos en las dos.')
    c += G['part']
    c += par('dato', f'Dentro de la ciudad, la participación sigue a la renta. En el quinto de secciones con menos renta por unidad de consumo votó en las '
                     f'municipales de 2023 el {p1(C["part_q1"])} % del censo; en el quinto más rico, el {p1(C["part_q5"])} %. La sección que menos votó fue una de '
                     f'Pajarillos Bajos ({p1(C["part_sec_min"])} %); la que más, una de Huerta del Rey ({p1(C["part_sec_max"])} %).')
    c += G['mapa_renta']
    c += G['renta']
    c += h2('Una ciudad que vuelve a crecer')
    c += par('dato', f'Valladolid tenía {n(C["pob96"])} habitantes en 1996 y {n(C["pob26"])} a 1 de enero de 2026, un {p1(-C["crec96"])} % menos. Perdió población '
                     f'entre 2004 y 2022 y vuelve a ganarla: {n(C["crec22"])} vecinos más desde 2022. '
                     f'Es la ciudad número {C["puesto"]} de España por población. Su edad media, {p1(C["ciudad_edad_media"])} años, supera en cuatro a la de España, y '
                     f'tiene menos nacidos fuera ({p1(100 * C["ciudad_nacidos_fuera"])} %) y más titulados superiores ({p1(100 * C["ciudad_est_superior"])} %).')
    c += G['pad'] + G['perfil']
    c += h2('Lo que se juega el 23-M')
    c += par('dato', f'Esa recuperación tiene un efecto en el pleno. Con {n(C["pob26"])} habitantes en el padrón oficial de 2026, Valladolid vuelve a pasar de '
                     f'300.000 y elegirá {C["n_esc27"]} concejales en mayo de 2027, dos más que en 2023: la mayoría absoluta sube de {C["m23_may"]} a {C["may27"]}. '
                     f'Es la escala del artículo 179 de la Ley Electoral; el número exacto lo fijará el decreto de convocatoria.')
    c += par('contexto', f'Carnero {lk(VA_CARNERO_26, "anunció en julio que se presentará a la reelección")}. Preguntado por si temía que Puente volviera a '
                         f'presentarse, respondió: «Que venga, que le espero». Las encuestas publicadas están en '
                         f'{x["enc"]}, y los resultados de cada elección, en {x["ficha"]}.')
    preguntas = [
        ('¿Quién ganó las municipales de 2023 en Valladolid?',
         f'La lista del PSOE, con {n(C["m23_PSOE_votos"])} votos ({p1(C["m23_PSOE_pct"])} %), {n(C["m23_dif_votos"])} más que el PP. Los dos sacaron {C["m23_PSOE_esc"]} concejales.'),
        ('¿Por qué gobierna el PP en Valladolid si ganó el PSOE?',
         f'Porque PP ({C["m23_PP_esc"]}) y Vox ({C["m23_VOX_esc"]}) sumaron {C["m23_PP_esc"] + C["m23_VOX_esc"]} concejales, la mayoría absoluta del pleno, y votaron a Jesús Julio Carnero.'),
        ('¿Cuántos concejales elegirá Valladolid en 2027?',
         f'{C["n_esc27"]}, dos más que en 2023, porque el padrón oficial de 2026 le da {n(C["pob26"])} habitantes. La mayoría absoluta será de {C["may27"]}.'),
    ]
    tuit = (f'El PSOE ganó Valladolid en 2023 por {n(C["m23_dif_votos"])} votos. Gobierna el PP, con Vox.\n\n'
            f'Mapa sección a sección, 44 años de alcaldes y lo que cambia el 23-M (el pleno pasa a {C["n_esc27"]} concejales).')
    return dict(corto='Valladolid ante el 23-M', titulo=titulo, entradilla=entradilla, cuerpo=c, preguntas=preguntas, tuit=tuit)


TEXTOS['47186'] = dict(
    slug='valladolid-municipales-23m', encuestas='valladolid', pieza=valladolid,
    alias={'TOMA LA PALABRA': 'TLP', 'TOMA LA PAL': 'TLP'},
    cortos={'TLP': 'VTLP'},
    nombres={'TLP': 'Valladolid Toma la Palabra', 'SÍVA': 'Sí Se Puede Valladolid', 'Indep./1': 'Independientes'},
    concejales_2023={'PSOE': 11, 'PP': 11, 'VOX': 3, 'TLP': 2},   # El Debate (17-6-2023) y El Español: PSOE 11, PP 11, Vox 3, VTLP 2
    alcaldes=[('Tomás Rodríguez Bolaños', 'PSOE', 'PSOE', '1979', '1995'),
              ('Francisco Javier León de la Riva', 'PP', 'PP', '1995', '2015'),
              ('Óscar Puente', 'PSOE', 'PSOE', '2015', '2023'),
              ('Jesús Julio Carnero', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=(f'Fuente: <a href="{WIKI_ALC}Valladolid">Wikipedia, alcaldes de Valladolid</a>, <a href="{VA_BOLANOS}">El Español</a>, '
                     f'<a href="{VA_EFE_15}">Efe</a> y <a href="{VA_DEBATE_23}">El Debate</a>. No incluye a Francisco Bravo Revuelta, último alcalde '
                     'no elegido en unas municipales (febrero-abril de 1979).'),
    fuentes=[(f'{WIKI_ALC}Valladolid', 'Wikipedia, anexo de alcaldes de Valladolid'), (VA_BOLANOS, 'El Español, adiós a Rodríguez Bolaños (3-11-2018)'),
             (VA_EFE_15, 'Efe (en El Faro de Ceuta), Óscar Puente, investido alcalde (13-6-2015)'),
             (VA_DEBATE_23, 'El Debate, Carnero, alcalde con el apoyo de Vox (17-6-2023)'), (VA_PACTO_23, 'Vivir Ediciones, PP y Vox pactan un gobierno de coalición en Valladolid (2023)'),
             (VA_CARNERO_26, 'El Debate, Carnero se presentará a la reelección (22-7-2026)')],
    lugar='Valladolid', antetitulo='Valladolid, ante el 23-M',
    enlaces_internos=['puente-valladolid-segundo-escano-29n'],
)

# =====================================================================================================================
# VITORIA-GASTEIZ
# =====================================================================================================================
VI_ONDA_23 = 'https://www.ondavasca.com/maider-etxebarria-pse-proclamada-alcaldesa-de-vitoria-con-el-apoyo-de-pnv-y-pp/'
VI_ORAIN_15 = 'https://orain.eus/es/politica/elecciones/municipales-forales/2015/06/13/urtaran-alcalde-vitoria--el-candidato-jeltzale-gobernara-gasteiz/'
VI_CUERDA = 'https://es.wikipedia.org/wiki/Jos%C3%A9_%C3%81ngel_Cuerda'
VI_ORAIN_26 = 'https://orain.eus/en/politics/2026/10/13/maider-etxebarria-to-repeat-as-pseee-candidate-for-mayor-of-vitoriagasteiz/'
VI_HIST = 'https://www.gasteizhoy.com/elecciones-municipales-vitoria-historia-1979/'


def vitoria(x):
    C, G, n, p1 = x['C'], x['G'], x['n'], x['p1']
    s23, s26 = C['sec_gana_m23'], C['sec_gana_g26']
    B, PS, PP, PN = (C['m23_EH BILDU_pct'], C['m23_PSE-EE (PSOE)_pct'], C['m23_PP_pct'], C['m23_EAJ-PNV_pct'])
    titulo = f'EH Bildu ganó Vitoria por {n(C["m23_dif_votos"])} votos y gobierna el PSE'
    entradilla = (f'Cuatro listas quedaron en mayo de 2023 entre el {p1(PN)} % y el {p1(B)} %. Maider Etxebarria, segunda, es alcaldesa con los votos del '
                  f'PNV y el PP. Es la segunda vez en tres elecciones que la lista más votada no gobierna la capital vasca.')
    c = ''
    assert C['rank_dif_1_4'] == 1
    c += par('dato', f'En ninguna de las 30 ciudades más pobladas de España quedaron tan cerca las cuatro primeras listas en mayo de 2023 como en Vitoria-Gasteiz. EH Bildu fue la lista más votada con el {p1(B)} % '
                     f'({n(C["m23_EH BILDU_votos"])} votos); el PSE-EE, segundo, con el {p1(PS)} %; el PP, con el {p1(PP)} %, y el PNV, que tenía la alcaldía, '
                     f'con el {p1(PN)} %. Cuatro partidos en {p1(C["dif_1_4"])} puntos. EH Bildu sacó {C["m23_EH BILDU_esc"]} concejales y los otros tres, '
                     f'{C["m23_PP_esc"]} cada uno. Elkarrekin Podemos se quedó con dos.')
    c += par('contexto', f'Con {C["m23_esc"]} concejales, la mayoría absoluta es de {C["m23_may"]}, y la izquierda abertzale y Elkarrekin no llegaban: '
                         f'{C["m23_EH BILDU_esc"] + C["m23_PODEMOS, EZKER ANITZA / IU, BERDEAK EQUO, ALIANZA_esc"]}. El 17 de junio de 2023, '
                         f'{lk(VI_ONDA_23, "Maider Etxebarria (PSE-EE) fue elegida alcaldesa con los seis votos de su grupo, los seis del PNV y los seis del PP")}, '
                         f'frente a Rocío Vitero, la candidata de EH Bildu, que recibió los suyos y los de Elkarrekin.')
    c += G['esc']
    c += h2('Seis alcaldes y dos pactos contra la lista más votada')
    c += par('contexto', f'José Ángel Cuerda fue alcalde veinte años, de 1979 a 1999, casi todos con el PNV; {lk(VI_CUERDA, "entre 1986 y 1990 militó en Eusko Alkartasuna")}, '
                         f'y con EA ganó las municipales de 1987 ({p1(x["H"][2]["listas"][0]["pct"])} %). Después llegaron Alfonso Alonso (PP, 1999-2007), Patxi '
                         f'Lazcoz (PSE-EE, 2007-2011) y Javier Maroto (PP, 2011-2015), los tres al frente de la lista más votada.')
    c += par('contexto', f'En 2015 la lista de Maroto volvió a ganar, con el {p1(x["H"][9]["listas"][0]["pct"])} % y nueve concejales, pero Gorka Urtaran, del PNV y '
                         f'tercero, {lk(VI_ORAIN_15, "fue elegido alcalde con 14 votos: los suyos, los de EH Bildu, Sumando-Hemen Gaude e Irabazi")}. En 2019 Urtaran '
                         f'ganó y repitió. Y en 2023 la lista más votada volvió a quedarse en la oposición.')
    c += G['alcaldes']
    c += h2('Cinco partidos han ganado unas municipales')
    c += par('dato', f'En Vitoria han sido la lista más votada cinco partidos distintos: el PNV (1979, 1983, 1991, 1995 y 2019), '
                     f'Eusko Alkartasuna (1987), el PP (1999, 2003, 2011 y 2015), el PSE-EE (2007) y EH Bildu (2023). La lista ganadora nunca ha pasado del '
                     f'{p1(max(h["listas"][0]["pct"] for h in x["H"]))} %.')
    c += G['hist']
    c += h2('El voto, barrio a barrio')
    c += par('dato', f'En el mapa de 2023, EH Bildu fue la más votada en {s23["BILDU"]} de las {C["secciones"]} secciones y el PSE-EE, en {s23["PSOE"]}. El PP ganó '
                     f'en {s23["PP"]}, sobre todo en el Ensanche, Lovaina, San Martín y Mendizorrotza, y el PNV solo en {s23["PNV"]}; en {s23.get("EMPATE", 0)} hubo empate. En el conjunto de la '
                     f'ciudad, el PNV quedó a {p1(PP - PN)} puntos del PP: su voto está repartido por todos los barrios. EH Bildu arrasó en el Casco Viejo y en los barrios '
                     f'nuevos de Salburua y Zabalgana; el PSE-EE, en Zaramaga, Aranbizkarra, El Pilar y buena parte de Arriaga-Lakua. Toca una sección para ver los votos y el porcentaje de cada lista y su cambio desde 2019.')
    c += G['mapa_m23']
    c += h2('El 29N, el PSOE por delante')
    c += par('dato', f'En las generales del 29N, Vitoria fue socialista: el PSOE sacó el {p1(C["g26_PSOE_pct"])} %, EH Bildu el {p1(C["g26_BILDU_pct"])} %, el PP el '
                     f'{p1(C["g26_PP_pct"])} % y el PNV el {p1(C["g26_PNV_pct"])} %, {p1(PN - C["g26_PNV_pct"])} puntos menos que en las municipales de 2023. El PSOE fue el más votado en '
                     f'{s26["PSOE"]} de las {C["secciones_g26"]} secciones' + (f'; en {s26["EMPATE"]} hubo empate' if s26.get("EMPATE") else '') + '. Generales y municipales no se comparan uno a uno: el voto al alcalde va por su lado.')
    c += G['mapa_g26']
    c += par('dato', f'En las generales desde 1977, el PSOE fue el más votado en Vitoria {C["gen_n_psoe"]} veces de {C["gen_n"]}; el PP, {C["gen_n_pp"]}; Podemos, '
                     f'en 2015 y 2016, y la UCD, en 1979.')
    c += G['gen']
    c += h2('Una ciudad que vota poco al alcalde')
    c += par('dato', f'Las municipales de 2023 movilizaron al {p1(C["m23_part"])} % del censo de Vitoria, la cifra más baja de su serie desde 1991. Fueron '
                     f'{p1(C["dif_part_23"])} puntos menos que en las generales de julio, y la brecha se repite en las {C["part_n"]} municipales desde 1979.')
    c += G['part']
    c += par('dato', f'La participación también depende del barrio. En el quinto de secciones con menos renta por unidad de consumo votó el {p1(C["part_q1"])} %; '
                     f'en el de más renta, el {p1(C["part_q5"])} %. La sección más abstencionista fue una de Arriaga-Lakua, con el {p1(C["part_sec_min"])} %.')
    c += G['mapa_renta']
    c += G['renta']
    c += h2('Una ciudad que crece')
    c += par('dato', f'Vitoria-Gasteiz ha ganado {n(C["pob26"] - C["pob96"])} habitantes desde 1996, un {p1(C["crec96"])} %, y tiene {n(C["pob26"])} según el padrón '
                     f'oficial de 2026. Su renta media por unidad de consumo ({n(C["ciudad_renta_uc"])} euros) supera a la de España y el '
                     f'{p1(100 * C["ciudad_est_superior"])} % de sus mayores de 15 años tiene estudios superiores.')
    c += G['pad'] + G['perfil']
    c += h2('Lo que se juega el 23-M')
    c += par('dato', f'Vitoria seguirá eligiendo {C["n_esc27"]} concejales en mayo de 2027, con la mayoría absoluta en {C["may27"]}. '
                     f'{lk(VI_ORAIN_26, "Etxebarria repetirá como candidata del PSE-EE")}. Las encuestas publicadas están en {x["enc"]}, y los resultados de '
                     f'cada elección, en {x["ficha"]}.')
    preguntas = [
        ('¿Quién ganó las municipales de 2023 en Vitoria?',
         f'EH Bildu, con {n(C["m23_EH BILDU_votos"])} votos ({p1(B)} %) y {C["m23_EH BILDU_esc"]} concejales, {n(C["m23_dif_votos"])} votos más que el PSE-EE.'),
        ('¿Por qué es alcaldesa Maider Etxebarria?',
         'Porque los concejales del PNV y del PP la votaron junto a los del PSE-EE: 18 de 27, más que la mayoría absoluta de 14.'),
        ('¿Cuántos concejales elige Vitoria en 2027?', f'{C["n_esc27"]}, como en 2023. La mayoría absoluta es de {C["may27"]}.'),
    ]
    tuit = (f'Vitoria, mayo de 2023: cuatro partidos entre el {p1(PN)} % y el {p1(B)} %.\n\nGanó EH Bildu; la alcaldía es del PSE, con los votos de PNV y PP. Es la segunda vez '
            f'en tres elecciones que la lista más votada no gobierna.\n\nSección a sección:')
    return dict(corto='Vitoria-Gasteiz ante el 23-M', titulo=titulo, entradilla=entradilla, cuerpo=c, preguntas=preguntas, tuit=tuit)


TEXTOS['01059'] = dict(
    slug='vitoria-gasteiz-municipales-23m', encuestas='vitoria-gasteiz', pieza=vitoria,
    alias={'PODEMOS, EZKER ANITZA-IU, EQUO BERDEAK': 'ELKARREKIN', 'PODEMOS, EZKER ANITZA / IU, BERDEAK EQUO, ALIANZA': 'ELKARREKIN'},
    cortos={'ELKARREKIN': 'Elkarrekin'},
    nombres={'PSOE': 'PSE-EE', 'ELKARREKIN': 'Elkarrekin Podemos', 'Indepen/2': 'Independientes', 'UA': 'Unidad Alavesa', 'LXE': 'Libres por Euskadi',
             'PODEMOS, EZKER ANITZA / IU, BERDEAK EQUO, ALIANZA': 'Elkarrekin Podemos-IU', 'PODEMOS, EZKER ANITZA-IU, EQUO BERDEAK': 'Elkarrekin Podemos-IU'},
    concejales_2023={'EH BILDU': 7, 'PSE-EE (PSOE)': 6, 'PP': 6, 'EAJ-PNV': 6, 'PODEMOS, EZKER ANITZA / IU, BERDEAK EQUO, ALIANZA': 2},   # Onda Vasca (17-6-2023)
    alcaldes=[('José Ángel Cuerda', 'PNV (EA de 1986 a 1990)', 'PNV', '1979', '1999'),
              ('Alfonso Alonso', 'PP', 'PP', '1999', '2007'),
              ('Patxi Lazcoz', 'PSE-EE', 'PSOE', '2007', '2011'),
              ('Javier Maroto', 'PP', 'PP', '2011', '2015'),
              ('Gorka Urtaran', 'PNV', 'PNV', '2015', '2023'),
              ('Maider Etxebarria', 'PSE-EE', 'PSOE', '2023', 'en el cargo')],
    fuente_alcaldes=(f'Fuente: <a href="{WIKI_ALC}Vitoria">Wikipedia, alcaldes de Vitoria</a>, <a href="{VI_CUERDA}">Wikipedia, José Ángel Cuerda</a>, '
                     f'<a href="{VI_ORAIN_15}">Orain</a> y <a href="{VI_ONDA_23}">Onda Vasca</a>.'),
    fuentes=[(f'{WIKI_ALC}Vitoria', 'Wikipedia, anexo de alcaldes de Vitoria'), (VI_CUERDA, 'Wikipedia, José Ángel Cuerda'),
             (VI_ORAIN_15, 'Orain, Urtaran es proclamado alcalde de Vitoria (13-6-2015)'),
             (VI_ONDA_23, 'Onda Vasca, Maider Etxebarria, proclamada alcaldesa con el apoyo de PNV y PP (17-6-2023)'),
             (VI_ORAIN_26, 'Orain, Etxebarria repetirá como candidata del PSE-EE (13-10-2026)'), (VI_HIST, 'Gasteiz Hoy, qué ha votado Vitoria desde 1979')],
    lugar='Vitoria-Gasteiz', antetitulo='Vitoria, ante el 23-M',
    enlaces_internos=['real-madrid-alaves-chamartin-vitoria-29n'],
)

# =====================================================================================================================
# BADALONA
# =====================================================================================================================
BA_VILA_18 = 'https://www.vilaweb.cat/noticies/en-directe-badalona-pendent-de-la-mocio-de-censura-contra-dolors-sabater/'
BA_NACIO_19 = 'https://naciodigital.cat/politica/albiol-perd-lalcaldia-de-badalona-a-lultim-minut-pel-suport-de-guanyem-i-erc-al-psc.html'
BA_SALTO_20 = 'https://www.elsaltodiario.com/cataluna/xabier-albiol-vuelve-alcaldia-badalona-con-votos-psc'
BA_DIARIO_21 = 'https://www.eldiario.es/catalunya/oposicion-expulsa-albiol-alcaldia-badalona-e-inviste-alcalde-socialista_1_8469019.html'
BA_MONCLOA_26 = 'https://www.moncloa.com/2026/11/03/albiol-alcalde-badalona-diputado-3460462/'
BA_LANZA_26 = 'https://www.lanzadigital.com/provincia/manzanares/casi-una-treintena-de-alcaldes-consiguen-escano-en-el-congreso-como-los-de-toledo-manzanares-o-siguenza/'


def badalona(x):
    C, G, n, p1 = x['C'], x['G'], x['n'], x['p1']
    s23, s26 = C['sec_gana_m23'], C['sec_gana_g26']
    titulo = f'Albiol ganó en {s23["PP"]} de las {C["secciones"]} secciones de Badalona; el PP del 29N, en {s26["PP"]}'
    entradilla = (f'En las municipales de 2023, la lista de Xavier García Albiol sacó el {p1(C["m23_PP_pct"])} % y {C["m23_PP_esc"]} de {C["m23_esc"]} concejales. '
                  f'En las generales del 29N, con Albiol de cabeza de lista al Congreso por Barcelona, el PP se quedó en el {p1(C["g26_PP_pct"])} % en Badalona y '
                  f'ganó el PSC.')
    c = ''
    assert C['rank_g1_pct'] == 2
    c += par('dato', f'De las 30 ciudades más pobladas de España, solo Vigo dio en mayo de 2023 a una lista más porcentaje que Badalona. La lista del PP que encabezaba Xavier García Albiol sacó '
                     f'{n(C["m23_PP_votos"])} votos, el {p1(C["m23_PP_pct"])} %, y {C["m23_PP_esc"]} concejales de {C["m23_esc"]}. El PSC, segundo, se quedó en el '
                     f'{p1(C["m23_PSC-CP_pct"])} % y {C["m23_PSC-CP_esc"]} concejales; ERC y Badalona en Comú Podem sacaron dos cada uno, y Guanyem, uno.')
    c += par('dato', f'El mapa por secciones lo deja claro: la lista de Albiol fue la más votada en {s23["PP"]} de las {C["secciones"]} secciones censales de la ciudad. '
                     f'Solo se le escaparon cuatro: dos de Sant Roc, donde ganó el PSC; una de la Morera, donde ganó Valents, y una de Casagemes, donde ganó Guanyem.')
    c += G['esc']
    c += h2('Cinco cambios de alcalde en ocho años')
    c += par('contexto', f'Badalona tuvo alcaldes de izquierda de 1979 a 2011. Màrius Díaz, del PSUC, fue el primer alcalde de 1979; después llegaron Joan Blanch '
                         f'(PSC, 1983-1999), Maite Arqué (PSC, 1999-2008) y Jordi Serra (PSC, 2008-2011). Albiol ganó por primera vez en 2011.')
    c += par('contexto', f'Lo que vino después fue un carrusel. En 2015 la lista del PP volvió a ganar, pero gobernó Dolors Sabater, de Guanyem. En junio de 2018 una '
                         f'{lk(BA_VILA_18, "moción de censura")} hizo alcalde al socialista Àlex Pastor con los votos del PP. En 2019 Albiol ganó otra vez y '
                         f'{lk(BA_NACIO_19, "Pastor repitió con el apoyo de Guanyem, ERC, Junts y Badalona en Comú")}. Pastor dimitió en 2020 y '
                         f'{lk(BA_SALTO_20, "Albiol recuperó la alcaldía")}; en noviembre de 2021 '
                         f'{lk(BA_DIARIO_21, "otra moción de censura le apartó y llevó a la alcaldía a Rubén Guijarro, del PSC")}. En 2023 la mayoría absoluta '
                         f'cerró el carrusel.')
    c += G['alcaldes']
    c += h2('Del PSUC al PSC y del PSC al PP')
    c += par('dato', f'El PSUC fue la lista más votada en 1979, con el {p1(x["H"][0]["listas"][0]["pct"])} %. El PSC ganó las siete municipales siguientes, de 1983 a 2007, '
                     f'y el PP las cuatro últimas, de 2011 a 2023, siempre con Albiol de cabeza de lista. Su resultado de 2023 es el más alto de una lista en '
                     f'Badalona desde 1979.')
    c += G['hist']
    c += h2('La ciudad de Albiol, sección a sección')
    c += par('dato', 'Toca o pasa el ratón por una sección para ver los votos y el porcentaje de cada lista en 2023 y cuánto cambiaron desde 2019. El azul cubre casi '
                     'todo el mapa, del Gorg a Pomar y de Llefià al centro.')
    c += G['mapa_m23']
    c += h2('El 29N, el mapa al revés')
    c += par('dato', f'Seis meses antes del 23-M, Badalona votó otra cosa. Albiol encabezó la lista del PP al Congreso por Barcelona, pero en su ciudad el PSC fue el más '
                     f'votado con el {p1(C["g26_PSOE_pct"])} %, por delante del PP ({p1(C["g26_PP_pct"])} %), ERC ({p1(C["g26_ERC_pct"])} %) y Vox '
                     f'({p1(C["g26_VOX_pct"])} %). El PSC ganó en {s26["PSOE"]} de las {C["secciones_g26"]} secciones; el PP, en {s26["PP"]}. Es el mismo desdoblamiento '
                     f'que ya se vio en 2023, {lk(A + "albiol-badalona-pp-29n/", "cuando el PP sacó en las generales un tercio de los votos de Albiol")}.')
    c += G['mapa_g26']
    c += par('dato', f'En las generales, Badalona nunca ha dado la victoria al PP. El PSOE (el PSC) fue el más votado en {C["gen_n_psoe"]} de las {C["gen_n"]} '
                     f'generales desde 1977; En Comú Podem ganó las otras dos, en 2015 y 2016.')
    c += G['gen']
    c += par('contexto', f'Albiol salió elegido diputado el 29N: el PP sacó seis escaños en la provincia de Barcelona. El PP {lk(BA_MONCLOA_26, "le autorizó a compatibilizar el escaño con la alcaldía")}, pese a que sus '
                         f'estatutos lo impiden en los municipios de más de 20.000 habitantes, y {lk(BA_LANZA_26, "la mayoría de los alcaldes elegidos diputados anunció que seguirá en los dos cargos")}.')
    c += h2('Sant Roc, el barrio que menos vota')
    c += par('dato', f'En Badalona, la participación cae con la renta del barrio. En el quinto de secciones con menos renta por unidad de '
                     f'consumo votó en 2023 el {p1(C["part_q1"])} % del censo; en el de más renta, el {p1(C["part_q5"])} %. La sección más pobre de la ciudad y la '
                     f'que menos votó están en Sant Roc: allí fue a votar el {p1(C["part_sec_min"])} % del censo. En una del Gorg, el {p1(C["part_sec_max"])} %.')
    c += G['mapa_renta']
    c += G['renta']
    c += G['part']
    c += h2('Uno de cada cuatro vecinos nació fuera')
    c += par('dato', f'Badalona tenía {n(C["pob96"])} habitantes en 1996 y {n(C["pob26"])} en el padrón oficial de 2026, {n(C["crec22"])} más que en 2022. El '
                     f'{p1(100 * C["ciudad_nacidos_fuera"])} % de sus vecinos nació fuera de España, por encima de la media española, y su renta media por unidad de '
                     f'consumo ({n(C["ciudad_renta_uc"])} euros) está por debajo.')
    c += G['pad'] + G['perfil']
    c += h2('Lo que se juega el 23-M')
    c += par('dato', f'Badalona seguirá eligiendo {C["n_esc27"]} concejales en mayo de 2027, con la mayoría absoluta en {C["may27"]}. Los resultados de cada elección '
                     f'están en {x["ficha"]}.')
    preguntas = [
        ('¿Cuántos concejales sacó Albiol en 2023?', f'{C["m23_PP_esc"]} de {C["m23_esc"]}, con el {p1(C["m23_PP_pct"])} % de los votos: mayoría absoluta.'),
        ('¿Quién ganó el 29N en Badalona?', f'El PSC, con el {p1(C["g26_PSOE_pct"])} %. El PP sacó el {p1(C["g26_PP_pct"])} %.'),
        ('¿Sigue Albiol de alcalde tras ser elegido diputado?', 'El PP le autorizó a compatibilizar los dos cargos, y la ley lo permite.'),
    ]
    tuit = (f'Badalona, 2023: la lista de Albiol gana en {s23["PP"]} de las {C["secciones"]} secciones.\nBadalona, 29N: el PP gana en {s26["PP"]}.\n\n'
            f'La misma ciudad, dos mapas. Sección a sección:')
    return dict(corto='Badalona ante el 23-M', titulo=titulo, entradilla=entradilla, cuerpo=c, preguntas=preguntas, tuit=tuit)


TEXTOS['08015'] = dict(
    slug='badalona-municipales-23m', encuestas=None, pieza=badalona,
    alias={'BComúP-ECG': 'BECP', 'BCOMÚP - C': 'BECP', 'GBEC-MCAT': 'GBEC'},
    colores={'GBEC': '#d35f8d'},   # Guanyem, distinto del morado de Badalona en Comú Podem
    cortos={'BECP': 'BComú Podem', 'GBEC': 'Guanyem'},
    nombres={'PSOE': 'PSC', 'BECP': 'Badalona en Comú Podem', 'GBEC': 'Guanyem Badalona', 'JUNTS': 'Junts', 'PSUC': 'PSUC', 'VALENTS': 'Valents',
             'BADALONA EN': 'Guanyem Badalona en Comú', 'IPC': 'Iniciativa per Catalunya', 'IC': 'Iniciativa per Catalunya', 'IC-EV': 'Iniciativa per Catalunya'},
    concejales_2023={'PP': 18, 'PSC-CP': 4, 'ERC - AM': 2, 'BCOMÚP - C': 2, 'GBEC-MCAT': 1},
    alcaldes=[('Màrius Díaz', 'PSUC', 'IU', '1979', '1983'),
              ('Joan Blanch', 'PSC', 'PSOE', '1983', '1999'),
              ('Maite Arqué', 'PSC', 'PSOE', '1999', '2008'),
              ('Jordi Serra', 'PSC', 'PSOE', '2008', '2011'),
              ('Xavier García Albiol', 'PP', 'PP', '2011', '2015'),
              ('Dolors Sabater', 'Guanyem Badalona en Comú', 'IZQ', '2015', '2018'),
              ('Àlex Pastor', 'PSC', 'PSOE', '2018', '2020'),
              ('Xavier García Albiol', 'PP', 'PP', '2020', '2021'),
              ('Rubén Guijarro', 'PSC', 'PSOE', '2021', '2023'),
              ('Xavier García Albiol', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=(f'Fuente: <a href="{WIKI_ALC}Badalona">Wikipedia, alcaldes de Badalona</a>, <a href="{BA_VILA_18}">VilaWeb</a>, <a href="{BA_NACIO_19}">NacióDigital</a>, '
                     f'<a href="{BA_SALTO_20}">El Salto</a> y <a href="{BA_DIARIO_21}">elDiario.es</a>. En abril y mayo de 2020, tras la dimisión de Pastor, '
                     'Aïda Llauradó (Badalona en Comú Podem) fue alcaldesa accidental.'),
    fuentes=[(f'{WIKI_ALC}Badalona', 'Wikipedia, anexo de alcaldes de Badalona'), (BA_VILA_18, 'VilaWeb, la moción de censura contra Dolors Sabater (20-6-2018)'),
             (BA_NACIO_19, 'NacióDigital, Albiol pierde la alcaldía en el último minuto (15-6-2019)'), (BA_SALTO_20, 'El Salto, Albiol recupera la alcaldía (2020)'),
             (BA_DIARIO_21, 'elDiario.es, la oposición expulsa a Albiol e inviste al socialista Rubén Guijarro (2021)'),
             (BA_MONCLOA_26, 'Moncloa.com, el PP autoriza a Albiol el doble cargo (3-11-2026)'),
             (BA_LANZA_26, 'Lanza, casi una treintena de alcaldes consiguen escaño en el Congreso (30-11-2026)')],
    lugar='Badalona', antetitulo='Badalona, ante el 23-M',
    enlaces_internos=['albiol-badalona-pp-29n'],
)


# =====================================================================================================================
# PIEZA COMÚN (tandas 1-3): el texto sale de los datos; cada ciudad aporta su titular, la investidura y los alcaldes con fuentes
# =====================================================================================================================
GEN_NOMBRE = {'PP': 'el PP', 'PSOE': 'el PSOE', 'UCD': 'la UCD', 'SUMAR': 'Podemos y sus aliados', 'JUNTS': 'CiU', 'ERC': 'ERC', 'PNV': 'el PNV',
              'BILDU': 'EH Bildu', 'CC': 'Coalición Canaria', 'BNG': 'el BNG', 'UPN': 'UPN', 'CS': 'Ciudadanos', 'VOX': 'Vox'}
NOM26 = {'PP': 'el PP', 'PSOE': 'el PSOE', 'VOX': 'Vox', 'SUMAR': 'Frente Amplio', 'FA': 'Frente Amplio', 'PODEMOS': 'Podemos', 'ERC': 'ERC',
         'JUNTS': 'Junts', 'PNV': 'el PNV', 'BILDU': 'EH Bildu', 'BNG': 'el BNG', 'AA': 'Adelante Andalucía', 'CC': 'Coalición Canaria', 'CUP': 'la CUP', 'SALF': 'SALF'}


ARTICULO = {'PP': 'el', 'PSOE': 'el', 'PSC': 'el', 'PNV': 'el', 'BNG': 'el', 'CDS': 'el', 'PSIB-PSOE': 'el', 'PSE-EE': 'el', 'PSE': 'el', 'UCD': 'la',
            'CUP': 'la', 'PAR': 'el', 'CHA': 'la', 'PA': 'el', 'PSN': 'el'}


def art(nm, may=False):
    a = ARTICULO.get(nm)
    t = f'{a} {nm}' if a else nm
    return t[0].upper() + t[1:] if may else t


def contrae(t):
    return t.replace(' de el ', ' del ').replace(' a el ', ' al ').replace(' por delante del ', ' por delante del ')


def lista_pc(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else '; '.join(xs[:-1]) + ', y ' + xs[-1]


def lista_y(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' y ' + xs[-1]


def generica(x, TX):
    C, G, n, p1, nl, nombre = x['C'], x['G'], x['n'], x['p1'], x['nl'], x['nombre']
    corto = TX.get('corto_nombre', nombre)
    gen_nombre = dict(GEN_NOMBRE, **TX.get('gen_nombres', {}))
    nom26 = dict(NOM26, **TX.get('nom26', {}))
    H23 = x['H23']
    L = H23['listas']
    nom = lambda l: TX.get('nombres', {}).get(l['clave']) or nl(l['siglas'], l['nombre'])
    nomk = lambda k: TX.get('nombres', {}).get(k) or nl(k)
    con = [l for l in L if l['esc']]
    g1 = L[0]
    s23, s26 = C['sec_gana_m23'], C['sec_gana_g26']
    c = ''
    # 1. mayo de 2023
    t = (f'En las municipales del 28 de mayo de 2023, la lista más votada en {corto} fue {TX.get("lista_g1", nom(g1))}: {n(g1["votos"])} votos, '
         f'el {p1(g1["pct"])} % de los válidos, y {g1["esc"]} de los {H23["n_esc"]} concejales. ')
    resto = [f'{art(nom(l))} ({p1(l["pct"])} %, {l["esc"]})' for l in con[1:]]
    if resto:
        t += f'Entraron también en el pleno {lista_y(resto)}. '
    t += f'La mayoría absoluta estaba en {C["m23_may"]}.'
    c += par('dato', t)
    c += par('contexto', TX['investidura'])
    c += G['esc']
    # 2. alcaldes
    c += h2(TX['h2_alcaldes'])
    for p in TX['alcaldes_txt']:
        c += par('contexto', p)
    c += G['alcaldes']
    # 3. historia de las municipales
    gm = C['gana_mun']
    por = {}
    for y, k in gm.items():
        por.setdefault(k, []).append(y)
    orden = sorted(por, key=lambda k: min(por[k]))
    t = 'Desde 1979, la lista más votada en las municipales de ' + corto + ' ha sido ' + lista_y(
        f'{TX.get("hist_nombres", {}).get(k) or art(nomk(k))} ({lista_y(por[k])})' for k in orden) + '. '
    top = max(x['H'], key=lambda h: h['listas'][0]['pct'])
    hn = TX.get("hist_nombres", {}).get(top["listas"][0]["clave"])
    if hn and (' e ' in hn or ' y ' in hn):   # «el PCE e IU» vale para la lista de años, no para un año concreto
        hn = None
    hn = TX.get('record_nombre') or hn
    t += f'El resultado más alto es el de {hn or art(nom(top["listas"][0]))} en {top["anio"]}: el {p1(top["listas"][0]["pct"])} %.'
    if '1983' not in C['gana_mun']:
        t += ' Faltan las municipales de 1983, que no están en los ficheros de Interior que usa esta pieza.'
    c += h2(TX['h2_hist'])
    c += par('dato', contrae(t))
    c += G['hist']
    # 4. el mapa por secciones
    c += h2(f'{corto}, sección a sección')
    ks = [k for k in sorted(s23, key=lambda k: -s23[k]) if k != 'EMPATE']
    t = (f'En el mapa de 2023, {art(nomk(ks[0]))} fue la lista más votada en ' + (f'las {n(C["secciones"])} secciones censales' if s23[ks[0]] == C["secciones"] else f'{n(s23[ks[0]])} de las {n(C["secciones"])} secciones censales')
         + ((f'; {"; ".join(f"{art(nomk(k))}, en {n(s23[k])}" for k in ks[1:])}' if s23.get('EMPATE') else f'; {lista_pc(f"{art(nomk(k))}, en {n(s23[k])}" for k in ks[1:])}') if ks[1:] else '')
         + (f', y en {s23["EMPATE"]} hubo empate' if s23.get('EMPATE') else '') + '. ')
    frases = []
    for k in ks[:3]:
        if k == ks[0] and s23[k] >= 0.6 * C['secciones']:
            continue
        bs = [(TX.get('barrios_txt', {}).get(b, b), g, tot) for b, g, tot in C['barrios_m23'].get(k, []) if tot >= 5 and g >= 0.75 * tot][:2]
        if bs:
            frases.append(f'{art(nomk(k))} ganó en ' + lista_y((f'las {tot} secciones de {b}' if g == tot else f'{g} de las {tot} secciones de {b}') if i == 0 else (f'en las {tot} de {b}' if g == tot else f'en {g} de las {tot} de {b}')
                                                                for i, (b, g, tot) in enumerate(bs)))
    for f0 in frases:
        t += f0[0].upper() + f0[1:] + '. '
    t += 'Toca una sección para ver los votos y el porcentaje de cada lista y su cambio desde 2019, allí donde la sección no cambió de límites ni de tamaño.'
    c += par('dato', contrae(t))
    c += G['mapa_m23']
    # 5. el 29N
    c += h2('El 29N, otra elección')
    o26 = sorted([(C[f'g26_{f}_pct'], f) for f in ('PP', 'PSOE', 'VOX', 'FA', 'ERC', 'JUNTS', 'PNV', 'BILDU', 'BNG', 'CC', 'PODEMOS', 'AA', 'CUP')
                  if f'g26_{f}_pct' in C], reverse=True)
    t = (f'En las generales del 29N, {nom26[o26[0][1]]} fue el más votado en {corto}, con el {p1(o26[0][0])} %, por delante de '
         + lista_y(f'{nom26[f]} ({p1(v)} %)' for v, f in o26[1:4]) + '. ')
    k26 = [k for k in sorted(s26, key=lambda k: -s26[k]) if k != 'EMPATE']
    t += (f'{nom26[k26[0]][0].upper() + nom26[k26[0]][1:]} ganó en ' + (f'las {n(C["secciones_g26"])} secciones' if s26[k26[0]] == C["secciones_g26"] else f'{n(s26[k26[0]])} de las {n(C["secciones_g26"])} secciones')
          + ((f'; {"; ".join(f"{nom26[k]}, en {n(s26[k])}" for k in k26[1:])}' if s26.get('EMPATE') else f'; {lista_pc(f"{nom26[k]}, en {n(s26[k])}" for k in k26[1:])}') if k26[1:] else '')
          + (f', y en {s26["EMPATE"]} hubo empate' if s26.get('EMPATE') else '') + '. ')
    t += 'Generales y municipales no se comparan uno a uno: el voto al alcalde va por su lado.'
    c += par('dato', contrae(t))
    c += G['mapa_g26']
    gg = {}
    for e, k in C['gen_gana'].items():
        gg.setdefault(k, []).append(e)
    og = sorted(gg, key=lambda k: -len(gg[k]))
    t = (f'En las {C["gen_n"]} generales desde 1977, {gen_nombre.get(og[0], og[0])} fue el más votado en {corto} en {len(gg[og[0]])}; '
         + lista_pc(f'{gen_nombre.get(k, k)}, en {len(gg[k])} ({lista_y(gg[k])})' if len(gg[k]) <= 3 else f'{gen_nombre.get(k, k)}, en {len(gg[k])}' for k in og[1:]) + '.')
    c += par('dato', t)
    c += G['gen']
    # 6. participación
    c += h2('Quién vota y quién no')
    d = C['dif_part_23']
    t = (f'En {corto}, la participación de las municipales quedó por debajo de la de las generales más cercanas '
         + (f'en las {C["part_n"]} elecciones' if C["part_m_menos"] == C["part_n"] else f'en {C["part_m_menos"]} de las {C["part_n"]} elecciones')
         + f' desde 1979{" con un censo que cuadra" if C["part_n"] < C["n_mun"] else ""}. En 2023 votó el {p1(C["m23_part"])} % del censo, {p1(abs(d))} puntos {"menos" if d > 0 else "más"} que en las generales de julio.')
    c += par('dato', t)
    c += G['part']
    t = (f'Dentro de la ciudad, la participación sube con la renta del barrio. En el quinto de secciones con menos renta por unidad de consumo votó en las municipales '
         f'de 2023 el {p1(C["part_q1"])} % del censo; en el de más renta, el {p1(C["part_q5"])} %.') if C['part_q1'] < C['part_q5'] else \
        (f'En el quinto de secciones con menos renta por unidad de consumo votó en las municipales de 2023 el {p1(C["part_q1"])} % del censo; en el de más renta, '
         f'el {p1(C["part_q5"])} %.')
    bmin = C['part_sec_min_nom'].split(' · ')[0]
    bmin = TX.get('barrios_txt', {}).get(bmin, bmin)
    if not bmin.startswith('Sección'):
        t += f' La sección que menos votó, en {bmin}, se quedó en el {p1(C["part_sec_min"])} %.'
    t += ' Son datos de barrios, no de personas.'
    c += par('dato', t)
    c += G['mapa_renta'] + G['renta']
    # 7. población
    c += h2(TX.get('h2_pob', f'{corto} en cifras'))
    cr = C['crec96']
    t = (f'{corto} tenía {n(C["pob96"])} habitantes en 1996 y {n(C["pob26"])} en el padrón oficial de 2026, un {p1(abs(cr))} % {"más" if cr >= 0 else "menos"}. '
         + ('Es la ciudad más poblada de España. ' if C['puesto'] == 1 else f'Es la {C["puesto"]}.ª ciudad de España por población. '))
    ru, re_ = C['ciudad_renta_uc'], C['espana_renta_uc']
    t += (f'Su renta media por unidad de consumo, {n(ru)} euros, está {"por encima" if ru > re_ else "por debajo"} de la de España ({n(re_)}); '
          f'el {p1(C["ciudad_nacidos_fuera_pct"])} % de sus vecinos nació fuera de España (en el conjunto de España, el {p1(C["espana_nacidos_fuera_pct"])} %), '
          f'y el {p1(C["ciudad_est_superior_pct"])} % de los mayores de 15 años tiene estudios superiores (en España, el {p1(C["espana_est_superior_pct"])} %).')
    c += par('dato', t)
    c += G['pad'] + G['perfil']
    # 8. el 23-M
    c += h2('Lo que se juega el 23-M')
    dif = C['n_esc27'] - C['m23_esc']
    t = (f'Con {n(C["pob26"])} habitantes en el padrón oficial de 2026, {corto} elegirá {C["n_esc27"]} concejales en mayo de 2027'
         + (f', {dif} más que en 2023, y la mayoría absoluta pasa a {C["may27"]}' if dif > 0 else f', como en 2023, con la mayoría absoluta en {C["may27"]}')
         + '. Es la escala del artículo 179 de la Ley Electoral; el número exacto lo fijará el decreto de convocatoria. ')
    c += par('dato', t)
    if TX.get('candidatos'):
        c += par('contexto', TX['candidatos'])
    c += par('dato', (f'Las encuestas publicadas están en {x["enc"]}, y los resultados de cada elección, en {x["ficha"]}.' if x['enc']
                      else f'Los resultados de cada elección están en {x["ficha"]}.'))
    preguntas = [
        (f'¿Quién ganó las municipales de 2023 en {corto}?',
         f'{TX.get("lista_g1", nom(g1))[0].upper() + TX.get("lista_g1", nom(g1))[1:]}, con {n(g1["votos"])} votos ({p1(g1["pct"])} %) y {g1["esc"]} de los {H23["n_esc"]} concejales.'),
        (f'¿Quién gobierna {corto}?', TX['faq_alcalde']),
        (f'¿Cuántos concejales elegirá {corto} en 2027?',
         f'{C["n_esc27"]}' + (f', {dif} más que en 2023' if dif > 0 else ', como en 2023') + f'. La mayoría absoluta será de {C["may27"]}.'),
    ]
    return dict(corto=f'{corto} ante el 23-M', titulo=TX['titulo'](x), entradilla=TX['entradilla'](x), cuerpo=c, preguntas=preguntas, tuit=TX['tuit'](x))


def ciudad_generica(cod, **kw):
    kw.setdefault('h2_alcaldes', f'Los alcaldes de {kw.get("corto_nombre", kw["lugar"])} desde 1979')
    kw.setdefault('h2_hist', 'Quién ha ganado las municipales')
    kw.setdefault('antetitulo', f'{kw.get("corto_nombre", kw["lugar"])}, ante el 23-M')
    TEXTOS[cod] = dict(kw, pieza=lambda x: generica(x, TEXTOS[cod]))


def _fa(urls):
    """«Fuente: …» de la tabla de alcaldes: [(url, texto)]."""
    return 'Fuente: ' + lista_y(f'<a href="{u}">{t}</a>' for u, t in urls) + '.'


# ----------------------------------------------------------------------------------------------------------- MADRID
MAD_23 = 'https://www.ultimahora.es/noticias/elecciones-28m/2023/06/17/1958799/madrid-ose-luis-martinez-almeida-proclamado-alcalde-mayoria-absoluta.html'
ciudad_generica(
    '28079', slug='madrid-municipales-23m', encuestas='madrid', lugar='Madrid',
    alias={'MM-VQ': 'MM', 'AhoraMadrid': 'AM'},
    nombres={'MM': 'Más Madrid', 'AM': 'Ahora Madrid', 'PODEMOS-IU-AV': 'Podemos-IU', 'IU-LV': 'IU', 'IU-MpM': 'IU-Madrid en Pie'},
    lista_g1='la del PP de José Luis Martínez-Almeida',
    investidura=(f'El 17 de junio de 2023, {lk(MAD_23, "Martínez-Almeida fue elegido alcalde con los votos de los 29 concejales del PP")}, la mayoría '
                 'absoluta, sin necesidad de apoyos de otros grupos.'),
    h2_alcaldes='Ocho alcaldes desde 1979',
    alcaldes_txt=[
        f'Enrique Tierno Galván (PSOE) fue alcalde desde 1979 aunque la UCD había sido la lista más votada, y murió en el cargo en 1986. Le sucedió Juan Barranco, '
        f'hasta que una moción de censura dio la alcaldía en 1989 a Agustín Rodríguez Sahagún, del CDS. Desde 1991 el PP ha gobernado Madrid salvo entre 2015 y 2019: '
        f'José María Álvarez del Manzano, Alberto Ruiz-Gallardón y Ana Botella. En 2015, Manuela Carmena (Ahora Madrid) fue investida con los votos de Ahora Madrid y '
        f'del PSOE; en 2019, Martínez-Almeida, con los de PP, Ciudadanos y Vox ({lk(WIKI_ALC + "Madrid", "anexo de alcaldes de Madrid")}).'],
    alcaldes=[('Enrique Tierno Galván', 'PSOE', 'PSOE', '1979', '1986'), ('Juan Barranco', 'PSOE', 'PSOE', '1986', '1989'),
              ('Agustín Rodríguez Sahagún', 'CDS', 'CDS', '1989', '1991'), ('José María Álvarez del Manzano', 'PP', 'PP', '1991', '2003'),
              ('Alberto Ruiz-Gallardón', 'PP', 'PP', '2003', '2011'), ('Ana Botella', 'PP', 'PP', '2011', '2015'),
              ('Manuela Carmena', 'Ahora Madrid', 'IZQ', '2015', '2019'), ('José Luis Martínez-Almeida', 'PP', 'PP', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(WIKI_ALC + 'Madrid', 'Wikipedia, alcaldes de Madrid'), (MAD_23, 'Última Hora (17-6-2023)')]),
    fuentes=[(WIKI_ALC + 'Madrid', 'Wikipedia, anexo de alcaldes de Madrid'), (MAD_23, 'Última Hora, Almeida, proclamado alcalde con mayoría absoluta (17-6-2023)')],
    faq_alcalde='José Luis Martínez-Almeida (PP), alcalde desde 2019. En 2023 fue reelegido con los 29 concejales de su grupo, la mayoría absoluta.',
    titulo=lambda x: f'Almeida ganó en {x["n"](x["C"]["sec_gana_m23"]["PP"])} de las {x["n"](x["C"]["secciones"])} secciones de Madrid',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_PP_pct"])} % y 29 de los 57 concejales. Más Madrid y el PSOE ganaron sobre todo '
                          f'en Centro, Puente de Vallecas, Usera y Villaverde. En 2027 el pleno pasa a {x["C"]["n_esc27"]} concejales.'),
    tuit=lambda x: (f'Madrid, mayo de 2023: la lista de Almeida fue la más votada en {x["n"](x["C"]["sec_gana_m23"]["PP"])} de las '
                    f'{x["n"](x["C"]["secciones"])} secciones.\n\nEl mapa, sección a sección, y los alcaldes desde 1979:'),
)

# -------------------------------------------------------------------------------------------------------- BARCELONA
BCN_23 = 'https://naciodigital.cat/politica/els-vots-dels-comuns-i-el-pp-fan-alcalde-collboni.html'
ciudad_generica(
    '08019', slug='barcelona-municipales-23m', encuestas='barcelona', lugar='Barcelona',
    alias={'BARCELONA E': 'BEC', 'BARCELONA EN COMÚ - C': 'BEC', 'BCN Canvi-Cs': 'BCNCANVI', 'PSUC': 'PSUC'},
    nombres={'BEC': 'Barcelona en Comú', 'JUNTS': 'Junts', 'PSOE': 'PSC', 'BCNCANVI': 'Barcelona pel Canvi-Cs', 'PSUC': 'PSUC', 'VALENTS': 'Valents',
             'IC': 'IC', 'IPC': 'IPC'},
    cortos={'BEC': 'BComú', 'BCNCANVI': 'BCN Canvi-Cs'},
    hist_nombres={'JUNTS': 'CiU y Junts', 'PSOE': 'el PSC', 'BEC': 'Barcelona en Comú'},
    gen_nombres={'PSOE': 'el PSC', 'SUMAR': 'En Comú Podem'}, nom26={'PSOE': 'el PSC'},
    lista_g1='la de Xavier Trias (Trias per Barcelona, con Junts)',
    investidura=(f'Trias no fue alcalde. El 17 de junio de 2023, {lk(BCN_23, "Jaume Collboni (PSC) fue elegido con 23 votos")}: los 10 de su grupo, los 9 de '
                 'Barcelona en Comú y los 4 del PP. Trias sumó los suyos y los de ERC, 16.'),
    h2_alcaldes='Del PSC a Trias, Colau y Collboni',
    alcaldes_txt=[
        f'Los socialistas gobernaron Barcelona de 1979 a 2011 con Narcís Serra, Pasqual Maragall, Joan Clos y Jordi Hereu. Xavier Trias (CiU) les sucedió en 2011, '
        f'Ada Colau (Barcelona en Comú) en 2015 y Jaume Collboni (PSC) en 2023 ({lk(WIKI_ALC + "Barcelona", "anexo de alcaldes de Barcelona")}).'],
    alcaldes=[('Narcís Serra', 'PSC', 'PSOE', '1979', '1982'), ('Pasqual Maragall', 'PSC', 'PSOE', '1982', '1997'), ('Joan Clos', 'PSC', 'PSOE', '1997', '2006'),
              ('Jordi Hereu', 'PSC', 'PSOE', '2006', '2011'), ('Xavier Trias', 'CiU', 'JUNTS', '2011', '2015'),
              ('Ada Colau', 'Barcelona en Comú', 'IZQ', '2015', '2023'), ('Jaume Collboni', 'PSC', 'PSOE', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(WIKI_ALC + 'Barcelona', 'Wikipedia, alcaldes de Barcelona'), (BCN_23, 'NacióDigital (17-6-2023)')]),
    fuentes=[(WIKI_ALC + 'Barcelona', 'Wikipedia, anexo de alcaldes de Barcelona'), (BCN_23, 'NacióDigital, los votos de los comunes y el PP hacen alcalde a Collboni (17-6-2023)')],
    faq_alcalde='Jaume Collboni (PSC), alcalde desde junio de 2023 con los votos del PSC, Barcelona en Comú y el PP, aunque la lista de Xavier Trias fue la más votada.',
    titulo=lambda x: f'Trias ganó Barcelona por {x["n"](x["C"]["m23_dif_votos"])} votos y gobierna Collboni',
    entradilla=lambda x: (f'En mayo de 2023, tres listas quedaron entre el {x["p1"](x["C"]["m23_BARCELONA EN COMÚ - C_pct"])} % y el '
                          f'{x["p1"](x["C"]["m23_TRIASXBCN-CM_pct"])} %. Collboni, segundo, es alcalde con los votos de los comunes y el PP. '
                          f'En 2027 el pleno pasa de 41 a {x["C"]["n_esc27"]} concejales.'),
    tuit=lambda x: (f'Barcelona, mayo de 2023: Trias, Collboni y Colau, en {x["p1"](x["C"]["m23_TRIASXBCN-CM_pct"] - x["C"]["m23_BARCELONA EN COMÚ - C_pct"])} puntos.\n\n'
                    'Ganó Trias, gobierna Collboni. El mapa, sección a sección:'),
)

# ---------------------------------------------------------------------------------------------------------- VALÈNCIA
VAL_23 = 'https://www.vilaweb.cat/noticies/pp-recupera-batllia-valencia-maria-jose-catala/'
ciudad_generica(
    '46250', slug='valencia-municipales-23m', encuestas='valencia', lugar='València',
    alias={'COMPROMÍS': 'COMP', 'COMPROMÍS M': 'COMP', 'ACORD PER GUANYAR': 'COMP', 'C.M. COMPROMÍS': 'COMP', 'U.V.': 'UV', 'UV-CCV': 'UV', 'UV-LVE': 'UV'},
    nombres={'COMP': 'Compromís', 'UV': 'Unió Valenciana', 'PODEM-EUPV:UNIDAS': 'Unides Podem-EU', 'PODEM - EUPV': 'Podem-EUPV', 'VALC': 'València en Comú',
             'PCPV': 'PCPV', 'EUPV': 'EUPV'},
    lista_g1='la del PP de María José Catalá',
    investidura=(f'Nadie sumó la mayoría absoluta en la votación de alcalde. {lk(VAL_23, "Catalá fue proclamada alcaldesa con los 13 votos de su grupo")}, '
                 'como cabeza de la lista más votada, porque los 4 concejales de Vox votaron a su propio candidato, Juan Manuel Badenas.'),
    h2_alcaldes='De los socialistas a Barberá, Ribó y Catalá',
    alcaldes_txt=[
        f'Fernando Martínez Castellano (PSOE) fue alcalde en 1979, aunque la UCD había sido la lista más votada, y le siguieron Ricard Pérez Casado y '
        f'Clementina Ródenas, también socialistas. Rita Barberá (PP) gobernó de 1991 a 2015; en 1991 la lista más votada había sido la del PSOE. '
        f'Joan Ribó (Compromís) fue alcalde de 2015 a 2023 y María José Catalá (PP) lo es desde 2023 ({lk(WIKI_ALC + "Valencia", "anexo de alcaldes de Valencia")}).'],
    alcaldes=[('Fernando Martínez Castellano', 'PSOE', 'PSOE', '1979', '1979'), ('Ricard Pérez Casado', 'PSOE', 'PSOE', '1979', '1988'),
              ('Clementina Ródenas', 'PSOE', 'PSOE', '1988', '1991'), ('Rita Barberá', 'PP', 'PP', '1991', '2015'),
              ('Joan Ribó', 'Compromís', 'IZQ', '2015', '2023'), ('María José Catalá', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(WIKI_ALC + 'Valencia', 'Wikipedia, alcaldes de Valencia'), (VAL_23, 'VilaWeb (17-6-2023)')]),
    fuentes=[(WIKI_ALC + 'Valencia', 'Wikipedia, anexo de alcaldes de Valencia'), (VAL_23, 'VilaWeb, el PP recupera la alcaldía de València con María José Catalá (17-6-2023)')],
    faq_alcalde='María José Catalá (PP), alcaldesa desde junio de 2023. Fue proclamada como cabeza de la lista más votada, con los 13 votos de su grupo.',
    titulo=lambda x: f'Catalá gobierna València con 13 concejales de 33: el PP ganó en {x["C"]["sec_gana_m23"]["PP"]} de {x["C"]["secciones"]} secciones',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_PP_pct"])} %, 4 concejales menos que la mayoría absoluta. Compromís, '
                          f'que tenía la alcaldía, se quedó en el {x["p1"](x["C"]["m23_ACORD PER GUANYAR_pct"])} %. En 2027 el pleno sigue en {x["C"]["n_esc27"]}.'),
    tuit=lambda x: (f'València, mayo de 2023: el PP gana en {x["C"]["sec_gana_m23"]["PP"]} de las {x["C"]["secciones"]} secciones, pero se queda en 13 de 33 concejales.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ---------------------------------------------------------------------------------------------------------- ZARAGOZA
ZGZ_WIKI = 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Zaragoza'
ZGZ_23 = 'https://www.zaragoza.es/sede/servicio/agenda-institucional/attachment/5027'
ZGZ_VOX = 'https://www.ultimahora.es/noticias/comunidades/2023/06/07/1952291/chueca-rechaza-formar-gobierno-coalicion-vox-posible-pide-responsabilidad.html'
ciudad_generica(
    '50297', slug='zaragoza-municipales-23m', encuestas='zaragoza', lugar='Zaragoza',
    alias={'ZGZ': 'ZEC'},
    nombres={'ZEC': 'Zaragoza en Común', 'PAR': 'PAR', 'CHA': 'CHA', 'PODEMOS-AV': 'Podemos', 'PODEMOS-EQUO': 'Podemos-Equo', 'EXISTE': 'Aragón Existe',
             'CAA-IU': 'IU', 'PCE': 'PCE'},
    cortos={'ZEC': 'ZeC'},
    lista_g1='la del PP de Natalia Chueca',
    investidura=(f'Natalia Chueca {lk(ZGZ_VOX, "rechazó un gobierno de coalición con Vox")} y {lk(ZGZ_23, "fue proclamada alcaldesa el 17 de junio de 2023 con 15 votos")}, '
                 'los de su grupo, frente a los 10 de Lola Ranera (PSOE), los 4 de Julio Calvo (Vox) y los 2 de Elena Tomás (Zaragoza en Común).'),
    h2_alcaldes='Tres elecciones seguidas sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'Los socialistas Ramón Sainz de Varanda y Antonio González Triviño gobernaron de 1979 a 1995, y Luisa Fernanda Rudi y José Atarés (PP), de 1995 a 2003. '
        f'Juan Alberto Belloch (PSOE) fue alcalde de 2003 a 2015, también después de 2011, cuando la lista más votada fue la del PP. Lo mismo pasó en 2015 con '
        f'Pedro Santisteve (Zaragoza en Común) y en 2019 con Jorge Azcón (PP), cuando ganó el PSOE: tres elecciones seguidas en las que la lista más votada no '
        f'se quedó la alcaldía ({lk(ZGZ_WIKI, "alcaldes de Zaragoza")}).'],
    alcaldes=[('Ramón Sainz de Varanda', 'PSOE', 'PSOE', '1979', '1986'), ('Antonio González Triviño', 'PSOE', 'PSOE', '1986', '1995'),
              ('Luisa Fernanda Rudi', 'PP', 'PP', '1995', '2000'), ('José Atarés', 'PP', 'PP', '2000', '2003'),
              ('Juan Alberto Belloch', 'PSOE', 'PSOE', '2003', '2015'), ('Pedro Santisteve', 'Zaragoza en Común', 'IZQ', '2015', '2019'),
              ('Jorge Azcón', 'PP', 'PP', '2019', '2023'), ('Natalia Chueca', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(ZGZ_WIKI, 'Wikipedia (artículo «Ayuntamiento de Zaragoza»)'), (ZGZ_23, 'Ayuntamiento de Zaragoza, acuerdos del pleno del 17-6-2023')]),
    fuentes=[(ZGZ_WIKI, 'Wikipedia, Ayuntamiento de Zaragoza (alcaldes)'), (ZGZ_23, 'Ayuntamiento de Zaragoza, extracto de acuerdos del pleno del 17-6-2023'),
             (ZGZ_VOX, 'Última Hora (Europa Press), Chueca rechaza un gobierno de coalición con Vox (7-6-2023)')],
    faq_alcalde='Natalia Chueca (PP), alcaldesa desde junio de 2023, con los 15 concejales de su grupo, a 1 de la mayoría absoluta.',
    titulo=lambda x: 'En Zaragoza, la lista más votada se quedó sin alcaldía en 2011, 2015 y 2019',
    entradilla=lambda x: (f'En 2023 el PP recuperó la primera plaza con el {x["p1"](x["C"]["m23_PP_pct"])} % y 15 de 31 concejales, y Natalia Chueca gobierna en minoría. '
                          f'El PP fue el más votado en {x["C"]["sec_gana_m23"]["PP"]} de las {x["C"]["secciones"]} secciones. En 2027 el pleno pasa a {x["C"]["n_esc27"]}.'),
    tuit=lambda x: ('Zaragoza: en 2011, 2015 y 2019 la lista más votada no se quedó la alcaldía.\n\n'
                    f'En 2023, el PP ganó con 15 de 31 concejales y gobierna en minoría. El mapa, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- SEVILLA
SEV_23 = 'https://vivirediciones.es/destacado/jose-luis-sanz-es-investido-alcalde-obteniendo-la-mayoria-de-votos/'
ciudad_generica(
    '41091', slug='sevilla-municipales-23m', encuestas='sevilla', lugar='Sevilla',
    alias={'PSA': 'PA'},
    nombres={'PA': 'Partido Andalucista', 'CON ANDALUCÍA': 'Con Andalucía', 'ADELANTE ANDALUCÍA': 'Adelante Andalucía', 'ADELANTE': 'Adelante Sevilla',
             'PARTICIPA S': 'Participa Sevilla', 'GANEMOS': 'Ganemos', 'IU-CA': 'IU', 'IULV-CA': 'IU', 'IU-LV-CA': 'IU', 'PCE': 'PCE'},
    lista_g1='la del PP de José Luis Sanz',
    investidura=(f'Sin mayoría absoluta, {lk(SEV_23, "Sanz fue proclamado alcalde el 17 de junio de 2023 con los 14 votos de su grupo")}, como cabeza de la lista '
                 'más votada. Antonio Muñoz (PSOE), el alcalde saliente, recibió 12; Cristina Peláez (Vox), 3, y Susana Hornillo (Con Andalucía), 1.'),
    h2_alcaldes='Cinco veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'En Sevilla, la lista más votada se ha quedado cinco veces sin la alcaldía: en 1979 gobernó Luis Uruñuela (PSA) aunque ganó la UCD; '
        f'en 1991, Alejandro Rojas-Marcos (PA) aunque ganó el PSOE; en 1999 y 2007, Alfredo Sánchez Monteseirín (PSOE) aunque ganó el PP, y en 2015, Juan Espadas '
        f'(PSOE), también con el PP primero ({lk(WIKI_ALC + "Sevilla", "anexo de alcaldes de Sevilla")}).'],
    alcaldes=[('Luis Uruñuela', 'PSA', 'LOCAL', '1979', '1983'), ('Manuel del Valle', 'PSOE', 'PSOE', '1983', '1991'),
              ('Alejandro Rojas-Marcos', 'Partido Andalucista', 'LOCAL', '1991', '1995'), ('Soledad Becerril', 'PP', 'PP', '1995', '1999'),
              ('Alfredo Sánchez Monteseirín', 'PSOE', 'PSOE', '1999', '2011'), ('Juan Ignacio Zoido', 'PP', 'PP', '2011', '2015'),
              ('Juan Espadas', 'PSOE', 'PSOE', '2015', '2022'), ('Antonio Muñoz', 'PSOE', 'PSOE', '2022', '2023'), ('José Luis Sanz', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(WIKI_ALC + 'Sevilla', 'Wikipedia, alcaldes de Sevilla'), (SEV_23, 'Vivir Ediciones (17-6-2023)')]),
    fuentes=[(WIKI_ALC + 'Sevilla', 'Wikipedia, anexo de alcaldes de Sevilla'), (SEV_23, 'Vivir Ediciones, José Luis Sanz es investido alcalde (17-6-2023)')],
    faq_alcalde='José Luis Sanz (PP), alcalde desde junio de 2023, proclamado como cabeza de la lista más votada con los 14 votos de su grupo.',
    titulo=lambda x: (f'El PSOE ganó en más secciones de Sevilla que el PP, pero el PP sacó {x["n"](x["C"]["m23_dif_votos"])} votos más'),
    entradilla=lambda x: (f'En mayo de 2023, los socialistas fueron los más votados en {x["C"]["sec_gana_m23"]["PSOE"]} de las {x["C"]["secciones"]} secciones y '
                          f'el PP en {x["C"]["sec_gana_m23"]["PP"]}, pero el PP ganó la ciudad con el {x["p1"](x["C"]["m23_PP_pct"])} % y José Luis Sanz es alcalde.'),
    tuit=lambda x: (f'Sevilla, mayo de 2023: el PSOE gana en {x["C"]["sec_gana_m23"]["PSOE"]} secciones y el PP en {x["C"]["sec_gana_m23"]["PP"]}. '
                    f'Pero el PP saca {x["n"](x["C"]["m23_dif_votos"])} votos más.\n\nCómo puede ser, en el mapa:'),
)

# ------------------------------------------------------------------------------------------------------------ MÁLAGA
MAL_23 = 'https://vivirediciones.es/?p=346857'
ciudad_generica(
    '29067', slug='malaga-municipales-23m', encuestas='malaga', lugar='Málaga',
    nombres={'CON ANDALUCÍA': 'Con Andalucía', 'ADELANTE': 'Adelante Málaga', 'MalagaAhora': 'Málaga Ahora', 'PA': 'Partido Andalucista', 'PSA': 'PSA',
             'IU-CA': 'IU', 'IULV-CA': 'IU', 'IU-LV-CA': 'IU', 'IULV-CA-CLI': 'IU', 'PCE': 'PCE', 'PCE-PCA': 'PCE'},
    lista_g1='la del PP de Francisco de la Torre',
    investidura=(f'El 17 de junio de 2023 {lk(MAL_23, "De la Torre fue investido alcalde por séptima vez consecutiva")}, con su cuarta mayoría absoluta.'),
    h2_alcaldes='Tres alcaldes en 44 años',
    alcaldes_txt=[
        f'Málaga ha tenido tres alcaldes desde 1979: Pedro Aparicio (PSOE) hasta 1995, Celia Villalobos (PP) hasta 2000 y, desde entonces, Francisco de la Torre (PP) '
        f'({lk(WIKI_ALC + "Málaga", "anexo de alcaldes de Málaga")}).'],
    alcaldes=[('Pedro Aparicio', 'PSOE', 'PSOE', '1979', '1995'), ('Celia Villalobos', 'PP', 'PP', '1995', '2000'),
              ('Francisco de la Torre', 'PP', 'PP', '2000', 'en el cargo')],
    fuente_alcaldes=_fa([(WIKI_ALC + 'Málaga', 'Wikipedia, alcaldes de Málaga'), (MAL_23, 'Vivir Ediciones (17-6-2023)')]),
    fuentes=[(WIKI_ALC + 'Málaga', 'Wikipedia, anexo de alcaldes de Málaga'), (MAL_23, 'Vivir Ediciones (EFE), De la Torre, reelegido alcalde por séptima vez (17-6-2023)')],
    faq_alcalde='Francisco de la Torre (PP), alcalde desde 2000. En 2023 fue investido por séptima vez, con mayoría absoluta.',
    titulo=lambda x: f'De la Torre ganó en {x["C"]["sec_gana_m23"]["PP"]} de las {x["C"]["secciones"]} secciones de Málaga',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_PP_pct"])} % y 17 de los 31 concejales, y Francisco de la Torre, alcalde desde 2000, '
                          f'recuperó la mayoría absoluta. El PSOE solo fue el más votado en {x["C"]["sec_gana_m23"]["PSOE"]} secciones.'),
    tuit=lambda x: (f'Málaga, mayo de 2023: De la Torre gana en {x["C"]["sec_gana_m23"]["PP"]} de las {x["C"]["secciones"]} secciones y recupera la mayoría absoluta.\n\n'
                    'Alcalde desde 2000. El mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------ MURCIA
MUR_WIKI = 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Murcia'
MUR_BALLESTA = 'https://www.elespanol.com/espana/20260510/muere-alcalde-murcia-jose-ballesta-anos/1003744240201_0.html'
MUR_PEREZ = 'https://www.elespanol.com/espana/20260511/rebeca-perez-convertira-primera-alcaldesa-historia-ayuntamiento-murcia-muerte-jose-ballesta/1003744240343_0.html'
MUR_MOCION = 'https://www.que.es/2021/03/25/triunfa-mocion-censura-ayuntamiento-murcia-voto/'
ciudad_generica(
    '30030', slug='murcia-municipales-23m', encuestas='murcia', lugar='Murcia',
    nombres={'PODEMOS+IU-VERDES+AV': 'Podemos-IU', 'MR-VE': 'Más Región', 'Es Ahora Mu': 'Ahora Murcia', 'CAMBIEMOS M': 'Cambiemos Murcia',
             'PODEMOS-EQUO': 'Podemos-Equo', 'CM': 'Cambiemos Murcia', 'IURM': 'IU', 'IUV-RM': 'IU', 'IU-LV-RM': 'IU', '(IU+LV)RM': 'IU', 'PCE': 'PCE'},
    lista_g1='la del PP de José Ballesta',
    investidura=(f'José Ballesta (PP) recuperó así la alcaldía con mayoría absoluta. {lk(MUR_BALLESTA, "Murió el 10 de mayo de 2026")}, y '
                 f'{lk(MUR_PEREZ, "Rebeca Pérez, también del PP, le sucedió")}: es la primera alcaldesa de Murcia.'),
    h2_alcaldes='Del PSOE al PP, con una moción de censura en medio',
    alcaldes_txt=[
        f'Los socialistas José María Aroca, Antonio Bódalo y José Méndez gobernaron de 1979 a 1995, también tras las municipales de 1991, en las que el PP fue la lista más votada. Miguel Ángel Cámara (PP) fue alcalde 20 años, hasta 2015, y '
        f'José Ballesta le sucedió. En 2021 {lk(MUR_MOCION, "una moción de censura")} dio la alcaldía al socialista José Antonio Serrano hasta 2023 '
        f'({lk(MUR_WIKI, "alcaldes de Murcia")}).'],
    alcaldes=[('José María Aroca', 'PSOE', 'PSOE', '1979', '1983'), ('Antonio Bódalo', 'PSOE', 'PSOE', '1983', '1987'),
              ('José Méndez', 'PSOE', 'PSOE', '1987', '1995'), ('Miguel Ángel Cámara', 'PP', 'PP', '1995', '2015'),
              ('José Ballesta', 'PP', 'PP', '2015', '2021'), ('José Antonio Serrano', 'PSOE', 'PSOE', '2021', '2023'),
              ('José Ballesta', 'PP', 'PP', '2023', '2026'), ('Rebeca Pérez', 'PP', 'PP', '2026', 'en el cargo')],
    fuente_alcaldes=_fa([(MUR_WIKI, 'Wikipedia, Ayuntamiento de Murcia'), (MUR_MOCION, 'Qué! (25-3-2021)'), (MUR_PEREZ, 'El Español (11-5-2026)')]),
    fuentes=[(MUR_WIKI, 'Wikipedia, Ayuntamiento de Murcia (alcaldes)'), (MUR_MOCION, 'Qué!, triunfa la moción de censura en el Ayuntamiento de Murcia (25-3-2021)'),
             (MUR_BALLESTA, 'El Español, muere el alcalde de Murcia, José Ballesta (10-5-2026)'),
             (MUR_PEREZ, 'El Español, Rebeca Pérez será la primera alcaldesa de Murcia (11-5-2026)')],
    faq_alcalde='Rebeca Pérez (PP), alcaldesa desde mayo de 2026, tras la muerte de José Ballesta, que había ganado las municipales de 2023 con mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en {x["C"]["sec_gana_m23"]["PP"]} de las {x["C"]["secciones"]} secciones de Murcia',
    entradilla=lambda x: (f'José Ballesta sacó en mayo de 2023 el {x["p1"](x["C"]["m23_PP_pct"])} % y 15 de 29 concejales. Vox fue tercero con el '
                          f'{x["p1"](x["C"]["m23_VOX_pct"])} %. Desde mayo de 2026, tras la muerte de Ballesta, gobierna Rebeca Pérez.'),
    tuit=lambda x: (f'Murcia, mayo de 2023: el PP gana en {x["C"]["sec_gana_m23"]["PP"]} de las {x["C"]["secciones"]} secciones.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ------------------------------------------------------------------------------------------------------------- PALMA
PAL_WIKI = 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Palma'
PAL_23 = 'https://www.ultimahora.es/noticias/elecciones-28m/2023/06/17/1958735/alcaldes-mallorca-jaime-martinez-nuevo-alcalde-palma.html'
ciudad_generica(
    '07040', slug='palma-municipales-23m', encuestas='palma', lugar='Palma',
    alias={'MÉS-APIB': 'MÉS', 'PSM-IV-EN-APIB': 'MÉS', 'PSM-EN': 'PSM', 'PSM-NM': 'PSM', 'PSM-PSI': 'PSM', 'PSM-EN,ALT.': 'PSM'},
    nombres={'MÉS': 'Més per Palma', 'PSM': 'PSM', 'EUIB - UNIDAS PODEMOS': 'Unidas Podemos', 'PODEMOS-EUIB': 'Podemos-EUIB', 'SOMPALMA': 'Som Palma',
             'EL PI': 'El Pi', 'UM': 'Unió Mallorquina', 'PCIB': 'PCIB', 'EU-EV': 'EU-EV', 'GUANYEM PAL': 'Guanyem Palma'},
    cortos={'EUIB - UNIDAS PODEMOS': 'Podemos', 'MÉS': 'Més'},
    gen_nombres={'PSOE': 'el PSOE'},
    lista_g1='la del PP de Jaime Martínez',
    investidura=(f'Ningún candidato reunió la mayoría absoluta y {lk(PAL_23, "Jaime Martínez fue proclamado alcalde con los 11 votos de su grupo")}: Vox, con 6, '
                 'votó a su candidato, Fulgencio Coll. Martínez gobierna en minoría.'),
    h2_alcaldes='Tres veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'Ramón Aguiló (PSOE) fue alcalde de 1979 a 1991 aunque en 1979 la lista más votada había sido la de la UCD. Después gobernaron Joan Fageda y Catalina Cirer, '
        f'del PP. En 2007 y en 2015, con el PP primero, la alcaldía fue para la izquierda: Aina Calvo (PSOE) en 2007, y José Hila (PSOE) y Antoni Noguera (Més) '
        f'en 2015 ({lk(PAL_WIKI, "alcaldes de Palma")}).'],
    alcaldes=[('Ramón Aguiló', 'PSOE', 'PSOE', '1979', '1991'), ('Joan Fageda', 'PP', 'PP', '1991', '2003'), ('Catalina Cirer', 'PP', 'PP', '2003', '2007'),
              ('Aina Calvo', 'PSOE', 'PSOE', '2007', '2011'), ('Mateu Isern', 'PP', 'PP', '2011', '2015'), ('José Hila', 'PSOE', 'PSOE', '2015', '2017'),
              ('Antoni Noguera', 'Més', 'IZQ', '2017', '2019'), ('José Hila', 'PSOE', 'PSOE', '2019', '2023'), ('Jaime Martínez', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(PAL_WIKI, 'Wikipedia, Ayuntamiento de Palma'), (PAL_23, 'Última Hora (17-6-2023)')]),
    fuentes=[(PAL_WIKI, 'Wikipedia, Ayuntamiento de Palma (alcaldes)'), (PAL_23, 'Última Hora, Jaime Martínez, nuevo alcalde de Palma (17-6-2023)')],
    faq_alcalde='Jaime Martínez (PP), alcalde desde junio de 2023. Fue proclamado como cabeza de la lista más votada, con los 11 votos de su grupo, y gobierna en minoría.',
    titulo=lambda x: f'El PP gobierna Palma con 11 de 29 concejales y Vox fue tercero con el {x["p1"](x["C"]["m23_VOX_pct"])} %',
    entradilla=lambda x: (f'En mayo de 2023 el PP sacó el {x["p1"](x["C"]["m23_PP_pct"])} % y ganó en {x["C"]["sec_gana_m23"]["PP"]} de las {x["C"]["secciones"]} '
                          f'secciones; el PSOE, en {x["C"]["sec_gana_m23"]["PSOE"]}. Jaime Martínez es alcalde en minoría.'),
    tuit=lambda x: (f'Palma, mayo de 2023: PP {x["p1"](x["C"]["m23_PP_pct"])} %, PSOE {x["p1"](x["C"]["m23_PSIB-PSOE_pct"])} %, Vox {x["p1"](x["C"]["m23_VOX_pct"])} %.\n\n'
                    'El PP gobierna en minoría con 11 de 29. El mapa, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------- LAS PALMAS DE G. C.
LPA_WIKI = 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Las_Palmas_de_Gran_Canaria'
LPA_23 = 'https://diariodeavisos.elespanol.com/2023/06/los-ayuntamientos-canarios-se-constituyen-menos-uno-y-sin-sorpresa-en-las-grandes-ciudades/'
ciudad_generica(
    '35016', slug='las-palmas-de-gran-canaria-municipales-23m', encuestas='las-palmas-de-gran-canaria', lugar='Las Palmas de Gran Canaria',
    corto_nombre='Las Palmas de Gran Canaria',
    nombres={'NC-FAC': 'Nueva Canarias', 'NC-FA': 'Nueva Canarias', 'USP': 'Unidas Sí Podemos', 'UPC': 'UPC', 'UXGC': 'Unidos por Gran Canaria',
             'LPGC PUEDE': 'LPGC Puede', 'PODEMOS-IU-EQUO': 'Podemos-IU', 'ICAN': 'ICAN', 'ICU': 'ICU', 'CGCA': 'Compromiso por Gran Canaria'},
    cortos={'NC-FAC': 'NC', 'USP': 'Podemos', 'UXGC': 'UxGC'},
    lista_g1='la del PSOE de Carolina Darias',
    investidura=(f'Darias es alcaldesa {lk(LPA_23, "con los 12 concejales del PSOE, los 2 de Nueva Canarias y el de Unidas Sí Podemos")}: 15, la mayoría '
                 'absoluta justa.'),
    h2_alcaldes='Siete alcaldes en los primeros 16 años',
    alcaldes_txt=[
        f'Entre 1979 y 1995, la alcaldía de Las Palmas de Gran Canaria pasó por 7 alcaldes de 5 partidos: UPC, PSOE, UCD, CDS y PP. José Manuel Soria (PP) '
        f'gobernó de 1995 a 2003, y desde entonces se han alternado el PP y el PSOE ({lk(LPA_WIKI, "alcaldes de Las Palmas de Gran Canaria")}).'],
    alcaldes=[('Manuel Bermejo', 'UPC', 'LOCAL', '1979', '1980'), ('Francisco Zumaquero', 'PSOE', 'PSOE', '1980', '1980'),
              ('Juan Rodríguez Doreste', 'PSOE', 'PSOE', '1980', '1982'), ('Diego Villegas', 'UCD', 'UCD', '1982', '1983'),
              ('Juan Rodríguez Doreste', 'PSOE', 'PSOE', '1983', '1987'), ('José Vicente León', 'CDS', 'CDS', '1987', '1990'),
              ('Emilio Mayoral', 'PSOE', 'PSOE', '1990', '1991'), ('José Vicente León', 'CDS', 'CDS', '1991', '1992'),
              ('José Sintes', 'PP', 'PP', '1992', '1993'), ('Emilio Mayoral', 'PSOE', 'PSOE', '1993', '1995'),
              ('José Manuel Soria', 'PP', 'PP', '1995', '2003'), ('Josefa Luzardo', 'PP', 'PP', '2003', '2007'),
              ('Jerónimo Saavedra', 'PSOE', 'PSOE', '2007', '2011'), ('Juan José Cardona', 'PP', 'PP', '2011', '2015'),
              ('Augusto Hidalgo', 'PSOE', 'PSOE', '2015', '2023'), ('Carolina Darias', 'PSOE', 'PSOE', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(LPA_WIKI, 'Wikipedia, Ayuntamiento de Las Palmas de Gran Canaria'), (LPA_23, 'Diario de Avisos (junio de 2023)')]),
    fuentes=[(LPA_WIKI, 'Wikipedia, Ayuntamiento de Las Palmas de Gran Canaria (alcaldes)'),
             (LPA_23, 'Diario de Avisos, los ayuntamientos canarios se constituyen sin sorpresa en las grandes ciudades (junio de 2023)')],
    faq_alcalde='Carolina Darias (PSOE), alcaldesa desde junio de 2023, con los votos del PSOE, Nueva Canarias y Unidas Sí Podemos.',
    titulo=lambda x: f'El PSOE ganó en {x["C"]["sec_gana_m23"]["PSOE"]} de las {x["C"]["secciones"]} secciones de Las Palmas de Gran Canaria',
    entradilla=lambda x: (f'Carolina Darias sacó en mayo de 2023 el {x["p1"](x["C"]["m23_PSOE_pct"])} % y 12 de 29 concejales, y es alcaldesa con los votos de '
                          f'Nueva Canarias y Podemos. En el 29N, el PP fue el más votado por {x["n"](x["C"]["g26_PP_votos"] - x["C"]["g26_PSOE_votos"])} votos, pero el PSOE '
                          f'ganó en {x["C"]["sec_gana_g26"]["PSOE"]} de las {x["n"](x["C"]["secciones_g26"])} secciones.'),
    tuit=lambda x: (f'Las Palmas de Gran Canaria, mayo de 2023: el PSOE gana en {x["C"]["sec_gana_m23"]["PSOE"]} de las {x["C"]["secciones"]} secciones.\n\n'
                    'Y solo vota la mitad del censo. El mapa, sección a sección:'),
)


# ================================================================================================================ TANDA 2
def _n(x, v):
    return x['n'](v)


def _sec(x, k, el='m23'):
    return x['C'][f'sec_gana_{el}'][k]


# ---------------------------------------------------------------------------------------------------------- ALICANTE
ALC_23 = 'https://alicanteplaza.es/barcala-rechaza-pacto-vox-alcalde'
ciudad_generica(
    '03014', slug='alicante-municipales-23m', encuestas='alicante', lugar='Alicante',
    alias={'ACORD PER GUANYAR': 'COMP', 'COMPROMÍS': 'COMP', 'COMPROMIS M': 'COMP', 'C.M.COMPRO': 'COMP', 'GA:AC': 'GUANYAR'},
    nombres={'COMP': 'Compromís', 'GUANYAR': 'Guanyar Alacant', 'EUPV - PODEM: UNIDAS': 'EU-Podem', 'PODEM-EUPV': 'Podem-EUPV'},
    cortos={'EUPV - PODEM: UNIDAS': 'EU-Podem'},
    lista_g1='la del PP de Luis Barcala',
    investidura=(f'Luis Barcala, alcalde desde 2018, {lk(ALC_23, "siguió en el cargo como cabeza de la lista más votada")}: el PP sumó 14 de los 29 '
                 'concejales, a uno de la mayoría absoluta, y los 4 de Vox votaron a su propia candidatura.'),
    h2_alcaldes='Del PSOE al PP, con un paréntesis en 2015',
    alcaldes_txt=[
        f'José Luis Lassaletta (PSOE) fue alcalde de 1979 a 1991 y Ángel Luna (PSOE), de 1991 a 1995. Luis Díaz Alperi (PP) gobernó de 1995 a 2008, y '
        f'le sucedieron Sonia Castedo y, de forma interina, Andrés Llorens y Miguel Valor, también del PP. En 2015, con el PP como lista más votada, la '
        f'alcaldía fue para Gabriel Echávarri (PSOE). En 2018 pasó a Luis Barcala (PP), que la conserva '
        f'({lk(WIKI_ALC + "Alicante", "anexo de alcaldes de Alicante")}).'],
    alcaldes=[('José Luis Lassaletta', 'PSOE', 'PSOE', '1979', '1991'), ('Ángel Luna', 'PSOE', 'PSOE', '1991', '1995'),
              ('Luis Díaz Alperi', 'PP', 'PP', '1995', '2008'), ('Sonia Castedo', 'PP', 'PP', '2008', '2014'),
              ('Andrés Llorens (interino)', 'PP', 'PP', '2014', '2015'), ('Miguel Valor', 'PP', 'PP', '2015', '2015'),
              ('Gabriel Echávarri', 'PSOE', 'PSOE', '2015', '2018'), ('Eva Montesinos (interina)', 'PSOE', 'PSOE', '2018', '2018'),
              ('Luis Barcala', 'PP', 'PP', '2018', 'en el cargo')],
    fuente_alcaldes=_fa([(WIKI_ALC + 'Alicante', 'Wikipedia, alcaldes de Alicante'), (ALC_23, 'Alicante Plaza (6-6-2023)')]),
    fuentes=[(WIKI_ALC + 'Alicante', 'Wikipedia, anexo de alcaldes de Alicante'), (ALC_23, 'Alicante Plaza, Barcala rechaza la oferta de pacto de Vox y será alcalde como candidato de la lista más votada (6-6-2023)')],
    faq_alcalde='Luis Barcala (PP), alcalde desde 2018. En 2023 siguió como cabeza de la lista más votada, con los 14 concejales de su grupo.',
    titulo=lambda x: f'Barcala ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Alicante y gobierna en minoría',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_PP_pct"])} % y 14 de 29 concejales, a uno de la mayoría absoluta. '
                          f'El PSOE solo fue el más votado en {_sec(x, "PSOE")} secciones. En 2027 el pleno sigue en {x["C"]["n_esc27"]}.'),
    tuit=lambda x: (f'Alicante, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y se queda a un concejal de la mayoría absoluta.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ------------------------------------------------------------------------------------------------------------ BILBAO
BIO_23 = 'https://www.deia.eus/bilbao/2023/06/17/bilbao-constituye-nueva-corporacion-municipal-6940050.html'
BIO_26 = 'https://orain.eus/es/politica/2026/06/06/aburto-anuncia-no-se-presentara-la-reeleccion-en-2027/'
BIO_WIKI = WIKI_ALC + 'Bilbao'
ciudad_generica(
    '48020', slug='bilbao-municipales-23m', encuestas='bilbao', lugar='Bilbao',
    nombres={'PSOE': 'PSE-EE', 'BILDU': 'EH Bildu', 'ELKARREKIN PODEMOS - EZKER ANITZA / IU - BERDEAK E': 'Elkarrekin Podemos'},
    cortos={'ELKARREKIN PODEMOS - EZKER ANITZA / IU - BERDEAK E': 'Elkarrekin'},
    nom26={'PSOE': 'el PSE-EE'},
    lista_g1='la del PNV de Juan Mari Aburto',
    investidura=(f'El 17 de junio de 2023, Aburto {lk(BIO_23, "fue reelegido alcalde con la suma de los 12 concejales del PNV y los 5 del PSE-EE")}, la '
                 'mayoría absoluta de un pleno de 29. EH Bildu, segunda fuerza, votó en blanco.'),
    h2_alcaldes='Ocho alcaldes, todos del PNV',
    alcaldes_txt=[
        f'Todos los alcaldes de Bilbao desde 1979 han sido del PNV: Jon Castañares, José Luis Robles, José María Gorordo, Jesús María Duñabeitia, '
        f'Josu Ortuondo, Iñaki Azkuna, Ibon Areso y Juan Mari Aburto, alcalde desde 2015 ({lk(BIO_WIKI, "anexo de alcaldes de Bilbao")}). '
        f'{lk(BIO_26, "Aburto anunció en junio de 2026 que no se presentará a la reelección")}.'],
    alcaldes=[('Jon Castañares', 'PNV', 'PNV', '1979', '1983'), ('José Luis Robles', 'PNV', 'PNV', '1983', '1987'),
              ('José María Gorordo', 'PNV', 'PNV', '1987', '1990'), ('Jesús María Duñabeitia', 'PNV', 'PNV', '1990', '1991'),
              ('Josu Ortuondo', 'PNV', 'PNV', '1991', '1999'), ('Iñaki Azkuna', 'PNV', 'PNV', '1999', '2014'),
              ('Ibon Areso', 'PNV', 'PNV', '2014', '2015'), ('Juan Mari Aburto', 'PNV', 'PNV', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(BIO_WIKI, 'Wikipedia, alcaldes de Bilbao'), (BIO_23, 'Deia (17-6-2023)')]),
    fuentes=[(BIO_WIKI, 'Wikipedia, anexo de alcaldes de Bilbao'), (BIO_23, 'Deia, Bilbao constituye su nueva corporación municipal (17-6-2023)'),
             (BIO_26, 'Orain, Aburto anuncia que no se presentará a la reelección en 2027 (6-6-2026)')],
    faq_alcalde='Juan Mari Aburto (PNV), alcalde desde 2015. En 2023 fue reelegido con los votos del PNV y el PSE-EE. Ha anunciado que no se presenta en 2027.',
    titulo=lambda x: f'El PNV ganó en {_sec(x, "PNV")} de las {x["C"]["secciones"]} secciones de Bilbao; en el 29N, en {_sec(x, "PNV", "g26")}',
    entradilla=lambda x: (f'Juan Mari Aburto sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 12 de 29 concejales. En las generales del 29N, '
                          f'el PSE-EE fue el más votado en {_sec(x, "PSOE", "g26")} secciones. El PNV ha ganado las 12 municipales desde 1979.'),
    tuit=lambda x: (f'Bilbao: el PNV gana en {_sec(x, "PNV")} de las {x["C"]["secciones"]} secciones en las municipales de 2023. En las generales del 29N, '
                    f'en {_sec(x, "PNV", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- CÓRDOBA
COR_23 = 'https://www.eldebate.com/espana/la-voz-de-cordoba/actualidad/20230617/alcalde-plantea-cinco-grandes-pactos-oposicion-investido-mayoria-absoluta_122403.html'
COR_WIKI = WIKI_ALC + 'Córdoba'
ciudad_generica(
    '14021', slug='cordoba-municipales-23m', encuestas='cordoba', lugar='Córdoba',
    record_nombre='el PCE de Julio Anguita',   # 1983: lista PCE-PCA
    barrios_txt={b: f'el distrito {b}' for b in ('Centro', 'Levante', 'Poniente Sur', 'Noroeste', 'Sur', 'Norte Sierra', 'Sureste')},
    cortos={'ADELANTE ANDALUCÍA': 'Adelante And.'},
    alias={'PCE': 'IU', 'PCE-PCA': 'IU', 'IU-CA': 'IU', 'IULV-CA': 'IU'},
    nombres={'IU': 'IU', 'CON ANDALUCÍA': 'Con Andalucía'},
    hist_nombres={'IU': 'el PCE e IU'},
    lista_g1='la del PP de José María Bellido',
    investidura=(f'El 17 de junio de 2023, Bellido {lk(COR_23, "fue investido por mayoría absoluta")}: su grupo tiene 15 de los 29 concejales. '
                 'Es el primer alcalde del PP que gobierna dos mandatos seguidos en Córdoba.'),
    h2_alcaldes='Anguita, Rosa Aguilar y tres veces sin la lista más votada',
    alcaldes_txt=[
        f'Julio Anguita (PCE) fue alcalde de 1979 a 1986 y le siguió Herminio Trigo (IU), hasta 1995. Rafael Merino (PP) gobernó de 1995 a 1999. '
        f'En 1999 y en 2007, con el PP como lista más votada, la alcaldía fue para Rosa Aguilar (IU), que la dejó en 2009 a Andrés Ocaña. '
        f'José Antonio Nieto (PP) fue alcalde de 2011 a 2015; Isabel Ambrosio (PSOE), de 2015 a 2019, aunque el PP había vuelto a ser el más votado, '
        f'y José María Bellido (PP) lo es desde 2019 ({lk(COR_WIKI, "anexo de alcaldes de Córdoba")}).'],
    alcaldes=[('Julio Anguita', 'PCE', 'IU', '1979', '1986'), ('Herminio Trigo', 'IU', 'IU', '1986', '1995'), ('Manuel Pérez', 'IU', 'IU', '1995', '1995'),
              ('Rafael Merino', 'PP', 'PP', '1995', '1999'), ('Rosa Aguilar', 'IU', 'IU', '1999', '2009'), ('Andrés Ocaña', 'IU', 'IU', '2009', '2011'),
              ('José Antonio Nieto', 'PP', 'PP', '2011', '2015'), ('Isabel Ambrosio', 'PSOE', 'PSOE', '2015', '2019'),
              ('José María Bellido', 'PP', 'PP', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(COR_WIKI, 'Wikipedia, alcaldes de Córdoba'), (COR_23, 'El Debate (17-6-2023)')]),
    fuentes=[(COR_WIKI, 'Wikipedia, anexo de alcaldes de Córdoba'), (COR_23, 'El Debate, Bellido, investido por mayoría absoluta (17-6-2023)')],
    faq_alcalde='José María Bellido (PP), alcalde desde 2019. En 2023 fue investido por mayoría absoluta, con los 15 concejales de su grupo.',
    titulo=lambda x: f'Bellido ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Córdoba',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_PP_pct"])} % y 15 de 29 concejales, y José María Bellido es el primer '
                          f'alcalde del PP que repite. En 1999, 2007 y 2015, la lista más votada se quedó sin la alcaldía.'),
    tuit=lambda x: (f'Córdoba, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y logra la mayoría absoluta.\n\n'
                    'De Anguita a Bellido: el mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ------------------------------------------------------------------------------------------------------ L'HOSPITALET
HOS_WIKI = "https://ca.wikipedia.org/wiki/Llista_d'alcaldes_de_l'Hospitalet_de_Llobregat"
HOS_24 = 'https://es.ara.cat/politica/nuria-marin-dejara-alcaldia-hospitalet-llobregat_1_5037530.html'
HOS_QUI = 'https://www.elindependiente.com/espana/cataluna/2024/06/15/david-quiros-investido-nuevo-alcalde-de-lhospitalet-de-llobregat/'
ciudad_generica(
    '08101', slug='hospitalet-municipales-23m', encuestas='hospitalet', lugar="L'Hospitalet de Llobregat", corto_nombre="L'Hospitalet",
    alias={'LHECP - C': 'COMUNS'},
    nombres={'PSOE': 'PSC', 'COMUNS': 'En Comú Podem', 'JUNTS': 'Junts'},
    cortos={'COMUNS': 'En Comú Podem'},
    hist_nombres={'PSOE': 'el PSC'}, gen_nombres={'PSOE': 'el PSC', 'SUMAR': 'En Comú Podem'}, nom26={'PSOE': 'el PSC'},
    lista_g1='la del PSC de Núria Marín',
    investidura=(f'Núria Marín siguió de alcaldesa con 13 de los 27 concejales, a uno de la mayoría absoluta. {lk(HOS_24, "En junio de 2024 dejó la alcaldía")}, '
                 f'después de casi 16 años, y {lk(HOS_QUI, "David Quirós (PSC) fue investido con 11 votos")}, mayoría simple, porque cada grupo votó a su candidato.'),
    h2_alcaldes='Cuatro alcaldes, todos del PSC',
    alcaldes_txt=[
        f"Los socialistas gobiernan L'Hospitalet desde 1979 con cuatro alcaldes: Juan Ignacio Pujana (1979-1994), Celestino Corbacho (1994-2008), "
        f"Núria Marín (2008-2024) y David Quirós, desde 2024 ({lk(HOS_WIKI, 'lista de alcaldes de Viquipèdia')})."],
    alcaldes=[('Juan Ignacio Pujana', 'PSC', 'PSOE', '1979', '1994'), ('Celestino Corbacho', 'PSC', 'PSOE', '1994', '2008'),
              ('Núria Marín', 'PSC', 'PSOE', '2008', '2024'), ('David Quirós', 'PSC', 'PSOE', '2024', 'en el cargo')],
    fuente_alcaldes=_fa([(HOS_WIKI, "Viquipèdia, alcaldes de l'Hospitalet"), (HOS_24, 'Ara (22-5-2024)'), (HOS_QUI, 'El Independiente (15-6-2024)')]),
    fuentes=[(HOS_WIKI, "Viquipèdia, llista d'alcaldes de l'Hospitalet de Llobregat"), (HOS_24, "Ara, Núria Marín dejará la alcaldía de L'Hospitalet (22-5-2024)"),
             (HOS_QUI, "El Independiente, David Quirós, investido nuevo alcalde de L'Hospitalet (15-6-2024)")],
    faq_alcalde="David Quirós (PSC), alcalde desde junio de 2024. Sucedió a Núria Marín, que había ganado las municipales de 2023.",
    titulo=lambda x: f"El PSC ganó en {_sec(x, 'PSOE')} de las {x['C']['secciones']} secciones de L'Hospitalet y en las {x['C']['secciones_g26']} del 29N",
    entradilla=lambda x: (f'Núria Marín sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 13 de 27 concejales; desde 2024 gobierna David Quirós. '
                          'Ninguna otra lista ha ganado unas municipales en la ciudad desde 1979.'),
    tuit=lambda x: (f"L'Hospitalet: el PSC gana en {_sec(x, 'PSOE')} de las {x['C']['secciones']} secciones en las municipales de 2023 y en todas en el 29N.\n\n"
                    'Ha ganado las 12 municipales desde 1979. El mapa:'),
)

# -------------------------------------------------------------------------------------------------------------- VIGO
VGO_23 = 'https://www.vigoe.es/?p=476436'
VGO_WIKI = WIKI_ALC + 'Vigo'
VGO_PORRO = 'https://es.wikipedia.org/wiki/Corina_Porro'
ciudad_generica(
    '36057', slug='vigo-municipales-23m', encuestas='vigo', lugar='Vigo',
    nombres={'PODEMOS-MAREA DE VIGO': 'Podemos-Marea'},
    lista_g1='la del PSOE de Abel Caballero',
    investidura=(f'{lk(VGO_23, "Abel Caballero fue proclamado alcalde por quinta vez consecutiva")} el 17 de junio de 2023, con los votos de los 19 '
                 'concejales socialistas. El PP tiene 5, y el BNG, 3.'),
    h2_alcaldes='Seis veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'Manuel Soto (PSOE) fue alcalde de 1979 a 1991, aunque en 1979 la lista más votada había sido la de la UCD, y Carlos Príncipe (PSOE), de 1991 a 1995. '
        f'De 1991 a 2011 el PP fue la lista más votada en las seis municipales, pero solo gobernó con Manuel Pérez, de 1995 a 1999, y con Corina Porro, que '
        f'{lk(VGO_PORRO, "llegó en diciembre de 2003")} después de que Ventura Pérez Mariño (PSOE) perdiera una cuestión de confianza por falta de apoyo del BNG. '
        f'En 1999 fue alcalde Lois Pérez Castrillo (BNG), y desde 2007 lo es Abel Caballero (PSOE) ({lk(VGO_WIKI, "anexo de alcaldes de Vigo")}).'],
    alcaldes=[('Manuel Soto', 'PSOE', 'PSOE', '1979', '1991'), ('Carlos Príncipe', 'PSOE', 'PSOE', '1991', '1995'), ('Manuel Pérez', 'PP', 'PP', '1995', '1999'),
              ('Lois Pérez Castrillo', 'BNG', 'BNG', '1999', '2003'), ('Ventura Pérez Mariño', 'PSOE', 'PSOE', '2003', '2003'),
              ('Corina Porro', 'PP', 'PP', '2003', '2007'), ('Abel Caballero', 'PSOE', 'PSOE', '2007', 'en el cargo')],
    fuente_alcaldes=_fa([(VGO_WIKI, 'Wikipedia, alcaldes de Vigo'), (VGO_23, 'Vigoé (17-6-2023)')]),
    fuentes=[(VGO_WIKI, 'Wikipedia, anexo de alcaldes de Vigo'), (VGO_PORRO, 'Wikipedia, Corina Porro'),
             (VGO_23, 'Vigoé, Caballero, proclamado alcalde por quinta vez consecutiva (17-6-2023)')],
    faq_alcalde='Abel Caballero (PSOE), alcalde desde 2007. En 2023 fue proclamado por quinta vez, con los 19 concejales de su grupo.',
    titulo=lambda x: f'Caballero ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Vigo',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 19 de los 27 concejales, su tercera mayoría absoluta '
                          f'seguida. En las generales del 29N, el PP ganó en {_sec(x, "PP", "g26")} secciones de la ciudad.'),
    tuit=lambda x: (f'Vigo, mayo de 2023: Abel Caballero gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n\n'
                    f'En las generales del 29N, el PP gana en {_sec(x, "PP", "g26")}. El mapa de las dos elecciones:'),
)

# ------------------------------------------------------------------------------------------------------------- GIJÓN
GIJ_23 = 'https://migijon.com/?p=115595'
GIJ_11 = 'https://www.publico.es/actualidad/moriyon-elegida-alcaldesa-gijon-votos.html'
GIJ_WIKI = WIKI_ALC + 'Gijón'
ciudad_generica(
    '33024', slug='gijon-municipales-23m', encuestas='gijon', lugar='Gijón',
    alias={'FAC': 'FORO', 'FORO ASTURIAS': 'FORO', 'FORO': 'FORO'},
    nombres={'FORO': 'Foro Asturias', 'IU-MÁS PAÍS-IAS': 'IU-Más País', 'PODEMOS': 'Podemos'},
    colores={'FORO': '#1f3f8a'},
    lista_g1='la del PSOE de Ana González',
    investidura=(f'La alcaldía no fue para el PSOE. {lk(GIJ_23, "Carmen Moriyón (Foro) fue elegida alcaldesa el 17 de junio de 2023")} con los votos de '
                 'Foro, PP y Vox. El candidato socialista en la investidura, Manuel Flórez, tuvo los del PSOE y Podemos.'),
    h2_alcaldes='Dos veces alcaldesa sin ganar: Carmen Moriyón',
    alcaldes_txt=[
        f'El PSOE gobernó Gijón de 1979 a 2011 con José Manuel Palacio, Vicente Álvarez Areces y Paz Fernández Felgueroso. En 2011, con los socialistas '
        f'como lista más votada, {lk(GIJ_11, "Carmen Moriyón (Foro) fue elegida alcaldesa con los votos de Foro y del PP")}. Ganó en 2015, Ana González '
        f'(PSOE) recuperó la alcaldía en 2019, y en 2023 Moriyón volvió a ella, otra vez sin ser la lista más votada ({lk(GIJ_WIKI, "anexo de alcaldes de Gijón")}).'],
    alcaldes=[('José Manuel Palacio', 'PSOE', 'PSOE', '1979', '1987'), ('Vicente Álvarez Areces', 'PSOE', 'PSOE', '1987', '1999'),
              ('Paz Fernández Felgueroso', 'PSOE', 'PSOE', '1999', '2011'), ('Carmen Moriyón', 'Foro Asturias', 'FORO', '2011', '2019'),
              ('Ana González', 'PSOE', 'PSOE', '2019', '2023'), ('Carmen Moriyón', 'Foro Asturias', 'FORO', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(GIJ_WIKI, 'Wikipedia, alcaldes de Gijón'), (GIJ_11, 'Público (11-6-2011)'), (GIJ_23, 'miGijón (17-6-2023)')]),
    fuentes=[(GIJ_WIKI, 'Wikipedia, anexo de alcaldes de Gijón'), (GIJ_11, 'Público, Moriyón, elegida alcaldesa de Gijón (11-6-2011)'),
             (GIJ_23, 'miGijón, Carmen Moriyón, elegida alcaldesa al frente de un gobierno de Foro, PP y Vox (17-6-2023)')],
    faq_alcalde='Carmen Moriyón (Foro Asturias), alcaldesa desde 2023 con los votos de Foro, PP y Vox. El PSOE fue la lista más votada.',
    titulo=lambda x: f'El PSOE ganó Gijón por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna Carmen Moriyón',
    entradilla=lambda x: (f'En mayo de 2023, socialistas y Foro quedaron a {_n(x, x["C"]["m23_dif_votos"])} votos: 9 concejales contra 8. Moriyón es '
                          f'alcaldesa con los votos de Foro, PP y Vox. El PSOE fue el más votado en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.'),
    tuit=lambda x: (f'Gijón, mayo de 2023: el PSOE gana por {_n(x, x["C"]["m23_dif_votos"])} votos. Gobierna Carmen Moriyón (Foro), con PP y Vox.\n\n'
                    'Es la segunda vez. El mapa, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- A CORUÑA
COR_ACTA = 'https://www.coruna.gal/descarga/1453839360973/8-2023-06-17-PLE-Sesion-constitutiva.pdf'
ACO_WIKI = WIKI_ALC + 'La_Coruña'
ciudad_generica(
    '15030', slug='a-coruna-municipales-23m', encuestas='a-coruna', lugar='A Coruña',
    nombres={'MAREA': 'Marea Atlántica', 'PODEMOS - ESQUERDA UNIDA -ALIANZA VERDE': 'Podemos-EU', 'AV': 'Alternativa dos Veciños'},
    cortos={'PODEMOS - ESQUERDA UNIDA -ALIANZA VERDE': 'Podemos-EU', 'AV': 'Alt. Veciños', 'MAREA': 'Marea'},
    lista_g1='la del PP de Miguel Lorenzo',
    investidura=(f'{lk(COR_ACTA, "Inés Rey (PSOE) fue elegida alcaldesa el 17 de junio de 2023 con 15 votos de 27")}: los 11 de su grupo y los 4 del BNG. '
                 'Miguel Lorenzo, cabeza de la lista más votada, tuvo los 12 del PP.'),
    h2_alcaldes='Tres veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'En 1979, con la UCD como lista más votada, fue alcalde Domingos Merino (Unidade Galega); en 1981 le sucedió Joaquín López Menéndez (UCD). '
        f'Francisco Vázquez (PSOE) gobernó de 1983 a 2006 y Javier Losada (PSOE), hasta 2011. Después vinieron Carlos Negreira (PP), Xulio Ferreiro '
        f'(Marea Atlántica) e Inés Rey (PSOE), alcaldesa en 2019 y en 2023 sin que el PSOE fuera la lista más votada '
        f'({lk(ACO_WIKI, "anexo de alcaldes de A Coruña")}).'],
    alcaldes=[('Domingos Merino', 'Unidade Galega', 'LOCAL', '1979', '1981'), ('Joaquín López Menéndez', 'UCD', 'UCD', '1981', '1983'),
              ('Francisco Vázquez', 'PSOE', 'PSOE', '1983', '2006'), ('Javier Losada', 'PSOE', 'PSOE', '2006', '2011'),
              ('Carlos Negreira', 'PP', 'PP', '2011', '2015'), ('Xulio Ferreiro', 'Marea Atlántica', 'IZQ', '2015', '2019'),
              ('Inés Rey', 'PSOE', 'PSOE', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(ACO_WIKI, 'Wikipedia, alcaldes de A Coruña'), (COR_ACTA, 'Concello da Coruña, acta del pleno del 17-6-2023')]),
    fuentes=[(ACO_WIKI, 'Wikipedia, anexo de alcaldes de A Coruña'), (COR_ACTA, 'Concello da Coruña, acta de la sesión constitutiva (17-6-2023)')],
    faq_alcalde='Inés Rey (PSOE), alcaldesa desde 2019. En 2023 fue reelegida con 15 votos de 27, los del PSOE y el BNG, aunque el PP fue la lista más votada.',
    titulo=lambda x: f'El PP ganó A Coruña por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna Inés Rey',
    entradilla=lambda x: (f'En mayo de 2023 el PP sacó el {x["p1"](x["C"]["m23_PP_pct"])} % y 12 de 27 concejales; el PSOE, 11, y el BNG, 4. Rey es alcaldesa '
                          f'con los votos del BNG. El PP fue el más votado en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.'),
    tuit=lambda x: (f'A Coruña, mayo de 2023: el PP gana por {_n(x, x["C"]["m23_dif_votos"])} votos y 12 concejales. Gobierna Inés Rey (PSOE), con el BNG.\n\n'
                    'El mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------- ELCHE
ELX_23 = 'https://valenciaplaza.com/pablo-ruz-nuevo-alcalde-elche-acto-acompanado-pitos-quienes-hablan-valenciano'
ELX_WIKI = WIKI_ALC + 'Elche'
ciudad_generica(
    '03065', slug='elche-municipales-23m', encuestas='elche', lugar='Elche',
    alias={'ACORD PER GUANYAR': 'COMP', 'COMPROMÍS': 'COMP', 'COMPROMIS': 'COMP'},
    nombres={'COMP': 'Compromís', 'EAD': 'El Altet Decide', 'PODEM - EUPV - AV: UNIDAS': 'Podem-EU', 'CONTIGO': 'Contigo'},
    cortos={'EAD': 'Altet Decide', 'PODEM - EUPV - AV: UNIDAS': 'Podem-EU'},
    lista_g1='la del PSOE de Carlos González',
    investidura=(f'{lk(ELX_23, "Pablo Ruz (PP) fue investido alcalde el 17 de junio de 2023")} con los 11 concejales del PP y los 3 de Vox, que pactaron un '
                 'gobierno de coalición. El PSOE, lista más votada, tiene 12.'),
    h2_alcaldes='Tres veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'Los socialistas gobernaron Elche de 1979 a 2011 con Ramón Pastor, Manuel Rodríguez, Diego Maciá y Alejandro Soler; en 1995, con el PP como lista '
        f'más votada, la alcaldía fue para Maciá. Mercedes Alonso (PP) gobernó de 2011 a 2015 y Carlos González (PSOE), de 2015 a 2023, tras unas elecciones '
        f'en las que el PP había sido primero. Desde 2023 es alcalde Pablo Ruz (PP), sin que el PP fuera la lista más votada ({lk(ELX_WIKI, "anexo de alcaldes de Elche")}).'],
    alcaldes=[('Ramón Pastor', 'PSOE', 'PSOE', '1979', '1987'), ('Manuel Rodríguez', 'PSOE', 'PSOE', '1987', '1995'), ('Diego Maciá', 'PSOE', 'PSOE', '1995', '2007'),
              ('Alejandro Soler', 'PSOE', 'PSOE', '2007', '2011'), ('Mercedes Alonso', 'PP', 'PP', '2011', '2015'),
              ('Carlos González', 'PSOE', 'PSOE', '2015', '2023'), ('Pablo Ruz', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(ELX_WIKI, 'Wikipedia, alcaldes de Elche'), (ELX_23, 'Valencia Plaza (17-6-2023)')]),
    fuentes=[(ELX_WIKI, 'Wikipedia, anexo de alcaldes de Elche'), (ELX_23, 'Valencia Plaza, Pablo Ruz es el nuevo alcalde de Elche (17-6-2023)')],
    faq_alcalde='Pablo Ruz (PP), alcalde desde junio de 2023, con los votos del PP y de Vox, que gobiernan en coalición. El PSOE fue la lista más votada.',
    titulo=lambda x: f'El PSOE ganó Elche por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna el PP con Vox',
    entradilla=lambda x: (f'En mayo de 2023, los socialistas fueron los más votados en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones y sacaron 12 '
                          'concejales, y el PP, 11. Pablo Ruz es alcalde con los 3 de Vox.'),
    tuit=lambda x: (f'Elche, mayo de 2023: el PSOE gana por {_n(x, x["C"]["m23_dif_votos"])} votos y en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n\n'
                    'Gobiernan PP y Vox. El mapa, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- GRANADA
GRA_WIKI = WIKI_ALC + 'Granada'
ciudad_generica(
    '18087', slug='granada-municipales-23m', encuestas='granada', lugar='Granada',
    cortos={'ADELANTE ANDALUCÍA': 'Adelante And.', 'JXG': 'JxG'},
    nombres={'PARA LA GENTE': 'Granada Unida', 'PODEMOS-AV': 'Podemos-AV', 'JXG': 'Juntos por Granada'},
    lista_g1='la del PP de Marifrán Carazo',
    investidura=(f'Marifrán Carazo tomó posesión el 17 de junio de 2023 con la mayoría absoluta de su grupo, 15 de 27 concejales. Es la '
                 f'{lk(GRA_WIKI, "primera alcaldesa de Granada")}.'),
    h2_alcaldes='Cuatro veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'Antonio Camacho (PSOE) fue elegido en 1979, aunque la UCD había sido la lista más votada; dimitió a los seis meses y, después de Juan Tapia, alcalde durante un solo pleno, llegó Antonio Jara (PSOE), '
        f'alcalde hasta 1991. En 1991 y en 1999, con el PP primero, gobernaron los socialistas Jesús Quero y José Enrique Moratalla; entre ambos, Gabriel Díaz '
        f'Berbel (PP). José Torres Hurtado (PP) fue alcalde de 2003 a 2016, cuando dimitió por el caso Serrallo, y le sucedió Francisco Cuenca (PSOE). En 2019, '
        f'con el PSOE como lista más votada, la alcaldía fue para Luis Salvador (Ciudadanos), con los votos de PP y Vox; dimitió en 2021 y volvió Cuenca '
        f'({lk(GRA_WIKI, "anexo de alcaldes de Granada")}).'],
    alcaldes=[('Antonio Camacho', 'PSOE', 'PSOE', '1979', '1979'), ('Juan Tapia (un día)', 'PSOE', 'PSOE', '1979', '1979'), ('Antonio Jara', 'PSOE', 'PSOE', '1979', '1991'),
              ('Jesús Quero', 'PSOE', 'PSOE', '1991', '1995'), ('Gabriel Díaz Berbel', 'PP', 'PP', '1995', '1999'),
              ('José Enrique Moratalla', 'PSOE', 'PSOE', '1999', '2003'), ('José Torres Hurtado', 'PP', 'PP', '2003', '2016'),
              ('Francisco Cuenca', 'PSOE', 'PSOE', '2016', '2019'), ('Luis Salvador', 'Ciudadanos', 'CS', '2019', '2021'),
              ('Francisco Cuenca', 'PSOE', 'PSOE', '2021', '2023'), ('Marifrán Carazo', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(GRA_WIKI, 'Wikipedia, alcaldes de Granada')]),
    fuentes=[(GRA_WIKI, 'Wikipedia, anexo de alcaldes de Granada')],
    faq_alcalde='Marifrán Carazo (PP), alcaldesa desde junio de 2023 con mayoría absoluta. Es la primera mujer que gobierna la ciudad.',
    titulo=lambda x: f'Carazo ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Granada',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_PP_pct"])} % y 15 de 27 concejales, y Marifrán Carazo es la primera '
                          'alcaldesa de la ciudad. En 2019 el PSOE fue el más votado y gobernó Ciudadanos.'),
    tuit=lambda x: (f'Granada, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y logra la mayoría absoluta.\n\n'
                    'Primera alcaldesa de la ciudad. El mapa, sección a sección, y los alcaldes desde 1979:'),
)


# ===== TANDA 3
# ----------------------------------------------------------------------------------------------------------- TERRASSA
TER_23 = 'https://monterrassa.cat/es/politica-es/jordi-ballart-investido-alcalde-terraza-344702/'
TER_ALC = 'https://xifres.terrassa.cat/A2020/dades/A20_19-07.pdf'
TER_BAL = 'https://en.wikipedia.org/wiki/Jordi_Ballart'
ciudad_generica(
    '08279', slug='terrassa-municipales-23m', encuestas='terrassa', lugar='Terrassa',
    alias={'TxT': 'TXT'},
    hist_nombres={'PSOE': 'el PSC'}, gen_nombres={'PSOE': 'el PSC', 'SUMAR': 'el PSUC y En Comú Podem'}, nom26={'PSOE': 'el PSC'},
    nombres={'PSOE': 'PSC', 'JUNTS': 'Junts', 'TXT': 'Tot per Terrassa', 'TECP - C': 'Terrassa en Comú', 'TeC - E': 'Terrassa en Comú', 'TeC - ECG': 'Terrassa en Comú'},
    cortos={'TXT': 'TxT', 'TECP - C': 'En Comú'},
    lista_g1='la de Tot per Terrassa, de Jordi Ballart',
    investidura=(f'{lk(TER_23, "Jordi Ballart fue investido alcalde el 17 de junio de 2023 con 15 votos de 27")}: los 11 de Tot per Terrassa, los 2 de ERC '
                 'y los 2 de Junts per Terrassa. Eva Candela (PSC) tuvo 7; Alicia Tomás (Vox), 3, y Marta Giménez (PP), 2.'),
    h2_alcaldes='Cuarenta años del PSC y la vuelta de Ballart',
    alcaldes_txt=[
        f'Los socialistas gobernaron Terrassa de 1979 a 2019 con Manuel Royes, Pere Navarro, Jordi Ballart y Alfredo Vega ({lk(TER_ALC, "relación de alcaldes del Ayuntamiento")}). '
        f'{lk(TER_BAL, "Ballart dejó la alcaldía y el PSC en noviembre de 2017")}, en desacuerdo con el apoyo de su partido a la aplicación del artículo 155 en Cataluña. '
        'Volvió en 2019 al frente de Tot per Terrassa, que fue la lista más votada en 2019 y en 2023.'],
    alcaldes=[('Manuel Royes', 'PSC', 'PSOE', '1979', '2002'), ('Pere Navarro', 'PSC', 'PSOE', '2002', '2012'), ('Jordi Ballart', 'PSC', 'PSOE', '2012', '2017'),
              ('Alfredo Vega', 'PSC', 'PSOE', '2017', '2019'), ('Jordi Ballart', 'Tot per Terrassa', 'TXT', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(TER_ALC, 'Ayuntamiento de Terrassa, Terrassa en xifres'), (TER_23, 'Mon Terrassa (17-6-2023)')]),
    fuentes=[(TER_ALC, 'Ayuntamiento de Terrassa, alcaldes de Terrassa desde 1899'), (TER_BAL, 'Wikipedia, Jordi Ballart'),
             (TER_23, 'Mon Terrassa, Jordi Ballart, investido alcalde de Terrassa (17-6-2023)')],
    faq_alcalde='Jordi Ballart (Tot per Terrassa), alcalde desde 2019. En 2023 fue investido con los votos de Tot per Terrassa, ERC y Junts per Terrassa.',
    titulo=lambda x: f'Ballart ganó en {_sec(x, "TXT")} de las {x["C"]["secciones"]} secciones de Terrassa; el PSC del 29N, en {_sec(x, "PSOE", "g26")}',
    entradilla=lambda x: (f'Tot per Terrassa sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 27 concejales. En las generales del 29N, '
                          f'el PSC fue el más votado en la ciudad, con el {x["p1"](x["C"]["g26_PSOE_pct"])} %. Ballart gobierna con ERC y Junts.'),
    tuit=lambda x: (f'Terrassa, mayo de 2023: la lista de Jordi Ballart gana en {_sec(x, "TXT")} de las {x["C"]["secciones"]} secciones.\n'
                    f'Terrassa, 29N: el PSC gana en {_sec(x, "PSOE", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- SABADELL
SAB_WIKI = "https://ca.wikipedia.org/wiki/Llista_d'alcaldes_de_Sabadell"
ciudad_generica(
    '08187', slug='sabadell-municipales-23m', encuestas='sabadell', lugar='Sabadell',
    alias={'PSUC': 'IU', 'IPC': 'IU', 'IC': 'IU', 'IC-EV': 'IU'},
    hist_nombres={'IU': 'el PSUC e Iniciativa', 'PSOE': 'el PSC'}, gen_nombres={'PSOE': 'el PSC', 'SUMAR': 'el PSUC y En Comú Podem'}, nom26={'PSOE': 'el PSC'},
    record_nombre='el PSUC de Antoni Farrés',
    nombres={'PSOE': 'PSC', 'JUNTS': 'Junts', 'CPS - AMUNT': 'Crida per Sabadell', 'CpSBD-AMUNT': 'Crida per Sabadell', 'SECP -C': 'Sabadell en Comú Podem'},
    cortos={'CPS - AMUNT': 'Crida', 'SECP -C': 'En Comú', 'PDECAT - ARA PL': 'PDeCAT'},
    lista_g1='la del PSC de Marta Farrés',
    investidura=(f'Con 14 de los 27 concejales, el PSC tiene mayoría absoluta, y Marta Farrés {lk(SAB_WIKI, "siguió de alcaldesa el 17 de junio de 2023")} '
                 'sin necesidad de los votos de otros grupos.'),
    h2_alcaldes='De Antoni Farrés a Marta Farrés',
    alcaldes_txt=[
        f'Antoni Farrés (PSUC, luego Iniciativa) fue alcalde de 1979 a 1999. Le siguieron los socialistas Manuel Bustos, hasta 2013, y Joan Carles Sánchez. '
        f'En 2015, con el PSC como lista más votada con el 15,4 %, la alcaldía fue para Julià Fernàndez (ERC), y en 2017 para Maties Serracant (Crida per Sabadell). '
        f'Marta Farrés (PSC) es alcaldesa desde 2019 ({lk(SAB_WIKI, "lista de alcaldes de Viquipèdia")}).'],
    alcaldes=[('Antoni Farrés', 'PSUC-IC', 'IU', '1979', '1999'), ('Manuel Bustos', 'PSC', 'PSOE', '1999', '2013'), ('Joan Carles Sánchez', 'PSC', 'PSOE', '2013', '2015'),
              ('Julià Fernàndez', 'ERC', 'ERC', '2015', '2017'), ('Maties Serracant', 'Crida per Sabadell', 'CPS - AMUNT', '2017', '2019'),
              ('Marta Farrés', 'PSC', 'PSOE', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(SAB_WIKI, 'Viquipèdia, alcaldes de Sabadell')]),
    fuentes=[(SAB_WIKI, "Viquipèdia, llista d'alcaldes de Sabadell")],
    faq_alcalde='Marta Farrés (PSC), alcaldesa desde 2019. En 2023 el PSC sacó mayoría absoluta, 14 de 27 concejales.',
    titulo=lambda x: f'Farrés ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Sabadell',
    entradilla=lambda x: (f'El PSC sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 27 concejales, la mayoría absoluta. Ocho años antes, '
                          f'con el 15,4 %, fue la lista más votada y se quedó sin la alcaldía. En el 29N, ERC ganó en {_sec(x, "ERC", "g26")} secciones.'),
    tuit=lambda x: (f'Sabadell, mayo de 2023: el PSC gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones y saca mayoría absoluta.\n\n'
                    'En 2015 fue el más votado con el 15,4 % y no gobernó. El mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------- OVIEDO
OVI_WIKI = 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Oviedo'
ciudad_generica(
    '33044', slug='oviedo-municipales-23m', encuestas='oviedo', lugar='Oviedo',
    alias={'FAC': 'FORO', 'FORO ASTURIAS': 'FORO'},
    nombres={'FORO': 'Foro Asturias', 'IU-MÁS PAÍS-IAS': 'IU-Más País', 'SOMOS OVIED': 'Somos Oviedo', 'SOMOS OVIEDO': 'Somos Oviedo', 'PODEMOS': 'Podemos'},
    cortos={'IU-MÁS PAÍS-IAS': 'IU-Más País'},
    colores={'FORO': '#1f3f8a'},
    lista_g1='la del PP de Alfredo Canteli',
    investidura=('Con 14 de los 27 concejales, el PP tiene mayoría absoluta, y Alfredo Canteli siguió de alcalde en junio de 2023 sin necesidad de los votos '
                 'de otros grupos. En 2019 había gobernado con Ciudadanos.'),
    h2_alcaldes='Gabino de Lorenzo, de 1991 a 2012',
    alcaldes_txt=[
        f'Luis Riera (UCD) fue el primer alcalde, de 1979 a 1983, y Antonio Masip (PSOE), el segundo, hasta 1991. Gabino de Lorenzo (PP) gobernó de 1991 a 2012 '
        f'y le sucedió Agustín Iglesias Caunedo. En 2015, con el PP como lista más votada, la alcaldía fue para Wenceslao López (PSOE). Alfredo Canteli, '
        f'independiente en la lista del PP, es alcalde desde 2019 ({lk(OVI_WIKI, "Wikipedia, Ayuntamiento de Oviedo")}).'],
    alcaldes=[('Luis Riera', 'UCD', 'UCD', '1979', '1983'), ('Antonio Masip', 'PSOE', 'PSOE', '1983', '1991'), ('Gabino de Lorenzo', 'PP', 'PP', '1991', '2012'),
              ('Agustín Iglesias Caunedo', 'PP', 'PP', '2012', '2015'), ('Wenceslao López', 'PSOE', 'PSOE', '2015', '2019'),
              ('Alfredo Canteli', 'PP (independiente)', 'PP', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(OVI_WIKI, 'Wikipedia, Ayuntamiento de Oviedo')]),
    fuentes=[(OVI_WIKI, 'Wikipedia, Ayuntamiento de Oviedo (alcaldes desde 1979)')],
    faq_alcalde='Alfredo Canteli, independiente en la lista del PP, alcalde desde 2019. En 2023 el PP sacó mayoría absoluta, 14 de 27 concejales.',
    titulo=lambda x: f'Canteli ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Oviedo',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 27 concejales, la mayoría absoluta. Ha sido la lista más '
                          f'votada en todas las municipales desde 1991; solo en 2015 se quedó sin la alcaldía.'),
    tuit=lambda x: (f'Oviedo, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y saca mayoría absoluta.\n\n'
                    'Es la lista más votada desde 1991. El mapa, sección a sección:'),
)

# ---------------------------------------------------------------------------------------------------------- CARTAGENA
CAR_WIKI = WIKI_ALC + 'Cartagena'
CAR_ES = 'https://www.elespanol.com/espana/20260519/purga-abascal-deja-pp-sin-alcaldia-cartagena-mocion-censura-apoyan-exediles-vox/1003744250622_0.html'
CAR_DEB = 'https://www.eldebate.com/espana/20260527/dos-exconcejales-vox-dan-marcha-atras-frustran-mocion-censura-cartagena_422378.html'
ciudad_generica(
    '30016', slug='cartagena-municipales-23m', encuestas='cartagena', lugar='Cartagena',
    hist_nombres={'PCAN': 'el Partido Cantonal'},
    alias={'MC CARTAGEN': 'MC CARTAGENA', 'MC': 'MC CARTAGENA'},
    nombres={'MC CARTAGENA': 'MC Cartagena', 'SI CARTAGENA': 'Sí Cartagena', 'PCAN': 'Partido Cantonal', 'PODEMOS+IZQUIERDA UNIDA-VERDES+AV': 'Podemos-IU'},
    cortos={'MC CARTAGENA': 'MC', 'SI CARTAGENA': 'Sí Cartagena', 'PODEMOS+IZQUIERDA UNIDA-VERDES+AV': 'Podemos-IU'},
    lista_g1='la del PP de Noelia Arroyo',
    investidura=(f'Noelia Arroyo siguió de alcaldesa en junio de 2023 y {lk(CAR_ES, "gobierna en coalición con Vox")}: el PP tiene 10 concejales y Vox tenía 4, '
                 f'14 de 27. En mayo de 2026, MC, el PSOE y Sí Cartagena registraron una moción de censura con el apoyo de dos concejales que habían dejado Vox, '
                 f'{lk(CAR_DEB, "que se echaron atrás")}.'),
    h2_alcaldes='En 2015 y en 2019, sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'Los socialistas gobernaron Cartagena de 1979 a 1987 y de 1991 a 1995; entre medias, Antonio Vallejo, del Partido Cantonal. Pilar Barreiro (PP) fue '
        f'alcaldesa de 1995 a 2015. En 2015, con el PP como lista más votada, la alcaldía fue para José López (MC), y en 2017 la alcaldía pasó a Ana Belén Castejón (PSOE). '
        f'En 2019 ganó MC y Castejón siguió de alcaldesa con el PP y Ciudadanos; el PSOE la expulsó, y en 2021 le relevó Noelia Arroyo (PP) ({lk(CAR_WIKI, "anexo de alcaldes de Cartagena")}).'],
    alcaldes=[('Enrique Escudero', 'PSOE', 'PSOE', '1979', '1983'), ('Juan Martínez Simón', 'PSOE', 'PSOE', '1983', '1987'),
              ('Antonio Vallejo', 'Partido Cantonal', 'LOCAL', '1987', '1991'), ('José Antonio Alonso', 'PSOE', 'PSOE', '1991', '1995'),
              ('Pilar Barreiro', 'PP', 'PP', '1995', '2015'), ('José López', 'MC Cartagena', 'MC CARTAGENA', '2015', '2017'),
              ('Ana Belén Castejón', 'PSOE', 'PSOE', '2017', '2019'), ('Ana Belén Castejón', 'no adscrita', 'LOCAL', '2019', '2021'),
              ('Noelia Arroyo', 'PP', 'PP', '2021', 'en el cargo')],
    fuente_alcaldes=_fa([(CAR_WIKI, 'Wikipedia, alcaldes de Cartagena')]),
    fuentes=[(CAR_WIKI, 'Wikipedia, anexo de alcaldes de Cartagena'), (CAR_ES, 'El Español, la moción de censura de Cartagena (19-5-2026)'),
             (CAR_DEB, 'El Debate, dos exconcejales de Vox frustran la moción de censura (27-5-2026)')],
    faq_alcalde='Noelia Arroyo (PP), alcaldesa desde 2021. En 2023 el PP fue la lista más votada y gobierna con Vox. Una moción de censura de 2026 no salió adelante.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Cartagena y MC, en {_sec(x, "MC CARTAGENA")}',
    entradilla=lambda x: (f'Noelia Arroyo sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 10 de 27 concejales, y gobierna con Vox. MC, la lista '
                          f'más votada en 2019, quedó segundo con el {x["p1"](x["C"]["m23_MC CARTAGENA_pct"])} %. En 2026 no salió adelante una moción de censura.'),
    tuit=lambda x: (f'Cartagena, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y MC, en {_sec(x, "MC CARTAGENA")}.\n\n'
                    'En 2015 y en 2019 no gobernó la lista más votada. El mapa:'),
)

# ----------------------------------------------------------------------------------------------------------- MÓSTOLES
MOS_WIKI = 'https://es.wikipedia.org/wiki/Ayuntamiento_de_M%C3%B3stoles'
MOS_23 = 'https://www.eldebate.com/espana/madrid/20230619/pp-vox-hacen-alcaldia-mostoles-e-investigaran-candidato-popular_122617.html'
ciudad_generica(
    '28092', slug='mostoles-municipales-23m', encuestas='mostoles', lugar='Móstoles',
    nombres={'MM': 'Más Madrid', 'PODEMOS-IU-AV': 'Podemos-IU', 'MXF': 'Móstoles, ¡Por fin!', 'SOMOSMAS': 'Somos Más', 'GMOST': 'Ganar Móstoles'},
    cortos={'MXF': 'Por fin', 'PODEMOS-IU-AV': 'Podemos-IU'},
    lista_g1='la del PP de Manuel Bautista',
    investidura=(f'Manuel Bautista fue elegido alcalde en junio de 2023 como cabeza de la lista más votada, con 12 de los 27 concejales, y '
                 f'{lk(MOS_23, "cerró un acuerdo de gobierno con los 3 de Vox")}. Sustituyó a la socialista Noelia Posse.'),
    h2_alcaldes='Tres veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'El PSOE gobernó Móstoles de 1979 a 2003 con Bartolomé González, José Baigorri, José Luis Gallego y José María Arteta, aunque en 1995 y en 1999 '
        f'la lista más votada fue la del PP. Esteban Parro y Daniel Ortiz (PP) gobernaron de 2003 a 2015. En 2015, con el PP otra vez primero, la alcaldía fue '
        f'para David Lucas (PSOE), al que sucedió Noelia Posse en 2018. Manuel Bautista (PP) es alcalde desde 2023 ({lk(MOS_WIKI, "Wikipedia, Ayuntamiento de Móstoles")}).'],
    alcaldes=[('Bartolomé González', 'PSOE', 'PSOE', '1979', '1991'), ('José Baigorri', 'PSOE', 'PSOE', '1991', '1993'), ('José Luis Gallego', 'PSOE', 'PSOE', '1993', '1995'),
              ('José María Arteta', 'PSOE', 'PSOE', '1995', '2003'), ('Esteban Parro', 'PP', 'PP', '2003', '2011'), ('Daniel Ortiz', 'PP', 'PP', '2011', '2015'),
              ('David Lucas', 'PSOE', 'PSOE', '2015', '2018'), ('Noelia Posse', 'PSOE', 'PSOE', '2018', '2023'), ('Manuel Bautista', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(MOS_WIKI, 'Wikipedia, Ayuntamiento de Móstoles'), (MOS_23, 'El Debate (19-6-2023)')]),
    fuentes=[(MOS_WIKI, 'Wikipedia, Ayuntamiento de Móstoles (alcaldes desde 1979)'), (MOS_23, 'El Debate, PP y Vox llegan a un acuerdo en Móstoles (19-6-2023)')],
    faq_alcalde='Manuel Bautista (PP), alcalde desde 2023. El PP fue la lista más votada, con 12 de 27 concejales, y gobierna con el apoyo de Vox.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Móstoles',
    entradilla=lambda x: (f'Manuel Bautista sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 12 de 27 concejales, y gobierna con Vox. En 2019 el PSOE '
                          f'había sido el más votado. En las generales del 29N, el PP ganó en {_sec(x, "PP", "g26")} secciones y el PSOE, en {_sec(x, "PSOE", "g26")}.'),
    tuit=lambda x: (f'Móstoles, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones. En 2019 había ganado el PSOE.\n\n'
                    'Tres veces desde 1979 no gobernó la lista más votada. El mapa:'),
)

# -------------------------------------------------------------------------------------------------------------- JEREZ
JER_WIKI = 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Jerez_de_la_Frontera'
JER_GP = 'https://en.wikipedia.org/wiki/Mar%C3%ADa_Jos%C3%A9_Garc%C3%ADa-Pelayo'
ciudad_generica(
    '11020', slug='jerez-municipales-23m', encuestas='jerez', lugar='Jerez de la Frontera', corto_nombre='Jerez',
    alias={'PSA': 'PA', 'PSA-PA': 'PA', 'PAP': 'PA'},
    hist_nombres={'PA': 'la lista andalucista de Pedro Pacheco'},
    record_nombre='la lista de Pedro Pacheco',
    nombres={'PARA LA GENTE': 'IU-Ganemos', 'UPGU': 'Unidos por Guadalcacín', 'UA': 'Unión Andalucista', 'G.J.': 'Ganemos Jerez'},
    cortos={'UPGU': 'Guadalcacín', 'ADELANTE ANDALUCÍA': 'Adelante And.', 'PARA LA GENTE': 'IU-Ganemos'},
    lista_g1='la del PP de María José García-Pelayo',
    investidura=('Con 14 de los 27 concejales, el PP tiene mayoría absoluta, y María José García-Pelayo fue elegida alcaldesa en junio de 2023 sin necesidad '
                 'de los votos de otros grupos. Es su tercera etapa en la alcaldía.'),
    h2_alcaldes='Pacheco, García-Pelayo y dos veces sin la lista más votada',
    alcaldes_txt=[
        f'Pedro Pacheco, andalucista, fue alcalde de 1979 a 2003. En 2003, con el PSOE como lista más votada, la alcaldía fue para María José García-Pelayo (PP) '
        f'con los votos de Pacheco, que en enero de 2005 {lk(JER_GP, "apoyó una moción de censura")} que dio la alcaldía a Pilar Sánchez (PSOE). García-Pelayo volvió '
        f'en 2011. En 2015, con el PP como lista más votada, gobernó Mamen Sánchez (PSOE), que repitió en 2019 ({lk(JER_WIKI, "Wikipedia, Ayuntamiento de Jerez")}).'],
    alcaldes=[('Pedro Pacheco', 'PA', 'PA', '1979', '2003'), ('María José García-Pelayo', 'PP', 'PP', '2003', '2005'), ('Pilar Sánchez', 'PSOE', 'PSOE', '2005', '2011'),
              ('María José García-Pelayo', 'PP', 'PP', '2011', '2015'), ('Mamen Sánchez', 'PSOE', 'PSOE', '2015', '2023'),
              ('María José García-Pelayo', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(JER_WIKI, 'Wikipedia, Ayuntamiento de Jerez de la Frontera'), (JER_GP, 'Wikipedia, María José García-Pelayo')]),
    fuentes=[(JER_WIKI, 'Wikipedia, Ayuntamiento de Jerez de la Frontera (alcaldes desde 1979)'), (JER_GP, 'Wikipedia, María José García-Pelayo')],
    faq_alcalde='María José García-Pelayo (PP), alcaldesa desde 2023 con mayoría absoluta. Ya lo fue de 2003 a 2005 y de 2011 a 2015.',
    titulo=lambda x: f'García-Pelayo ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Jerez',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 27 concejales, la mayoría absoluta. El PSOE fue el más '
                          f'votado en {_sec(x, "PSOE")} secciones. Pedro Pacheco gobernó la ciudad 24 años.'),
    tuit=lambda x: (f'Jerez, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y saca mayoría absoluta.\n\n'
                    'De Pacheco a García-Pelayo: el mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ---------------------------------------------------------------------------------------------- SANTA CRUZ DE TENERIFE
SCT_WIKI = WIKI_ALC + 'Santa_Cruz_de_Tenerife'
SCT_23 = 'https://rtvc.es/cc-y-pp-firman-un-acuerdo-de-gobierno-en-santa-cruz'
ciudad_generica(
    '38038', slug='santa-cruz-de-tenerife-municipales-23m', encuestas='santa-cruz-de-tenerife', lugar='Santa Cruz de Tenerife', corto_nombre='Santa Cruz',
    alias={'CCa-PNC': 'CC'},
    hist_nombres={'CC': 'ATI y Coalición Canaria'},
    record_nombre='ATI',
    nombres={'CC': 'Coalición Canaria', 'USP': 'Unidas Sí Podemos', 'DVC': 'Drago Verdes Canarias', 'NC-FAC': 'Nueva Canarias', 'SSP': 'Sí se puede'},
    cortos={'CC': 'CC', 'USP': 'Podemos', 'DVC': 'Drago'},
    lista_g1='la del PSOE de Patricia Hernández',
    investidura=(f'La alcaldía no fue para el PSOE: {lk(SCT_23, "Coalición Canaria y el PP firmaron un acuerdo")} que devolvió a José Manuel Bermúdez (CC) a la alcaldía, '
                 'con 14 de los 27 concejales, 9 de CC y 5 del PP.'),
    h2_alcaldes='Tres veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'Manuel Hermoso fue alcalde de 1979 a 1991, primero por la UCD y desde 1983 por ATI, que gobernó la ciudad, luego dentro de Coalición Canaria, con José Emilio '
        f'García y Miguel Zerolo hasta 2011. En 2011, con el PP como lista más votada, la alcaldía fue para José Manuel Bermúdez (CC). En 2019, con CC primera, gobernó '
        f'Patricia Hernández (PSOE), hasta que {lk(SCT_23, "una moción de censura")} devolvió a Bermúdez la alcaldía en 2020 ({lk(SCT_WIKI, "anexo de alcaldes de Santa Cruz")}).'],
    alcaldes=[('Manuel Hermoso', 'UCD', 'UCD', '1979', '1983'), ('Manuel Hermoso', 'ATI', 'CC', '1983', '1991'), ('José Emilio García', 'ATI', 'CC', '1991', '1995'),
              ('Miguel Zerolo', 'ATI-CC', 'CC', '1995', '2011'), ('José Manuel Bermúdez', 'CC', 'CC', '2011', '2019'),
              ('Patricia Hernández', 'PSOE', 'PSOE', '2019', '2020'), ('José Manuel Bermúdez', 'CC', 'CC', '2020', 'en el cargo')],
    fuente_alcaldes=_fa([(SCT_WIKI, 'Wikipedia, alcaldes de Santa Cruz de Tenerife'), (SCT_23, 'RTVC (3-6-2023)')]),
    fuentes=[(SCT_WIKI, 'Wikipedia, anexo de alcaldes de Santa Cruz de Tenerife'), (SCT_23, 'RTVC, CC y PP firman un acuerdo de gobierno en Santa Cruz (3-6-2023)')],
    faq_alcalde='José Manuel Bermúdez (CC), alcalde desde 2020, con un gobierno de CC y PP. En 2023 la lista más votada fue la del PSOE.',
    titulo=lambda x: f'El PSOE ganó Santa Cruz de Tenerife por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna Bermúdez',
    entradilla=lambda x: (f'En mayo de 2023, el PSOE sacó 10 concejales y Coalición Canaria, 9. Bermúdez es alcalde con los 5 del PP. En las generales del 29N, '
                          f'el PSOE ganó en {_sec(x, "PSOE", "g26")} de las {x["C"]["secciones_g26"]} secciones y el PP, en {_sec(x, "PP", "g26")}.'),
    tuit=lambda x: (f'Santa Cruz de Tenerife, mayo de 2023: el PSOE gana por {_n(x, x["C"]["m23_dif_votos"])} votos. Gobierna Bermúdez (CC), con el PP.\n\n'
                    'Tres veces desde 2011 no gobernó la lista más votada. El mapa:'),
)

# ----------------------------------------------------------------------------------------------------------- PAMPLONA
PAM_WIKI = WIKI_ALC + 'Pamplona'
PAM_MOC = 'https://www.pamplona.es/en/node/63977'
PAM_BAL = 'https://es.wikipedia.org/wiki/Juli%C3%A1n_Balduz'
ciudad_generica(
    '31201', slug='pamplona-municipales-23m', encuestas='pamplona', lugar='Pamplona',
    hist_nombres={'PSOE': 'el PSOE'}, gen_nombres={'PP': 'UPN-PP'}, nom26={'PP': 'UPN-PP', 'PSOE': 'el PSN'},   # 29N: UPN y PP, una sola lista en Navarra
    nombres={'PSOE': 'PSN', 'UPN': 'UPN', 'BILDU': 'EH Bildu', 'GBAI': 'Geroa Bai', 'GEROA BAI': 'Geroa Bai', 'CONTIGO-ZUREKIN': 'Contigo-Zurekin', 'NA+': 'Navarra Suma',
             'ARANZADI IR': 'Aranzadi', 'I-E(n)': 'Izquierda-Ezkerra', 'I-E (n)': 'Izquierda-Ezkerra'},
    cortos={'CONTIGO-ZUREKIN': 'Contigo', 'NA+': 'Navarra Suma'},
    lista_g1='la de UPN de Cristina Ibarrola',
    investidura=(f'Cristina Ibarrola (UPN) fue alcaldesa desde junio de 2023 como cabeza de la lista más votada. El 28 de diciembre, '
                 f'{lk(PAM_MOC, "una moción de censura de EH Bildu, el PSN, Geroa Bai y Contigo-Zurekin")} hizo alcalde a Joseba Asiron (EH Bildu) con 15 votos '
                 'a favor y 11 en contra, los de UPN y el PP.'),
    h2_alcaldes='De Balduz a Asiron',
    alcaldes_txt=[
        f'Julián Balduz (PSOE) fue alcalde de 1979 a 1987; en 1979, {lk(PAM_BAL, "con cinco concejales y los votos de Herri Batasuna y el PNV")}, aunque la lista '
        f'más votada había sido la de la UCD. UPN gobernó de 1987 a 2015 con José Javier Chourraut, Alfredo Jaime, Yolanda Barcina y Enrique Maya. En 2015, con UPN '
        f'como lista más votada, fue alcalde Joseba Asiron (EH Bildu); Maya volvió en 2019 con Navarra Suma, y Asiron, en diciembre de 2023 ({lk(PAM_WIKI, "anexo de alcaldes de Pamplona")}).'],
    alcaldes=[('Julián Balduz', 'PSOE', 'PSOE', '1979', '1987'), ('José Javier Chourraut', 'UPN', 'UPN', '1987', '1991'), ('Alfredo Jaime', 'UPN', 'UPN', '1991', '1995'),
              ('José Javier Chourraut', 'UPN', 'UPN', '1995', '1999'), ('Yolanda Barcina', 'UPN', 'UPN', '1999', '2011'), ('Enrique Maya', 'UPN', 'UPN', '2011', '2015'),
              ('Joseba Asiron', 'EH Bildu', 'BILDU', '2015', '2019'), ('Enrique Maya', 'Navarra Suma', 'UPN', '2019', '2023'),
              ('Cristina Ibarrola', 'UPN', 'UPN', '2023', '2023'), ('Joseba Asiron', 'EH Bildu', 'BILDU', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(PAM_WIKI, 'Wikipedia, alcaldes de Pamplona'), (PAM_MOC, 'Ayuntamiento de Pamplona (28-12-2023)')]),
    fuentes=[(PAM_WIKI, 'Wikipedia, anexo de alcaldes de Pamplona'), (PAM_BAL, 'Wikipedia, Julián Balduz'),
             (PAM_MOC, 'Ayuntamiento de Pamplona, Joseba Asiron (EH Bildu), nuevo alcalde de Pamplona (28-12-2023)')],
    faq_alcalde='Joseba Asiron (EH Bildu), alcalde desde el 28 de diciembre de 2023 por una moción de censura. La lista más votada en 2023 fue la de UPN.',
    titulo=lambda x: f'UPN ganó Pamplona por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna Asiron',
    entradilla=lambda x: (f'En mayo de 2023, UPN sacó 9 concejales y EH Bildu, 8, pero EH Bildu fue la más votada en {_sec(x, "BILDU")} secciones y UPN, en '
                          f'{_sec(x, "UPN")}. Asiron es alcalde desde diciembre de 2023 por una moción de censura.'),
    tuit=lambda x: (f'Pamplona, mayo de 2023: UPN gana por {_n(x, x["C"]["m23_dif_votos"])} votos, pero EH Bildu gana en más secciones: {_sec(x, "BILDU")} contra {_sec(x, "UPN")}.\n\n'
                    'Gobierna Asiron desde la moción de censura. El mapa:'),
)

# ------------------------------------------------------------------------------------------------------------ ALMERÍA
ALM_WIKI = WIKI_ALC + 'Almería'
ALM_MC = 'https://es.wikipedia.org/wiki/Santiago_Mart%C3%ADnez_Cabrejas'
ciudad_generica(
    '04013', slug='almeria-municipales-23m', encuestas='almeria', lugar='Almería',
    nombres={'CON ANDALUCÍA': 'Con Andalucía', 'ALMERÍA AVANZA': 'Almería Avanza', 'ALMERIA SUMA +': 'Almería Suma', 'PARA LA GEN': 'IU', 'PARA LA GENTE': 'IU'},
    lista_g1='la del PP de María del Mar Vázquez',
    investidura=('Con 15 de los 27 concejales, el PP tiene mayoría absoluta, y María del Mar Vázquez siguió de alcaldesa en junio de 2023 sin necesidad '
                 'de los votos de otros grupos. Lo era desde 2022, cuando sustituyó a Ramón Fernández-Pacheco.'),
    h2_alcaldes='Dos veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'Santiago Martínez Cabrejas (PSOE) fue alcalde de 1979 a 1991, aunque en 1979 la lista más votada había sido la de la UCD, y Fernando Martínez (PSOE), '
        f'hasta 1995. Juan Francisco Megino lo fue con el PP de 1995 a 1999. En 1999, con el PP otra vez primero, Martínez Cabrejas volvió a la alcaldía '
        f'{lk(ALM_MC, "tras pactar con Izquierda Unida")}. Desde 2003 gobierna el PP: Luis Rogelio Rodríguez-Comendador, Ramón Fernández-Pacheco y María del Mar Vázquez '
        f'({lk(ALM_WIKI, "anexo de alcaldes de Almería")}).'],
    alcaldes=[('Santiago Martínez Cabrejas', 'PSOE', 'PSOE', '1979', '1991'), ('Fernando Martínez', 'PSOE', 'PSOE', '1991', '1995'),
              ('Juan Francisco Megino', 'PP', 'PP', '1995', '1999'), ('Santiago Martínez Cabrejas', 'PSOE', 'PSOE', '1999', '2003'),
              ('Luis Rogelio Rodríguez-Comendador', 'PP', 'PP', '2003', '2015'), ('Ramón Fernández-Pacheco', 'PP', 'PP', '2015', '2022'),
              ('María del Mar Vázquez', 'PP', 'PP', '2022', 'en el cargo')],
    fuente_alcaldes=_fa([(ALM_WIKI, 'Wikipedia, alcaldes de Almería'), (ALM_MC, 'Wikipedia, Santiago Martínez Cabrejas')]),
    fuentes=[(ALM_WIKI, 'Wikipedia, anexo de alcaldes de Almería'), (ALM_MC, 'Wikipedia, Santiago Martínez Cabrejas')],
    faq_alcalde='María del Mar Vázquez (PP), alcaldesa desde 2022. En 2023 el PP sacó mayoría absoluta, 15 de 27 concejales.',
    titulo=lambda x: f'Vázquez ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Almería',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 15 de 27 concejales, la mayoría absoluta. Ha sido la lista más '
                          f'votada en todas las municipales desde 1995. En el 29N, el PSOE ganó en {_sec(x, "PSOE", "g26")} secciones.'),
    tuit=lambda x: (f'Almería, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y saca mayoría absoluta.\n\n'
                    'Es la lista más votada desde 1995. El mapa, sección a sección:'),
)
