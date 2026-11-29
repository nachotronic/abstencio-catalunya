"""El último escaño de cada provincia el 29N (Nacho, 29-11-2026 20.57: «una pieza de el último escaño de cada provincia. De cuántos
votos les queda a cada uno»).

- 29N: el recuadro #ultimo-escano lo pinta el navegador (generales-2026/ultimo-escano.js) con el escrutinio del Worker, cada minuto:
  la pieza no lleva ninguna cifra de 2026 y no hay que regenerarla durante la noche.
- 2023: el mismo cálculo con los votos y escaños definitivos de Interior por provincia (con el voto desde el extranjero), en
  datos/congreso_2023_provincias.json. El reparto d'Hondt de aquí da los mismos escaños que Interior en las 52 (assert).
Uso, desde la raíz: python3 actualidad/src/resumenes/ultimo_escano_29n.py
"""
import json, math

from comun import BASE, RAIZ, barras, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
SLUG = 'ultimo-escano-provincia-elecciones-generales-29n'
P23 = json.load(open(RAIZ / 'actualidad/src/resumenes/datos/congreso_2023_provincias.json'))['PR']
NOMBRE = {'JxCAT - JUNTS': 'Junts', 'VOX': 'Vox', 'SUMAR': 'Sumar', 'PSC': 'PSC', 'EAJ-PNV': 'PNV', 'EH Bildu': 'EH Bildu', 'EXISTE': 'Teruel Existe',
          'B.N.G.': 'BNG', 'CCa': 'Coalición Canaria', 'U.P.N.': 'UPN', 'PSdeG-PSOE': 'PSOE', 'PSE-EE (PSOE)': 'PSOE', 'PSN-PSOE': 'PSOE', 'PSIB-PSOE': 'PSOE',
          'SY': 'Soria ¡Ya!', 'UPL': 'UPL', 'CUP-PR': 'CUP', 'ERC': 'ERC', 'PP': 'PP', 'PSOE': 'PSOE'}
COL = {'PP': 'var(--pp)', 'PSOE': 'var(--psoe)', 'PSC': 'var(--psoe)', 'Vox': 'var(--vox)', 'Sumar': 'var(--sumar)', 'ERC': 'var(--erc)', 'Junts': 'var(--junts)',
       'PNV': 'var(--pnv)', 'EH Bildu': 'var(--bildu)', 'BNG': 'var(--bng)', 'Coalición Canaria': 'var(--cc)', 'UPN': 'var(--pp)'}
nom = lambda s: NOMBRE.get(s, s)


def reparto(c, bl, el):
    """D'Hondt con barrera del 3 % del voto válido (candidaturas y blancos); empate de cocientes, la de más votos."""
    V = sum(v for _, v in c) + bl
    ok = [(s, v) for s, v in c if v > 0 and v >= 0.03 * V]
    e = {s: 0 for s, _ in ok}
    ult = None
    for _ in range(el):
        s, v = max(ok, key=lambda x: (x[1] / (e[x[0]] + 1), x[1]))
        ult = (s, v / (e[s] + 1)); e[s] += 1
    riv = None
    for s, v in c:
        if s == ult[0] or not v:
            continue
        sp = e.get(s, 0)
        need = max(math.floor(ult[1] * (sp + 1) - v) + 1, math.ceil((0.03 * V - v) / 0.97))
        if riv is None or need < riv[1]:
            riv = (s, need)
    return V, e, ult, riv


F = []
for pp, o in P23.items():
    V, e, ult, riv = reparto([(x[0], x[1]) for x in o['c']], o['bl'], o['el'])
    assert all(e.get(x[0], 0) == x[2] for x in o['c']), pp
    F.append(dict(pp=pp, n=o['n'], el=o['el'], ult=nom(ult[0]), riv=nom(riv[0]), need=riv[1], pct=riv[1] / V * 100))
F.sort(key=lambda x: x['need'])
assert len(F) == 52
MIL = [x for x in F if x['need'] < 1000]
DIEZ = [x for x in F if x['need'] < 10000]
G, C = F[0], F[1]
assert (G['n'], G['ult'], G['riv'], G['need']) == ('Girona', 'Junts', 'PP', 285), G
assert (C['n'], C['ult'], C['riv'], C['need']) == ('Cantabria', 'Vox', 'PP', 404), C
D = {'F': F[:10], 'MIL': len(MIL), 'DIEZ': len(DIEZ)}

TOP = F[:10]
filas = [(f'{x["n"]}', x['need'], COL.get(x['riv'], 'var(--otros)'), f'{n(x["need"])} ({x["riv"]} a {x["ult"]})') for x in TOP]
g23 = figura(f'En 2023, el último escaño de Girona se decidió por {n(G["need"])} votos',
             'Votos que le faltaron a la candidatura más cercana para quitar el último escaño, en las diez provincias más ajustadas de las generales de julio de 2023',
             barras(filas, max(x['need'] for x in TOP), 'Votos que faltaron para el último escaño en 2023, diez provincias', W=440, ml=150, separar=True),
             'Fuente: Ministerio del Interior, resultado definitivo de 2023 por provincia, con el voto desde el extranjero. Cálculo propio con la ley d\'Hondt y la barrera del 3 %.',
             tabla=(['Provincia', 'Último escaño', 'Más cerca de quitárselo', 'Votos que le faltaban'], [[x['n'], x['ult'], x['riv'], n(x['need'])] for x in TOP]))

