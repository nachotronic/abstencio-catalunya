"""Sondeos a pie de urna del 29N (pieza aprobada por Nacho el 24-11; 29-11 18.28: «Podrás tenerlo todo preparado para la de las 20 horas?»).

- 29N: el sondeo que se cuelga a las 20.00 con el flujo «Directo 29N: sondeo a pie de urna» (titular, medio, enlace, escaños).
  El Worker lo sirve en /pieurna.json y nunca antes de las 20.00 de Madrid; la pieza lo lee en el navegador, así que se publica
  antes de las 20.00 sin ninguna cifra de 2026 y no hace falta fusionar nada después.
- 2023: sondeos de GAD3 (Telecinco, a las 20.00) y Sigma Dos (RTVE), citados por Infobae el 23-7-2023 a las 20.02;
  resultado: escaños oficiales de las generales de 2023 (con el voto exterior), y los de la noche (Maldita.es).
Uso, desde la raíz: python3 actualidad/src/resumenes/sondeos_pie_urna_29n.py
"""
import json

from comun import BASE, RAIZ, barras, figura, n, pieza

A = BASE + 'actualidad/'
L = lambda s, t: f'<a href="{A}{s}/">{t}</a>'
SLUG = 'sondeos-pie-de-urna-elecciones-generales-29n'
INFOBAE = 'https://www.infobae.com/espana/2023/07/23/caos-en-las-encuestas-a-pie-de-urna-gad3-da-la-mayoria-a-feijoo-y-abascal-pero-sigma-dos-lo-pone-en-duda/'
WORKER = json.load(open(RAIZ / 'generales-2026/data/meta.json'))['directo']['url']
assert WORKER.endswith('/resultados.json')
PIEURNA = WORKER[:-len('resultados.json')] + 'pieurna.json'

# Escaños, generales de julio de 2023
PART = ['PP', 'PSOE', 'VOX', 'SUMAR']
NOM = {'PP': 'PP', 'PSOE': 'PSOE', 'VOX': 'Vox', 'SUMAR': 'Sumar'}
COL = {'PP': 'var(--pp)', 'PSOE': 'var(--psoe)', 'VOX': 'var(--vox)', 'SUMAR': 'var(--sumar)'}
REAL = {'PP': 137, 'PSOE': 121, 'VOX': 33, 'SUMAR': 31}
assert sum(REAL.values()) == 322
GAD3 = {'PP': (150, 150), 'PSOE': (112, 112), 'VOX': (31, 31), 'SUMAR': (27, 27)}
SIGMA = {'PP': (145, 150), 'PSOE': (113, 118), 'VOX': (24, 27), 'SUMAR': (28, 31)}
r = lambda t: f'{t[0]}' if t[0] == t[1] else f'{t[0]}-{t[1]}'
fuera = lambda t, v: 0 if t[0] <= v <= t[1] else (v - t[1] if v > t[1] else v - t[0])
D = {'REAL': REAL, 'GAD3': GAD3, 'SIGMA': SIGMA,
     'G_PPVOX': GAD3['PP'][0] + GAD3['VOX'][0], 'R_PPVOX': REAL['PP'] + REAL['VOX'],
     'S_PPVOX': [SIGMA['PP'][0] + SIGMA['VOX'][0], SIGMA['PP'][1] + SIGMA['VOX'][1]],
     'G_FALLO_PP': GAD3['PP'][0] - REAL['PP'], 'S_FALLO_PP': SIGMA['PP'][0] - REAL['PP'], 'S_FALLO_PSOE': REAL['PSOE'] - SIGMA['PSOE'][1]}
assert D['G_PPVOX'] == 181 and D['R_PPVOX'] == 170

filas = []
for k in PART:
    filas += [(f'{NOM[k]} · GAD3', GAD3[k][1], 'var(--otros)', r(GAD3[k])), (f'{NOM[k]} · Sigma Dos', SIGMA[k][1], 'var(--otros)', r(SIGMA[k])),
              (f'{NOM[k]} · resultado', REAL[k], COL[k], str(REAL[k]))]
g23 = figura('En 2023, los sondeos de las 20.00 dieron al PP más escaños de los que sacó',
             'Escaños del Congreso en los sondeos a pie de urna de las 20.00 del 23 de julio de 2023 (máximo de la horquilla) y resultado oficial',
             barras(filas, 160, 'Sondeos a pie de urna y resultado de 2023', W=440, ml=140),
             'Fuente: GAD3 para Telecinco y Sigma Dos para RTVE, citados por Infobae (23-7-2023); Ministerio del Interior, resultado oficial.',
             tabla=(['Partido', 'GAD3 (Telecinco)', 'Sigma Dos (RTVE)', 'Resultado'], [[NOM[k], r(GAD3[k]), r(SIGMA[k]), str(REAL[k])] for k in PART]))

