"""Rellena la plantilla de la pieza 3D con las cifras de cifras.json (salen de datos.py, nunca a mano).
Uso: python3 src/vox3d/construir.py  ->  actualidad/vox-3d-secciones-29n/index.html
"""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parents[2]
C = json.loads((R / 'src/vox3d/cifras.json').read_text())
D = json.loads((R / 'actualidad/vox-3d-secciones-29n/datos.json').read_text())

def d(x, k=1):
    s = f'{abs(x):,.{k}f}'.replace(',', ' ').replace('.', ',').replace(' ', '.')
    return ('−' if x < 0 and float(s.replace('.', '').replace(',', '.')) else '') + s
def pct(x, k=1): return d(x * 100, k) + ' %'
def pt(x, k=1):
    v = x * 100; s = d(abs(v), k); z = float(s.replace('.', '').replace(',', '.')) == 0
    return ('' if z else '+' if v > 0 else '−') + s + (' punto' if s == '1,0' else ' puntos')
def n(x): return f'{round(x):,}'.replace(',', '.')
def r(x): return d(x, 2)

pv = {p['n']: p for p in D['provs']}
ej, mq, rq, eq = C['ejido_0490201013'], C['madrid_renta'], C['rioja_dvox'], C['euskadi_dpart']
md = C['madrid_distritos']
V = {
    'VOX_TODAS': pct(C['espana']['VOX_todas']), 'N_COMP': n(C['espana']['n']), 'N_SUBEN': n(C['espana']['suben']),
    'ES_VOX0': pct(C['espana']['VOX_0']), 'ES_VOX': pct(C['espana']['VOX']),
    'P_ALMERIA': pct(pv['Almería']['v']), 'P_MURCIA': pct(pv['Murcia']['v']), 'P_RIOJA_D': pt(pv['La Rioja']['v'] - pv['La Rioja']['v0']),
    'EJ_VOX': pct(ej['VOX']), 'EJ_VOX0': pct(ej['VOX_0']), 'EJ_DVOTOS': n(ej['vVOX'] - ej['vVOX_0']), 'EJ_VOTOS0': n(ej['vVOX_0']), 'EJ_VOTOS': n(ej['vVOX']),
    'EJ_PART0': pct(ej['part_0']), 'EJ_PART': pct(ej['part']), 'EJ_FUERA': pct(ej['nacidos_fuera'], 0), 'EJ_POB': n(ej['poblacion']), 'EJ_CENSO': n(ej['censo']),
    'MAD_VOX': pct(C['madrid']['VOX_todas']), 'D_SALAMANCA': pct(md['Salamanca']['VOX']), 'D_HORTALEZA': pct(md['Hortaleza']['VOX']),
    'D_VVALLECAS': pct(md['Villa de Vallecas']['VOX']), 'D_CENTRO': pct(md['Centro']['VOX']),
    'MQ5_VOX': pct(mq['5']['VOX']), 'MQ1_VOX': pct(mq['1']['VOX']), 'MQ5_VOX0': pct(mq['5']['VOX_0']), 'MQ1_VOX0': pct(mq['1']['VOX_0']),
    'MQ1_D': pt(mq['1']['VOX'] - mq['1']['VOX_0']),
    'DD_VVALLECAS': pt(md['Villa de Vallecas']['dVOX_comp']), 'DD_PVALLECAS': pt(md['Puente de Vallecas']['dVOX_comp']), 'DD_VICALVARO': pt(md['Vicálvaro']['dVOX_comp']),
    'MAD_R_D': r(C['madrid_r_dvox_renta']), 'MAD_R_V': r(C['madrid_r_vox_renta']),
    'RI_N': n(C['rioja']['n']), 'RI_VOX0': pct(C['rioja']['VOX_0']), 'RI_VOX': pct(C['rioja']['VOX']), 'RI_PP0': pct(C['rioja']['PP_0']), 'RI_PP': pct(C['rioja']['PP']),
    'RQ5_DV': pt(rq['5']['VOX'] - rq['5']['VOX_0']), 'RQ5_DPP': pt(-(rq['5']['PP'] - rq['5']['PP_0'])).lstrip('+'),
    'RQ1_DV': pt(rq['1']['VOX'] - rq['1']['VOX_0']), 'RQ1_DPP': pt(-(rq['1']['PP'] - rq['1']['PP_0'])).lstrip('+'), 'RI_R': r(C['rioja_r_dvox_dpp']),
    'BI_VOX': pct(C['bizkaia']['VOX_todas']), 'AL_VOX': pct(C['alava']['VOX_todas']), 'BI_PART0': pct(C['bizkaia']['part_0']), 'BI_PART': pct(C['bizkaia']['part']),
    'EQ5_DV': pt(eq['5']['VOX'] - eq['5']['VOX_0']).lstrip('+'), 'EQ1_DV': pt(eq['1']['VOX'] - eq['1']['VOX_0']).lstrip('+'), 'EU_R': r(C['euskadi_r_dvox_dpart']),
}
# comprobaciones de las frases que no llevan número
assert all(md[k]['dVOX_comp'] < 0.0025 for k in ['Chamartín', 'Moncloa-Aravaca', 'Chamberí', 'Retiro']), 'menos de un cuarto de punto'
assert abs(mq['5']['VOX'] - mq['5']['VOX_0']) < 0.001, 'no creció en el quintil rico'
top = sorted(md, key=lambda k: -md[k]['VOX']); assert top[:3] == ['Salamanca', 'Hortaleza', 'Villa de Vallecas'] and min(md, key=lambda k: md[k]['VOX']) == 'Centro'
topd = sorted(md, key=lambda k: -md[k]['dVOX_comp']); assert topd[:3] == ['Villa de Vallecas', 'Puente de Vallecas', 'Vicálvaro'], topd[:3]
assert C['rioja']['n'] == C['rioja']['suben']
ps = sorted([p for p in D['provs'] if p['v0'] is not None], key=lambda p: -(p['v'] - p['v0'])); assert ps[0]['n'] == 'La Rioja'
assert sorted(D['provs'], key=lambda p: -p['v'])[0]['n'] == 'Almería' and sorted(D['provs'], key=lambda p: -p['v'])[1]['n'] == 'Murcia'
assert ej['censo'] / ej['poblacion'] < 0.4 and ej['censo'] / ej['poblacion'] > 1 / 3

