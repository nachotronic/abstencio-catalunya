"""Participación a las 14.00 y a las 18.00 del 29N, frente a las mismas horas de las elecciones generales desde 2004, y lo que
votaron en 2023 los sitios donde se vota más o menos que entonces (pieza del 29-11-2026, tras el avance de las 14.00;
se actualiza con el de las 18.00).

- Historia: avances de participación de las 14.00 y las 18.00 por municipio, 2004-2023, de data/censo/avances_participacion.csv
  (src/avances_participacion.py, a partir de los ficheros del Ministerio del Interior). Electores residentes en España, sin voto
  exterior. Los avances solo cuentan a quienes votan en la mesa: el voto por correo se suma al final. En Canarias, el primer
  avance es a las 13.00, hora de las islas.
- 29N: datos de Interior que guarda el Worker de la noche electoral (resultados.json: avances.es, avances.pr y avmun, el avance
  por municipio, que solo trae antes de empezar el escrutinio), copiados en datos/avances_29n.json con --capturar justo después
  de cada avance. Sin ese fichero, la pieza sale solo con la historia (para preparar el texto).
- Voto de 2023 por municipio: generales-2026/descargas/municipios.csv, sobre el voto a todas las candidaturas.
Uso, desde la raíz: python3 actualidad/src/resumenes/participacion_avances_29n.py [--capturar]
"""
import json
import sys
import urllib.request
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from comun import BASE, RAIZ, esc, figura, n, barras, mapa_provincias, pieza
from participacion_territorios import CCAA, slug_de

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
p = lambda v: n(v, 1)
s1 = lambda v: '0,0' if round(v, 1) == 0 else f'{v:+.1f}'.replace('.', ',').replace('-', '−')
SLUG = 'participacion-elecciones-generales-2026'
DATOS26 = RAIZ / 'actualidad/src/resumenes/datos/avances_29n.json'
WORKER = json.load(open(RAIZ / 'generales-2026/data/meta.json'))['directo']['url']

if '--capturar' in sys.argv:
    def abre(u):   # Cloudflare responde 403 al User-Agent por defecto de urllib
        return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'curl/8'}), timeout=60)
    with abre(WORKER) as r:
        w = json.load(r)
    av = w.get('avances') or {}
    assert av.get('es') and av['es'][0] is not None, 'Interior aún no ha dado el primer avance'
    assert w.get('avmun'), 'sin avance por municipio: o no ha llegado o ya ha empezado el escrutinio'
    out = {'capturado': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'actualizado': w.get('actualizado'),
           'es': av['es'], 'pr': av['pr'], 'mesas': av.get('mesas'), 'avmun': w['avmun'],
           'censo': {c: v[0] for c, v in w['mun'].items()}}
    viejo = json.load(open(DATOS26)) if DATOS26.exists() else {}
    if viejo.get('es') and viejo['es'][1] is not None and out['es'][1] is None:
        sys.exit('El fichero guardado ya tiene el avance de las 18.00 y el Worker no: no se sobrescribe')
    DATOS26.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('guardado', DATOS26, out['es'], len(out['avmun']), 'municipios')
    # Avance por sección (el Worker suma las mesas: {cod10: [[censo, votantes] del 1.er avance, [lo mismo] del 2.º]})
    filas = []
    for pp in sorted(av['pr']):
        try:
            with abre(WORKER.replace('resultados.json', f'secciones/{pp}.json')) as r:
                sc = json.load(r).get('av') or {}
        except Exception as e:   # noqa: BLE001
            print('sin secciones', pp, e); continue
        filas += [(k, v[0][0], v[0][1], v[1][0], v[1][1]) for k, v in sc.items()]
    if filas:
        pd.DataFrame(filas, columns=['sec', 'c1', 'v1', 'c2', 'v2']).to_csv(DATOS26.with_name('avances_secc_29n.csv.gz'), index=False)
        print('secciones', len(filas))
    sys.exit()

# ---------- Historia nacional ----------
AV = pd.read_csv(RAIZ / 'data/censo/avances_participacion.csv', dtype={'mun_code': str})
ANOS = ['2004_03', '2008_03', '2011_11', '2015_12', '2016_06', '2019_04', '2019_11', '2023_07']
NOMBRE = {y: ({'04': 'abr. ', '11': 'nov. '}[y[5:]] if y[:4] == '2019' else '') + y[:4] for y in ANOS}
assert sorted(AV.eleccion.unique()) == ANOS and AV.groupby('eleccion').size().min() > 8100
G = AV.groupby('eleccion')[['censo', 'a14', 'a18', 'votantes']].sum()
H = [dict(y=y, nombre=NOMBRE[y], p14=G.a14[y] / G.censo[y] * 100, p18=G.a18[y] / G.censo[y] * 100, pf=G.votantes[y] / G.censo[y] * 100) for y in ANOS]
for i, r in enumerate(H):
    for k in ('p14', 'p18', 'pf'):
        r['d' + k[1:]] = r[k] - H[i - 1][k] if i else None
