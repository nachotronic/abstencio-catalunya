"""Vox, de noviembre de 2019 a 2023 y al 29N: en las cuatro comunidades donde gobierna con el PP vuelve a su porcentaje
de 2019; en el conjunto de España lo supera por poco. Crece donde era débil y retrocede en sus feudos de 2019.

Reportaje del 3-12-2026 (Nacho, 2-12 20:51: «1 y 2», sobre la propuesta «Donde gobierna con el PP, Vox solo recupera lo
que tenía en 2019; en el resto de España, lo supera»). Con controles, la diferencia entre comunidades se explica por dónde
partía Vox, no por el gobierno: el titular lo dice así.
Datos: 29N, escrutinio provisional sin voto exterior; 2023, por mesa, sin voto exterior; noviembre de 2019, % municipal
(generales-2026/data/e/2019_11.json), ponderado por votantes. Sin Santa Cruz de Tenerife (Vox no tuvo lista en 2023).
Uso, desde la raíz: python3 actualidad/src/resumenes/vox_ciclo_2019_29n.py
"""
import json

import numpy as np
import pandas as pd

import analisis29n as A
import mapa29n
import resultados_29n as R
from comun import BASE, POP_ESTILO, POP_JS, barras, esc, figura, n, pieza

L = lambda s, t: f'<a href="{BASE}actualidad/{s}/">{t}</a>'
p = lambda v: n(v, 1)
sg = A.sg
SLUG = 'vox-vuelve-2019-comunidades-29n'
ABASCAL26 = 'https://www.infobae.com/espana/agencias/2026/11/29/abascal-tras-el-escrutinio-del-29n-mision-cumplida-se-va/'
ABASCAL23 = 'https://okdiario.com/elecciones/abascal-recrimina-feijoo-que-vender-piel-del-oso-antes-cazarlo-provoca-desmovilizacion-11310889'
JURADO = 'https://www.publico.es/politica/tocado-vox-techo-electoral.html'
INFOBAE_GOB = 'https://www.infobae.com/espana/2026/07/05/cuatro-vicepresidencias-nueve-consejerias-y-puestos-clave-en-medioambiente-cultura-y-ayudas-sociales-todo-lo-que-ha-sacado-vox-de-la-maraton-electoral-de-2026/'
RUPTURA24 = 'https://www.vozpopuli.com/espana/politica/vox-rompe-5-gobiernos-autonomicos-pp.html'
MAZON24 = 'https://elespanol.com/valencia/20240712/mazon-resuelve-doce-horas-ruptura-unilateral-vox-nombra-nuevos-consellers-pp-reduce-gobierno/869913040_0.html'
MIRAS24 = 'https://elespanol.com/espana/murcia/20240715/lopez-miras-introduce-licenciados-derecho-gobierno-pasa-pagina-vox-murcia/870663017_0.html'
GOB = ['andalucia', 'aragon', 'castilla-y-leon', 'extremadura']
FUERA24 = ['comunidad-valenciana', 'murcia']
NOMC = {k: v[0] for k, v in R.CCAA.items()}

df = A.tabla_municipal(('VOX',))
df = df[df.VOX19.notna()]
df['v19'], df['v23'], df['v26'] = df.VOX19, 100 * df.VOX23 / df.val23, 100 * df.VOX / df.val
df['vs19'] = df.v26 - df.v19
df['rec'] = df.v26 - df.v23
df['perd'] = df.v19 - df.v23
df['g'] = np.where(df.ccaa.isin(GOB), 'GOB', np.where(df.ccaa.isin(FUERA24), 'F24', 'RESTO'))