CAJA = '''<div id="ultimo-escano" class="ue" aria-live="polite">
<p class="ue-estado">El último escaño de cada provincia aparece aquí en cuanto Interior dé los primeros votos del escrutinio, a partir de las 21.00.</p>
<div class="ue-cuerpo"></div>
</div>
'''
ESTILO = '''<style>
.ue{border:1px solid var(--rule);border-radius:8px;padding:.8rem 1rem;margin:1rem 0;font-family:var(--ui)}
.ue-estado{margin:0 0 .4rem;font-size:1rem}
.ue-lista{list-style:none;margin:0;padding:0}
.ue-lista li{border-top:1px solid var(--rule);padding:.5rem 0}
.ue-c{font-size:1.05rem}.ue-d{font-size:.98rem;margin-top:.15rem}.ue-m{color:var(--muted);font-size:.9rem}
.ue-p{font-weight:600;overflow-wrap:anywhere}.ue-p i{display:inline-block;width:.7em;height:.7em;border-radius:2px;margin-right:.3em;vertical-align:baseline}
</style>
'''

TITULO = 'El último escaño de cada provincia en las elecciones generales del 29N: cuántos votos faltan para que cambie de manos, en directo'
DEK = ('Con el escrutinio de Interior, provincia a provincia: quién se lleva el último diputado y cuántos votos más necesitaría el siguiente para quitárselo. '
       f'En 2023, el más ajustado fue el de Girona: al PP le faltaron {n(G["need"])} votos para quitárselo a Junts.')
cuerpo = f'''{ESTILO}<p data-tipo="contexto">En cada provincia, los escaños se reparten con la ley d'Hondt entre las candidaturas que pasan del 3 % del voto válido. El último que se asigna es el que está en juego: si la candidatura que va detrás suma unos pocos votos más, se lo queda. Aquí, las 52 circunscripciones, de la más ajustada a la menos, con el escrutinio provisional de Interior. Se actualiza solo cada minuto.</p>
{CAJA}
<p data-tipo="contexto">Mientras falte escrutar, la lista cambia con cada actualización: los votos que quedan por contar pueden mover el último escaño. El escrutinio provisional no incluye el voto de los residentes en el extranjero, que se cuenta el viernes 4 de diciembre y en 2023 cambió un escaño en Madrid. Los resultados completos, en <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">la página de resultados de las elecciones generales 2026</a>.</p>
<h2>Lo que pasó en 2023</h2>
<p data-tipo="dato">En las generales de julio de 2023, {len(MIL)} últimos escaños se decidieron por menos de 1.000 votos: en Girona, al PP le faltaron {n(G["need"])} para quitárselo a Junts, y en Cantabria, {n(C["need"])} para quitárselo a Vox. En {len(DIEZ)} de las 52 provincias, el último escaño se decidió por menos de 10.000 votos. Lo contamos, provincia a provincia, en {L("ultimo-escano-29n", "qué provincias pueden decidir el 29N")}.</p>
{g23}
<h2>Cómo se calcula</h2>
<p data-tipo="contexto">En cada provincia, los votos de cada candidatura se dividen entre 1, 2, 3… y los escaños van a los cocientes más altos. El último escaño es el del cociente más bajo que entra. Para cada candidatura que no lo tiene, calculamos cuántos votos más necesitaría para que su siguiente cociente lo supere, y si aún no llega al 3 %, cuántos le faltan para pasar la barrera. La que menos necesita es la que está más cerca de quitarlo. El cálculo supone que el resto de candidaturas no cambia sus votos.</p>
'''
preguntas = [('¿Qué es el último escaño de una provincia?',
              'El último de los diputados que se reparten en la provincia con la ley d\'Hondt: el del cociente más bajo que entra. Es el que puede cambiar de manos con menos votos.'),
             ('¿Cuál fue el último escaño más ajustado en 2023?',
              f'El de Girona: Junts se lo llevó y al PP le faltaron {n(G["need"])} votos para quitárselo. El segundo, el de Cantabria, donde al PP le faltaron {n(C["need"])} para quitárselo a Vox.')]
enlaces = f'{L("ultimo-escano-29n", "El último escaño en 2023")} · {L("escrutinio-elecciones-generales-29n", "Cómo se cuentan los votos")} · {L("sondeos-pie-de-urna-elecciones-generales-29n", "Sondeos a pie de urna")}'
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N (fichero de totales por provincia, en directo) y resultado definitivo de 2023 por provincia. '
        'Cálculo: ley d\'Hondt con la barrera del 3 % del voto válido (candidaturas y blancos); ultimo_escano_29n.py, en actualidad/src/resumenes, y generales-2026/ultimo-escano.js.')
pieza(SLUG, 'El último escaño de cada provincia', TITULO, DEK, '29 de noviembre de 2026', cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';'
              "(function(){var s=document.createElement('script');s.src='/generales-2026/ultimo-escano.js';s.defer=true;document.head.appendChild(s)})();</script>\n")
print(TITULO); print(DEK); print(len(MIL), len(DIEZ))
for x in F[:10]: print(x)
