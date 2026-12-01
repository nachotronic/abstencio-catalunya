"""Cuarta tanda de piezas del Atlas (2026-11-30): las primeras con los resultados del 29N. Mismas reglas que piezas.py:
cada cifra sale de un fichero de cifras (aquí cifras_29n.json, que escribe cifras_29n.py), cada párrafo se marca como dato o
patrón, y las explicaciones sin dos fuentes van a «Lo que no sabemos». Cada pieza lleva un mapa municipal interactivo: al tocar
un municipio se ven los votos, el porcentaje de cada candidatura y el cambio desde 2023 (el componente de las piezas de
actualidad del 29N, actualidad/src/resumenes/mapa29n.py).
"""
import json
import pathlib
import sys

from terreno import terreno
from graficos import num, yl, barras_agrupadas

RAIZ = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'actualidad/src/resumenes'))
import mapa29n  # noqa: E402

P = lambda x: num(x) + ' %'
N = lambda x: num(x, 0)
NB = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'FA': 'Frente Amplio', 'AA': 'Adelante Andalucía', 'EMPATE': 'empate'}
COL = {'PP': 'var(--pp)', 'PSOE': 'var(--psoe)', 'VOX': 'var(--vox)', 'FA': 'var(--sumar)', 'AA': '#00843d'}
B = ['PP', 'PSOE', 'VOX', 'FA']
FECHA = '29 de noviembre de 2026'
# variables que el mapa usa y el Atlas no define; mismos valores que las piezas de actualidad
VARS = ('<style>.m29{--grid:#ebe7e8;--ui:var(--sans);--pod:#6a3d9a;--cc:#f7d417;--otros:#b7b1b4}'
        '@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .m29{--grid:#2c282e;--pod:#9a72c9;--otros:#5a5458}}'
        ':root[data-theme="dark"] .m29{--grid:#2c282e;--pod:#9a72c9;--otros:#5a5458}</style>')


def mapa(cfg, titulo, pie):
    """Figura con el mapa municipal del 29N. cfg: lo que va en D.M29 (modo, solo, cods, marca, extra, etiqueta)."""
    return (mapa29n.ESTILO + VARS + f'<figure><p class="kicker">{titulo}</p>' + mapa29n.caja('a') +
            f'<figcaption>{pie} Toca o pasa el ratón por un municipio para ver sus votos, el porcentaje de cada candidatura y el cambio desde 2023.</figcaption></figure>'
            '<script>const D={M29:{a:' + json.dumps(cfg, ensure_ascii=False, separators=(',', ':')) + '}};' + mapa29n.JS + '</script>')