P = {r['y']: r for r in H}
R23, R19N = P['2023_07'], P['2019_11']
assert abs(R23['p14'] - 40.48) < .05 and abs(R23['p18'] - 53.13) < .05   # lo que publicó Interior la noche del 23-7-2023
# ¿Acierta el avance el sentido del cambio final? 14.00: 6 de 7 (falla 2015); 18.00: 6 de 7 (falla 2023)
PARES = H[1:]
ACIERTA14 = [r['nombre'] for r in PARES if (r['d14'] > 0) == (r['df'] > 0)]
ACIERTA18 = [r['nombre'] for r in PARES if (r['d18'] > 0) == (r['df'] > 0)]
assert len(ACIERTA14) == 6 and [r['nombre'] for r in PARES if r['nombre'] not in ACIERTA14] == ['2015']
assert len(ACIERTA18) == 6 and [r['nombre'] for r in PARES if r['nombre'] not in ACIERTA18] == ['2023']
R15 = P['2015_12']
_pf = sorted(H, key=lambda r: r['pf'])
assert [r['nombre'] for r in _pf[:2]] == ['2016', 'nov. 2019'] and [r['nombre'] for r in _pf[-2:]] == ['abr. 2019', '2004']
P14MAX = max(H, key=lambda r: r['p14']); P14MIN = min(H, key=lambda r: r['p14'])
assert (P14MAX['nombre'], P14MIN['nombre']) == ('abr. 2019', '2016')
CORREO23 = 2604386   # solicitudes de voto por correo aceptadas, residentes en España, julio de 2023 (INE; ver voto_correo_plazo.py)
CORREO23_P = CORREO23 / G.censo['2023_07'] * 100
assert 7.3 < CORREO23_P < 7.5

# ---------- Provincias ----------
AV['prov'] = AV.mun_code.str[:2]
GP = AV.groupby(['prov', 'eleccion'])[['censo', 'a14', 'a18']].sum()
GP['p14'] = GP.a14 / GP.censo * 100
GP['p18'] = GP.a18 / GP.censo * 100
PR14 = GP.p14.unstack()
PR18 = GP.p18.unstack()
assert len(PR14) == 52
MUN = pd.read_csv(RAIZ / 'generales-2026/descargas/municipios.csv', dtype={'mun_code': str})
NOMP = MUN.assign(prov=MUN.mun_code.str[:2]).groupby('prov').provincia.first().str.split('/').str[0]
_b23 = PR14['2023_07'].sort_values()
assert list(_b23.index[:4]) == ['52', '51', '35', '38'] and list(_b23.index[-2:]) == ['12', '46']

# ---------- Voto de 2023 por municipio, sobre todas las candidaturas ----------
_vc = [c for c in MUN.columns if c.startswith('2023_07_v') and c != '2023_07_votantes']
VM = MUN.set_index('mun_code')[_vc]
VM.columns = [c[len('2023_07_v'):] for c in _vc]
VAL = VM.sum(axis=1)
PART = ['PP', 'PSOE', 'VOX', 'SUMAR']
CUOTA = VM[PART].div(VAL, axis=0) * 100
CUOTA['OTROS'] = 100 - CUOTA[PART].sum(axis=1)
_tot = VM.sum()
CUOTA_ES = {k: _tot[k] / _tot.sum() * 100 for k in PART}

# ---------- 29N ----------
A26 = json.load(open(DATOS26)) if DATOS26.exists() else None
HAY18 = bool(A26 and A26['es'][1] is not None)
if A26:
    E14, E18 = A26['es']
    D14 = E14 - R23['p14']
    D14_19 = E14 - R19N['p14']
    PV = pd.DataFrame({'p26': {c: v[0] for c, v in A26['pr'].items() if v[0] is not None}})
    assert len(PV) == 52, len(PV)
    PV['p23'] = PR14['2023_07']
    PV['d'] = PV.p26 - PV.p23
    PV['nombre'] = NOMP
    PV = PV.sort_values('d')
    SUBEN = int((PV.d > 0).sum())
    if HAY18:   # segundo avance: participación y cambio a las 18.00 por provincia
        D18 = E18 - R23['p18']
        D18_19 = E18 - R19N['p18']
        PV['q26'] = pd.Series({c: v[1] for c, v in A26['pr'].items()})
        PV['q23'] = PR18['2023_07']
        PV['dq'] = PV.q26 - PV.q23
        assert PV.q26.notna().all()
        SUBEN18 = int((PV.dq > 0).sum())
    # Municipios: cambio a las 14.00 frente a 2023, ponderado por el censo del 29N; quintiles de electores
    m23 = AV[AV.eleccion == '2023_07'].set_index('mun_code')
    MM = pd.DataFrame({'p26': {c: v[0] for c, v in A26['avmun'].items() if v[0] is not None}})
    MM['censo'] = pd.Series(A26['censo']).reindex(MM.index)
    MM['p23'] = m23.a14 / m23.censo * 100
    MM = MM.join(CUOTA).dropna()
    MM = MM[MM.censo > 0]
    COBERTURA = MM.censo.sum() / sum(A26['censo'].values()) * 100
    assert COBERTURA > 95, COBERTURA
    MM['d'] = MM.p26 - MM.p23
    MM = MM.sort_values('d')
    _cw = MM.censo.cumsum() / MM.censo.sum()
    MM['q'] = np.minimum((_cw * 5).astype(int), 4)
    Q = []
    for q, g in MM.groupby('q'):
        v = VM.loc[g.index].sum()   # voto de 2023 del grupo: suma de los votos de sus municipios, sobre todas las candidaturas
        t = {'q': int(q), 'n': len(g), 'censo': int(g.censo.sum()), 'd': float(np.average(g.d, weights=g.censo))}
        t.update({k: float(v[k] / v.sum() * 100) for k in PART})
        t['OTROS'] = 100 - sum(t[k] for k in PART)
        Q.append(t)
    ARRIBA, ABAJO = Q[-1], Q[0]
    MAS_PPVOX = (ARRIBA['PP'] + ARRIBA['VOX']) - (ABAJO['PP'] + ABAJO['VOX'])
    MAS_IZQ = (ARRIBA['PSOE'] + ARRIBA['SUMAR']) - (ABAJO['PSOE'] + ABAJO['SUMAR'])