ESP = A.cuota(df, 'VOX')
GR = {g: A.cuota(df[df.g == g], 'VOX') for g in ('GOB', 'F24', 'RESTO')}
G4, F2, RE = GR['GOB'], GR['F24'], GR['RESTO']
assert round(G4[0], 1) == round(G4[2], 1) == 19.0, G4
CC = {k: A.cuota(df[df.ccaa == k], 'VOX') for k in sorted(set(df.ccaa)) if k not in ('ceuta', 'melilla')}
ORD = sorted(CC, key=lambda k: -(CC[k][2] - CC[k][0]))
# comunidad a comunidad, cada una cuenta igual (3-12-2026, Nacho: «Deberíamos comparar por ccaa independientes»)
ORD23 = sorted(CC, key=lambda k: -(CC[k][2] - CC[k][1]))
SIT = {k: 'gob' if k in GOB else 'f24' if k in FUERA24 else 'no' for k in CC}
SIT_TXT = {'gob': 'Gobierna desde 2026', 'f24': 'Gobernó hasta 2024', 'no': 'No'}
SIT_TXT.update({k: 'Gobernó 2023-24 y gobierna' for k in ('aragon', 'extremadura')})
SIT_TXT['castilla-y-leon'] = 'Gobernó 2022-24 y gobierna'
SIT_TXT['andalucia'] = 'Gobierna desde 2026'
sit = lambda k: SIT_TXT.get(k, SIT_TXT[SIT[k]])
MED23 = {g: float(np.mean([CC[k][2] - CC[k][1] for k in CC if SIT[k] == g])) for g in ('gob', 'f24', 'no')}
MED19 = {g: float(np.mean([CC[k][2] - CC[k][0] for k in CC if SIT[k] == g])) for g in ('gob', 'f24', 'no')}
PUESTOS = [ORD23.index(k) + 1 for k in GOB]
PUESTO = {k: ORD23.index(k) + 1 for k in GOB}
N_CC = len(CC)
N_NO = sum(SIT[k] == 'no' for k in CC)
TOP23 = ORD23[:3]
D19_GOB = {k: CC[k][2] - CC[k][0] for k in GOB}
G_MIN, G_MAX = min(GOB, key=lambda k: CC[k][2]), max(GOB, key=lambda k: CC[k][2])
assert not set(TOP23) & set(GOB) and abs(MED23['gob'] - MED23['no']) < 0.5 and abs(MED23['gob'] - MED23['f24']) < 0.5, (TOP23, MED23)
assert min(D19_GOB.values()) < -0.05 and max(D19_GOB.values()) > 1, D19_GOB
SUBEN = [k for k in ORD if CC[k][2] - CC[k][0] >= 0.05]
BAJAN = [k for k in ORD if CC[k][2] - CC[k][0] <= -0.05]
# quintos de electores según el % de Vox en 2019
q = df.sort_values('v19')
q['q'] = np.minimum((q.el.cumsum() / q.el.sum() * 5).astype(int), 4)
QU = {i: A.cuota(x, 'VOX') + (float(x.v19.min()), float(x.v19.max()), len(x)) for i, x in q.groupby('q')}
Q_DEB = QU[0][2] - QU[0][0]; Q_FUE = QU[4][2] - QU[4][0]
assert Q_DEB > 2 and Q_FUE < -1 and QU[1][2] - QU[1][0] > 2 and abs(QU[2][2] - QU[2][0]) < 0.5 and abs(QU[3][2] - QU[3][0]) < 0.5
assert ORD[1] == 'canarias' and BAJAN[-2:] == ['madrid', 'murcia'] and not set(ORD[:3]) & set(GOB)
# municipios por encima de su 2019
N_MUN = len(df); N_SUPERA = int((df.vs19 > 0).sum()); PCT_EL_SUPERA = 100 * df.el[df.vs19 > 0].sum() / df.el.sum()
# regresiones (municipios de 1.000 electores o más con datos de renta)
d = df[df.el >= 1000].dropna(subset=['renta_uc', 'est'])
R0 = A.reg(d, y='vs19', treat=('GOB', 'F24'))
R1 = A.reg(d, y='vs19', ctrl=('v19',), treat=('GOB', 'F24'))
R2 = A.reg(d, y='vs19', ctrl=('v19', 'est', 'lr', 'le'), treat=('GOB', 'F24'))
RS = A.reg(d, y='vs19', ctrl=('v19', 'est', 'lr', 'le'), fe='prov')
B19 = RS['v19'][0]          # cuánto menos sube (frente a 2019) por cada punto más que tuviera en 2019
EST = RS['est'][0]
REC = A.reg(d, y='rec', ctrl=('perd',))
B_PERD = REC['perd'][0]
N_REG = R2['N']
for k in ('GOB', 'F24'):
    lo, hi = A.ic(R2, k)
    assert lo < 0 < hi, (k, R2[k])