def piezas4(C):
    Z = json.loads((pathlib.Path(__file__).parent / 'cifras_29n.json').read_text(encoding='utf-8'))
    out = []

    # ------------------------------------------------------------------ los Ohios: Tías
    t = Z['tias']
    es, ti, es23, ti23 = t['espana'], t['tias'], t['espana_23'], t['tias_23']
    pri = t['primero_26']
    assert ti['PP'] > es['PP'] and ti['PSOE'] > es['PSOE'] and ti['VOX'] > es['VOX'] and ti['FA'] == es['FA']   # el texto dice «más» y «lo mismo»
    can = sum(1 for x in t['siguientes'] if x['provincia'] in ('Las Palmas', 'Santa Cruz de Tenerife'))
    m50 = t['mas_50k']
    out.append(dict(
        slug='tias', serie='ohios', fecha_datos='julio de 2023 y noviembre de 2026', revisado='2026-11-30', actualizado='2026-11-30',
        titulo=f'Tías (Lanzarote) es el municipio de más de 10.000 electores que más se parece a España en las dos últimas generales: el 29N se apartó {num(t["dist"])} puntos de su voto y en 2023, {num(t["dist_23"])}',
        pregunta='¿Qué municipio vota más parecido al conjunto de España, y no solo al ganador?',
        resumen=(f'El 29N, Tías dio al PP el {P(ti["PP"])} (en España, el {P(es["PP"])}), al PSOE el {P(ti["PSOE"])} ({P(es["PSOE"])}), '
                 f'a Vox el {P(ti["VOX"])} ({P(es["VOX"])}) y al Frente Amplio el {P(ti["FA"])} ({P(es["FA"])}). '
                 f'Sumadas, sus diferencias con España en esos cuatro partidos son {num(t["dist"])} puntos. '
                 f'Solo {pri["municipio"]}, también en Canarias, se pareció más el 29N ({num(pri["dist"])}), pero en 2023 fue el {pri["puesto_23"]} de {N(t["n_10k"])}; Tías fue el {t["puesto_23"]}. '
                 f'Ningún municipio de más de 10.000 electores se ha parecido tanto a España en las dos elecciones.'),
        estado='Dato',
        cuerpo=[
            ('sub', 'Un Ohio por porcentajes, no por ganador'),
            ('dato', 'En Estados Unidos se llama Ohio al estado que vota como el país. La versión habitual en España busca el municipio que siempre vota al partido ganador, '
                     'pero acertar el ganador puede hacerse con un reparto del voto muy distinto. Esta pieza busca otra cosa: el municipio cuyo voto, partido a partido, se parece más al de España.'),
            ('dato', f'La medida es sencilla: la diferencia, en puntos, entre el porcentaje de cada partido en el municipio y en España, sumada para los cuatro que se presentan en todas las provincias: PP, PSOE, Vox y Frente Amplio. '
                     f'Las demás candidaturas (Coalición Canaria, ERC, PNV, Se Acabó la Fiesta…) y el voto en blanco quedan fuera de la cuenta: sumaron el {P(t["otros_espana"])} en España y el {P(t["otros_tias"])} en Tías, donde Coalición Canaria sacó el {P(t["cc_tias"])}.'),
            ('sub', 'Tías, el 29N'),
            ('dato', f'De los {N(t["n_10k"])} municipios de más de 10.000 electores, Tías es el segundo que menos se aparta del voto de España el 29N: {num(t["dist"])} puntos. '
                     f'El PP sacó allí {num(abs(ti["PP"] - es["PP"]))} puntos más que en España; el PSOE, {num(abs(ti["PSOE"] - es["PSOE"]))} más; Vox, {num(abs(ti["VOX"] - es["VOX"]))} más, y el Frente Amplio, lo mismo. '
                     f'Ganó el PP, como en España.'),
            ('dato', f'El primero es {pri["municipio"]} (Fuerteventura), a {num(pri["dist"])} puntos.'),
            ('sub', 'Dos elecciones seguidas'),
            ('dato', f'Lo que distingue a Tías es que no es una casualidad de una noche. En julio de 2023 se apartó {num(t["dist_23"])} puntos del voto de España y fue el {t["puesto_23"]}.º más parecido; {pri["municipio"]} fue el {pri["puesto_23"]}.º. '
                     f'Sumando las dos elecciones, Tías queda a {num(t["suma"])} puntos, y el siguiente, {t["suma_segundo"]["municipio"]}, a {num(t["suma_segundo"]["suma"])}.'),
            ('dato', f'En 2023 Tías no acertó el ganador: dio al PSOE el {P(ti23["PSOE"])} y al PP el {P(ti23["PP"])}, cuando en España ganó el PP ({P(es23["PP"])} frente a {P(es23["PSOE"])}). '
                     f'Un Ohio por ganador lo habría descartado; por porcentajes, estuvo entre los cuatro más parecidos.'),
            ('sub', 'Las grandes ciudades'),
            ('dato', f'Entre las ciudades de más de 50.000 electores, la que más se parece a España el 29N es {m50[0]["municipio"]} ({num(m50[0]["dist"])} puntos), seguida de {m50[1]["municipio"]} ({num(m50[1]["dist"])}). '
                     f'La primera de la península es {t["peninsula_50k"]["municipio"]}, a {num(t["peninsula_50k"]["dist"])}.'),
            ('patrón', f'De los diez municipios de más de 10.000 electores más parecidos a España el 29N, {can} están en Canarias.'),
            ('sub', 'En lo que no se parece'),
            ('dato', f'Tías vota como España, pero vota menos: el 29N participó el {P(t["part"])} de sus electores, frente al {P(t["part_espana"])} en el conjunto del país (sin el voto exterior).'),
        ],
        no_sabemos=[f'Por qué {can} de los diez municipios más parecidos a España están en Canarias. Que las listas canarias quiten votos a todos los partidos por igual es una explicación posible que esta pieza no puede comprobar.',
                    'Si Tías seguirá pareciéndose a España. Dos elecciones no hacen una tendencia.'],
        tabla=dict(caption='Los diez municipios de más de 10.000 electores que menos se apartan del voto de España el 29N (%)',
                   cabecera=['Municipio', 'Provincia', 'Electores', 'Distancia (puntos)', 'PP', 'PSOE', 'Vox', 'Frente Amplio'],
                   filas=[['España', '', '', '0', num(es['PP']), num(es['PSOE']), num(es['VOX']), num(es['FA'])]] +
                         [[x['municipio'], x['provincia'], N(x['censo']), num(x['dist']), num(x['PP']), num(x['PSOE']), num(x['VOX']), num(x['FA'])] for x in t['siguientes']]),
        grafico=(barras_agrupadas([(NB[k], {'España': es[k], 'Tías': ti[k]}) for k in B], [('España', 'var(--muted)'), ('Tías', 'var(--accent)')],
                                  'Voto en Tías y en España el 29N', ymax=40),
                 f'Porcentaje de PP, PSOE, Vox y Frente Amplio en Tías y en España el 29N, sobre voto válido y sin el voto exterior.'),
        mapa=mapa(dict(modo='lista', cods=Z['mapas']['tias']['cods'], marca=['35028'], extra=Z['mapas']['tias']['extra'], etiqueta='Municipios que votan como España'),
                  f'Los {t["n_menos_10"]} municipios de más de 1.000 electores que se apartan menos de 10 puntos del voto de España',
                  f'En color, el partido más votado el 29N en los {t["n_menos_10"]} municipios de más de 1.000 electores (de {N(t["n_1000"])}) cuyo voto a PP, PSOE, Vox y Frente Amplio se aparta menos de 10 puntos del de España; con borde, Tías.'),
        compara='El porcentaje de PP, PSOE, Vox y Frente Amplio en cada municipio de más de 10.000 electores, frente al de España, el 29 de noviembre de 2026 y el 23 de julio de 2023 (Sumar en 2023 en lugar del Frente Amplio). Distancia: suma de las cuatro diferencias, en puntos.',
        limites='29N: escrutinio provisional, sin el voto exterior, que se suma en el escrutinio general. Solo cuenta los cuatro partidos que se presentan en toda España. Porcentajes sobre voto válido (candidaturas más blancos).',
        csv='tias-29n.csv', fuentes=['escrutinio29n', 'interior'], lugares=['Tías'],
        faq=[('¿Qué municipio vota más parecido a España?', f'Por porcentajes, entre los de más de 10.000 electores, Tías (Lanzarote) en las dos últimas generales: el 29N se apartó {num(t["dist"])} puntos del voto de España en PP, PSOE, Vox y Frente Amplio, y en 2023, {num(t["dist_23"])}. El 29N solo {pri["municipio"]} se pareció más.')],
    ))

    # ------------------------------------------------------------------ contra su provincia: Cáceres
    c = Z['caceres']
    cap, res, cera = c['capital'], c['resto'], c['cera_2023']
    otras = [p for p in c['provincias_psoe'] if p != 'Cáceres']
    out.append(dict(
        slug='caceres', serie='contra-su-provincia', fecha_datos=FECHA, revisado='2026-11-30', actualizado='2026-11-30',
        titulo=f'El PSOE gana la provincia de Cáceres por {N(c["margen"])} votos, pero la capital vota al PP por {num(cap["PP"] - cap["PSOE"])} puntos',
        pregunta='¿Cómo gana el PSOE una provincia cuya capital vota al PP?',
        resumen=(f'El 29N, el PSOE sacó en la provincia de Cáceres {N(c["psoe"])} votos y el PP, {N(c["pp"])}: {N(c["margen"])} de diferencia en el escrutinio provisional. '
                 f'En la ciudad de Cáceres ganó el PP, con el {P(cap["PP"])} frente al {P(cap["PSOE"])}, {N(c["capital_ventaja_pp"])} votos más. '
                 f'El PSOE lo compensó en el resto de la provincia, donde ganó en {c["mun_psoe"]} de los {c["n_mun"]} municipios. '
                 f'Falta el voto exterior, que en 2023 sumó {N(cera["votos_candidaturas"])} votos en la provincia; no puede cambiar los escaños, que quedan dos y dos.'),
        estado='Dato',
        cuerpo=[
            ('sub', 'La única del interior'),
            ('dato', f'El PSOE fue la lista más votada en {c["n_provincias_psoe"]} provincias el 29N. Diez están en Cataluña, el País Vasco, Navarra, Canarias o son Melilla: {yl(otras)}. '
                     f'La otra es Cáceres, y la ganó por {N(c["margen"])} votos: el {P(c["pct_psoe"])} frente al {P(c["pct_pp"])} del PP.'),
            ('dato', f'No es nuevo. En 2023 el PSOE también ganó la provincia, por {N(c["prov_23_margen"])} votos ({N(c["prov_23"]["PSOE"])} frente a {N(c["prov_23"]["PP"])}).'),
            ('sub', 'La capital, del otro lado'),
            ('dato', f'En la ciudad de Cáceres, con {N(c["capital_censo"])} electores, el PP sacó {N(c["capital_votos"]["PP"])} votos y el PSOE, {N(c["capital_votos"]["PSOE"])}: '
                     f'el {P(cap["PP"])} frente al {P(cap["PSOE"])}. Vox se quedó en el {P(cap["VOX"])}. En 2023 el PP también ganó la capital, con el {P(c["capital_23"]["PP"])} frente al {P(c["capital_23"]["PSOE"])}.'),
            ('dato', f'En el resto de la provincia fue al revés: el PSOE sacó el {P(res["PSOE"])} y el PP, el {P(res["PP"])}, {N(c["resto_ventaja_psoe"])} votos de ventaja. '
                     f'Restados los {N(c["capital_ventaja_pp"])} que el PP le sacó en la capital, quedan los {N(c["margen"])}.'),
            ('dato', f'El PSOE ganó en {c["mun_psoe"]} de los {c["n_mun"]} municipios de la provincia; el PP, en {c["mun_pp"]}; Vox, en {c["mun_vox"]}, y en {c["mun_empate"]} empataron los dos primeros. '
                     f'En Plasencia, la segunda ciudad, ganó el PP por {N(c["plasencia_votos"]["PP"] - c["plasencia_votos"]["PSOE"])} votos ({N(c["plasencia_votos"]["PP"])} frente a {N(c["plasencia_votos"]["PSOE"])}).'),
            ('sub', 'Lo que falta por contar'),
            ('dato', f'La noche electoral no se cuentan los votos de los residentes en el extranjero (CERA): se suman en el escrutinio general. En 2023, el voto exterior de Cáceres tenía {N(cera["electores"])} electores '
                     f'y sumó {N(cera["votos_candidaturas"])} votos a candidaturas.'),
            ('dato', f'Para darle la vuelta a los {N(c["margen"])} votos con un voto exterior del mismo tamaño que en 2023, el PP tendría que sacarle al PSOE {num(c["cera_umbral"])} puntos entre esos votantes. '
                     f'En 2023, en Madrid, el voto exterior dio al PP {num(c["madrid_cera_ventaja_pct"])} puntos más que al PSOE; con esa ventaja, el PP recortaría unos {N(c["madrid_cera_recorte"])} votos en Cáceres.'),
            ('dato', f'Los escaños no dependen de esos votos. Cáceres elige cuatro diputados, y el reparto queda en dos para el PSOE y dos para el PP: a Vox le faltan {N(c["falta_vox"])} votos para el cuarto escaño, más de los que sumó todo el voto exterior en 2023.'),
        ],
        no_sabemos=['Cómo votará el voto exterior de Cáceres en 2026: Interior lo publica en el escrutinio general. Esta pieza se actualizará con el resultado definitivo.',
                    'Por qué la capital vota distinto que el resto de la provincia. Las diferencias de edad, renta y ocupación entre la ciudad y los pueblos son explicaciones habituales que esta pieza no comprueba.'],
        tabla=dict(caption='Voto en la ciudad de Cáceres, en el resto de la provincia y en Plasencia el 29N (%)',
                   cabecera=['Ámbito', 'PP', 'PSOE', 'Vox', 'Frente Amplio'],
                   filas=[['Ciudad de Cáceres', num(cap['PP']), num(cap['PSOE']), num(cap['VOX']), num(cap['FA'])],
                          ['Resto de la provincia', num(res['PP']), num(res['PSOE']), num(res['VOX']), num(res['FA'])],
                          ['Plasencia', num(c['plasencia']['PP']), num(c['plasencia']['PSOE']), num(c['plasencia']['VOX']), num(c['plasencia']['FA'])]]),
        grafico=(barras_agrupadas([('Ciudad de Cáceres', {k: cap[k] for k in ('PP', 'PSOE', 'VOX')}), ('Resto de la provincia', {k: res[k] for k in ('PP', 'PSOE', 'VOX')})],
                                  [('PP', 'var(--pp)'), ('PSOE', 'var(--psoe)'), ('VOX', 'var(--vox)')], 'Voto en la capital y en el resto de la provincia de Cáceres', ymax=50),
                 'Porcentaje de PP, PSOE y Vox en la ciudad de Cáceres y en el resto de la provincia el 29N, sobre voto válido.'),
        mapa=mapa(dict(modo='ganador', solo=['10'], geo='geo-caceres.json', marca=['10037', '10148'], extra=Z['mapas']['caceres']['extra'], etiqueta='Ganador en cada municipio de Cáceres'),
                  'Quién ganó en cada municipio de la provincia de Cáceres el 29N',
                  'Color del partido más votado en cada municipio; en gris, empate. Con borde, Cáceres y Plasencia.'),
        compara='Los votos de PP y PSOE en la provincia de Cáceres, en su capital y en el resto de municipios, el 29 de noviembre de 2026; el voto exterior de Cáceres en 2023.',
        limites='29N: escrutinio provisional, sin el voto exterior. El cálculo con el voto exterior supone que tendrá el mismo tamaño que en 2023; es una cuenta, no una previsión.',
        csv='caceres-29n.csv', fuentes=['escrutinio29n', 'interior', 'pollspain'], lugares=['Cáceres', 'Plasencia'],
        faq=[('¿Quién ganó en la provincia de Cáceres el 29N?', f'El PSOE, por {N(c["margen"])} votos en el escrutinio provisional ({N(c["psoe"])} frente a {N(c["pp"])} del PP). Los escaños quedaron dos y dos. Falta sumar el voto exterior.'),
             ('¿Quién ganó en la ciudad de Cáceres?', f'El PP, con el {P(cap["PP"])} frente al {P(cap["PSOE"])} del PSOE.')],
    ))

    # ------------------------------------------------------------------ fronteras: Trebujena y Jerez
    r = Z['trebujena']
    tr, je = r['trebujena'], r['jerez']
    vec = r['vecinos']
    out.append(dict(
        slug='trebujena-jerez', serie='fronteras', fecha_datos='1977-2026', revisado='2026-11-30', actualizado='2026-11-30',
        titulo=f'Trebujena da al PP el {P(tr["PP"])} y su vecina Jerez, el {P(je["PP"])}: los dos municipios se apartan {num(r["dis_jerez"])} puntos en el reparto del voto',
        pregunta='¿Cuánto puede cambiar el voto al cruzar el límite de un municipio?',
        resumen=(f'El 29N, Trebujena (Cádiz) dio al PSOE el {P(tr["PSOE"])}, al Frente Amplio el {P(tr["FA"])}, a Adelante Andalucía el {P(tr["AA"])} y al PP el {P(tr["PP"])}. '
                 f'En Jerez de la Frontera, con la que linda, ganó el PP con el {P(je["PP"])}, y Vox sacó el {P(je["VOX"])}, frente al {P(tr["VOX"])} de Trebujena. '
                 f'Trebujena se aparta más de 29 puntos de todos sus vecinos. La izquierda del PSOE ganó allí {r["n_izq_gana"]} de las {r["n_hist"]} generales con datos desde 1977; el 29N, por segunda vez, ganó el PSOE.'),
        estado='Dato',
        cuerpo=[
            ('sub', 'Dos votos a un lado y otro del término'),
            ('dato', f'Trebujena tiene {N(r["censo_t"])} electores y Jerez de la Frontera, {N(r["censo_j"])}. Sus términos municipales lindan. '
                     f'El 29N, Trebujena votó así: PSOE {P(tr["PSOE"])}, Frente Amplio {P(tr["FA"])}, Adelante Andalucía {P(tr["AA"])}, PP {P(tr["PP"])} y Vox {P(tr["VOX"])}. '
                     f'Jerez, así: PP {P(je["PP"])}, PSOE {P(je["PSOE"])}, Vox {P(je["VOX"])}, Adelante Andalucía {P(je["AA"])} y Frente Amplio {P(je["FA"])}.'),
            ('dato', f'Para medir cuánto se parecen dos votos, esta pieza suma las diferencias de todas las candidaturas y divide entre dos: es el porcentaje de votantes que tendría que cambiar de papeleta para que los dos municipios votaran igual. '
                     f'Entre Trebujena y Jerez sale {num(r["dis_jerez"])} puntos el 29N; en 2023, {num(r["dis_jerez_23"])}.'),
            ('sub', 'Distinta de todos sus vecinos'),
            ('dato', f'Trebujena linda con otros cuatro municipios: Sanlúcar de Barrameda, en Cádiz, y Lebrija, La Puebla del Río y Aznalcázar, en Sevilla, los dos últimos al otro lado del Guadalquivir. '
                     f'Se aparta de todos ellos más de 29 puntos: ' + ', '.join(f'{v["municipio"]}, {num(v["dis"])}' for v in vec[1:]) + '.'),
            ('dato', f'Es el {r["pp_puesto_menos"]}.º municipio de los {r["n_mun_cadiz"]} de la provincia donde menos vota al PP, y el {r["izq_puesto"]}.º donde más suman PSOE y Frente Amplio ({P(r["izq_t"])}). '
                     f'En los dos casos el primero es {r["pp_menos_primero"]["municipio"]}.'),
            ('sub', 'Medio siglo a la izquierda del PSOE'),
            ('dato', f'De las {r["n_hist"]} elecciones generales desde 1977 con datos municipales (falta 1982), la lista a la izquierda del PSOE (el PCE, después Izquierda Unida, Podemos y Sumar) ganó en Trebujena {r["n_izq_gana"]}. '
                     f'La excepción fue 2008, cuando el PSOE ganó por {r["v2008"]["PSOE"] - r["v2008"]["SUMAR"]} votos: {N(r["v2008"]["PSOE"])} frente a {N(r["v2008"]["SUMAR"])}.'),
            ('dato', f'El 29N el PSOE ganó por segunda vez. Sumar había sacado el {P(r["trebujena_23"]["FA"])} en 2023; el Frente Amplio se quedó en el {P(tr["FA"])}, y Adelante Andalucía, que en 2023 sacó allí {N(r["aa_votos_23"])} votos ({P(r["trebujena_23"]["AA"])}), subió al {P(tr["AA"])}. '
                     f'Juntas, las dos listas suman más que el PSOE.'),
            ('dato', f'Trebujena también vota más: el 29N participó el {P(r["part_t"])} de sus electores, frente al {P(r["part_j"])} en Jerez.'),
        ],
        no_sabemos=['Por qué Trebujena vota tan distinto de sus vecinos. La historia jornalera y sindical del pueblo se cita a menudo; esta pieza no tiene datos que la conecten con el voto de hoy.'],
        tabla=dict(caption='Voto en Trebujena y en los municipios con los que linda el 29N (%) y distancia con Trebujena (puntos)',
                   cabecera=['Municipio', 'Provincia', 'Electores', 'Gana', 'PP', 'PSOE', 'Vox', 'Frente Amplio', 'Adelante Andalucía', 'Distancia'],
                   filas=[['Trebujena', 'Cádiz', N(r['censo_t']), 'PSOE', num(tr['PP']), num(tr['PSOE']), num(tr['VOX']), num(tr['FA']), num(tr['AA']), '0']] +
                         [[v['municipio'], v['provincia'], N(v['electores']), NB.get(v['ganador'], v['ganador']), num(v['PP']), num(v['PSOE']), num(v['VOX']), num(v['FA']), num(v['AA']), num(v['dis'])] for v in vec]),
        grafico=(barras_agrupadas([(n, {k: d[k] for k in ('PP', 'PSOE', 'VOX', 'FA', 'AA')}) for n, d in (('Trebujena', tr), ('Jerez', je))],
                                  [(k, COL[k]) for k in ('PP', 'PSOE', 'VOX', 'FA', 'AA')], 'Voto en Trebujena y en Jerez de la Frontera el 29N', ymax=40),
                 'Porcentaje de PP, PSOE, Vox, Frente Amplio y Adelante Andalucía en Trebujena y en Jerez de la Frontera el 29N, sobre voto válido.'),
        mapa=mapa(dict(modo='lista', cods=Z['mapas']['trebujena']['cods'], marca=Z['mapas']['trebujena']['marca'], solo=['11', '41'], geo='geo-cadiz-sevilla.json', extra=Z['mapas']['trebujena']['extra'],
                       etiqueta='Trebujena y sus vecinos'),
                  'Trebujena y los cinco municipios con los que linda',
                  'En color, el partido más votado el 29N en Trebujena (con borde) y en Jerez de la Frontera, Sanlúcar de Barrameda, Lebrija, La Puebla del Río y Aznalcázar.'),
        compara='El voto de Trebujena y de los cinco municipios con los que linda el 29 de noviembre de 2026, y el de Trebujena en las generales desde 1977.',
        limites='29N: escrutinio provisional, sin el voto exterior. Los datos municipales de 1982 no están en la serie histórica. Familias de partidos: el PCE, Izquierda Unida, Podemos y Sumar se cuentan juntos como izquierda del PSOE.',
        csv='trebujena-jerez.csv', fuentes=['escrutinio29n', 'interior', 'ine_contornos'], lugares=['Trebujena', 'Jerez de la Frontera'],
        faq=[('¿Quién ganó en Trebujena el 29N?', f'El PSOE, con el {P(tr["PSOE"])}, por delante del Frente Amplio ({P(tr["FA"])}) y Adelante Andalucía ({P(tr["AA"])}). El PP sacó el {P(tr["PP"])}.')],
    ))

    return [terreno(p) for p in out]