ACC, GRIS, BAJA = 'var(--acc)', 'var(--otros)', 'var(--baja)'

# ---------- Gráficos ----------
_filas = [(r['nombre'], r['p14'], GRIS, f'{p(r["p14"])} %') for r in H]
if A26:
    _filas.append(('29N (2026)', E14, ACC, f'{p(E14)} %'))
g_nac = figura(('A las 14.00 del 29N votaba el ' + p(E14) + f' %, {s1(D14)} puntos frente a 2023') if A26 else
               f'A las 14.00 ha votado entre el {p(P14MIN["p14"])} y el {p(P14MAX["p14"])} % en las generales desde 2004',
               'Participación a las 14.00 en cada elección general: votantes en la mesa sobre el censo de residentes en España. En Canarias, a las 13.00',
               barras(_filas, 50, 'Participación a las 14.00 en cada elección general', W=440, ml=100, fmt=lambda v: p(v) + ' %'),
               'Fuente: Ministerio del Interior, avances de participación por municipio (2004-2023) y avance del 29N. Cálculo propio.',
               tabla=(['Elección', '14.00 (%)', '18.00 (%)', 'Final (%)'],
                      [[r['nombre'], p(r['p14']), p(r['p18']), p(r['pf'])] for r in H]
                      + ([['29N (2026)', p(E14), p(E18) if HAY18 else '—', '—']] if A26 else [])))

g_pares = figura(f'El avance de las 14.00 anticipó hacia dónde iba la participación final en {len(ACIERTA14)} de {len(PARES)} elecciones',
                 'Cambio de la participación frente a la elección general anterior, a las 14.00 y al final del día, en puntos. Residentes en España',
                 barras([(f'{r["nombre"]} · 14.00', abs(r['d14']), ACC if r['d14'] > 0 else BAJA, ('sube ' if r['d14'] > 0 else 'baja ') + p(abs(r['d14'])))
                         for r in PARES], 10, 'Cambio a las 14.00 frente a la elección anterior', W=440, ml=120),
                 'Fuente: Ministerio del Interior. La participación final incluye el voto por correo, que no está en los avances. Cálculo propio.',
                 [('Sube', ACC), ('Baja', BAJA)],
                 (['Elección', '14.00 (puntos)', '18.00 (puntos)', 'Final (puntos)'],
                  [[r['nombre'], s1(r['d14']), s1(r['d18']), s1(r['df'])] for r in PARES]))

if A26:
    _o = lambda d: min(1, .25 + abs(d) / 6)
    g_prov = figura(f'A las 14.00, la participación sube frente a 2023 en {SUBEN} de las 52 provincias' if SUBEN >= 26 else
                    f'A las 14.00, la participación baja frente a 2023 en {52 - SUBEN} de las 52 provincias',
                    'Diferencia entre la participación a las 14.00 del 29N y la de las 14.00 de julio de 2023, en puntos. Cuanto más intenso el color, mayor la diferencia',
                    mapa_provincias({c: (ACC if r.d > 0 else BAJA) for c, r in PV.iterrows()}, {c: f'{r.nombre}: {s1(r.d)} puntos ({p(r.p26)} % frente a {p(r.p23)} %)' for c, r in PV.iterrows()},
                                    'Cambio de la participación a las 14.00 por provincia', {c: _o(r.d) for c, r in PV.iterrows()}),
                    'Fuente: Ministerio del Interior, avances de participación. Cálculo propio.',
                    [('Más que en 2023', ACC), ('Menos que en 2023', BAJA)],
                    (['Provincia', '29N (%)', '2023 (%)', 'Diferencia (puntos)'],
                     [[esc(r.nombre), p(r.p26), p(r.p23), s1(r.d)] for _, r in PV.iloc[::-1].iterrows()]))
    if HAY18:
        g_prov18 = figura(f'A las 18.00, la participación sube frente a 2023 en {SUBEN18} de las 52 provincias' if SUBEN18 >= 26 else
                          f'A las 18.00, la participación baja frente a 2023 en {52 - SUBEN18} de las 52 provincias',
                          'Diferencia entre la participación a las 18.00 del 29N y la de las 18.00 de julio de 2023, en puntos. Cuanto más intenso el color, mayor la diferencia',
                          mapa_provincias({c: (ACC if r.dq > 0 else BAJA) for c, r in PV.iterrows()}, {c: f'{r.nombre}: {s1(r.dq)} puntos ({p(r.q26)} % frente a {p(r.q23)} %)' for c, r in PV.iterrows()},
                                          'Cambio de la participación a las 18.00 por provincia', {c: _o(r.dq) for c, r in PV.iterrows()}),
                          'Fuente: Ministerio del Interior, avances de participación. Cálculo propio.',
                          [('Más que en 2023', ACC), ('Menos que en 2023', BAJA)],
                          (['Provincia', '18.00 del 29N (%)', '18.00 de 2023 (%)', 'Diferencia (puntos)', '14.00 del 29N (%)'],
                           [[esc(r.nombre), p(r.q26), p(r.q23), s1(r.dq), p(r.p26)] for _, r in PV.sort_values('dq', ascending=False).iterrows()]))
        _mn, _mx = PV.q26.min(), PV.q26.max()
        g_nivel18 = figura(f'A las 18.00 había votado entre el {p(_mn)} % y el {p(_mx)} %, según la provincia',
                           'Participación a las 18.00 del 29N por provincia (en Canarias, a las 17.00). Cuanto más intenso el color, más participación',
                           mapa_provincias({c: ACC for c in PV.index}, {c: f'{r.nombre}: {p(r.q26)} %' for c, r in PV.iterrows()},
                                           'Participación a las 18.00 por provincia', {c: max(.15, (r.q26 - _mn) / (_mx - _mn)) for c, r in PV.iterrows()}),
                           'Fuente: Ministerio del Interior, avance de participación de las 18.00. Cálculo propio.')