assert B19 < 0 and A.ic(RS, 'v19')[1] < 0

# ---------------------------------------------------------------- gráficos
def ciclo(series, etiqueta, W=420, H=260, lo=8, hi=24):
    """Pendientes: % de Vox en 2019, 2023 y el 29N por grupo. series = [(nombre, (a, b, c), color, guion)]."""
    xs = [70, 210, 350]
    y = lambda v: 16 + (hi - v) / (hi - lo) * (H - 50)
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(etiqueta)}">']
    for t in range(lo, hi + 1, 4):
        o.append(f'<line x1="40" x2="{W - 10}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="var(--grid)"/><text x="34" y="{y(t) + 4:.1f}" text-anchor="end" font-size="11">{t} %</text>')
    for x, et in zip(xs, ('Nov. 2019', 'Jul. 2023', '29N 2026')):
        o.append(f'<text x="{x}" y="{H - 8}" text-anchor="middle" class="lab" font-size="12">{et}</text>')
    for nom, vs, col, guion in series:
        pts = ' '.join(f'{x},{y(v):.1f}' for x, v in zip(xs, vs))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3"{" stroke-dasharray=\"5 4\"" if guion else ""}/>')
        for x, v in zip(xs, vs):
            o.append(f'<circle cx="{x}" cy="{y(v):.1f}" r="4" fill="{col}"><title>{esc(nom)}: {p(v)} %</title></circle>')
        o.append(f'<text x="{xs[2] + 8}" y="{y(vs[2]) + 4:.1f}" font-size="11">{p(vs[2])}</text><text x="{xs[0] - 8}" y="{y(vs[0]) + 4:.1f}" font-size="11" text-anchor="end">{p(vs[0])}</text>')
    o.append('</svg>')
    return ''.join(o)


SER = [('Las cuatro con gobierno PP-Vox', G4, 'var(--vox)', False), ('Valencia y Murcia (salió en 2024)', F2, 'color-mix(in srgb,var(--vox) 50%,var(--bg))', False),
       ('Resto de España', RE, 'var(--otros)', False), ('Media de España', ESP, 'var(--fg)', True)]
g_ciclo = figura(f'En el conjunto de las cuatro comunidades donde gobierna con el PP, Vox vuelve a su {p(G4[0])} % de 2019',
                 'Voto a Vox en las generales de noviembre de 2019, julio de 2023 y el 29N, en % de los votos válidos',
                 ciclo(SER, 'Voto a Vox en 2019, 2023 y el 29N por grupo de comunidades'),
                 'Fuente: Ministerio del Interior, sin voto exterior. Las cuatro: Andalucía, Aragón, Castilla y León y Extremadura. Sin Santa Cruz de Tenerife, donde Vox no se presentó en 2023. Cálculo propio.',
                 leyenda=[(s[0], s[2]) for s in SER],
                 tabla=(['Grupo', 'Nov. 2019', 'Jul. 2023', '29N', 'Desde 2019'], [[s[0], p(s[1][0]) + ' %', p(s[1][1]) + ' %', p(s[1][2]) + ' %', sg(s[1][2] - s[1][0])] for s in SER]))
g_cc = figura(f'Vox supera su 2019 en {len(SUBEN)} comunidades y no llega en {len(BAJAN)}',
              'Diferencia entre el voto a Vox el 29N y en noviembre de 2019, en puntos; en gris, donde queda por debajo. Con (*), las cuatro con gobierno PP-Vox',
              barras([(NOMC[k] + (' *' if k in GOB else '') + (' (Las Palmas)' if k == 'canarias' else ''), abs(CC[k][2] - CC[k][0]), 'var(--vox)' if CC[k][2] >= CC[k][0] else 'var(--otros)', sg(CC[k][2] - CC[k][0])) for k in ORD],
                     max(abs(CC[k][2] - CC[k][0]) for k in ORD) * 1.2, 'Diferencia de Vox entre el 29N y 2019 por comunidad', W=420, ml=150, alto=22),
              'Fuente: Ministerio del Interior, sin voto exterior. Barras en valor absoluto. Canarias, solo Las Palmas. Sin Ceuta ni Melilla, donde Vox baja más de nueve puntos. Cálculo propio.',
              tabla=(['Comunidad', 'Nov. 2019', 'Jul. 2023', '29N', 'Desde 2019'], [[NOMC[k] + (' *' if k in GOB else ''), p(CC[k][0]) + ' %', p(CC[k][1]) + ' %', p(CC[k][2]) + ' %', sg(CC[k][2] - CC[k][0])] for k in ORD]))