CAJA = f'''<div id="pu" class="pu" aria-live="polite" style="border:1px solid var(--rule);border-radius:8px;padding:.8rem 1rem;margin:1rem 0">
<p id="pu-t" style="margin:0;font-weight:700">El sondeo a pie de urna aparece aquí a las 20.00, en cuanto se publique.</p>
<p id="pu-m" style="margin:.3rem 0 0;color:var(--muted);font-size:.9rem"></p>
<table id="pu-f" style="margin-top:.5rem;border-collapse:collapse"></table>
</div>
'''
JS = '''(function(){const U=%s;const t=document.getElementById('pu-t'),m=document.getElementById('pu-m'),f=document.getElementById('pu-f');
function pinta(v){if(!v||!v.titular)return;t.textContent=v.titular;m.textContent='';const s=document.createElement('span');s.textContent='Sondeo de '+v.medio+(v.hora?', publicado a las '+v.hora.replace(':','.'):'')+'. Es una estimación, no un resultado. ';m.appendChild(s);
if(v.enlace&&/^https:\\/\\//.test(v.enlace)){const a=document.createElement('a');a.href=v.enlace;a.rel='noopener';a.textContent='Ver en el medio';m.appendChild(a)}
f.innerHTML='';(v.filas||[]).forEach(function(x){const tr=document.createElement('tr'),a=document.createElement('td'),b=document.createElement('td');a.textContent=x[0];b.textContent=x[1]+' escaños';a.style.padding=b.style.padding='.15rem .8rem .15rem 0';tr.appendChild(a);tr.appendChild(b);f.appendChild(tr)})}
function lee(){fetch(U+'?t='+Date.now()).then(function(r){return r.ok?r.json():null}).then(pinta).catch(function(){})}
lee();setInterval(lee,60000)})();''' % json.dumps(PIEURNA)

TITULO = 'Sondeos a pie de urna de las elecciones generales del 29N: lo que dicen a las 20.00 y cuánto fallaron en 2023'
DEK = ('A las 20.00, al cerrar los colegios, las televisiones publican sus sondeos a pie de urna. Aquí, el que se publique, con su medio. '
       f'En 2023, GAD3 dio a las 20.00 {GAD3["PP"][0]} escaños al PP y {D["G_PPVOX"]} al PP y Vox juntos; sacaron {REAL["PP"]} y {D["R_PPVOX"]}.')
cuerpo = f'''{CAJA}
<p data-tipo="contexto">Los colegios cierran a las 20.00 y desde ese momento se pueden publicar los sondeos hechos a la salida de los colegios. Interior no da datos del escrutinio hasta las 21.00, cuando cierran los colegios de Canarias. Los resultados, en cuanto lleguen, en <a href="{BASE}elecciones/resultados-elecciones-generales-2026/">la página de resultados de las elecciones generales 2026</a>.</p>
<h2>Lo que pasó en 2023</h2>
<p data-tipo="dato">El 23 de julio de 2023, el sondeo de GAD3 que Telecinco publicó a las 20.00 daba al PP {GAD3["PP"][0]} escaños, al PSOE {GAD3["PSOE"][0]}, a Vox {GAD3["VOX"][0]} y a Sumar {GAD3["SUMAR"][0]}, según <a href="{INFOBAE}">Infobae</a>: el PP y Vox sumaban {D["G_PPVOX"]}, más de los 176 de la mayoría absoluta. El de Sigma Dos para RTVE daba al PP entre {SIGMA["PP"][0]} y {SIGMA["PP"][1]} y al PSOE entre {SIGMA["PSOE"][0]} y {SIGMA["PSOE"][1]}.</p>
<p data-tipo="dato">El resultado oficial fue de {REAL["PP"]} escaños para el PP, {REAL["PSOE"]} para el PSOE, {REAL["VOX"]} para Vox y {REAL["SUMAR"]} para Sumar: el PP y Vox se quedaron en {D["R_PPVOX"]}. GAD3 dio al PP {D["G_FALLO_PP"]} escaños de más; Sigma Dos, al menos {D["S_FALLO_PP"]}, y al PSOE, al menos {D["S_FALLO_PSOE"]} de menos.</p>
{g23}
<h2>Lo que no dice</h2>
<p data-tipo="contexto">Un sondeo a pie de urna es una encuesta a la salida de los colegios, no un recuento: tiene margen de error y reparte los escaños con estimaciones provincia a provincia, donde un puñado de votos cambia un diputado. El resultado que cuenta es el escrutinio de Interior, que empieza a dar datos a las 21.00, y el oficial llega con el voto de los residentes en el extranjero, que se cuenta el viernes 4 de diciembre.</p>
'''
preguntas = [('¿A qué hora se publican los sondeos a pie de urna del 29N?',
              'A las 20.00, cuando cierran los colegios de la Península. Los primeros datos del escrutinio de Interior llegan a las 21.00, al cerrar Canarias.'),
             ('¿Acertaron los sondeos a pie de urna en 2023?',
              f'No del todo. GAD3 dio al PP {GAD3["PP"][0]} escaños y sacó {REAL["PP"]}; con Vox, sumaban {D["G_PPVOX"]} en el sondeo y {D["R_PPVOX"]} en el resultado oficial.')]
enlaces = f'{L("a-que-hora-resultados-elecciones-generales-29n", "A qué hora se sabrán los resultados")} · {L("escrutinio-elecciones-generales-29n", "Cómo se cuentan los votos")}'
foot = ('Datos: GAD3 para Telecinco y Sigma Dos para RTVE, sondeos a pie de urna del 23-7-2023 citados por Infobae; Ministerio del Interior, resultado oficial de 2023; '
        'sondeo del 29N, del medio que se cita. Cálculo: sondeos_pie_urna_29n.py, en actualidad/src/resumenes.')
pieza(SLUG, 'Sondeos a pie de urna', TITULO, DEK, '29 de noviembre de 2026', cuerpo, preguntas, enlaces, foot,
      scripts='<script>const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';\n' + JS + '</script>\n')
print(TITULO); print(DEK)
