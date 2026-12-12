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
    actualizado='2026-12-12 12:45',
    correcciones='12-12-2026: la tabla de las municipales anteriores a 2019 rotulaba como «Junts» los resultados de CiU. Ahora dice CiU. Las cifras no cambian.',
    nombres={'PSOE': 'PSC', 'BECP': 'Badalona en Comú Podem', 'GBEC': 'Guanyem Badalona', 'PSUC': 'PSUC', 'VALENTS': 'Valents',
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


ARTICULO = {'PRC': 'el', 'PP': 'el', 'PSOE': 'el', 'PSC': 'el', 'PNV': 'el', 'BNG': 'el', 'CDS': 'el', 'PSIB-PSOE': 'el', 'PSE-EE': 'el', 'PSE': 'el', 'UCD': 'la',
            'CUP': 'la', 'PAR': 'el', 'CHA': 'la', 'PA': 'el', 'PSN': 'el', 'PCE': 'el', 'PSUC': 'el', 'PSdeG': 'el', 'PCG': 'el', 'PDL': 'el', 'PG': 'el', 'CIL': 'la', 'PRIM': 'el'}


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
    def _hnom(k):
        if TX.get('hist_nombres', {}).get(k):
            return TX['hist_nombres'][k]
        if k == 'JUNTS' and min(por[k]) < '2019':   # antes de 2019, la lista era CiU
            return 'CiU' if max(por[k]) < '2019' else 'CiU y Junts'
        return art(nomk(k))
    por = {}
    for y, k in gm.items():
        por.setdefault(k, []).append(y)
    orden = sorted(por, key=lambda k: min(por[k]))
    t = f'Desde {min(gm)}, la lista más votada en las municipales de ' + corto + ' ha sido ' + lista_y(
        f'{_hnom(k)} ({lista_y(por[k])})' for k in orden) + '. '
    top = max(x['H'], key=lambda h: h['listas'][0]['pct'])
    hn = TX.get("hist_nombres", {}).get(top["listas"][0]["clave"])
    if hn and (' e ' in hn or ' y ' in hn):   # «el PCE e IU» vale para la lista de años, no para un año concreto
        hn = None
    if not hn and top['listas'][0]['clave'] == 'JUNTS' and top['anio'] < '2019':
        hn = 'CiU'
    elif hn and top['listas'][0]['clave'] == 'JUNTS':   # «CiU y Junts» no vale para un año concreto
        hn = 'CiU' if top['anio'] < '2019' else None
    hn = TX.get('record_nombre') or hn
    t += f'El resultado más alto es el de {hn or art(nom(top["listas"][0]))} en {top["anio"]}: el {p1(top["listas"][0]["pct"])} %.'
    if '1983' not in C['gana_mun'] and min(gm) < '1983':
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
    if gen_nombre.get('JUNTS') == 'CiU' and any(y == '1977' or not y[:4].isdigit() or y >= '2015' for y in gg.get('JUNTS', [])):
        gen_nombre = dict(gen_nombre, JUNTS='el espacio de CiU y Junts')   # 1977: Pacte Democràtic; 2015: DL; desde 2019: Junts
    t = (f'En las {C["gen_n"]} generales desde {next(iter(C["gen_gana"]))}, {gen_nombre.get(og[0], og[0])} fue el más votado en {corto} en {len(gg[og[0]])}; '
         + lista_pc(f'{gen_nombre.get(k, k)}, en {len(gg[k])} ({lista_y(gg[k])})' if len(gg[k]) <= 3 else f'{gen_nombre.get(k, k)}, en {len(gg[k])}' for k in og[1:]) + '.')
    c += par('dato', t)
    c += G['gen']
    # 6. participación
    c += h2('Quién vota y quién no')
    d = C['dif_part_23']
    t = (f'En {corto}, la participación de las municipales quedó por debajo de la de las generales más cercanas '
         + (f'en las {C["part_n"]} elecciones' if C["part_m_menos"] == C["part_n"] else f'en {C["part_m_menos"]} de las {C["part_n"]} elecciones')
         + f' desde {min(gm)}{" con un censo que cuadra" if C["part_n"] < C["n_mun"] else ""}. En 2023 votó el {p1(C["m23_part"])} % del censo, {p1(abs(d))} puntos {"menos" if d > 0 else "más"} que en las generales de julio.')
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
         + TX.get('escala_txt', '. Es la escala del artículo 179 de la Ley Electoral; el número exacto lo fijará el decreto de convocatoria. '))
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
    '08019', slug='barcelona-municipales-23m',
    actualizado='2026-12-12 12:45',
    correcciones='12-12-2026: el gráfico y la tabla de las municipales anteriores a 2019 rotulaban como «Junts» los resultados de CiU. Ahora dicen CiU. Las cifras no cambian.', encuestas='barcelona', lugar='Barcelona',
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
    '08101', slug='hospitalet-municipales-23m',
    actualizado='2026-12-12 12:45',
    correcciones='12-12-2026: la tabla de las municipales anteriores a 2019 rotulaba como «Junts» los resultados de CiU. Ahora dice CiU. Las cifras no cambian.', encuestas='hospitalet', lugar="L'Hospitalet de Llobregat", corto_nombre="L'Hospitalet",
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
    '08279', slug='terrassa-municipales-23m',
    actualizado='2026-12-12 12:45',
    correcciones='12-12-2026: la tabla de las municipales anteriores a 2019 rotulaba como «Junts» los resultados de CiU. Ahora dice CiU. Las cifras no cambian.', encuestas='terrassa', lugar='Terrassa',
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
    '08187', slug='sabadell-municipales-23m',
    actualizado='2026-12-12 12:45',
    correcciones='12-12-2026: la tabla de las municipales anteriores a 2019 rotulaba como «Junts» los resultados de CiU. Ahora dice CiU. Las cifras no cambian.', encuestas='sabadell', lugar='Sabadell',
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

# ===== TANDA 4 (de la 31 a la 40; Nacho, 11-12: «Sigue con 20 mas»)

# ------------------------------------------------------------------------------------------------ ALCALÁ DE HENARES
AHE_WIKI = WIKI_ALC + 'Alcalá_de_Henares'
AHE_23 = 'https://theobjective.com/espana/madrid/2023-06-19/nuevos-alcaldes-comunidad-madrid/'
ciudad_generica(
    '28005', slug='alcala-de-henares-municipales-23m', encuestas='alcala-de-henares', lugar='Alcalá de Henares', corto_nombre='Alcalá',
    alias={'MM-VQ ALCALÁ DE HENARES': 'MM', 'SOMOS ALCAL': 'SOMOS ALCALA', 'ESPAÑA 2000': 'ESPAÑA2000'},
    nombres={'MM': 'Más Madrid', 'SOMOS ALCALA': 'Somos Alcalá', 'PODEMOS-AV': 'Podemos', 'PODEMOS.IU': 'Podemos-IU', 'ESPAÑA2000': 'España 2000'},
    lista_g1='la del PSOE de Javier Rodríguez Palacios',
    investidura=(f'El PSOE fue la lista más votada, pero empató a 11 concejales con el PP. El 17 de junio de 2023, {lk(AHE_23, "Judith Piquet (PP) fue elegida alcaldesa con el respaldo de Vox")}: '
                 '11 concejales del PP y 3 de Vox, 14 de 27. Es la primera alcaldesa de Alcalá.'),
    h2_alcaldes='Tres veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'El PSOE gobernó Alcalá de 1979 a 1995 con Carlos Valenzuela, Arsenio Lope Huerta, Teodoro Escribano y Florencio Campos. Bartolomé González (PP) fue alcalde '
        f'en 1995 y de 2003 a 2012; entre medias, en 1999, el PP fue la lista más votada y la alcaldía fue para el socialista Manuel Peinado. A González le sucedió '
        f'Javier Bello. En 2015 volvió a pasar: el PP fue primero y gobernó Javier Rodríguez Palacios (PSOE), alcalde hasta 2023 ({lk(AHE_WIKI, "anexo de alcaldes de Alcalá de Henares")}).'],
    alcaldes=[('Carlos Valenzuela', 'PSOE', 'PSOE', '1979', '1983'), ('Arsenio Lope Huerta', 'PSOE', 'PSOE', '1983', '1987'),
              ('Teodoro Escribano', 'PSOE', 'PSOE', '1987', '1987'), ('Florencio Campos', 'PSOE', 'PSOE', '1987', '1995'),
              ('Bartolomé González', 'PP', 'PP', '1995', '1999'), ('Manuel Peinado', 'PSOE', 'PSOE', '1999', '2003'),
              ('Bartolomé González', 'PP', 'PP', '2003', '2012'), ('Javier Bello', 'PP', 'PP', '2012', '2015'),
              ('Javier Rodríguez Palacios', 'PSOE', 'PSOE', '2015', '2023'), ('Judith Piquet', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(AHE_WIKI, 'Wikipedia, alcaldes de Alcalá de Henares')]),
    fuentes=[(AHE_WIKI, 'Wikipedia, anexo de alcaldes de Alcalá de Henares'), (AHE_23, 'The Objective, los nuevos alcaldes de la Comunidad de Madrid (19-6-2023)')],
    faq_alcalde='Judith Piquet (PP), alcaldesa desde 2023 con el apoyo de Vox. El PSOE fue la lista más votada y empató a 11 concejales con el PP.',
    titulo=lambda x: f'El PSOE ganó Alcalá de Henares por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna Piquet',
    entradilla=lambda x: (f'Javier Rodríguez Palacios sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y ganó en {_sec(x, "PSOE")} de las '
                          f'{x["C"]["secciones"]} secciones, pero el PP empató a 11 concejales y gobierna con Vox. En el 29N, el PP ganó en {_sec(x, "PP", "g26")}.'),
    tuit=lambda x: (f'Alcalá de Henares, mayo de 2023: el PSOE gana por {_n(x, x["C"]["m23_dif_votos"])} votos. Gobierna Judith Piquet (PP), con Vox.\n\n'
                    'Tres veces desde 1979 no gobernó la lista más votada. El mapa:'),
)

# ---------------------------------------------------------------------------------------------------------- LEGANÉS
LEG_WIKI = 'https://es.wikipedia.org/wiki/Legan%C3%A9s'
LEG_23 = 'https://vivirediciones.es/?p=347695'
LEG_26 = 'https://noticiasparamunicipios.com/municipios-madrid/noticias-leganes/recuenco-descarta-presupuestos-leganes-2027'
ciudad_generica(
    '28074', slug='leganes-municipales-23m', encuestas='leganes', lugar='Leganés',
    alias={'MM-VQ LEGANÉS': 'MM', 'MAS MADRID-LEGANEMOS': 'MM'},
    nombres={'ULEG': 'ULEG', 'MM': 'Más Madrid', 'LEGANEMOS': 'Leganemos', 'PODEMOS-IU-AV': 'Podemos-IU', 'Podemos-IU': 'Podemos-IU'},
    lista_g1='la del PP de Miguel Ángel Recuenco',
    investidura=(f'El 17 de junio de 2023, {lk(LEG_23, "Miguel Ángel Recuenco (PP) fue elegido alcalde con los 9 votos de su grupo")}, como cabeza de la lista más votada: '
                 f'ningún candidato sumó 14 apoyos, porque los 3 concejales de ULEG votaron a su propio candidato. Hoy gobierna con ULEG, y {lk(LEG_26, "los presupuestos de 2026 salieron adelante")} '
                 'tras una cuestión de confianza, sin que la oposición presentara una moción de censura.'),
    h2_alcaldes='Del PSOE de 1979 a Recuenco',
    alcaldes_txt=[
        f'El PSOE gobernó Leganés de 1979 a 2007 con Ramón Espinar, Fernando Abad y José Luis Pérez Ráez, que siguió en 2003 aunque el PP sacó más votos. En 2007, '
        f'con el PP otra vez primero, Guadalupe Bragado (PP) fue alcaldesa 23 días: una moción de censura dio la alcaldía a Rafael Gómez Montoya (PSOE). Jesús Gómez (PP) '
        f'gobernó de 2011 a 2015 y Santiago Llorente (PSOE), de 2015 a 2023 ({lk(LEG_WIKI, "Wikipedia, Leganés")}).'],
    alcaldes=[('Ramón Espinar', 'PSOE', 'PSOE', '1979', '1983'), ('Fernando Abad', 'PSOE', 'PSOE', '1983', '1991'), ('José Luis Pérez Ráez', 'PSOE', 'PSOE', '1991', '2007'),
              ('Guadalupe Bragado', 'PP', 'PP', '2007', '2007'), ('Rafael Gómez Montoya', 'PSOE', 'PSOE', '2007', '2011'), ('Jesús Gómez', 'PP', 'PP', '2011', '2015'),
              ('Santiago Llorente', 'PSOE', 'PSOE', '2015', '2023'), ('Miguel Ángel Recuenco', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(LEG_WIKI, 'Wikipedia, Leganés'), (LEG_23, 'Vivir Ediciones (17-6-2023)')]),
    fuentes=[(LEG_WIKI, 'Wikipedia, Leganés (alcaldes desde 1979)'), (LEG_23, 'Vivir Ediciones, Recuenco, alcalde de Leganés tras una investidura sin acuerdos'),
             (LEG_26, 'Noticias para Municipios, los presupuestos de Leganés (11-12-2026)')],
    faq_alcalde='Miguel Ángel Recuenco (PP), alcalde desde 2023. Fue elegido como cabeza de la lista más votada, con 9 de 27 concejales, y gobierna con ULEG.',
    titulo=lambda x: f'Recuenco ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Leganés; en el 29N, el PSOE ganó en {_sec(x, "PSOE", "g26")}',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 27 concejales, y Miguel Ángel Recuenco es alcalde como cabeza de '
                          f'la lista más votada. Hasta 2023, el PP solo había gobernado Leganés de 2011 a 2015 y 23 días de 2007.'),
    tuit=lambda x: (f'Leganés, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\nLeganés, 29N: el PSOE gana en {_sec(x, "PSOE", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- GETAFE
GET_WIKI = 'https://es.wikipedia.org/wiki/Getafe'
GET_23 = 'https://vivirediciones.es/?p=347859'
ciudad_generica(
    '28065', slug='getafe-municipales-23m', encuestas='getafe', lugar='Getafe',
    alias={'AHORA GETAF': 'AHORA GETAFE'},
    nombres={'MMCCG': 'Más Madrid-Compromiso con Getafe', 'PODEMOS-IU-AV': 'Podemos-IU', 'PODEMOS-EQUO': 'Podemos-Equo', 'AHORA GETAFE': 'Ahora Getafe'},
    cortos={'MMCCG': 'Más Madrid', 'PODEMOS-IU-AV': 'Podemos-IU'},
    lista_g1='la del PSOE de Sara Hernández',
    investidura=(f'El PSOE y el PP empataron a 10 concejales. {lk(GET_23, "Sara Hernández siguió de alcaldesa con 15 de los 27 votos")}: los 10 del PSOE, '
                 'los 3 de Más Madrid-Compromiso con Getafe y los 2 de Podemos-IU, con los que gobierna.'),
    h2_alcaldes='Pedro Castro, 28 años de alcalde',
    alcaldes_txt=[
        f'Jesús Prieto (PSOE) fue el primer alcalde, de 1979 a 1983, y Pedro Castro (PSOE) gobernó de 1983 a 2011. Juan Soler-Espiauba (PP) fue alcalde de 2011 a 2015. '
        f'En 2015, con el PP como lista más votada, la alcaldía fue para Sara Hernández (PSOE) con los votos de la izquierda ({lk(GET_WIKI, "Wikipedia, Getafe")}).'],
    alcaldes=[('Jesús Prieto', 'PSOE', 'PSOE', '1979', '1983'), ('Pedro Castro', 'PSOE', 'PSOE', '1983', '2011'), ('Juan Soler-Espiauba', 'PP', 'PP', '2011', '2015'),
              ('Sara Hernández', 'PSOE', 'PSOE', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(GET_WIKI, 'Wikipedia, Getafe')]),
    fuentes=[(GET_WIKI, 'Wikipedia, Getafe (alcaldes desde 1979)'), (GET_23, 'Vivir Ediciones, Sara Hernández repite como alcaldesa de Getafe (junio de 2023)')],
    faq_alcalde='Sara Hernández (PSOE), alcaldesa desde 2015. En 2023 fue reelegida con 15 de 27 votos: PSOE, Más Madrid-Compromiso con Getafe y Podemos-IU.',
    titulo=lambda x: f'Sara Hernández ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Getafe; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y empató a 10 concejales con el PP, pero gobierna con Más Madrid y Podemos. '
                          f'En el 29N, el PP fue el más votado en Getafe.'),
    tuit=lambda x: (f'Getafe, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nGetafe, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------ FUENLABRADA
FUE_WIKI = 'https://es.wikipedia.org/wiki/Fuenlabrada'
ciudad_generica(
    '28058', slug='fuenlabrada-municipales-23m', encuestas='fuenlabrada', lugar='Fuenlabrada',
    alias={'MM-VQ FUENLABRADA': 'MM', 'MM-FUENLABR': 'MM'},
    nombres={'MM': 'Más Madrid', 'IU - PODEMOS - AV': 'IU-Podemos', 'PODEMOS-IU-GF': 'Podemos-IU-Ganar Fuenlabrada', 'GF': 'Ganar Fuenlabrada'},
    cortos={'IU - PODEMOS - AV': 'IU-Podemos', 'PODEMOS-IU-GF': 'Podemos-IU-GF'},
    lista_g1='la del PSOE de Javier Ayala',
    investidura=('Con 16 de los 27 concejales, el PSOE tiene mayoría absoluta, y Javier Ayala siguió de alcalde en junio de 2023 sin necesidad de los votos '
                 'de otros grupos.'),
    h2_alcaldes='Cuatro alcaldes, todos del PSOE',
    alcaldes_txt=[
        f'Todos los alcaldes de Fuenlabrada desde 1979 han sido del PSOE: Manuel de la Rocha, José Quintana, de 1983 a 2002; Manuel Robles, de 2002 a 2018, y '
        f'Javier Ayala, alcalde desde 2018 ({lk(FUE_WIKI, "Wikipedia, Fuenlabrada")}).'],
    alcaldes=[('Manuel de la Rocha', 'PSOE', 'PSOE', '1979', '1983'), ('José Quintana', 'PSOE', 'PSOE', '1983', '2002'), ('Manuel Robles', 'PSOE', 'PSOE', '2002', '2018'),
              ('Javier Ayala', 'PSOE', 'PSOE', '2018', 'en el cargo')],
    fuente_alcaldes=_fa([(FUE_WIKI, 'Wikipedia, Fuenlabrada')]),
    fuentes=[(FUE_WIKI, 'Wikipedia, Fuenlabrada (alcaldes desde 1979)')],
    faq_alcalde='Javier Ayala (PSOE), alcalde desde 2018. En 2023 el PSOE sacó mayoría absoluta, 16 de 27 concejales.',
    titulo=lambda x: f'El PSOE ganó en las {x["C"]["secciones"]} secciones de Fuenlabrada',
    entradilla=lambda x: (f'Javier Ayala sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 16 de 27 concejales. El PSOE ha ganado todas las municipales '
                          f'desde 1979. En el 29N, el PP ganó en {_sec(x, "PP", "g26")} de sus secciones.'),
    tuit=lambda x: (f'Fuenlabrada, mayo de 2023: el PSOE gana en las {x["C"]["secciones"]} secciones.\nFuenlabrada, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ---------------------------------------------------------------------------------------------------------- DONOSTIA
DON_WIKI = WIKI_ALC + 'San_Sebastián'
DON_25 = 'https://orain.eus/es/politica/2025/10/29/jon-insausti-investido-alcalde-donostiasan-sebastian/'
ciudad_generica(
    '20069', slug='donostia-municipales-23m', encuestas='donostia', lugar='Donostia-San Sebastián', corto_nombre='Donostia',
    nombres={'PSOE': 'PSE-EE', 'BILDU': 'EH Bildu', 'EA': 'EA', 'ELKARREKIN PODEMOS, EZKER ANITZA / IU, BERDEAK EQU': 'Elkarrekin Podemos'},
    cortos={'ELKARREKIN PODEMOS, EZKER ANITZA / IU, BERDEAK EQU': 'Elkarrekin'},
    hist_nombres={'PSOE': 'el PSE-EE'}, nom26={'PSOE': 'el PSE-EE'}, gen_nombres={'PSOE': 'el PSE-EE'},
    lista_g1='la del PNV de Eneko Goia',
    investidura=(f'Eneko Goia (PNV) siguió de alcalde en junio de 2023 y gobernó con el PSE-EE, que suma 5 concejales a los 9 del PNV: 14 de 27, la mayoría absoluta. '
                 f'En octubre de 2025 dejó el cargo y {lk(DON_25, "Jon Insausti (PNV) fue investido alcalde el 29 de octubre")}, con el PSE-EE como socio de gobierno.'),
    h2_alcaldes='Odón Elorza, de 1991 a 2011',
    alcaldes_txt=[
        f'Jesús María Alkain y Ramón Labayen (PNV) fueron los primeros alcaldes, y Xabier Albistur (EA), el tercero, de 1987 a 1991. Odón Elorza (PSE-EE) gobernó '
        f'de 1991 a 2011, aunque en 1991 la lista más votada fue la de EA y en 1995 la del PP. Juan Carlos Izagirre (Bildu) fue alcalde de 2011 a 2015, Eneko Goia (PNV) '
        f'de 2015 a 2025 y Jon Insausti (PNV) lo es desde 2025 ({lk(DON_WIKI, "anexo de alcaldes de San Sebastián")}).'],
    alcaldes=[('Jesús María Alkain', 'PNV', 'PNV', '1979', '1983'), ('Ramón Labayen', 'PNV', 'PNV', '1983', '1987'), ('Xabier Albistur', 'EA', 'EA', '1987', '1991'),
              ('Odón Elorza', 'PSE-EE', 'PSOE', '1991', '2011'), ('Juan Carlos Izagirre', 'Bildu', 'BILDU', '2011', '2015'), ('Eneko Goia', 'PNV', 'PNV', '2015', '2025'),
              ('Jon Insausti', 'PNV', 'PNV', '2025', 'en el cargo')],
    fuente_alcaldes=_fa([(DON_WIKI, 'Wikipedia, alcaldes de San Sebastián'), (DON_25, 'Orain (29-10-2025)')]),
    fuentes=[(DON_WIKI, 'Wikipedia, anexo de alcaldes de San Sebastián'), (DON_25, 'Orain, Jon Insausti, investido alcalde de Donostia (29-10-2025)')],
    faq_alcalde='Jon Insausti (PNV), alcalde desde octubre de 2025, cuando relevó a Eneko Goia. El PNV gobierna con el PSE-EE.',
    titulo=lambda x: f'El PNV ganó en {_sec(x, "PNV")} de las {x["C"]["secciones"]} secciones de Donostia y EH Bildu, en {_sec(x, "BILDU")}',
    entradilla=lambda x: (f'El PNV sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} %, por delante de EH Bildu ({x["p1"](x["C"]["m23_g2_pct"])} %), y gobierna con '
                          f'el PSE-EE. En el 29N, EH Bildu ganó en {_sec(x, "BILDU", "g26")} secciones y el PNV, en {_sec(x, "PNV", "g26")}.'),
    tuit=lambda x: (f'Donostia, mayo de 2023: el PNV gana en {_sec(x, "PNV")} de las {x["C"]["secciones"]} secciones y EH Bildu, en {_sec(x, "BILDU")}.\n'
                    f'Donostia, 29N: EH Bildu gana en {_sec(x, "BILDU", "g26")}; el PNV, en {_sec(x, "PNV", "g26")}.\n\nEl mapa:'),
)

# ---------------------------------------------------------------------------------------------------------- CASTELLÓ
CAS_WIKI = WIKI_ALC + 'Castellón_de_la_Plana'
CAS_23 = 'https://es.ara.cat/valencia/pp-vox-cierran-nuevo-acuerdo-gobierno-ahora-castellon-plana_1_4770468.html'
ciudad_generica(
    '12040', slug='castello-municipales-23m', encuestas='castellon', lugar='Castelló de la Plana', corto_nombre='Castelló',
    alias={'COMPROMÍS M': 'COMPROMÍS', 'CASTELLO-EN': 'CASTELLÓ EN MOVIMENT'},
    nombres={'ACORD PER GUANYAR': 'Compromís', 'COMPROMÍS': 'Compromís', 'PODEM-EUPV:UNIDAS': 'Podem-EUPV', 'SOM CS': 'Som Castelló',
             'CASTELLÓ EN MOVIMENT': 'Castelló en Moviment', 'Podemos-CSe': 'Podemos'},
    cortos={'ACORD PER GUANYAR': 'Compromís', 'PODEM-EUPV:UNIDAS': 'Podem-EUPV'},
    lista_g1='la del PP de Begoña Carrasco',
    investidura=(f'Begoña Carrasco (PP) es alcaldesa desde junio de 2023. Con 11 de los 27 concejales necesitaba a los 4 de Vox, y en agosto de 2023 '
                 f'{lk(CAS_23, "el PP y Vox cerraron un acuerdo de gobierno")}: Vox entró con dos tenencias de alcaldía.'),
    h2_alcaldes='Del PSOE de 1979 a Carrasco',
    alcaldes_txt=[
        f'El PSOE gobernó Castelló de 1979 a 1991 con Antonio Tirado y Daniel Gozalbo. El PP, de 1991 a 2015, con José Luis Gimeno, Alberto Fabra y Alfonso Bataller. '
        f'En 2015, con el PP como lista más votada, la alcaldía fue para Amparo Marco (PSOE), alcaldesa hasta 2023 ({lk(CAS_WIKI, "anexo de alcaldes de Castellón de la Plana")}).'],
    alcaldes=[('Antonio Tirado', 'PSOE', 'PSOE', '1979', '1987'), ('Daniel Gozalbo', 'PSOE', 'PSOE', '1987', '1991'), ('José Luis Gimeno', 'PP', 'PP', '1991', '2005'),
              ('Alberto Fabra', 'PP', 'PP', '2005', '2011'), ('Alfonso Bataller', 'PP', 'PP', '2011', '2015'), ('Amparo Marco', 'PSOE', 'PSOE', '2015', '2023'),
              ('Begoña Carrasco', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(CAS_WIKI, 'Wikipedia, alcaldes de Castellón de la Plana')]),
    fuentes=[(CAS_WIKI, 'Wikipedia, anexo de alcaldes de Castellón de la Plana'), (CAS_23, 'Ara, el PP y Vox cierran un acuerdo de gobierno en Castelló (1-8-2023)')],
    faq_alcalde='Begoña Carrasco (PP), alcaldesa desde 2023. El PP fue la lista más votada, con 11 de 27 concejales, y en agosto de 2023 pactó el gobierno con Vox.',
    titulo=lambda x: f'Carrasco ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Castelló',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 27 concejales, y gobierna con Vox. En 2019 había ganado el PSOE, '
                          f'que en 2015 llegó a la alcaldía sin ser la lista más votada.'),
    tuit=lambda x: (f'Castelló, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones. En 2019 había ganado el PSOE.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ------------------------------------------------------------------------------------------------------------ BURGOS
BUR_WIKI = 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Burgos'
BUR_23 = 'https://theobjective.com/espana/politica/2023-06-15/pp-alcaldia-burgos-vox-vicealcaldia/'
BUR_24 = 'https://www.eldiario.es/castilla-y-leon/provincias/burgos/alcaldesa-burgos-pierde-cuestion-confianza-comprobar-gobernar-minoria_1_11858465.html'
ciudad_generica(
    '09059', slug='burgos-municipales-23m', encuestas='burgos', lugar='Burgos',
    alias={'IMAGINA BUR': 'IMAGINA BURGOS', 'IB': 'IMAGINA BURGOS'},
    nombres={'SI': 'Solución Independiente', 'PODEMOS-IU-AV': 'Podemos-IU', 'DCD': 'Democracia Castellana', 'VB': 'Vía Burgalesa', 'IMAGINA BURGOS': 'Imagina Burgos',
             'AB': 'Alternativa Burgalesa', 'TC-PNC': 'Tierra Comunera'},
    hist_nombres={'SI': 'Solución Independiente'}, record_nombre='la Coalición Popular de José María Peña',
    lista_g1='la del PSOE de Daniel de la Rosa',
    investidura=(f'El PSOE fue la lista más votada, con 12 concejales, pero el 17 de junio de 2023 Cristina Ayala (PP) fue elegida alcaldesa con los 11 del PP '
                 f'y {lk(BUR_23, "los 4 de Vox, que entró en el gobierno")}. En noviembre de 2024, Vox votó contra los presupuestos y Ayala '
                 f'{lk(BUR_24, "perdió la cuestión de confianza por 16 votos a 11")}; gobierna en minoría.'),
    h2_alcaldes='Dos veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'José María Peña fue alcalde de 1979 a 1992 con tres siglas: UCD, Coalición Popular y Solución Independiente. Le sucedió Valentín Niño (PP). En 1999, con '
        f'el PP como lista más votada, la alcaldía fue para Ángel Olivares (PSOE). Juan Carlos Aparicio y Javier Lacalle (PP) gobernaron de 2003 a 2019, y Daniel de '
        f'la Rosa (PSOE), de 2019 a 2023 ({lk(BUR_WIKI, "Wikipedia, Ayuntamiento de Burgos")}).'],
    alcaldes=[('José María Peña', 'UCD', 'UCD', '1979', '1983'), ('José María Peña', 'Coalición Popular', 'PP', '1983', '1987'),
              ('José María Peña', 'Solución Independiente', 'SI', '1987', '1992'), ('Valentín Niño', 'PP', 'PP', '1992', '1999'),
              ('Ángel Olivares', 'PSOE', 'PSOE', '1999', '2003'), ('Juan Carlos Aparicio', 'PP', 'PP', '2003', '2011'), ('Javier Lacalle', 'PP', 'PP', '2011', '2019'),
              ('Daniel de la Rosa', 'PSOE', 'PSOE', '2019', '2023'), ('Cristina Ayala', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(BUR_WIKI, 'Wikipedia, Ayuntamiento de Burgos')]),
    fuentes=[(BUR_WIKI, 'Wikipedia, Ayuntamiento de Burgos (alcaldes desde 1979)'), (BUR_23, 'The Objective, el PP se queda la alcaldía de Burgos y Vox la vicealcaldía (15-6-2023)'),
             (BUR_24, 'elDiario.es, la alcaldesa de Burgos pierde la cuestión de confianza (noviembre de 2024)')],
    faq_alcalde='Cristina Ayala (PP), alcaldesa desde 2023. El PSOE fue la lista más votada; Ayala fue elegida con Vox, que salió del gobierno en 2024.',
    titulo=lambda x: f'El PSOE ganó Burgos por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna Ayala',
    entradilla=lambda x: (f'Daniel de la Rosa sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} '
                          f'secciones, pero la alcaldía fue para Cristina Ayala (PP), con Vox. En el 29N, el PP ganó en {_sec(x, "PP", "g26")}.'),
    tuit=lambda x: (f'Burgos, mayo de 2023: el PSOE gana por {_n(x, x["C"]["m23_dif_votos"])} votos. Gobierna Cristina Ayala (PP), hoy en minoría.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ---------------------------------------------------------------------------------------------------------- ALCORCÓN
ACN_WIKI = 'https://es.wikipedia.org/wiki/Alcorc%C3%B3n'
ACN_23 = 'https://vivirediciones.es/?p=347698'
ciudad_generica(
    '28007', slug='alcorcon-municipales-23m', encuestas='alcorcon', lugar='Alcorcón',
    alias={'G. Alcorcón': 'G. ALCORCÓN', 'GANAR ALCOR': 'G. ALCORCÓN', 'MM-ALCORCÓN': 'MM', 'MM-VQ ALCORCÓN': 'MM'},
    nombres={'G. ALCORCÓN': 'Ganar Alcorcón', 'MM': 'Más Madrid'},
    cortos={'G. ALCORCÓN': 'Ganar Alcorcón'},
    colores={'G. ALCORCÓN': '#7b3fa0'},
    lista_g1='la del PP',
    investidura=(f'El PP fue la lista más votada, con 11 concejales, pero la izquierda sumó 14 de 27. El 17 de junio de 2023, {lk(ACN_23, "Candelaria Testa (PSOE) fue elegida alcaldesa")} '
                 'con los 8 concejales del PSOE, los 4 de Ganar Alcorcón y los 2 de Más Madrid.'),
    h2_alcaldes='Dos veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'El PSOE gobernó Alcorcón de 1979 a 1999 con José Aranda y Jesús Salvador Bedmar, que siguió en 1995 aunque el PP fue la lista más votada. Joaquín Vilumbrales '
        f'y Pablo Zúñiga (PP) gobernaron de 1999 a 2003; Enrique Cascallana (PSOE), de 2003 a 2011; David Pérez (PP), de 2011 a 2019, y Natalia de Andrés (PSOE), '
        f'de 2019 a 2023 ({lk(ACN_WIKI, "Wikipedia, Alcorcón")}).'],
    alcaldes=[('José Aranda', 'PSOE', 'PSOE', '1979', '1991'), ('Jesús Salvador Bedmar', 'PSOE', 'PSOE', '1991', '1999'), ('Joaquín Vilumbrales', 'PP', 'PP', '1999', '1999'),
              ('Pablo Zúñiga', 'PP', 'PP', '1999', '2003'), ('Enrique Cascallana', 'PSOE', 'PSOE', '2003', '2011'), ('David Pérez', 'PP', 'PP', '2011', '2019'),
              ('Natalia de Andrés', 'PSOE', 'PSOE', '2019', '2023'), ('Candelaria Testa', 'PSOE', 'PSOE', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(ACN_WIKI, 'Wikipedia, Alcorcón')]),
    fuentes=[(ACN_WIKI, 'Wikipedia, Alcorcón (alcaldes desde 1979)'), (ACN_23, 'Vivir Ediciones, Candelaria Testa, alcaldesa de Alcorcón (17-6-2023)')],
    faq_alcalde='Candelaria Testa (PSOE), alcaldesa desde 2023, con Ganar Alcorcón y Más Madrid. El PP fue la lista más votada, con 11 de 27 concejales.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Alcorcón y gobierna el PSOE',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 27 concejales; el PSOE, el {x["p1"](x["C"]["m23_PSOE_pct"])} % y 8. '
                          f'Candelaria Testa es alcaldesa con Ganar Alcorcón y Más Madrid.'),
    tuit=lambda x: (f'Alcorcón, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones. La alcaldía es para el PSOE, con Ganar Alcorcón y Más Madrid.\n\n'
                    'El mapa, sección a sección:'),
)

# --------------------------------------------------------------------------------------------------------- SANTANDER
SAN_WIKI = 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Santander'
ciudad_generica(
    '39075', slug='santander-municipales-23m', encuestas='santander', lugar='Santander',
    alias={'P.R.C.': 'PRC'},
    nombres={'PRC': 'PRC', 'IU-PODEMOS': 'IU-Podemos', 'UPCA': 'UPCA', 'UxS (IU PODEMOS SSP EQUO)': 'Unidas por Santander', 'GANEMOS': 'Ganemos'},
    cortos={'UxS (IU PODEMOS SSP EQUO)': 'UxS'},
    hist_nombres={'UPCA': 'la UPCA de Juan Hormaechea'},
    colores={'PRC': '#a8c43c'},
    lista_g1='la del PP de Gema Igual',
    investidura=('Con 14 de los 27 concejales, el PP tiene mayoría absoluta, y Gema Igual siguió de alcaldesa en junio de 2023 sin necesidad de los votos '
                 'de otros grupos.'),
    h2_alcaldes='Del UCD de Hormaechea al PP',
    alcaldes_txt=[
        f'Juan Hormaechea fue alcalde de 1979 a 1987, primero por UCD y después por Alianza Popular. Desde entonces todos los alcaldes han sido del PP: Manuel Huerta, '
        f'que en 1991 siguió en el cargo aunque la lista más votada fue la del PSOE; Gonzalo Piñeiro, Íñigo de la Serna y Gema Igual, alcaldesa desde 2016 '
        f'({lk(SAN_WIKI, "Wikipedia, Ayuntamiento de Santander")}).'],
    alcaldes=[('Juan Hormaechea', 'UCD', 'UCD', '1979', '1983'), ('Juan Hormaechea', 'Alianza Popular', 'PP', '1983', '1987'),
              ('Manuel Huerta', 'AP y PP', 'PP', '1987', '1995'), ('Gonzalo Piñeiro', 'PP', 'PP', '1995', '2007'), ('Íñigo de la Serna', 'PP', 'PP', '2007', '2016'),
              ('Gema Igual', 'PP', 'PP', '2016', 'en el cargo')],
    fuente_alcaldes=_fa([(SAN_WIKI, 'Wikipedia, Ayuntamiento de Santander')]),
    fuentes=[(SAN_WIKI, 'Wikipedia, Ayuntamiento de Santander (alcaldes desde 1979)')],
    faq_alcalde='Gema Igual (PP), alcaldesa desde 2016. En 2023 el PP sacó mayoría absoluta, 14 de 27 concejales.',
    titulo=lambda x: f'Gema Igual ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Santander',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 27 concejales, la mayoría absoluta. Todos los alcaldes de '
                          f'Santander desde 1983 han sido de AP o del PP.'),
    tuit=lambda x: (f'Santander, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y saca mayoría absoluta.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ---------------------------------------------------------------------------------------------------------- ALBACETE
ABC_WIKI = WIKI_ALC + 'Albacete'
ABC_23 = 'https://www.eldiario.es/castilla-la-mancha/politica/manuel-serrano-alcalde-albacete_1_10303200.html'
ciudad_generica(
    '02003', slug='albacete-municipales-23m', encuestas='albacete', lugar='Albacete',
    alias={'Podemos-IU-Equo-MAC': 'PODEMOS-IU'},
    nombres={'UNIDAS - PODEMOS - IU': 'Unidas Podemos-IU', 'PODEMOS-IU': 'Podemos-IU', 'GANEMOS': 'Ganemos', 'UCIN': 'UCIN', 'PRM': 'PRM'},
    cortos={'UNIDAS - PODEMOS - IU': 'Podemos-IU'},
    lista_g1='la del PP de Manuel Serrano',
    investidura=(f'El 17 de junio de 2023, {lk(ABC_23, "Manuel Serrano (PP) fue proclamado alcalde con los 12 votos de su grupo")}, como cabeza de la lista más '
                 'votada: ningún candidato sumó 14. Gobierna en minoría.'),
    h2_alcaldes='Dos veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'En 1979 la UCD fue la lista más votada y la alcaldía fue para Salvador Jiménez (PSOE), con el PCE. El PSOE gobernó hasta 1995 con José Jerez Colino y Carmina '
        f'Belmonte; Juan Garrido (PP), de 1995 a 1999; Manuel Pérez Castell y Carmen Oliver (PSOE), de 1999 a 2011, y Carmen Bayod, Javier Cuenca y Manuel Serrano (PP), '
        f'de 2011 a 2019. En 2019, con el PSOE como lista más votada, Vicente Casañ (Ciudadanos) fue alcalde con un pacto de relevo, y en 2021 le sucedió Emilio Sáez '
        f'(PSOE) ({lk(ABC_WIKI, "anexo de alcaldes de Albacete")}).'],
    alcaldes=[('Salvador Jiménez', 'PSOE', 'PSOE', '1979', '1983'), ('José Jerez Colino', 'PSOE', 'PSOE', '1983', '1991'), ('Carmina Belmonte', 'PSOE', 'PSOE', '1991', '1995'),
              ('Juan Garrido', 'PP', 'PP', '1995', '1999'), ('Manuel Pérez Castell', 'PSOE', 'PSOE', '1999', '2008'), ('Carmen Oliver', 'PSOE', 'PSOE', '2008', '2011'),
              ('Carmen Bayod', 'PP', 'PP', '2011', '2015'), ('Javier Cuenca', 'PP', 'PP', '2015', '2017'), ('Manuel Serrano', 'PP', 'PP', '2017', '2019'),
              ('Vicente Casañ', 'Ciudadanos', 'CS', '2019', '2021'), ('Emilio Sáez', 'PSOE', 'PSOE', '2021', '2023'), ('Manuel Serrano', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(ABC_WIKI, 'Wikipedia, alcaldes de Albacete'), (ABC_23, 'elDiario.es (17-6-2023)')]),
    fuentes=[(ABC_WIKI, 'Wikipedia, anexo de alcaldes de Albacete'), (ABC_23, 'elDiario.es, Manuel Serrano es proclamado alcalde de Albacete en minoría (17-6-2023)')],
    faq_alcalde='Manuel Serrano (PP), alcalde desde 2023 y antes de 2017 a 2019. Fue proclamado como cabeza de la lista más votada, con 12 de 27 concejales, y gobierna en minoría.',
    titulo=lambda x: f'Serrano ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Albacete; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 12 de 27 concejales, y Manuel Serrano gobierna en minoría. En 2019 ganó '
                          f'el PSOE y gobernaron Ciudadanos y el PSOE, con alcaldía por turnos.'),
    tuit=lambda x: (f'Albacete, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\nAlbacete, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ===== TANDA 5 (de la 41 a la 50)

# --------------------------------------------------------------------------------------------------------- LA LAGUNA
LAG_WIKI = 'https://es.wikipedia.org/wiki/San_Crist%C3%B3bal_de_La_Laguna'
LAG_23 = 'https://www.eldiario.es/canariasahora/tenerifeahora/la_laguna/cc-regresa-ayuntamiento-laguna-mano-psoe-pedro-sanchez_1_10785854.html'
ciudad_generica(
    '38023', slug='la-laguna-municipales-23m', encuestas='la-laguna', lugar='San Cristóbal de La Laguna', corto_nombre='La Laguna',
    alias={'CCa-PNC': 'CC', 'UNID@S SE P': 'USP'},
    nombres={'CC': 'Coalición Canaria', 'USP': 'Unidas Se Puede', 'DVC': 'Drago Verdes Canarias', 'NC-FAC': 'NC-FAC', 'Podemos-SSP-IU-EQUO': 'Podemos-Sí Se Puede',
             'AVANTE LA LAGUNA': 'Avante La Laguna', 'XTF-NC': 'XTF-NC'},
    cortos={'CC': 'CC', 'DVC': 'Drago', 'USP': 'Unidas Se Puede'},
    hist_nombres={'CC': 'ATI y Coalición Canaria'}, record_nombre='el PSOE de Pedro González',
    lista_g1='la del PSOE de Luis Yeray Gutiérrez',
    investidura=(f'Luis Yeray Gutiérrez (PSOE) siguió de alcalde en junio de 2023 y gobernó en minoría hasta que, en diciembre, '
                 f'{lk(LAG_23, "Coalición Canaria entró en su gobierno")}: el PSOE tiene 10 concejales y CC, 8.'),
    h2_alcaldes='Cuatro veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'Pedro González (PSOE) fue alcalde de 1979 a 1987, aunque en 1979 la lista más votada fue la de UCD. Elfidio Alonso (ATI) gobernó de 1987 a 1991; '
        f'en 1991, con ATI otra vez primera, la alcaldía fue para José Segura (PSOE), y Alonso volvió en 1993. Ana Oramas (CC) fue alcaldesa de 1999 a 2008, '
        f'aunque en 1999 el PSOE sacó más votos, y le siguieron Fernando Clavijo y José Alberto Díaz (CC). En 2019, con CC como lista más votada, la alcaldía fue '
        f'para Luis Yeray Gutiérrez (PSOE) ({lk(LAG_WIKI, "Wikipedia, San Cristóbal de La Laguna")}).'],
    alcaldes=[('Pedro González', 'PSOE', 'PSOE', '1979', '1987'), ('Elfidio Alonso', 'ATI', 'CC', '1987', '1991'), ('José Segura', 'PSOE', 'PSOE', '1991', '1993'),
              ('Elfidio Alonso', 'ATI-CC', 'CC', '1993', '1999'), ('Ana Oramas', 'CC', 'CC', '1999', '2008'), ('Fernando Clavijo', 'CC', 'CC', '2008', '2015'),
              ('José Alberto Díaz', 'CC', 'CC', '2015', '2019'), ('Luis Yeray Gutiérrez', 'PSOE', 'PSOE', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(LAG_WIKI, 'Wikipedia, San Cristóbal de La Laguna')]),
    fuentes=[(LAG_WIKI, 'Wikipedia, San Cristóbal de La Laguna (alcaldes desde 1979)'), (LAG_23, 'elDiario.es, CC regresa al Ayuntamiento de La Laguna de la mano del PSOE (21-12-2023)')],
    faq_alcalde='Luis Yeray Gutiérrez (PSOE), alcalde desde 2019. En 2023 el PSOE fue la lista más votada, con 10 de 27 concejales, y desde diciembre de 2023 gobierna con Coalición Canaria.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de La Laguna',
    entradilla=lambda x: (f'Luis Yeray Gutiérrez sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 10 de 27 concejales, y gobierna con Coalición Canaria. '
                          f'Es la primera vez desde 1983 que el PSOE es la lista más votada en las municipales y gobierna.'),
    tuit=lambda x: (f'La Laguna, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n\n'
                    'Cuatro veces desde 1979 no gobernó la lista más votada. El mapa, sección a sección:'),
)

# ---------------------------------------------------------------------------------------------------------- MARBELLA
MAR_WIKI = 'https://es.wikipedia.org/wiki/Marbella'
ciudad_generica(
    '29069', slug='marbella-municipales-23m', encuestas='marbella', lugar='Marbella',
    alias={'O.S.P.': 'OSP'},
    nombres={'OSP': 'Opción Sampedreña', 'GIL': 'GIL', 'IMPULSA CIUDAD': 'Impulsa Ciudad', 'CON ANDALUCÍA': 'Con Andalucía', 'POR MI PUEBLO': 'Por mi Pueblo',
             'CSSPTT': 'Costa del Sol Sí Puede', 'IU ANDALUCIA': 'IU'},
    cortos={'OSP': 'OSP'},
    hist_nombres={'GIL': 'el GIL de Jesús Gil'},
    colores={'OSP': '#1b7f3b', 'GIL': '#e0a400'},
    lista_g1='la del PP de Ángeles Muñoz',
    investidura=('Con 14 de los 27 concejales, el PP tiene mayoría absoluta, y Ángeles Muñoz siguió de alcaldesa en junio de 2023 sin necesidad de los votos '
                 'de otros grupos.'),
    h2_alcaldes='Del GIL a la comisión gestora y a Ángeles Muñoz',
    alcaldes_txt=[
        f'El PSOE gobernó Marbella de 1979 a 1991. Jesús Gil (GIL) fue alcalde de 1991 a 2002, cuando fue inhabilitado; le siguieron Julián Muñoz, Marisol Yagüe '
        f'y Tomás Reñones, del GIL, hasta que en 2006 el Gobierno disolvió el Ayuntamiento y nombró una comisión gestora. Ángeles Muñoz (PP) ganó en 2007. En 2015, '
        f'con el PP como lista más votada, la alcaldía fue para José Bernal (PSOE), y en 2017 Muñoz la recuperó con una moción de censura apoyada por Opción Sampedreña '
        f'({lk(MAR_WIKI, "Wikipedia, Marbella")}).'],
    alcaldes=[('Alfonso Cañas', 'PSOE', 'PSOE', '1979', '1983'), ('José Luis Rodríguez', 'PSOE', 'PSOE', '1983', '1987'), ('Alfonso Cañas', 'PSOE', 'PSOE', '1987', '1989'),
              ('Francisco Parra', 'PSOE', 'PSOE', '1989', '1991'), ('Jesús Gil', 'GIL', 'GIL', '1991', '2002'), ('Julián Muñoz', 'GIL', 'GIL', '2002', '2003'),
              ('Marisol Yagüe', 'GIL', 'GIL', '2003', '2006'), ('Tomás Reñones', 'GIL', 'GIL', '2006', '2006'), ('Diego Martín Reyes', 'comisión gestora', 'LOCAL', '2006', '2007'),
              ('Ángeles Muñoz', 'PP', 'PP', '2007', '2015'), ('José Bernal', 'PSOE', 'PSOE', '2015', '2017'), ('Ángeles Muñoz', 'PP', 'PP', '2017', 'en el cargo')],
    fuente_alcaldes=_fa([(MAR_WIKI, 'Wikipedia, Marbella')]),
    fuentes=[(MAR_WIKI, 'Wikipedia, Marbella (alcaldes desde 1979)')],
    faq_alcalde='Ángeles Muñoz (PP), alcaldesa de 2007 a 2015 y desde 2017. En 2023 el PP sacó mayoría absoluta, 14 de 27 concejales.',
    titulo=lambda x: f'Ángeles Muñoz ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Marbella; Opción Sampedreña, en {_sec(x, "OSP")}',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 27 concejales, la mayoría absoluta. Opción Sampedreña, el partido '
                          f'local de San Pedro Alcántara, fue la lista más votada en {_sec(x, "OSP")} secciones.'),
    tuit=lambda x: (f'Marbella, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y Opción Sampedreña, en {_sec(x, "OSP")}.\n\n'
                    'Del GIL a Ángeles Muñoz: el mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ----------------------------------------------------------------------------------------------------------- LOGROÑO
LOG_WIKI = 'https://es.wikipedia.org/wiki/Logro%C3%B1o'
ciudad_generica(
    '26089', slug='logrono-municipales-23m', encuestas='logrono', lugar='Logroño',
    alias={'CAMBIA LOGR': 'CAMBIA LOGROÑO', 'PR': 'PR+', 'PR+E': 'PR+'},
    nombres={'PODEMOS-IZQUIERDA UNIDA (PODEMOS-I.U.)': 'Podemos-IU', 'PR+': 'Partido Riojano', 'PLRI': 'Por La Rioja', 'CAMBIA LOGROÑO': 'Cambia Logroño',
             'PODEMOS-IU-EQUO': 'Podemos-IU-Equo'},
    cortos={'PODEMOS-IZQUIERDA UNIDA (PODEMOS-I.U.)': 'Podemos-IU', 'PR+': 'PR+'},
    lista_g1='la del PP de Conrado Escobar',
    investidura=('Con 14 de los 27 concejales, el PP tiene mayoría absoluta, y Conrado Escobar fue elegido alcalde en junio de 2023 sin necesidad de los votos '
                 'de otros grupos. Sustituyó al socialista Pablo Hermoso de Mendoza.'),
    h2_alcaldes='Dos veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'Miguel Ángel Marín (UCD) fue el primer alcalde, de 1979 a 1983. Manuel Sainz Ochoa (PSOE) gobernó de 1983 a 1995, aunque en 1991 el PP sacó más votos. '
        f'José Luis Bermejo y Julio Revuelta (PP) fueron alcaldes de 1995 a 2007. En 2007, con el PP otra vez primero, la alcaldía fue para Tomás Santos (PSOE), '
        f'con el Partido Riojano. Concepción Gamarra (PP) gobernó de 2011 a 2019 y Pablo Hermoso de Mendoza (PSOE), de 2019 a 2023 ({lk(LOG_WIKI, "Wikipedia, Logroño")}).'],
    alcaldes=[('Miguel Ángel Marín', 'UCD', 'UCD', '1979', '1983'), ('Manuel Sainz Ochoa', 'PSOE', 'PSOE', '1983', '1995'), ('José Luis Bermejo', 'PP', 'PP', '1995', '1999'),
              ('Julio Revuelta', 'PP', 'PP', '1999', '2007'), ('Tomás Santos', 'PSOE', 'PSOE', '2007', '2011'), ('Concepción Gamarra', 'PP', 'PP', '2011', '2019'),
              ('Pablo Hermoso de Mendoza', 'PSOE', 'PSOE', '2019', '2023'), ('Conrado Escobar', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(LOG_WIKI, 'Wikipedia, Logroño')]),
    fuentes=[(LOG_WIKI, 'Wikipedia, Logroño (alcaldes desde 1979)')],
    faq_alcalde='Conrado Escobar (PP), alcalde desde 2023. El PP sacó mayoría absoluta, 14 de 27 concejales.',
    titulo=lambda x: f'Escobar ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Logroño; en el 29N, el PSOE ganó en {_sec(x, "PSOE", "g26")}',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 27 concejales, la mayoría absoluta, y recuperó la alcaldía. '
                          f'En el 29N, el PSOE ganó en más secciones que el PP: {_sec(x, "PSOE", "g26")} contra {_sec(x, "PP", "g26")}.'),
    tuit=lambda x: (f'Logroño, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\nLogroño, 29N: el PSOE gana en {_sec(x, "PSOE", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- BADAJOZ
BAD_WIKI = WIKI_ALC + 'Badajoz'
BAD_19 = 'https://www.eldiario.es/extremadura/vox-badajoz-gragera-cs-fragoso_1_1451378.html'
ciudad_generica(
    '06015', slug='badajoz-municipales-23m', encuestas='badajoz', lugar='Badajoz',
    alias={'RecuperarBa': 'RECUPERAR BADAJOZ', 'ganemos-IU-': 'IU'},
    nombres={'PODEMOS-IU-AV -UNIDAS': 'Unidas Podemos', 'J.U.E.X.': 'Juntos por Extremadura', 'BADAJOZ ADELANTE': 'Badajoz Adelante',
             'BADAJOZ 5 ESTRELLAS': 'Badajoz 5 Estrellas', 'RECUPERAR BADAJOZ': 'Recuperar Badajoz', 'PODEMOS-IU-EQUO': 'Podemos-IU-Equo', 'BA': 'Badajoz Adelante'},
    cortos={'PODEMOS-IU-AV -UNIDAS': 'Podemos', 'J.U.E.X.': 'JUEX'},
    lista_g1='la del PP de Ignacio Gragera',
    investidura=('Con 14 de los 27 concejales, el PP tiene mayoría absoluta, y Ignacio Gragera siguió de alcalde en junio de 2023 sin necesidad de los votos '
                 'de otros grupos.'),
    h2_alcaldes='Gragera, de Ciudadanos al PP',
    alcaldes_txt=[
        f'Luis Movilla (UCD) fue el primer alcalde de la democracia. El PSOE gobernó de 1983 a 1995 con Manuel Rojas y Gabriel Montesinos, y el PP desde 1995, con '
        f'Miguel Ángel Celdrán y Francisco Javier Fragoso. En 2019, con el PSOE como lista más votada, {lk(BAD_19, "el PP y Ciudadanos pactaron repartirse la alcaldía")}: '
        f'Fragoso, dos años, e Ignacio Gragera (Ciudadanos), desde 2021. Gragera se pasó al PP y encabezó su lista en 2023 ({lk(BAD_WIKI, "anexo de alcaldes de Badajoz")}).'],
    alcaldes=[('Luis Movilla', 'UCD', 'UCD', '1979', '1983'), ('Manuel Rojas', 'PSOE', 'PSOE', '1983', '1991'), ('Gabriel Montesinos', 'PSOE', 'PSOE', '1991', '1995'),
              ('Miguel Ángel Celdrán', 'PP', 'PP', '1995', '2013'), ('Francisco Javier Fragoso', 'PP', 'PP', '2013', '2021'),
              ('Ignacio Gragera', 'Ciudadanos y PP', 'PP', '2021', 'en el cargo')],
    fuente_alcaldes=_fa([(BAD_WIKI, 'Wikipedia, alcaldes de Badajoz')]),
    fuentes=[(BAD_WIKI, 'Wikipedia, anexo de alcaldes de Badajoz'), (BAD_19, 'elDiario.es, el pacto de PP y Ciudadanos en Badajoz (2019)')],
    faq_alcalde='Ignacio Gragera, alcalde desde 2021, primero por Ciudadanos y después por el PP. En 2023 el PP sacó mayoría absoluta, 14 de 27 concejales.',
    titulo=lambda x: f'Gragera ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Badajoz',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 27 concejales, la mayoría absoluta. En 2019 había ganado el PSOE, '
                          f'y gobernaron el PP y Ciudadanos.'),
    tuit=lambda x: (f'Badajoz, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y saca mayoría absoluta. En 2019 había ganado el PSOE.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ------------------------------------------------------------------------------------------------------------- LLEIDA
LLE_WIKI = 'https://es.wikipedia.org/wiki/L%C3%A9rida'
LLE_23 = 'https://naciodigital.cat/politica/dos-anys-del-28-m-com-estan-les-principals-ciutats-del-pais.html'
ciudad_generica(
    '25120', slug='lleida-municipales-23m',
    actualizado='2026-12-12 12:45',
    correcciones='12-12-2026: la tabla de las municipales anteriores a 2019 rotulaba como «Junts» los resultados de CiU. Ahora dice CiU. Las cifras no cambian.', encuestas='lleida', lugar='Lleida',
    alias={'Comudelleid': 'COMÚDELLEIDA-C'},
    nombres={'PSOE': 'PSC', 'JUNTS': 'Junts', 'COMÚDELLEIDA-C': 'Comú de Lleida', 'ARA PL': 'Activem Lleida', 'CUP': 'CUP', 'CRIDA-CUP': 'Crida-CUP', 'VALENTS': 'Valents',
             'PSUC': 'PSUC', 'IND-2 25120': 'Independientes'},
    cortos={'COMÚDELLEIDA-C': 'Comú'},
    hist_nombres={'PSOE': 'el PSC', 'JUNTS': 'CiU y Junts'}, gen_nombres={'PSOE': 'el PSC', 'SUMAR': 'En Comú Podem'}, nom26={'PSOE': 'el PSC'},
    lista_g1='la del PSC de Fèlix Larrosa',
    investidura=(f'Fèlix Larrosa (PSC) volvió a la alcaldía en junio de 2023, con 9 de los 27 concejales, cuatro años después de que la ganara ERC '
                 f'({lk(LLE_23, "Nació Digital")}).'),
    h2_alcaldes='Los socialistas, salvo de 1987 a 1989 y de 2019 a 2023',
    alcaldes_txt=[
        f'Antoni Siurana (PSC) fue alcalde de 1979 a 1987 y de 1989 a 2004. En 1987, con el PSC como lista más votada, la alcaldía fue para Manel Oronich (CiU), '
        f'hasta una moción de censura en 1989. Àngel Ros (PSC) gobernó de 2004 a 2018 y le sucedió Fèlix Larrosa. En 2019 ganó ERC y Miquel Pueyo fue alcalde '
        f'hasta 2023 ({lk(LLE_WIKI, "Wikipedia, Lérida")}).'],
    alcaldes=[('Antoni Siurana', 'PSC', 'PSOE', '1979', '1987'), ('Manel Oronich', 'CiU', 'JUNTS', '1987', '1989'), ('Antoni Siurana', 'PSC', 'PSOE', '1989', '2004'),
              ('Àngel Ros', 'PSC', 'PSOE', '2004', '2018'), ('Fèlix Larrosa', 'PSC', 'PSOE', '2018', '2019'), ('Miquel Pueyo', 'ERC', 'ERC', '2019', '2023'),
              ('Fèlix Larrosa', 'PSC', 'PSOE', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(LLE_WIKI, 'Wikipedia, Lérida')]),
    fuentes=[(LLE_WIKI, 'Wikipedia, Lérida (alcaldes desde 1979)'), (LLE_23, 'Nació Digital, dos años del 28-M en las principales ciudades (8-6-2025)')],
    faq_alcalde='Fèlix Larrosa (PSC), alcalde de 2018 a 2019 y desde 2023. En 2023 el PSC fue la lista más votada, con 9 de 27 concejales.',
    titulo=lambda x: f'Larrosa ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Lleida',
    entradilla=lambda x: (f'El PSC sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 27 concejales, y recuperó la alcaldía que había ganado ERC en 2019. '
                          f'El PP fue segundo, con el {x["p1"](x["C"]["m23_g2_pct"])} %.'),
    tuit=lambda x: (f'Lleida, mayo de 2023: el PSC gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones y recupera la alcaldía.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# --------------------------------------------------------------------------------------------------------- SALAMANCA
SAL_WIKI = 'https://es.wikipedia.org/wiki/Ayuntamiento_de_Salamanca'
ciudad_generica(
    '37274', slug='salamanca-municipales-23m', encuestas='salamanca', lugar='Salamanca',
    alias={'GANEMOS SAL': 'GANEMOS SALAMANCA'},
    nombres={'PODEMOS-IU-AV': 'Podemos-IU', 'SMS-EV': 'Se Mueve Salamanca', 'POR SALAMANCA': 'Por Salamanca', 'GANEMOS SALAMANCA': 'Ganemos Salamanca',
             'PODEMOS-IU-EQUO': 'Podemos-IU-Equo', 'VxSAL': 'Vecinos por Salamanca'},
    lista_g1='la del PP de Carlos García Carbayo',
    investidura=('Con 14 de los 27 concejales, el PP tiene mayoría absoluta, y Carlos García Carbayo siguió de alcalde en junio de 2023 sin necesidad de los votos '
                 'de otros grupos.'),
    h2_alcaldes='Dos veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'Jesús Málaga (PSOE) fue alcalde de 1979 a 1987 aunque en 1979 la lista más votada fue la de UCD. En 1987, Fernando Fernández de Trocóniz (AP) fue alcalde '
        f'por encabezar la lista más votada. En 1991 el PP volvió a sacar más votos, pero Málaga recuperó la alcaldía en segunda votación con el apoyo de IU y el CDS. '
        f'Desde 1995 gobierna el PP: Julián Lanzarote, Alfonso Fernández Mañueco y Carlos García Carbayo, alcalde desde 2018 ({lk(SAL_WIKI, "Wikipedia, Ayuntamiento de Salamanca")}).'],
    alcaldes=[('Jesús Málaga', 'PSOE', 'PSOE', '1979', '1987'), ('Fernando Fernández de Trocóniz', 'AP', 'PP', '1987', '1991'), ('Jesús Málaga', 'PSOE', 'PSOE', '1991', '1995'),
              ('Julián Lanzarote', 'PP', 'PP', '1995', '2011'), ('Alfonso Fernández Mañueco', 'PP', 'PP', '2011', '2018'),
              ('Carlos García Carbayo', 'PP', 'PP', '2018', 'en el cargo')],
    fuente_alcaldes=_fa([(SAL_WIKI, 'Wikipedia, Ayuntamiento de Salamanca')]),
    fuentes=[(SAL_WIKI, 'Wikipedia, Ayuntamiento de Salamanca (alcaldes desde 1979)')],
    faq_alcalde='Carlos García Carbayo (PP), alcalde desde 2018. En 2023 el PP sacó mayoría absoluta, 14 de 27 concejales.',
    titulo=lambda x: f'Carbayo ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Salamanca',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 27 concejales, la mayoría absoluta. Gobierna Salamanca desde 1995.'),
    tuit=lambda x: (f'Salamanca, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y saca mayoría absoluta.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ------------------------------------------------------------------------------------------------ TORREJÓN DE ARDOZ
TOR_WIKI = 'https://es.wikipedia.org/wiki/Torrej%C3%B3n_de_Ardoz'
TOR_24 = 'https://elespanol.com/madrid/20240331/navarro-alcalde-torrejon-universidad-llegara-ciudad-grados-formacion-adultos/842415800_0.html'
ciudad_generica(
    '28148', slug='torrejon-de-ardoz-municipales-23m', encuestas='torrejon-de-ardoz', lugar='Torrejón de Ardoz', corto_nombre='Torrejón',
    alias={'SÍ SE PUEDE': 'PODEMOS', 'GANAR(IU-EQ': 'IU'},
    nombres={'MÁS MADRID': 'Más Madrid', 'PODEMOS-IU-AV': 'Podemos-IU', 'CONTIGO': 'Contigo', 'PODEMOS': 'Podemos', 'IU MeP': 'IU',
             'VECINAS POR TORREJON.MAS MADRID.EQUO': 'Más Madrid', 'PADE': 'PADE', 'GIT': 'GIT', 'UC': 'UC'},
    lista_g1='la del PP de Ignacio Vázquez',
    investidura=(f'Con 21 de los 27 concejales, el PP tiene mayoría absoluta. Ignacio Vázquez fue reelegido alcalde en junio de 2023 y '
                 f'{lk(TOR_24, "unos tres meses después dejó el cargo a Alejandro Navarro (PP)")}.'),
    h2_alcaldes='Del PSOE de 1979 al PP de Rollán y Vázquez',
    alcaldes_txt=[
        f'El PSOE gobernó Torrejón de 1979 a 1995 con Lope Chillón, José de Cruz y José Pina. Julián López (PP) fue alcalde de 1995 a 1997, y el PSOE volvió con '
        f'Francisco García Lorca y Trinidad Rollán. Desde 2007 gobierna el PP: Pedro Rollán, Ignacio Vázquez y Alejandro Navarro, alcalde desde 2023 '
        f'({lk(TOR_WIKI, "Wikipedia, Torrejón de Ardoz")}).'],
    alcaldes=[('Lope Chillón', 'PSOE', 'PSOE', '1979', '1982'), ('José de Cruz', 'PSOE', 'PSOE', '1982', '1987'), ('José Pina', 'PSOE', 'PSOE', '1987', '1995'),
              ('Julián López', 'PP', 'PP', '1995', '1997'), ('Francisco García Lorca', 'PSOE', 'PSOE', '1997', '1999'), ('Trinidad Rollán', 'PSOE', 'PSOE', '1999', '2007'),
              ('Pedro Rollán', 'PP', 'PP', '2007', '2015'), ('Ignacio Vázquez', 'PP', 'PP', '2015', '2023'), ('Alejandro Navarro', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(TOR_WIKI, 'Wikipedia, Torrejón de Ardoz'), (TOR_24, 'El Español (31-3-2024)')]),
    fuentes=[(TOR_WIKI, 'Wikipedia, Torrejón de Ardoz (alcaldes desde 1979)'), (TOR_24, 'El Español, entrevista a Alejandro Navarro (31-3-2024)')],
    faq_alcalde='Alejandro Navarro (PP), alcalde desde 2023, cuando relevó a Ignacio Vázquez. En 2023 el PP sacó 21 de 27 concejales.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Torrejón de Ardoz',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 21 de 27 concejales. En el 29N, el PSOE ganó en '
                          f'{_sec(x, "PSOE", "g26")} secciones.'),
    tuit=lambda x: (f'Torrejón de Ardoz, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones, con el {x["p1"](x["C"]["m23_g1_pct"])} % de los votos.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# --------------------------------------------------------------------------------------------------------- TARRAGONA
TGN_WIKI = 'https://ca.wikipedia.org/wiki/Llista_d%27alcaldes_de_Tarragona'
TGN_23 = 'https://www.diaridetarragona.com/tarragona/ruben-vinuales-es-investido-nuevo-alcalde-de-tarragona-JG15646096'
ciudad_generica(
    '43148', slug='tarragona-municipales-23m',
    actualizado='2026-12-12 12:45',
    correcciones='12-12-2026: las municipales que no ganó el PSC (1991-2003), y el resultado más alto, el 44,4 % de 1995, los ganó CiU; la versión anterior decía «CiU y Junts» y Junts, y el gráfico y la tabla también rotulaban esos años como Junts. Las cifras no cambian.', encuestas='tarragona', lugar='Tarragona',
    nombres={'PSOE': 'PSC', 'JUNTS': 'Junts', 'TGNECP - C': 'En Comú Podem', 'CUP': 'CUP', 'ARA PL': 'Sí Tarragona', 'VALENTS': 'Valents', 'PSUC': 'PSUC',
             'ECP-TGN-ECG': 'En Comú Podem'},
    cortos={'TGNECP - C': 'Comuns'},
    hist_nombres={'PSOE': 'el PSC', 'JUNTS': 'CiU y Junts'}, gen_nombres={'PSOE': 'el PSC', 'SUMAR': 'En Comú Podem'}, nom26={'PSOE': 'el PSC'},
    lista_g1='la del PSC de Rubén Viñuales',
    investidura=(f'El 17 de junio de 2023, {lk(TGN_23, "Rubén Viñuales (PSC) fue elegido alcalde con los 9 votos de su grupo")}, como cabeza de la lista más votada. '
                 'Pau Ricomà (ERC), alcalde hasta entonces, sacó 6. Viñuales gobierna en minoría.'),
    h2_alcaldes='Del PSC a CiU, al PSC, a ERC y al PSC',
    alcaldes_txt=[
        f'Josep Maria Recasens (PSC) fue alcalde de 1979 a 1989 y Joan Miquel Nadal (CiU), de 1989 a 2007. Josep Fèlix Ballesteros (PSC) gobernó de 2007 a 2019. '
        f'En 2019, con el PSC como lista más votada, la alcaldía fue para Pau Ricomà (ERC) ({lk(TGN_WIKI, "Viquipèdia, alcaldes de Tarragona")}).'],
    alcaldes=[('Josep Maria Recasens', 'PSC', 'PSOE', '1979', '1989'), ('Joan Miquel Nadal', 'CiU', 'JUNTS', '1989', '2007'),
              ('Josep Fèlix Ballesteros', 'PSC', 'PSOE', '2007', '2019'), ('Pau Ricomà', 'ERC', 'ERC', '2019', '2023'), ('Rubén Viñuales', 'PSC', 'PSOE', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(TGN_WIKI, 'Viquipèdia, alcaldes de Tarragona'), (TGN_23, 'Diari de Tarragona (17-6-2023)')]),
    fuentes=[(TGN_WIKI, 'Viquipèdia, llista d\'alcaldes de Tarragona'), (TGN_23, 'Diari de Tarragona, Rubén Viñuales es investido nuevo alcalde (17-6-2023)')],
    faq_alcalde='Rubén Viñuales (PSC), alcalde desde 2023. Fue elegido con los 9 votos de su grupo, como cabeza de la lista más votada, y gobierna en minoría.',
    titulo=lambda x: f'Viñuales ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Tarragona y ERC, en {_sec(x, "ERC")}',
    entradilla=lambda x: (f'El PSC sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 27 concejales, y Rubén Viñuales gobierna en minoría. En 2019 el PSC '
                          f'también fue la lista más votada, pero gobernó ERC.'),
    tuit=lambda x: (f'Tarragona, mayo de 2023: el PSC gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones y ERC, en {_sec(x, "ERC")}.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ------------------------------------------------------------------------------------------------------ DOS HERMANAS
DH_WIKI = 'https://es.wikipedia.org/wiki/Dos_Hermanas'
DH_26 = 'https://www.democrata.es/politica/sanchez-vuelve-este-sabado-al-bastion-socialista-de-dos-hermanas-con-un-mitin-para-arrancar-su-precampana/'
ciudad_generica(
    '41038', slug='dos-hermanas-municipales-23m', encuestas='dos-hermanas', lugar='Dos Hermanas',
    alias={'SSPDH': 'PODEMOS', 'ADELANTE': 'ADELANTE ANDALUCÍA'},
    nombres={'CON ANDALUCÍA': 'Con Andalucía', 'ADELANTE ANDALUCÍA': 'Adelante Andalucía', 'PODEMOS': 'Sí Se Puede Dos Hermanas', 'PA': 'Partido Andalucista',
             '100% andaluces': '100 % andaluces'},
    cortos={'ADELANTE ANDALUCÍA': 'Adelante And.'},
    hist_nombres={'IU': 'el PCE'},
    lista_g1='la del PSOE',
    investidura=(f'Con 16 de los 27 concejales, el PSOE tiene mayoría absoluta. Francisco Rodríguez, alcalde desde 2022, '
                 f'{lk(DH_26, "sigue en el cargo")}.'),
    h2_alcaldes='Francisco Toscano, de 1983 a 2022',
    alcaldes_txt=[
        f'Manuel Benítez Rufo (PCE) fue el primer alcalde, de 1979 a 1983. Francisco Toscano (PSOE) gobernó Dos Hermanas de 1983 a 2022, y le sucedió '
        f'Francisco Rodríguez (PSOE) ({lk(DH_WIKI, "Wikipedia, Dos Hermanas")}).'],
    alcaldes=[('Manuel Benítez Rufo', 'PCE', 'IU', '1979', '1983'), ('Francisco Toscano', 'PSOE', 'PSOE', '1983', '2022'),
              ('Francisco Rodríguez', 'PSOE', 'PSOE', '2022', 'en el cargo')],
    fuente_alcaldes=_fa([(DH_WIKI, 'Wikipedia, Dos Hermanas')]),
    fuentes=[(DH_WIKI, 'Wikipedia, Dos Hermanas (alcaldes desde 1979)'), (DH_26, 'Demócrata, Sánchez vuelve al bastión socialista de Dos Hermanas')],
    faq_alcalde='Francisco Rodríguez (PSOE), alcalde desde 2022, cuando sucedió a Francisco Toscano. En 2023 el PSOE sacó mayoría absoluta, 16 de 27 concejales.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Dos Hermanas; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 16 de 27 concejales, la mayoría absoluta. Ha ganado todas las municipales '
                          f'desde 1983. En el 29N, el PP ganó en más secciones que el PSOE: {_sec(x, "PP", "g26")} contra {_sec(x, "PSOE", "g26")}.'),
    tuit=lambda x: (f'Dos Hermanas, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nDos Hermanas, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------ HUELVA
HUE_WIKI = WIKI_ALC + 'Huelva'
HUE_23 = 'https://www.vozpopuli.com/espana/elecciones-municipales-2023/pilar-miranda-pp-apoyada-vox-primera-alcaldesa-historia-huelva.html'
ciudad_generica(
    '21041', slug='huelva-municipales-23m', encuestas='huelva', lugar='Huelva',
    alias={'ADELANTE': 'ADELANTE ANDALUCÍA', 'AA': 'ADELANTE ANDALUCÍA'},
    nombres={'CON ANDALUCÍA': 'Con Andalucía', 'MRH': 'Mesa de la Ría', 'XH': 'Por Huelva', 'ADELANTE ANDALUCÍA': 'Adelante Andalucía', 'PARTICIPA': 'Participa'},
    cortos={'ADELANTE ANDALUCÍA': 'Adelante And.'},
    lista_g1='la del PP de Pilar Miranda',
    investidura=(f'El 17 de junio de 2023, {lk(HUE_23, "Pilar Miranda (PP) fue elegida alcaldesa con los 13 votos de su grupo")}, como cabeza de la lista más votada, '
                 'tras un acuerdo de programa con Vox. Es la primera alcaldesa de Huelva.'),
    h2_alcaldes='Pedro Rodríguez, de 1995 a 2015',
    alcaldes_txt=[
        f'José Antonio Marín Rite (PSOE) fue alcalde de 1979 a 1988, aunque en 1979 la lista más votada fue la de UCD, y Juan Ceada (PSOE), de 1988 a 1995. Pedro '
        f'Rodríguez (PP) gobernó de 1995 a 2015 y Gabriel Cruz (PSOE), de 2015 a 2023 ({lk(HUE_WIKI, "anexo de alcaldes de Huelva")}).'],
    alcaldes=[('José Antonio Marín Rite', 'PSOE', 'PSOE', '1979', '1988'), ('Juan Ceada', 'PSOE', 'PSOE', '1988', '1995'),
              ('Pedro Rodríguez', 'PP', 'PP', '1995', '2015'), ('Gabriel Cruz', 'PSOE', 'PSOE', '2015', '2023'), ('Pilar Miranda', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(HUE_WIKI, 'Wikipedia, alcaldes de Huelva'), (HUE_23, 'Vozpópuli (17-6-2023)')]),
    fuentes=[(HUE_WIKI, 'Wikipedia, anexo de alcaldes de Huelva'), (HUE_23, 'Vozpópuli, Pilar Miranda, primera alcaldesa de Huelva (17-6-2023)')],
    faq_alcalde='Pilar Miranda (PP), alcaldesa desde 2023. Fue elegida como cabeza de la lista más votada, con 13 de 27 concejales.',
    titulo=lambda x: f'Pilar Miranda ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Huelva; en el 29N, el PSOE ganó en {_sec(x, "PSOE", "g26")}',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 13 de 27 concejales, y volvió a la alcaldía tras ocho años de gobierno '
                          f'del PSOE. En 2019 el PSOE había sacado el {x["p1"](x["C"]["hist"]["2019"]["l1_pct"])} %.'),
    tuit=lambda x: (f'Huelva, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\nHuelva, 29N: el PSOE gana en {_sec(x, "PSOE", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)


# ===== TANDA 6 (de la 51 a la 60; Nacho, 11-12: «Otras 30»)
CAT = dict(hist_nombres={'PSOE': 'el PSC'}, gen_nombres={'PSOE': 'el PSC', 'SUMAR': 'En Comú Podem'}, nom26={'PSOE': 'el PSC'})
TO_MAD23 = 'https://theobjective.com/espana/madrid/2023-06-19/nuevos-alcaldes-comunidad-madrid/'

# ------------------------------------------------------------------------------------------------------------- PARLA
PAR_WIKI = 'https://es.wikipedia.org/wiki/Parla'
ciudad_generica(
    '28106', slug='parla-municipales-23m', encuestas='parla', lugar='Parla',
    alias={'MM-VQ PARLA': 'MM', 'M.O.V.E.R. PARLA': 'MOVER', 'M.O.V.E.R.': 'MOVER', 'CAMBIEMOS P': 'CAMBIEMOS'},
    nombres={'MM': 'Más Madrid', 'MOVER': 'Mover Parla', 'CAMBIEMOS': 'Cambiemos Parla', 'PODEMOS-IU-AV': 'Podemos-IU', 'Podemos-IU': 'Podemos-IU'},
    lista_g1='la del PSOE de Ramón Jurado',
    investidura=(f'Ramón Jurado (PSOE), alcalde desde 2019, {lk(TO_MAD23, "siguió en el cargo tras las municipales de 2023")}, con 11 de los 27 concejales.'),
    h2_alcaldes='El PSOE, salvo de 2015 a 2019',
    alcaldes_txt=[
        f'El PSOE ha gobernado Parla desde 1979, con una excepción: de 2015 a 2019, cuando Luis Martínez Hervás (PP) fue alcalde como cabeza de la lista más votada, '
        f'con el 23,2 %; según {lk(PAR_WIKI, "Wikipedia")}, fue la primera vez que el PP gobernaba la ciudad. Tomás Gómez fue alcalde de 1999 a 2008, y José María Fraile, '
        f'de 2008 a 2014, cuando fue detenido en la Operación Púnica. En 2019 Ramón Jurado recuperó la alcaldía para el PSOE.'],
    alcaldes=[('Francisco González', 'PSOE', 'PSOE', '1979', '1987'), ('Pedro Bermejo', 'PSOE', 'PSOE', '1987', '1991'),
              ('José Manuel Ibáñez', 'PSOE', 'PSOE', '1991', '1999'), ('Tomás Gómez', 'PSOE', 'PSOE', '1999', '2008'),
              ('José María Fraile', 'PSOE', 'PSOE', '2008', '2014'), ('Beatriz Arceredillo', 'PSOE', 'PSOE', '2014', '2015'),
              ('Luis Martínez Hervás', 'PP', 'PP', '2015', '2019'), ('Ramón Jurado', 'PSOE', 'PSOE', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(PAR_WIKI, 'Wikipedia, Parla'), (TO_MAD23, 'The Objective (19-6-2023)')]),
    fuentes=[(PAR_WIKI, 'Wikipedia, Parla (alcaldes desde 1979)'), (TO_MAD23, 'The Objective, los alcaldes de la Comunidad de Madrid (19-6-2023)')],
    faq_alcalde='Ramón Jurado (PSOE), alcalde desde 2019. En 2023 el PSOE sacó 11 de los 27 concejales.',
    titulo=lambda x: f'Jurado ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Parla',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 27 concejales. Solo de 2015 a 2019 no gobernó: '
                          f'fue el único mandato del PP en Parla.'),
    tuit=lambda x: (f'Parla, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n\n'
                    'El PSOE ha gobernado desde 1979 salvo de 2015 a 2019. El mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------ MATARÓ
MAT_WIKI = "https://ca.wikipedia.org/wiki/Llista_d'alcaldes_de_Mataró"
ciudad_generica(
    '08121', slug='mataro-municipales-23m',
    actualizado='2026-12-12 12:45',
    correcciones='12-12-2026: el gráfico y la tabla de las municipales anteriores a 2019 rotulaban como «Junts» los resultados de CiU. Ahora dicen CiU. Las cifras no cambian.', encuestas='mataro', lugar='Mataró', **{**CAT, 'hist_nombres': {'PSOE': 'el PSC', 'JUNTS': 'CiU'}},
    alias={'ECPM-C': 'ECP', 'ECPM-ECG': 'ECP', 'VOLEMataró': 'VOLEM'},
    nombres={'PSOE': 'PSC', 'JUNTS': 'Junts', 'ECP': 'En Comú Podem', 'VOLEM': 'Volem Mataró', 'CM': 'Junts', 'CUP - AMUNT': 'la CUP'},
    lista_g1='la del PSC de David Bote',
    investidura=(f'David Bote (PSC), alcalde desde 2015, {lk(MAT_WIKI, "siguió en el cargo")} tras las municipales de 2023, con 11 de los 27 concejales.'),
    h2_alcaldes='Cinco alcaldes, cuatro del PSC',
    alcaldes_txt=[
        f'El PSC gobernó Mataró de 1979 a 2011: Joan Majó, Manuel Mas, de 1983 a 2004, y Joan Antoni Baron. En 2011 CiU fue la lista más votada y Joan Mora fue '
        f'alcalde hasta 2015, cuando David Bote recuperó la alcaldía para el PSC ({lk(MAT_WIKI, "lista de alcaldes de Mataró")}).'],
    alcaldes=[('Joan Majó', 'PSC', 'PSOE', '1979', '1983'), ('Manuel Mas', 'PSC', 'PSOE', '1983', '2004'), ('Joan Antoni Baron', 'PSC', 'PSOE', '2004', '2011'),
              ('Joan Mora', 'CiU', 'JUNTS', '2011', '2015'), ('David Bote', 'PSC', 'PSOE', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(MAT_WIKI, 'Viquipèdia, alcaldes de Mataró')]),
    fuentes=[(MAT_WIKI, 'Viquipèdia, llista d\'alcaldes de Mataró')],
    faq_alcalde='David Bote (PSC), alcalde desde 2015. En 2023 el PSC sacó 11 de los 27 concejales.',
    titulo=lambda x: f'Bote ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Mataró',
    entradilla=lambda x: (f'El PSC sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 27 concejales; ERC, segunda, el '
                          f'{x["p1"](x["C"]["m23_g2_pct"])} %. El PSC ha gobernado Mataró desde 1979 salvo de 2011 a 2015.'),
    tuit=lambda x: (f'Mataró, mayo de 2023: el PSC gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones y ERC, en {_sec(x, "ERC")}.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# --------------------------------------------------------------------------------------------------------- ALGECIRAS
ALG_WIKI = 'https://es.wikipedia.org/wiki/Algeciras'
ALG_26 = 'https://www.vozpopuli.com/espana/andalucia/el-alcalde-de-algeciras-dimite-tras-la-imputacion-por-agresion-sexual-y-no-pasara-por-la-mocion-de-censura.html'
ALG_MOC = 'https://www.articulo14.es/espana-por-la-igualdad/andalucia/jacinto-munoz-pp-se-convierte-en-nuevo-alcalde-de-algeciras-tras-salir-adelante-la-mocion-de-censura-contra-landaluce-20261028.html'
ciudad_generica(
    '11004', slug='algeciras-municipales-23m', encuestas='algeciras', lugar='Algeciras',
    alias={'PAP': 'PA', 'P.A.': 'PA', 'PA - EP-And': 'PA', 'AGRUPACIÓN': 'ADELANTE'},
    nombres={'PA': 'los andalucistas', 'ADELANTE': 'Adelante Algeciras', 'PARA LA GENTE': 'Para la Gente', 'ADELANTE ANDALUCÍA': 'Adelante Andalucía', 'LA': 'Libertad Algecireña'},
    lista_g1='la del PP de José Ignacio Landaluce',
    investidura=(f'José Ignacio Landaluce (PP), alcalde desde 2011, siguió en el cargo con mayoría absoluta. En octubre de 2026, imputado por presuntos delitos '
                 f'contra la libertad sexual tras las denuncias de dos militantes del PP, que él llama falsas, se negó a dimitir; doce de los concejales del PP dejaron '
                 f'el gobierno y su partido presentó con Vox una moción de censura. Landaluce {lk(ALG_26, "anunció su dimisión")} y el 28 de octubre la moción '
                 f'{lk(ALG_MOC, "salió adelante con 15 votos y la abstención del PSOE")}: Jacinto Muñoz (PP) es el alcalde.'),
    h2_alcaldes='Del PCE al PP, con una moción en 1992',
    alcaldes_txt=[
        f'Francisco Esteban (PCE) fue el primer alcalde de la democracia. El PSOE gobernó desde 1983 con Ernesto Delgado, hasta que una moción de censura de los '
        f'andalucistas y el PP dio la alcaldía en 1992 a Patricio González (andalucista), que la mantuvo hasta 2003. Volvió el PSOE, con Juan Antonio Palacios, Tomás '
        f'Herrera y Diego Sánchez Rull, y en 2011 llegó José Ignacio Landaluce (PP) ({lk(ALG_WIKI, "Wikipedia, Algeciras")}).'],
    alcaldes=[('Francisco Esteban', 'PCE', 'IU', '1979', '1983'), ('Ernesto Delgado', 'PSOE', 'PSOE', '1983', '1992'),
              ('Patricio González', 'andalucista', 'LOCAL', '1992', '2003'), ('Juan Antonio Palacios', 'PSOE', 'PSOE', '2003', '2005'),
              ('Tomás Herrera', 'PSOE', 'PSOE', '2005', '2010'), ('Diego Sánchez Rull', 'PSOE', 'PSOE', '2010', '2011'),
              ('José Ignacio Landaluce', 'PP', 'PP', '2011', '2026'), ('Jacinto Muñoz', 'PP', 'PP', '2026', 'en el cargo')],
    fuente_alcaldes=_fa([(ALG_WIKI, 'Wikipedia, Algeciras'), (ALG_26, 'Vozpópuli (19-10-2026)'), (ALG_MOC, 'Artículo 14 (28-10-2026)')]),
    fuentes=[(ALG_WIKI, 'Wikipedia, Algeciras (alcaldes desde 1979)'), (ALG_26, 'Vozpópuli, Landaluce, imputado, anuncia su dimisión (19-10-2026)'),
             (ALG_MOC, 'Artículo 14, Jacinto Muñoz, alcalde tras la moción de censura (28-10-2026)')],
    faq_alcalde=('Jacinto Muñoz (PP), elegido el 28 de octubre de 2026 en una moción de censura de PP y Vox. José Ignacio Landaluce, alcalde desde 2011, había '
                 'anunciado su dimisión tras ser imputado por presuntos delitos contra la libertad sexual, que niega. En 2023 el PP sacó 16 de los 27 concejales.'),
    titulo=lambda x: (f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Algeciras; en el 29N, Vox ganó en {_sec(x, "VOX", "g26")}'),
    entradilla=lambda x: (f'El PP de Landaluce sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 16 de 27 concejales. En el 29N fue también el más votado, '
                          f'pero Vox fue primero en {_sec(x, "VOX", "g26")} secciones.'),
    tuit=lambda x: (f'Algeciras, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\nAlgeciras, 29N: Vox gana en {_sec(x, "VOX", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------------- LEÓN
LEO_WIKI = WIKI_ALC + 'León'
LEO_23 = 'https://elespanol.com/castilla-y-leon/region/leon/20230713/apuesta-linea-continuista-resistir-gobierno-minoria-ayuntamiento-leon/778672334_0.html'
ciudad_generica(
    '24089', slug='leon-municipales-23m', encuestas='leon', lugar='León',
    alias={'U.P.L.': 'UPL', 'IND-1 24089': 'IND', 'INDEP': 'IND', 'LEON EN COM': 'LEC', 'AGRUPACION': 'AGR'},
    nombres={'UPL': 'la UPL', 'IND': 'la candidatura independiente de Juan Morano', 'LEC': 'León en Común', 'AGR': 'una agrupación de electores',
             'PODEMOS-IU': 'Podemos-IU', 'PODEMOS-EQUO': 'Podemos-Equo'},
    cortos={'IND': 'Independientes'},
    lista_g1='la del PSOE de José Antonio Diez',
    investidura=(f'José Antonio Diez (PSOE), alcalde desde 2019, siguió en el cargo en 2023 y, {lk(LEO_23, "sin acuerdo con la UPL, gobierna en minoría")} con '
                 f'11 de los 27 concejales.'),
    h2_alcaldes='De Morano a Diez',
    alcaldes_txt=[
        f'Tras unos meses de Gregorio Pérez de Lera (PSOE) en 1979, Juan Morano fue alcalde hasta 1987 por la UCD y como independiente, y de 1989 a 1995 por el PP. En 1987, con su lista independiente como la más votada, '
        f'gobernó AP con el Pacto Cívico. Mario Amilivia (PP) fue alcalde de 1995 a 2003 y de 2004 a 2007; entre medias, Francisco Fernández (PSOE), que volvió de 2007 '
        f'a 2011 con la UPL. Después, Emilio Gutiérrez y Antonio Silván, del PP, y desde 2019 José Antonio Diez ({lk(LEO_WIKI, "anexo de alcaldes de León")}).'],
    alcaldes=[('Gregorio Pérez de Lera', 'PSOE', 'PSOE', '1979', '1979'), ('Juan Morano', 'UCD e independiente', 'UCD', '1979', '1987'), ('José Luis Díez Villarig', 'AP', 'PP', '1987', '1988'),
              ('Luis Diego Polo', 'AP', 'PP', '1988', '1989'), ('Juan Morano', 'PP', 'PP', '1989', '1995'), ('Mario Amilivia', 'PP', 'PP', '1995', '2003'),
              ('Francisco Fernández', 'PSOE', 'PSOE', '2003', '2004'), ('Mario Amilivia', 'PP', 'PP', '2004', '2007'),
              ('Francisco Fernández', 'PSOE', 'PSOE', '2007', '2011'), ('Emilio Gutiérrez', 'PP', 'PP', '2011', '2015'),
              ('Antonio Silván', 'PP', 'PP', '2015', '2019'), ('José Antonio Diez', 'PSOE', 'PSOE', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(LEO_WIKI, 'Wikipedia, alcaldes de León'), (LEO_23, 'El Español (13-7-2023)')]),
    fuentes=[(LEO_WIKI, 'Wikipedia, anexo de alcaldes de León'), (LEO_23, 'El Español, Diez gobernará en minoría (13-7-2023)')],
    faq_alcalde='José Antonio Diez (PSOE), alcalde desde 2019. En 2023 el PSOE sacó 11 de los 27 concejales y gobierna en minoría.',
    titulo=lambda x: f'Diez ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de León; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 27 concejales; la UPL, el '
                          f'{x["p1"](x["C"]["m23_UPL_pct"])} % y 5. En el 29N, el PP fue el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'León, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nLeón, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------- ALCOBENDAS
ACB_WIKI = 'https://es.wikipedia.org/wiki/Alcobendas'
ciudad_generica(
    '28006', slug='alcobendas-municipales-23m', encuestas='alcobendas', lugar='Alcobendas',
    alias={'MM-VQ ALCOBENDAS': 'MM', 'MMALCOBENDA': 'MM', 'SI SE PUEDE': 'SSP'},
    nombres={'MM': 'Más Madrid', 'F-CS': 'Futuro-Ciudadanos', 'SSP': 'Sí Se Puede', 'PODEMOS-IU-AV': 'Podemos-IU'},
    lista_g1='la del PP de Rocío García Alcántara',
    investidura=(f'El 17 de junio de 2023, {lk(ACB_WIKI, "Rocío García Alcántara (PP) fue elegida alcaldesa por mayoría absoluta, con 14 votos")}: los 13 del PP y el de '
                 f'Aitor Retolaza, alcalde hasta entonces, de Futuro-Ciudadanos.'),
    h2_alcaldes='En 2019 no gobernó la lista más votada',
    alcaldes_txt=[
        f'El PSOE gobernó Alcobendas de 1979 a 2007, con Carlos Muñoz y, de 1983 a 2007, José Caballero. Ignacio García de Vinuesa (PP) fue alcalde de 2007 a 2019. '
        f'En 2019 el PP fue la lista más votada, pero gobernaron el PSOE, con Rafael Sánchez Acera, y desde 2021 Aitor Retolaza (Ciudadanos) '
        f'({lk(ACB_WIKI, "Wikipedia, Alcobendas")}).'],
    alcaldes=[('Carlos Muñoz', 'PSOE', 'PSOE', '1979', '1983'), ('José Caballero', 'PSOE', 'PSOE', '1983', '2007'),
              ('Ignacio García de Vinuesa', 'PP', 'PP', '2007', '2019'), ('Rafael Sánchez Acera', 'PSOE', 'PSOE', '2019', '2021'),
              ('Aitor Retolaza', 'Ciudadanos', 'CS', '2021', '2023'), ('Rocío García Alcántara', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(ACB_WIKI, 'Wikipedia, Alcobendas')]),
    fuentes=[(ACB_WIKI, 'Wikipedia, Alcobendas (alcaldes desde 1979 y constitución de 2023)')],
    faq_alcalde='Rocío García Alcántara (PP), alcaldesa desde 2023, elegida con los 13 concejales del PP y el de Futuro-Ciudadanos.',
    titulo=lambda x: (f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Alcobendas, pero el PP sacó 13 concejales y el PSOE, 9'),
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y el PSOE, el {x["p1"](x["C"]["m23_g2_pct"])} %. El PSOE ganó en más '
                          f'secciones, {_sec(x, "PSOE")} contra {_sec(x, "PP")}, porque en las secciones donde ganó el PP votó más gente.'),
    tuit=lambda x: (f'Alcobendas, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones y el PP, en {_sec(x, "PP")}. Pero el PP saca '
                    f'13 concejales y el PSOE, 9.\n\nEl mapa, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------- SANTA COLOMA DE G.
SCG_WIKI = 'https://es.wikipedia.org/wiki/Santa_Coloma_de_Gramenet'
SCG_24 = 'https://naciodigital.cat/politica/gonzalez-obre-una-nova-etapa-substitueix-parlon-com-alcaldessa-santa-coloma-gramenet.html'
ciudad_generica(
    '08245', slug='santa-coloma-de-gramenet-municipales-23m', encuestas='santa-coloma-de-gramenet', lugar='Santa Coloma de Gramenet',
    corto_nombre='Santa Coloma', **{**CAT, 'hist_nombres': {'PSOE': 'el PSC', 'IU': 'el PSUC e Iniciativa'}},
    alias={'SCG-ECP-C': 'ECP', 'ECP -SCG- E': 'ECP', 'SG - AMUNT': 'SG', 'SG-PA': 'SG', 'GE-ICV-EUiA': 'ICV'},
    nombres={'PSOE': 'PSC', 'JUNTS': 'CiU', 'ECP': 'En Comú Podem', 'SG': 'Som Gramenet', 'ICV': 'ICV-EUiA', 'IPC': 'Iniciativa per Catalunya', 'GG': 'Gramenet en Gent'},
    lista_g1='la del PSC de Núria Parlon',
    investidura=(f'Con 17 de los 27 concejales, el PSC tiene mayoría absoluta, y Núria Parlon siguió de alcaldesa en 2023. En agosto de 2024, nombrada consellera '
                 f'de Interior, dejó el cargo y {lk(SCG_24, "el pleno eligió a Mireia González (PSC)")}.'),
    h2_alcaldes='Del PSUC al PSC',
    alcaldes_txt=[
        f'Lluís Hernández fue alcalde de 1979 a 1991, por el PSUC y después por Iniciativa per Catalunya. Desde 1991 gobierna el PSC: Manuela de Madre, Bartomeu Muñoz, '
        f'Núria Parlon, de 2009 a 2024, y Mireia González ({lk(SCG_WIKI, "Wikipedia, Santa Coloma de Gramenet")}).'],
    alcaldes=[('Lluís Hernández', 'PSUC', 'IU', '1979', '1987'), ('Lluís Hernández', 'Iniciativa per Catalunya', 'IU', '1987', '1991'),
              ('Manuela de Madre', 'PSC', 'PSOE', '1991', '2002'), ('Bartomeu Muñoz', 'PSC', 'PSOE', '2002', '2009'),
              ('Núria Parlon', 'PSC', 'PSOE', '2009', '2024'), ('Mireia González', 'PSC', 'PSOE', '2024', 'en el cargo')],
    fuente_alcaldes=_fa([(SCG_WIKI, 'Wikipedia, Santa Coloma de Gramenet'), (SCG_24, 'Nació Digital (2024)')]),
    fuentes=[(SCG_WIKI, 'Wikipedia, Santa Coloma de Gramenet (alcaldes desde 1979)'), (SCG_24, 'Nació Digital, Mireia González releva a Parlon (2024)')],
    faq_alcalde='Mireia González (PSC), alcaldesa desde agosto de 2024, cuando Núria Parlon pasó a consellera de Interior. En 2023 el PSC sacó 17 de los 27 concejales.',
    titulo=lambda x: f'El PSC ganó en las {x["C"]["secciones"]} secciones de Santa Coloma de Gramenet, en las municipales y en el 29N',
    entradilla=lambda x: (f'El PSC sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 17 de 27 concejales, la mayoría absoluta. En el 29N fue también '
                          f'el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %, y ganó otra vez en todas las secciones.'),
    tuit=lambda x: (f'Santa Coloma de Gramenet: el PSC gana en las {x["C"]["secciones"]} secciones en mayo de 2023, y otra vez en todas en el 29N.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# --------------------------------------------------------------------------------------------------- ROQUETAS DE MAR
ROQ_WIKI = 'https://es.wikipedia.org/wiki/Roquetas_de_Mar'
ROQ_26 = 'https://boe.es/boe/dias/2026/09/03/pdfs/BOE-A-2026-18545.pdf'
ciudad_generica(
    '04079', slug='roquetas-de-mar-municipales-23m', encuestas='roquetas-de-mar', lugar='Roquetas de Mar', corto_nombre='Roquetas',
    alias={'I.N.D.A.P.A': 'INDAPA', 'I.N.D.A.P.A.': 'INDAPA', 'PARA LA GEN': 'PLG', 'PARA LA GENTE': 'PLG', 'AGUA.EN.MAR': 'AGUA'},
    nombres={'INDAPA': 'INDAPA', 'PLG': 'Para la Gente', 'AIDA': 'la Agrupación Independiente de Almería', 'ALMERÍA AVANZA': 'Almería Avanza',
             'CON ANDALUCÍA': 'Con Andalucía', 'COALICION ELECTORAL UNION POR AGUADULCE': 'Unión por Aguadulce', 'TÚ DECIDES': 'Tú Decides', 'PIAP': 'PIAP'},
    cortos={'COALICION ELECTORAL UNION POR AGUADULCE': 'Aguadulce'},
    lista_g1='la del PP de Gabriel Amat',
    investidura=(f'Con 15 de los 27 concejales, el PP tiene mayoría absoluta, y Gabriel Amat siguió de alcalde; en 2026 {lk(ROQ_26, "sigue en el cargo")}.'),
    h2_alcaldes='Amat, alcalde desde 1995',
    alcaldes_txt=[
        f'El PSOE gobernó Roquetas de 1979 a 1987, con Juan Emeterio Martínez y Juan Antonio Pérez. Martínez volvió de 1987 a 1991 con la Agrupación Independiente de '
        f'Almería. En 1991 el PSOE fue la lista más votada, pero fue alcalde Julio Ortiz, del CDS, hasta 1992; después, José Dana (PSOE). Gabriel Amat (PP) es '
        f'alcalde desde 1995 ({lk(ROQ_WIKI, "Wikipedia, Roquetas de Mar")}).'],
    alcaldes=[('Juan Emeterio Martínez', 'PSOE', 'PSOE', '1979', '1983'), ('Juan Antonio Pérez', 'PSOE', 'PSOE', '1983', '1987'),
              ('Juan Emeterio Martínez', 'Agrupación Independiente de Almería', 'LOCAL', '1987', '1991'), ('Julio Ortiz', 'CDS', 'CDS', '1991', '1992'),
              ('José Dana', 'PSOE', 'PSOE', '1992', '1995'), ('Gabriel Amat', 'PP', 'PP', '1995', 'en el cargo')],
    fuente_alcaldes=_fa([(ROQ_WIKI, 'Wikipedia, Roquetas de Mar')]),
    fuentes=[(ROQ_WIKI, 'Wikipedia, Roquetas de Mar (alcaldes desde 1979)'), (ROQ_26, 'BOE, anuncio firmado por el alcalde (3-9-2026)')],
    faq_alcalde='Gabriel Amat (PP), alcalde desde 1995. En 2023 el PP sacó 15 de los 27 concejales.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Roquetas de Mar; Amat es alcalde desde 1995',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 15 de 27 concejales, la mayoría absoluta. En el 29N, el PP fue también el más votado, '
                          f'pero Vox fue primero en {_sec(x, "VOX", "g26")} secciones.'),
    tuit=lambda x: (f'Roquetas de Mar, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones.\nRoquetas, 29N: Vox gana en {_sec(x, "VOX", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------------- REUS
REU_WIKI = "https://ca.wikipedia.org/wiki/Llista_d'alcaldes_de_Reus"
REU_23 = 'https://www.diaridetarragona.com/reus/guaita-la-primera-alcaldesa-reus-inicia-un-nuevo-capitulo-BH15650717'
ciudad_generica(
    '43123', slug='reus-municipales-23m',
    actualizado='2026-12-12 12:45',
    correcciones='12-12-2026: el gráfico y la tabla de las municipales anteriores a 2019 rotulaban como «Junts» los resultados de CiU. Ahora dicen CiU. Las cifras no cambian.', encuestas='reus', lugar='Reus', **{**CAT, 'hist_nombres': {'PSOE': 'el PSC', 'JUNTS': 'CiU y Junts'}},
    alias={'AReus': 'ARA', 'ARA PL': 'ARA', 'A': 'ARA'},
    nombres={'PSOE': 'PSC', 'JUNTS': 'Junts', 'ARA': 'Ara Reus', 'CM': 'Junts', 'CUP-AMUNT': 'la CUP', 'CUP-PA': 'la CUP', 'C.U.P.- PA': 'la CUP', 'CORI': 'CORI'},
    lista_g1='la del PSC de Sandra Guaita',
    investidura=(f'El 17 de junio de 2023, {lk(REU_23, "Sandra Guaita fue elegida alcaldesa con los votos de PSC, ERC y Ara Reus")}, que suman la mayoría absoluta. '
                 f'Es la primera alcaldesa de Reus.'),
    h2_alcaldes='El PSC, CiU y otra vez el PSC',
    alcaldes_txt=[
        f'El PSC gobernó Reus de 1979 a 2011: Carles Martí, Anton Borrell, Josep Abelló, de 1985 a 1999, y Lluís Miquel Pérez. En 2011 CiU fue la lista más votada y '
        f'Carles Pellicer fue alcalde hasta 2023, en el último mandato por Junts ({lk(REU_WIKI, "lista de alcaldes de Reus")}).'],
    alcaldes=[('Carles Martí', 'PSC', 'PSOE', '1979', '1983'), ('Anton Borrell', 'PSC', 'PSOE', '1983', '1985'), ('Josep Abelló', 'PSC', 'PSOE', '1985', '1999'),
              ('Lluís Miquel Pérez', 'PSC', 'PSOE', '1999', '2011'), ('Carles Pellicer', 'CiU y Junts', 'JUNTS', '2011', '2023'),
              ('Sandra Guaita', 'PSC', 'PSOE', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(REU_WIKI, 'Viquipèdia, alcaldes de Reus'), (REU_23, 'Diari de Tarragona (2023)')]),
    fuentes=[(REU_WIKI, "Viquipèdia, llista d'alcaldes de Reus"), (REU_23, 'Diari de Tarragona, Guaita, primera alcaldesa de Reus (2023)')],
    faq_alcalde='Sandra Guaita (PSC), alcaldesa desde 2023, elegida con los votos de PSC, ERC y Ara Reus.',
    titulo=lambda x: f'Guaita ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Reus',
    entradilla=lambda x: (f'El PSC sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 8 de 27 concejales, y volvió a la alcaldía tras doce años de CiU '
                          f'y Junts. Gobierna con ERC y Ara Reus.'),
    tuit=lambda x: (f'Reus, mayo de 2023: el PSC gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones y vuelve a la alcaldía tras doce años.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# -------------------------------------------------------------------------------------------------------------- JAÉN
JAE_WIKI = WIKI_ALC + 'Jaén'
JAE_23 = 'https://www.cronista.com/espana/actualidad-es/elecciones-generales-2023-el-pp-gobernara-en-las-8-capitales-andaluzas-tras-alcanzar-un-acuerdo-en-jaen'
JAE_25 = 'https://www.eldebate.com/espana/andalucia/20250102/mocion-censura-psoe-sale-adelante-jaen-respalda-gobierno-central-diputacion_257723.html'
ciudad_generica(
    '23050', slug='jaen-municipales-23m', encuestas='jaen', lugar='Jaén',
    alias={'JM+': 'JM', 'JeC': 'JEC', 'JSyC': 'JSC'},
    nombres={'JM': 'Jaén Merece Más', 'JEC': 'Jaén en Común', 'JSC': 'Jaén Sentido y Común', 'PARA LA GENTE': 'Para la Gente',
             'PODEMOS-JAEN SENTIDO Y COMÚN': 'Podemos-Jaén Sentido y Común'},
    cortos={'JM': 'JM+', 'PODEMOS-JAEN SENTIDO Y COMÚN': 'Podemos'},
    lista_g1='la del PSOE de Julio Millán',
    investidura=(f'El PSOE fue la lista más votada, pero empató a 11 concejales con el PP, y {lk(JAE_23, "el PP y Jaén Merece Más pactaron")}: Agustín González (PP) '
                 f'fue alcalde. El 2 de enero de 2025, {lk(JAE_25, "una moción de censura de PSOE y Jaén Merece Más, con 14 votos a favor y 13 en contra")}, '
                 f'devolvió la alcaldía a Julio Millán.'),
    h2_alcaldes='Cuatro veces sin la lista más votada y dos mociones',
    alcaldes_txt=[
        f'Emilio Arroyo (PSOE) fue alcalde en 1979, aunque la UCD había sido la lista más votada. En 1989 una moción de censura quitó la alcaldía a José María de la '
        f'Torre (PSOE) y se la dio a Alfonso Sánchez Herrera (PP). En 1991 el PP fue la lista más votada y De la Torre volvió a la alcaldía; en 2007, con el PP como '
        f'lista más votada, gobernó Carmen Peñalver (PSOE), y en 2023, con el PSOE como lista más votada, el PP ({lk(JAE_WIKI, "anexo de alcaldes de Jaén")}).'],
    alcaldes=[('Emilio Arroyo', 'PSOE', 'PSOE', '1979', '1986'), ('José María de la Torre', 'PSOE', 'PSOE', '1986', '1989'),
              ('Alfonso Sánchez Herrera', 'PP', 'PP', '1989', '1991'), ('José María de la Torre', 'PSOE', 'PSOE', '1991', '1995'),
              ('Alfonso Sánchez Herrera', 'PP', 'PP', '1995', '1999'), ('Miguel Sánchez de Alcázar', 'PP', 'PP', '1999', '2007'),
              ('Carmen Peñalver', 'PSOE', 'PSOE', '2007', '2011'), ('José Enrique Fernández de Moya', 'PP', 'PP', '2011', '2015'),
              ('Javier Márquez', 'PP', 'PP', '2015', '2019'), ('Julio Millán', 'PSOE', 'PSOE', '2019', '2023'),
              ('Agustín González', 'PP', 'PP', '2023', '2025'), ('Julio Millán', 'PSOE', 'PSOE', '2025', 'en el cargo')],
    fuente_alcaldes=_fa([(JAE_WIKI, 'Wikipedia, alcaldes de Jaén'), (JAE_25, 'El Debate (2-1-2025)')]),
    fuentes=[(JAE_WIKI, 'Wikipedia, anexo de alcaldes de Jaén'), (JAE_23, 'El Cronista, pacto de PP y Jaén Merece Más (2023)'),
             (JAE_25, 'El Debate, la moción de censura de 2025 (2-1-2025)')],
    faq_alcalde='Julio Millán (PSOE), alcalde desde el 2 de enero de 2025 por una moción de censura de PSOE y Jaén Merece Más contra Agustín González (PP).',
    titulo=lambda x: f'El PSOE ganó Jaén por {_n(x, x["C"]["m23_dif_votos"])} votos, gobernó el PP y una moción devolvió la alcaldía a Millán',
    entradilla=lambda x: (f'PSOE y PP empataron en mayo de 2023 a 11 concejales: el {x["p1"](x["C"]["m23_g1_pct"])} % contra el {x["p1"](x["C"]["m23_g2_pct"])} %. '
                          f'Gobernó el PP con Jaén Merece Más hasta la moción de censura de enero de 2025.'),
    tuit=lambda x: (f'Jaén, mayo de 2023: el PSOE gana por {_n(x, x["C"]["m23_dif_votos"])} votos y empata a 11 concejales con el PP. Gobierna el PP hasta que una moción '
                    f'devuelve la alcaldía al PSOE en 2025.\n\nEl mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------- CÁDIZ
CAD_WIKI = WIKI_ALC + 'Cádiz'
CAD_23 = 'https://www.eldiario.es/1_9d35ad'
ciudad_generica(
    '11012', slug='cadiz-municipales-23m', encuestas='cadiz', lugar='Cádiz',
    alias={'POR CÁDIZ S': 'PCSSP', 'ADELANTE': 'AI', 'GANAR CADIZ': 'GANAR'},
    nombres={'AI': 'Adelante Izquierda Gaditana', 'PCSSP': 'Por Cádiz Sí Se Puede', 'GANAR': 'Ganar Cádiz', 'AHORACÁDIZ': 'Ahora Cádiz',
             'JUSTICIA SOCIAL': 'Justicia Social'},
    cortos={'AI': 'Adelante'},
    gen_nombres={'SUMAR': 'Podemos y sus aliados'},
    lista_g1='la del PP de Bruno García',
    investidura=(f'Con 14 de los 27 concejales, el PP tiene mayoría absoluta, y el 17 de junio de 2023 {lk(CAD_23, "Bruno García fue elegido alcalde")}. '
                 f'El PSOE sacó 7 y Adelante Izquierda Gaditana, 6.'),
    h2_alcaldes='Díaz, Martínez, Kichi y García',
    alcaldes_txt=[
        f'Carlos Díaz (PSOE) fue alcalde de 1979 a 1995, aunque en 1979 la UCD había sido la lista más votada. Teófila Martínez (PP) gobernó de 1995 a 2015. En 2015 el PP '
        f'volvió a ser la lista más votada, pero fue alcalde José María González, Kichi, de Por Cádiz Sí Se Puede; en 2019 ganó con Adelante. Bruno García (PP) es '
        f'alcalde desde 2023 ({lk(CAD_WIKI, "anexo de alcaldes de Cádiz")}).'],
    alcaldes=[('Carlos Díaz', 'PSOE', 'PSOE', '1979', '1995'), ('Teófila Martínez', 'PP', 'PP', '1995', '2015'),
              ('José María González, Kichi', 'Por Cádiz Sí Se Puede y Adelante', 'IZQ', '2015', '2023'), ('Bruno García', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(CAD_WIKI, 'Wikipedia, alcaldes de Cádiz'), (CAD_23, 'elDiario.es (17-6-2023)')]),
    fuentes=[(CAD_WIKI, 'Wikipedia, anexo de alcaldes de Cádiz'), (CAD_23, 'elDiario.es, investidura de Bruno García (17-6-2023)')],
    faq_alcalde='Bruno García (PP), alcalde desde 2023, con mayoría absoluta: 14 de los 27 concejales.',
    titulo=lambda x: f'Bruno García ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Cádiz; en el 29N, el PSOE ganó en {_sec(x, "PSOE", "g26")}',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 27 concejales, y recuperó la alcaldía tras los ocho años de Kichi. '
                          f'En el 29N, el PP fue el más votado, pero el PSOE ganó en más secciones.'),
    tuit=lambda x: (f'Cádiz, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\nCádiz, 29N: el PSOE gana en {_sec(x, "PSOE", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)


# ===== TANDA 7 (de la 61 a la 70)
# ------------------------------------------------------------------------------------------------------------ GIRONA
GIR_WIKI = "https://ca.wikipedia.org/wiki/Llista_d'alcaldes_de_Girona"
GIR_23 = 'https://www.3cat.cat/3catinfo/avanca-lacord-guanyem-junts-erc-per-governar-a-girona-desbancant-el-psc/noticia/3235636/'
GIR_26 = 'https://naciodigital.cat/girona/politica-girona/salellas-acusa-junts-de-donar-ales-al-psc-i-alianca-amb-la-marxa-del-govern-de-girona.html'
ciudad_generica(
    '17079', slug='girona-municipales-23m',
    actualizado='2026-12-12 13:00',
    correcciones='12-12-2026: el gráfico y la tabla de las municipales anteriores a 2019 rotulaban como «Junts» los resultados de CiU. Ahora dicen CiU. Las cifras no cambian. 12-12-2026, 13:00: en las generales, la victoria de 2015 (Democràcia i Llibertat) y la de noviembre de 2019 (Junts) no fueron de CiU; ahora se atribuyen al espacio de CiU y Junts. Las cifras no cambian.', encuestas='girona', lugar='Girona',
    **{**CAT, 'hist_nombres': {'PSOE': 'el PSC', 'JUNTS': 'CiU y Junts'}},
    alias={'GGI-AMUNT': 'GGI', 'GGI - AMUNT': 'GGI'},
    nombres={'PSOE': 'PSC', 'JUNTS': 'Junts', 'GGI': 'Guanyem Girona', 'CM': 'Junts', 'CUP-Crida p': 'la CUP', 'CUP-PA': 'la CUP'},
    lista_g1='la del PSC de Sílvia Paneque',
    investidura=(f'PSC y Guanyem empataron a 8 concejales, y {lk(GIR_23, "Guanyem, Junts y ERC pactaron")} con 17 de los 27: Lluc Salellas (Guanyem) fue elegido '
                 f'alcalde el 17 de junio de 2023. En julio de 2026, {lk(GIR_26, "Junts salió del gobierno municipal")}.'),
    h2_alcaldes='Del PSC de Nadal a Guanyem',
    alcaldes_txt=[
        f'Joaquim Nadal (PSC) fue alcalde de 1979 a 2002, y Anna Pagans, del PSC, hasta 2011. CiU fue la lista más votada en 2011 y gobernó con Carles Puigdemont, '
        f'alcalde hasta que fue elegido president de la Generalitat en 2016, Albert Ballesta y Marta Madrenas. En 2023 el PSC volvió a ser la lista más votada, pero '
        f'el alcalde es Lluc Salellas, de Guanyem ({lk(GIR_WIKI, "lista de alcaldes de Girona")}).'],
    alcaldes=[('Joaquim Nadal', 'PSC', 'PSOE', '1979', '2002'), ('Anna Pagans', 'PSC', 'PSOE', '2002', '2011'),
              ('Carles Puigdemont', 'CiU', 'JUNTS', '2011', '2016'), ('Albert Ballesta', 'CiU', 'JUNTS', '2016', '2016'),
              ('Marta Madrenas', 'CiU y Junts', 'JUNTS', '2016', '2023'), ('Lluc Salellas', 'Guanyem Girona', 'IZQ', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(GIR_WIKI, 'Viquipèdia, alcaldes de Girona'), (GIR_23, '3Cat (2023)')]),
    fuentes=[(GIR_WIKI, "Viquipèdia, llista d'alcaldes de Girona"), (GIR_23, '3Cat, acuerdo de Guanyem, Junts y ERC (2023)'),
             (GIR_26, 'Nació Digital, Junts sale del gobierno de Girona (2026)')],
    faq_alcalde='Lluc Salellas (Guanyem Girona), alcalde desde 2023 con un pacto con Junts y ERC; Junts salió del gobierno en julio de 2026.',
    titulo=lambda x: f'El PSC ganó Girona por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna Salellas',
    entradilla=lambda x: (f'El PSC sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y Guanyem, el {x["p1"](x["C"]["m23_g2_pct"])} %: 8 concejales cada '
                          f'uno. Guanyem, Junts y ERC sumaron 17 de 27 e hicieron alcalde a Lluc Salellas.'),
    tuit=lambda x: (f'Girona, mayo de 2023: el PSC gana por {_n(x, x["C"]["m23_dif_votos"])} votos y empata a 8 concejales con Guanyem. Alcalde: Lluc Salellas.\n\n'
                    'El mapa de las tres listas, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- OURENSE
OUR_WIKI = WIKI_ALC + 'Orense'
OUR_23 = 'https://vivirediciones.es/?p=346817'
ciudad_generica(
    '32054', slug='ourense-municipales-23m', encuestas='ourense', lugar='Ourense',
    alias={'D.O.': 'DO', 'OUeC': 'OUEC', 'B.N.G.': 'BNG'},
    nombres={'DO': 'Democracia Ourensana', 'OUEC': 'Ourense en Común', 'PG-CO': 'Partido Galeguista', 'IG': 'Independientes de Galicia'},
    cortos={'DO': 'DO'},
    gen_nombres={'PSOE': 'el PSdeG'}, nom26={'PSOE': 'el PSdeG'}, hist_nombres={'PSOE': 'el PSdeG'},
    lista_g1='la de Democracia Ourensana de Gonzalo Pérez Jácome',
    investidura=(f'Sin mayoría alternativa, {lk(OUR_23, "Jácome fue proclamado alcalde como cabeza de la lista más votada")}: sacó 10 votos, los de su grupo; el '
                 f'socialista, otros 10, con el BNG, y el PP votó a su candidato.'),
    h2_alcaldes='Jácome, alcalde desde 2019',
    alcaldes_txt=[
        f'José Luis López Iglesias (UCD) fue el primer alcalde. AP gobernó de 1983 a 1987; Manuel Veiga (PSOE), casi todo el periodo de 1987 a 1995, y Manuel Cabezas '
        f'(PP), de 1995 a 2007. En 2007 y 2011 el PP fue la lista más votada, pero gobernó el PSOE, con Francisco Rodríguez y Agustín Fernández. Jesús Vázquez (PP) fue '
        f'alcalde de 2015 a 2019, y desde 2019 lo es Gonzalo Pérez Jácome, de Democracia Ourensana, aunque ese año la lista más votada fue la del PSOE '
        f'({lk(OUR_WIKI, "anexo de alcaldes de Ourense")}, que la propia página da por incompleto).'],
    alcaldes=[('José Luis López Iglesias', 'UCD', 'UCD', '1979', '1983'), ('Antonio Caride', 'AP', 'PP', '1983', '1987'),
              ('Jorge Bermello', 'AP', 'PP', '1987', '1987'), ('Manuel Veiga', 'PSOE', 'PSOE', '1987', '1990'),
              ('José Luis Mondelo', 'Independientes de Galicia', 'LOCAL', '1991', '1991'), ('Manuel Veiga', 'PSOE', 'PSOE', '1991', '1995'),
              ('Manuel Cabezas', 'PP', 'PP', '1995', '2007'), ('Enrique Nóvoa', 'PP', 'PP', '2007', '2007'),
              ('Francisco Rodríguez', 'PSOE', 'PSOE', '2007', '2012'), ('Margarita Martín', 'PSOE', 'PSOE', '2012', '2012'),
              ('Agustín Fernández', 'PSOE', 'PSOE', '2012', '2015'), ('Jesús Vázquez', 'PP', 'PP', '2015', '2019'),
              ('Gonzalo Pérez Jácome', 'Democracia Ourensana', 'LOCAL', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(OUR_WIKI, 'Wikipedia, alcaldes de Ourense'), (OUR_23, 'EFE en Vivir Ediciones (2023)')]),
    fuentes=[(OUR_WIKI, 'Wikipedia, anexo de alcaldes de Ourense'), (OUR_23, 'EFE, Jácome, proclamado alcalde (17-6-2023)')],
    faq_alcalde='Gonzalo Pérez Jácome (Democracia Ourensana), alcalde desde 2019. En 2023 fue proclamado como cabeza de la lista más votada, con 10 de los 27 concejales.',
    titulo=lambda x: f'Jácome ganó en {_sec(x, "DO")} de las {x["C"]["secciones"]} secciones de Ourense; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'Democracia Ourensana sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 10 de 27 concejales, y Jácome sigue de alcalde como '
                          f'cabeza de la lista más votada. En el 29N, el PP fue el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Ourense, mayo de 2023: Democracia Ourensana, el partido de Jácome, gana en {_sec(x, "DO")} de las {x["C"]["secciones"]} secciones.\n'
                    f'Ourense, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------- RIVAS-VACIAMADRID
RIV_WIKI = 'https://es.wikipedia.org/wiki/Rivas-Vaciamadrid'
ciudad_generica(
    '28123', slug='rivas-vaciamadrid-municipales-23m', encuestas='rivas-vaciamadrid', lugar='Rivas-Vaciamadrid', corto_nombre='Rivas',
    alias={'IU-MÁSMADRID-EQUO': 'IU', 'IU RIVAS-EQUO-MAS MADRID': 'IU', 'IZQUIERDA U': 'IU', 'IUR': 'IU', 'IUCM': 'IU', 'IU-LV': 'IU', 'RIVAS PUEDE': 'RP', 'Indep/1': 'INDEP', 'A.I.R.V.': 'AIRV'},
    nombres={'IU': 'IU-Más Madrid-Equo', 'RP': 'Rivas Puede', 'INDEP': 'la candidatura independiente', 'AIRV': 'AIRV', 'VXR': 'Vecinos por Rivas'},
    cortos={'IU': 'IU-MM'},
    hist_nombres={'IU': 'IU y sus aliados'},
    lista_g1='la del PP',
    investidura=(f'PP e IU-Más Madrid-Equo empataron a 9 concejales, y Aída Castillejo (IU), alcaldesa desde 2022, '
                 f'{lk(TO_MAD23, "siguió en el cargo tras las municipales de 2023")}.'),
    h2_alcaldes='IU gobierna Rivas desde 1991',
    alcaldes_txt=[
        f'Antonio Martínez, independiente, fue alcalde de 1979 a 1987, y Francisco José de Pablo (PSOE), de 1987 a 1991. Desde 1991 gobierna IU: Eduardo Díaz, Candela '
        f'Cajas, Antonio Serrano, Fausto Fernández, José Masa, de 2003 a 2014, Pedro del Cura, de 2014 a 2022, y Aída Castillejo ({lk(RIV_WIKI, "Wikipedia, Rivas-Vaciamadrid")}).'],
    alcaldes=[('Antonio Martínez', 'independiente', 'LOCAL', '1979', '1987'), ('Francisco José de Pablo', 'PSOE', 'PSOE', '1987', '1991'),
              ('Eduardo Díaz', 'IU', 'IU', '1991', '1992'), ('Candela Cajas', 'IU', 'IU', '1992', '1992'), ('Antonio Serrano', 'IU', 'IU', '1992', '1995'),
              ('Fausto Fernández', 'IU', 'IU', '1995', '2003'), ('José Masa', 'IU', 'IU', '2003', '2014'), ('Pedro del Cura', 'IU', 'IU', '2014', '2022'),
              ('Aída Castillejo', 'IU-Más Madrid-Verdes Equo', 'IU', '2022', 'en el cargo')],
    fuente_alcaldes=_fa([(RIV_WIKI, 'Wikipedia, Rivas-Vaciamadrid'), (TO_MAD23, 'The Objective (19-6-2023)')]),
    fuentes=[(RIV_WIKI, 'Wikipedia, Rivas-Vaciamadrid (alcaldes desde 1979)'), (TO_MAD23, 'The Objective, los alcaldes de la Comunidad de Madrid (19-6-2023)')],
    faq_alcalde='Aída Castillejo (IU), alcaldesa desde 2022. En 2023 su lista empató a 9 concejales con el PP, que fue la más votada.',
    titulo=lambda x: f'El PP ganó Rivas por {_n(x, x["C"]["m23_dif_votos"])} votos y sigue gobernando IU',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % e IU-Más Madrid-Equo, el {x["p1"](x["C"]["m23_g2_pct"])} %: 9 concejales '
                          f'cada uno. Fue la primera vez que el PP era la lista más votada en Rivas.'),
    tuit=lambda x: (f'Rivas-Vaciamadrid, mayo de 2023: el PP es la lista más votada por primera vez, por {_n(x, x["C"]["m23_dif_votos"])} votos. IU sigue en la '
                    f'alcaldía.\n\nEl mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------- TELDE
TEL_WIKI = 'https://es.wikipedia.org/wiki/Telde'
TEL_23 = 'https://www.eldiario.es/canariasahora/politica/juan-antonio-pena-ciuca-nuevo-alcalde-telde-gobernara-cuatripartito_1_10304216.html'
TEL_H = 'https://www.eldiario.es/canariasahora/politica/nueva-canarias-perdio-primera-vez-elecciones-municipales-telde-pasar-ahora_1_10263976.html'
ciudad_generica(
    '35026', slug='telde-municipales-23m', encuestas='telde', lugar='Telde',
    alias={'AC-INC': 'AC', 'NC-FAC': 'NC', 'NC-FA': 'NC', 'NC-CCN': 'NC', 'NCA': 'NC', 'CIUCA': 'CIUCA', 'CIUCA-AFV': 'CIUCA', '+XT': 'MXT', 'MAS POR TELDE': 'MXT',
           'CC - UxGC': 'CC', 'CCa-PNC': 'CC', 'CC-PNC': 'CC', 'CCA': 'CC'},
    nombres={'CS': 'Ciuca', 'CIUCA': 'Ciuca', 'NC': 'Nueva Canarias', 'MXT': 'Más por Telde', 'CC': 'Coalición Canaria', 'AC': 'Asamblea Canaria',
             'AC-INC': 'Asamblea Canaria', 'ACN': 'Asamblea Canaria Nacionalista', 'AVT': 'la Asamblea de Vecinos', 'ICU': 'Izquierda Canaria Unida',
             'UxGC': 'Unidos por Gran Canaria', 'AFV-CIUCA': 'AFV-Ciuca'},
    lista_g1='la de Ciuca, de Juan Antonio Peña',
    investidura=(f'Juan Antonio Peña (Ciuca) {lk(TEL_23, "fue elegido alcalde y gobierna con un pacto de cuatro partidos")}: Ciuca, Coalición Canaria, el PP y '
                 f'Más por Telde. Nueva Canarias pasó a la oposición.'),
    h2_alcaldes='Los alcaldes desde 2003',
    alcaldes_txt=[
        f'Francisco Santiago, de las candidaturas nacionalistas de izquierda, fue alcalde de 1979 a 1987 y desde 1991; Marcelino Galindo (Izquierda Canaria Unida), '
        f'entre 1987 y 1991. Coalición Canaria {lk(TEL_H, "gobernó hasta 2003")}. Desde entonces: el PP, con Francisco Valido; Nueva Canarias, con Santiago; el PP, '
        f'con Carmen Castellano; Nueva Canarias, con Carmen Hernández, salvo de 2019 a 2021, cuando fue alcalde Héctor Suárez (CC), y desde 2023 Ciuca '
        f'({lk(TEL_WIKI, "Wikipedia, Telde")}).'],
    alcaldes=[('Francisco Valido', 'PP', 'PP', '2003', '2006'), ('Francisco Santiago', 'Nueva Canarias', 'IZQ', '2007', '2011'),
              ('Carmen Castellano', 'PP', 'PP', '2011', '2015'), ('Carmen Hernández', 'Nueva Canarias', 'IZQ', '2015', '2019'),
              ('Héctor Suárez', 'Coalición Canaria', 'CC', '2019', '2021'), ('Carmen Hernández', 'Nueva Canarias', 'IZQ', '2021', '2023'),
              ('Juan Antonio Peña', 'Ciuca', 'LOCAL', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(TEL_WIKI, 'Wikipedia, Telde'), (TEL_23, 'elDiario.es (2023)')]),
    fuentes=[(TEL_WIKI, 'Wikipedia, Telde (alcaldes)'), (TEL_H, 'elDiario.es, por qué Nueva Canarias perdió en Telde (2023)'),
             (TEL_23, 'elDiario.es, Juan Antonio Peña, nuevo alcalde (2023)')],
    faq_alcalde='Juan Antonio Peña (Ciuca), alcalde desde 2023, con un gobierno de Ciuca, Coalición Canaria, PP y Más por Telde.',
    titulo=lambda x: f'Ciuca ganó en {_sec(x, "CIUCA")} de las {x["C"]["secciones"]} secciones de Telde; en el 29N, PP y PSOE empataron a {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'Ciuca, el partido local de Juan Antonio Peña, sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 7 de 27 concejales, y fue la '
                          f'lista más votada por delante del PSOE y Nueva Canarias.'),
    tuit=lambda x: (f'Telde, mayo de 2023: Ciuca, el partido local de Juan Antonio Peña, gana en {_sec(x, "CIUCA")} de las {x["C"]["secciones"]} secciones.\n'
                    f'Telde, 29N: PP y PSOE ganan en {_sec(x, "PP", "g26")} cada uno.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------- TORREVIEJA
TOV_WIKI = 'https://es.wikipedia.org/wiki/Torrevieja'
ciudad_generica(
    '03133', slug='torrevieja-municipales-23m', encuestas='torrevieja', lugar='Torrevieja',
    alias={'LOS VERDES': 'LV', 'EVPV/LVPV': 'LV', 'LVPV': 'LV'},
    nombres={'LV': 'Los Verdes', 'SUEÑA': 'Sueña Torrevieja', 'ACUERDO PARA GANAR': 'Acuerdo para Ganar', 'COMPROMISO MUNICIPAL': 'Compromiso Municipal',
             'APTCe': 'APTCe', 'CUT': 'CUT'},
    lista_g1='la del PP de Eduardo Dolón',
    investidura='Con 16 de los 25 concejales, el PP tiene mayoría absoluta, y Eduardo Dolón siguió de alcalde en 2023 sin necesidad de los votos de otros grupos.',
    h2_alcaldes='El PP, salvo de 2015 a 2019',
    alcaldes_txt=[
        f'El PSOE gobernó Torrevieja de 1979 a 1988, con Rosa Mazón y Joaquín García. Pedro Hernández Mateo (PP) fue alcalde de 1988 a 2011, y Eduardo Dolón (PP), '
        f'de 2011 a 2015. En 2015 el PP fue la lista más votada, pero fue alcalde José Manuel Dolón, de Los Verdes. Eduardo Dolón volvió a la alcaldía en 2019 '
        f'({lk(TOV_WIKI, "Wikipedia, Torrevieja")}).'],
    alcaldes=[('Rosa Mazón', 'PSOE', 'PSOE', '1979', '1985'), ('Joaquín García', 'PSOE', 'PSOE', '1985', '1988'),
              ('Pedro Hernández Mateo', 'PP', 'PP', '1988', '2011'), ('Eduardo Dolón', 'PP', 'PP', '2011', '2015'),
              ('José Manuel Dolón', 'Los Verdes', 'LOCAL', '2015', '2019'), ('Eduardo Dolón', 'PP', 'PP', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(TOV_WIKI, 'Wikipedia, Torrevieja')]),
    fuentes=[(TOV_WIKI, 'Wikipedia, Torrevieja (alcaldes desde 1979)')],
    faq_alcalde='Eduardo Dolón (PP), alcalde desde 2019 y antes de 2011 a 2015. En 2023 el PP sacó 16 de los 25 concejales.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Torrevieja, con el {x["p1"](x["C"]["m23_g1_pct"])} %',
    entradilla=lambda x: (f'El PP de Eduardo Dolón sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 16 de 25 concejales. En el 29N fue también el más '
                          f'votado, pero el PSOE ganó en {_sec(x, "PSOE", "g26")} secciones.'),
    tuit=lambda x: (f'Torrevieja, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones, con el {x["p1"](x["C"]["m23_g1_pct"])} %.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# --------------------------------------------------------------------------------------------------------- BARAKALDO
BAR_WIKI = 'https://es.wikipedia.org/wiki/Barakaldo'
BAR_23 = 'https://www.deia.eus/bizkaia/2023/06/17/amaia-campo-repite-tercera-vez-6939697.html'
ciudad_generica(
    '48013', slug='barakaldo-municipales-23m', encuestas='barakaldo', lugar='Barakaldo',
    alias={'ELKARREKIN PODEMOS-EZKER ANITZA/IU-ALIANZA VERDE': 'ELKARREKIN', 'Podemos, Ezker Anitza-IU, EQUO Berdeak, Independie': 'ELKARREKIN'},
    nombres={'PSOE': 'PSE-EE', 'BILDU': 'EH Bildu', 'ELKARREKIN': 'Elkarrekin Podemos', 'BARAKALDOKO AHOTSAK': 'Barakaldoko Ahotsak', 'EA': 'EA'},
    cortos={'ELKARREKIN': 'Elkarrekin'},
    hist_nombres={'PSOE': 'el PSE-EE'}, nom26={'PSOE': 'el PSE-EE'}, gen_nombres={'PSOE': 'el PSE-EE'},
    lista_g1='la del PNV de Amaia del Campo',
    investidura=(f'Amaia del Campo (PNV) {lk(BAR_23, "fue reelegida alcaldesa por tercera vez")} el 17 de junio de 2023 con los votos de los 11 concejales del '
                 f'PNV y los 7 del PSE-EE: 18 de 27.'),
    h2_alcaldes='El PSE-EE, de 1983 a 2015',
    alcaldes_txt=[
        f'Josu Sagastagoitia (PNV) fue el primer alcalde, de 1979 a 1983. El PSE-EE gobernó los 32 años siguientes, con Jesús María Rodríguez Orrantia, Carlos '
        f'Pera, Tontxu Rodríguez y Alfonso García. En 2015 el PNV fue la lista más votada, por un margen muy estrecho, y Amaia del Campo es alcaldesa desde '
        f'entonces ({lk(BAR_WIKI, "Wikipedia, Barakaldo")}).'],
    alcaldes=[('Josu Sagastagoitia', 'PNV', 'PNV', '1979', '1983'), ('Jesús María Rodríguez Orrantia', 'PSE-PSOE', 'PSOE', '1983', '1991'),
              ('Carlos Pera', 'PSE-EE', 'PSOE', '1991', '2003'), ('Tontxu Rodríguez', 'PSE-EE', 'PSOE', '2003', '2013'),
              ('Alfonso García', 'PSE-EE', 'PSOE', '2013', '2015'), ('Amaia del Campo', 'PNV', 'PNV', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(BAR_WIKI, 'Wikipedia, Barakaldo'), (BAR_23, 'Deia (17-6-2023)')]),
    fuentes=[(BAR_WIKI, 'Wikipedia, Barakaldo (alcaldes desde 1979)'), (BAR_23, 'Deia, Amaia del Campo repite por tercera vez (17-6-2023)')],
    faq_alcalde='Amaia del Campo (PNV), alcaldesa desde 2015. En 2023 fue reelegida con los votos del PNV y del PSE-EE, 18 de los 27 concejales.',
    titulo=lambda x: f'El PNV ganó en {_sec(x, "PNV")} de las {x["C"]["secciones"]} secciones de Barakaldo; en el 29N, el PSOE ganó en todas',
    entradilla=lambda x: (f'El PNV de Amaia del Campo sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 27 concejales, y gobierna con el PSE-EE. '
                          f'En el 29N, el PSOE fue el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Barakaldo, mayo de 2023: el PNV gana en {_sec(x, "PNV")} de las {x["C"]["secciones"]} secciones.\n'
                    f'Barakaldo, 29N: el PSOE gana en todas.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# ---------------------------------------------------------------------------------------------------------- SANTIAGO
SAN_WIKI = WIKI_ALC + 'Santiago_de_Compostela'
SAN_23 = 'https://www.eldebate.com/espana/20230617/nacionalismo-gallego-hace-alcaldia-santiago-compostela_122380.html'
ciudad_generica(
    '15078', slug='santiago-de-compostela-municipales-23m', encuestas='santiago-de-compostela', lugar='Santiago de Compostela', corto_nombre='Santiago',
    alias={'COMPOSTELA ABERTA': 'CA', 'B.N.G.': 'BNG', 'POR E PARA SANTIAGO': 'PEPS'},
    nombres={'PSOE': 'PSdeG', 'CA': 'Compostela Aberta', 'PEPS': 'Por e para Santiago', 'UG': 'Unidade Galega', 'PCG': 'PCG', 'PDL': 'PDL'},
    cortos={'CA': 'CA'},
    gen_nombres={'PSOE': 'el PSdeG'}, nom26={'PSOE': 'el PSdeG'}, hist_nombres={'PSOE': 'el PSdeG'},
    lista_g1='la del PP de Borja Verea',
    investidura=(f'{lk(SAN_23, "Goretti Sanmartín (BNG) fue elegida alcaldesa")} el 17 de junio de 2023 con los votos de los 6 concejales del BNG, los 2 de Compostela '
                 f'Aberta, con la que gobierna, y los 6 del PSdeG, que solo apoyó la investidura. El PP sumó 11.'),
    h2_alcaldes='Bugallo, Noriega y Sanmartín',
    alcaldes_txt=[
        f'UCD gobernó de 1979 a 1983. Xerardo Estévez (PSOE) fue alcalde de 1983 a 1998, salvo unos meses de 1986 y 1987, y José Antonio Sánchez Bugallo, también '
        f'socialista, de 1998 a 2011. El PP gobernó de 2011 a 2015, con tres alcaldes; Martiño Noriega, de Compostela Aberta, de 2015 a 2019, y Bugallo volvió de 2019 '
        f'a 2023. El PP fue la lista más votada en 1983, 1999, 2007 y 2023 y no gobernó ({lk(SAN_WIKI, "anexo de alcaldes de Santiago")}).'],
    alcaldes=[('Ángel Souto', 'UCD', 'UCD', '1979', '1981'), ('Ramón Castro', 'UCD', 'UCD', '1981', '1983'),
              ('Xerardo Estévez', 'PSOE', 'PSOE', '1983', '1986'), ('Marcelino Viéitez', 'AP', 'PP', '1986', '1987'),
              ('Xerardo Estévez', 'PSOE', 'PSOE', '1987', '1998'), ('José Antonio Sánchez Bugallo', 'PSdeG', 'PSOE', '1998', '2011'),
              ('Gerardo Conde Roa', 'PP', 'PP', '2011', '2012'), ('Ángel Currás', 'PP', 'PP', '2012', '2014'),
              ('Agustín Hernández', 'PP', 'PP', '2014', '2015'), ('Martiño Noriega', 'Compostela Aberta', 'LOCAL', '2015', '2019'),
              ('José Antonio Sánchez Bugallo', 'PSdeG', 'PSOE', '2019', '2023'), ('Goretti Sanmartín', 'BNG', 'BNG', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(SAN_WIKI, 'Wikipedia, alcaldes de Santiago'), (SAN_23, 'El Debate (17-6-2023)')]),
    fuentes=[(SAN_WIKI, 'Wikipedia, anexo de alcaldes de Santiago de Compostela'), (SAN_23, 'El Debate, Sanmartín, alcaldesa (17-6-2023)')],
    faq_alcalde='Goretti Sanmartín (BNG), alcaldesa desde 2023, la primera de la ciudad. Gobierna con Compostela Aberta; el PSdeG apoyó su investidura.',
    titulo=lambda x: f'El PP ganó Santiago por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna el BNG',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales, pero BNG, PSdeG y Compostela Aberta sumaron 14 '
                          f'e hicieron alcaldesa a Goretti Sanmartín. Es la cuarta vez que el PP gana en Santiago y no gobierna.'),
    tuit=lambda x: (f'Santiago, mayo de 2023: el PP gana por {_n(x, x["C"]["m23_dif_votos"])} votos, pero la alcaldesa es Goretti Sanmartín, del BNG.\n\n'
                    'Es la cuarta vez desde 1983 que pasa. El mapa, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------------- LUGO
LUG_WIKI = 'https://gl.wikipedia.org/wiki/Lista_de_alcaldes_de_Lugo'
LUG_26 = 'https://www.eldiario.es/galicia/voto-transfuga-maria-reigosa-convierte-elena-candia-primera-alcaldesa-pp-lugo-27-anos_1_13200628.html'
ciudad_generica(
    '27028', slug='lugo-municipales-23m', encuestas='lugo', lugar='Lugo',
    alias={'B.N.G.': 'BNG', 'PODEMOS-EU-AV': 'PODEMOS'},
    nombres={'PSOE': 'PSdeG', 'LN': 'Lugonovo', 'CIL': 'CIL', 'PDP-PL-CG': 'Coalición Galega', 'PG-CIGA': 'PG', 'CNG': 'Coalición Nacionalista Galega',
             'ACE-EU': 'ACE-EU', 'PODEMOS': 'Podemos-EU'},
    gen_nombres={'PSOE': 'el PSdeG'}, nom26={'PSOE': 'el PSdeG'}, hist_nombres={'PSOE': 'el PSdeG'},
    lista_g1='la del PP de Elena Candia',
    investidura=(f'En 2023 el PP sacó 12 de los 25 concejales, uno menos que la mayoría absoluta, y PSdeG y BNG siguieron gobernando con Lara Méndez. El 7 de mayo '
                 f'de 2026, una moción de censura salió por un voto, {lk(LUG_26, "con el de la concejala no adscrita María Reigosa")}, y Elena Candia es la primera '
                 f'alcaldesa del PP en 27 años.'),
    h2_alcaldes='Cuatro alcaldes en este mandato',
    alcaldes_txt=[
        f'El PP fue la lista más votada en todas las municipales desde 1983 salvo 2003 y 2007, pero de 1999 a 2026 no gobernó. José López Orozco (PSdeG) fue alcalde de '
        f'1999 a 2015 y Lara Méndez, de 2015 a 2024. En este mandato han sido alcaldes Méndez, Paula Alvarellos y Miguel Fernández, socialistas, y, desde la moción '
        f'de mayo de 2026, Elena Candia (PP) ({lk(LUG_WIKI, "Galipedia, alcaldes de Lugo")}).'],
    alcaldes=[('Tomás Notario', 'PP', 'PP', '1991', '1995'), ('Joaquín García Díez', 'PP', 'PP', '1995', '1999'),
              ('José López Orozco', 'PSdeG', 'PSOE', '1999', '2015'), ('Lara Méndez', 'PSdeG', 'PSOE', '2015', '2024'),
              ('Paula Alvarellos', 'PSdeG', 'PSOE', '2024', '2025'), ('Miguel Fernández', 'PSdeG', 'PSOE', '2025', '2026'),
              ('Elena Candia', 'PP', 'PP', '2026', 'en el cargo')],
    fuente_alcaldes=_fa([(LUG_WIKI, 'Galipedia, alcaldes de Lugo'), (LUG_26, 'elDiario.es (2026)')]),
    fuentes=[(LUG_WIKI, 'Galipedia, lista de alcaldes de Lugo'), (LUG_26, 'elDiario.es, Elena Candia, alcaldesa tras la moción (7-5-2026)')],
    faq_alcalde='Elena Candia (PP), alcaldesa desde el 7 de mayo de 2026 tras una moción de censura que salió por un voto. Antes gobernaban PSdeG y BNG.',
    titulo=lambda x: f'El PP ganó Lugo con el {x["p1"](x["C"]["m23_g1_pct"])} % y llegó a la alcaldía tres años después',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 12 de 25 concejales; PSdeG y BNG sumaron 13 y siguieron en el gobierno. En mayo de 2026, una moción de censura '
                          f'hizo alcaldesa a Elena Candia, del PP.'),
    tuit=lambda x: (f'Lugo, mayo de 2023: el PP gana con el {x["p1"](x["C"]["m23_g1_pct"])} %, pero se queda a un concejal de la mayoría.\n'
                    'Mayo de 2026: una moción hace alcaldesa a Elena Candia.\n\nEl mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------- SAN SEBASTIÁN DE LOS REYES
SSR_WIKI = 'https://es.wikipedia.org/wiki/San_Sebasti%C3%A1n_de_los_Reyes'
ciudad_generica(
    '28134', slug='san-sebastian-de-los-reyes-municipales-23m', encuestas='san-sebastian-de-los-reyes', lugar='San Sebastián de los Reyes', corto_nombre='Sanse',
    alias={'II-ISSR': 'II', 'IIISSR': 'II', 'I.I.': 'II', 'I.I.-I.POR SAN SEBASTIAN DE LOS REYES': 'II', 'MM-VQ SAN SEBASTIAN DE LOS REYES': 'MM',
           'MÁS MADRID-': 'MM', 'VXSSR-CS': 'VXSSR'},
    nombres={'II': 'Izquierda Independiente', 'MM': 'Más Madrid', 'VXSSR': 'Vecinos por Sanse-Ciudadanos', 'GSS': 'Ganemos Sanse', 'PRIM': 'PRIM',
             'SI SE PUEDE': 'Sí Se Puede', 'PODEMOS-IU-AV': 'Podemos-IU'},
    cortos={'II': 'II', 'VXSSR': 'VxS-Cs'},
    lista_g1='la del PP de Lucía Fernández',
    investidura=(f'El PP sacó 11 de los 25 concejales, a dos de la mayoría absoluta, y Lucía Fernández {lk(TO_MAD23, "fue elegida alcaldesa en junio de 2023")}.'),
    h2_alcaldes='Del PSOE a Izquierda Independiente y al PP',
    alcaldes_txt=[
        f'Adolfo Conde (PSOE) fue alcalde de 1979 a 1991 y José Luis Blanco, socialista, hasta 1994. Ángel Requena, de IU y luego de Izquierda Independiente, gobernó '
        f'de 1994 a 2003, aunque en 1995 y 1999 la lista más votada fue la del PP. Después: José Luis Fernández Merino (PSOE), de 2003 a 2007, también sin ser la '
        f'lista más votada; Manuel Ángel Fernández (PP), de 2007 a 2015; Narciso Romero (PSOE), de 2015 a 2023, y Lucía Fernández (PP), desde 2023 '
        f'({lk(SSR_WIKI, "Wikipedia, San Sebastián de los Reyes")}).'],
    alcaldes=[('Adolfo Conde', 'PSOE', 'PSOE', '1979', '1991'), ('José Luis Blanco', 'PSOE', 'PSOE', '1991', '1994'),
              ('Ángel Requena', 'IU e Izquierda Independiente', 'LOCAL', '1994', '2003'), ('José Luis Fernández Merino', 'PSOE', 'PSOE', '2003', '2007'),
              ('Manuel Ángel Fernández', 'PP', 'PP', '2007', '2015'), ('Narciso Romero', 'PSOE', 'PSOE', '2015', '2023'),
              ('Lucía Fernández', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(SSR_WIKI, 'Wikipedia, San Sebastián de los Reyes'), (TO_MAD23, 'The Objective (19-6-2023)')]),
    fuentes=[(SSR_WIKI, 'Wikipedia, San Sebastián de los Reyes (alcaldes desde 1979)'), (TO_MAD23, 'The Objective, los alcaldes de la Comunidad de Madrid (19-6-2023)')],
    faq_alcalde='Lucía Fernández (PP), alcaldesa desde 2023. El PP sacó 11 de los 25 concejales.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Sanse y casi duplicó al PSOE',
    entradilla=lambda x: (f'El PP de Lucía Fernández sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y el PSOE, el {x["p1"](x["C"]["m23_g2_pct"])} %. '
                          f'Cuatro años antes, el PSOE había sido la lista más votada.'),
    tuit=lambda x: (f'San Sebastián de los Reyes, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones, con el '
                    f'{x["p1"](x["C"]["m23_g1_pct"])} %.\n\nEl mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ------------------------------------------------------------------------------------------------------------- LORCA
LOR_WIKI = WIKI_ALC + 'Lorca'
LOR_23 = 'https://www.borm.es/services/anuncio/ano/2024/numero/531/pdf?id=824425'
ciudad_generica(
    '30024', slug='lorca-municipales-23m', encuestas='lorca', lugar='Lorca',
    alias={'IU-VERDES + PODEMOS +AV': 'IU', 'IU-VERDES.': 'IU', 'I.U.- V. CR': 'IU', 'IUV-RM': 'IU', '(IU+LV)RM': 'IU', 'IURM': 'IU', 'IU-LV-RM': 'IU'},
    nombres={'IU': 'IU-Verdes', 'MR-VE': 'MR-VE', 'CLI-AS': 'CLI-AS', 'PODEMOS EQUO': 'Podemos-Equo'},
    lista_g1='la del PP de Fulgencio Gil',
    investidura=(f'El PP sacó 11 de los 25 concejales, a dos de la mayoría absoluta. Fulgencio Gil fue elegido alcalde y {lk(LOR_23, "gobierna en coalición con Vox")}, '
                 f'que tiene 4.'),
    h2_alcaldes='El PSOE hasta 2007; el PP desde entonces, salvo 2019',
    alcaldes_txt=[
        f'El PSOE gobernó Lorca de 1979 a 2007, con José López Fuentes, Miguel Navarro y Francisco Collado, entre otros. Francisco Jódar (PP) fue alcalde de 2007 a 2017 '
        f'y Fulgencio Gil, de 2017 a 2019. En 2019 el PP fue la lista más votada, pero gobernó Diego José Mateos (PSOE). Gil volvió a la alcaldía en 2023 '
        f'({lk(LOR_WIKI, "anexo de alcaldes de Lorca")}).'],
    alcaldes=[('José López Fuentes', 'PSOE', 'PSOE', '1979', '1983'), ('José Antonio Gallego', 'PSOE', 'PSOE', '1983', '1993'),
              ('Miguel Navarro', 'PSOE', 'PSOE', '1993', '2006'), ('Francisco Collado', 'PSOE', 'PSOE', '2006', '2007'),
              ('Francisco Jódar', 'PP', 'PP', '2007', '2017'), ('Fulgencio Gil', 'PP', 'PP', '2017', '2019'),
              ('Diego José Mateos', 'PSOE', 'PSOE', '2019', '2023'), ('Fulgencio Gil', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(LOR_WIKI, 'Wikipedia, alcaldes de Lorca'), (LOR_23, 'BORM (2024)')]),
    fuentes=[(LOR_WIKI, 'Wikipedia, anexo de alcaldes de Lorca'), (LOR_23, 'BORM, decreto de la alcaldía sobre el gobierno de PP y Vox (2024)')],
    faq_alcalde='Fulgencio Gil (PP), alcalde desde 2023 y antes de 2017 a 2019. Gobierna en coalición con Vox.',
    titulo=lambda x: f'El PP ganó Lorca por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna con Vox',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y el PSOE, el {x["p1"](x["C"]["m23_g2_pct"])} %. Vox, con el '
                          f'{x["p1"](x["C"]["m23_VOX_pct"])} % y 4 concejales, entró en el gobierno de Fulgencio Gil.'),
    tuit=lambda x: (f'Lorca, mayo de 2023: el PP gana por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna con Vox. En el 29N, Vox sacó allí el '
                    f'{x["p1"](x["C"]["g26_VOX_pct"])} %.\n\nEl mapa, sección a sección:'),
)


# ===== TANDA 8 (de la 71 a la 80)
# -------------------------------------------------------------------------------------------------------- LAS ROZAS
LRZ_WIKI = 'https://es.wikipedia.org/wiki/Las_Rozas_de_Madrid'
ciudad_generica(
    '28127', slug='las-rozas-municipales-23m', encuestas='las-rozas', lugar='Las Rozas',
    alias={'MM-VQ LAS ROZAS': 'MM', 'MMLAS ROZAS': 'MM', 'IU - PODEMOS - AV': 'IUP', 'PODEMOS IU EQUO': 'IUP', 'CPLR': 'CPLR'},
    nombres={'MM': 'Más Madrid', 'IUP': 'Podemos-IU', 'CPLR': 'Contigo por Las Rozas'},
    lista_g1='la del PP de José de la Uz',
    investidura=f'Con 18 de los 25 concejales, el PP tiene mayoría absoluta, y José de la Uz {lk(TO_MAD23, "siguió de alcalde en 2023")}.',
    h2_alcaldes='El PSOE hasta 1995; el PP desde entonces',
    alcaldes_txt=[
        f'El PSOE gobernó Las Rozas de 1979 a 1995, con Jesús Zúñiga como alcalde desde 1983. Desde 1995 gobierna el PP: Bonifacio de Santiago, hasta 2011; José '
        f'Ignacio Fernández Rubio, hasta 2015, y José de la Uz ({lk(LRZ_WIKI, "Wikipedia, Las Rozas de Madrid")}).'],
    alcaldes=[('Jesús Zúñiga', 'PSOE', 'PSOE', '1983', '1995'),
              ('Bonifacio de Santiago', 'PP', 'PP', '1995', '2011'), ('José Ignacio Fernández Rubio', 'PP', 'PP', '2011', '2015'),
              ('José de la Uz', 'PP', 'PP', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(LRZ_WIKI, 'Wikipedia, Las Rozas de Madrid'), (TO_MAD23, 'The Objective (19-6-2023)')]),
    fuentes=[(LRZ_WIKI, 'Wikipedia, Las Rozas de Madrid (alcaldes desde 1979)'), (TO_MAD23, 'The Objective, los alcaldes de la Comunidad de Madrid (19-6-2023)')],
    faq_alcalde='José de la Uz (PP), alcalde desde 2015. En 2023 el PP sacó 18 de los 25 concejales.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Las Rozas, con el {x["p1"](x["C"]["m23_g1_pct"])} %',
    entradilla=lambda x: (f'El PP de José de la Uz sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 18 de 25 concejales. Vox fue segundo, con el '
                          f'{x["p1"](x["C"]["m23_g2_pct"])} %. En el 29N, el PP sacó el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Las Rozas, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones, con el {x["p1"](x["C"]["m23_g1_pct"])} % y 18 de 25 concejales.\n\n'
                    'El mapa, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------- SANT CUGAT
STC_WIKI = "https://ca.wikipedia.org/wiki/Llista_d'alcaldes_de_Sant_Cugat_del_Vallès"
STC_19 = 'https://naciodigital.cat/el-tripartit-liderat-per-erc-acaba-amb-tres-decades-de-jxcat-a-sant-cugat.html'
ciudad_generica(
    '08205', slug='sant-cugat-municipales-23m',
    actualizado='2026-12-12 13:00',
    correcciones='12-12-2026: el gráfico y la tabla de las municipales anteriores a 2019 rotulaban como «Junts» los resultados de CiU. Ahora dicen CiU. Las cifras no cambian. 12-12-2026, 13:00: en las generales, la victoria de 2015 (Democràcia i Llibertat) no fue de CiU; ahora se atribuye al espacio de CiU y Junts. Las cifras no cambian.', encuestas='sant-cugat-del-valles', lugar='Sant Cugat del Vallès', corto_nombre='Sant Cugat',
    **{**CAT, 'hist_nombres': {'PSOE': 'el PSC', 'JUNTS': 'CiU y Junts'}},
    alias={'SCECP - C': 'COMUNS', 'ICV - EUIA': 'COMUNS', 'CUP - CAV -': 'CUP', 'CUP-AMUNT': 'CUP', 'CUP - AMUNT': 'CUP'},
    nombres={'PSOE': 'PSC', 'JUNTS': 'Junts', 'CM': 'Junts', 'COMUNS': 'Sant Cugat en Comú', 'CUP': 'la CUP'},
    lista_g1='la de Junts de Josep Maria Vallès',
    record_nombre='CiU',
    investidura=(f'Junts, la lista más votada, recuperó la alcaldía: Josep Maria Vallès es alcalde desde el 17 de junio de 2023. De 2019 a 2023 había gobernado '
                 f'{lk(STC_19, "un tripartito de ERC, PSC y CUP")} con Mireia Ingla (ERC).'),
    h2_alcaldes='CiU y Junts, salvo de 2019 a 2023',
    alcaldes_txt=[
        f'El PSC gobernó Sant Cugat de 1979 a 1987. Desde 1987 gobernó CiU: Joan Aymerich, Lluís Recoder, Mercè Conesa y Carmela Fortuny. En 2019 Junts fue la lista '
        f'más votada, pero fue alcaldesa Mireia Ingla, de ERC. En 2023 la alcaldía volvió a Junts con Josep Maria Vallès '
        f'({lk(STC_WIKI, "Viquipèdia, alcaldes de Sant Cugat")}).'],
    alcaldes=[('Àngel Casas', 'PSC', 'PSOE', '1979', '1983'), ('Josep Oriol Nicolau', 'PSC', 'PSOE', '1983', '1987'),
              ('Joan Aymerich', 'CiU', 'JUNTS', '1987', '1999'), ('Lluís Recoder', 'CiU', 'JUNTS', '1999', '2010'),
              ('Mercè Conesa', 'CiU', 'JUNTS', '2010', '2018'), ('Carmela Fortuny', 'CiU', 'JUNTS', '2018', '2019'),
              ('Mireia Ingla', 'ERC', 'ERC', '2019', '2023'), ('Josep Maria Vallès', 'Junts', 'JUNTS', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(STC_WIKI, 'Viquipèdia, alcaldes de Sant Cugat'), (STC_19, 'Nació Digital (2019)')]),
    fuentes=[(STC_WIKI, "Viquipèdia, llista d'alcaldes de Sant Cugat del Vallès"), (STC_19, 'Nació Digital, el tripartito de ERC acaba con tres décadas de JxCat (2019)')],
    faq_alcalde='Josep Maria Vallès (Junts), alcalde desde junio de 2023. Junts sacó 9 de los 25 concejales.',
    titulo=lambda x: f'Junts ganó en {_sec(x, "JUNTS")} de las {x["C"]["secciones"]} secciones de Sant Cugat; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'Junts sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 25 concejales, y Josep Maria Vallès es alcalde. En el 29N, el PP '
                          f'fue el más votado en Sant Cugat, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Sant Cugat, mayo de 2023: Junts gana en {_sec(x, "JUNTS")} de las {x["C"]["secciones"]} secciones.\n'
                    f'Sant Cugat, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- CÁCERES
CAC_WIKI = WIKI_ALC + 'Cáceres'
CAC_23 = 'https://www.que.es/2023/06/02/rafael-mateos-gobernara/'
CAC_26 = 'https://www.eldiario.es/extremadura/caceres/pp-vox-pactan-cuentas-caceres-2026-nuevas-rebajas-fiscales-ayudas-natalidad_1_13193263.html'
ciudad_generica(
    '10037', slug='caceres-municipales-23m', encuestas='caceres', lugar='Cáceres',
    alias={'PODEMOS-IU-AV -UNIDAS': 'UP', 'PODEMOS - I': 'UP', 'CACERES VIVA': 'CV'},
    nombres={'UP': 'Unidas Podemos', 'CV': 'Cáceres Viva', 'CAC': 'Cáceres para Todos'},
    lista_g1='la del PP de Rafael Mateos',
    investidura=(f'Rafael Mateos (PP) es alcalde desde junio de 2023 y {lk(CAC_23, "anunció que gobernaría en minoría")}, con 11 de los 25 concejales. Vox, con 2, '
                 f'{lk(CAC_26, "ha pactado con el PP los presupuestos de 2026")}.'),
    h2_alcaldes='PP y PSOE se alternan desde 1995',
    alcaldes_txt=[
        f'UCD gobernó Cáceres de 1979 a 1983 y el PSOE, de 1983 a 1995, con Juan Iglesias y Carlos Sánchez Polo, aunque en 1991 la lista más votada fue la del PP. '
        f'Después: José María Saponi (PP), de 1995 a 2007; Carmen Heras (PSOE), de 2007 a 2011, también sin ser la lista más votada; Elena Nevado (PP), de 2011 a '
        f'2019; Luis Salaya (PSOE), de 2019 a 2023, y Rafael Mateos (PP) ({lk(CAC_WIKI, "anexo de alcaldes de Cáceres")}).'],
    alcaldes=[('Luis González Cascos', 'UCD', 'UCD', '1979', '1983'), ('Juan Iglesias Marcelo', 'PSOE', 'PSOE', '1983', '1987'),
              ('Carlos Sánchez Polo', 'PSOE', 'PSOE', '1987', '1995'), ('José María Saponi', 'PP', 'PP', '1995', '2007'),
              ('Carmen Heras', 'PSOE', 'PSOE', '2007', '2011'), ('Elena Nevado', 'PP', 'PP', '2011', '2019'),
              ('Luis Salaya', 'PSOE', 'PSOE', '2019', '2023'), ('Rafael Mateos', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(CAC_WIKI, 'Wikipedia, alcaldes de Cáceres'), (CAC_23, 'Qué! (2023)')]),
    fuentes=[(CAC_WIKI, 'Wikipedia, anexo de alcaldes de Cáceres'), (CAC_23, 'Qué!, Mateos gobernará en minoría (2-6-2023)'),
             (CAC_26, 'elDiario.es, PP y Vox pactan las cuentas de 2026')],
    faq_alcalde='Rafael Mateos (PP), alcalde desde junio de 2023, en minoría con 11 de los 25 concejales.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Cáceres y recuperó la alcaldía',
    entradilla=lambda x: (f'El PP de Rafael Mateos sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y el PSOE, el {x["p1"](x["C"]["m23_g2_pct"])} %: 11 '
                          f'concejales y 10. Cuatro años antes había ganado el PSOE. En el 29N, el PP ganó en {_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Cáceres, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y el PSOE, en {_sec(x, "PSOE")}.\n\n'
                    'El mapa, sección a sección, y los alcaldes desde 1979:'),
)

# ------------------------------------------------------------------------------------------------------------- MIJAS
MIJ_WIKI = 'https://es.wikipedia.org/wiki/Mijas'
MIJ_23 = 'https://theobjective.com/espana/politica/2023-10-19/pp-censura-mijas-psoe/'
ciudad_generica(
    '29070', slug='mijas-municipales-23m', encuestas='mijas', lugar='Mijas',
    alias={'POR MI PUEBLO': 'PMP', 'CON ANDALUCÍA': 'CA', 'CSSPTT': 'CSSP', 'MIJAS GANA': 'MG'},
    nombres={'PMP': 'Por Mi Pueblo', 'CA': 'Con Andalucía', 'CSSP': 'Costa del Sol Sí Puede', 'MG': 'Mijas Gana', 'MVM': 'MVM'},
    lista_g1='la del PSOE de José Antonio González',
    investidura=(f'El socialista José Antonio González siguió de alcalde en junio de 2023, pero en octubre {lk(MIJ_23, "PP, Vox y el concejal de Por Mi Pueblo presentaron una moción de censura")}, '
                 f'que salió el 2 de noviembre: Ana Mata (PP) es alcaldesa con los 9 concejales del PP, los 3 de Vox y el de Por Mi Pueblo, 13 de 25.'),
    h2_alcaldes='Cuatro alcaldes desde 2011',
    alcaldes_txt=[
        f'El PSOE gobernó Mijas de 1979 a 2011, con Antonio Maldonado hasta 1997. Después: Ángel Nozal (PP), de 2011 a 2015; Juan Carlos Maldonado (Ciudadanos), de '
        f'2015 a 2019, aunque la lista más votada fue la del PP; José Antonio González (PSOE), de 2019 a 2023, también con el PP como lista más votada, y Ana Mata (PP), '
        f'desde la moción de noviembre de 2023 ({lk(MIJ_WIKI, "Wikipedia, Mijas")}).'],
    alcaldes=[('Antonio Maldonado', 'PSOE', 'PSOE', '1979', '1997'), ('Agustín Moreno', 'PSOE', 'PSOE', '1997', '2007'),
              ('Antonio Sánchez', 'PSOE', 'PSOE', '2007', '2011'), ('Ángel Nozal', 'PP', 'PP', '2011', '2015'),
              ('Juan Carlos Maldonado', 'Ciudadanos', 'CS', '2015', '2019'), ('José Antonio González', 'PSOE', 'PSOE', '2019', '2023'),
              ('Ana Mata', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(MIJ_WIKI, 'Wikipedia, Mijas'), (MIJ_23, 'The Objective (2023)')]),
    fuentes=[(MIJ_WIKI, 'Wikipedia, Mijas (alcaldes desde 1979)'), (MIJ_23, 'The Objective, el PP presenta una moción de censura en Mijas (19-10-2023)')],
    faq_alcalde='Ana Mata (PP), alcaldesa desde noviembre de 2023 por una moción de censura con Vox y Por Mi Pueblo. En mayo de 2023 la lista más votada fue la del PSOE.',
    titulo=lambda x: f'El PSOE ganó Mijas por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna el PP tras una moción',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y el PP, el {x["p1"](x["C"]["m23_g2_pct"])} %. Una moción de censura '
                          f'hizo alcaldesa a Ana Mata en noviembre. En el 29N, el PP ganó en {_sec(x, "PP", "g26")} secciones y Vox, en {_sec(x, "VOX", "g26")}.'),
    tuit=lambda x: (f'Mijas, mayo de 2023: el PSOE gana por {_n(x, x["C"]["m23_dif_votos"])} votos. Noviembre: una moción hace alcaldesa a Ana Mata, del PP.\n'
                    f'Mijas, 29N: Vox gana en {_sec(x, "VOX", "g26")} secciones.\n\nEl mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------- GUADALAJARA
GUA_WIKI = 'https://en.wikipedia.org/wiki/Antonio_Rom%C3%A1n_Jasanada'
GUA_ANX = WIKI_ALC + 'Guadalajara'
GUA_23 = 'https://www.eldiario.es/castilla-la-mancha/politica/pp-vox-inician-negociaciones-llegar-pacto-gobierno-guadalajara_1_10280283.html'
GUA_23B = 'https://www.eldiario.es/castilla-la-mancha/politica/teniente-alcalde-guadalajara-vox-contrata-hermano-coordinador-3-691-euros-brutos-mes_1_10374637.html'
ciudad_generica(
    '19130', slug='guadalajara-municipales-23m', encuestas='guadalajara-ciudad', lugar='Guadalajara',
    alias={'A GUADALAJARA HAY QUE QUERERLA': 'AGHQQ', 'A Guadalajara Hay Que Quererla': 'AGHQQ', 'UNIDAS-PODEMOS-IU-AV': 'UP', 'Podemos-IU': 'UP'},
    nombres={'AGHQQ': 'A Guadalajara Hay Que Quererla', 'UP': 'Unidas Podemos', 'AHORA': 'Ahora Guadalajara', 'GANEMOS': 'Ganemos'},
    cortos={'AGHQQ': 'AGHQQ'},
    lista_g1='la del PSOE de Alberto Rojo',
    investidura=(f'El PSOE se quedó a dos concejales de la mayoría. {lk(GUA_23, "PP y Vox negociaron")} y Ana Guarinos (PP) fue elegida alcaldesa con sus 13 concejales, '
                 f'9 y 4, en un gobierno {lk(GUA_23B, "con un teniente de alcalde de Vox")}.'),
    h2_alcaldes='La lista más votada no siempre gobierna',
    alcaldes_txt=[
        f'Javier de Irízar (PSOE) fue alcalde de 1979 a 1991. En 1991 la lista más votada fue la del PP, pero fue alcaldesa Blanca Calvo, de IU, hasta 1992, y José María '
        f'Bris (PP) gobernó desde 1992. En 2003 el PP volvió a ser la lista más votada y fue alcalde Jesús Alique (PSOE), hasta 2007. Antonio Román (PP) lo fue de 2007 '
        f'a 2019 ({lk(GUA_WIKI, "Wikipedia, Antonio Román")}); Alberto Rojo (PSOE), de 2019 a 2023, y desde 2023, Ana Guarinos (PP) '
        f'({lk(GUA_ANX, "anexo de alcaldes de Guadalajara")}).'],
    alcaldes=[('Javier de Irízar', 'PSOE', 'PSOE', '1979', '1991'), ('Blanca Calvo', 'IU', 'IU', '1991', '1992'),
              ('José María Bris', 'PP', 'PP', '1992', '2003'), ('Jesús Alique', 'PSOE', 'PSOE', '2003', '2007'),
              ('Antonio Román', 'PP', 'PP', '2007', '2019'), ('Alberto Rojo', 'PSOE', 'PSOE', '2019', '2023'),
              ('Ana Guarinos', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(GUA_ANX, 'Wikipedia, alcaldes de Guadalajara'), (GUA_WIKI, 'Wikipedia, Antonio Román'), (GUA_23, 'elDiario.es (2023)')]),
    fuentes=[(GUA_ANX, 'Wikipedia, anexo de alcaldes de Guadalajara (sus fechas de 2003 a 2011 están desplazadas un mandato)'), (GUA_WIKI, 'Wikipedia, Antonio Román, alcalde de 2007 a 2019'), (GUA_23, 'elDiario.es, PP y Vox negocian el gobierno de Guadalajara (2023)'),
             (GUA_23B, 'elDiario.es, el teniente de alcalde de Vox (2023)')],
    faq_alcalde='Ana Guarinos (PP), alcaldesa desde 2023 con los votos de PP y Vox, aunque la lista más votada fue la del PSOE.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Guadalajara y gobierna el PP con Vox',
    entradilla=lambda x: (f'El PSOE de Alberto Rojo sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales; el PP, el '
                          f'{x["p1"](x["C"]["m23_g2_pct"])} % y 9, y Vox, 4. En el 29N, el PP ganó en {_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Guadalajara, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones. Alcaldesa: Ana Guarinos, del PP, con Vox.\n'
                    f'Guadalajara, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\nEl mapa de las dos elecciones:'),
)

# ---------------------------------------------------------------------------------------------------------- CORNELLÀ
COR_WIKI = "https://ca.wikipedia.org/wiki/Llista_d'alcaldes_de_Cornellà_de_Llobregat"
ciudad_generica(
    '08073', slug='cornella-municipales-23m', encuestas='cornella-de-llobregat', lugar='Cornellà de Llobregat', corto_nombre='Cornellà', **CAT,
    alias={'CECP - C': 'COMUNS', 'CEC-CPC': 'COMUNS', 'EC-MC-ECG': 'COMUNS', 'ERC-EUIA-AM': 'ERC', 'ERC / AM': 'ERC', 'ERC-AM': 'ERC'},
    nombres={'PSOE': 'PSC', 'COMUNS': 'Cornellà en Comú', 'ICV-EUiA-EP': 'ICV-EUiA', 'JUNTS': 'Junts'},
    lista_g1='la del PSC de Antonio Balmón',
    investidura='Con 13 de los 25 concejales, el PSC tiene mayoría absoluta, y Antonio Balmón siguió de alcalde en 2023 sin necesidad de los votos de otros grupos.',
    h2_alcaldes='Tres alcaldes desde 1979',
    alcaldes_txt=[
        f'Frederic Prieto, del PSUC, fue alcalde de 1979 a 1985. Desde entonces gobierna el PSC: José Montilla, de 1985 a 2004, cuando se fue al Gobierno de España, y '
        f'Antonio Balmón ({lk(COR_WIKI, "Viquipèdia, alcaldes de Cornellà")}).'],
    alcaldes=[('Frederic Prieto', 'PSUC', 'IU', '1979', '1985'), ('José Montilla', 'PSC', 'PSOE', '1985', '2004'),
              ('Antonio Balmón', 'PSC', 'PSOE', '2004', 'en el cargo')],
    fuente_alcaldes=_fa([(COR_WIKI, 'Viquipèdia, alcaldes de Cornellà')]),
    fuentes=[(COR_WIKI, "Viquipèdia, llista d'alcaldes de Cornellà de Llobregat")],
    faq_alcalde='Antonio Balmón (PSC), alcalde desde 2004. En 2023 el PSC sacó 13 de los 25 concejales.',
    titulo=lambda x: f'El PSC ganó en las {x["C"]["secciones"]} secciones de Cornellà, en las municipales y en el 29N',
    entradilla=lambda x: (f'El PSC de Antonio Balmón sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 13 de 25 concejales; ERC, segunda, el '
                          f'{x["p1"](x["C"]["m23_g2_pct"])} %. En el 29N, el PSC sacó el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Cornellà: el PSC gana en las {x["C"]["secciones"]} secciones en las municipales de 2023 y en el 29N.\n\n'
                    'Tres alcaldes desde 1979. El mapa, sección a sección:'),
)

# ---------------------------------------------------------------------------------------------------------- EL EJIDO
EJI_WIKI = 'https://es.wikipedia.org/wiki/El_Ejido'
EJI_26 = 'https://www.andaluciainformacion.es/articulo/almeria/andalucia-almeria-julia-ibanez-toma-posesion-como-alcaldesa-ejido-seremos-cercanos-humildes-ambiciosos/202607311611053446429.html'
ciudad_generica(
    '04902', slug='el-ejido-municipales-23m', encuestas='el-ejido', lugar='El Ejido',
    alias={'ALM': 'ALMERÍA AVANZA', 'V.DEELEJIDO': 'VEJ', 'CON ANDALUCÍA': 'CA', 'PARA LA GEN': 'PLG', 'PARA LA GENTE': 'PLG'},
    nombres={'ALMERÍA AVANZA': 'Almería Avanza', 'VEJ': 'Vecinos de El Ejido', 'CA': 'Con Andalucía', 'PLG': 'Para la Gente', 'PDEAL': 'el Partido de Almería'},
    cortos={'PDEAL': 'PdeAL'},
    lista_g1='la del PP de Francisco Góngora',
    investidura=(f'Con 14 de los 25 concejales, el PP tiene mayoría absoluta, y Francisco Góngora siguió de alcalde en 2023. En julio de 2026 dejó el cargo para ser '
                 f'delegado de la Junta en Almería, y {lk(EJI_26, "Julia Ibáñez (PP) fue elegida alcaldesa")} con 15 de los 24 votos emitidos.'),
    h2_alcaldes='Enciso, Góngora e Ibáñez',
    alcaldes_txt=[
        f'Juan Callejón (PSOE) fue alcalde de 1983 a 1991. Juan Enciso lo fue de 1991 a 2011: hasta 2007 con el PP y después con su propio partido, el Partido de Almería, '
        f'la lista más votada en 2007. En 2009 fue encarcelado en la Operación Poniente. Francisco Góngora (PP) fue alcalde de 2011 a 2026, y desde julio de 2026 lo '
        f'es Julia Ibáñez, la primera alcaldesa de El Ejido ({lk(EJI_WIKI, "Wikipedia, El Ejido")}).'],
    alcaldes=[('Juan Callejón', 'PSOE', 'PSOE', '1983', '1991'), ('Juan Enciso', 'PP', 'PP', '1991', '2007'),
              ('Juan Enciso', 'Partido de Almería', 'LOCAL', '2007', '2011'), ('Francisco Góngora', 'PP', 'PP', '2011', '2026'),
              ('Julia Ibáñez', 'PP', 'PP', '2026', 'en el cargo')],
    fuente_alcaldes=_fa([(EJI_WIKI, 'Wikipedia, El Ejido'), (EJI_26, 'Andalucía Información (2026)')]),
    fuentes=[(EJI_WIKI, 'Wikipedia, El Ejido (alcaldes)'), (EJI_26, 'Andalucía Información, Ibáñez toma posesión (31-7-2026)')],
    faq_alcalde='Julia Ibáñez (PP), alcaldesa desde el 31 de julio de 2026, cuando sustituyó a Francisco Góngora. El PP tiene 14 de los 25 concejales.',
    titulo=lambda x: f'El PP ganó El Ejido con el {x["p1"](x["C"]["m23_g1_pct"])} % y Vox fue segundo; en el 29N, Vox ganó en {_sec(x, "VOX", "g26")} secciones',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 25 concejales, y Vox, el {x["p1"](x["C"]["m23_g2_pct"])} %. En el '
                          f'29N, el PP ganó en {_sec(x, "PP", "g26")} secciones; Vox, en {_sec(x, "VOX", "g26")}, y el PSOE, en {_sec(x, "PSOE", "g26")}.'),
    tuit=lambda x: (f'El Ejido, mayo de 2023: el PP saca el {x["p1"](x["C"]["m23_g1_pct"])} % y Vox, el {x["p1"](x["C"]["m23_g2_pct"])} %.\n'
                    f'El Ejido, 29N: Vox gana en {_sec(x, "VOX", "g26")} secciones.\n\nEl mapa de las dos elecciones:'),
)

# ----------------------------------------------------------------------------------------------------------- TORRENT
TOR_WIKI = 'https://es.wikipedia.org/wiki/Torrent_(Valencia)'
TOR_23 = 'https://valenciaplaza.com/pp-vox-acuerdan-pacto-gobierno-torrent-amparo-folgado-alcaldesa'
TOR_25 = 'https://www.esdiario.com/comunidad-valenciana/valencia/250423/157705/lider-vox-torrent-abandona-partido-seguira-gobierno-municipal.html'
ciudad_generica(
    '46244', slug='torrent-municipales-23m', encuestas='torrent', lugar='Torrent',
    alias={'ACORD PER GUANYAR': 'COMPROMÍS', 'COMPROMÍS M': 'COMPROMÍS', '+XTORRENT - DECIDIX': 'XT', 'GT-EUPV-EV-': 'GT'},
    nombres={'COMPROMÍS': 'Compromís', 'XT': 'Més per Torrent', 'GT': 'Guanyem Torrent', 'PODEM': 'Podem', 'GANEMOS': 'Ganemos'},
    lista_g1='la del PSOE',
    investidura=(f'El PSOE se quedó a tres concejales de la mayoría. {lk(TOR_23, "PP y Vox pactaron un gobierno")} y Amparo Folgado (PP) volvió a ser alcaldesa, con los 9 '
                 f'concejales del PP y los 4 de Vox. En abril de 2025, {lk(TOR_25, "el portavoz de Vox, Guillermo Alonso, dejó el partido")} y pasó a concejal no adscrito, sin salir del gobierno municipal.'),
    h2_alcaldes='Jesús Ros, dos veces alcalde',
    alcaldes_txt=[
        f'El PSOE gobernó Torrent de 1979 a 2007: Rafael Marín y, de 1987 a 2004, Jesús Ros. María José Catalá (PP) fue alcaldesa de 2007 a 2012 y Amparo Folgado, de 2012 '
        f'a 2015. En 2015 el PP fue la lista más votada, pero Ros volvió a la alcaldía hasta 2023. En 2023 fue al revés: ganó el PSOE y gobierna Folgado '
        f'({lk(TOR_WIKI, "Wikipedia, Torrent")}).'],
    alcaldes=[('Rafael Marín', 'PSOE', 'PSOE', '1979', '1987'), ('Jesús Ros', 'PSOE', 'PSOE', '1987', '2004'),
              ('José Bresó', 'PSOE', 'PSOE', '2004', '2007'), ('María José Catalá', 'PP', 'PP', '2007', '2012'),
              ('Amparo Folgado', 'PP', 'PP', '2012', '2015'), ('Jesús Ros', 'PSOE', 'PSOE', '2015', '2023'),
              ('Amparo Folgado', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(TOR_WIKI, 'Wikipedia, Torrent'), (TOR_23, 'Valencia Plaza (2023)')]),
    fuentes=[(TOR_WIKI, 'Wikipedia, Torrent (alcaldes desde 1979)'), (TOR_23, 'Valencia Plaza, pacto de PP y Vox en Torrent (16-6-2023)'),
             (TOR_25, 'ESdiario, el líder de Vox en Torrent deja el partido y seguirá en el gobierno municipal (23-4-2025)')],
    faq_alcalde='Amparo Folgado (PP), alcaldesa desde 2023 con un pacto con Vox, aunque la lista más votada fue la del PSOE. En abril de 2025, el portavoz de Vox dejó el partido y siguió en el gobierno como no adscrito.',
    titulo=lambda x: f'El PSOE ganó Torrent por {_n(x, x["C"]["m23_dif_votos"])} votos y gobierna el PP',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 10 de 25 concejales; el PP, el {x["p1"](x["C"]["m23_g2_pct"])} % y 9. '
                          f'PP y Vox hicieron alcaldesa a Amparo Folgado. En el 29N, el PP ganó en {_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Torrent, mayo de 2023: el PSOE gana por {_n(x, x["C"]["m23_dif_votos"])} votos, pero la alcaldesa es Amparo Folgado, del PP.\n'
                    f'En 2015 había pasado lo contrario.\n\nEl mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------ SAN FERNANDO
SFE_WIKI = 'https://es.wikipedia.org/wiki/San_Fernando_(C%C3%A1diz)'
ciudad_generica(
    '11031', slug='san-fernando-municipales-23m', encuestas='san-fernando', lugar='San Fernando',
    alias={'AxSI': 'AXSI', 'IU ANDALUCÍA': 'IU', 'IULV-CA': 'IU', 'SI SE PUEDE': 'SSP'},
    nombres={'UA': 'Unión por Andalucía', 'AXSI': 'Andalucía por Sí', 'PA': 'el Partido Andalucista', 'SSP': 'Sí Se Puede'},
    cortos={'PA': 'PA', 'AXSI': 'AxSí'},
    lista_g1='la del PSOE de Patricia Cavada',
    investidura='Con 13 de los 25 concejales, el PSOE tiene mayoría absoluta, y Patricia Cavada siguió de alcaldesa en 2023 sin necesidad de los votos de otros grupos.',
    h2_alcaldes='Del Partido Andalucista al PSOE',
    alcaldes_txt=[
        f'Avelino Arias fue alcalde de 1979 a 1989, primero por el Partido Andalucista y desde 1983 por el PSOE. El PA gobernó de 1989 a 2011, con Antonio Moreno y Manuel '
        f'María de Bernardo, aunque en 2007 la lista más votada fue la del PSOE. José Loaiza (PP) fue alcalde de 2011 a 2015, y desde 2015 lo es Patricia Cavada (PSOE) '
        f'({lk(SFE_WIKI, "Wikipedia, San Fernando")}).'],
    alcaldes=[('Avelino Arias', 'PA', 'LOCAL', '1979', '1983'), ('Avelino Arias', 'PSOE', 'PSOE', '1983', '1989'),
              ('Antonio Moreno', 'PA', 'LOCAL', '1989', '2005'), ('Manuel María de Bernardo', 'PA', 'LOCAL', '2005', '2011'),
              ('José Loaiza', 'PP', 'PP', '2011', '2015'), ('Patricia Cavada', 'PSOE', 'PSOE', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(SFE_WIKI, 'Wikipedia, San Fernando')]),
    fuentes=[(SFE_WIKI, 'Wikipedia, San Fernando (alcaldes desde 1979)')],
    faq_alcalde='Patricia Cavada (PSOE), alcaldesa desde 2015. En 2023 el PSOE sacó 13 de los 25 concejales.',
    titulo=lambda x: f'Cavada ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de San Fernando; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'El PSOE de Patricia Cavada sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 13 de 25 concejales. En el 29N, el PP fue el más '
                          f'votado en San Fernando, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'San Fernando, mayo de 2023: el PSOE de Cavada gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n'
                    f'San Fernando, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# ---------------------------------------------------------------------------------------------------------- CHICLANA
CHI_WIKI = 'https://es.wikipedia.org/wiki/Chiclana_de_la_Frontera'
CHI_23 = 'https://diariobahiadecadiz.com/chiclana/investidura-en-chiclana-roman-ofrece-dialogo-prudencia-templanza-y-experiencia-al-volver-a-ser-reelegido-como-alcalde'
ciudad_generica(
    '11015', slug='chiclana-municipales-23m', encuestas='chiclana-de-la-frontera', lugar='Chiclana de la Frontera', corto_nombre='Chiclana',
    alias={'IU ANDALUCIA': 'IU', 'IU-ANDALUCIA': 'IU', 'IULV-CA': 'IU', 'P.C.S.S.P.': 'PCSSP'},
    nombres={'UA': 'Unión por Andalucía', 'GCH': 'Ganemos Chiclana', 'GANEMOS': 'Ganemos Chiclana', 'PCSSP': 'Por Chiclana Sí Se Puede', 'Indt.': 'la candidatura independiente'},
    lista_g1='la del PSOE de José María Román',
    investidura=(f'José María Román (PSOE) {lk(CHI_23, "fue reelegido alcalde con 13 votos")}, los 11 del PSOE y los 2 de IU; PP y Vox votaron a sus candidatos.'),
    h2_alcaldes='Román, alcalde desde 2015',
    alcaldes_txt=[
        f'Agustín Herrero, independiente, fue alcalde de 1979 a 1983, y el PSOE gobernó de 1983 a 2007. Ernesto Marín (PP) fue alcalde de 2007 a 2008, aunque la lista '
        f'más votada había sido la del PSOE, y de 2011 a 2015. José María Román (PSOE) lo fue de 2004 a 2007, de 2008 a 2011 y desde 2015 '
        f'({lk(CHI_WIKI, "Wikipedia, Chiclana de la Frontera")}).'],
    alcaldes=[('Agustín Herrero', 'independiente', 'LOCAL', '1979', '1983'), ('Sebastián Saucedo', 'PSOE', 'PSOE', '1983', '1986'),
              ('José de Mier', 'PSOE', 'PSOE', '1986', '1994'), ('Manuel Jiménez Barrios', 'PSOE', 'PSOE', '1994', '2004'),
              ('José María Román', 'PSOE', 'PSOE', '2004', '2007'), ('Ernesto Marín', 'PP', 'PP', '2007', '2008'),
              ('José María Román', 'PSOE', 'PSOE', '2008', '2011'), ('Ernesto Marín', 'PP', 'PP', '2011', '2015'),
              ('José María Román', 'PSOE', 'PSOE', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(CHI_WIKI, 'Wikipedia, Chiclana'), (CHI_23, 'Diario Bahía de Cádiz (2023)')]),
    fuentes=[(CHI_WIKI, 'Wikipedia, Chiclana de la Frontera (alcaldes)'), (CHI_23, 'Diario Bahía de Cádiz, investidura de Román (17-6-2023)')],
    faq_alcalde='José María Román (PSOE), alcalde desde 2015 y antes de 2004 a 2007 y de 2008 a 2011. En 2023 fue reelegido con los votos del PSOE y de IU.',
    titulo=lambda x: f'Román ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Chiclana; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'El PSOE de José María Román sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales, y gobierna con el apoyo de IU. '
                          f'En el 29N, el PP fue el más votado en Chiclana, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Chiclana, mayo de 2023: el PSOE de Román gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n'
                    f'Chiclana, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# ===== TANDA 9 (de la 81 a la 90; Nacho, 12-12-2026: «Haz otros 50», «Haz 500»)
# ------------------------------------------------------------------------------------------------- POZUELO DE ALARCÓN
POZ_WIKI = 'https://es.wikipedia.org/wiki/Pozuelo_de_Alarc%C3%B3n'
ciudad_generica(
    '28115', slug='pozuelo-de-alarcon-municipales-23m', fecha='2026-12-12', encuestas='pozuelo-de-alarcon', lugar='Pozuelo de Alarcón', corto_nombre='Pozuelo',
    alias={'SPOZ': 'SOMOS', 'VporP': 'VPORP', 'C.D.L.': 'CDL'},
    nombres={'SOMOS': 'Más Madrid-Somos Pozuelo-IU', 'VPORP': 'Vecinos por Pozuelo', 'PODEMOS-AV': 'Podemos'},
    cortos={'SOMOS': 'Somos Pozuelo'},
    lista_g1='la del PP de Paloma Tejero',
    investidura=(f'Paloma Tejero (PP) {lk(TO_MAD23, "fue elegida alcaldesa en 2023")} con la mayoría absoluta de su partido: 17 de los 25 concejales.'),
    h2_alcaldes='El PP gobierna desde 1983',
    alcaldes_txt=[
        f'Juan Carlos García de la Rasilla (UCD) fue el primer alcalde de la democracia. Desde 1983 ha gobernado siempre AP y después el PP: José Martín-Crespo, '
        f'de 1983 a 2003; Jesús Sepúlveda, de 2003 a 2009; Gonzalo Aguado, Paloma Adrados y, de 2015 a 2023, Susana Pérez Quislant ({lk(POZ_WIKI, "Wikipedia, Pozuelo de Alarcón")}).'],
    alcaldes=[('Juan Carlos García de la Rasilla', 'UCD', 'UCD', '1979', '1983'), ('José Martín-Crespo', 'AP y PP', 'PP', '1983', '2003'),
              ('Jesús Sepúlveda', 'PP', 'PP', '2003', '2009'), ('Gonzalo Aguado', 'PP', 'PP', '2009', '2011'), ('Paloma Adrados', 'PP', 'PP', '2011', '2015'),
              ('Susana Pérez Quislant', 'PP', 'PP', '2015', '2023'), ('Paloma Tejero', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(POZ_WIKI, 'Wikipedia, Pozuelo de Alarcón'), (TO_MAD23, 'The Objective (19-6-2023)')]),
    fuentes=[(POZ_WIKI, 'Wikipedia, Pozuelo de Alarcón (alcaldes desde 1979)'), (TO_MAD23, 'The Objective, los alcaldes de la Comunidad de Madrid (19-6-2023)')],
    faq_alcalde='Paloma Tejero (PP), alcaldesa desde 2023. En las municipales de 2023 el PP sacó 17 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Pozuelo, que gobierna desde 1983',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 17 de 25 concejales. En el 29N fue también el más votado, '
                          f'con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Pozuelo de Alarcón, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\n\n'
                    'Gobierna desde 1983. El mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------- EL PUERTO DE SANTA MARÍA
EPU_WIKI = 'https://es.wikipedia.org/wiki/El_Puerto_de_Santa_Mar%C3%ADa'
EPU_23 = 'https://diariobahiadecadiz.com/el-puerto/investidura-en-el-puerto-beardo-es-relegido-alcalde-llama-a-sumar-mayoria-sobresaliente'
ciudad_generica(
    '11027', slug='el-puerto-de-santa-maria-municipales-23m', fecha='2026-12-12', encuestas='el-puerto-de-santa-maria', lugar='El Puerto de Santa María', corto_nombre='El Puerto',
    alias={'IP': 'IP', 'I.P.': 'IP', 'IU ANDALUCÍA': 'IU', 'ADELANTE': 'ADELANTE'},
    nombres={'UP': 'Unión Portuense', 'IP': 'Independientes Portuenses', 'IU': 'IU', 'ADELANTE ANDALUCÍA': 'Adelante Andalucía', 'EP100X100': 'El Puerto 100x100',
             'ADELANTE': 'Adelante El Puerto'},
    lista_g1='la del PP de Germán Beardo',
    investidura=(f'Germán Beardo (PP), alcalde desde 2019, {lk(EPU_23, "fue reelegido en 2023")} con la mayoría absoluta de su partido: 14 de los 25 concejales.'),
    h2_alcaldes='Del PCE al PP, con quince años de Hernán Díaz',
    alcaldes_txt=[
        f'El PCE gobernó El Puerto de 1979 a 1986, con Antonio Álvarez y Rafael Gómez Ojeda, y el PSOE hasta 1991. Hernán Díaz, de Ciudadanos Portuenses, fue alcalde '
        f'de 1991 a 2006. El PP llegó en 2007 con Enrique Moresco; David de la Encina (PSOE) gobernó de 2015 a 2019, y desde 2019 es alcalde Germán Beardo (PP), '
        f'que entonces lo fue con los votos de Ciudadanos ({lk(EPU_WIKI, "Wikipedia, El Puerto de Santa María")}).'],
    alcaldes=[('Antonio Álvarez Herrera', 'PCE', 'IU', '1979', '1981'), ('Rafael Gómez Ojeda', 'PCE', 'IU', '1981', '1986'),
              ('Juan Manuel Torres Ramírez', 'PSOE', 'PSOE', '1986', '1991'), ('Hernán Díaz Cortés', 'Ciudadanos Portuenses', 'LOCAL', '1991', '2006'),
              ('Fernando Gago', 'Ciudadanos Portuenses', 'LOCAL', '2006', '2007'), ('Enrique Moresco', 'PP', 'PP', '2007', '2014'),
              ('Alfonso Candón', 'PP', 'PP', '2014', '2015'), ('David de la Encina', 'PSOE', 'PSOE', '2015', '2019'), ('Germán Beardo', 'PP', 'PP', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(EPU_WIKI, 'Wikipedia, El Puerto de Santa María'), (EPU_23, 'Diario Bahía de Cádiz (2023)')]),
    fuentes=[(EPU_WIKI, 'Wikipedia, El Puerto de Santa María (alcaldes desde 1979)'), (EPU_23, 'Diario Bahía de Cádiz, Beardo, reelegido alcalde (2023)')],
    faq_alcalde='Germán Beardo (PP), alcalde desde 2019. En las municipales de 2023 el PP sacó 14 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de El Puerto; en el 29N, el PSOE ganó en {_sec(x, "PSOE", "g26")}',
    entradilla=lambda x: (f'El PP de Germán Beardo sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 25 concejales, la mayoría absoluta. En el 29N '
                          f'fue también el más votado, pero el PSOE ganó en {_sec(x, "PSOE", "g26")} secciones.'),
    tuit=lambda x: (f'El Puerto de Santa María, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones.\nEl Puerto, 29N: el PSOE gana en {_sec(x, "PSOE", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------------- ARONA
ARO_WIKI = 'https://es.wikipedia.org/wiki/Arona_(Santa_Cruz_de_Tenerife)'
ARO_23 = 'https://rtvc.es/cc-pp-y-mas-por-arona-pactan-en-arona/'
ARO_25 = 'https://rtvc.es/la-alcaldesa-de-arona-destituye-a-los-concejales-de-mas-por-arona/'
ARO_25V = 'https://tenerifeweekly.com/2025/01/30/pp-and-cc-put-vox-for-the-first-time-in-a-government-in-tenerife'
ciudad_generica(
    '38006', slug='arona-municipales-23m', fecha='2026-12-12', encuestas='arona', lugar='Arona',
    alias={'CCA': 'CC', 'CCa': 'CC', '+PORARONA': 'MXA', 'CxARONA': 'CXA'},
    nombres={'MXA': 'Más por Arona', 'CXA': 'Ciudadanos por Arona', 'NC-FAC': 'NC-Frente Amplio Canarista', 'Sí se puede': 'Sí se puede', 'DVC': 'Drago Verdes Canarias', 'USP': 'Unidas Sí Podemos'},
    lista_g1='la del PSOE de José Julián Mena',
    investidura=(f'El PSOE fue la lista más votada, con 8 de los 25 concejales, pero {lk(ARO_23, "PP, CC y Más por Arona pactaron un gobierno")} con 14 y Fátima '
                 f'Lemes (PP) es la primera alcaldesa de Arona. En enero de 2025 {lk(ARO_25, "Lemes cesó a los concejales de Más por Arona")} y '
                 f'{lk(ARO_25V, "Vox entró en el gobierno")}, que quedó en minoría, con 12 de los 25.'),
    h2_alcaldes='De la UCD al PSOE, CC y el PP',
    alcaldes_txt=[
        f'La UCD gobernó Arona de 1979 a 1983, con tres alcaldes. Manuel Barrios (PSOE) lo fue de 1983 a 1995; después, Mario Spreáfico (CDS) y, de 1997 a 2015, ATI y '
        f'Coalición Canaria, con Antonio Miguel Delgado, José Alberto González Reverón y Francisco José Niño. José Julián Mena (PSOE) fue alcalde de 2015 a 2023 '
        f'({lk(ARO_WIKI, "Wikipedia, Arona")}).'],
    alcaldes=[('Luciano Reverón', 'UCD', 'UCD', '1979', '1980'), ('Inocencio Salazar', 'UCD', 'UCD', '1980', '1981'), ('Leocadio Toledo', 'UCD', 'UCD', '1981', '1983'),
              ('Manuel Barrios', 'PSOE', 'PSOE', '1983', '1995'), ('Mario Spreáfico', 'CDS', 'CDS', '1995', '1997'),
              ('Antonio Miguel Delgado', 'ATI y CC', 'CC', '1997', '2003'), ('José Alberto González Reverón', 'CC', 'CC', '2003', '2012'),
              ('Francisco José Niño', 'CC', 'CC', '2012', '2015'), ('José Julián Mena', 'PSOE', 'PSOE', '2015', '2023'), ('Fátima Lemes', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(ARO_WIKI, 'Wikipedia, Arona'), (ARO_23, 'RTVC (2023)')]),
    fuentes=[(ARO_WIKI, 'Wikipedia, Arona (alcaldes desde 1979)'), (ARO_23, 'RTVC, pacto de CC, PP y Más por Arona (2023)'),
             (ARO_25, 'RTVC, la alcaldesa cesa a los concejales de Más por Arona (16-1-2025)'), (ARO_25V, 'Tenerife Weekly, Vox entra en el gobierno de Arona (30-1-2025)')],
    faq_alcalde=('Fátima Lemes (PP), alcaldesa desde 2023 con un pacto de PP, CC y Más por Arona, aunque la lista más votada fue la del PSOE. Desde enero de 2025 '
                 'gobierna con CC y Vox, en minoría.'),
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Arona y gobierna el PP',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 8 de 25 concejales; el PP, 5. Fátima Lemes es alcaldesa con un pacto, '
                          f'y la participación fue del {x["p1"](x["C"]["m23_part"])} %.'),
    tuit=lambda x: (f'Arona, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones, pero la alcaldesa es Fátima Lemes, del PP.\n\n'
                    'El mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------- VÉLEZ-MÁLAGA
VEL_WIKI = 'https://es.wikipedia.org/wiki/V%C3%A9lez-M%C3%A1laga'
VEL_26 = 'https://www.elespanol.com/malaga/velez-malaga/20261019/velez-malaga-inicia-proceso-elegir-nuevo-alcalde-dimision-jesus-lupianez/1003744425937_0.html'
VEL_26B = 'https://www.elespanol.com/malaga/velez-malaga/20261030/nuevo-alcalde-velez-malaga-jesus-maria-claros-reestructura-gobierno-reparten-concejalias/1003744441641_0.html'
ciudad_generica(
    '29094', slug='velez-malaga-municipales-23m', fecha='2026-12-12', encuestas='velez-malaga', lugar='Vélez-Málaga',
    alias={'G.I.P.M.T.M.': 'GIPMTM', 'AxSI': 'UA', 'UA': 'UA'},
    nombres={'GIPMTM': 'GIPMTM (Torre del Mar)', 'UA': 'Andalucía por Sí', 'CON ANDALUCÍA': 'Con Andalucía', 'POR MI PUEBLO': 'Por Mi Pueblo'},
    cortos={'GIPMTM': 'GIPMTM', 'UA': 'AxSí'},
    lista_g1='la del PP de Jesús Lupiáñez',
    investidura=(f'Jesús Lupiáñez (PP) fue elegido alcalde en 2023 con los votos del PP y del GIPMTM, el partido de Torre del Mar: 15 de los 25 concejales '
                 f'({lk(VEL_WIKI, "Wikipedia")}). {lk(VEL_26, "Dimitió en octubre de 2026")}, y {lk(VEL_26B, "Jesús María Claros (PP) es el alcalde")}.'),
    h2_alcaldes='PSOE y PP se han alternado desde 1979',
    alcaldes_txt=[
        f'El PSOE gobernó Vélez-Málaga casi sin interrupción hasta 2007, con Juan Gámez, José Manuel Salcedo y Antonio Souvirón. Desde entonces se han alternado el PP, '
        f'con Francisco Delgado, y el PSOE, con Salomé Arroyo y, de 2015 a 2023, Antonio Moreno Ferrer, que gobernó con el GIPMTM ({lk(VEL_WIKI, "Wikipedia, Vélez-Málaga")}).'],
    alcaldes=[('Juan Gámez', 'PSOE', 'PSOE', '1979', '1987'), ('José Manuel Salcedo', 'PSOE', 'PSOE', '1987', '1991'), ('Juan Gámez', 'Progreso de la Axarquía', 'LOCAL', '1991', '1992'),
              ('José Manuel Salcedo', 'PSOE', 'PSOE', '1992', '1995'), ('Francisco Toboso', 'PP', 'PP', '1995', '1996'), ('Antonio Souvirón', 'PSOE', 'PSOE', '1996', '2007'),
              ('Francisco Delgado', 'PP', 'PP', '2007', '2008'), ('Salomé Arroyo', 'PSOE', 'PSOE', '2008', '2011'), ('Francisco Delgado', 'PP', 'PP', '2011', '2015'),
              ('Antonio Moreno Ferrer', 'PSOE', 'PSOE', '2015', '2023'), ('Jesús Lupiáñez', 'PP', 'PP', '2023', '2026'), ('Jesús María Claros', 'PP', 'PP', '2026', 'en el cargo')],
    fuente_alcaldes=_fa([(VEL_WIKI, 'Wikipedia, Vélez-Málaga'), (VEL_26B, 'El Español (30-10-2026)')]),
    fuentes=[(VEL_WIKI, 'Wikipedia, Vélez-Málaga (alcaldes desde 1979)'), (VEL_26, 'El Español, dimisión de Jesús Lupiáñez (19-10-2026)'),
             (VEL_26B, 'El Español, Jesús María Claros, nuevo alcalde (30-10-2026)')],
    faq_alcalde=('Jesús María Claros (PP), desde octubre de 2026, tras la dimisión de Jesús Lupiáñez, elegido en 2023 con los votos del PP y del GIPMTM. '
                 'En 2023 el PP sacó 9 de los 25 concejales.'),
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Vélez-Málaga y el partido de Torre del Mar, en {_sec(x, "GIPMTM")}',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 25 concejales; el GIPMTM y Andalucía por Sí, 6 cada uno. '
                          f'En el 29N, el PP ganó en {_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Vélez-Málaga, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones; el partido de Torre del Mar, en {_sec(x, "GIPMTM")}.\n\n'
                    'El mapa, sección a sección:'),
)

# ---------------------------------------------------------------------------------------------------------- VALDEMORO
VAL_WIKI = 'https://es.wikipedia.org/wiki/Valdemoro'
ciudad_generica(
    '28161', slug='valdemoro-municipales-23m', fecha='2026-12-12', encuestas='valdemoro', lugar='Valdemoro',
    alias={'MM-VQ VALDEMORO': 'MM', 'MMV': 'MM'},
    nombres={'MM': 'Más Madrid', 'VEXVAL': 'Vecinos por Valdemoro', 'PODEMOS-AV': 'Podemos', 'PODEMOS': 'Podemos'},
    lista_g1='la del PP de David Conde',
    investidura=(f'David Conde (PP), cabeza de la lista más votada, {lk(TO_MAD23, "es alcalde desde 2023")}. El PP sacó 11 de los 25 concejales.'),
    h2_alcaldes='Nueve alcaldes desde 1979',
    alcaldes_txt=[
        f'José Huete (PSOE) fue alcalde de 1983 a 1999. El PP gobernó de 1999 a 2015, con Francisco Granados, José Miguel Moreno, José Carlos Boza y David Conde. '
        f'De 2015 a 2023 hubo tres alcaldes: Guillermo Gross (Ciudadanos), Serafín Faraldos (PSOE) y Sergio Parra (Ciudadanos) ({lk(VAL_WIKI, "Wikipedia, Valdemoro")}).'],
    alcaldes=[('Antonio Pariente', 'UCD', 'UCD', '1979', '1983'), ('José Huete', 'PSOE', 'PSOE', '1983', '1999'), ('Francisco Granados', 'PP', 'PP', '1999', '2003'),
              ('José Miguel Moreno', 'PP', 'PP', '2003', '2011'), ('José Carlos Boza', 'PP', 'PP', '2011', '2014'), ('David Conde', 'PP', 'PP', '2014', '2015'),
              ('Guillermo Gross', 'Ciudadanos', 'CS', '2015', '2017'), ('Serafín Faraldos', 'PSOE', 'PSOE', '2017', '2019'),
              ('Sergio Parra', 'Ciudadanos', 'CS', '2019', '2023'), ('David Conde', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(VAL_WIKI, 'Wikipedia, Valdemoro'), (TO_MAD23, 'The Objective (19-6-2023)')]),
    fuentes=[(VAL_WIKI, 'Wikipedia, Valdemoro (alcaldes desde 1979)'), (TO_MAD23, 'The Objective, los alcaldes de la Comunidad de Madrid (19-6-2023)')],
    faq_alcalde='David Conde (PP), alcalde desde 2023; ya lo había sido de 2014 a 2015. En las municipales de 2023 el PP sacó 11 de los 25 concejales.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Valdemoro y recuperó la alcaldía',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales. De 2015 a 2023 Valdemoro tuvo tres alcaldes, '
                          f'de Ciudadanos y del PSOE.'),
    tuit=lambda x: (f'Valdemoro, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y recupera la alcaldía.\n\n'
                    'El mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------- TOLEDO
TOL_WIKI = 'https://es.wikipedia.org/wiki/Toledo'
TOL_23 = 'https://www.eldiario.es/castilla-la-mancha/politica/acuerdo-gobernar-toledo-coalicion-pp-otorgar-alcaldia-carlos-velazquez_1_10298005.html'
ciudad_generica(
    '45168', slug='toledo-municipales-23m', fecha='2026-12-12', encuestas='toledo', lugar='Toledo',
    alias={'UNIDAS - IU - PODEMOS': 'IU', 'Podemos-IU': 'IU'},
    nombres={'IU': 'IU-Podemos', 'PRIMERO TOLEDO': 'Primero Toledo', 'GANEMOS': 'Ganemos'},
    lista_g1='la del PSOE de Milagros Tolón',
    investidura=(f'El PSOE fue la lista más votada, con 11 de los 25 concejales, pero {lk(TOL_23, "PP y Vox pactaron un gobierno de coalición")} y Carlos Velázquez '
                 f'(PP) es alcalde con los 9 concejales del PP y los 4 de Vox.'),
    h2_alcaldes='PSOE y PP, con dieciséis años de Page y Tolón',
    alcaldes_txt=[
        f'Juan Ignacio de Mesa (UCD) fue el primer alcalde de la democracia. PSOE y PP se alternaron hasta 1999; José Manuel Molina (PP) gobernó de 1999 a 2007, y el PSOE '
        f'dieciséis años: Emiliano García-Page, de 2007 a 2015, y Milagros Tolón, de 2015 a 2023 ({lk(TOL_WIKI, "Wikipedia, Toledo")}).'],
    alcaldes=[('Juan Ignacio de Mesa', 'UCD', 'UCD', '1979', '1983'), ('Joaquín Sánchez Garrido', 'PSOE', 'PSOE', '1983', '1987'),
              ('José Manuel Molina', 'PP', 'PP', '1987', '1991'), ('Joaquín Sánchez Garrido', 'PSOE', 'PSOE', '1991', '1995'), ('Agustín Conde', 'PP', 'PP', '1995', '1999'),
              ('José Manuel Molina', 'PP', 'PP', '1999', '2007'), ('Emiliano García-Page', 'PSOE', 'PSOE', '2007', '2015'), ('Milagros Tolón', 'PSOE', 'PSOE', '2015', '2023'),
              ('Carlos Velázquez', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(TOL_WIKI, 'Wikipedia, Toledo'), (TOL_23, 'elDiario.es (2023)')]),
    fuentes=[(TOL_WIKI, 'Wikipedia, Toledo (alcaldes desde 1979)'), (TOL_23, 'elDiario.es, acuerdo de PP y Vox para gobernar Toledo (2023)')],
    faq_alcalde='Carlos Velázquez (PP), alcalde desde 2023 con un pacto con Vox, aunque la lista más votada fue la del PSOE.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Toledo y gobierna el PP con Vox',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales; el PP, 9, y Vox, 4. En el 29N, el PP ganó en '
                          f'{_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Toledo, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nToledo, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'Gobiernan PP y Vox. El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------ MELILLA
MEL_WIKI = 'https://es.wikipedia.org/wiki/Presidente_de_la_Ciudad_Aut%C3%B3noma_de_Melilla'
MEL_23 = 'https://www.boe.es/boe/dias/2023/07/08/pdfs/BOE-A-2023-15836.pdf'
ciudad_generica(
    '52001', slug='melilla-municipales-23m', fecha='2026-12-12', encuestas='melilla', lugar='Melilla',
    escala_txt=(f'. Lo fija el {lk("https://www.boe.es/buscar/act.php?id=BOE-A-1995-6359", "Estatuto de Autonomía")} (artículo 7): la Asamblea tiene 25 miembros, '
                f'que son también los concejales de la ciudad. '),
    alias={'ADELANTE MELILLA': 'ADELANTE'},
    nombres={'CPM': 'Coalición por Melilla', 'SML': 'Somos Melilla', 'ADELANTE': 'Adelante Melilla', 'GIL': 'GIL', 'PODEMOS': 'Podemos'},
    cortos={'CPM': 'CpM'},
    lista_g1='la del PP de Juan José Imbroda',
    investidura=(f'Juan José Imbroda (PP) {lk(MEL_23, "fue elegido presidente por la Asamblea el 7 de julio de 2023")}, con la mayoría absoluta de su partido: 14 '
                 f'de los 25 diputados, que son también los concejales de la ciudad. El presidente es, a la vez, el alcalde.'),
    h2_alcaldes='Los presidentes desde el Estatuto de 1995',
    tabla_alcaldes=('Los presidentes desde 1995', 'Presidente, partido y mandato. El presidente es también el alcalde', 'Presidente'),
    alcaldes_txt=[
        f'Desde el Estatuto de Autonomía de 1995, la Asamblea elige al presidente de la Ciudad. Juan José Imbroda lo ha sido desde 2000, primero con la UPM y desde 2003 '
        f'con el PP, salvo de 2019 a 2023, cuando gobernó Eduardo de Castro, de Ciudadanos, con Coalición por Melilla y el PSOE ({lk(MEL_WIKI, "Wikipedia, presidentes de Melilla")}).'],
    alcaldes=[('Ignacio Velázquez', 'PP', 'PP', '1995', '1998'), ('Enrique Palacios', 'independiente', 'LOCAL', '1998', '1999'),
              ('Mustafa Aberchán', 'Coalición por Melilla', 'LOCAL', '1999', '2000'), ('Juan José Imbroda', 'UPM y PP', 'PP', '2000', '2019'),
              ('Eduardo de Castro', 'Ciudadanos', 'CS', '2019', '2023'), ('Juan José Imbroda', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(MEL_WIKI, 'Wikipedia, presidentes de Melilla'), (MEL_23, 'BOE (8-7-2023)')]),
    fuentes=[(MEL_WIKI, 'Wikipedia, presidentes de la Ciudad Autónoma de Melilla'), (MEL_23, 'BOE, Real Decreto 605/2023 de nombramiento del presidente (8-7-2023)')],
    faq_alcalde='Juan José Imbroda (PP), presidente desde julio de 2023; ya lo fue de 2000 a 2019. En 2023 el PP sacó 14 de los 25 diputados, la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Melilla; en el 29N, el PSOE ganó en {_sec(x, "PSOE", "g26")}',
    entradilla=lambda x: (f'El PP de Imbroda sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de los 25 diputados de la Asamblea; Coalición por Melilla '
                          f'ganó en {_sec(x, "CPM")} secciones. En el 29N, el PSOE fue el más votado.'),
    tuit=lambda x: (f'Melilla, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\nMelilla, 29N: el PSOE gana en {_sec(x, "PSOE", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------- SANT BOI DE LLOBREGAT
SBO_WIKI = 'https://es.wikipedia.org/wiki/Sant_Boi_de_Llobregat'
ciudad_generica(
    '08200', slug='sant-boi-municipales-23m',
    actualizado='2026-12-12 12:45',
    correcciones='12-12-2026: la tabla de las municipales anteriores a 2019 rotulaba como «Junts» los resultados de CiU. Ahora dice CiU. Las cifras no cambian.', fecha='2026-12-12', encuestas='sant-boi', lugar='Sant Boi de Llobregat', corto_nombre='Sant Boi', **CAT,
    alias={'ERC - AM': 'ERC', 'SBeC-ECG': 'ECP', 'SBECP-C': 'ECP', 'PODEM-Esquerra Unitaria': 'PODEM', 'CM': 'JUNTS'},
    nombres={'PSOE': 'PSC', 'ERC': 'ERC', 'ECP': 'Sant Boi en Comú', 'PODEM': 'Podem', 'JUNTS': 'Junts'},
    lista_g1='la del PSC de Lluïsa Moret',
    investidura=(f'Lluïsa Moret (PSC), alcaldesa desde 2014, siguió en el cargo tras las municipales de 2023 con la mayoría absoluta de su partido: 16 de los 25 concejales '
                 f'({lk(SBO_WIKI, "Wikipedia")}).'),
    h2_alcaldes='Cuatro alcaldes, todos del PSC',
    alcaldes_txt=[
        f'El PSC ha gobernado Sant Boi desde 1979: Xavier Vila, de 1979 a 1997; Montserrat Gibert, de 1997 a 2007; Jaume Bosch, de 2007 a 2014, y desde entonces '
        f'Lluïsa Moret, que preside también la Diputación de Barcelona ({lk(SBO_WIKI, "Wikipedia, Sant Boi de Llobregat")}).'],
    alcaldes=[('Xavier Vila', 'PSC', 'PSOE', '1979', '1997'), ('Montserrat Gibert', 'PSC', 'PSOE', '1997', '2007'), ('Jaume Bosch', 'PSC', 'PSOE', '2007', '2014'),
              ('Lluïsa Moret', 'PSC', 'PSOE', '2014', 'en el cargo')],
    fuente_alcaldes=_fa([(SBO_WIKI, 'Wikipedia, Sant Boi de Llobregat')]),
    fuentes=[(SBO_WIKI, 'Wikipedia, Sant Boi de Llobregat (alcaldes desde 1979)')],
    faq_alcalde='Lluïsa Moret (PSC), alcaldesa desde 2014. En las municipales de 2023 el PSC sacó 16 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PSC ganó en las {x["C"]["secciones"]} secciones de Sant Boi, que gobierna desde 1979',
    entradilla=lambda x: (f'El PSC de Lluïsa Moret sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 16 de 25 concejales, la mayoría absoluta. '
                          f'En el 29N fue también el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Sant Boi de Llobregat, mayo de 2023: el PSC gana en las {x["C"]["secciones"]} secciones.\n\n'
                    'Cuatro alcaldes desde 1979, todos del PSC. El mapa, sección a sección:'),
)

# --------------------------------------------------------------------------------------------------------- FUENGIROLA
FUE_WIKI = 'https://es.wikipedia.org/wiki/Fuengirola'
ciudad_generica(
    '29054', slug='fuengirola-municipales-23m', fecha='2026-12-12', encuestas='fuengirola', lugar='Fuengirola',
    alias={'IU ANDALUCIA': 'IU', 'CON ANDALUCÍA': 'IU'},
    nombres={'IU': 'IU-Con Andalucía', 'PODEMOS': 'Podemos'},
    lista_g1='la del PP de Ana Mula',
    investidura=(f'Ana Mula (PP), alcaldesa desde 2014, siguió en el cargo tras las municipales de 2023 con la mayoría absoluta de su partido: 15 de los 25 concejales '
                 f'({lk(FUE_WIKI, "Wikipedia")}).'),
    h2_alcaldes='El PP gobierna desde 1995',
    alcaldes_txt=[
        f'El PSOE gobernó Fuengirola hasta 1991, con Luis Pagán y Sancho Adam. Esperanza Oña (PP) fue alcaldesa de 1991 a 1993 y, tras dos años de Pagán, de 1995 '
        f'a 2014. Desde entonces lo es Ana Mula ({lk(FUE_WIKI, "Wikipedia, Fuengirola")}).'],
    alcaldes=[('Luis Pagán', 'PSOE', 'PSOE', '1979', '1983'), ('Sancho Adam', 'PSOE', 'PSOE', '1983', '1991'), ('Esperanza Oña', 'PP', 'PP', '1991', '1993'),
              ('Luis Pagán', 'PSOE', 'PSOE', '1993', '1995'), ('Esperanza Oña', 'PP', 'PP', '1995', '2014'), ('Ana Mula', 'PP', 'PP', '2014', 'en el cargo')],
    fuente_alcaldes=_fa([(FUE_WIKI, 'Wikipedia, Fuengirola')]),
    fuentes=[(FUE_WIKI, 'Wikipedia, Fuengirola (alcaldes desde 1979)')],
    faq_alcalde='Ana Mula (PP), alcaldesa desde 2014. En las municipales de 2023 el PP sacó 15 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Fuengirola, con el {x["p1"](x["C"]["m23_g1_pct"])} %',
    entradilla=lambda x: (f'El PP de Ana Mula sacó en mayo de 2023 15 de 25 concejales, la mayoría absoluta. En el 29N fue también el más votado, con el '
                          f'{x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Fuengirola, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones, con el {x["p1"](x["C"]["m23_g1_pct"])} %.\n\n'
                    'El mapa, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- ORIHUELA
ORI_WIKI = 'https://es.wikipedia.org/wiki/Orihuela'
ORI_22 = 'https://alicanteplaza.es/prospera-la-mocion-de-censura-en-orihuela-carolina-gracia-es-la-nueva-alcaldesa'
ORI_23 = 'https://alicanteplaza.es/alicanteplaza/vegara-investido-alcalde-de-orihuela-entre-las-criticas-de-la-oposicion-por-el-pacto-con-vox'
ciudad_generica(
    '03099', slug='orihuela-municipales-23m', fecha='2026-12-12', encuestas='orihuela', lugar='Orihuela',
    alias={'COMPROMÍS M': 'COMP', 'ACUERDO PARA GANAR': 'CAMBIEMOS', 'UP': 'CAMBIEMOS'},
    nombres={'CAMBIEMOS': 'Cambiemos Orihuela', 'PIOC': 'PIOC', 'COMP': 'Compromís'},
    lista_g1='la del PP de José Vegara',
    investidura=(f'José Vegara (PP) {lk(ORI_23, "fue elegido alcalde en 2023 con un pacto con Vox")}: 14 de los 25 concejales, 10 del PP y 4 de Vox.'),
    h2_alcaldes='El PP, salvo cuatro años de Los Verdes y una moción del PSOE',
    alcaldes_txt=[
        f'El PP y antes AP han gobernado Orihuela casi siempre desde 1986: Luis Fernando Cartagena, José Manuel Medina, Mónica Lorente y Emilio Bascuñana. Monserrate '
        f'Guillén, de Los Verdes, fue alcaldesa de 2011 a 2015, y Carolina Gracia (PSOE) {lk(ORI_22, "lo fue tras una moción de censura")} en abril de 2022, con '
        f'Ciudadanos y Cambiemos ({lk(ORI_WIKI, "Wikipedia, Orihuela")}).'],
    alcaldes=[('Francisco García Ortuño', 'UCD', 'UCD', '1979', '1982'), ('Antonio Lozano', 'PSOE', 'PSOE', '1982', '1983'), ('Vicente Escudero', 'PSOE', 'PSOE', '1983', '1986'),
              ('Luis Fernando Cartagena', 'AP y PP', 'PP', '1986', '1995'), ('José Manuel Medina', 'PP', 'PP', '1995', '2007'), ('Mónica Lorente', 'PP', 'PP', '2007', '2011'),
              ('Monserrate Guillén', 'Los Verdes', 'IZQ', '2011', '2015'), ('Emilio Bascuñana', 'PP', 'PP', '2015', '2022'), ('Carolina Gracia', 'PSOE', 'PSOE', '2022', '2023'),
              ('José Vegara', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(ORI_WIKI, 'Wikipedia, Orihuela'), (ORI_22, 'Alicante Plaza (2022)'), (ORI_23, 'Alicante Plaza (2023)')]),
    fuentes=[(ORI_WIKI, 'Wikipedia, Orihuela (alcaldes desde 1979)'), (ORI_22, 'Alicante Plaza, la moción de censura de 2022'),
             (ORI_23, 'Alicante Plaza, Vegara, investido alcalde con el pacto con Vox (2023)')],
    faq_alcalde='José Vegara (PP), alcalde desde 2023 con un pacto con Vox. En las municipales de 2023 el PP sacó 10 de los 25 concejales.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Orihuela y gobierna con Vox',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 10 de 25 concejales, y José Vegara es alcalde con los 4 de Vox. '
                          f'En el 29N, el PP ganó en {_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Orihuela, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y gobierna con Vox.\n\n'
                    'El mapa, sección a sección:'),
)

# ===== TANDA 10 (de la 91 a la 100; Nacho, 12-12-2026: «Haz 500»)
# ---------------------------------------------------------------------------------------------- TALAVERA DE LA REINA
TAL_WIKI = 'https://es.wikipedia.org/wiki/Talavera_de_la_Reina'
TAL_23 = 'https://www.elespanol.com/eldigitalcastillalamancha/region/toledo/20230617/jose-julian-gregorio-talavera-desbancar-tita-garcia/772172820_0.html'
ciudad_generica(
    '45165', slug='talavera-de-la-reina-municipales-23m', fecha='2026-12-12', encuestas='talavera-de-la-reina', lugar='Talavera de la Reina', corto_nombre='Talavera',
    alias={'UNIDAS - IU - PODEMOS': 'IU', 'PODEMOS-IU-EQUO': 'IU', 'ahoraTalavera': 'AHORA'},
    nombres={'IU': 'IU-Podemos', 'NT-EV': 'Nosotros Talavera', 'AHORA': 'Ahora Talavera', 'AQUI AHORA': 'Aquí Ahora'},
    lista_g1='la del PSOE de Tita García Élez',
    investidura=(f'El PSOE fue la lista más votada, con 12 de los 25 concejales, pero José Julián Gregorio (PP) {lk(TAL_23, "fue elegido alcalde en 2023 con 13 votos")}: '
                 f'los 9 del PP y los 4 de Vox, que entró en el gobierno.'),
    h2_alcaldes='Del PSOE al PP, con tres años del CDS',
    alcaldes_txt=[
        f'El PSOE gobernó Talavera de 1979 a 1987, con Jesús García de Castro y Pablo Tello; Luis Antonio González Madrid (CDS), de 1987 a 1990, y otra vez el PSOE '
        f'hasta 1995. Florentino Carriches (PP) fue alcalde de 1995 a 1999 y José Francisco Rivas (PSOE), de 1999 a 2011. Después gobernó el PP, con Gonzalo Lago '
        f'y Jaime Ramos, y de 2019 a 2023 Tita García Élez (PSOE) ({lk(TAL_WIKI, "Wikipedia, Talavera de la Reina")}).'],
    alcaldes=[('Jesús García de Castro', 'PSOE', 'PSOE', '1979', '1980'), ('Pablo Tello', 'PSOE', 'PSOE', '1980', '1987'), ('Luis Antonio González Madrid', 'CDS', 'CDS', '1987', '1990'),
              ('Javier Corrochano', 'PSOE', 'PSOE', '1990', '1992'), ('Isidro Flores', 'PSOE', 'PSOE', '1992', '1995'), ('Florentino Carriches', 'PP', 'PP', '1995', '1999'),
              ('José Francisco Rivas', 'PSOE', 'PSOE', '1999', '2011'), ('Gonzalo Lago', 'PP', 'PP', '2011', '2014'), ('Jaime Ramos', 'PP', 'PP', '2014', '2019'),
              ('Tita García Élez', 'PSOE', 'PSOE', '2019', '2023'), ('José Julián Gregorio', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(TAL_WIKI, 'Wikipedia, Talavera de la Reina'), (TAL_23, 'El Español (17-6-2023)')]),
    fuentes=[(TAL_WIKI, 'Wikipedia, Talavera de la Reina (alcaldes desde 1979)'), (TAL_23, 'El Español, Gregorio, elegido alcalde con Vox (17-6-2023)')],
    faq_alcalde='José Julián Gregorio (PP), alcalde desde 2023 con un pacto con Vox, aunque la lista más votada fue la del PSOE.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Talavera y gobierna el PP con Vox',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 12 de 25 concejales; el PP, 9, y Vox, 4. En el 29N, el PP ganó en '
                          f'{_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Talavera de la Reina, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nTalavera, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'Gobiernan PP y Vox. El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------- GANDIA
GAN_WIKI = 'https://es.wikipedia.org/wiki/Gandia'
GAN_23 = 'https://valenciaplaza.com/socialista-jose-manuel-prieto-investido-alcalde-gandiense-apoyo-mes-gandia'
ciudad_generica(
    '46131', slug='gandia-municipales-23m', fecha='2026-12-12', encuestas='gandia', lugar='Gandia',
    alias={'ACORD PER GUANYAR': 'MES', 'COMPROMÍS M': 'COMP', 'PROJECTE-G': 'PROJECTE', 'UCIN DE GANDIA': 'UCIN'},
    nombres={'MES': 'Més Gandia', 'COMP': 'Compromís', 'PROJECTE': 'Projecte Gandia', 'UCIN': 'UCIN', 'PODEM': 'Podem'},
    lista_g1='la del PSOE de José Manuel Prieto',
    investidura=(f'José Manuel Prieto (PSOE), alcalde desde 2021, {lk(GAN_23, "fue reelegido en 2023 con el apoyo de Més Gandia")}: 14 de los 25 concejales, '
                 f'12 del PSOE y 2 de Més Gandia.'),
    h2_alcaldes='El PSOE, salvo cuatro años del PP',
    alcaldes_txt=[
        f'Juan Román Catalá (UCD) fue el primer alcalde de la democracia. El PSOE gobernó Gandia de 1983 a 2011, con Salvador Moragues, Josefa Frau y José Manuel Orengo; '
        f'Arturo Torró (PP), de 2011 a 2015, y desde entonces el PSOE: Diana Morant, que lo dejó en 2021 al ser nombrada ministra, y José Manuel Prieto '
        f'({lk(GAN_WIKI, "Wikipedia, Gandia")}).'],
    alcaldes=[('Juan Román Catalá', 'UCD', 'UCD', '1979', '1983'), ('Salvador Moragues', 'PSOE', 'PSOE', '1983', '1991'), ('Josefa Frau', 'PSOE', 'PSOE', '1991', '2003'),
              ('José Manuel Orengo', 'PSOE', 'PSOE', '2003', '2011'), ('Arturo Torró', 'PP', 'PP', '2011', '2015'), ('Diana Morant', 'PSOE', 'PSOE', '2015', '2021'),
              ('José Manuel Prieto', 'PSOE', 'PSOE', '2021', 'en el cargo')],
    fuente_alcaldes=_fa([(GAN_WIKI, 'Wikipedia, Gandia'), (GAN_23, 'Valencia Plaza (2023)')]),
    fuentes=[(GAN_WIKI, 'Wikipedia, Gandia (alcaldes desde 1979)'), (GAN_23, 'Valencia Plaza, Prieto, investido con el apoyo de Més Gandia (2023)')],
    faq_alcalde='José Manuel Prieto (PSOE), alcalde desde 2021, cuando sustituyó a Diana Morant. En 2023 fue reelegido con los votos del PSOE y de Més Gandia.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Gandia; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'El PSOE de José Manuel Prieto sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 12 de 25 concejales; el PP, 10. En el 29N, '
                          f'el PP fue el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Gandia, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nGandia, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------------- CEUTA
CEU_WIKI = 'https://es.wikipedia.org/wiki/Presidente_de_la_Ciudad_Aut%C3%B3noma_de_Ceuta'
CEU_23 = 'https://www.boe.es/boe/dias/2023/06/20/pdfs/BOE-A-2023-14604.pdf'
CEU_23F = 'https://elfarodeceuta.es/senor-blanco-gano-votacion-anecdotas-jornada/'
CEU_EST = 'https://www.boe.es/buscar/act.php?id=BOE-A-1995-6358'
CEU_26 = 'https://www.articulo14.es/espana-por-la-igualdad/vivas-confirma-que-volvera-a-ser-candidato-del-pp-a-la-presidencia-de-ceuta-en-2027-20261019.html'
ciudad_generica(
    '51001', slug='ceuta-municipales-23m', fecha='2026-12-12', encuestas='ceuta', lugar='Ceuta',
    escala_txt=(f'. Lo fija el {lk(CEU_EST, "Estatuto de Autonomía")} (artículo 7): la Asamblea tiene 25 miembros, que son también los concejales de la ciudad. '),
    alias={'MDyC': 'MDYC', 'CEUTA YA!': 'CEUTAYA'},
    hist_nombres={'AEC': 'la Agrupación Electoral Ceutí', 'PFC-1': 'Progreso y Futuro de Ceuta', 'GIL': 'el GIL'},
    nombres={'MDYC': 'MDyC', 'CEUTAYA': 'Ceuta Ya!', 'Caballas': 'Caballas'},
    lista_g1='la del PP de Juan Jesús Vivas',
    investidura=(f'Juan Jesús Vivas (PP) {lk(CEU_23, "fue elegido presidente por la Asamblea el 17 de junio de 2023")} con los 9 votos del PP; '
                 f'{lk(CEU_23F, "PSOE y Vox votaron en blanco")}. Sin mayoría absoluta, el {lk(CEU_EST, "Estatuto")} (artículo 15) da la presidencia a quien '
                 f'encabeza la lista más votada. El presidente es, a la vez, el alcalde. En octubre de 2026 {lk(CEU_26, "Vivas confirmó que volverá a ser candidato")}.'),
    h2_alcaldes='Los presidentes desde el Estatuto de 1995',
    tabla_alcaldes=('Los presidentes desde 1995', 'Presidente, partido y mandato. El presidente es también el alcalde', 'Presidente'),
    alcaldes_txt=[
        f'Desde el Estatuto de Autonomía de 1995, la Asamblea elige al presidente de la Ciudad. Basilio Fernández (Progreso y Futuro de Ceuta) lo fue de 1995 a 1996; '
        f'Jesús Fortes (PP), de 1996 a 1999, y Antonio Sampietro (GIL), de 1999 a 2001. Desde 2001 lo es Juan Jesús Vivas, del PP '
        f'({lk(CEU_WIKI, "Wikipedia, presidentes de Ceuta")}).'],
    alcaldes=[('Basilio Fernández', 'Progreso y Futuro de Ceuta', 'LOCAL', '1995', '1996'), ('Jesús Fortes', 'PP', 'PP', '1996', '1999'),
              ('Antonio Sampietro', 'GIL', 'GIL', '1999', '2001'), ('Juan Jesús Vivas', 'PP', 'PP', '2001', 'en el cargo')],
    fuente_alcaldes=_fa([(CEU_WIKI, 'Wikipedia, presidentes de Ceuta'), (CEU_23, 'BOE (20-6-2023)')]),
    fuentes=[(CEU_WIKI, 'Wikipedia, presidentes de la Ciudad Autónoma de Ceuta'), (CEU_23, 'BOE, Real Decreto 523/2023 de nombramiento del presidente (20-6-2023)'),
             (CEU_23F, 'El Faro de Ceuta, la votación del presidente (17-6-2023)'), (CEU_EST, 'Estatuto de Autonomía de Ceuta'),
             (CEU_26, 'Artículo 14, Vivas será candidato en 2027 (19-10-2026)')],
    faq_alcalde='Juan Jesús Vivas (PP), presidente desde 2001. En 2023 el PP sacó 9 de los 25 diputados y Vivas fue elegido como cabeza de la lista más votada.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Ceuta, que preside Vivas desde 2001',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de los 25 diputados de la Asamblea; el PSOE, 6, y Vox, 5. '
                          f'En el 29N, el PP fue el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Ceuta, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\n\n'
                    'Vivas preside la ciudad desde 2001. El mapa, sección a sección:'),
)

# --------------------------------------------------------------------------------------------------------- PONTEVEDRA
PON_WIKI = 'https://es.wikipedia.org/wiki/Pontevedra'
PON_23 = 'https://www.elcorreogallego.es/galicia/2023/06/17/lores-encara-septimo-mandato-pontevedra-88820825.html'
PON_26 = 'https://www.galiciapress.es/articulo/politica/2026-05-08/5873676-bng-ratifica-unanimidad-miguel-anxo-fernandez-lores-como-candidato-alcaldia-pontevedra-2027'
ciudad_generica(
    '36038', slug='pontevedra-municipales-23m', fecha='2026-12-12', encuestas='pontevedra', lugar='Pontevedra',
    alias={'MAREAS  LOCAIS': 'MAREAS', 'Podemos-eu,': 'PODEMOS', 'PODEMOS-AV': 'PODEMOS'},
    nombres={'PSOE': 'PSdeG', 'POAL': 'Pontevedra Alternativa', 'ESCO': 'Espazo Común', 'MAREAS': 'Mareas Locais', 'PODEMOS': 'Podemos'},
    gen_nombres={'PSOE': 'el PSdeG'}, nom26={'PSOE': 'el PSdeG'}, hist_nombres={'PSOE': 'el PSdeG', 'IG': 'Independientes de Galicia'},
    lista_g1='la del PP de Rafa Domínguez',
    investidura=(f'El PP fue la lista más votada, con 11 de los 25 concejales, pero Miguel Anxo Fernández Lores (BNG) {lk(PON_23, "fue reelegido en 2023 con 14 votos")}: '
                 f'los 9 del BNG y los 5 del PSdeG, que no entró en el gobierno. En mayo de 2026 {lk(PON_26, "el BNG lo ratificó como candidato para 2027")}.'),
    h2_alcaldes='Lores gobierna desde 1999',
    alcaldes_txt=[
        f'José Rivas Fontán fue alcalde de 1979 a 1991, con la UCD, AP e Independientes de Galicia. El PP gobernó de 1991 a 1999, con Francisco Javier Cobián y Juan Luis '
        f'Pedrosa, y desde 1999 es alcalde Miguel Anxo Fernández Lores, del BNG ({lk(PON_WIKI, "Wikipedia, Pontevedra")}).'],
    alcaldes=[('José Rivas Fontán', 'UCD, AP e IG', 'LOCAL', '1979', '1991'), ('Francisco Javier Cobián', 'PP', 'PP', '1991', '1995'),
              ('Juan Luis Pedrosa', 'PP', 'PP', '1995', '1999'), ('Miguel Anxo Fernández Lores', 'BNG', 'BNG', '1999', 'en el cargo')],
    fuente_alcaldes=_fa([(PON_WIKI, 'Wikipedia, Pontevedra'), (PON_23, 'El Correo Gallego (17-6-2023)')]),
    fuentes=[(PON_WIKI, 'Wikipedia, Pontevedra (alcaldes desde 1979)'), (PON_23, 'El Correo Gallego, Lores encara su séptimo mandato (17-6-2023)'),
             (PON_26, 'Galiciapress, el BNG ratifica a Lores como candidato (8-5-2026)')],
    faq_alcalde=('Miguel Anxo Fernández Lores (BNG), alcalde desde 1999. En 2023 fue reelegido con los votos del BNG y del PSdeG, aunque la lista más votada '
                 'fue la del PP.'),
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Pontevedra, pero Lores es alcalde desde 1999',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales; el BNG, 9, y el PSdeG, 5. Lores (BNG) siguió '
                          f'de alcalde con los votos del PSdeG.'),
    tuit=lambda x: (f'Pontevedra, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones, pero el alcalde sigue siendo Lores, del BNG.\n\n'
                    'El mapa, sección a sección:'),
)

# --------------------------------------------------------------------------------------------------------------- RUBÍ
RUB_WIKI = 'https://es.wikipedia.org/wiki/Rub%C3%AD_(Barcelona)'
RUB_23 = 'https://www.rubi.cat/es/actualidad/noticias/ana-maria-martinez-martinez-es-investida-alcaldesa-de-rubi'
ciudad_generica(
    '08184', slug='rubi-municipales-23m', fecha='2026-12-12', encuestas='rubi', lugar='Rubí', **{**CAT, 'hist_nombres': {'IU': 'el PSUC e Iniciativa', 'PSOE': 'el PSC'}},
    alias={'PSUC': 'IU', 'IPC': 'IU', 'IC': 'IU', 'IC-EV': 'IU', 'IC-V-EPM': 'IU', 'ERC - AM': 'ERC', 'ERC-AM': 'ERC', 'AUP - AMUNT': 'AUP', 'ECPR - C': 'ECP',
           'ECP RUBI -': 'ECP', 'CM': 'JUNTS'},
    nombres={'PSOE': 'PSC', 'VR': 'Veïns per Rubí', 'AUP': "Alternativa d'Unitat Popular", 'ECP': 'Rubí en Comú Podem', 'JUNTS': 'Junts'},
    cortos={'AUP': 'AUP', 'ECP': 'En Comú'},
    record_nombre='el PSUC de Miquel Llugany',
    lista_g1='la del PSC de Ana María Martínez',
    investidura=(f'Ana María Martínez (PSC), alcaldesa desde 2015, {lk(RUB_23, "fue reelegida en 2023")} como cabeza de la lista más votada, sin mayoría absoluta: '
                 f'el PSC sacó 9 de los 25 concejales y gobierna en minoría.'),
    h2_alcaldes='Del PSUC e Iniciativa al PSC',
    alcaldes_txt=[
        f'Miquel Llugany fue alcalde de 1979 a 1994, con el PSUC e Iniciativa. Iniciativa siguió al frente de Rubí con Eduard Pallejà y Núria Buenaventura hasta 2003. '
        f'Desde entonces gobierna el PSC: Carme García, de 2003 a 2015, y desde 2015 Ana María Martínez ({lk(RUB_WIKI, "Wikipedia, Rubí")}).'],
    alcaldes=[('Miquel Llugany', 'PSUC e IC', 'IU', '1979', '1994'), ('Eduard Pallejà', 'IC', 'IU', '1994', '2000'), ('Núria Buenaventura', 'ICV', 'IU', '2000', '2003'),
              ('Carme García', 'PSC', 'PSOE', '2003', '2015'), ('Ana María Martínez', 'PSC', 'PSOE', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(RUB_WIKI, 'Wikipedia, Rubí'), (RUB_23, 'Ayuntamiento de Rubí (2023)')]),
    fuentes=[(RUB_WIKI, 'Wikipedia, Rubí (alcaldes desde 1979)'), (RUB_23, 'Ayuntamiento de Rubí, Ana María Martínez, investida alcaldesa (2023)')],
    faq_alcalde='Ana María Martínez (PSC), alcaldesa desde 2015. En 2023 el PSC sacó 9 de los 25 concejales y gobierna en minoría.',
    titulo=lambda x: f'El PSC ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Rubí, que gobierna desde 2003',
    entradilla=lambda x: (f'El PSC de Ana María Martínez sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 25 concejales; ERC, 5, y Vox, 3. '
                          f'En el 29N fue también el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Rubí, mayo de 2023: el PSC gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n\n'
                    'Siete partidos en el pleno. El mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------ MANRESA
MAN_WIKI = 'https://es.wikipedia.org/wiki/Manresa'
MAN_20 = 'https://www.3cat.cat/3catinfo/marc-aloy-derc-nou-alcalde-de-manresa-en-el-relleu-pactat-amb-jxcat/noticia/3027495/'
MAN_23 = 'https://naciodigital.cat/manresa/politica/marc-aloy-investit-alcalde-de-manresa_1795853_102.html'
MAN_23P = 'https://laciutat.cat/laciutat-de-catalunya-central/renovacio-25-regidors-governaran-ajuntament-manresa_383664_102.html'
ciudad_generica(
    '08113', slug='manresa-municipales-23m',
    actualizado='2026-12-12 13:00',
    correcciones='12-12-2026: las municipales de 1987 a 2015 que no ganaron el PSC ni ERC las ganó CiU; la versión anterior decía «CiU y Junts», y el gráfico rotulaba esos años como Junts. Las cifras no cambian. 12-12-2026, 13:00: en las generales, la victoria de 2015 (Democràcia i Llibertat) y la de 1977 (Pacte Democràtic) no fueron de CiU; ahora se atribuyen al espacio de CiU y Junts. Las cifras no cambian.', fecha='2026-12-12', encuestas='manresa', lugar='Manresa', **{**CAT, 'hist_nombres': {'PSOE': 'el PSC', 'JUNTS': 'CiU y Junts'}},
    alias={'ERC-AM': 'ERC', 'CM': 'JUNTS', 'JxCat - JUNTS': 'JUNTS', 'FEM MANRESA - ALTERNATIVA MUNICIPALISTA (FEM - AMU': 'FEM', 'FEM-AMUNT': 'FEM',
           'ARA PL': 'IMPULSEM', 'MECP-C': 'ECP', 'MEC - ECG': 'ECP'},
    nombres={'PSOE': 'PSC', 'JUNTS': 'Junts', 'FEM': 'Fem Manresa', 'IMPULSEM': 'Impulsem Manresa', 'FNC': 'Front Nacional de Catalunya',
             'ECP': 'Manresa en Comú'},
    cortos={'FEM': 'Fem', 'IMPULSEM': 'Impulsem', 'FNC': 'FNC'},
    lista_g1='la de ERC de Marc Aloy',
    investidura=(f'Marc Aloy (ERC), alcalde desde 2020, {lk(MAN_23, "fue reelegido en 2023 con 13 votos")}, la mayoría absoluta, con '
                 f'{lk(MAN_23P, "un gobierno de ERC, el PSC e Impulsem Manresa")}: 7, 4 y 2 concejales.'),
    h2_alcaldes='PSC, CiU y, desde 2020, ERC',
    alcaldes_txt=[
        f'Joan Cornet (PSC) fue alcalde de 1979 a 1987 y Juli Sanclimens (CiU), de 1987 a 1995. El PSC volvió con Jordi Valls y Josep Camprubí, hasta 2011, y '
        f'Valentí Junyent (CiU y después Junts) gobernó de 2011 a 2020, cuando {lk(MAN_20, "cedió la alcaldía a Marc Aloy")}, de ERC, por un pacto de relevo '
        f'({lk(MAN_WIKI, "Wikipedia, Manresa")}).'],
    alcaldes=[('Joan Cornet', 'PSC', 'PSOE', '1979', '1987'), ('Juli Sanclimens', 'CiU', 'JUNTS', '1987', '1995'), ('Jordi Valls', 'PSC', 'PSOE', '1995', '2003'),
              ('Josep Camprubí', 'PSC', 'PSOE', '2003', '2011'), ('Valentí Junyent', 'CiU y Junts', 'JUNTS', '2011', '2020'), ('Marc Aloy', 'ERC', 'ERC', '2020', 'en el cargo')],
    fuente_alcaldes=_fa([(MAN_WIKI, 'Wikipedia, Manresa'), (MAN_20, '3Cat (2020)'), (MAN_23, 'NacióDigital (2023)')]),
    fuentes=[(MAN_WIKI, 'Wikipedia, Manresa (alcaldes desde 1979)'), (MAN_20, '3Cat, Marc Aloy, nuevo alcalde en el relevo pactado con JxCat'),
             (MAN_23, 'NacióDigital, Marc Aloy, investido alcalde (2023)'), (MAN_23P, 'La Ciutat, el gobierno de ERC, PSC e Impulsem (2023)')],
    faq_alcalde='Marc Aloy (ERC), alcalde desde 2020. En 2023 fue reelegido con los votos de ERC, el PSC e Impulsem Manresa, que gobiernan juntos.',
    titulo=lambda x: f'ERC ganó en {_sec(x, "ERC")} de las {x["C"]["secciones"]} secciones de Manresa; en el 29N, el PSC ganó en {_sec(x, "PSOE", "g26")}',
    entradilla=lambda x: (f'ERC sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 7 de 25 concejales; Junts, 6, y el PSC, 4. Siete partidos entraron en el '
                          f'pleno. En el 29N, el PSC fue el más votado.'),
    tuit=lambda x: (f'Manresa, mayo de 2023: ERC gana en {_sec(x, "ERC")} de las {x["C"]["secciones"]} secciones.\nManresa, 29N: el PSC gana en {_sec(x, "PSOE", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- BENIDORM
BEN_WIKI = 'https://es.wikipedia.org/wiki/Benidorm'
BEN_23 = 'https://alicanteplaza.es/alicanteplaza/toni-perez-repite-como-alcalde-de-benidorm-por-mayoria-absoluta'
ciudad_generica(
    '03031', slug='benidorm-municipales-23m', fecha='2026-12-12', encuestas='benidorm', lugar='Benidorm',
    alias={'ACORD PER GUANYAR': 'COMP', 'COMPROMÍS M': 'COMP', 'PODEM - EUPV: UNIDAS': 'PODEM'},
    nombres={'COMP': 'Compromís', 'PODEM': 'Podem-EUPV'},
    lista_g1='la del PP de Toni Pérez',
    investidura=(f'Toni Pérez (PP), alcalde desde 2015, {lk(BEN_23, "fue reelegido en 2023")} con la mayoría absoluta de su partido: 16 de los 25 concejales.'),
    h2_alcaldes='El PP gobierna desde 1991, salvo seis años del PSOE',
    alcaldes_txt=[
        f'José Such (UCD) fue el primer alcalde de la democracia y Manuel Catalán Chana (PSOE), el segundo, de 1983 a 1991. Desde 1991 ha gobernado el PP, con Eduardo '
        f'Zaplana, Vicente Pérez Devesa y Manuel Pérez Fenoll, salvo de 2009 a 2015, con Agustín Navarro (PSOE). Desde 2015 es alcalde Toni Pérez '
        f'({lk(BEN_WIKI, "Wikipedia, Benidorm")}).'],
    alcaldes=[('José Such', 'UCD', 'UCD', '1979', '1983'), ('Manuel Catalán Chana', 'PSOE', 'PSOE', '1983', '1991'), ('Eduardo Zaplana', 'PP', 'PP', '1991', '1995'),
              ('Vicente Pérez Devesa', 'PP', 'PP', '1995', '2006'), ('Manuel Pérez Fenoll', 'PP', 'PP', '2006', '2009'), ('Agustín Navarro', 'PSOE', 'PSOE', '2009', '2015'),
              ('Toni Pérez', 'PP', 'PP', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(BEN_WIKI, 'Wikipedia, Benidorm'), (BEN_23, 'Alicante Plaza (2023)')]),
    fuentes=[(BEN_WIKI, 'Wikipedia, Benidorm (alcaldes desde 1979)'), (BEN_23, 'Alicante Plaza, Toni Pérez repite con mayoría absoluta (2023)')],
    faq_alcalde='Toni Pérez (PP), alcalde desde 2015. En las municipales de 2023 el PP sacó 16 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Benidorm, con el {x["p1"](x["C"]["m23_g1_pct"])} %',
    entradilla=lambda x: (f'El PP de Toni Pérez sacó en mayo de 2023 16 de 25 concejales, la mayoría absoluta. En el 29N fue también el más votado, con el '
                          f'{x["p1"](x["C"]["g26_g1_pct"])} %, pero el PSOE ganó en {_sec(x, "PSOE", "g26")} secciones.'),
    tuit=lambda x: (f'Benidorm, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones, con el {x["p1"](x["C"]["m23_g1_pct"])} %.\n\n'
                    'El mapa, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- ESTEPONA
EST_WIKI = 'https://es.wikipedia.org/wiki/Estepona'
EST_23 = 'https://television.estepona.es/jose-maria-garcia-urbano-es-proclamado-alcalde-de-estepona-en-su-cuarta-legislatura-consecutiva/'
ciudad_generica(
    '29051', slug='estepona-municipales-23m', fecha='2026-12-12', encuestas='estepona', lugar='Estepona',
    alias={'IU ANDALUCIA': 'IU', 'CON ANDALUCÍA': 'IU'},
    hist_nombres={'PTE': 'el PTE', 'PCE-PCA': 'el PCE', 'GIL': 'el GIL'},
    nombres={'IU': 'IU-Con Andalucía', 'PODEMOS': 'Podemos'},
    lista_g1='la del PP de José María García Urbano',
    investidura=(f'José María García Urbano (PP), alcalde desde 2011, {lk(EST_23, "fue reelegido en 2023")} con la mayoría absoluta de su partido: 17 de los 25 '
                 f'concejales. Es su cuarto mandato.'),
    h2_alcaldes='Del PTE al GIL y al PP',
    alcaldes_txt=[
        f'Antonio Murcia (PTE) fue el primer alcalde de la democracia. Después gobernaron el PSOE y el CDS, y de 1995 a 1999 Jesús Gil Marín, del GIL. El PSOE volvió '
        f'con Antonio Caba, Antonio Barrientos y David Valadez, salvo un año de Rosa María Díaz (PP), y desde 2011 gobierna José María García Urbano '
        f'({lk(EST_WIKI, "Wikipedia, Estepona")}).'],
    alcaldes=[('Antonio Murcia', 'PTE', 'IZQ', '1979', '1983'), ('Miguel Castro', 'PSOE', 'PSOE', '1983', '1986'), ('Manuel Sánchez Bracho', 'CDS', 'CDS', '1986', '1991'),
              ('Miguel Castro', 'PSOE', 'PSOE', '1991', '1995'), ('Jesús Gil Marín', 'GIL', 'GIL', '1995', '1999'), ('Antonio Caba', 'PSOE', 'PSOE', '1999', '2001'),
              ('Antonio Barrientos', 'PSOE', 'PSOE', '2001', '2002'), ('Rosa María Díaz', 'PP', 'PP', '2002', '2003'), ('Antonio Barrientos', 'PSOE', 'PSOE', '2003', '2008'),
              ('David Valadez', 'PSOE', 'PSOE', '2008', '2011'), ('José María García Urbano', 'PP', 'PP', '2011', 'en el cargo')],
    fuente_alcaldes=_fa([(EST_WIKI, 'Wikipedia, Estepona'), (EST_23, 'Estepona Televisión (2023)')]),
    fuentes=[(EST_WIKI, 'Wikipedia, Estepona (alcaldes desde 1979)'), (EST_23, 'Estepona Televisión, García Urbano, proclamado alcalde (2023)')],
    faq_alcalde='José María García Urbano (PP), alcalde desde 2011. En las municipales de 2023 el PP sacó 17 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Estepona, con el {x["p1"](x["C"]["m23_g1_pct"])} %',
    entradilla=lambda x: (f'El PP de José María García Urbano sacó en mayo de 2023 17 de 25 concejales, su cuarta mayoría absoluta. En el 29N fue también el más '
                          f'votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Estepona, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones, con el {x["p1"](x["C"]["m23_g1_pct"])} %.\n\n'
                    'El mapa, sección a sección:'),
)

# --------------------------------------------------------------------------------------------------- MOLINA DE SEGURA
MOL_WIKI = 'https://es.wikipedia.org/wiki/Molina_de_Segura'
MOL_23 = 'https://www.orm.es/noticias-2023/jose-angel-alfonso-pp-alcalde-de-molina-de-segura-con-el-apoyo-de-vox/'
ciudad_generica(
    '30027', slug='molina-de-segura-municipales-23m', fecha='2026-12-12', encuestas='molina-de-segura', lugar='Molina de Segura', corto_nombre='Molina',
    alias={'IU-V.CR': 'IU', 'IUV-MR-VE': 'IU', 'PODEMOS-EQUO': 'PODEMOS', 'PODEMOS-AV': 'PODEMOS'},
    nombres={'IU': 'IU-Verdes', 'PODEMOS': 'Podemos', 'URBAC': 'Urbanizaciones Activas'},
    lista_g1='la del PSOE de Eliseo García Cantó',
    investidura=(f'El PSOE fue la lista más votada, con 11 de los 25 concejales, pero José Ángel Alfonso (PP) {lk(MOL_23, "fue elegido alcalde en 2023 con 14 votos")}: '
                 f'los 9 del PP y los 5 de Vox, que entró en el gobierno.'),
    h2_alcaldes='Veintiún años de Eduardo Contreras',
    alcaldes_txt=[
        f'El PSOE gobernó Molina de 1979 a 1995, con cuatro alcaldes. Eduardo Contreras (PP) lo fue de 1995 a 2016; después, el PSOE, con Esther Clavero y Eliseo '
        f'García Cantó, hasta 2023 ({lk(MOL_WIKI, "Wikipedia, Molina de Segura")}).'],
    alcaldes=[('Francisco Vivas Palazón', 'PSOE', 'PSOE', '1979', '1983'), ('Fulgencio Puche', 'PSOE', 'PSOE', '1983', '1991'), ('Andrés Palazón', 'PSOE', 'PSOE', '1991', '1994'),
              ('José Cruzado', 'PSOE', 'PSOE', '1994', '1995'), ('Eduardo Contreras', 'PP', 'PP', '1995', '2016'), ('Esther Clavero', 'PSOE', 'PSOE', '2016', '2021'),
              ('Eliseo García Cantó', 'PSOE', 'PSOE', '2021', '2023'), ('José Ángel Alfonso', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(MOL_WIKI, 'Wikipedia, Molina de Segura'), (MOL_23, 'ORM (2023)')]),
    fuentes=[(MOL_WIKI, 'Wikipedia, Molina de Segura (alcaldes desde 1979)'), (MOL_23, 'ORM, José Ángel Alfonso, alcalde con el apoyo de Vox (2023)')],
    faq_alcalde='José Ángel Alfonso (PP), alcalde desde 2023 con un pacto con Vox, aunque la lista más votada fue la del PSOE.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Molina de Segura y gobierna el PP con Vox',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales; el PP, 9, y Vox, 5. En el 29N, el PP ganó en '
                          f'{_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Molina de Segura, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nMolina, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'Gobiernan PP y Vox. El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------ COSLADA
COS_WIKI = 'https://es.wikipedia.org/wiki/Coslada'
COS_23 = 'https://coslada.es/blog/angel-viveros-reelegido-alcalde-de-coslada-con-los-votos-del-psoe-mas-madrid-y-la-coalicion-podemos-iu-alianza-verde/'
ciudad_generica(
    '28049', slug='coslada-municipales-23m', fecha='2026-12-12', encuestas='coslada', lugar='Coslada',
    alias={'MM-VQ COSLADA': 'MM', 'PODEMOS-IU-AV': 'IU', 'INICIA O ICYS': 'INICIA'},
    hist_nombres={'IU': 'IU'},
    nombres={'MM': 'Más Madrid', 'IU': 'Podemos-IU', 'PODEMOS': 'Podemos', 'ARCO': 'ARCO', 'INICIA': 'Inicia'},
    lista_g1='la del PP de Francisco Javier Becerra',
    investidura=(f'El PP fue la lista más votada, con 10 de los 25 concejales, pero Ángel Viveros (PSOE) {lk(COS_23, "fue reelegido en 2023 con 13 votos")}: '
                 f'los 7 del PSOE, los 4 de Más Madrid y los 2 de Podemos-IU.'),
    h2_alcaldes='Del PCE al PSOE, con dos mandatos del PP',
    alcaldes_txt=[
        f'El PCE y después IU gobernaron Coslada de 1979 a 1999, con Ángel Berrendero y José Huélamo. Desde entonces se han alternado el PSOE y el PP: Juan Manuel '
        f'Granados (PSOE), Raúl López Vaquero (PP) de 2003 a 2007 y de 2011 a 2015, y Ángel Viveros (PSOE) de 2007 a 2011 y desde 2015 '
        f'({lk(COS_WIKI, "Wikipedia, Coslada")}).'],
    alcaldes=[('Ángel Berrendero', 'PCE', 'IU', '1979', '1981'), ('José Huélamo', 'PCE e IU', 'IU', '1981', '1999'), ('Juan Manuel Granados', 'PSOE', 'PSOE', '1999', '2003'),
              ('Raúl López Vaquero', 'PP', 'PP', '2003', '2007'), ('Ángel Viveros', 'PSOE', 'PSOE', '2007', '2011'), ('Raúl López Vaquero', 'PP', 'PP', '2011', '2015'),
              ('Ángel Viveros', 'PSOE', 'PSOE', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(COS_WIKI, 'Wikipedia, Coslada'), (COS_23, 'Ayuntamiento de Coslada (2023)')]),
    fuentes=[(COS_WIKI, 'Wikipedia, Coslada (alcaldes desde 1979)'), (COS_23, 'Ayuntamiento de Coslada, Viveros, reelegido alcalde (2023)')],
    faq_alcalde='Ángel Viveros (PSOE), alcalde desde 2015. En 2023 fue reelegido con los votos del PSOE, Más Madrid y Podemos-IU, aunque la lista más votada fue la del PP.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Coslada, pero el alcalde es del PSOE',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 10 de 25 concejales. Ángel Viveros (PSOE) siguió de alcalde con '
                          f'Más Madrid y Podemos-IU: 13 concejales.'),
    tuit=lambda x: (f'Coslada, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones, pero el alcalde es del PSOE.\n\n'
                    'El mapa, sección a sección:'),
)

# ===== TANDA 11 (de la 101 a la 110; Nacho, 12-12-2026: «Haz 500»)
# ------------------------------------------------------------------------------------------- SANTA LUCÍA DE TIRAJANA
SLT_WIKI = 'https://es.wikipedia.org/wiki/Santa_Luc%C3%ADa_de_Tirajana'
SLT_23 = 'https://rtvc.es/acuerdo-para-la-estabilidad-politica-a-santa-lucia-de-tirajana/'
SLT_25 = 'https://rtvc.es/alcalde-santa-lucia-tirajana-abandona-nueva-canarias/'
SLT_26 = 'https://rtvc.es/alcalde-santa-lucia-tirajana-revoca-tres-concejales-nc-29-enero-2026/'
ciudad_generica(
    '35022', slug='santa-lucia-de-tirajana-municipales-23m', fecha='2026-12-12', encuestas='santa-lucia-de-tirajana', lugar='Santa Lucía de Tirajana', corto_nombre='Santa Lucía',
    alias={'NC-FA': 'NC-FAC', 'NCA': 'NC-FAC', 'NCa': 'NC-FAC', 'AC': 'ACN', 'AC-INC': 'ACN', 'FORTALEZA': 'LA FORTALEZA', 'AV-SLT': 'AVSLT'},
    hist_nombres={'NC-FAC': 'Nueva Canarias', 'ACN': 'Asamblea Canaria', 'AVSLT': 'la Asamblea de Vecinos', 'ICAN': 'ICAN', 'CC': 'CC'},
    nombres={'NC-FAC': 'Nueva Canarias', 'LA FORTALEZA': 'La Fortaleza', 'UXGC': 'Unidos por Gran Canaria', 'AVSLT': 'Agrupación de Vecinos', 'USP': 'Unidas Sí Podemos',
             'SOMOS SANTA LUCÍA': 'Somos Santa Lucía'},
    cortos={'NC-FAC': 'NC', 'UXGC': 'UxGC'},
    lista_g1='la de Nueva Canarias de Francisco García',
    investidura=(f'Francisco García (Nueva Canarias), alcalde desde 2021, siguió en el cargo en 2023 con {lk(SLT_23, "un pacto de Nueva Canarias, el PSOE y Unidos por Gran Canaria")}: '
                 f'15 de los 25 concejales. En abril de 2025 {lk(SLT_25, "dejó Nueva Canarias")}, con otros cinco concejales, y siguió de alcalde. En enero de 2026 '
                 f'{lk(SLT_26, "retiró las competencias a tres concejales de Nueva Canarias")} y su gobierno quedó en minoría.'),
    h2_alcaldes='Seis alcaldes desde 1979',
    alcaldes_txt=[
        f'Carmelo Ramírez fue alcalde de 1979 a 1995, con la Asamblea de Vecinos, Asamblea Canaria e ICAN. Le siguieron Camilo Sánchez (ICAN y después CC) y Silverio '
        f'Matos (CC y después Nueva Canarias), hasta 2013, y Dunia González (Nueva Canarias), hasta 2019. De 2019 a 2021 gobernó La Fortaleza, con Santiago Rodríguez, '
        f'y desde 2021 es alcalde Francisco García ({lk(SLT_WIKI, "Wikipedia, Santa Lucía de Tirajana")}).'],
    alcaldes=[('Carmelo Ramírez', 'AVSLT, ACN e ICAN', 'LOCAL', '1979', '1995'), ('Camilo Sánchez', 'ICAN y CC', 'CC', '1995', '2001'),
              ('Silverio Matos', 'CC y Nueva Canarias', 'IZQ', '2001', '2013'), ('Dunia González', 'Nueva Canarias', 'IZQ', '2013', '2019'),
              ('Santiago Rodríguez', 'La Fortaleza', 'LOCAL', '2019', '2021'), ('Francisco García', 'Nueva Canarias', 'IZQ', '2021', 'en el cargo')],
    fuente_alcaldes=_fa([(SLT_WIKI, 'Wikipedia, Santa Lucía de Tirajana'), (SLT_23, 'RTVC (2023)')]),
    fuentes=[(SLT_WIKI, 'Wikipedia, Santa Lucía de Tirajana (alcaldes desde 1979)'), (SLT_23, 'RTVC, pacto de NC, PSOE y Unidos por Gran Canaria (2023)'),
             (SLT_25, 'RTVC, el alcalde deja Nueva Canarias (15-4-2025)'), (SLT_26, 'RTVC, el alcalde retira competencias a tres concejales de NC (29-1-2026)')],
    faq_alcalde=('Francisco García, alcalde desde 2021. Fue elegido por Nueva Canarias, que dejó en abril de 2025; desde enero de 2026 gobierna en minoría.'),
    titulo=lambda x: f'Nueva Canarias ganó en {_sec(x, "NC-FAC")} de las {x["C"]["secciones"]} secciones de Santa Lucía; en el 29N, el PSOE ganó en {_sec(x, "PSOE", "g26")}',
    entradilla=lambda x: (f'Nueva Canarias sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 25 concejales; el PSOE y La Fortaleza, 5 cada uno. '
                          f'En el 29N, el PSOE fue el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Santa Lucía de Tirajana, mayo de 2023: Nueva Canarias gana en {_sec(x, "NC-FAC")} de las {x["C"]["secciones"]} secciones.\n'
                    f'Santa Lucía, 29N: el PSOE gana en {_sec(x, "PSOE", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------- BENALMÁDENA
BEN2_WIKI = 'https://es.wikipedia.org/wiki/Benalm%C3%A1dena'
ciudad_generica(
    '29025', slug='benalmadena-municipales-23m', fecha='2026-12-12', encuestas='benalmadena', lugar='Benalmádena',
    alias={'IU ANDALUCIA': 'IU', 'CON ANDALUCÍA': 'IU', 'GIB BOLIN': 'GIB'},
    hist_nombres={'AIB': 'la Agrupación de Independientes', 'GIB': 'el GIB'},
    nombres={'IU': 'IU-Con Andalucía', 'SBM': 'Somos Benalmádena', 'POR MI PUEBLO': 'Por Mi Pueblo', 'GIB': 'GIB', 'AIB': 'AIB'},
    lista_g1='la del PP de Juan Antonio Lara',
    investidura=(f'Juan Antonio Lara (PP) es alcalde desde 2023 ({lk(BEN2_WIKI, "Wikipedia")}), con la mayoría absoluta de su partido: 13 de los 25 concejales.'),
    h2_alcaldes='Del GIB de Bolín al PP',
    alcaldes_txt=[
        f'Enrique Bolín, de grupos independientes, fue alcalde de 1979 a 1985 y de 1995 a 2007; entre medias gobernaron Ramón Rico (GIB) y Javier Ortiz (PSOE). '
        f'Desde 2007 se han alternado el PSOE y el PP: Javier Carnero, Enrique Moya, Paloma García y, de 2015 a 2023, Víctor Navas (PSOE) '
        f'({lk(BEN2_WIKI, "Wikipedia, Benalmádena")}).'],
    alcaldes=[('Enrique Bolín', 'AIB', 'LOCAL', '1979', '1985'), ('Ramón Rico', 'GIB', 'LOCAL', '1985', '1991'), ('Javier Ortiz', 'PSOE', 'PSOE', '1991', '1995'),
              ('Enrique Bolín', 'GIB', 'LOCAL', '1995', '2007'), ('Javier Carnero', 'PSOE', 'PSOE', '2007', '2009'), ('Enrique Moya', 'PP', 'PP', '2009', '2011'),
              ('Javier Carnero', 'PSOE', 'PSOE', '2011', '2012'), ('Paloma García', 'PP', 'PP', '2012', '2015'), ('Víctor Navas', 'PSOE', 'PSOE', '2015', '2023'),
              ('Juan Antonio Lara', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(BEN2_WIKI, 'Wikipedia, Benalmádena')]),
    fuentes=[(BEN2_WIKI, 'Wikipedia, Benalmádena (alcaldes desde 1979)')],
    faq_alcalde='Juan Antonio Lara (PP), alcalde desde 2023. En las municipales de 2023 el PP sacó 13 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Benalmádena y recuperó la alcaldía',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 13 de 25 concejales, la mayoría absoluta; el PSOE, que gobernaba, 9. '
                          f'En el 29N, el PP ganó en {_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Benalmádena, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones y recupera la alcaldía.\n\n'
                    'El mapa, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- PALENCIA
PAL_WIKI = 'https://es.wikipedia.org/wiki/Palencia'
PAL_23 = 'https://es.wikipedia.org/wiki/Miriam_Andr%C3%A9s_Prieto'
ciudad_generica(
    '34120', slug='palencia-municipales-23m', fecha='2026-12-12', encuestas='palencia', lugar='Palencia',
    alias={'IU-PODEMOS': 'IU', 'PODEMOS-EQUO': 'PODEMOS'},
    nombres={'VP': 'Vamos Palencia', 'IU': 'IU-Podemos', 'GP': 'Ganemos Palencia', 'PODEMOS': 'Podemos'},
    lista_g1='la del PSOE de Miriam Andrés',
    investidura=(f'Miriam Andrés (PSOE) {lk(PAL_23, "es alcaldesa desde el 17 de junio de 2023")} como cabeza de la lista más votada: nadie sumó la mayoría '
                 f'absoluta y el PSOE tenía 10 de los 25 concejales.'),
    h2_alcaldes='PSOE y PP, con cuatro años de Ciudadanos',
    alcaldes_txt=[
        f'Francisco Jambrina (UCD y después AP) fue alcalde de 1979 a 1987. Heliodoro Gallego (PSOE) lo fue de 1991 a 1995 y de 1999 a 2011; entre medias, Antonio '
        f'Encina y Marcelo de Manuel, del PP. Alfonso Polanco (PP) gobernó de 2011 a 2019 y Mario Simón (Ciudadanos), con los votos del PP y Vox, de 2019 a 2023 '
        f'({lk(PAL_WIKI, "Wikipedia, Palencia")}).'],
    alcaldes=[('Francisco Jambrina', 'UCD y AP', 'PP', '1979', '1987'), ('Antonio Encina', 'PP', 'PP', '1987', '1991'), ('Heliodoro Gallego', 'PSOE', 'PSOE', '1991', '1995'),
              ('Marcelo de Manuel', 'PP', 'PP', '1995', '1999'), ('Heliodoro Gallego', 'PSOE', 'PSOE', '1999', '2011'), ('Alfonso Polanco', 'PP', 'PP', '2011', '2019'),
              ('Mario Simón', 'Ciudadanos', 'CS', '2019', '2023'), ('Miriam Andrés', 'PSOE', 'PSOE', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(PAL_WIKI, 'Wikipedia, Palencia'), (PAL_23, 'Wikipedia, Miriam Andrés')]),
    fuentes=[(PAL_WIKI, 'Wikipedia, Palencia (alcaldes desde 1979)'), (PAL_23, 'Wikipedia, Miriam Andrés Prieto')],
    faq_alcalde='Miriam Andrés (PSOE), alcaldesa desde 2023 como cabeza de la lista más votada. En 2023 el PSOE sacó 10 de los 25 concejales.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Palencia; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'El PSOE de Miriam Andrés sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 10 de 25 concejales; el PP, 8. En el 29N, el PP '
                          f'fue el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Palencia, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nPalencia, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------ ALCALÁ DE GUADAÍRA
AGU_WIKI = 'https://es.wikipedia.org/wiki/Alcal%C3%A1_de_Guada%C3%ADra'
AGU_23 = 'https://www.alcaladeguadaira.es/noticias/7481/%E2%80%8Bana-isabel-jimenez-elegida-alcaldesa-de-alcala-de-guadaira'
ciudad_generica(
    '41004', slug='alcala-de-guadaira-municipales-23m', fecha='2026-12-12', encuestas='alcala-de-guadaira', lugar='Alcalá de Guadaíra', corto_nombre='Alcalá',
    alias={'AxSI': 'UA', 'ADELANTE ANDALUCÍA': 'ADELANTE', 'CON ANDALUCÍA': 'CONAND', 'ALCALA NOS IMPORTA': 'ANI'},
    nombres={'UA': 'Andalucía por Sí', 'ADELANTE': 'Adelante Andalucía', 'CONAND': 'Con Andalucía', 'ANI': 'Alcalá Nos Importa'},
    cortos={'UA': 'AxSí'},
    lista_g1='la del PSOE de Ana Isabel Jiménez',
    investidura=(f'Ana Isabel Jiménez (PSOE), alcaldesa desde 2016, {lk(AGU_23, "fue reelegida en 2023 con 13 votos")}: los 11 del PSOE y los 2 de Andalucía por Sí, '
                 f'con la que gobierna.'),
    h2_alcaldes='Cinco alcaldes, todos del PSOE',
    alcaldes_txt=[
        f'El PSOE ha gobernado Alcalá de Guadaíra desde 1979 y ha ganado las doce municipales: Félix Juan Montero, Manuel Hermosín, Guillermina Peco, Antonio '
        f'Gutiérrez Limones, de 1995 a 2016, y desde entonces Ana Isabel Jiménez ({lk(AGU_WIKI, "Wikipedia, Alcalá de Guadaíra")}).'],
    alcaldes=[('Félix Juan Montero', 'PSOE', 'PSOE', '1979', '1982'), ('Manuel Hermosín', 'PSOE', 'PSOE', '1982', '1994'), ('Guillermina Peco', 'PSOE', 'PSOE', '1994', '1995'),
              ('Antonio Gutiérrez Limones', 'PSOE', 'PSOE', '1995', '2016'), ('Ana Isabel Jiménez', 'PSOE', 'PSOE', '2016', 'en el cargo')],
    fuente_alcaldes=_fa([(AGU_WIKI, 'Wikipedia, Alcalá de Guadaíra'), (AGU_23, 'Ayuntamiento de Alcalá de Guadaíra (2023)')]),
    fuentes=[(AGU_WIKI, 'Wikipedia, Alcalá de Guadaíra (alcaldes desde 1979)'), (AGU_23, 'Ayuntamiento de Alcalá de Guadaíra, Ana Isabel Jiménez, elegida alcaldesa (2023)')],
    faq_alcalde='Ana Isabel Jiménez (PSOE), alcaldesa desde 2016. En 2023 fue reelegida con los votos del PSOE y de Andalucía por Sí.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Alcalá de Guadaíra, que gobierna desde 1979',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales. En el 29N, el PP fue el más votado, con el '
                          f'{x["p1"](x["C"]["g26_g1_pct"])} %, y ganó en {_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Alcalá de Guadaíra, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nAlcalá, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------ PATERNA
PAT_WIKI = 'https://es.wikipedia.org/wiki/Paterna'
ciudad_generica(
    '46190', slug='paterna-municipales-23m', fecha='2026-12-12', encuestas='paterna', lugar='Paterna',
    alias={'ACORD PER GUANYAR': 'COMP', 'COMPROMÍS M': 'COMP', 'PODEM-EUPV:UNIDAS': 'PODEM'},
    nombres={'COMP': 'Compromís', 'PODEM': 'Podem-EUPV'},
    lista_g1='la del PSOE de Juan Antonio Sagredo',
    investidura=(f'Juan Antonio Sagredo (PSOE), alcalde desde 2015, siguió en el cargo tras las municipales de 2023 con la mayoría absoluta de su partido: 14 de los 25 '
                 f'concejales ({lk(PAT_WIKI, "Wikipedia")}).'),
    h2_alcaldes='El PSOE, con dos etapas del PP',
    alcaldes_txt=[
        f'Bernardino Giménez (PSOE) fue alcalde de 1979 a 1991. El PP gobernó de 1995 a 1997, con José Francisco Romero, y de 2007 a 2015, con Lorenzo Agustí y Elena '
        f'Martínez; el resto del tiempo, el PSOE. Desde 2015 es alcalde Juan Antonio Sagredo ({lk(PAT_WIKI, "Wikipedia, Paterna")}).'],
    alcaldes=[('Bernardino Giménez', 'PSOE', 'PSOE', '1979', '1991'), ('José Enrique Bargues', 'PSOE', 'PSOE', '1991', '1995'), ('José Francisco Romero', 'PP', 'PP', '1995', '1997'),
              ('Francisco Borruey', 'PSOE', 'PSOE', '1997', '2007'), ('Lorenzo Agustí', 'PP', 'PP', '2007', '2014'), ('Elena Martínez', 'PP', 'PP', '2014', '2015'),
              ('Juan Antonio Sagredo', 'PSOE', 'PSOE', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(PAT_WIKI, 'Wikipedia, Paterna')]),
    fuentes=[(PAT_WIKI, 'Wikipedia, Paterna (alcaldes desde 1979)')],
    faq_alcalde='Juan Antonio Sagredo (PSOE), alcalde desde 2015. En las municipales de 2023 el PSOE sacó 14 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Paterna; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'El PSOE de Juan Antonio Sagredo sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 25 concejales, la mayoría absoluta. '
                          f'En el 29N, el PP fue el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Paterna, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nPaterna, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------- CIUDAD REAL
CRE_WIKI = 'https://es.wikipedia.org/wiki/Ciudad_Real'
CRE_23 = 'https://theobjective.com/espana/politica/2023-06-16/pp-vox-ciudad-real-igualdad/'
CRE_25 = 'https://www.elindependiente.com/espana/castilla-la-mancha/2025/02/27/pp-vox-gobierno-ciudad-real-roto-cuadernillo-diversidad-familias/'
ciudad_generica(
    '13034', slug='ciudad-real-municipales-23m', fecha='2026-12-12', encuestas='ciudad-real', lugar='Ciudad Real',
    alias={'UNIDAS - IU - PODEMOS': 'IU', 'Podemos-IU': 'IU'},
    hist_nombres={'AICR': 'una agrupación de independientes'},
    nombres={'IU': 'IU-Podemos', 'AICR': 'AICR'},
    lista_g1='la del PP de Francisco Cañizares',
    investidura=(f'Francisco Cañizares (PP) es alcalde desde 2023 con {lk(CRE_23, "un pacto con Vox")}: 15 de los 25 concejales, 11 del PP y 4 de Vox. En febrero '
                 f'de 2025 {lk(CRE_25, "cesó a los cuatro concejales de Vox")} y gobierna en minoría.'),
    h2_alcaldes='El PP gobierna desde 1995, salvo ocho años de PSOE y Ciudadanos',
    tabla_alcaldes=('Los alcaldes de Ciudad Real desde 1995', 'Alcalde, partido y mandato', 'Alcalde'),
    alcaldes_txt=[
        f'Desde 1995 han gobernado Ciudad Real el PP, con Francisco Gil-Ortega y Rosa Romero, hasta 2015; Pilar Zamora (PSOE), de 2015 a 2021, y Eva Masías '
        f'(Ciudadanos), de 2021 a 2023 ({lk(CRE_WIKI, "Wikipedia, Ciudad Real")}).'],
    alcaldes=[('Francisco Gil-Ortega', 'PP', 'PP', '1995', '2007'), ('Rosa Romero', 'PP', 'PP', '2007', '2015'), ('Pilar Zamora', 'PSOE', 'PSOE', '2015', '2021'),
              ('Eva Masías', 'Ciudadanos', 'CS', '2021', '2023'), ('Francisco Cañizares', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(CRE_WIKI, 'Wikipedia, Ciudad Real'), (CRE_23, 'The Objective (16-6-2023)')]),
    fuentes=[(CRE_WIKI, 'Wikipedia, Ciudad Real (alcaldes)'), (CRE_23, 'The Objective, acuerdo de PP y Vox en Ciudad Real (16-6-2023)'),
             (CRE_25, 'El Independiente, Cañizares cesa a los concejales de Vox (27-2-2025)')],
    faq_alcalde='Francisco Cañizares (PP), alcalde desde 2023. Llegó con un pacto con Vox, que salió del gobierno en febrero de 2025.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Ciudad Real; en el 29N, en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales; el PSOE, 9, y Vox, 4. En el 29N subió al '
                          f'{x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Ciudad Real, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\nCiudad Real, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------- AVILÉS
AVI_WIKI = 'https://es.wikipedia.org/wiki/Avil%C3%A9s'
AVI_23 = 'https://www.europapress.es/asturias/noticia-marivi-monteserin-revalida-alcaldia-gracias-pacto-cambia-aviles-20230617132643.html'
ciudad_generica(
    '33004', slug='aviles-municipales-23m', fecha='2026-12-12', encuestas='aviles', lugar='Avilés',
    alias={'PODEMOS - IU - CXASTURIES': 'CAMBIA', 'PODEMOS-IU-CxASTURIES': 'CAMBIA'},
    nombres={'CAMBIA': 'Cambia Avilés', 'AVILÉS EN MARCHA': 'Avilés en Marcha', 'VERDES-EQUO': 'Verdes Equo', 'FORO ASTURIAS': 'Foro', 'GAC': 'GAC'},
    lista_g1='la del PSOE de Mariví Monteserín',
    investidura=(f'PSOE y PP empataron a 9 concejales. Mariví Monteserín (PSOE), alcaldesa desde 2015, {lk(AVI_23, "revalidó la alcaldía en 2023 con un pacto con Cambia Avilés")} '
                 f'(Podemos e IU): suman 13 de los 25.'),
    h2_alcaldes='El PSOE, salvo cuatro años del PP',
    alcaldes_txt=[
        f'El PSOE ha gobernado Avilés desde 1979, con Manuel Ponga, Santiago Rodríguez Vega, Pilar Varela y, desde 2015, Mariví Monteserín. La excepción fue Agustín '
        f'González (PP), de 1995 a 1999 ({lk(AVI_WIKI, "Wikipedia, Avilés")}).'],
    alcaldes=[('Manuel Ponga', 'PSOE', 'PSOE', '1979', '1988'), ('Santiago Rodríguez Vega', 'PSOE', 'PSOE', '1988', '1995'), ('Agustín González', 'PP', 'PP', '1995', '1999'),
              ('Santiago Rodríguez Vega', 'PSOE', 'PSOE', '1999', '2007'), ('Pilar Varela', 'PSOE', 'PSOE', '2007', '2015'), ('Mariví Monteserín', 'PSOE', 'PSOE', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(AVI_WIKI, 'Wikipedia, Avilés'), (AVI_23, 'Europa Press (17-6-2023)')]),
    fuentes=[(AVI_WIKI, 'Wikipedia, Avilés (alcaldes desde 1979)'), (AVI_23, 'Europa Press, Monteserín revalida la alcaldía con Cambia Avilés (17-6-2023)')],
    faq_alcalde='Mariví Monteserín (PSOE), alcaldesa desde 2015. En 2023 revalidó la alcaldía con un pacto con Cambia Avilés.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Avilés y el PP, en {_sec(x, "PP")}',
    entradilla=lambda x: (f'PSOE y PP empataron en mayo de 2023 a 9 concejales; el PSOE sacó el {x["p1"](x["C"]["m23_g1_pct"])} %. En el 29N, el PSOE fue '
                          f'también el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Avilés, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones; el PP, en {_sec(x, "PP")}.\n\n'
                    'Empate a 9 concejales. El mapa, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------------- GETXO
GET_WIKI = 'https://es.wikipedia.org/wiki/Guecho'
GET_26 = 'https://orain.eus/es/politica/2026/01/29/amaia-agirre-alcaldesa-getxo-no-voy-dimitir/'
GET_26B = 'https://orain.eus/es/politica/2026/04/13/amaia-aguirre-no-se-presentara-la-reeleccion-alcaldesa-getxo/'
ciudad_generica(
    '48044', slug='getxo-municipales-23m', fecha='2026-12-12', encuestas='getxo', lugar='Getxo',
    alias={'ELKARREKIN PODEMOS-EZKER ANITZA/IU-ALIANZA VERDE': 'PODEMOS', 'PODEMOS, EZKER ANITZA-IU, EQUO BERDEAK': 'PODEMOS'},
    nombres={'PSOE': 'PSE-EE', 'PODEMOS': 'Elkarrekin Podemos', 'LXE': 'Libres por Euskadi'},
    gen_nombres={'PSOE': 'el PSE-EE'}, nom26={'PSOE': 'el PSE-EE'}, hist_nombres={'PSOE': 'el PSE-EE'},
    lista_g1='la del PNV de Amaia Agirre',
    investidura=(f'Amaia Agirre (PNV), alcaldesa desde 2019, siguió en el cargo tras las municipales de 2023 y {lk(GET_26, "gobierna en coalición con el PSE-EE")}, '
                 f'en minoría: 12 de los 25 concejales. En abril de 2026 {lk(GET_26B, "anunció que no se presentará en 2027")}.'),
    h2_alcaldes='Ocho alcaldes, todos del PNV',
    alcaldes_txt=[
        f'El PNV ha gobernado Getxo desde 1979 y ha ganado las doce municipales. Sus alcaldes más largos fueron Humberto Cirarda, de 1991 a 1999; Iñaki Zarraoa, de 1999 '
        f'a 2007, e Imanol Landa, de 2007 a 2019 ({lk(GET_WIKI, "Wikipedia, Getxo")}).'],
    alcaldes=[('Jesús Javier Aguirre', 'PNV', 'PNV', '1979', '1980'), ('Francisco Javier Urrechua', 'PNV', 'PNV', '1980', '1983'), ('Juan Ramón Barquín', 'PNV', 'PNV', '1983', '1987'),
              ('Javier de Sarria', 'PNV', 'PNV', '1987', '1991'), ('Humberto Cirarda', 'PNV', 'PNV', '1991', '1999'), ('Iñaki Zarraoa', 'PNV', 'PNV', '1999', '2007'),
              ('Imanol Landa', 'PNV', 'PNV', '2007', '2019'), ('Amaia Agirre', 'PNV', 'PNV', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(GET_WIKI, 'Wikipedia, Getxo')]),
    fuentes=[(GET_WIKI, 'Wikipedia, Getxo (alcaldes desde 1979)'), (GET_26, 'Orain, el gobierno de PNV y PSE-EE en Getxo (29-1-2026)'),
             (GET_26B, 'Orain, Agirre no se presentará a la reelección (13-4-2026)')],
    faq_alcalde='Amaia Agirre (PNV), alcaldesa desde 2019. Gobierna con el PSE-EE, en minoría, y ha anunciado que no se presentará en 2027.',
    titulo=lambda x: f'El PNV ganó en {_sec(x, "PNV")} de las {x["C"]["secciones"]} secciones de Getxo; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'El PNV sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 25 concejales; el PP y EH Bildu, 6 cada uno. En el 29N, el PP '
                          f'fue el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Getxo, mayo de 2023: el PNV gana en {_sec(x, "PNV")} de las {x["C"]["secciones"]} secciones.\nGetxo, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------ SAGUNTO
SAG_WIKI = 'https://es.wikipedia.org/wiki/Sagunto'
SAG_23 = 'https://www.elperiodic.com/sagunto/quedado-constituida-corporacion-municipal-2023-2027-investido-alcalde-socialista-dario-moreno-lerga_909221'
ciudad_generica(
    '46220', slug='sagunto-municipales-23m', fecha='2026-12-12', encuestas='sagunto', lugar='Sagunto',
    alias={'INICIATIVA PORTEÑA': 'IP', 'ACORD PER GUANYAR': 'COMP', 'COMPROMIS M': 'COMP', 'EUPV - PODEM: UNIDAS': 'IU', 'EUPV': 'IU', 'COMPROMIS': 'COMP'},
    hist_nombres={'COMP': 'Compromís'},
    nombres={'IP': 'Iniciativa Porteña', 'COMP': 'Compromís', 'IU': 'EUPV-Podem'},
    lista_g1='la del PSOE de Darío Moreno',
    investidura=(f'Darío Moreno (PSOE), alcalde desde 2019, {lk(SAG_23, "fue reelegido en 2023")} como cabeza de la lista más votada, con los 12 votos del PSOE: '
                 f'Iniciativa Porteña y EUPV se abstuvieron.'),
    h2_alcaldes='El PSOE, el PP y cuatro años de Compromís',
    alcaldes_txt=[
        f'El PSOE gobernó Sagunto casi siempre hasta 1997, con un mandato de la Candidatura Independent per Sagunt (1987-1991). El PP gobernó de 1997 a 2003 y de 2007 '
        f'a 2015; entre medias, Glòria Calero (PSOE). Josep Francesc Fernández (Compromís) fue alcalde de 2015 a 2019, y desde entonces lo es Darío Moreno '
        f'({lk(SAG_WIKI, "Wikipedia, Sagunto")}).'],
    alcaldes=[('Manuel Carbó', 'PSOE', 'PSOE', '1979', '1983'), ('José García Felipe', 'PSOE', 'PSOE', '1983', '1984'), ('Francisco Crispín', 'PSOE', 'PSOE', '1984', '1987'),
              ('José García Felipe', 'CIPS', 'LOCAL', '1987', '1991'), ('Manuel Girona', 'PSOE', 'PSOE', '1991', '1997'), ('Silvestre Borràs', 'PP', 'PP', '1997', '2003'),
              ('Glòria Calero', 'PSOE', 'PSOE', '2003', '2007'), ('Alfredo Castelló', 'PP', 'PP', '2007', '2014'), ('Sergio Muniesa', 'PP', 'PP', '2014', '2015'),
              ('Josep Francesc Fernández', 'Compromís', 'IZQ', '2015', '2019'), ('Darío Moreno', 'PSOE', 'PSOE', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(SAG_WIKI, 'Wikipedia, Sagunto'), (SAG_23, 'El Periòdic (17-6-2023)')]),
    fuentes=[(SAG_WIKI, 'Wikipedia, Sagunto (alcaldes desde 1979)'), (SAG_23, 'El Periòdic, Darío Moreno, investido alcalde (17-6-2023)')],
    faq_alcalde='Darío Moreno (PSOE), alcalde desde 2019. En 2023 el PSOE sacó 12 de los 25 concejales y gobierna en minoría.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Sagunto, con el {x["p1"](x["C"]["m23_g1_pct"])} %',
    entradilla=lambda x: (f'El PSOE de Darío Moreno sacó en mayo de 2023 12 de 25 concejales, a uno de la mayoría absoluta. En el 29N fue también el más votado, '
                          f'con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Sagunto, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones, con el {x["p1"](x["C"]["m23_g1_pct"])} %.\n\n'
                    'El mapa, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------- MAJADAHONDA
MAJ_WIKI = 'https://es.wikipedia.org/wiki/Majadahonda'
ciudad_generica(
    '28080', slug='majadahonda-municipales-23m', fecha='2026-12-12', encuestas='majadahonda', lugar='Majadahonda',
    alias={'MM - IU': 'MM', 'SMJD-MM': 'MM', 'CMj': 'CMJ'},
    nombres={'MM': 'Más Madrid-IU', 'VPMJ': 'Vecinos por Majadahonda', 'CMJ': 'Centristas Majadahonda'},
    lista_g1='la del PP de Lola Moreno',
    investidura=(f'Lola Moreno (PP) {lk(TO_MAD23, "fue elegida alcaldesa en 2023")} con la mayoría absoluta de su partido: 15 de los 25 concejales.'),
    h2_alcaldes='El PP gobierna desde 1989',
    alcaldes_txt=[
        f'El PSOE gobernó Majadahonda de 1979 a 1987, con tres alcaldes, y el CDS de 1987 a 1989. Desde 1989 gobierna el PP: Ricardo Romero de Tejada, Guillermo Ortega, '
        f'Narciso de Foxá, de 2005 a 2019, y José Luis Álvarez Ustarroz ({lk(MAJ_WIKI, "Wikipedia, Majadahonda")}).'],
    alcaldes=[('José María Rodríguez Colorado', 'PSOE', 'PSOE', '1979', '1980'), ('Francisco de Vera', 'PSOE', 'PSOE', '1980', '1982'), ('Luis Egea', 'PSOE', 'PSOE', '1982', '1987'),
              ('Roberto Rodríguez Solano', 'CDS', 'CDS', '1987', '1989'), ('Ricardo Romero de Tejada', 'PP', 'PP', '1989', '2001'), ('Guillermo Ortega', 'PP', 'PP', '2001', '2005'),
              ('Narciso de Foxá', 'PP', 'PP', '2005', '2019'), ('José Luis Álvarez Ustarroz', 'PP', 'PP', '2019', '2023'), ('Lola Moreno', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(MAJ_WIKI, 'Wikipedia, Majadahonda'), (TO_MAD23, 'The Objective (19-6-2023)')]),
    fuentes=[(MAJ_WIKI, 'Wikipedia, Majadahonda (alcaldes desde 1979)'), (TO_MAD23, 'The Objective, los alcaldes de la Comunidad de Madrid (19-6-2023)')],
    faq_alcalde='Lola Moreno (PP), alcaldesa desde 2023. En las municipales de 2023 el PP sacó 15 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Majadahonda, que gobierna desde 1989',
    entradilla=lambda x: (f'El PP de Lola Moreno sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 15 de 25 concejales; Vox fue segundo, con 4. En el 29N, '
                          f'el PP subió al {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Majadahonda, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones.\n\n'
                    'Gobierna desde 1989. El mapa, sección a sección:'),
)

# ===== TANDA 12 (de la 111 a la 120; Nacho, 12-12-2026: «Haz 500»)
# --------------------------------------------------------------------------------------------- VILANOVA I LA GELTRÚ
VNG_WIKI = 'https://es.wikipedia.org/wiki/Villanueva_y_Geltr%C3%BA'
ciudad_generica(
    '08307', slug='vilanova-i-la-geltru-municipales-23m', fecha='2026-12-12', encuestas='vilanova-i-la-geltru', lugar='Vilanova i la Geltrú', corto_nombre='Vilanova',
    **{**CAT, 'hist_nombres': {'PSOE': 'el PSC', 'JUNTS': 'CiU y Junts'}},
    alias={'ERC - AM': 'ERC', 'CM': 'JUNTS', 'CUP-AMUNT': 'CUP', 'CUP - AMUNT': 'CUP', 'VECP - C': 'ECP', 'TRANSFORMEM-VNG': 'TRANSFORMEM'},
    nombres={'PSOE': 'PSC', 'TRANSFORMEM': 'Transformem Vilanova', 'ECP': 'Vilanova en Comú Podem', 'JUNTS': 'Junts', 'SVNG': 'Som VNG'},
    cortos={'ECP': 'En Comú', 'TRANSFORMEM': 'Transformem'},
    lista_g1='la del PSC de Juan Luis Ruiz',
    investidura=(f'Juan Luis Ruiz (PSC) es alcalde desde junio de 2023 ({lk(VNG_WIKI, "Wikipedia")}). El PSC sacó 11 de los 25 concejales, a dos de la mayoría absoluta, '
                 f'y volvió a la alcaldía tras el mandato de Olga Arnau (ERC).'),
    h2_alcaldes='Del PSC a CiU, ERC y otra vez el PSC',
    alcaldes_txt=[
        f'Jaume Casanovas (PSC) fue alcalde de 1979 a 1991, y Josep González (Iniciativa), de 1991 a 1995. Desde entonces la alcaldía ha pasado del PSC a CiU varias '
        f'veces: Esteve Orriols (CiU), Sixte Moral y Joan Ignasi Elena (PSC), Neus Lloveras (CiU), de 2011 a 2019, y Olga Arnau (ERC), de 2019 a 2023 '
        f'({lk(VNG_WIKI, "Wikipedia, Vilanova i la Geltrú")}).'],
    alcaldes=[('Jaume Casanovas', 'PSC', 'PSOE', '1979', '1991'), ('Josep González', 'IC', 'IU', '1991', '1995'), ('Esteve Orriols', 'CiU', 'JUNTS', '1995', '1999'),
              ('Sixte Moral', 'PSC', 'PSOE', '1999', '2005'), ('Joan Ignasi Elena', 'PSC', 'PSOE', '2005', '2011'), ('Neus Lloveras', 'CiU', 'JUNTS', '2011', '2019'),
              ('Olga Arnau', 'ERC', 'ERC', '2019', '2023'), ('Juan Luis Ruiz', 'PSC', 'PSOE', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(VNG_WIKI, 'Wikipedia, Vilanova i la Geltrú')]),
    fuentes=[(VNG_WIKI, 'Wikipedia, Vilanova i la Geltrú (alcaldes desde 1979 y municipales de 2023)')],
    faq_alcalde='Juan Luis Ruiz (PSC), alcalde desde 2023. En las municipales de 2023 el PSC sacó 11 de los 25 concejales.',
    titulo=lambda x: f'El PSC ganó en las {x["C"]["secciones"]} secciones de Vilanova i la Geltrú; en el 29N, en {_sec(x, "PSOE", "g26")}',
    entradilla=lambda x: (f'El PSC de Juan Luis Ruiz sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales; ERC y Transformem, 3 cada uno. '
                          f'En el 29N, el PSC fue también el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Vilanova i la Geltrú, mayo de 2023: el PSC gana en las {x["C"]["secciones"]} secciones.\nVilanova, 29N: el PSC gana en {_sec(x, "PSOE", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------- TORREMOLINOS
TOR_WIKI = 'https://es.wikipedia.org/wiki/Torremolinos'
TOR_15 = 'https://www.euroweeklynews.com/2015/06/15/ringing-in-the-changes-across-the-costa-del-sol/'
TOR_21 = 'https://okdiario.com/andalucia/margarita-del-cid-pp-nueva-alcaldesa-torremolinos-triunfar-mocion-censura-contra-psoe-8305112'
TOR_23 = 'https://www.esdiario.com/nacional/230618/133867/alcaldesa-torremolinos-emotivo-discurso-reelegida-cancer-de-mama.html'
ciudad_generica(
    '29901', slug='torremolinos-municipales-23m', fecha='2026-12-12', encuestas='torremolinos', lugar='Torremolinos',
    alias={'CON ANDALUCÍA': 'IU', 'ADELANTE': 'IU'},
    nombres={'IU': 'Con Andalucía', 'UPT': 'Unión del Pueblo de Torremolinos', 'TÚPA': 'Torremolinos Único', 'POR MI PUEBLO': 'Por Mi Pueblo'},
    lista_g1='la del PP de Margarita del Cid',
    investidura=(f'Margarita del Cid (PP) {lk(TOR_23, "fue reelegida alcaldesa en junio de 2023")} con la mayoría absoluta de su partido: 17 de los 25 concejales. '
                 f'Había llegado a la alcaldía en diciembre de 2021 con {lk(TOR_21, "una moción de censura")} del PP, Vox, Ciudadanos y dos concejales no adscritos.'),
    h2_alcaldes='Tres alcaldes desde 1991',
    tabla_alcaldes=('Los alcaldes de Torremolinos desde 1991', 'Alcalde, partido y mandato. Torremolinos se separó de Málaga en 1988', 'Alcalde'),
    alcaldes_txt=[
        f'Torremolinos se separó de Málaga en 1988 y votó por primera vez en unas municipales en 1991. Pedro Fernández Montes (PP) fue alcalde de 1991 a 2015 '
        f'({lk(TOR_WIKI, "Wikipedia, Torremolinos")}). En 2015 el PP perdió la mayoría absoluta y José Ortiz (PSOE) {lk(TOR_15, "llegó a la alcaldía")} con el apoyo de '
        f'Ciudadanos, Costa del Sol Sí Puede e IU; siguió en 2019, aunque el PP fue el más votado, hasta la moción de censura de 2021.'],
    alcaldes=[('Pedro Fernández Montes', 'PP', 'PP', '1991', '2015'), ('José Ortiz', 'PSOE', 'PSOE', '2015', '2021'), ('Margarita del Cid', 'PP', 'PP', '2021', 'en el cargo')],
    fuente_alcaldes=_fa([(TOR_WIKI, 'Wikipedia, Torremolinos'), (TOR_15, 'Euro Weekly News (15-6-2015)'), (TOR_21, 'OKDiario (20-12-2021)')]),
    fuentes=[(TOR_WIKI, 'Wikipedia, Torremolinos'), (TOR_15, 'Euro Weekly News, los cambios de alcalde en la Costa del Sol (15-6-2015)'),
             (TOR_21, 'OKDiario, Margarita del Cid, alcaldesa tras la moción de censura (20-12-2021)'), (TOR_23, 'ESdiario, Margarita del Cid, reelegida alcaldesa (18-6-2023)')],
    faq_alcalde='Margarita del Cid (PP), alcaldesa desde diciembre de 2021. En las municipales de 2023 el PP sacó 17 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Torremolinos, con el {x["p1"](x["C"]["m23_g1_pct"])} %',
    entradilla=lambda x: (f'El PP de Margarita del Cid sacó en mayo de 2023 17 de 25 concejales; el PSOE, 5. En el 29N, el PP fue también el más votado, con el '
                          f'{x["p1"](x["C"]["g26_g1_pct"])} %, y ganó en {_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Torremolinos, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones, con el {x["p1"](x["C"]["m23_g1_pct"])} %.\n\n'
                    'El mapa, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- ARRECIFE
ARR_WIKI = 'https://es.wikipedia.org/wiki/Arrecife_(Las_Palmas)'
ARR_23 = ('https://www.lavozdelanzarote.com/en/news/politics/yonathan-de-leon-the-new-mayor-of-arrecife-i-face-with-enthusiasm-the-great-challenge-of-being-mayor-of-the-'
          'city_219858_102.html')
ciudad_generica(
    '35004', slug='arrecife-municipales-23m', fecha='2026-12-12', encuestas='arrecife', lugar='Arrecife',
    alias={'CCa-PNC': 'CC', 'CCA': 'CC', 'PODEMOS EQUO': 'USP', 'SOMOSLAN-NC': 'NC-FAC'},
    hist_nombres={'CC': 'Coalición Canaria', 'PIL': 'el PIL'},
    nombres={'CC': 'Coalición Canaria', 'NC-FAC': 'Nueva Canarias', 'USP': 'Unidas Sí Podemos', 'LEP': 'Lanzarote en Pie', 'DVC': 'Drago Verdes Canarias', 'PIL': 'PIL'},
    cortos={'NC-FAC': 'NC'},
    lista_g1='la del PSOE',
    investidura=(f'El PSOE fue el más votado, pero el PP y Coalición Canaria pactaron: Astrid Pérez (PP), alcaldesa desde 2019, fue elegida con 14 votos '
                 f'({lk(ARR_WIKI, "Wikipedia")}). El 7 de julio de 2023 dejó el cargo al ser elegida presidenta del Parlamento de Canarias y '
                 f'{lk(ARR_23, "la relevó Yonathan de León")}, número tres de la lista del PP.'),
    h2_alcaldes='Dos elecciones seguidas sin la lista más votada en la alcaldía',
    tabla_alcaldes=('Los alcaldes de Arrecife desde 2019', 'Alcalde, partido y mandato', 'Alcalde'),
    alcaldes_txt=[
        f'En 2019 la lista más votada fue la de Coalición Canaria, con 9 concejales, y Astrid Pérez (PP) fue elegida alcaldesa con 13 votos. En 2023 ganó el PSOE y '
        f'el PP volvió a la alcaldía con Coalición Canaria ({lk(ARR_WIKI, "Wikipedia, Arrecife")}).'],
    alcaldes=[('Astrid Pérez', 'PP', 'PP', '2019', '2023'), ('Yonathan de León', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(ARR_WIKI, 'Wikipedia, Arrecife'), (ARR_23, 'La Voz de Lanzarote (2023)')]),
    fuentes=[(ARR_WIKI, 'Wikipedia, Arrecife (alcaldes de 2019 y 2023)'), (ARR_23, 'La Voz de Lanzarote, Yonathan de León, nuevo alcalde de Arrecife (2023)')],
    faq_alcalde=('Yonathan de León (PP), alcalde desde julio de 2023. Relevó a Astrid Pérez, elegida en junio con los votos del PP y Coalición Canaria, cuando ella pasó a '
                 'presidir el Parlamento de Canarias.'),
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Arrecife, pero gobierna el PP',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 25 concejales; el PP y Coalición Canaria, 7 cada uno, y sumaron '
                          f'la alcaldía. En el 29N, el PSOE ganó en {_sec(x, "PSOE", "g26")} secciones.'),
    tuit=lambda x: (f'Arrecife, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n\n'
                    'Pero el alcalde es del PP, con Coalición Canaria. El mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------ CASTELLDEFELS
CAS2_WIKI = 'https://es.wikipedia.org/wiki/Castelldefels'
CAS2_23 = 'https://en.wikipedia.org/wiki/Manuel_Reyes'
ciudad_generica(
    '08056', slug='castelldefels-municipales-23m', fecha='2026-12-12', encuestas='castelldefels', lugar='Castelldefels', **CAT,
    alias={'ERC - AM': 'ERC', 'CM': 'JUNTS', 'MOVEM ECP - C': 'ECP', 'MOVEM-ECP-E': 'ECP'},
    nombres={'PSOE': 'PSC', 'SFELS': 'Som Castelldefels', 'ECP': 'Movem en Comú Podem', 'JUNTS': 'Junts', 'PARTICIPA CASTELLDEFELS': 'Participa Castelldefels'},
    cortos={'ECP': 'En Comú', 'SFELS': 'Som'},
    lista_g1='la del PP de Manuel Reyes',
    investidura=(f'Manuel Reyes (PP), alcalde de 2011 a 2015, {lk(CAS2_23, "recuperó la alcaldía en junio de 2023")}: el PP sacó 12 de los 25 concejales, '
                 f'a uno de la mayoría absoluta.'),
    h2_alcaldes='El PSC hasta 2011; desde entonces, una vez sin la lista más votada',
    alcaldes_txt=[
        f'El PSC gobernó Castelldefels de 1979 a 2011: Agustín Marina, de 1979 a 2002, Antonio Padilla y Joan Sau. El PP ganó las municipales de 2011 y desde entonces '
        f'no las ha perdido, pero de 2015 a 2023 gobernaron Candela López (ICV) y Assumpta Miranda (PSC) ({lk(CAS2_WIKI, "Wikipedia, Castelldefels")}).'],
    alcaldes=[('Agustín Marina', 'PSC', 'PSOE', '1979', '2002'), ('Antonio Padilla', 'PSC', 'PSOE', '2002', '2009'), ('Joan Sau', 'PSC', 'PSOE', '2009', '2011'),
              ('Manuel Reyes', 'PP', 'PP', '2011', '2015'), ('Candela López', 'ICV', 'IU', '2015', '2017'), ('Assumpta Miranda', 'PSC', 'PSOE', '2017', '2023'),
              ('Manuel Reyes', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(CAS2_WIKI, 'Wikipedia, Castelldefels'), (CAS2_23, 'Wikipedia, Manuel Reyes')]),
    fuentes=[(CAS2_WIKI, 'Wikipedia, Castelldefels (alcaldes desde 1979)'), (CAS2_23, 'Wikipedia, Manuel Reyes')],
    faq_alcalde='Manuel Reyes (PP), alcalde desde 2023; ya lo fue de 2011 a 2015. En 2023 el PP sacó 12 de los 25 concejales.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Castelldefels; en el 29N, el PSC fue el más votado',
    entradilla=lambda x: (f'El PP de Manuel Reyes sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 12 de 25 concejales; el PSC, 4. En el 29N, el PSC fue '
                          f'el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %, y el PP ganó en {_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Castelldefels, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones.\nCastelldefels, 29N: el PSC es el más votado.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ---------------------------------------------------------------------------------------------- SANLÚCAR DE BARRAMEDA
SAN2_25 = 'https://www.eldebate.com/espana/andalucia/cadiz/20250304/coalicion-gobierno-sanlucar-salta-aires-psoe-deja-iu-minoria-ingobernable_275467.html'
SAN2_WIKI = 'https://es.wikipedia.org/wiki/Sanl%C3%BAcar_de_Barrameda'
ciudad_generica(
    '11032', slug='sanlucar-de-barrameda-municipales-23m', fecha='2026-12-12', encuestas='sanlucar-de-barrameda', lugar='Sanlúcar de Barrameda', corto_nombre='Sanlúcar',
    alias={'PCE': 'IU', 'IU-CA': 'IU', 'IU-LV-CA': 'IU', 'IULV-CA': 'IU', 'IU ANDALUCI': 'IU', 'IU ANDALUCÍA': 'IU', 'ADELANTE ANDALUCÍA': 'ADELANTE'},
    hist_nombres={'IU': 'el PCE e IU'},
    nombres={'IU': 'IU', 'ADELANTE': 'Adelante Andalucía'},
    lista_g1='la del PP',
    investidura=(f'El PP fue el más votado, pero IU y el PSOE, con 7 concejales cada uno, {lk(SAN2_25, "pactaron un gobierno de coalición")} y Carmen Álvarez (IU) '
                 f'es alcaldesa desde 2023. En marzo de 2025 el PSOE rompió el pacto y dejó a IU gobernando en minoría, con 7 de los 25 concejales.'),
    h2_alcaldes='IU en la alcaldía desde 2023',
    alcaldes_txt=[
        f'Carmen Álvarez (IU) es alcaldesa desde 2023 ({lk(SAN2_WIKI, "Wikipedia, Sanlúcar de Barrameda")}); antes gobernaba el PSOE, que ha ganado siete de las doce '
        f'municipales. No hemos encontrado una lista de alcaldes con fuente.'],
    alcaldes=[],
    fuente_alcaldes='',
    fuentes=[(SAN2_WIKI, 'Wikipedia, Sanlúcar de Barrameda'), (SAN2_25, 'El Debate, el PSOE deja el gobierno de Sanlúcar (4-3-2025)')],
    faq_alcalde='Carmen Álvarez (IU), alcaldesa desde 2023. Llegó con un pacto de IU y el PSOE, que el PSOE rompió en marzo de 2025; IU gobierna en minoría.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Sanlúcar, pero la alcaldesa es de IU',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 25 concejales; IU y el PSOE, 7 cada uno, y pactaron la alcaldía. '
                          f'En el 29N, el PP fue también el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Sanlúcar de Barrameda, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones; IU, en {_sec(x, "IU")}.\n\n'
                    'Pero la alcaldesa es de IU. El mapa, sección a sección:'),
)

# --------------------------------------------------------------------------------------------------------- VILADECANS
VLD_WIKI = 'https://es.wikipedia.org/wiki/Viladecans'
VLD_23 = 'https://viladecans.cat/en/node/32461'
VLD_24 = 'https://es.ara.cat/politica/ultimo-historico-psc-nueva-hornada-alcaldes_1_5175481.html'
ciudad_generica(
    '08301', slug='viladecans-municipales-23m', fecha='2026-12-12', encuestas='viladecans', lugar='Viladecans',
    **{**CAT, 'hist_nombres': {'PSOE': 'el PSC', 'ICV': 'el PSUC'}},
    alias={'PSUC': 'ICV', 'IPC': 'ICV', 'IC': 'ICV', 'IC-EV': 'ICV', 'IC-V-EPM': 'ICV', 'ICV-EPM': 'ICV', 'ICV-EUIA-EP': 'ICV', 'ICV-EUIA-E': 'ICV', 'ICV-EUiA-E': 'ICV',
           'ERC - AM': 'ERC', 'ERC / AM': 'ERC', 'CM': 'JUNTS', 'JxV-JUNTS': 'JUNTS', 'VECP-C': 'ECP', 'VEC-ECG': 'ECP'},
    nombres={'PSOE': 'PSC', 'ICV': 'PSUC e Iniciativa', 'ECP': 'Viladecans en Comú Podem', 'JUNTS': 'Junts', 'A TU LADO VECINOS MUNICIPALISTAS': 'A Tu Lado', 'ARA PL': 'Ara Viladecans'},
    cortos={'ECP': 'En Comú'},
    lista_g1='la del PSC de Carles Ruiz',
    investidura=(f'Carles Ruiz (PSC), alcalde desde 2007, {lk(VLD_23, "fue reelegido en 2023 con 14 votos")}: los 12 del PSC y los 2 de En Comú Podem, con el que gobierna. '
                 f'En octubre de 2024 {lk(VLD_24, "dejó la alcaldía para presidir Ferrocarrils de la Generalitat")} y lo relevó Olga Morales (PSC).'),
    h2_alcaldes='Cinco alcaldes, cuatro del PSC',
    alcaldes_txt=[
        f'Joan Masgrau (PSUC) fue el primer alcalde, de 1979 a 1983. Desde 1983 gobierna el PSC: Miguel García Fenosa, unos meses; Jaume Montfort, de 1983 a 2007; '
        f'Carles Ruiz, de 2007 a 2024, y Olga Morales, la primera alcaldesa ({lk(VLD_WIKI, "Wikipedia, Viladecans")}).'],
    alcaldes=[('Joan Masgrau', 'PSUC', 'IU', '1979', '1983'), ('Miguel García Fenosa', 'PSC', 'PSOE', '1983', '1983'), ('Jaume Montfort', 'PSC', 'PSOE', '1983', '2007'),
              ('Carles Ruiz', 'PSC', 'PSOE', '2007', '2024'), ('Olga Morales', 'PSC', 'PSOE', '2024', 'en el cargo')],
    fuente_alcaldes=_fa([(VLD_WIKI, 'Wikipedia, Viladecans'), (VLD_24, 'Ara (19-10-2024)')]),
    fuentes=[(VLD_WIKI, 'Wikipedia, Viladecans (alcaldes desde 1979)'), (VLD_23, 'Ayuntamiento de Viladecans, Carles Ruiz, reelegido alcalde (2023)'),
             (VLD_24, 'Ara, Olga Morales releva a Carles Ruiz (19-10-2024)')],
    faq_alcalde='Olga Morales (PSC), alcaldesa desde octubre de 2024. Relevó a Carles Ruiz, alcalde desde 2007, cuando él pasó a presidir Ferrocarrils de la Generalitat.',
    titulo=lambda x: f'El PSC ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Viladecans, que gobierna desde 1983',
    entradilla=lambda x: (f'El PSC sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 12 de 25 concejales; ERC, 5. En el 29N, el PSC fue también el más votado, '
                          f'con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Viladecans, mayo de 2023: el PSC gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n\n'
                    'Gobierna desde 1983. El mapa, sección a sección:'),
)

# --------------------------------------------------------------------------------------------------- COLLADO VILLALBA
CVI_WIKI = 'https://es.wikipedia.org/wiki/Collado_Villalba'
CVI_25 = 'https://boe.es/boe/dias/2026/01/05/pdfs/BOE-A-2026-279.pdf'
ciudad_generica(
    '28047', slug='collado-villalba-municipales-23m', fecha='2026-12-12', encuestas='collado-villalba', lugar='Collado Villalba',
    alias={'MM-VQ COLLADO VILLALBA': 'MM', 'IZQUIERDA UNIDA - CAMBIEMOS VILLALBA': 'IU', 'PODEMOS-IU-EQUO-CAMBIEMOS VILLALBA': 'IU', 'PODEMOS-AV': 'PODEMOS'},
    nombres={'MCV': 'MCV Corazón Villalbino', 'MM': 'Más Madrid', 'IU': 'IU-Cambiemos Villalba', 'PODEMOS': 'Podemos', 'VCV': 'Vecinos por Collado Villalba'},
    cortos={'MCV': 'MCV'},
    lista_g1='la del PP de Mariola Vargas',
    investidura=(f'Mariola Vargas (PP), alcaldesa desde 2014, siguió en el cargo tras las municipales de 2023, en las que el PP sacó 10 de los 25 concejales, a tres '
                 f'de la mayoría absoluta. A finales de 2025 {lk(CVI_25, "seguía firmando como alcaldesa")}.'),
    h2_alcaldes='Del PSOE al PP, con un paréntesis en 1995',
    alcaldes_txt=[
        f'Carlos Julio López (PSOE) fue alcalde de 1979 a 1995. José Luis Peñalvo (PP) gobernó de 1995 a 1999 y José Pablo González (PSOE), de 1999 a 2011. '
        f'Desde 2011 gobierna el PP: Agustín Juárez y, desde 2014, Mariola Vargas ({lk(CVI_WIKI, "Wikipedia, Collado Villalba")}).'],
    alcaldes=[('Carlos Julio López', 'PSOE', 'PSOE', '1979', '1995'), ('José Luis Peñalvo', 'PP', 'PP', '1995', '1999'), ('José Pablo González', 'PSOE', 'PSOE', '1999', '2011'),
              ('Agustín Juárez', 'PP', 'PP', '2011', '2014'), ('Mariola Vargas', 'PP', 'PP', '2014', 'en el cargo')],
    fuente_alcaldes=_fa([(CVI_WIKI, 'Wikipedia, Collado Villalba'), (CVI_25, 'BOE (5-1-2026)')]),
    fuentes=[(CVI_WIKI, 'Wikipedia, Collado Villalba (alcaldes desde 1979)'), (CVI_25, 'BOE, anuncio del Ayuntamiento de Collado Villalba firmado por la alcaldesa (5-1-2026)')],
    faq_alcalde='Mariola Vargas (PP), alcaldesa desde 2014. En las municipales de 2023 el PP sacó 10 de los 25 concejales.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Collado Villalba y el PSOE, en {_sec(x, "PSOE")}',
    entradilla=lambda x: (f'El PP de Mariola Vargas sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 10 de 25 concejales; el PSOE, 7, y Vox, 4. En el 29N, '
                          f'el PP subió al {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Collado Villalba, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones; el PSOE, en {_sec(x, "PSOE")}.\n\n'
                    'El mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------- BOADILLA DEL MONTE
BOA_WIKI = 'https://es.wikipedia.org/wiki/Boadilla_del_Monte'
ciudad_generica(
    '28022', slug='boadilla-del-monte-municipales-23m', fecha='2026-12-12', encuestas='boadilla-del-monte', lugar='Boadilla del Monte', corto_nombre='Boadilla',
    alias={'MM-VQ BOADILLA DEL MONTE': 'MM', 'MMB': 'MM', 'IU - PODEMOS - AV': 'IU', 'A.P.B.': 'APB'},
    nombres={'MM': 'Más Madrid', 'IU': 'IU-Podemos', 'APB': 'APB'},
    lista_g1='la del PP de Javier Úbeda',
    investidura=(f'Javier Úbeda (PP), alcalde desde 2019, {lk(TO_MAD23, "siguió en el cargo en 2023")} con la mayoría absoluta de su partido: 18 de los 25 concejales.'),
    h2_alcaldes='El PP gobierna desde 1983',
    alcaldes_txt=[
        f'Rafael Ochoa (UCD) fue alcalde de 1979 a 1983. Desde entonces gobierna AP y después el PP, con ocho alcaldes: los mandatos más largos fueron los de Arturo '
        f'González Panero, de 1999 a 2009, y Antonio González Terol, de 2011 a 2019 ({lk(BOA_WIKI, "Wikipedia, Boadilla del Monte")}).'],
    alcaldes=[('Rafael Ochoa', 'UCD', 'UCD', '1979', '1983'), ('Matilde Múgica', 'AP y PP', 'PP', '1983', '1991'), ('Nieves Fernández Crespo', 'PP', 'PP', '1991', '1999'),
              ('Juan Enrique Roda', 'PP', 'PP', '1999', '1999'), ('Arturo González Panero', 'PP', 'PP', '1999', '2009'), ('Juan Siguero', 'PP', 'PP', '2009', '2011'),
              ('Mercedes Nofuentes', 'PP', 'PP', '2011', '2011'), ('Antonio González Terol', 'PP', 'PP', '2011', '2019'), ('Javier Úbeda', 'PP', 'PP', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(BOA_WIKI, 'Wikipedia, Boadilla del Monte'), (TO_MAD23, 'The Objective (19-6-2023)')]),
    fuentes=[(BOA_WIKI, 'Wikipedia, Boadilla del Monte (alcaldes desde 1979)'), (TO_MAD23, 'The Objective, los alcaldes de la Comunidad de Madrid (19-6-2023)')],
    faq_alcalde='Javier Úbeda (PP), alcalde desde 2019. En las municipales de 2023 el PP sacó 18 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Boadilla del Monte, con el {x["p1"](x["C"]["m23_g1_pct"])} %',
    entradilla=lambda x: (f'El PP de Javier Úbeda sacó en mayo de 2023 18 de 25 concejales; Vox y el PSOE, 3 cada uno. En el 29N, el PP fue también el más votado, '
                          f'con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Boadilla del Monte, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones, con el {x["p1"](x["C"]["m23_g1_pct"])} %.\n\n'
                    'Gobierna desde 1983. El mapa, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------- EL PRAT DE LLOBREGAT
PRA_WIKI = 'https://es.wikipedia.org/wiki/El_Prat_de_Llobregat'
PRA_23 = 'https://elprat.cat/node/488954'
PRA_23B = 'https://www.elprat.cat/actualitat/noticies/lluis-mijoler-i-juan-pedro-perez-signen-lacord-de-govern-del-prat-en-comu-podem'
PRA_25 = 'https://elprat.cat/sites/default/files/ndp_ple_municipal_gener.pdf'
ciudad_generica(
    '08169', slug='el-prat-municipales-23m', fecha='2026-12-12', encuestas='el-prat-de-llobregat', lugar='El Prat de Llobregat', corto_nombre='El Prat',
    **{**CAT, 'hist_nombres': {'PSOE': 'el PSC', 'ICV': 'el PSUC e Iniciativa', 'EPC': 'El Prat en Comú'}},
    alias={'PSUC': 'ICV', 'IPC': 'ICV', 'IC': 'ICV', 'IC-EV': 'ICV', 'IC-V-EPM': 'ICV', 'ICV-EPM': 'ICV', 'ICV-EUIA-EP': 'ICV', 'ICV-EUIA-E': 'ICV', 'ICV-EUiA-E': 'ICV',
           'EPC-ECG': 'EPC', 'EPCP-C': 'EPC', 'ERC - AM': 'ERC', 'ERC-AM': 'ERC', 'CM': 'JUNTS'},
    nombres={'PSOE': 'PSC', 'ICV': 'PSUC e Iniciativa', 'EPC': 'El Prat en Comú Podem', 'JPD': 'Jóvenes y Pensionistas Decidimos', 'JUNTS': 'Junts'},
    cortos={'EPC': 'En Comú', 'JPD': 'JPD'},
    record_nombre='la Iniciativa de Lluís Tejedor',
    lista_g1='la de El Prat en Comú Podem de Lluís Mijoler',
    investidura=(f'Lluís Mijoler (El Prat en Comú), alcalde desde 2019, {lk(PRA_23, "fue reelegido en junio de 2023 con 15 votos")} y '
                 f'{lk(PRA_23B, "firmó un acuerdo de gobierno con el PSC")}: 9 y 6 concejales. En enero de 2025 Mijoler renunció y Alba Bou (El Prat en Comú) '
                 f'{lk(PRA_25, "es la nueva alcaldesa")}.'),
    h2_alcaldes='Tejedor, 37 años de alcalde',
    alcaldes_txt=[
        f'Antonio Martín (PSUC) fue alcalde de 1979 a 1982. Lo relevó Lluís Tejedor, del PSUC y después de Iniciativa, que lo fue hasta 2019. Le siguieron Lluís '
        f'Mijoler, hasta 2025, y Alba Bou, la primera alcaldesa ({lk(PRA_WIKI, "Wikipedia, El Prat de Llobregat")}).'],
    alcaldes=[('Antonio Martín', 'PSUC', 'IU', '1979', '1982'), ('Lluís Tejedor', 'PSUC e ICV', 'IU', '1982', '2019'), ('Lluís Mijoler', 'El Prat en Comú', 'IZQ', '2019', '2025'),
              ('Alba Bou', 'El Prat en Comú', 'IZQ', '2025', 'en el cargo')],
    fuente_alcaldes=_fa([(PRA_WIKI, 'Wikipedia, El Prat de Llobregat'), (PRA_25, 'Ayuntamiento de El Prat (2025)')]),
    fuentes=[(PRA_WIKI, 'Wikipedia, El Prat de Llobregat (alcaldes desde 1979)'), (PRA_23, 'Ayuntamiento de El Prat, Mijoler, reelegido alcalde (17-6-2023)'),
             (PRA_23B, 'Ayuntamiento de El Prat, acuerdo de gobierno con el PSC (29-6-2023)'), (PRA_25, 'Ayuntamiento de El Prat, primer pleno de Alba Bou (2025)')],
    faq_alcalde='Alba Bou (El Prat en Comú), alcaldesa desde enero de 2025. Relevó a Lluís Mijoler y gobierna con el PSC.',
    titulo=lambda x: f'El Prat en Comú ganó en {_sec(x, "EPC")} de las {x["C"]["secciones"]} secciones de El Prat; en el 29N, el PSC ganó en {_sec(x, "PSOE", "g26")}',
    entradilla=lambda x: (f'El Prat en Comú Podem sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 25 concejales; el PSC, 6. En el 29N, el PSC fue '
                          f'el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'El Prat de Llobregat, mayo de 2023: El Prat en Comú gana en {_sec(x, "EPC")} de las {x["C"]["secciones"]} secciones.\n'
                    f'El Prat, 29N: el PSC gana en {_sec(x, "PSOE", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# --------------------------------------------------------------------------------------------------------- GRANOLLERS
GRA_WIKI = 'https://es.wikipedia.org/wiki/Granollers'
GRA_23 = 'https://naciodigital.cat/granollers/politica/alba-barnusell-mante-la-majoria-absoluta-del-psc-a-granollers-pero-perd-un-regidor.html'
ciudad_generica(
    '08096', slug='granollers-municipales-23m', fecha='2026-12-12', encuestas='granollers', lugar='Granollers',
    **{**CAT, 'hist_nombres': {'PSOE': 'el PSC', 'JUNTS': 'CiU'}},
    alias={'ERC - AM': 'ERC', 'ERC-AM': 'ERC', 'CM': 'JUNTS', 'PRIMÀRIES': 'PRIG', 'CUP- AMUNT': 'CUP', 'CG-CUP-AMUNT': 'CUP', 'GECP - C': 'ECP', 'PP - PARTIT POPULAR': 'PP'},
    nombres={'PSOE': 'PSC', 'PRIG': 'Primàries Granollers', 'JUNTS': 'Junts', 'ECP': 'Granollers en Comú Podem', 'TRIA GRANOLLERS - ARA PL': 'Tria Granollers',
             'PAIS CON GESTORES': 'País con Gestores', 'VALENTS': 'Valents'},
    cortos={'PRIG': 'Primàries', 'ECP': 'En Comú'},
    lista_g1='la del PSC de Alba Barnusell',
    investidura=(f'Alba Barnusell (PSC), alcaldesa desde 2022, {lk(GRA_23, "mantuvo la mayoría absoluta")} en 2023: 13 de los 25 concejales, uno menos que en 2019.'),
    h2_alcaldes='El PSC, con dos paréntesis de CiU',
    alcaldes_txt=[
        f'El PSC ha gobernado Granollers casi siempre desde 1979: Rafael Ballús, Josep Pujadas, Josep Mayoral, de 2004 a 2022, y Alba Barnusell. CiU tuvo la alcaldía '
        f'de 1992 a 1996, con Josep Serratusell, y de 1998 a 1999, con Carme Esplugas ({lk(GRA_WIKI, "Wikipedia, Granollers")}).'],
    alcaldes=[('Rafael Ballús', 'PSC', 'PSOE', '1979', '1986'), ('Josep Pujadas', 'PSC', 'PSOE', '1986', '1992'), ('Josep Serratusell', 'CiU', 'JUNTS', '1992', '1996'),
              ('Josep Pujadas', 'PSC', 'PSOE', '1996', '1998'), ('Carme Esplugas', 'CiU', 'JUNTS', '1998', '1999'), ('Josep Pujadas', 'PSC', 'PSOE', '1999', '2004'),
              ('Josep Mayoral', 'PSC', 'PSOE', '2004', '2022'), ('Alba Barnusell', 'PSC', 'PSOE', '2022', 'en el cargo')],
    fuente_alcaldes=_fa([(GRA_WIKI, 'Wikipedia, Granollers'), (GRA_23, 'NacióDigital (2023)')]),
    fuentes=[(GRA_WIKI, 'Wikipedia, Granollers (alcaldes desde 1979)'), (GRA_23, 'NacióDigital, Barnusell mantiene la mayoría absoluta del PSC (2023)')],
    faq_alcalde='Alba Barnusell (PSC), alcaldesa desde 2022. En 2023 el PSC sacó 13 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PSC ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Granollers y mantuvo la mayoría absoluta',
    entradilla=lambda x: (f'El PSC de Alba Barnusell sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 13 de 25 concejales; ERC, 4, y Junts, 3. En el 29N, '
                          f'el PSC fue también el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Granollers, mayo de 2023: el PSC gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n\n'
                    'Mayoría absoluta. El mapa, sección a sección:'),
)

# ===== TANDA 13 (de la 121 a la 130; Nacho, 12-12-2026: «Haz 500»)
# ------------------------------------------------------------------------------------------------------------- FERROL
FER_WIKI = 'https://es.wikipedia.org/wiki/Ferrol'
ciudad_generica(
    '15036', slug='ferrol-municipales-23m', fecha='2026-12-12', encuestas='ferrol', lugar='Ferrol',
    alias={'B.N.G.': 'BNG', 'BNPG': 'BNG', 'FERROL EN C': 'FEC', 'FeC': 'FEC'},
    nombres={'PSOE': 'PSdeG-PSOE', 'FEC': 'Ferrol en Común', 'IF': 'Independientes de Ferrol'},
    gen_nombres={'PSOE': 'el PSdeG-PSOE'}, nom26={'PSOE': 'el PSdeG-PSOE'}, hist_nombres={'PSOE': 'el PSdeG-PSOE'},
    lista_g1='la del PP de José Manuel Rey Varela',
    investidura=(f'José Manuel Rey Varela (PP), alcalde de 2011 a 2015, volvió a la alcaldía en 2023 con la mayoría absoluta de su partido: 13 de los 25 concejales '
                 f'({lk(FER_WIKI, "Wikipedia")}).'),
    h2_alcaldes='Del PSdeG-PSOE al BNG, Ferrol en Común y el PP',
    alcaldes_txt=[
        f'Ferrol ha tenido alcaldes del PSdeG-PSOE, AP, el PP, el BNG y Ferrol en Común. Jaime Quintanilla (PSdeG-PSOE) fue el primero, de 1979 a 1987; Xaime Bello (BNG) '
        f'gobernó de 1999 a 2003, Jorge Suárez (Ferrol en Común) de 2015 a 2019 y Ángel Mato (PSdeG-PSOE) de 2019 a 2023 ({lk(FER_WIKI, "Wikipedia, Ferrol")}).'],
    alcaldes=[('Jaime Quintanilla', 'PSdeG-PSOE', 'PSOE', '1979', '1987'), ('Alfonso Couce Doce', 'AP', 'PP', '1987', '1989'), ('Manuel Couce Pereiro', 'PSdeG-PSOE', 'PSOE', '1989', '1991'),
              ('Mario Villaamil', 'PP', 'PP', '1991', '1991'), ('Manuel Couce Pereiro', 'PSdeG-PSOE', 'PSOE', '1991', '1995'), ('Juan Blanco Rouco', 'PP', 'PP', '1995', '1999'),
              ('Xaime Bello', 'BNG', 'BNG', '1999', '2003'), ('Juan Juncal', 'PP', 'PP', '2003', '2007'), ('Vicente Irisarri', 'PSdeG-PSOE', 'PSOE', '2007', '2011'),
              ('José Manuel Rey Varela', 'PP', 'PP', '2011', '2015'), ('Jorge Suárez', 'Ferrol en Común', 'IZQ', '2015', '2019'), ('Ángel Mato', 'PSdeG-PSOE', 'PSOE', '2019', '2023'),
              ('José Manuel Rey Varela', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(FER_WIKI, 'Wikipedia, Ferrol')]),
    fuentes=[(FER_WIKI, 'Wikipedia, Ferrol (alcaldes desde 1979 y municipales de 2023)')],
    faq_alcalde='José Manuel Rey Varela (PP), alcalde desde 2023; ya lo fue de 2011 a 2015. En 2023 el PP sacó 13 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Ferrol y recuperó la alcaldía',
    entradilla=lambda x: (f'El PP de José Manuel Rey Varela sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 13 de 25 concejales; el PSdeG-PSOE, 7. '
                          f'En el 29N, el PP fue también el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %, y ganó en {_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Ferrol, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\nFerrol, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------ LA LÍNEA DE LA CONCEPCIÓN
LIN_WIKI = 'https://es.wikipedia.org/wiki/La_L%C3%ADnea_de_la_Concepci%C3%B3n'
ciudad_generica(
    '11022', slug='la-linea-municipales-23m', fecha='2026-12-12', encuestas='la-linea-de-la-concepcion', lugar='La Línea de la Concepción', corto_nombre='La Línea',
    alias={'IU ANDALUCÍA': 'IU', 'IU-CA': 'IU', 'IU-LV-CA': 'IU', 'IULV-CA': 'IU', 'PCE': 'IU'},
    hist_nombres={'LL100X100': 'La Línea 100x100', 'GIL': 'el GIL'},
    nombres={'LL100X100': 'La Línea 100x100', 'OLEP': 'Otra Línea Es Posible', 'IU': 'IU', 'GIL': 'GIL'},
    cortos={'LL100X100': 'La Línea 100x100'},
    lista_g1='la de La Línea 100x100 de Juan Franco',
    investidura=(f'Juan Franco (La Línea 100x100), alcalde desde 2015, siguió en el cargo con 22 de los 25 concejales, una más que en 2019 '
                 f'({lk(LIN_WIKI, "Wikipedia")}).'),
    h2_alcaldes='Del PSOE al GIL, el PP y La Línea 100x100',
    alcaldes_txt=[
        f'El PSOE gobernó La Línea de 1979 a 1995, con cuatro alcaldes. Juan Carlos Juárez fue alcalde de 1999 a 2009, primero con el GIL y después con el PP; '
        f'Gemma Araujo (PSOE), de 2011 a 2015, y desde 2015 lo es Juan Franco ({lk(LIN_WIKI, "Wikipedia, La Línea de la Concepción")}).'],
    alcaldes=[('Francisco Niebla', 'PSOE', 'PSOE', '1979', '1980'), ('Juan Carmona', 'PSOE', 'PSOE', '1980', '1983'), ('Antonio Díaz Lara', 'PSOE', 'PSOE', '1983', '1986'),
              ('Salvador Pagán', 'PSOE', 'PSOE', '1986', '1995'), ('José Antonio Fernández Pons', 'PP', 'PP', '1995', '1999'), ('Juan Carlos Juárez', 'GIL', 'LOCAL', '1999', '2003'),
              ('Juan Carlos Juárez', 'PP', 'PP', '2003', '2009'), ('Gabriel Gonzálvez', 'PP', 'PP', '2009', '2009'), ('Alejandro Sánchez', 'PP', 'PP', '2009', '2011'),
              ('Gemma Araujo', 'PSOE', 'PSOE', '2011', '2015'), ('Juan Franco', 'La Línea 100x100', 'LOCAL', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(LIN_WIKI, 'Wikipedia, La Línea de la Concepción')]),
    fuentes=[(LIN_WIKI, 'Wikipedia, La Línea de la Concepción (alcaldes desde 1979 y municipales de 2023)')],
    faq_alcalde='Juan Franco (La Línea 100x100), alcalde desde 2015. En 2023 su partido sacó 22 de los 25 concejales.',
    titulo=lambda x: f'La Línea 100x100 ganó en las {x["C"]["secciones"]} secciones de La Línea, con el {x["p1"](x["C"]["m23_g1_pct"])} %',
    entradilla=lambda x: (f'El partido de Juan Franco sacó en mayo de 2023 22 de los 25 concejales; el PSOE, 2, y el PP, 1. En el 29N, sin La Línea 100x100 en las '
                          f'papeletas, el PP fue el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'La Línea de la Concepción, mayo de 2023: La Línea 100x100 gana en las {x["C"]["secciones"]} secciones, con el {x["p1"](x["C"]["m23_g1_pct"])} %.\n\n'
                    '22 de 25 concejales. El mapa, sección a sección:'),
)

# --------------------------------------------------------------------------------------------------------------- IRUN
IRU_WIKI = 'https://es.wikipedia.org/wiki/Ir%C3%BAn'
IRU_23 = 'https://www.eldiario.es/euskadi/socialista-cristina-laborda-sera-nueva-alcaldesa-irun-sustitucion-jose-antonio-santano_1_10720274.html'
ciudad_generica(
    '20045', slug='irun-municipales-23m', fecha='2026-12-12', encuestas='irun', lugar='Irun',
    alias={'ELKARREKIN PODEMOS-EZKER ANITZA/IU-ALIANZA VERDE': 'PODEMOS', 'Podemos,Ezker Anitza-IU': 'PODEMOS'},
    nombres={'PSOE': 'PSE-EE', 'PODEMOS': 'Elkarrekin Podemos', 'IZAIA': 'Izaia'},
    gen_nombres={'PSOE': 'el PSE-EE'}, nom26={'PSOE': 'el PSE-EE'}, hist_nombres={'PSOE': 'el PSE-EE'},
    lista_g1='la del PSE-EE de José Antonio Santano',
    investidura=(f'José Antonio Santano (PSE-EE), alcalde desde 2002, ganó en 2023 sus sextas municipales. En noviembre de 2023 {lk(IRU_23, "dejó la alcaldía")} para '
                 f'incorporarse al Ministerio de Transportes y lo relevó Cristina Laborda (PSE-EE), la primera alcaldesa de Irun.'),
    h2_alcaldes='El PSE-EE gobierna desde 1983',
    alcaldes_txt=[
        f'El PNV tuvo la alcaldía de 1979 a 1983. Desde 1983 la tiene el PSE-EE: Alberto Buen, de 1983 a 2002; José Antonio Santano, de 2002 a 2023, y Cristina Laborda '
        f'({lk(IRU_WIKI, "Wikipedia, Irun")}).'],
    alcaldes=[('Xabier Txapartegi', 'PNV', 'PNV', '1979', '1983'), ('Ricardo Etxepare', 'PNV', 'PNV', '1983', '1983'), ('Alberto Buen', 'PSE-EE', 'PSOE', '1983', '2002'),
              ('José Antonio Santano', 'PSE-EE', 'PSOE', '2002', '2023'), ('Cristina Laborda', 'PSE-EE', 'PSOE', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(IRU_WIKI, 'Wikipedia, Irun'), (IRU_23, 'elDiario.es (27-11-2023)')]),
    fuentes=[(IRU_WIKI, 'Wikipedia, Irun (alcaldes desde 1979)'), (IRU_23, 'elDiario.es, Cristina Laborda releva a Santano (27-11-2023)')],
    faq_alcalde='Cristina Laborda (PSE-EE), alcaldesa desde noviembre de 2023. Relevó a José Antonio Santano, alcalde desde 2002.',
    titulo=lambda x: f'El PSE-EE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Irun, que ha ganado las doce municipales',
    entradilla=lambda x: (f'El PSE-EE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 10 de 25 concejales; el PNV, 7, y EH Bildu, 4. En el 29N fue '
                          f'también el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Irun, mayo de 2023: el PSE-EE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n\n'
                    'Ha ganado las doce municipales desde 1979. El mapa, sección a sección:'),
)

# --------------------------------------------------------------------------------------------------------- PONFERRADA
PON_WIKI = 'https://es.wikipedia.org/wiki/Ponferrada'
PON_23 = 'https://www.diariodeleon.es/leon/230617/2952/marco-morala-baston-mando-viva-ponferrada-viva-bierzo.html'
PON_26 = 'https://www.diariodeleon.es/bierzo/260716/2091406/marco-morala-sera-candidato-popular-elecciones-municipales-ponferrada-2027.html'
ciudad_generica(
    '24115', slug='ponferrada-municipales-23m', fecha='2026-12-12', encuestas='ponferrada', lugar='Ponferrada',
    alias={'C. Bierzo': 'CB', 'C. BIERZO': 'CB', 'P.R.B.': 'PRB', 'PODEMOS-AV': 'PODEMOS'},
    hist_nombres={},
    nombres={'CB': 'Coalición por el Bierzo', 'PRB': 'Partido Regionalista del Bierzo', 'PODEMOS': 'Podemos', 'USE BIERZO': 'USE Bierzo', 'IAP': 'IAP'},
    cortos={'CB': 'CB', 'PRB': 'PRB'},
    lista_g1='la del PSOE de Olegario Ramón',
    investidura=(f'El PSOE fue el más votado, pero Marco Morala (PP) {lk(PON_23, "fue elegido alcalde con 14 votos")}: los 10 del PP, los 2 de Coalición por el Bierzo '
                 f'y los 2 de Vox. Olegario Ramón (PSOE), alcalde desde 2019, sumó los 11 de su grupo. En julio de 2026 el PP '
                 f'{lk(PON_26, "eligió a Morala como candidato para 2027")}.'),
    h2_alcaldes='Dos veces sin la lista más votada en la alcaldía',
    alcaldes_txt=[
        f'Celso López Gavela (PSOE) fue alcalde de 1979 a 1995. El PP gobernó de 1995 a 2013, con Ismael Álvarez y Carlos López Riesco. Samuel Folgueral, que había '
        f'dejado el PSOE, fue alcalde de 2013 a 2015; Gloria Fernández Merayo (PP), de 2015 a 2019, y Olegario Ramón (PSOE), de 2019 a 2023 '
        f'({lk(PON_WIKI, "Wikipedia, Ponferrada")}).'],
    alcaldes=[('Celso López Gavela', 'PSOE', 'PSOE', '1979', '1995'), ('Ismael Álvarez', 'PP', 'PP', '1995', '2002'), ('Carlos López Riesco', 'PP', 'PP', '2002', '2013'),
              ('Samuel Folgueral', 'No adscrito e IAP', 'LOCAL', '2013', '2015'), ('Gloria Fernández Merayo', 'PP', 'PP', '2015', '2019'),
              ('Olegario Ramón', 'PSOE', 'PSOE', '2019', '2023'), ('Marco Morala', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(PON_WIKI, 'Wikipedia, Ponferrada'), (PON_23, 'Diario de León (17-6-2023)')]),
    fuentes=[(PON_WIKI, 'Wikipedia, Ponferrada (alcaldes desde 1979)'), (PON_23, 'Diario de León, Marco Morala, alcalde con los votos de CB y Vox (17-6-2023)'),
             (PON_26, 'Diario de León, Morala, candidato del PP en 2027 (16-7-2026)')],
    faq_alcalde='Marco Morala (PP), alcalde desde 2023. Fue elegido con los votos del PP, Coalición por el Bierzo y Vox, aunque el PSOE fue el más votado.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Ponferrada, pero gobierna el PP',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales; el PP, 10. El PP llegó a la alcaldía con '
                          f'Coalición por el Bierzo y Vox. En el 29N, el PSOE ganó en {_sec(x, "PSOE", "g26")} secciones.'),
    tuit=lambda x: (f'Ponferrada, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones; el PP, en {_sec(x, "PP")}.\n\n'
                    'Pero el alcalde es del PP. El mapa, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------------- ARANJUEZ
ARA_WIKI = 'https://es.wikipedia.org/wiki/Aranjuez'
ARA_24 = 'https://www.bocm.es/boletin/CM_Orden_BOCM/2024/07/10/BOCM-20240710-62.PDF'
ciudad_generica(
    '28013', slug='aranjuez-municipales-23m', fecha='2026-12-12', encuestas='aranjuez', lugar='Aranjuez',
    alias={'IN-PAR-IU-PODEMOS-AV': 'INPAR', 'In-Par': 'INPAR', 'Acipa': 'ACIPA', 'MM-VQ ARANJUEZ': 'MM'},
    nombres={'INPAR': 'In-Par-IU-Podemos', 'ACIPA': 'ACIPA', 'MM': 'Más Madrid', 'ARAH': 'Aranjuez Ahora'},
    cortos={'INPAR': 'In-Par'},
    lista_g1='la del PP de María José Martínez de la Fuente',
    investidura=(f'María José Martínez de la Fuente (PP), alcaldesa desde 2019, siguió en el cargo en 2023 con el apoyo de Vox ({lk(ARA_WIKI, "Wikipedia")}): '
                 f'suman 13 de los 25 concejales. Dimitió en junio de 2024 y el 21 de junio {lk(ARA_24, "fue elegido alcalde")} Miguel Gómez Herrero (PP).'),
    h2_alcaldes='Del PSOE al PP, con alternancia',
    alcaldes_txt=[
        f'Eduardo García fue alcalde de 1979 a 1995, primero con la ORT y después con el PSOE. Desde 1995 se han alternado el PP (José María Cepeda y María José '
        f'Martínez de la Fuente) y el PSOE (Jesús Dionisio y Cristina Moreno) ({lk(ARA_WIKI, "Wikipedia, Aranjuez")}).'],
    alcaldes=[('Eduardo García', 'ORT y PSOE', 'PSOE', '1979', '1995'), ('José María Cepeda', 'PP', 'PP', '1995', '2003'), ('Jesús Dionisio', 'PSOE', 'PSOE', '2003', '2011'),
              ('María José Martínez de la Fuente', 'PP', 'PP', '2011', '2015'), ('Cristina Moreno', 'PSOE', 'PSOE', '2015', '2019'),
              ('María José Martínez de la Fuente', 'PP', 'PP', '2019', '2024'), ('Miguel Gómez Herrero', 'PP', 'PP', '2024', 'en el cargo')],
    fuente_alcaldes=_fa([(ARA_WIKI, 'Wikipedia, Aranjuez'), (ARA_24, 'BOCM (10-7-2024)')]),
    fuentes=[(ARA_WIKI, 'Wikipedia, Aranjuez (alcaldes desde 1979)'), (ARA_24, 'BOCM, nombramiento de Miguel Gómez Herrero como alcalde (10-7-2024)')],
    faq_alcalde='Miguel Gómez Herrero (PP), alcalde desde junio de 2024. Relevó a María José Martínez de la Fuente, que gobernaba con el apoyo de Vox.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Aranjuez y el PSOE, en {_sec(x, "PSOE")}',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 25 concejales; el PSOE, 7, y Vox, 4. En el 29N, el PP subió al '
                          f'{x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Aranjuez, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones; el PSOE, en {_sec(x, "PSOE")}.\n\n'
                    'El mapa, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------------- ALCOY
ALC2_WIKI = 'https://es.wikipedia.org/wiki/Alcoy'
ciudad_generica(
    '03009', slug='alcoy-municipales-23m', fecha='2026-12-12', encuestas='alcoy', lugar='Alcoy',
    alias={'ACORD PER GUANYAR': 'COMP', 'COMPROMIS M': 'COMP', 'COMPROMÍS': 'COMP', 'EUPV: ENDAVANT': 'GUANYAR', 'GA-EUPV:SE': 'GUANYAR', 'GA:AC': 'GUANYAR'},
    nombres={'COMP': 'Compromís', 'GUANYAR': 'Guanyar Alcoi', 'PODEM': 'Podem'},
    lista_g1='la del PSOE de Toni Francés',
    investidura=(f'PSOE y PP quedaron a 67 votos. Toni Francés (PSOE), alcalde desde 2011, siguió en el cargo y gobierna con Compromís ({lk(ALC2_WIKI, "Wikipedia")}): '
                 f'suman 12 de los 25 concejales.'),
    h2_alcaldes='Cuatro alcaldes desde 1979',
    alcaldes_txt=[
        f'José Sanus (PSOE) fue alcalde de 1979 a 2000. El PP gobernó de 2000 a 2011, con Miguel Peralta y Jorge Sedano, y desde 2011 es alcalde Toni Francés (PSOE) '
        f'({lk(ALC2_WIKI, "Wikipedia, Alcoy")}).'],
    alcaldes=[('José Sanus', 'PSOE', 'PSOE', '1979', '2000'), ('Miguel Peralta', 'PP', 'PP', '2000', '2003'), ('Jorge Sedano', 'PP', 'PP', '2003', '2011'),
              ('Toni Francés', 'PSOE', 'PSOE', '2011', 'en el cargo')],
    fuente_alcaldes=_fa([(ALC2_WIKI, 'Wikipedia, Alcoy')]),
    fuentes=[(ALC2_WIKI, 'Wikipedia, Alcoy (alcaldes desde 1979 y gobierno de 2023)')],
    faq_alcalde='Toni Francés (PSOE), alcalde desde 2011. Desde 2023 gobierna con Compromís.',
    titulo=lambda x: f'El PSOE ganó Alcoy por {x["n"](x["C"]["m23_dif_votos"])} votos y en {_sec(x, "PSOE")} de sus {x["C"]["secciones"]} secciones',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 25 concejales; el PP, 8. Toni Francés gobierna con Compromís. '
                          f'En el 29N, el PSOE fue también el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Alcoy, mayo de 2023: el PSOE gana por {x["n"](x["C"]["m23_dif_votos"])} votos y en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n\n'
                    'El mapa, sección a sección:'),
)

# ---------------------------------------------------------------------------------------------------- ARGANDA DEL REY
ARG_WIKI = 'https://es.wikipedia.org/wiki/Arganda_del_Rey'
ciudad_generica(
    '28014', slug='arganda-del-rey-municipales-23m', fecha='2026-12-12', encuestas='arganda-del-rey', lugar='Arganda del Rey', corto_nombre='Arganda',
    alias={'PCE': 'IU', 'I.U.C.M.': 'IU', 'IU-LV': 'IU', 'IUCM-LV': 'IU', 'PODEMOS-IU-EQUO': 'IU', 'IU - PODEMOS - AV': 'IU', 'MM-VQ ARGANDA DEL REY': 'MM', 'MMARGANDA': 'MM'},
    hist_nombres={'IU': 'el PCE e IU'},
    nombres={'IU': 'IU-Podemos', 'MM': 'Más Madrid', 'AA': 'Arganda Sí Puede'},
    lista_g1='la del PP de Alberto Escribano',
    investidura=(f'PP y PSOE empataron a 11 concejales; el PP sacó 262 votos más. Alberto Escribano (PP) es alcalde desde 2023 y gobierna en minoría '
                 f'({lk(ARG_WIKI, "Wikipedia")}).'),
    h2_alcaldes='Del PCE e IU al PP, con dos mandatos del PSOE',
    tabla_alcaldes=('Los alcaldes de Arganda desde 2011', 'Alcalde, partido y mandato', 'Alcalde'),
    alcaldes_txt=[
        f'Pedro Díez Olazábal fue alcalde con el PCE y con IU de 1979 a 1989, e IU siguió con Julio Gómez de 1991 a 1995. Desde 1995 se han alternado el PP, con Ginés '
        f'López, que dimitió en 2009, y el PSOE, con el propio Díez Olazábal de 1999 a 2003 y con Guillermo Hita de 2015 a 2023 ({lk(ARG_WIKI, "Wikipedia, Arganda del Rey")}).'],
    alcaldes=[('Pablo Rodríguez Sardinero', 'PP', 'PP', '2011', '2015'), ('Guillermo Hita', 'PSOE', 'PSOE', '2015', '2023'), ('Alberto Escribano', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(ARG_WIKI, 'Wikipedia, Arganda del Rey')]),
    fuentes=[(ARG_WIKI, 'Wikipedia, Arganda del Rey (alcaldes desde 1979)')],
    faq_alcalde='Alberto Escribano (PP), alcalde desde 2023. PP y PSOE empataron a 11 concejales y gobierna en minoría.',
    titulo=lambda x: f'PP y PSOE empataron a 11 concejales en Arganda; el PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} %, {x["n"](x["C"]["m23_dif_votos"])} votos más que el PSOE, y los dos 11 '
                          f'concejales. En el 29N, el PP ganó en {_sec(x, "PP", "g26")} secciones, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Arganda del Rey, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones; el PSOE, en {_sec(x, "PSOE")}.\n\n'
                    'Empate a 11 concejales. El mapa, sección a sección:'),
)

# -------------------------------------------------------------------------------------------- SAN VICENTE DEL RASPEIG
SVR_WIKI = 'https://es.wikipedia.org/wiki/San_Vicente_del_Raspeig'
SVR_23 = 'https://alicanteplaza.es/pachi-pascualppyaesalcaldedesanvicenteconlosvotosdevox'
ciudad_generica(
    '03122', slug='san-vicente-del-raspeig-municipales-23m', fecha='2026-12-12', encuestas='san-vicente-del-raspeig', lugar='San Vicente del Raspeig', corto_nombre='San Vicente',
    alias={'EUPV - PODEM: UNIDAS': 'IU', 'EUPV:SE': 'IU', 'EUPV': 'IU', 'ACORD PER GUANYAR': 'COMP', 'COMPROMÍS': 'COMP'},
    hist_nombres={'PSI': 'el PSI'},
    nombres={'IU': 'EUPV-Podem', 'COMP': 'Compromís', 'PSI': 'PSI', 'PSVI': 'PSVI'},
    lista_g1='la del PP de Pachi Pascual',
    investidura=(f'José Rafael Pascual (PP), Pachi Pascual, {lk(SVR_23, "fue elegido alcalde en 2023 con los votos de Vox")}: los 9 del PP y los 5 de Vox, 14 de los 25.'),
    h2_alcaldes='Del PSOE al PP y vuelta',
    alcaldes_txt=[
        f'El PSOE gobernó San Vicente de 1979 a 2001, salvo unos meses de 1991, con cuatro alcaldes. Luisa Pastor (PP) lo fue de 2001 a 2015 y Jesús Villar (PSOE), '
        f'de 2015 a 2023 ({lk(SVR_WIKI, "Wikipedia, San Vicente del Raspeig")}).'],
    alcaldes=[('Gabriel Molina', 'PSOE', 'PSOE', '1979', '1983'), ('Jaime Antón', 'PSOE', 'PSOE', '1983', '1991'), ('Fermín Aliaga', 'PP', 'PP', '1991', '1991'),
              ('José Manuel Monllor', 'PSOE', 'PSOE', '1991', '1993'), ('Francisco Canals', 'PSOE', 'PSOE', '1993', '2001'), ('Luisa Pastor', 'PP', 'PP', '2001', '2015'),
              ('Jesús Villar', 'PSOE', 'PSOE', '2015', '2023'), ('José Rafael Pascual', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(SVR_WIKI, 'Wikipedia, San Vicente del Raspeig'), (SVR_23, 'Alicante Plaza (2023)')]),
    fuentes=[(SVR_WIKI, 'Wikipedia, San Vicente del Raspeig (alcaldes desde 1979)'), (SVR_23, 'Alicante Plaza, Pachi Pascual, alcalde con los votos de Vox (2023)')],
    faq_alcalde='José Rafael Pascual, Pachi Pascual (PP), alcalde desde 2023. Fue elegido con los votos del PP y Vox.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de San Vicente del Raspeig y el PSOE, en {_sec(x, "PSOE")}',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 25 concejales; el PSOE, 8, y Vox, 5. En el 29N, el PP fue también '
                          f'el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'San Vicente del Raspeig, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones; el PSOE, en {_sec(x, "PSOE")}.\n\n'
                    'El mapa, sección a sección:'),
)

# ----------------------------------------------------------------------------------------------------- COLMENAR VIEJO
COL_WIKI = 'https://es.wikipedia.org/wiki/Colmenar_Viejo'
ciudad_generica(
    '28045', slug='colmenar-viejo-municipales-23m', fecha='2026-12-12', encuestas='colmenar-viejo', lugar='Colmenar Viejo', corto_nombre='Colmenar',
    alias={'GANEMOS COLMENAR - IU - PODEMOS - AV': 'GANEMOS', 'GANEMOS COLMENAR': 'GANEMOS', 'G COLMENAR': 'GANEMOS', 'MM-VQ COLMENAR VIEJO': 'MM'},
    nombres={'GANEMOS': 'Ganemos Colmenar', 'MM': 'Más Madrid', 'CVXD': 'CVXD'},
    lista_g1='la del PP de Carlos Blázquez',
    investidura=(f'Carlos Blázquez (PP) es alcalde desde 2023 ({lk(COL_WIKI, "Wikipedia")}). El PP sacó 12 de los 25 concejales, a uno de la mayoría absoluta.'),
    h2_alcaldes='El PP gobierna desde 1991',
    alcaldes_txt=[
        f'Armando Jusdado (PSOE) fue alcalde de 1979 a 1991, salvo un año de Juan Manuel Mansilla (AP). Desde 1991 gobierna el PP: Mansilla, José María de Federico, '
        f'de 1995 a 2011, Miguel Ángel Santamaría, Jorge García y Carlos Blázquez ({lk(COL_WIKI, "Wikipedia, Colmenar Viejo")}).'],
    alcaldes=[('Armando Jusdado', 'PSOE', 'PSOE', '1979', '1987'), ('Juan Manuel Mansilla', 'AP', 'PP', '1987', '1988'), ('Armando Jusdado', 'PSOE', 'PSOE', '1988', '1991'),
              ('Juan Manuel Mansilla', 'PP', 'PP', '1991', '1995'), ('José María de Federico', 'PP', 'PP', '1995', '2011'), ('Miguel Ángel Santamaría', 'PP', 'PP', '2011', '2016'),
              ('Jorge García', 'PP', 'PP', '2016', '2023'), ('Carlos Blázquez', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(COL_WIKI, 'Wikipedia, Colmenar Viejo')]),
    fuentes=[(COL_WIKI, 'Wikipedia, Colmenar Viejo (alcaldes desde 1979)')],
    faq_alcalde='Carlos Blázquez (PP), alcalde desde 2023. En las municipales de 2023 el PP sacó 12 de los 25 concejales.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Colmenar Viejo, que gobierna desde 1991',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 12 de 25 concejales; el PSOE, 5. En el 29N, el PP fue también el más '
                          f'votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Colmenar Viejo, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones.\n\n'
                    'Gobierna desde 1991. El mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------- MÉRIDA
MER_WIKI = 'https://es.wikipedia.org/wiki/M%C3%A9rida_(Espa%C3%B1a)'
ciudad_generica(
    '06083', slug='merida-municipales-23m', fecha='2026-12-12', encuestas='merida', lugar='Mérida',
    alias={'IU-PODEMOS-AV -UNIDAS': 'IU', 'IU-Podemos-Equo': 'IU', 'GANEMOS-IU-': 'IU', 'IU-V': 'IU', 'IU-LV': 'IU', 'IU-CE': 'IU', 'XMÉRIDA': 'XMERIDA'},
    nombres={'IU': 'Unidas por Mérida', 'XMERIDA': 'Por Mérida'},
    lista_g1='la del PSOE de Antonio Rodríguez Osuna',
    investidura=(f'Antonio Rodríguez Osuna (PSOE), alcalde desde 2015, siguió en el cargo en 2023 con la mayoría absoluta de su partido: 14 de los 25 concejales '
                 f'({lk(MER_WIKI, "Wikipedia")}).'),
    h2_alcaldes='Del PSOE al PP de Acedo y vuelta',
    alcaldes_txt=[
        f'El PSOE gobernó Mérida de 1979 a 1995, con Martín López y Antonio Vélez. Pedro Acedo (PP) fue alcalde de 1995 a 2007 y de 2011 a 2015; entre medias, '
        f'José Ángel Calle (PSOE). Desde 2015 lo es Antonio Rodríguez Osuna ({lk(MER_WIKI, "Wikipedia, Mérida")}).'],
    alcaldes=[('Martín López', 'PSOE', 'PSOE', '1979', '1983'), ('Antonio Vélez', 'PSOE', 'PSOE', '1983', '1995'), ('Pedro Acedo', 'PP', 'PP', '1995', '2007'),
              ('José Ángel Calle', 'PSOE', 'PSOE', '2007', '2011'), ('Pedro Acedo', 'PP', 'PP', '2011', '2015'), ('Antonio Rodríguez Osuna', 'PSOE', 'PSOE', '2015', 'en el cargo')],
    fuente_alcaldes=_fa([(MER_WIKI, 'Wikipedia, Mérida')]),
    fuentes=[(MER_WIKI, 'Wikipedia, Mérida (alcaldes desde 1979 y municipales de 2023)')],
    faq_alcalde='Antonio Rodríguez Osuna (PSOE), alcalde desde 2015. En 2023 el PSOE sacó 14 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Mérida; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'El PSOE de Antonio Rodríguez Osuna sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 25 concejales; el PP, 6. En el 29N, '
                          f'el PP fue el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Mérida, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nMérida, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ===== TANDA 14 (de la 131 a la 140; Nacho, 12-12-2026: «Haz 500»)
# ------------------------------------------------------------------------------------------------------------- MOTRIL
MOT_WIKI = 'https://es.wikipedia.org/wiki/Motril'
ciudad_generica(
    '18140', slug='motril-municipales-23m', fecha='2026-12-12', encuestas='motril', lugar='Motril',
    alias={'IU-VERDES EQUO PARA LA GENTE': 'IU', 'IU-EQUO-PARA LA GENTE': 'IU', 'PODEMOS-AV': 'PODEMOS'},
    hist_nombres={'PTA': 'el PTA'},
    nombres={'PMAS': 'Más Costa Tropical', 'UA': 'Unión Andalucista', 'IU': 'IU', 'AxSI': 'Andalucía por Sí', 'C.MOTRIL': 'Centrados en Motril', 'MOTRIL ES': 'Motril Punto Es'},
    cortos={'PMAS': 'Más Costa Tropical'},
    lista_g1='la del PP de Luisa María García Chamorro',
    investidura=(f'Luisa María García Chamorro (PP), alcaldesa desde 2019, fue reelegida en 2023 con 15 votos: los 11 del PP y los 4 de Más Costa Tropical, el partido '
                 f'de Antonio Escámez, con el que gobierna en coalición ({lk(MOT_WIKI, "Wikipedia")}).'),
    h2_alcaldes='Del PSOE al PP, que ha ganado las cinco últimas',
    alcaldes_txt=[
        f'Enrique Serafín Cobo fue alcalde de 1979 a 1987, primero con el PTE y después con el PSOE, que tuvo la alcaldía hasta 2003. Desde entonces se han alternado '
        f'el PP y el PSOE: María Flor Almón (PSOE) gobernó de 2015 a 2019 aunque el PP fue el más votado ({lk(MOT_WIKI, "Wikipedia, Motril")}).'],
    alcaldes=[('Enrique Serafín Cobo', 'PTE', 'IU', '1979', '1983'), ('Enrique Serafín Cobo', 'PSOE', 'PSOE', '1983', '1987'),
              ('Miguel Francisco López Barranco', 'PSOE', 'PSOE', '1987', '1995'), ('Luis Manuel Rubiales', 'PSOE', 'PSOE', '1995', '2003'),
              ('Carlos Rojas', 'PP', 'PP', '2003', '2004'), ('Pedro Álvarez', 'PSOE', 'PSOE', '2004', '2007'), ('Carlos Rojas', 'PP', 'PP', '2007', '2012'),
              ('Luisa María García Chamorro', 'PP', 'PP', '2012', '2015'), ('María Flor Almón', 'PSOE', 'PSOE', '2015', '2019'),
              ('Luisa María García Chamorro', 'PP', 'PP', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(MOT_WIKI, 'Wikipedia, Motril')]),
    fuentes=[(MOT_WIKI, 'Wikipedia, Motril (alcaldes desde 1979 e investidura de 2023)')],
    faq_alcalde='Luisa María García Chamorro (PP), alcaldesa desde 2019; ya lo fue de 2012 a 2015. Gobierna en coalición con Más Costa Tropical.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Motril, su quinta victoria seguida',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales; el PSOE, 6, y Más Costa Tropical, 4. En el 29N, '
                          f'el PP fue también el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %, pero el PSOE ganó en {_sec(x, "PSOE", "g26")} secciones.'),
    tuit=lambda x: (f'Motril, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\nMotril, 29N: el PP gana en {_sec(x, "PP", "g26")} y el PSOE, '
                    f'en {_sec(x, "PSOE", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------ GRANADILLA DE ABONA
GRN_WIKI = 'https://es.wikipedia.org/wiki/Granadilla_de_Abona'
GRN_25 = 'https://rtvc.es/regalado-vuelve-a-la-alcaldia-de-granadilla-de-abona/'
ciudad_generica(
    '38017', slug='granadilla-de-abona-municipales-23m', fecha='2026-12-12', encuestas='granadilla-de-abona', lugar='Granadilla de Abona', corto_nombre='Granadilla',
    alias={'CCa': 'CC', 'CCA': 'CC', 'AV-GdA': 'AVGDA', 'AV-GDA': 'AVGDA'},
    hist_nombres={'GIRGA': 'GIRGA', 'CC': 'ATI y CC'},
    nombres={'CC': 'CC', 'AVGDA': 'Agrupación de Vecinos', 'DVC': 'Drago Verdes Canarias', 'USP': 'Unidas Sí Podemos', 'SPG': 'Sí Podemos Granadilla', 'GIRGA': 'GIRGA'},
    record_nombre='ATI',
    lista_g1='la del PSOE de Jennifer Miranda',
    investidura=(f'Jennifer Miranda (PSOE) fue alcaldesa de 2023 a 2025. En marzo de 2025 {lk(GRN_25, "prosperó una moción de censura")} con los 10 concejales de CC, '
                 f'los 2 de Vox y uno del PP, y José Domingo Regalado (CC), alcalde de 2016 a 2023, volvió a la alcaldía.'),
    h2_alcaldes='Dos mociones de censura en nueve años',
    alcaldes_txt=[
        f'Froilán Hernández fue alcalde de 1979 a 1991, con GIRGA y con ATI. Francisco Jaime González Cejas (PSOE) lo fue de 1991 a 2007 y de 2011 a 2016, cuando una '
        f'moción de censura llevó a la alcaldía a José Domingo Regalado (CC) ({lk(GRN_WIKI, "Wikipedia, Granadilla de Abona")}).'],
    alcaldes=[('Froilán Hernández', 'GIRGA', 'LOCAL', '1979', '1983'), ('Froilán Hernández', 'ATI', 'CC', '1983', '1991'),
              ('Francisco Jaime González Cejas', 'PSOE', 'PSOE', '1991', '2007'), ('Carmen Nieves Gaspar', 'CC', 'CC', '2007', '2011'),
              ('Francisco Jaime González Cejas', 'PSOE', 'PSOE', '2011', '2016'), ('José Domingo Regalado', 'CC', 'CC', '2016', '2023'),
              ('Jennifer Miranda', 'PSOE', 'PSOE', '2023', '2025'), ('José Domingo Regalado', 'CC', 'CC', '2025', 'en el cargo')],
    fuente_alcaldes=_fa([(GRN_WIKI, 'Wikipedia, Granadilla de Abona'), (GRN_25, 'RTVC (2025)')]),
    fuentes=[(GRN_WIKI, 'Wikipedia, Granadilla de Abona (alcaldes desde 1979)'), (GRN_25, 'RTVC, Regalado vuelve a la alcaldía de Granadilla de Abona (2025)')],
    faq_alcalde='José Domingo Regalado (CC), alcalde desde marzo de 2025 tras una moción de censura de CC, el PP y Vox contra Jennifer Miranda (PSOE).',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Granadilla de Abona, pero hoy gobierna CC',
    entradilla=lambda x: (f'El PSOE sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales; CC, 10. En 2025 una moción de censura de CC, el PP '
                          f'y Vox le quitó la alcaldía. En el 29N, el PSOE ganó en {_sec(x, "PSOE", "g26")} secciones y Vox, en {_sec(x, "VOX", "g26")}.'),
    tuit=lambda x: (f'Granadilla de Abona, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nGranadilla, 29N: Vox gana en '
                    f'{_sec(x, "VOX", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------- ZAMORA
ZAM_GUA = 'https://es.wikipedia.org/wiki/Francisco_Guarido'
ZAM_26 = 'https://www.eldebate.com/espana/castilla-y-leon/20260507/iu-horas-bajas-busca-sucesor-zamorano-guarido-unico-alcalde-le-queda-capital_414574.html'
ciudad_generica(
    '49275', slug='zamora-municipales-23m', fecha='2026-12-12', encuestas='zamora', lugar='Zamora',
    alias={'I.U.': 'IU', 'U.P.L.': 'UPL'},
    nombres={'IU': 'IU', 'ZSI': 'Zamora Sí', 'UPL': 'UPL', 'POR ZAMORA': 'Por Zamora'},
    cortos={'ZSI': 'Zamora Sí'},
    lista_g1='la de IU de Francisco Guarido',
    investidura=(f'Francisco Guarido (IU) es alcalde desde 2015, cuando lo eligieron los 8 concejales de IU, los 3 del PSOE y 2 no adscritos '
                 f'({lk(ZAM_GUA, "Wikipedia")}). En 2019 IU sacó mayoría absoluta; en 2023, 10 de los 25 concejales, y Guarido siguió de alcalde: es el '
                 f'{lk(ZAM_26, "único alcalde de IU en una capital de provincia")}.'),
    h2_alcaldes='IU, en la alcaldía desde 2015',
    alcaldes_txt=[
        f'El PP ganó siete de las doce municipales, de 1987 a 2015 todas menos la de 1991. Guarido llegó a la alcaldía en 2015 con IU en segundo lugar '
        f'({lk(ZAM_GUA, "Wikipedia, Francisco Guarido")}). No hemos encontrado una lista de alcaldes con fuente.'],
    alcaldes=[],
    fuente_alcaldes='',
    fuentes=[(ZAM_GUA, 'Wikipedia, Francisco Guarido (investiduras de 2015 y 2019)'), (ZAM_26, 'El Debate, IU busca sucesor a Guarido (7-5-2026)')],
    faq_alcalde='Francisco Guarido (IU), alcalde desde 2015. En 2023 IU sacó 10 de los 25 concejales.',
    titulo=lambda x: f'IU ganó en {_sec(x, "IU")} de las {x["C"]["secciones"]} secciones de Zamora; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'IU sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 10 de 25 concejales; el PP, 8, y el PSOE, 3. En el 29N, el PP fue el más '
                          f'votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Zamora, mayo de 2023: IU gana en {_sec(x, "IU")} de las {x["C"]["secciones"]} secciones.\nZamora, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------------- ÁVILA
AVI_WIKI = 'https://en.wikipedia.org/wiki/Jes%C3%BAs_Manuel_S%C3%A1nchez_Cabrera'
AVI_23 = 'https://avilared.com/art/70168/por-avila-se-propone-gobernar-el-ayuntamiento-en-solitario-con-acuerdos-puntuales'
ciudad_generica(
    '05019', slug='avila-municipales-23m', fecha='2026-12-12', encuestas='avila', lugar='Ávila',
    alias={'IZQUIERDA UNIDA-EQUO': 'IU', 'IU-PODEMOS': 'IU'},
    hist_nombres={'XAV': 'Por Ávila'},
    nombres={'XAV': 'Por Ávila', 'IU': 'IU', 'PNTAV': 'Partido Nuestra Tierra'},
    cortos={'XAV': 'Por Ávila'},
    lista_g1='la de Por Ávila de Jesús Manuel Sánchez Cabrera',
    investidura=(f'Jesús Manuel Sánchez Cabrera (Por Ávila), alcalde desde 2019, repitió en 2023 con 11 de los 25 concejales, los mismos que en 2019 '
                 f'({lk(AVI_WIKI, "Wikipedia")}), y {lk(AVI_23, "gobierna en solitario")}, con acuerdos puntuales.'),
    h2_alcaldes='Por Ávila acabó con 28 años del PP',
    alcaldes_txt=[
        f'El PP gobernó Ávila de 1991 a 2019. En 2019 Por Ávila, un partido nacido ese año, ganó las municipales y Sánchez Cabrera llegó a la alcaldía '
        f'({lk(AVI_WIKI, "Wikipedia, Jesús Manuel Sánchez Cabrera")}). No hemos encontrado una lista de alcaldes con fuente.'],
    alcaldes=[],
    fuente_alcaldes='',
    fuentes=[(AVI_WIKI, 'Wikipedia, Jesús Manuel Sánchez Cabrera'), (AVI_23, 'Ávila Red, Por Ávila gobernará en solitario (2023)')],
    faq_alcalde='Jesús Manuel Sánchez Cabrera (Por Ávila), alcalde desde 2019. En 2023 su partido sacó 11 de los 25 concejales y gobierna en solitario.',
    titulo=lambda x: f'Por Ávila ganó en {_sec(x, "XAV")} de las {x["C"]["secciones"]} secciones de Ávila; en el 29N, el PP ganó en {_sec(x, "PP", "g26")}',
    entradilla=lambda x: (f'Por Ávila sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 11 de 25 concejales; el PP, 7. En el 29N, sin Por Ávila en las '
                          f'papeletas, el PP fue el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Ávila, mayo de 2023: Por Ávila gana en {_sec(x, "XAV")} de las {x["C"]["secciones"]} secciones.\nÁvila, 29N: el PP gana en {_sec(x, "PP", "g26")}.\n\n'
                    'El mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------ CERDANYOLA DEL VALLÈS
CER_WIKI = 'https://es.wikipedia.org/wiki/Cerdanyola_del_Vall%C3%A8s'
ciudad_generica(
    '08266', slug='cerdanyola-del-valles-municipales-23m', fecha='2026-12-12', encuestas='cerdanyola-del-valles', lugar='Cerdanyola del Vallès', corto_nombre='Cerdanyola',
    **{**CAT, 'hist_nombres': {'PSOE': 'el PSC', 'ICV': 'el PSUC e Iniciativa', 'JUNTS': 'CiU'}},
    alias={'PSUC': 'ICV', 'IPC': 'ICV', 'IC': 'ICV', 'IC-EV': 'ICV', 'IC-V-EPM': 'ICV', 'ICV-EPM': 'ICV', 'ICV-EUIA-EP': 'ICV', 'ICV-EUiA-E': 'ICV',
           '(CompromísxC) (cav)': 'CXC', 'COMPROMISxC': 'CXC', 'ERC - AM': 'ERC', 'ERC-AM': 'ERC', 'CM': 'JUNTS',
           'GuanyemC-AMUNT': 'GUANYEM', 'GUANYEMC - AMUNT': 'GUANYEM', 'eCPC-ECG': 'ECP', 'ECPC - C': 'ECP'},
    nombres={'PSOE': 'PSC', 'ICV': 'PSUC e Iniciativa', 'CXC': 'Compromís per Cerdanyola', 'GUANYEM': 'Guanyem Cerdanyola', 'ECP': 'En Comú Podem Cerdanyola',
             'JUNTS': 'Junts', 'BE!': 'Bellaterra Endavant', 'GXB': 'Gent per Bellaterra'},
    cortos={'CXC': 'Compromís', 'GUANYEM': 'Guanyem', 'ECP': 'En Comú', 'BE!': 'Bellaterra Endavant'},
    lista_g1='la del PSC de Carlos Cordón',
    investidura=(f'Carlos Cordón (PSC), alcalde desde 2019, ganó en 2023 la mayoría absoluta: 14 de los 25 concejales, 5 más que en 2019 '
                 f'({lk(CER_WIKI, "Wikipedia")}).'),
    h2_alcaldes='El PSC, con dos paréntesis',
    alcaldes_txt=[
        f'El PSC ha ganado las doce municipales y ha tenido la alcaldía casi siempre: Celestino Sánchez, de 1979 a 1995; Cristina Real, Carmen Carmona y Carlos Cordón. '
        f'Antonio Morral (ICV) fue alcalde de 2003 a 2009 y Carles Escolà (Compromís per Cerdanyola), de 2015 a 2019 ({lk(CER_WIKI, "Wikipedia, Cerdanyola del Vallès")}).'],
    alcaldes=[('Celestino Sánchez', 'PSC', 'PSOE', '1979', '1995'), ('Cristina Real', 'PSC', 'PSOE', '1995', '2003'), ('Antonio Morral', 'ICV', 'IU', '2003', '2009'),
              ('Carmen Carmona', 'PSC', 'PSOE', '2009', '2015'), ('Carles Escolà', 'Compromís per Cerdanyola', 'IZQ', '2015', '2019'),
              ('Carlos Cordón', 'PSC', 'PSOE', '2019', 'en el cargo')],
    fuente_alcaldes=_fa([(CER_WIKI, 'Wikipedia, Cerdanyola del Vallès')]),
    fuentes=[(CER_WIKI, 'Wikipedia, Cerdanyola del Vallès (alcaldes desde 1979 y municipales de 2023)')],
    faq_alcalde='Carlos Cordón (PSC), alcalde desde 2019. En 2023 el PSC sacó 14 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PSC ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Cerdanyola y logró la mayoría absoluta',
    entradilla=lambda x: (f'El PSC de Carlos Cordón sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 14 de 25 concejales; ERC, 4. En el 29N, el PSC fue '
                          f'también el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Cerdanyola del Vallès, mayo de 2023: el PSC gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\n\n'
                    'Ha ganado las doce municipales desde 1979. El mapa, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------------- PINTO
PIN_WIKI = 'https://es.wikipedia.org/wiki/Pinto_(Madrid)'
ciudad_generica(
    '28113', slug='pinto-municipales-23m', fecha='2026-12-12', encuestas='pinto', lugar='Pinto',
    alias={'PCE': 'IU', 'UNIDAS PINTO': 'UPINTO', 'UP-PODEMOS-IU-AV': 'UPINTO', 'MM-VQ PINTO': 'MM', 'PAVNZ': 'PAVNZ'},
    hist_nombres={'IU': 'el PCE e IU'},
    nombres={'IU': 'IU', 'UPINTO': 'Unidas Pinto', 'MM': 'Más Madrid', 'PAVNZ': 'Pinto Avanza', 'PODEMOS': 'Podemos', 'GANEMOS': 'Ganemos Pinto'},
    cortos={'UPINTO': 'Unidas Pinto', 'PAVNZ': 'Pinto Avanza'},
    record_nombre='el PCE',
    lista_g1='la del PP de Salomón Aguado',
    investidura=(f'El PP fue el más votado, con 213 votos más que el PSOE, y Salomón Aguado (PP) fue elegido alcalde con los votos de Vox y Pinto Avanza '
                 f'({lk(PIN_WIKI, "Wikipedia")}). El PP sacó 9 de los 25 concejales; el PSOE, 8.'),
    h2_alcaldes='Del PCE al PP, pasando por Ganemos',
    alcaldes_txt=[
        f'Carlos Penit (PCE e IU) fue alcalde de 1979 a 1993. Desde 1995 se han alternado el PSOE y el PP, con un mandato de Ganemos Pinto, de 2015 a 2019 '
        f'({lk(PIN_WIKI, "Wikipedia, Pinto")}).'],
    alcaldes=[('Carlos Penit', 'PCE', 'IU', '1979', '1987'), ('Carlos Penit', 'IU', 'IU', '1987', '1993'), ('Gloria Razábal', 'IU', 'IU', '1993', '1995'),
              ('Antonio Fernández', 'PSOE', 'PSOE', '1995', '2004'), ('Juan Tendero', 'PSOE', 'PSOE', '2004', '2007'), ('Miriam Rabaneda', 'PP', 'PP', '2007', '2008'),
              ('Juan José Martín Nieto', 'PSOE', 'PSOE', '2008', '2011'), ('Miriam Rabaneda', 'PP', 'PP', '2011', '2015'),
              ('Rafael Sánchez', 'Ganemos Pinto', 'IZQ', '2015', '2019'), ('Juan Diego Ortiz', 'PSOE', 'PSOE', '2019', '2023'),
              ('Salomón Aguado', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(PIN_WIKI, 'Wikipedia, Pinto')]),
    fuentes=[(PIN_WIKI, 'Wikipedia, Pinto (alcaldes desde 1979 e investidura de 2023)')],
    faq_alcalde='Salomón Aguado (PP), alcalde desde 2023. Fue elegido con los votos del PP, Vox y Pinto Avanza.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Pinto, pero el PP sacó 213 votos más',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 9 de 25 concejales; el PSOE, 8. El PP ganó en {_sec(x, "PP")} secciones y '
                          f'el PSOE, en {_sec(x, "PSOE")}. En el 29N, el PP ganó en {_sec(x, "PP", "g26")}.'),
    tuit=lambda x: (f'Pinto, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones; el PP, en {_sec(x, "PP")}.\n\n'
                    'Pero el PP saca 213 votos más y la alcaldía. El mapa, sección a sección:'),
)

# --------------------------------------------------------------------------------------------------------------- ELDA
ELD_23 = 'https://alicanteplaza.es/alicanteplaza/noticia28933'
ciudad_generica(
    '03066', slug='elda-municipales-23m', fecha='2026-12-12', encuestas='elda', lugar='Elda',
    alias={'ACUERDO PARA GANAR': 'EPT', 'EUPV:SE': 'IU', 'COMPROMÍS M': 'COMPROMIS'},
    nombres={'EPT': 'Elda para Todas', 'IU': 'EUPV', 'COMPROMIS': 'Compromís', 'PESC': 'Por Ti, por Elda'},
    cortos={'EPT': 'Elda para Todas'},
    lista_g1='la del PSOE de Rubén Alfaro',
    investidura=(f'Rubén Alfaro (PSOE), alcalde desde 2015, {lk(ELD_23, "fue reelegido en 2023 con 14 votos")}: los 12 del PSOE y los 2 de Elda para Todas.'),
    h2_alcaldes='El PSOE ha ganado nueve de las doce',
    alcaldes_txt=[
        f'Rubén Alfaro (PSOE) es alcalde desde 2015 ({lk(ELD_23, "Alicante Plaza")}). El PSOE ganó las municipales de 1979 a 1991, de 1999 a 2003 y desde 2015; el PP, '
        f'las de 1995, 2007 y 2011. No hemos encontrado una lista de alcaldes con fuente.'],
    alcaldes=[],
    fuente_alcaldes='',
    fuentes=[(ELD_23, 'Alicante Plaza, Rubén Alfaro, reelegido alcalde (2023)')],
    faq_alcalde='Rubén Alfaro (PSOE), alcalde desde 2015. En 2023 fue reelegido con los votos del PSOE y de Elda para Todas.',
    titulo=lambda x: f'El PSOE ganó en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones de Elda; en el 29N, en {_sec(x, "PSOE", "g26")}',
    entradilla=lambda x: (f'El PSOE de Rubén Alfaro sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 12 de 25 concejales; el PP, 9. En el 29N, el PP fue '
                          f'el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %, y ganó en {_sec(x, "PP", "g26")} secciones.'),
    tuit=lambda x: (f'Elda, mayo de 2023: el PSOE gana en {_sec(x, "PSOE")} de las {x["C"]["secciones"]} secciones.\nElda, 29N: el PSOE gana en {_sec(x, "PSOE", "g26")} '
                    f'y el PP, en {_sec(x, "PP", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------ LINARES
LNR_24 = 'https://www.boe.es/diario_boe/txt.php?id=BOE-A-2024-15291'
LNR_22 = 'https://okdiario.com/andalucia/cs-pierde-linares-ultimo-bastion-andalucia-mocion-censura-del-psoe-9347851'
ciudad_generica(
    '23055', slug='linares-municipales-23m', fecha='2026-12-12', encuestas='linares', lugar='Linares',
    alias={'PSOE-A': 'PSOE', 'I.U.': 'IU', 'PARA LA GENTE': 'IU', 'CILU-LINARES': 'CILU', 'ADELANTE ANDALUCÍA': 'ADELANTE'},
    nombres={'IU': 'IU', 'CILU': 'CILU-Linares', 'MI LINARES': 'Mi Linares', 'IPE': 'IPE', 'LINARES PRIMERO': 'Linares Primero', 'ADELANTE': 'Adelante Andalucía'},
    cortos={'LINARES PRIMERO': 'Linares Primero'},
    lista_g1='la del PP',
    investidura=(f'El PP ganó con 12 de los 25 concejales, a uno de la mayoría absoluta, y Auxiliadora del Olmo (PP) es la alcaldesa ({lk(LNR_24, "BOE, 2024")}). '
                 f'Gobernaba el PSOE, que llegó a la alcaldía en 2022 con una {lk(LNR_22, "moción de censura contra Ciudadanos")}.'),
    h2_alcaldes='Del PSOE al PP',
    alcaldes_txt=[
        f'El PSOE ganó diez de las doce municipales; el PP, las de 1995 y 2023. En 2019 la alcaldía fue para Ciudadanos, y en 2022 una moción de censura '
        f'la devolvió al PSOE ({lk(LNR_22, "OKDiario")}). No hemos encontrado una lista de alcaldes con fuente.'],
    alcaldes=[],
    fuente_alcaldes='',
    fuentes=[(LNR_24, 'BOE, anuncio firmado por la alcaldesa de Linares (2024)'), (LNR_22, 'OKDiario, moción de censura del PSOE en Linares (2022)')],
    faq_alcalde='Auxiliadora del Olmo (PP). En 2023 el PP sacó 12 de los 25 concejales, a uno de la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Linares, su primera victoria desde 1995',
    entradilla=lambda x: (f'El PP sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 12 de 25 concejales; el PSOE, 10. En el 29N, el PSOE fue el más '
                          f'votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %, y ganó en {_sec(x, "PSOE", "g26")} secciones; el PP, en {_sec(x, "PP", "g26")}.'),
    tuit=lambda x: (f'Linares, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\nLinares, 29N: el PSOE gana en {_sec(x, "PSOE", "g26")} '
                    f'y el PP, en {_sec(x, "PP", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)

# -------------------------------------------------------------------------------------------------------- TRES CANTOS
TRC_WIKI = 'https://es.wikipedia.org/wiki/Tres_Cantos'
ciudad_generica(
    '28903', slug='tres-cantos-municipales-23m', fecha='2026-12-12', encuestas='tres-cantos', lugar='Tres Cantos',
    alias={'G3C': 'G3C', 'POR 3C': 'POR3C', 'PODEMOS-AV': 'PODEMOS'},
    nombres={'POR3C': 'Por Tres Cantos', 'G3C': 'Ganar Tres Cantos', 'PODEMOS': 'Podemos'},
    cortos={'POR3C': 'Por Tres Cantos'},
    lista_g1='la del PP de Jesús Moreno',
    investidura=(f'Jesús Moreno (PP), alcalde desde 2012, fue investido el 17 de junio de 2023 con los 16 votos de su grupo, que tiene la mayoría absoluta '
                 f'({lk(TRC_WIKI, "Wikipedia")}).'),
    h2_alcaldes='Un municipio de 1991 con siete alcaldes',
    alcaldes_txt=[
        f'Tres Cantos se segregó de Colmenar Viejo en 1991. Tres Cantos Unido tuvo la alcaldía buena parte de los años noventa y de 2000 a 2007; el PSOE, de 1999 a 2000, '
        f'y el PP, desde 2007 ({lk(TRC_WIKI, "Wikipedia, Tres Cantos")}).'],
    alcaldes=[('Antonio Osuna', 'Tres Cantos Unido', 'LOCAL', '1991', '1992'), ('José Luis Rodríguez Eyré', 'Tres Cantos Unido', 'LOCAL', '1992', '1995'),
              ('Natalia Pérez Villena', 'PP', 'PP', '1995', '1996'), ('José Luis Rodríguez Eyré', 'Tres Cantos Unido', 'LOCAL', '1996', '1999'),
              ('Pedro María Uruñuela', 'PSOE', 'PSOE', '1999', '2000'), ('María del Valle de la Poza', 'Tres Cantos Unido', 'LOCAL', '2000', '2007'),
              ('José Folgado', 'PP', 'PP', '2007', '2012'), ('Jesús Moreno', 'PP', 'PP', '2012', 'en el cargo')],
    tabla_alcaldes=('Los alcaldes de Tres Cantos desde 1991', 'Alcalde, partido y mandato. Tres Cantos es municipio desde 1991', 'Alcalde'),
    fuente_alcaldes=_fa([(TRC_WIKI, 'Wikipedia, Tres Cantos')]),
    fuentes=[(TRC_WIKI, 'Wikipedia, Tres Cantos (alcaldes desde 1991 e investidura de 2023)')],
    faq_alcalde='Jesús Moreno (PP), alcalde desde 2012. En 2023 el PP sacó 16 de los 25 concejales, la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en las {x["C"]["secciones"]} secciones de Tres Cantos, con el {x["p1"](x["C"]["m23_g1_pct"])} %',
    entradilla=lambda x: (f'El PP de Jesús Moreno sacó en mayo de 2023 16 de los 25 concejales; el PSOE, 5, y Por Tres Cantos, 3. En el 29N, el PP fue también el más '
                          f'votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %.'),
    tuit=lambda x: (f'Tres Cantos, mayo de 2023: el PP gana en las {x["C"]["secciones"]} secciones, con el {x["p1"](x["C"]["m23_g1_pct"])} %.\n\n'
                    '16 de 25 concejales. El mapa, sección a sección:'),
)

# ------------------------------------------------------------------------------------------------------------- HUESCA
HUE_WIKI = 'https://es.wikipedia.org/wiki/Huesca'
HUE_26 = 'https://www.elespanol.com/aragon/actualidad/zaragoza/20260717/feijoo-confirma-natalia-chueca-candidata-elecciones-zaragoza-mejor-llegar/1003744325127_0.html'
ciudad_generica(
    '22125', slug='huesca-municipales-23m', fecha='2026-12-12', encuestas='huesca', lugar='Huesca',
    alias={'PODEMOS EQUO': 'PODEMOS', 'PODEMOS-AV': 'PODEMOS', 'CS-TÚ ARAGÓN': 'CS'},
    nombres={'PODEMOS': 'Podemos', 'CH': 'Cambiar Huesca', 'CHA': 'CHA', 'EQUO': 'Verdes Equo', 'PAR': 'PAR'},
    lista_g1='la del PP de Lorena Orduna',
    investidura=(f'El PP ganó con 12 de los 25 concejales, a uno de la mayoría absoluta, y Lorena Orduna (PP) es alcaldesa desde 2023 '
                 f'({lk(HUE_26, "El Español")}). El PSOE de Luis Felipe Serrate, alcalde desde 2015, sacó 10, y Vox, 3.'),
    h2_alcaldes='El PSOE, el PAR y el PP',
    alcaldes_txt=[
        f'José Antonio Llanas (UCD) fue el primer alcalde. El PSOE tuvo la alcaldía de 1983 a 1995, con Enrique Sánchez Carrasco, y de 1999 a 2011, con Fernando Elboj y '
        f'Luis Felipe Serrate; el PAR, de 1995 a 1997, y el PP, de 1997 a 1999 y de 2011 a 2015 ({lk(HUE_WIKI, "Wikipedia, Huesca")}).'],
    alcaldes=[('José Antonio Llanas', 'UCD', 'UCD', '1979', '1983'), ('Enrique Sánchez Carrasco', 'PSOE', 'PSOE', '1983', '1995'), ('Luis Acín', 'PAR', 'LOCAL', '1995', '1997'),
              ('José Luis Rubió', 'PP', 'PP', '1997', '1999'), ('Fernando Elboj', 'PSOE', 'PSOE', '1999', '2010'), ('Luis Felipe Serrate', 'PSOE', 'PSOE', '2010', '2011'),
              ('Ana Alós', 'PP', 'PP', '2011', '2015'), ('Luis Felipe Serrate', 'PSOE', 'PSOE', '2015', '2023'), ('Lorena Orduna', 'PP', 'PP', '2023', 'en el cargo')],
    fuente_alcaldes=_fa([(HUE_WIKI, 'Wikipedia, Huesca')]),
    fuentes=[(HUE_WIKI, 'Wikipedia, Huesca (alcaldes desde 1979)'), (HUE_26, 'El Español, Feijóo con las alcaldesas de Zaragoza, Huesca y Teruel (17-7-2026)')],
    faq_alcalde='Lorena Orduna (PP), alcaldesa desde 2023. El PP sacó 12 de los 25 concejales, a uno de la mayoría absoluta.',
    titulo=lambda x: f'El PP ganó en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones de Huesca y recuperó la alcaldía',
    entradilla=lambda x: (f'El PP de Lorena Orduna sacó en mayo de 2023 el {x["p1"](x["C"]["m23_g1_pct"])} % y 12 de 25 concejales; el PSOE, 10, y Vox, 3. En el 29N, '
                          f'el PP fue también el más votado, con el {x["p1"](x["C"]["g26_g1_pct"])} %, y el PSOE ganó en {_sec(x, "PSOE", "g26")} secciones.'),
    tuit=lambda x: (f'Huesca, mayo de 2023: el PP gana en {_sec(x, "PP")} de las {x["C"]["secciones"]} secciones.\nHuesca, 29N: el PP gana en {_sec(x, "PP", "g26")} y '
                    f'el PSOE, en {_sec(x, "PSOE", "g26")}.\n\nEl mapa de las dos elecciones, sección a sección:'),
)