COL_SIT = {'gob': 'var(--vox)', 'f24': 'color-mix(in srgb,var(--vox) 50%,var(--bg))', 'no': 'var(--otros)'}
g_cc23 = figura('Comunidad a comunidad, Vox sube lo mismo donde gobierna que donde no',
                'Cambio del voto a Vox entre las generales de 2023 y el 29N, en puntos sobre los votos válidos, en cada comunidad',
                barras([(NOMC[k] + (' (Las Palmas)' if k == 'canarias' else ''), CC[k][2] - CC[k][1], COL_SIT[SIT[k]], sg(CC[k][2] - CC[k][1])) for k in ORD23],
                       max(CC[k][2] - CC[k][1] for k in ORD23) * 1.15, 'Cambio de Vox entre 2023 y el 29N por comunidad', W=420, ml=150, alto=22),
                'Fuente: Ministerio del Interior, sin voto exterior. Canarias, solo Las Palmas: Vox no se presentó en Santa Cruz de Tenerife en 2023. Sin Ceuta ni Melilla, donde Vox baja. Cálculo propio.',
                leyenda=[('Gobierna con el PP', COL_SIT['gob']), ('Gobernó hasta 2024', COL_SIT['f24']), ('No ha gobernado', COL_SIT['no'])],
                tabla=(['Comunidad', 'Gobierno con el PP', 'Nov. 2019', 'Jul. 2023', '29N', 'Desde 2023', 'Desde 2019'],
                       [[NOMC[k] + (' (Las Palmas)' if k == 'canarias' else ''), sit(k), p(CC[k][0]) + ' %', p(CC[k][1]) + ' %', p(CC[k][2]) + ' %',
                         sg(CC[k][2] - CC[k][1]), sg(CC[k][2] - CC[k][0])] for k in ORD23]))
NQ = ['El quinto donde era más débil', 'Segundo quinto', 'Tercer quinto', 'Cuarto quinto', 'El quinto donde era más fuerte']
g_q = figura('Crece donde era débil; retrocede donde era fuerte',
             'España, en cinco grupos con el mismo número de electores según el voto a Vox en 2019. Diferencia entre el 29N y 2019, en puntos; en gris, donde baja',
             barras([(NQ[i], abs(QU[i][2] - QU[i][0]), 'var(--vox)' if QU[i][2] >= QU[i][0] else 'var(--otros)', sg(QU[i][2] - QU[i][0])) for i in range(5)], 3.6, 'Cambio de Vox desde 2019 según su fuerza en 2019', W=420, ml=190),
             'Fuente: Ministerio del Interior, sin voto exterior. Cada grupo reúne una quinta parte de los electores. Barras en valor absoluto. Cálculo propio.',
             tabla=(['Grupo', 'Vox en 2019 (municipios)', 'Nov. 2019', 'Jul. 2023', '29N', 'Desde 2019'],
                    [[NQ[i], f'{p(QU[i][3])} a {p(QU[i][4])} %', p(QU[i][0]) + ' %', p(QU[i][1]) + ' %', p(QU[i][2]) + ' %', sg(QU[i][2] - QU[i][0])] for i in range(5)]))
g_int = figura('Lo que separa a las comunidades de Vox es de dónde partía',
               'Cuántos puntos más (o menos) se aleja Vox de su 2019 en cada grupo de comunidades frente al resto. El punto es la estimación; la raya, el margen del 95 %',
               A.intervalos([('Gobierno PP-Vox, sin ajustar', *R0['GOB'], 'a'), ('… con su voto de 2019', *R1['GOB'], 'a'), ('… y estudios, renta y tamaño', *R2['GOB'], 'a'),
                             ('Valencia y Murcia, sin ajustar', *R0['F24'], 'b'), ('… con su voto de 2019', *R1['F24'], 'b'), ('… y estudios, renta y tamaño', *R2['F24'], 'b')],
                            'Diferencia frente al resto de España', lo=-3, hi=3),
               f'Regresión por municipio (los {n(N_REG)} de 1.000 electores o más), ponderada por electores, con errores agrupados por provincia. Fuente: Interior e INE. Cálculo propio.')