# ---- gráficos pequeños de las tarjetas (SVG en línea, mismas cifras de cifras.json)
VOXC, PPC, GR = 'var(--accent)', '#2f6db5', 'color-mix(in srgb,var(--muted) 45%,transparent)'
QL = ['1.º (menos)', '2.º', '3.º', '4.º', '5.º (más)']
def fig(titulo, cuerpo, h, alt):
    return f'<figure class="g"><figcaption class="tit">{titulo}</figcaption><svg viewBox="0 0 360 {h}" role="img" aria-label="{alt}">{cuerpo}</svg></figure>'
def hbar(y, x0, w, color, op=1): return f'<rect x="{x0:.1f}" y="{y}" width="{max(w, 0):.1f}" height="11" rx="2" fill="{color}" opacity="{op}"/>'
def txt(x, y, s, cls='', anchor='start'): return f'<text x="{x:.1f}" y="{y}" class="{cls}" text-anchor="{anchor}">{s}</text>'

def g_ejido():
    filas = [('Voto a Vox', ej['VOX_0'], ej['VOX'], pct), ('Participación', ej['part_0'], ej['part'], pct), ('Votos a Vox', ej['vVOX_0'] / 400, ej['vVOX'] / 400, None)]
    out, y = '', 4
    for nom, a, b, f in filas:
        out += txt(0, y + 9, nom, 'lab')
        for k, (v, lab, op) in enumerate([(a, '2023', .45), (b, '29N', 1)]):
            yy = y + 16 + k * 15; w = v * 220 if f else v * 220
            val = f(v) if f else n(v * 400)
            out += txt(0, yy + 9, lab) + hbar(yy, 40, w, VOXC, op) + txt(44 + w, yy + 9, val, 'lab')
        y += 50
    return fig('Sección 01-013 de El Ejido', out, y, 'Voto a Vox, participación y votos en 2023 y el 29N')