else:
    g_prov = figura('A las 14.00 de 2023, la participación fue más alta en Valencia y Castellón y más baja en Melilla, Ceuta y Canarias',
                    'Participación a las 14.00 de julio de 2023 por provincia (en Canarias, a las 13.00). Cuanto más intenso el color, más participación',
                    mapa_provincias({c: ACC for c in PR14.index}, {c: f'{NOMP[c]}: {p(v)} %' for c, v in PR14['2023_07'].items()},
                                    'Participación a las 14.00 en 2023 por provincia', {c: max(.2, (v - 20) / 30) for c, v in PR14['2023_07'].items()}),
                    'Fuente: Ministerio del Interior, avances de participación por municipio. Cálculo propio.',
                    tabla=(['Provincia', '14.00 de 2023 (%)', '14.00 de nov. 2019 (%)'],
                           [[esc(NOMP[c]), p(PR14['2023_07'][c]), p(PR14['2019_11'][c])] for c in _b23.index[::-1]]))


def apiladas(filas, etiqueta, W=440, ml=150, alto=30):
    """Barras apiladas al 100 %: filas = [(nombre, [(valor, color, nombre_parte)])]."""
    Hh = alto * len(filas) + 8
    x0, ancho = ml, W - ml - 10
    out = [f'<svg viewBox="0 0 {W} {Hh}" role="img" aria-label="{esc(etiqueta)}">']
    for i, (nom, partes) in enumerate(filas):
        y = 4 + i * alto
        out.append(f'<text x="{ml - 8}" y="{y + alto / 2 + 4:.1f}" text-anchor="end" class="lab">{esc(nom)}</text>')
        x = x0
        for v, col, np_ in partes:
            w = v / 100 * ancho
            out.append(f'<rect x="{x:.1f}" y="{y + 3}" width="{w:.1f}" height="{alto - 8}" fill="{col}"><title>{esc(nom)}, {esc(np_)}: {p(v)} %</title></rect>')
            if w > 26:
                out.append(f'<text x="{x + w / 2:.1f}" y="{y + alto / 2 + 3.5:.1f}" text-anchor="middle" class="lab" fill="#fff" style="fill:#fff">{p(v)}</text>')
            x += w
    out.append('</svg>')
    return ''.join(out)


COLP = {'PP': 'var(--pp)', 'PSOE': 'var(--psoe)', 'VOX': 'var(--vox)', 'SUMAR': 'var(--sumar)', 'OTROS': GRIS}
NOMPART = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'SUMAR': 'Sumar', 'OTROS': 'Otros'}
if A26:
    _qn = ['Donde más baja' if Q[0]['d'] < -0.05 else 'Donde menos sube', 'Segundo grupo', 'En medio', 'Cuarto grupo', 'Donde más sube']
    _qn = [f'{nm} ({s1(t["d"])})' for nm, t in zip(_qn, Q)]
    g_voto = figura('Lo que votaron en 2023 los municipios donde sube y donde baja la participación a las 14.00',
                    'Municipios ordenados por el cambio de su participación a las 14.00 frente a 2023 y repartidos en cinco grupos con el mismo número de electores del 29N. '
                    'Entre paréntesis, el cambio medio de cada grupo, en puntos. Las barras, el voto de 2023 sobre todas las candidaturas',
                    apiladas([(nm, [(t[k], COLP[k], NOMPART[k]) for k in PART + ['OTROS']]) for nm, t in zip(_qn, Q)],
                             'Voto de 2023 en cada grupo de municipios'),
                    'Fuente: Ministerio del Interior, avances de participación del 29N y de 2023 y resultados por municipio de 2023. Cálculo propio.',
                    [(NOMPART[k], COLP[k]) for k in PART + ['OTROS']],
                    (['Grupo', 'Municipios', 'Electores', 'Cambio (puntos)', 'PP (%)', 'PSOE (%)', 'Vox (%)', 'Sumar (%)', 'Otros (%)'],
                     [[nm, n(t['n']), n(t['censo']), s1(t['d'])] + [p(t[k]) for k in PART + ['OTROS']] for nm, t in zip(_qn, Q)]))