# mapa municipal: diferencia con 2019
TR = [0.5, 2, 4, 6]
VAR = ['var(--d0)', 'var(--d1)', 'var(--d2)', 'var(--d3)', 'var(--d4)']
COLM, EXTRA = {}, {}
for c, r in df.iterrows():
    v = r.vs19
    COLM[c] = ('var(--dn)' if v <= -0.5 else 'var(--d0)') if v < 0.5 else VAR[min(4, sum(v >= t for t in TR))]
    if r.el >= 5000:
        EXTRA[c] = f'Vox: {p(r.v19)} % en 2019, {p(r.v23)} % en 2023, {p(r.v26)} % el 29N ({sg(r.vs19)} desde 2019)'
COLM.update({c: 'var(--grid)' for c in R.M26.index if c.startswith('38')})
ESTILO_M = ('<style>[data-m29="v19"]{--d0:#d9d9d9;--d1:color-mix(in srgb,var(--vox) 30%,var(--bg));--d2:color-mix(in srgb,var(--vox) 55%,var(--bg));'
            '--d3:color-mix(in srgb,var(--vox) 80%,var(--bg));--d4:var(--vox);--dn:#6b6b6b}</style>')
D = {'M29': {'v19': {'modo': 'ganador', 'colores': COLM, 'extra': EXTRA, 'etiqueta': 'Vox el 29N frente a noviembre de 2019, por municipio'}}}
g_mapa = figura(f'Vox supera su 2019 en {n(N_SUPERA)} de {n(N_MUN)} municipios',
                'Diferencia entre el voto a Vox el 29N y en noviembre de 2019, en puntos. Pasa el dedo o el ratón para ver los votos y el porcentaje de cada candidatura',
                mapa29n.caja('v19'),
                'Fuente: Ministerio del Interior, sin voto exterior. Tramos: hasta 0,5 puntos arriba o abajo (gris claro), 2, 4, 6 y más; en gris oscuro, donde baja más de medio punto. En gris de fondo, Santa Cruz de Tenerife, sin comparación con 2023. En los municipios de 5.000 electores o más, la ventana da el voto a Vox en las tres elecciones. Cálculo propio.',
                leyenda=[('Sube desde 2019 (más oscuro, más)', 'var(--vox)'), ('Baja', '#6b6b6b'), ('Casi igual', '#d9d9d9')])

