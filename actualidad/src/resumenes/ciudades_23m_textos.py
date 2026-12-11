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
