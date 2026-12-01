"""Los escaños que se juegan el viernes 4 de diciembre con el voto exterior (Nacho, 1-12-2026 8:14: «De la 1 a la 3, con citas,
mapa, doblemente chequeado todo»).

Datos: escrutinio provisional del 29N (resultados_29n, sin el voto exterior); escaños de cada provincia en 2026
(src/voto_util.ESC_2026) y reparto D'Hondt con la barrera del 3 % (voto_util.reparto, que da los mismos diputados que Interior
en las 52 provincias: se comprueba abajo). Voto exterior de 2023: resultados por mesa de Interior, municipio 999 de cada
provincia, en el formato de pollspaindata (datos/voto_exterior_cera_provincias_2023.csv para censo y válidos; los votos por
candidatura, de raw_candidacies_poll_congress_2023_07.parquet, en la carpeta que se pasa como argumento).
Uso, desde la raíz: python3 actualidad/src/resumenes/voto_exterior_viernes_29n.py <carpeta extdata de pollspaindata>
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, RAIZ, figura, mapa_provincias, n, pares, pieza

sys.path.insert(0, str(RAIZ / 'src'))
import voto_util as V  # noqa: E402

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
SLUG = 'voto-exterior-escanos-viernes-29n'
X = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/tmp/cisw/pd/inst/extdata')
NP = R.PROV_NOMBRE
NOM = lambda k: R.nom(k)

U_DEBATE = 'https://www.eldebate.com/espana/20261130/voto-cera-cuando-cuenta-como-puede-cambiar-escanos-29n-cns_486657.html'
U_VOZ = 'https://www.vozpopuli.com/espana/politica/el-voto-exterior-decide-cuatro-escanos-a-frente-amplio-le-bastan-122-votos-para-quitarle-un-diputado-al-psoe-en-asturias.html'
U_REGION = 'https://www.laregion.es/lri/emigracion/voto-exterior-cambiar-manos-seis_1_20261201-4515349.html'
U_OVIEDO = 'https://mioviedo.com/la-batalla-por-el-septimo-diputado-de-asturias-sigue-abierta/'

# ---------------------------------------------------------------- el 29N, provincia a provincia
PR = R.PR26
NOLISTA = {'censo', 'votantes', 'blancos', 'nulos', 'candidaturas', 'validos'}
VOT = {c: {k: int(PR.at[c, k]) for k in PR.columns if k not in NOLISTA and PR.at[c, k] > 0} for c in PR.index}
VAL = {c: int(PR.at[c, 'validos']) for c in PR.index}
FILAS = {}
for c in PR.index:
    e = V.ESC_2026[c]
    esc, q = V.reparto(VOT[c], VAL[c], e)
    oficial = sorted(x[2] for x in R.W['ambitos']['PR'][c]['c'] if x[2])
    assert sorted(esc.values()) == oficial, (c, esc, oficial)   # el reparto propio da los diputados de Interior
    u = q[e - 1]
    s = next(t for t in q[e:] if t[2] != u[2])
    FILAS[c] = dict(e=e, esc=esc, ult=u[2], ult_k=u[3], sig=s[2], nuevos=V.votos_nuevos(VOT[c], VAL[c], e, s[2]))

# ---------------------------------------------------------------- el voto exterior de 2023
C23 = pd.read_csv(Path(__file__).parent / 'datos/voto_exterior_cera_provincias_2023.csv', dtype={'prov': str}).set_index('prov')
v = pd.read_parquet(X / 'raw_candidacies_poll_congress_2023_07.parquet')
ab = dict(zip(*pd.read_parquet(X / 'raw_candidacies_congress_2023_07.parquet')[['id_candidacies', 'abbrev_candidacies']].T.values))
v = v[v.cod_INE_mun == '999'].copy()
v['ab'] = v.id_candidacies.map(ab).str.upper()


def familia23(a):
    """Candidatura de 2023 -> lista de 2026 en resultados_29n (Sumar, a repartir entre el Frente Amplio y Podemos)."""
    reglas = [(r'\bPP\b|UPN', 'PP'), (r'PSOE|PSC|PSDEG|PSE-EE|PSIB|PSN', 'PSOE'), (r'VOX', 'VOX'), (r'SUMAR|COMUNS|COMPROM', 'SUMAR'),
              (r'^ERC', 'ERC'), (r'JUNTS', 'JUNTS'), (r'PNV', 'PNV'), (r'BILDU', 'BILDU'), (r'B\.?N\.?G', 'BNG'), (r'^CC|CCA', 'CC'),
              (r'TERUEL|EXISTE', 'TE'), (r'^UPL', 'UPL')]
    return next((f for r, f in reglas if re.search(r, a)), 'OTROS')


v['f'] = v.ab.map(familia23)
CERA23 = v.groupby(['cod_INE_prov', 'f']).ballots.sum().unstack(fill_value=0)
assert int(CERA23.at['33', 'PP']) == 3231 and int(CERA23.at['33', 'PSOE']) == 2762 and int(CERA23.at['33', 'VOX']) == 1161   # MiOviedo, 1-12-2026
assert int(C23.at['33', 'votantes_cera']) == 8766 and int(C23.at['33', 'censo_cera']) == 123430


def con_cera(c):
    """Los votos del 29N más los del exterior de 2023, candidatura a candidatura (Sumar 2023, repartido entre el Frente Amplio y
    Podemos según su voto del 29N en la provincia; las listas de 2023 que no se presentan en 2026, fuera). Devuelve votos y válidos."""
    w = dict(VOT[c])
    for f, x in CERA23.loc[c].items():
        x = int(x)
        if not x or f == 'OTROS':
            continue
        if f == 'SUMAR':
            dest = {k: VOT[c].get(k, 0) for k in ('FA', 'PODEMOS') if VOT[c].get(k, 0)}
            t = sum(dest.values())
            for k, y in dest.items():
                w[k] = w.get(k, 0) + round(x * y / t)
        elif f in w:
            w[f] += x
    return w, VAL[c] + int(C23.at[c, 'validos_cera'])


SIM = {}
for c in PR.index:
    w, val = con_cera(c)
    esc2 = V.reparto(w, val, FILAS[c]['e'])[0]
    esc = FILAS[c]['esc']
    SIM[c] = {k: (esc.get(k, 0), esc2.get(k, 0)) for k in set(esc) | set(esc2) if esc.get(k, 0) != esc2.get(k, 0)}
CAMBIAN = [c for c in PR.index if SIM[c]]
assert CAMBIAN == ['15'] and SIM['15'] == {'BNG': (2, 1), 'PSOE': (2, 3)}, SIM

# en juego: el aspirante necesita menos votos nuevos de los que llegaron de fuera en 2023 (válidos)
JUEGO = sorted([c for c in PR.index if FILAS[c]['nuevos'] < C23.at[c, 'validos_cera']], key=lambda c: FILAS[c]['nuevos'])
assert [NP[c] for c in JUEGO][:4] == ['Asturias', 'Almería', 'Burgos', 'La Rioja'] and len(JUEGO) == 11, [NP[c] for c in JUEGO]
CERCA_PEQ = [c for c in sorted(PR.index, key=lambda c: FILAS[c]['nuevos']) if c not in JUEGO][:2]   # Cuenca y Teruel
assert [NP[c] for c in CERCA_PEQ] == ['Cuenca', 'Teruel']
AST, ALM, COR, TEN = '33', '04', '15', '38'
F = FILAS
assert (F[AST]['ult'], F[AST]['sig'], F[AST]['nuevos']) == ('PSOE', 'FA', 122)
assert (F[ALM]['ult'], F[ALM]['sig'], F[ALM]['nuevos']) == ('VOX', 'PP', 493)
assert (F[COR]['ult'], F[COR]['sig'], F[COR]['nuevos']) == ('BNG', 'PSOE', 1619)


# cuánto se mueve la distancia en Asturias si el exterior vota como en 2023
def distancia(c, w, ult, sig):
    e = FILAS[c]['e']
    k_ult = FILAS[c]['ult_k']
    k_sig = FILAS[c]['esc'].get(sig, 0) + 1
    return w[ult] / k_ult - w[sig] / k_sig


W_AST = con_cera(AST)[0]
D0, D1 = distancia(AST, VOT[AST], 'PSOE', 'FA'), distancia(AST, W_AST, 'PSOE', 'FA')
assert 120 < D0 < 122 and 60 < D1 < D0, (D0, D1)
W_COR = con_cera(COR)[0]
DC0, DC1 = distancia(COR, VOT[COR], 'BNG', 'PSOE'), distancia(COR, W_COR, 'BNG', 'PSOE')
assert DC0 > 0 > DC1
RANGO_CERA = list(C23.censo_cera.sort_values(ascending=False).index)
assert RANGO_CERA[:3] == ['28', '08', COR], RANGO_CERA[:3]

CERA_CENSO_23 = int(C23.censo_cera.sum())
CERA_VOT_23 = int(C23.votantes_cera.sum())
assert (CERA_CENSO_23, CERA_VOT_23) == (2328260, 208431)
CERA_CENSO_26 = 2769645   # INE, nota de prensa de las generales de 2026 (9-10-2026)
CRECE = 100 * (CERA_CENSO_26 / CERA_CENSO_23 - 1)
pct = lambda a, b: 100 * a / b
PC23 = {c: {k: pct(int(CERA23.at[c, k]), int(C23.at[c, 'validos_cera'])) for k in CERA23.columns} for c in CERA23.index}
PC26 = {c: {k: pct(v_, VAL[c]) for k, v_ in VOT[c].items()} for c in PR.index}

# ---------------------------------------------------------------- gráficos
COL = R.col
g_mapa = figura(f'Las {len(JUEGO)} provincias donde el último escaño está a menos votos de los que llegaron de fuera en 2023',
                'En color, el partido que tiene el último escaño de la provincia; en gris, las demás. Pasa el dedo o el ratón por cada provincia para ver los votos y el porcentaje de cada candidatura, el cambio desde 2023 y lo que falta para el último escaño',
                '<div data-pop="prov">' + mapa_provincias({c: COL(F[c]['ult']) for c in JUEGO}, {}, 'Provincias donde el último escaño está a menos votos que el voto exterior de 2023', claves=True) + '</div>',
                'Fuente: Ministerio del Interior, escrutinio provisional del 29N (sin el voto exterior) y resultados por mesa de 2023 (voto exterior, municipio 999). Cálculo propio con la ley D\'Hondt y la barrera del 3 %.',
                leyenda=[(f'Último escaño del {NOM(k)}' if k in ('PSOE', 'PP', 'BNG') else f'Último escaño de {NOM(k)}', COL(k)) for k in ('PSOE', 'VOX', 'BNG', 'PP') if any(F[c]['ult'] == k for c in JUEGO)])
POPP = {}
for c in PR.index:
    cab = (f'<b>{NP[c]}</b><br>Último escaño: {NOM(F[c]["ult"])}. A {NOM(F[c]["sig"])} le faltan {n(F[c]["nuevos"])} votos nuevos<br>'
           f'Voto exterior de 2023: {n(int(C23.at[c, "validos_cera"]))} votos válidos')
    POPP[c] = R.pop_prov(c, cab, filas=6)
g_pares = figura('Lo que falta y lo que llegó de fuera',
                 'Votos nuevos que necesita el segundo para quitarle el último escaño al primero, frente a los votos válidos que llegaron del extranjero en 2023, en las provincias donde los primeros son menos',
                 pares([(NP[c], F[c]['nuevos'], int(C23.at[c, 'validos_cera']), COL(F[c]['sig'])) for c in JUEGO], max(int(C23.at[c, 'validos_cera']) for c in JUEGO),
                       'Votos que faltan para el último escaño y votos válidos del exterior en 2023', ['le faltan', 'exterior 2023'], ml=150),
                 'Fuente: Ministerio del Interior. Barra clara: votos nuevos que le faltan al aspirante el 29N, con todo lo demás igual. Barra oscura: votos válidos del exterior en 2023. Color: el partido que aspira al escaño.',
                 tabla=(['Provincia', 'Escaños', 'Último escaño', 'Aspirante', 'Le faltan', 'Voto exterior 2023 (válidos)', 'Censo exterior 2023'],
                        [[NP[c], str(F[c]['e']), NOM(F[c]['ult']), NOM(F[c]['sig']), n(F[c]['nuevos']), n(int(C23.at[c, 'validos_cera'])), n(int(C23.at[c, 'censo_cera']))]
                         for c in sorted(PR.index, key=lambda c: F[c]['nuevos'])]))

D = {'POP': {'prov': POPP}}

# ---------------------------------------------------------------- texto
a, al, co, te = F[AST], F[ALM], F[COR], F[TEN]
PSOE23, PP23 = V.OFICIALES['2023_07']['PSOE'], V.OFICIALES['2023_07']['PP']
assert (PSOE23, PP23) == (121, 137)
TITULO = (f'El voto exterior se cuenta el viernes: en {len(JUEGO)} provincias el último escaño está a menos votos de los que llegaron de fuera en 2023')
DEK = (f'Al Frente Amplio le faltan {n(a["nuevos"])} votos en Asturias; al PP, {n(al["nuevos"])} en Almería, y al PSOE, {n(co["nuevos"])} en A Coruña. '
       f'Si el exterior votara como en 2023, solo cambiaría A Coruña: el BNG perdería su segundo diputado y el PSOE ganaría uno.')
cuerpo = f'''<p data-tipo="dato">El reparto de los 350 escaños de la noche del 29N todavía no es definitivo. Falta el voto de los españoles que viven en el extranjero, que se cuenta en el escrutinio general. Ese día las juntas electorales provinciales «abren los sobres llegados del extranjero y suman esos votos a los de cada provincia», explica <a href="{U_DEBATE}">El Debate</a>: será el viernes 4 de diciembre y, según <a href="{U_OVIEDO}">MiOviedo</a>, debe terminar como máximo el lunes 7. Hay {n(CERA_CENSO_26)} electores en el extranjero, según el INE, un {p(CRECE)} % más que en 2023.</p>
<p data-tipo="dato">El voto exterior solo mueve un diputado donde el último escaño se decidió por pocos votos. Hemos calculado, provincia a provincia, cuántos votos nuevos necesita el segundo para quitarle el último escaño al primero, con el resto igual, y lo hemos comparado con los votos válidos que llegaron del extranjero en 2023, las primeras generales sin voto rogado. Esos votos son más que los que faltan en {len(JUEGO)} provincias.</p>
{g_mapa}
<h2>Asturias, a {n(a["nuevos"])} votos</h2>
<p data-tipo="dato">El escaño más ajustado de España es el séptimo de Asturias. El PSOE se lo llevó con su tercer cociente, {n(VOT[AST]["PSOE"])} votos entre tres, y el Frente Amplio, con {n(VOT[AST]["FA"])}, se quedó a {n(a["nuevos"])} votos de quitárselo. Pero el voto de fuera no es solo para el Frente Amplio: cada voto al PSOE cuenta un tercio en ese cociente, y cada voto al Frente Amplio, uno entero.</p>
<p data-tipo="dato">En 2023 votaron desde el extranjero {n(int(C23.at[AST, "votantes_cera"]))} de los {n(int(C23.at[AST, "censo_cera"]))} electores asturianos que viven fuera. El PP sacó {n(int(CERA23.at[AST, "PP"]))} votos, el PSOE {n(int(CERA23.at[AST, "PSOE"]))}, Vox {n(int(CERA23.at[AST, "VOX"]))} y Sumar {n(int(CERA23.at[AST, "SUMAR"]))}. Si este año votaran igual, y los votos de Sumar se repartieran entre el Frente Amplio y Podemos como el 29N, la diferencia entre los dos cocientes bajaría de {n(D0)} a {n(D1)} votos: el PSOE conservaría el escaño.</p>
<p data-tipo="contexto">El Frente Amplio, que en Asturias se llama Frente Ampliu, ha anunciado que revisará las actas por si algunas de sus papeletas se contaron como votos a Frente Obrero, que sacó {n(VOT[AST].get("FO", 0))} votos en la provincia. «La confusión entre papeletas no solo se produjo a la hora de votar, también durante el escrutinio», afirmó IU Asturias, según <a href="{U_OVIEDO}">MiOviedo</a>.</p>
<h2>Almería, Burgos y La Rioja</h2>
<p data-tipo="dato">En Almería, Vox se llevó el sexto escaño, su segundo diputado en la provincia, y el PP necesita {n(al["nuevos"])} votos más para quitárselo. En 2023 llegaron del extranjero {n(int(C23.at[ALM, "validos_cera"]))} votos válidos, y el PP sacó el {p(PC23[ALM]["PP"])} %, frente al {p(PC26[ALM]["PP"])} % que tuvo el domingo en la provincia.</p>
<p data-tipo="dato">En Burgos, el PSOE tiene el último escaño y a Vox le faltan {n(F["09"]["nuevos"])} votos; en La Rioja, el mismo duelo está a {n(F["26"]["nuevos"])} votos. En Cuenca y en Teruel, a Vox y al PP los separan {n(F["16"]["nuevos"])} y {n(F["44"]["nuevos"])} votos, pero en 2023 solo llegaron de fuera {n(int(C23.at["16", "validos_cera"]))} y {n(int(C23.at["44", "validos_cera"]))} votos válidos, menos de los que hacen falta.</p>
{g_pares}
<h2>A Coruña, el único que cambiaría</h2>
<p data-tipo="dato">Hemos sumado a los votos del 29N los que cada partido sacó en el extranjero en 2023 y hemos repartido de nuevo los escaños de las 52 provincias. Solo cambia uno: en A Coruña, el BNG pasaría de dos diputados a uno y el PSOE, de dos a tres.</p>
<p data-tipo="dato">Al PSOE le faltan {n(co["nuevos"])} votos nuevos para quitarle al BNG su segundo escaño. La diferencia entre los dos cocientes es menor, {n(DC0)} votos, pero el PSOE reparte los suyos entre tres y el BNG, entre dos. En 2023, el PSdeG-PSOE sacó en el exterior {n(int(CERA23.at[COR, "PSOE"]))} votos y el BNG, {n(int(CERA23.at[COR, "BNG"]))}; con esos votos, el PSOE pasaría a ir {n(-DC1)} votos por delante en el cociente. A Coruña tenía en 2023 {n(int(C23.at[COR, "censo_cera"]))} electores en el extranjero, más que ninguna otra provincia salvo Madrid y Barcelona.</p>
<p data-tipo="contexto">«En Galicia y Canarias el voto exterior tiene un peso enorme y, tradicionalmente, ha sido más favorable al PP que el de dentro», escribe <a href="{U_VOZ}">Vozpópuli</a>. En A Coruña el PP fue el más votado desde fuera en 2023 ({n(int(CERA23.at[COR, "PP"]))} votos), pero aquí el duelo no es con el PP: es entre el PSOE y el BNG.</p>
<p data-tipo="dato">En Santa Cruz de Tenerife, el PSOE tiene el último escaño y al PP le faltan {n(te["nuevos"])} votos; con el voto exterior de 2023, el PSOE lo conservaría. Tampoco cambiarían Valencia, Bizkaia, Alicante, León ni Madrid, donde el aspirante necesita entre {n(F["46"]["nuevos"])} y {n(F["28"]["nuevos"])} votos.</p>
<h2>Lo que pasó en 2023</h2>
<p data-tipo="contexto">En las generales de 2023 el voto exterior cambió un escaño: en Madrid, el PP ganó su decimosexto diputado y el PSOE perdió uno. «Carlos García Adanero entró en el Congreso en detrimento del socialista Javier Rodríguez Palacios», recuerda <a href="{U_REGION}">La Región</a>. Aquel cambio dejó al PSOE en {PSOE23} diputados y al PP en {PP23}.</p>
<p data-tipo="dato">Este año hay más electores fuera: {n(CERA_CENSO_26)}, frente a {n(CERA_CENSO_23)} en 2023. Si votara el mismo porcentaje que entonces, el {p(100 * CERA_VOT_23 / CERA_CENSO_23)} %, llegarían unos {n(round(CERA_CENSO_26 * CERA_VOT_23 / CERA_CENSO_23, -3))} votos, y los márgenes de esta pieza se moverían más.</p>
<p data-tipo="contexto">Esto no es una predicción: el voto exterior de 2026 puede ser muy distinto del de 2023, con un {p(CRECE)} % más de electores fuera. Lo que sí dicen los datos es dónde hay margen para que cambie algo. Lo explicamos en {L("voto-exterior-cera-loreg-29n", "cómo se vota desde el extranjero")} y en {L("ultimo-escano-provincia-elecciones-generales-29n", "el último escaño de cada provincia")}.</p>
'''
preguntas = [('¿Cuándo se cuenta el voto exterior de las generales del 29N?',
              'El viernes 4 de diciembre, en el escrutinio general de las juntas electorales provinciales, que debe terminar como máximo el lunes 7.'),
             ('¿Qué escaños puede cambiar el voto exterior?',
              f'En {len(JUEGO)} provincias el último escaño está a menos votos de los que llegaron del extranjero en 2023. El más ajustado es el de Asturias, donde al Frente Amplio le faltan {n(a["nuevos"])} votos para quitárselo al PSOE. Si el exterior votara como en 2023, solo cambiaría A Coruña, del BNG al PSOE.')]
enlaces = f'{L("ultimo-escano-provincia-elecciones-generales-29n", "El último escaño de cada provincia")} · {L("voto-exterior-cera-loreg-29n", "Votar desde el extranjero")}'
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N y resultados por mesa de 2023 (voto exterior: municipio 999 de cada provincia, vía pollspaindata); '
        'INE, censo electoral de residentes en el extranjero de 2026. Reparto D\'Hondt con la barrera del 3 % sobre voto válido. '
        'Votos nuevos: los que necesita el aspirante, sin que nadie más gane votos, para superar el cociente del último escaño. '
        'Cálculo: voto_exterior_viernes_29n.py, en actualidad/src/resumenes.')
pieza(SLUG, 'El voto exterior, el viernes', TITULO, DEK, '1 de diciembre de 2026', POP_ESTILO + cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + POP_JS + '</script>\n')
print(TITULO); print(DEK)