# ---------- Buscador: cuánto ha votado tu municipio (datos en directo del Worker, sin fusiones durante el día) ----------
_av23 = json.load(open(RAIZ / 'generales-2026/data/avances_2023.json'))   # avances de Interior del 23-7-2023 por municipio, en %
_nm = MUN[['mun_code', 'municipio', 'provincia', '2023_07_censo']].rename(columns={'2023_07_censo': 'censo'})
assert len(_av23) == len(_nm) == 8131
BUSCA = [[r.mun_code, r.municipio, r.provincia.split('/')[0]] + list(_av23[r.mun_code]) + [int(r.censo)] for r in _nm.itertuples()]
# Fichero aparte, que la página pide al empezar a escribir: así la pieza no carga 8.131 municipios de entrada
(RAIZ / 'generales-2026/data/busca_participacion.json').write_text(json.dumps(BUSCA, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
BUSCADOR = f"""<div class="busca-part" id="busca-part">
<label for="bp-q" style="font-family:var(--ui);font-weight:700;display:block;margin-bottom:.3rem">¿Cuánto ha votado tu municipio?</label>
<input id="bp-q" type="search" autocomplete="off" placeholder="Escribe el nombre del municipio" style="width:100%;box-sizing:border-box;font:inherit;font-size:1.05rem;padding:.55rem .7rem;border:1px solid var(--rule);border-radius:6px;background:var(--bg);color:var(--fg)">
<ul id="bp-lista" role="listbox" style="list-style:none;margin:.2rem 0 0;padding:0;font-family:var(--ui)"></ul>
<div id="bp-ficha" aria-live="polite" style="font-family:var(--ui);margin-top:.6rem"></div>
<p id="bp-estado" style="font-family:var(--ui);font-size:.85rem;color:var(--muted);margin:.4rem 0 0"></p>
</div>
"""
BUSCA_JS = ("<script>(()=>{let M=[],N=[];const U='" + BASE + "generales-2026/data/busca_participacion.json',W=" + json.dumps(WORKER) + r""";
const $=i=>document.getElementById(i),q=$('bp-q'),ul=$('bp-lista'),fi=$('bp-ficha'),es=$('bp-estado');
const sa=t=>t.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
let F=null,ERR=false,sel=null,pide=null;const nombres=()=>pide||(pide=fetch(U).then(r=>r.json()).then(j=>{M=j;N=M.map(m=>sa(m[1]+' '+m[2]))}).catch(()=>{pide=null}));
const pc=v=>v==null?'—':v.toLocaleString('es-ES',{minimumFractionDigits:1,maximumFractionDigits:1})+' %';
const df=(a,b)=>{if(a==null||b==null)return'';const d=Math.round((a-b)*10)/10;return d===0?'igual que en 2023 a la misma hora':(d>0?'+':'−')+Math.abs(d).toLocaleString('es-ES',{minimumFractionDigits:1})+' puntos frente a 2023 a la misma hora ('+pc(b)+')';};
function ficha(){if(!sel){fi.innerHTML='';return}const [c,n,p,a1,a2]=sel,v=F&&F.avmun&&F.avmun[c],pr=F&&F.avances&&F.avances.pr&&F.avances.pr[c.slice(0,2)],e=F&&F.avances&&F.avances.es;
const fila=(h,x,y,xp,xe)=>`<tr><th style="text-align:left;padding:.25rem .5rem .25rem 0">${h}</th><td style="padding:.25rem 0">${x==null?'<span style="color:var(--muted)">'+(!F?(ERR?'No se han podido cargar los datos en directo de Interior: recarga la página en un momento':'Cargando el dato de Interior…'):xe==null?'Interior lo da hacia las '+h:'Interior aún no ha dado el dato de este municipio')+'</span>':'<b style="font-size:1.25rem">'+pc(x)+'</b>'} <span style="color:var(--muted)">${x==null?(y==null?'':'· en 2023 a esa hora: '+pc(y)):df(x,y)}</span>${xp!=null?`<br><span style="color:var(--muted);font-size:.85rem">Provincia: ${pc(xp)} · España: ${pc(xe)}</span>`:''}</td></tr>`;
fi.innerHTML=`<p style="margin:.2rem 0;font-weight:700">${n} <span style="font-weight:400;color:var(--muted)">(${p})</span></p><table style="border-collapse:collapse">`+fila('14.00',v?v[0]:null,a1,pr?pr[0]:null,e?e[0]:null)+fila('18.00',v?v[1]:null,a2,pr?pr[1]:null,e?e[1]:null)+'</table>'+(F&&!F.avmun&&e&&e[0]!=null?'<p style="font-size:.85rem;color:var(--muted)">Interior deja de dar el avance por municipio cuando empieza el escrutinio, a partir de las 20.00.</p>':'');}
function lista(){const t=sa(q.value.trim());ul.innerHTML='';if(t.length<2)return;const r=[];for(let i=0;i<M.length;i++){const a=N[i].startsWith(t);if(a||N[i].includes(' '+t))r.push([a?0:1,-M[i][5],i])}
r.sort((x,y)=>x[0]-y[0]||x[1]-y[1]);for(const [,,i] of r.slice(0,8)){const li=document.createElement('li');li.textContent=M[i][1]+' ('+M[i][2]+')';li.setAttribute('role','option');li.style.cssText='padding:.45rem .5rem;border-bottom:1px solid var(--rule);cursor:pointer';li.onclick=()=>{sel=M[i];q.value=M[i][1];ul.innerHTML='';ficha()};ul.appendChild(li)}}
q.addEventListener('focus',nombres);q.addEventListener('input',()=>{nombres().then(lista)});q.addEventListener('keydown',ev=>{if(ev.key==='Enter'&&ul.firstChild){ev.preventDefault();ul.firstChild.click()}});
let ENW=0,UJ=null;const SJ=j=>{if(UJ&&(j.actualizado||'')<(UJ.actualizado||''))j=UJ;else UJ=j;return{ok:true,json:async()=>j}};async function pideW(){const t='?t='+Date.now();if(ENW<=0){const c=new AbortController(),o=setTimeout(()=>c.abort(),3000);try{const r=await fetch(W+t,{cache:'no-store',signal:c.signal});clearTimeout(o);if(r.ok)return SJ(await r.json())}catch(_){clearTimeout(o)}ENW=10}ENW--;const v=await Promise.allSettled(['https://mapaelectoral.es/generales-2026/data/directo/resultados.json','https://raw.githubusercontent.com/nachotronic/abstencio-catalunya/directo-espejo/resultados.json'].map(u=>fetch(u+t,{cache:'no-store'}).then(r=>r.ok?r.json():Promise.reject(0))));const js=v.filter(x=>x.status==='fulfilled'&&x.value).map(x=>x.value).sort((a,b)=>(b.actualizado||'').localeCompare(a.actualizado||''));if(!js.length)throw 0;return SJ(js[0])}
async function carga(){try{const r=await pideW();if(!r.ok)throw 0;F=await r.json();ERR=false;const e=F.avances&&F.avances.es;es.textContent=e&&e[0]!=null?'Datos del Ministerio del Interior, en directo. Se actualiza cada minuto.':'Interior da el primer avance a las 14.00 y el segundo a las 18.00. Mientras, se ve el dato de 2023 a la misma hora.';}catch(_){ERR=true;es.textContent='No se han podido cargar los datos en directo: vuelve a intentarlo en un momento.'}ficha()}
carga();setInterval(carga,60000);})();</script>
""")

# ---------- Texto ----------
# Título y entradilla fijos (Nacho, 28-11: se publica por la mañana y no se tocan con los avances; el dato va en el cuerpo)
TITULO = 'Participación en las elecciones generales 2026: a las 14.00 y a las 18.00, municipio a municipio'
DEK = ('Busca cuánto ha votado tu municipio en los avances de Interior y compáralo con la misma hora de 2023. '
       f'En las generales desde 2008, el avance de las 14.00 anticipó en {len(ACIERTA14)} de {len(PARES)} si la participación final subía o bajaba.')

if A26:
    c26 = f'''<p data-tipo="dato">A las 14.00 del 29N había votado el {p(E14)} % de los electores residentes en España, según el avance del Ministerio del Interior. Son {p(abs(D14))} puntos {"más" if D14 > 0 else "menos"} que a la misma hora de julio de 2023 ({p(R23['p14'])} %) y {p(abs(D14_19))} {"más" if D14_19 > 0 else "menos"} que en noviembre de 2019 ({p(R19N['p14'])} %), las últimas generales celebradas en otoño.</p>
'''
    if HAY18:
        c26 = f'''<p data-tipo="dato">A las 18.00 había votado el {p(E18)} % de los electores residentes en España, según el segundo avance del Ministerio del Interior: {p(abs(D18))} puntos {"más" if D18 > 0 else "menos"} que a la misma hora de julio de 2023 ({p(R23['p18'])} %) y {p(abs(D18_19))} {"más" if D18_19 > 0 else "menos"} que en noviembre de 2019 ({p(R19N['p18'])} %).</p>
''' + c26.replace('<p data-tipo="dato">A las 14.00 del 29N había votado', '<p data-tipo="dato">En el primer avance, a las 14.00, había votado')
else:
    c26 = f'''<p data-tipo="dato">A las 14.00 de julio de 2023 había votado el {p(R23['p14'])} % de los electores residentes en España, y a las 18.00, el {p(R23['p18'])} %. En noviembre de 2019, las últimas generales celebradas en otoño, el {p(R19N['p14'])} % y el {p(R19N['p18'])} %.</p>
<p data-tipo="contexto">El Ministerio del Interior da el primer avance del 29N hacia las 14.00 y el segundo hacia las 18.00. Esta página se actualiza con cada uno; el buscador enseña el dato de tu municipio en cuanto llega.</p>
'''

g_nac18 = ''
if HAY18:
    g_nac18 = figura(f'A las 18.00 del 29N votaba el {p(E18)} %, {s1(D18)} puntos frente a 2023',
                     'Participación a las 18.00 en cada elección general: votantes en la mesa sobre el censo de residentes en España. En Canarias, a las 17.00',
                     barras([(r['nombre'], r['p18'], GRIS, f'{p(r["p18"])} %') for r in H] + [('29N (2026)', E18, ACC, f'{p(E18)} %')], 70,
                            'Participación a las 18.00 en cada elección general', W=440, ml=100, fmt=lambda v: p(v) + ' %'),
                     'Fuente: Ministerio del Interior, avances de participación por municipio (2004-2023) y avance del 29N. Cálculo propio.')
cuerpo = c26 + BUSCADOR + f'''{g_nac18}{g_nac}
<p data-tipo="dato">Desde 2004, la participación a las 14.00 ha ido del {p(P14MIN['p14'])} % de 2016 al {p(P14MAX['p14'])} % de abril de 2019. Al final del día, la de 2016 fue la más baja de la serie ({p(P['2016_06']['pf'])} %, por poco menos que en noviembre de 2019) y la de abril de 2019, la segunda más alta, tras 2004 ({p(P['2019_04']['pf'])} %).</p>
<h2>¿Anticipa el avance cómo acaba el día?</h2>
<p data-tipo="patron">En {len(ACIERTA14)} de las {len(PARES)} elecciones generales desde 2008, la participación de las 14.00 se movió frente a la anterior en el mismo sentido que la final. La excepción fue 2015: a las 14.00 votaba {p(abs(R15['d14']))} puntos menos que en 2011 y al final votó {p(R15['df'])} más. Con el avance de las 18.00 pasa lo mismo, {len(ACIERTA18)} de {len(PARES)}, y la excepción es 2023: a las 18.00 votaba {p(abs(R23['d18']))} puntos menos que en noviembre de 2019 y al final votó {p(R23['df'])} más.</p>
{g_pares}
<p data-tipo="contexto">La explicación de 2023 está en el voto por correo, que no entra en los avances: solo cuentan quienes votan en la mesa. Las elecciones fueron el 23 de julio, en pleno verano, y el <a href="https://www.ine.es/jaxi/Tabla.htm?tpx=59759">INE</a> aceptó {n(CORREO23)} solicitudes de voto por correo de residentes en España, el {p(CORREO23_P)} % del censo. Cuánto se ha votado por correo esta vez no se sabrá hasta el final del escrutinio; el 29N cae en noviembre, como las de 2019.</p>
<h2>Provincia a provincia</h2>
'''
if A26:
    _top = PV.iloc[::-1].head(5); _bot = PV.head(5)
    _neg = PV[PV.d < 0].head(5)
    _lista = lambda df: ", ".join(f"{r.nombre} ({s1(r.d)})" for _, r in df.iloc[:-1].iterrows()) + (" y " if len(df) > 1 else "") + f"{df.iloc[-1].nombre} ({s1(df.iloc[-1].d)})"
    _frase_bajan = (f"baja en {_lista(_neg)}" if len(_neg) else f"donde menos sube es en {_lista(_bot)}")
    if HAY18:
        _alta, _baja = PV.sort_values('q26', ascending=False), PV.sort_values('q26')
        _l18 = lambda df, k: ", ".join(f"{r.nombre} ({p(r[k])} %)" for _, r in df.iloc[:-1].iterrows()) + " y " + f"{df.iloc[-1].nombre} ({p(df.iloc[-1][k])} %)"
        _ld = lambda df: ", ".join(f"{r.nombre} ({s1(r.dq)})" for _, r in df.iloc[:-1].iterrows()) + (" y " if len(df) > 1 else "") + f"{df.iloc[-1].nombre} ({s1(df.iloc[-1].dq)})"
        _sq = PV.sort_values('dq'); _negq = _sq[_sq.dq < 0].head(5)
        cuerpo += f'''<p data-tipo="dato">A las 18.00, donde más se ha votado es en {_l18(_alta.head(3), 'q26')}, y donde menos, en {_l18(_baja.head(3), 'q26')}. Entre la provincia que más vota y la que menos hay {p(_alta.q26.iloc[0] - _baja.q26.iloc[0])} puntos.</p>
<p data-tipo="dato">Frente a las 18.00 de 2023, la participación sube en {SUBEN18} de las 52 provincias. Donde más, en {_ld(_sq.iloc[::-1].head(5))}; {f"baja en {_ld(_negq)}" if len(_negq) else f"donde menos sube es en {_ld(_sq.head(5))}"}.</p>
{g_prov18}
{g_nivel18}
'''
    cuerpo += f'''<p data-tipo="dato">A las 14.00, la participación es más alta que en 2023 en {SUBEN} de las 52 provincias. Donde más sube es en {_lista(_top)}; {_frase_bajan}.</p>
{g_prov}
<h2>Qué votaron esos sitios</h2>
<p data-tipo="patron">En la quinta parte de los electores que viven en los municipios donde más sube la participación a las 14.00, de media {s1(ARRIBA['d'])} puntos, el PP y Vox sumaron en 2023 el {p(ARRIBA['PP'] + ARRIBA['VOX'])} % del voto a candidaturas, y el PSOE y Sumar, el {p(ARRIBA['PSOE'] + ARRIBA['SUMAR'])} %. En el quinto donde {'más baja' if ABAJO['d'] < -0.05 else 'menos sube'} ({s1(ABAJO['d'])} puntos de media), el PP y Vox sumaron el {p(ABAJO['PP'] + ABAJO['VOX'])} %, y el PSOE y Sumar, el {p(ABAJO['PSOE'] + ABAJO['SUMAR'])} %.</p>
{g_voto}
'''
else:
    cuerpo += f'''<p data-tipo="dato">En 2023, a las 14.00 votaba más gente en Valencia ({p(PR14['2023_07']['46'])} %) y Castellón ({p(PR14['2023_07']['12'])} %), y menos en Melilla ({p(PR14['2023_07']['52'])} %), Ceuta ({p(PR14['2023_07']['51'])} %) y las dos provincias canarias, donde el avance es una hora antes.</p>
{g_prov}
'''
cuerpo += ('<h2>Comunidad a comunidad</h2>\n<p data-tipo="contexto">La participación de cada comunidad, provincia a provincia, municipio a municipio y por secciones, '
           'y lo que votaron en 2023 los barrios donde más sube y más baja: ' + ', '.join(L(slug_de(c), c[0]) for c in CCAA) + '.</p>\n')
cuerpo += f'''<h2>Lo que no dice</h2>
<p data-tipo="contexto">El avance es una foto de media jornada: no cuenta el voto por correo y en Canarias se da a las 13.00, hora de las islas. Que la participación suba o baje en un sitio no dice quién ha ido a votar ni a quién: la comparación con el voto de 2023 es una relación entre municipios, no una previsión del resultado. Dentro de cada grupo hay pueblos y ciudades que votaron de manera muy distinta, y una parte de las diferencias entre grupos es de región: Cataluña, Canarias o Galicia votan a su propio ritmo. La participación final y los resultados, desde las 20.00 en {L("a-que-hora-resultados-elecciones-generales-29n", "la guía de horarios de la noche electoral")} y en <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">los resultados de las elecciones generales 2026</a>.</p>
'''

preguntas = [
    ('¿Qué participación hubo a las 14.00 en las elecciones generales de 2023?',
     f'El {p(R23["p14"])} % de los electores residentes en España, y a las 18.00, el {p(R23["p18"])} %, según los avances del Ministerio del Interior. Al final votó el {p(R23["pf"])} %, con el voto por correo.'),
    ('¿El avance de participación anticipa la participación final?',
     f'Casi siempre acierta el sentido: en {len(ACIERTA14)} de las {len(PARES)} generales desde 2008, la participación de las 14.00 subió o bajó frente a la anterior igual que la final. Falló en 2015; el de las 18.00 falló en 2023, por el voto por correo del verano.'),
    ('¿Por qué los avances de participación no incluyen el voto por correo?',
     'Porque se calculan con los votantes que han pasado por cada mesa hasta esa hora. Los votos por correo se abren y se suman al cerrar los colegios, a las 20.00.'),
]
if A26:
    preguntas.insert(0, ('¿Cuál es la participación a las 14.00 en las elecciones generales del 29N?',
                         f'El {p(E14)} % de los electores residentes en España, según el avance de Interior: {p(abs(D14))} puntos {"más" if D14 > 0 else "menos"} que a la misma hora de 2023.'))
if HAY18:
    preguntas.insert(1, ('¿Cuál es la participación a las 18.00 en las elecciones generales del 29N?',
                         f'El {p(E18)} % de los electores residentes en España, según el segundo avance de Interior: {p(abs(D18))} puntos {"más" if D18 > 0 else "menos"} que a la misma hora de 2023 ({p(R23["p18"])} %).'))
enlaces = (f'{L("participacion-elecciones-generales-29n-prevision", "La participación desde 1977")} · {L("a-que-hora-resultados-elecciones-generales-29n", "A qué hora hay resultados")} · '
           f'<a href="{BASE}elecciones/resultados-elecciones-generales-2026/">Resultados de las elecciones generales 2026</a>')
foot = ('Datos: Ministerio del Interior, avances de participación por municipio de las generales de 2004 a 2023 y del 29N, y resultados por municipio de 2023; '
        'INE, solicitudes de voto por correo. Cálculo: participacion_avances_29n.py, en actualidad/src/resumenes.')

DATOS = {'H': [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()} for r in H],
         'ACIERTA14': len(ACIERTA14), 'ACIERTA18': len(ACIERTA18), 'NPARES': len(PARES), 'CORREO23': CORREO23, 'CORREO23_P': round(CORREO23_P, 3),
         'PROV23': {NOMP[c]: round(v, 3) for c, v in PR14['2023_07'].items()}}
if A26:
    DATOS.update({'E14': E14, 'E18': E18, 'D14': round(D14, 3), 'D14_19': round(D14_19, 3), 'SUBEN': SUBEN,
                  'PROV': {r.nombre: {'p26': r.p26, 'p23': round(r.p23, 3), 'd': round(r.d, 3)} for _, r in PV.iterrows()},
                  'Q': [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in t.items()} for t in Q]})
    if HAY18:
        DATOS.update({'D18': round(D18, 3), 'D18_19': round(D18_19, 3), 'SUBEN18': SUBEN18,
                      'PROV18': {r.nombre: {'q26': r.q26, 'q23': round(r.q23, 3), 'dq': round(r.dq, 3)} for _, r in PV.iterrows()}})
datos_js = '<style>\n:root{--baja:#1b8fa8}\n@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--baja:#2a9ab4}}\n:root[data-theme="dark"]{--baja:#2a9ab4}\n</style>\n' + \
           '<script>const D=' + json.dumps(DATOS, ensure_ascii=False, separators=(',', ':')) + ';</script>\n'

pieza(SLUG, 'Participación', TITULO, DEK, '29 de noviembre de 2026', cuerpo, preguntas, enlaces, foot, scripts=datos_js[:datos_js.rindex('</script>')] + BUSCA_JS[len('<script>'):])  # construir.py solo copia el primer <script>: el buscador va en el mismo bloque que D
print(TITULO)
for r in H: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
if A26:
    print(PV.round(2).to_string())
    for t in Q: print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in t.items()})