# ---------------------------------------------------------------- texto
AN, MU, MA, CLM = CC['andalucia'], CC['murcia'], CC['madrid'], CC['castilla-la-mancha']
top3 = SUBEN[:3]
cuerpo = f'''
<p data-tipo="dato">En las cuatro comunidades donde gobierna con el PP, Andalucía, Aragón, Castilla y León y Extremadura, Vox sacó el 29N, sumadas, el {p(G4[2])} % de los votos válidos. Es el mismo porcentaje que sumaban en las generales de noviembre de 2019, el {p(G4[0])} %, después de caer al {p(G4[1])} % en 2023. Por separado, ninguna repite exactamente su 2019: {NOMC[max(GOB, key=D19_GOB.get)]} lo supera en {p(max(D19_GOB.values()))} puntos y {NOMC[min(GOB, key=D19_GOB.get)]} queda {p(-min(D19_GOB.values()))} por debajo. En España, sin Santa Cruz de Tenerife, pasó del {p(ESP[0])} % de 2019 al {p(ESP[1])} % de 2023 y al {p(ESP[2])} % del 29N: algo por encima de su 2019.</p>
<p data-tipo="patron">La diferencia no la marca el gobierno sino el punto de partida. Vox crece sobre su 2019 donde era débil y se queda por debajo donde era más fuerte, gobierne o no: en la quinta parte de España donde menos votos tenía en 2019 sube {p(Q_DEB)} puntos; en la quinta parte donde más tenía, baja {p(-Q_FUE)}. Comparando municipios con el mismo voto a Vox en 2019, la misma renta, los mismos estudios y el mismo tamaño, las comunidades con gobierno PP-Vox no se distinguen del resto.</p>
<div class="resumen"><b>En corto</b><ul>
<li>Vox en las cuatro comunidades PP-Vox, sumadas: {p(G4[0])} % en 2019, {p(G4[1])} % en 2023, {p(G4[2])} % el 29N.</li>
<li>En la C. Valenciana y Murcia, que dejó en 2024: {p(F2[0])} %, {p(F2[1])} % y {p(F2[2])} %. En el resto: {p(RE[0])} %, {p(RE[1])} % y {p(RE[2])} %.</li>
<li>Contando cada comunidad por igual, Vox sube desde 2023 {p(MED23["gob"])} puntos de media en las cuatro donde gobierna, {p(MED23["f24"])} en las dos que dejó en 2024 y {p(MED23["no"])} en las {N_NO} donde no ha gobernado.</li>
<li>Supera su 2019 en {len(SUBEN)} comunidades; las que más, {", ".join(NOMC[k] for k in top3[:-1])} y {NOMC[top3[-1]]}. Queda por debajo en {", ".join(NOMC[k] for k in BAJAN[:-1])} y {NOMC[BAJAN[-1]]}.</li>
<li>Por cada punto más que tenía en 2019, un municipio se queda {n(abs(B19) * 10, 1)} décimas más lejos de aquel resultado, con la misma renta, estudios y tamaño.</li>
</ul></div>
{g_ciclo}
<h2>Tres elecciones, un vaivén</h2>
<p data-tipo="contexto">Noviembre de 2019 fue el mejor resultado de Vox en unas generales hasta el 29N: 52 diputados y el 15,1 % de los votos con el voto exterior. En julio de 2023 bajó a 33. Santiago Abascal culpó aquella noche a unas encuestas «que han llevado a vender la piel del oso antes de cazarlo, que han tenido una clara consecuencia: la desmovilización», según <a href="{ABASCAL23}">OKDiario</a> (24-7-2023). El 29N, tras sumar con el PP la mayoría absoluta, lo celebró ante la sede de la calle Bambú: «¡Misión cumplida: se va, se va, se va, se va porque le hemos echado todos juntos, ya es el pasado!», recogió <a href="{ABASCAL26}">Infobae</a>.</p>
<p data-tipo="dato">Entre una y otra elección, Vox entró y salió de los gobiernos autonómicos. Gobernó con el PP en Castilla y León desde 2022 y en Aragón, Extremadura, la Comunitat Valenciana y la Región de Murcia desde 2023. El 11 de julio de 2024 rompió a la vez los cinco gobiernos, según <a href="{RUPTURA24}">Vozpópuli</a>, y el PP siguió gobernando en solitario (<a href="{MAZON24}">Valencia</a>, <a href="{MIRAS24}">Murcia</a>). Tras las autonómicas de 2025 y 2026 entró en los gobiernos de Andalucía, Aragón, Castilla y León y Extremadura, según <a href="{INFOBAE_GOB}">Infobae</a>. En las cuatro, sumadas, el 29N quedó en el {p(G4[2])} %, frente al {p(G4[0])} % de 2019. En la Comunitat Valenciana y Murcia, de cuyos gobiernos salió, pasó del {p(F2[0])} % al {p(F2[2])} %. En el resto de España, del {p(RE[0])} % al {p(RE[2])} %.</p>
<h2>Comunidad a comunidad</h2>
<p data-tipo="dato">Donde más se aleja Vox de su resultado de 2019 es en {NOMC[ORD[0]]} ({sg(CC[ORD[0]][2] - CC[ORD[0]][0])} puntos), {NOMC[ORD[1]]} ({sg(CC[ORD[1]][2] - CC[ORD[1]][0])}, solo Las Palmas) y {NOMC[ORD[2]]} ({sg(CC[ORD[2]][2] - CC[ORD[2]][0])}). En ninguna de las tres gobierna. Donde más lejos queda de su 2019 es en la Región de Murcia ({sg(MU[2] - MU[0])}), su comunidad más fuerte, donde pasó del {p(MU[0])} % al {p(MU[2])} %, y en Madrid ({sg(MA[2] - MA[0])}). En Andalucía, la mayor de las cuatro con gobierno PP-Vox, saca el {p(AN[2])} %, frente al {p(AN[0])} % de 2019.</p>
{g_cc}
<p data-tipo="patron">Las comunidades donde Vox sube sobre 2019 tienen algo en común: allí era débil. Cataluña pasa del {p(CC["cataluna"][0])} % al {p(CC["cataluna"][2])} %; La Rioja, del {p(CC["la-rioja"][0])} % al {p(CC["la-rioja"][2])} %. Las que se quedan por debajo eran sus feudos: Murcia, Castilla-La Mancha ({p(CLM[0])} % en 2019) y Madrid ({p(MA[0])} %).</p>
<p data-tipo="dato">Si se mira cuánto sube Vox desde 2023 en cada comunidad, contando cada una por igual, las cuatro donde gobierna con el PP quedan en los puestos {", ".join(str(x) for x in sorted(PUESTOS)[:-1])} y {sorted(PUESTOS)[-1]} de {N_CC}. En ellas, Vox sube de media {p(MED23["gob"])} puntos; {p(MED23["f24"])} en la Comunitat Valenciana y Murcia, que dejó en 2024, y {p(MED23["no"])} en las {N_NO} donde no ha gobernado. Las tres mayores subidas, {NOMC[TOP23[0]]} ({sg(CC[TOP23[0]][2] - CC[TOP23[0]][1])}), {NOMC[TOP23[1]]} ({sg(CC[TOP23[1]][2] - CC[TOP23[1]][1])}) y {NOMC[TOP23[2]]} ({sg(CC[TOP23[2]][2] - CC[TOP23[2]][1])}), son de comunidades donde no gobierna. Frente a 2019, en cambio, las cuatro quedan de media en {sg(MED19["gob"])} y las {N_NO} donde no ha gobernado, en {sg(MED19["no"])}, una diferencia que encaja con el punto de partida: en 2019, Vox era más fuerte en las cuatro, como se ve más abajo.</p>
{g_cc23}
<h2>Crece donde era débil</h2>
<p data-tipo="patron">Pasa lo mismo municipio a municipio. Si se reparte España en cinco grupos con el mismo número de electores, según el voto a Vox en 2019, en los dos más débiles Vox sube unos {p(Q_DEB)} puntos sobre aquel resultado; en el del medio y en el cuarto se queda casi igual; en el más fuerte, donde sacaba entre el {p(QU[4][3])} % y el {p(QU[4][4])} %, baja {p(-Q_FUE)}.</p>
{g_q}
<p data-tipo="patron">Con la misma renta, los mismos estudios y el mismo tamaño, y dentro de cada provincia, cada punto que Vox tenía en 2019 va con {n(abs(B19), 2)} puntos menos de subida sobre aquel resultado. Los estudios también cuentan: cada diez puntos más de población con estudios superiores van con {p(abs(EST) * 10)} puntos menos, como {L("vox-renta-estudios-29n", "ya vimos sección a sección")}. Lo que no cuenta es cuánto perdió en 2023: un municipio que cayó un punto más entonces solo recupera {n(B_PERD * 100, 0)} centésimas más ahora.</p>
{g_mapa}
<h2>¿Y el gobierno?</h2>
<p data-tipo="patron">Sin ajustar nada, municipio a municipio, lo que Vox avanza sobre su 2019 es {p(abs(R0["GOB"][0]))} puntos menor en las comunidades PP-Vox que en el resto. Pero esas comunidades eran de las más fuertes para Vox en 2019. Al comparar con municipios que le daban el mismo voto entonces, con la misma renta, estudios y tamaño, la diferencia es de {sg(R2["GOB"][0])} puntos, con un margen de {sg(A.ic(R2, "GOB")[0])} a {sg(A.ic(R2, "GOB")[1])}. En la C. Valenciana y Murcia, {sg(R2["F24"][0])}. Ni premio ni castigo medible, como en {L("vox-gobierna-ayuntamientos-29n", "los ayuntamientos que comparte con el PP")}.</p>
{g_int}
<p data-tipo="contexto">En 2022, cuando se discutía si Vox había tocado techo, el politólogo Ignacio Jurado (Universidad Carlos III) calculaba que «alrededor del 15% es su resultado natural» (<a href="{JURADO}">Público</a>). El 29N sacó el 16,1 % en toda España.</p>
<h2>Lo que no se puede decir</h2>
<p data-tipo="patron">Son datos por municipio, no por persona: no dicen si los votantes de Vox de 2019 son los mismos del 29N. Parte de la subida en los municipios donde era débil puede ser simple vuelta a la media. Y con cuatro comunidades con gobierno PP-Vox, formadas meses antes del 29N, no se puede separar del todo el efecto de gobernar del de la región. Los porcentajes de 2019 salen de los datos por municipio de Interior, con tres decimales, sin voto exterior.</p>
'''
preguntas = [
    ('¿Ha superado Vox su resultado de 2019?', f'En España, sin Santa Cruz de Tenerife y sin voto exterior, sí, por poco: {p(ESP[2])} % el 29N frente a {p(ESP[0])} % en noviembre de 2019. En las cuatro comunidades donde gobierna con el PP, sumadas, se queda igual: {p(G4[2])} %; por separado, va de {sg(min(D19_GOB.values()))} a {sg(max(D19_GOB.values()))} puntos.'),
    ('¿Dónde crece más Vox desde 2019?', f'Donde era débil: {NOMC[ORD[0]]}, Canarias (Las Palmas) y {NOMC[ORD[2]]}. Queda por debajo de 2019 en sus feudos, como Murcia y Madrid.'),
    ('¿Le ha ayudado gobernar con el PP?', f'No de forma medible: con los mismos controles, la diferencia de las comunidades PP-Vox es de {sg(R2["GOB"][0])} puntos, dentro del margen de error.'),
]
enlaces = (f'{L("vox-gobierna-ayuntamientos-29n", "Vox no sube más donde gobierna")} · {L("ccaa-gobierno-pp-vox-voto-elecciones-generales-29n", "Las comunidades de PP y Vox, el 29N")} · '
           f'{L("de-donde-salen-votos-vox-29n", "De dónde salen los votos de Vox")}')