def quint_bars(q, campo, titulo, alt, fmt=pct, esc=1.0):
    out = ''; mx = max(q[str(g)][campo] if isinstance(campo, str) else campo(q[str(g)]) for g in range(1, 6))
    for g in range(1, 6):
        v = q[str(g)][campo] if isinstance(campo, str) else campo(q[str(g)]); y = 4 + (g - 1) * 19; w = v / mx * 200 * esc
        out += txt(0, y + 9, QL[g - 1]) + hbar(y, 92, w, VOXC) + txt(96 + w, y + 9, fmt(v), 'lab')
    return fig(titulo, out, 100, alt)

def g_madcambio():
    lo, hi = .10, .17; X = lambda v: 92 + (v - lo) / (hi - lo) * 240; out = ''
    for g in range(1, 6):
        a, b = mq[str(g)]['VOX_0'], mq[str(g)]['VOX']; y = 4 + (g - 1) * 19
        out += txt(0, y + 9, QL[g - 1]) + f'<line x1="{X(a):.1f}" x2="{X(b):.1f}" y1="{y + 5}" y2="{y + 5}" stroke="{VOXC}" stroke-width="2"/>'
        out += f'<circle cx="{X(a):.1f}" cy="{y + 5}" r="4" fill="var(--surface)" stroke="{VOXC}" stroke-width="1.6"/><circle cx="{X(b):.1f}" cy="{y + 5}" r="4" fill="{VOXC}"/>'
        out += txt(max(X(a), X(b)) + 8, y + 9, pt(b - a).replace(' puntos', '').replace(' punto', ''), 'lab')
    out += txt(92, 108, '○ 23J   ● 29N · voto a Vox en cada grupo')
    return fig('Madrid: voto a Vox por quinto de renta, 23J y 29N', out, 112, 'Voto a Vox en 2023 y el 29N por quinto de renta en Madrid')

def g_rioja():
    out = ''; c = 175
    out += txt(c - 6, 9, '← PP pierde', '', 'end') + txt(c + 6, 9, 'Vox sube →')
    for g in range(1, 6):
        e = rq[str(g)]; dv = e['VOX'] - e['VOX_0']; dp = e['PP'] - e['PP_0']; y = 16 + (g - 1) * 19
        out += txt(0, y + 9, QL[g - 1].replace(' (menos)', ' (−)').replace(' (más)', ' (+)'))
        out += hbar(y, c, dv * 1000, VOXC) + txt(c + dv * 1000 + 4, y + 9, pt(dv).replace(' puntos', ''), 'lab')
        out += hbar(y, c + dp * 1000, -dp * 1000, PPC) + txt(c + dp * 1000 - 4, y + 9, pt(dp).replace(' puntos', ''), 'lab', 'end')
    return fig('La Rioja: grupos de secciones según cuánto subió Vox', out, 112, 'Subida de Vox y bajada del PP por quinto de subida de Vox en La Rioja')

V['G_EJIDO'] = g_ejido()
V['G_MADRID'] = quint_bars(mq, 'VOX', 'Madrid: voto a Vox el 29N por quinto de renta', 'Voto a Vox por quinto de renta en Madrid')
V['G_MADCAMBIO'] = g_madcambio()
V['G_RIOJA'] = g_rioja()
V['G_EUSKADI'] = quint_bars(eq, lambda e: e['VOX'] - e['VOX_0'], 'Bizkaia y Álava: subida de Vox según cuánto subió la participación', 'Subida de Vox por quinto de subida de la participación', fmt=lambda v: pt(v).replace(' puntos', ''))
t = (R / 'src/vox3d/plantilla.html').read_text()
t = re.sub(r'__([A-Z0-9_]+)__', lambda m: V[m.group(1)], t)
assert '__' not in re.sub(r'<script.*?</script>', '', t, flags=re.S)
out = R / 'actualidad/vox-3d-secciones-29n/index.html'; out.write_text(t)
print(out, len(t))
for k, v in V.items(): print(f'  {k:14} {v[:60]}')
