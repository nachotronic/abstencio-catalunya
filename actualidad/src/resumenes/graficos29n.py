"""Gráficos de los reportajes del 29N que no están en comun.py: dispersión (SVG estático, con ventana emergente por punto
mediante POP_JS de comun.py) y barras de antes/después en pares con colores de partido."""
import math

from comun import esc, n


def _ticks(a, b, k=5):
    paso = (b - a) / k
    m = 10 ** math.floor(math.log10(paso)) if paso > 0 else 1
    paso = min((x * m for x in (1, 2, 2.5, 5, 10)), key=lambda x: abs(x - paso))
    t0 = math.ceil(a / paso) * paso
    out = []
    while t0 <= b + 1e-9:
        out.append(round(t0, 6)); t0 += paso
    return out


def dispersion(puntos, etiqueta, xlab, ylab, pop=None, W=640, H=420, x0=None, x1=None, y0=None, y1=None, fx=None, fy=None,
               rotulos=(), cero_y=False, diagonal=False, radio=None):
    """puntos: [(x, y, color, clave, peso)]. pop: nombre del grupo de ventanas (D.POP[pop][clave]).
    rotulos: claves que llevan su nombre escrito (nombres[clave] en el 6.º elemento opcional del punto).
    radio: si se da, el radio crece con la raíz del peso (máximo `radio` píxeles)."""
    fx = fx or (lambda v: n(v, 0)); fy = fy or (lambda v: n(v, 0))
    xs = [p[0] for p in puntos]; ys = [p[1] for p in puntos]
    x0 = min(xs) if x0 is None else x0; x1 = max(xs) if x1 is None else x1
    y0 = min(ys) if y0 is None else y0; y1 = max(ys) if y1 is None else y1
    ml, mr, mt, mb = 46, 12, 12, 40
    X = lambda v: ml + (v - x0) / (x1 - x0) * (W - ml - mr)
    Y = lambda v: H - mb - (v - y0) / (y1 - y0) * (H - mt - mb)
    pmax = max((p[4] for p in puntos), default=1) or 1
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(etiqueta)}"' + (f' data-pop="{pop}"' if pop else '') + '>']
    for t in _ticks(x0, x1):
        out.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{mt}" y2="{H - mb}" stroke="var(--grid)"/><text x="{X(t):.1f}" y="{H - mb + 16}" text-anchor="middle">{esc(fx(t))}</text>')
    for t in _ticks(y0, y1):
        out.append(f'<line x1="{ml}" x2="{W - mr}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="var(--grid)"/><text x="{ml - 6}" y="{Y(t) + 4:.1f}" text-anchor="end">{esc(fy(t))}</text>')
    if cero_y and y0 < 0 < y1:
        out.append(f'<line x1="{ml}" x2="{W - mr}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="var(--fg)" stroke-width="1"/>')
    if diagonal:
        a, b = max(x0, y0), min(x1, y1)
        out.append(f'<line x1="{X(a):.1f}" y1="{Y(a):.1f}" x2="{X(b):.1f}" y2="{Y(b):.1f}" stroke="var(--fg)" stroke-dasharray="4 3"/>')
    out.append(f'<text x="{(ml + W - mr) / 2:.0f}" y="{H - 4}" text-anchor="middle" class="lab">{esc(xlab)}</text>')
    out.append(f'<text transform="translate(12 {(mt + H - mb) / 2:.0f}) rotate(-90)" text-anchor="middle" class="lab">{esc(ylab)}</text>')
    orden = sorted(puntos, key=lambda p: -p[4])
    for p in orden:
        x, y, c, k, w = p[:5]
        if not (x0 <= x <= x1 and y0 <= y <= y1):
            continue
        r = 2.6 if not radio else max(1.6, radio * math.sqrt(w / pmax))
        out.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{r:.1f}" fill="{c}" fill-opacity=".72" stroke="var(--bg)" stroke-width=".4" data-k="{esc(k)}"/>')
    for p in puntos:
        if p[3] in rotulos and len(p) > 5:
            out.append(f'<text x="{X(p[0]) + 5:.1f}" y="{Y(p[1]) - 5:.1f}" class="lab" style="paint-order:stroke;stroke:var(--bg);stroke-width:3px">{esc(p[5])}</text>')
    out.append('</svg>')
    return ''.join(out)