foot = ('Datos: Ministerio del Interior, escrutinio provisional del 29N, resultados por mesa de 2023 y por municipio de noviembre de 2019, sin voto exterior; '
        'INE (renta del Atlas de Renta, estudios superiores del Censo 2021). Sin Santa Cruz de Tenerife. Grupos: votos sumados entre válidos sumados; 2019, '
        'porcentaje municipal ponderado por votantes. Regresiones: MCO ponderado por electores, municipios de 1.000 electores o más, errores agrupados por provincia. '
        'Script: actualidad/src/resumenes/vox_ciclo_2019_29n.py.')
TITULO = f'Vox vuelve a su {p(G4[0])} % de 2019 donde gobierna con el PP: el 29N crece donde era débil, no donde gobierna'
DEK = (f'En el conjunto de las cuatro comunidades PP-Vox pasa del {p(G4[0])} % de 2019 al {p(G4[1])} % de 2023 y vuelve al {p(G4[2])} %, aunque cada una por su lado. En el resto de España supera su 2019, '
       f'pero porque allí partía de más abajo: en sus feudos de entonces, como Murcia y Madrid, no llega.')
datos_js = '<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=float) + ';' + mapa29n.JS + POP_JS + '</script>\n'
pieza(SLUG, 'Vox, de 2019 al 29N', TITULO, DEK, '2 de diciembre de 2026', mapa29n.ESTILO + POP_ESTILO + ESTILO_M + cuerpo, preguntas, enlaces, foot, scripts=datos_js)
print(TITULO); print(DEK)
print('G4', G4, 'F2', F2, 'RE', RE, 'ESP', ESP); print('ORD', [(k, round(CC[k][2] - CC[k][0], 1)) for k in ORD])
print('QU', {i: tuple(round(v, 1) for v in QU[i][:5]) for i in QU}); print('R0', R0['GOB'], R0['F24'], 'R2', R2['GOB'], R2['F24'], 'B19', B19, 'EST', EST, 'BPERD', B_PERD, N_SUPERA, N_MUN, PCT_EL_SUPERA)
