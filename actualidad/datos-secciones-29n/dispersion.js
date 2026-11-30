// Gráfico de dispersión por sección censal (mapaelectoral.es). Un punto por sección, color del partido, área según censo,
// recta de tendencia ponderada con su r, 3-5 secciones señaladas y ficha al pasar el ratón o tocar (punto más cercano).
// Uso: <figure class="disp" data-src="datos/renta-pp.json"></figure>  + <script src="dispersion.js" defer></script>
// JSON: {titulo, x:{nombre, unidad:'pct'|'eur'|'num'}, y:{nombre, unidad, cambio:bool}, color, r, recta:[a,b],
//        p:[[x,y,censo,idNombre],...], nombres:[...], marcas:[[i, 'texto'],...], rango:[x0,x1,y0,y1], nota}
(() => {
  const css = `
  .disp{margin:1.6rem 0;font-family:var(--sans,'IBM Plex Sans',system-ui,sans-serif);color:var(--ink,#1a1a1a)}
  .disp .d-tit{font-weight:600;font-size:1.02rem;line-height:1.3;margin:0 0 .15rem}
  .disp .d-sub{color:var(--muted,#767676);font-size:.86rem;margin:0 0 .6rem;line-height:1.35}
  .disp .d-sub b{color:var(--ink,#1a1a1a);font-weight:600}
  .disp .d-caja{position:relative;width:100%;touch-action:pan-y}
  .disp canvas{display:block;width:100%}
  .disp svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible;pointer-events:none}
  .disp .d-eje{font:11px var(--mono,'IBM Plex Mono',ui-monospace,monospace);fill:var(--muted,#767676)}
  .disp .d-et{font:600 11.5px var(--sans,'IBM Plex Sans',system-ui,sans-serif);fill:var(--ink,#1a1a1a);paint-order:stroke;stroke:var(--surface,#fff);stroke-width:3.5px;stroke-linejoin:round}
  .disp .d-ficha{position:absolute;pointer-events:none;background:var(--surface,#fff);border:1px solid var(--line,#e3dfd6);border-radius:6px;
    padding:.45rem .6rem;font-size:.8rem;line-height:1.35;box-shadow:0 4px 14px rgba(0,0,0,.12);max-width:230px;opacity:0;transition:opacity .12s}
  .disp .d-ficha b{display:block;font-size:.85rem}
  .disp .d-ficha span{color:var(--muted,#767676)}
  .disp figcaption{color:var(--muted,#767676);font-size:.78rem;margin-top:.5rem;line-height:1.4}
  .disp .d-tabla{font-size:.8rem;margin-top:.3rem}.disp .d-tabla summary{cursor:pointer;color:var(--muted,#767676)}
  .disp table{border-collapse:collapse;width:100%;margin-top:.4rem;font-variant-numeric:tabular-nums}
  .disp td,.disp th{padding:.2rem .4rem;border-bottom:1px solid var(--line,#e3dfd6);text-align:right}.disp td:first-child,.disp th:first-child{text-align:left}`;
  const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  const cache = {}; const json = u => cache[u] ||= fetch(u).then(r => r.json());
  const nf = (d) => new Intl.NumberFormat('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d, useGrouping: 'always' });
  const fmt = (u, v, cambio, corto) => {
    if (u === 'pct') { const s = nf(corto ? 0 : 1).format(v * (cambio ? 100 : 100)); return cambio ? (v > 0 ? '+' : v < 0 ? '−' : '') + s.replace('-', '') + ' pt' : s + ' %'; }
    if (u === 'eur') return nf(0).format(v) + (corto ? '' : ' €');
    return nf(Math.abs(v) < 10 ? 1 : 0).format(v);
  };
  const ticks = (a, b, n) => { const s = (b - a) / n, m = Math.pow(10, Math.floor(Math.log10(s))), e = s / m, p = (e >= 5 ? 10 : e >= 2 ? 5 : e >= 1 ? 2 : 1) * m;
    const o = []; for (let v = Math.ceil(a / p) * p; v <= b + 1e-9; v += p) o.push(+v.toFixed(10)); return o; };
  const varCss = (el, k, d) => getComputedStyle(el).getPropertyValue(k).trim() || d;

  function pinta(fig, D) {
    fig.style.minHeight = ''; fig.innerHTML = `<p class="d-tit"></p><p class="d-sub"></p><div class="d-caja"><canvas></canvas><svg></svg><div class="d-ficha"></div></div><figcaption></figcaption>`;
    fig.querySelector('.d-tit').textContent = D.titulo;
    fig.querySelector('.d-sub').innerHTML = D.subtitulo || '';
    fig.querySelector('figcaption').innerHTML = D.nota || '';
    const caja = fig.querySelector('.d-caja'), cv = fig.querySelector('canvas'), svg = fig.querySelector('svg'), ficha = fig.querySelector('.d-ficha');
    const [x0, x1, y0, y1] = D.rango; const P = D.p || D.cx.map((v, k) => [v, D.cy[k], D.cw[k], D.ci[k]]); const wmax = Math.max(...P.map(p => p[2]));
    let geo = null;
    const dibuja = () => {
      const W = caja.clientWidth, movil = W < 560, H = Math.round(movil ? W * 1.05 : Math.min(W * .62, 520));
      const m = { t: 22, r: movil ? 10 : 18, b: 38, l: movil ? 40 : 48 };
      caja.style.height = H + 'px'; const dpr = window.devicePixelRatio || 1;
      cv.width = W * dpr; cv.height = H * dpr; cv.style.height = H + 'px';
      const sx = v => m.l + (v - x0) / (x1 - x0) * (W - m.l - m.r), sy = v => H - m.b - (v - y0) / (y1 - y0) * (H - m.t - m.b);
      const ctx = cv.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      const linea = varCss(fig, '--line', '#e3dfd6'), ink = varCss(fig, '--ink', '#1a1a1a');
      // rejilla
      const tx = ticks(x0, x1, movil ? 4 : 6), ty = ticks(y0, y1, movil ? 5 : 6);
      ctx.strokeStyle = linea; ctx.lineWidth = 1;
      ty.forEach(v => { ctx.beginPath(); ctx.moveTo(m.l, Math.round(sy(v)) + .5); ctx.lineTo(W - m.r, Math.round(sy(v)) + .5); ctx.stroke(); });
      if (D.y.cambio && y0 < 0 && y1 > 0) { ctx.strokeStyle = varCss(fig, '--muted', '#767676'); ctx.beginPath(); ctx.moveTo(m.l, Math.round(sy(0)) + .5); ctx.lineTo(W - m.r, Math.round(sy(0)) + .5); ctx.stroke(); }
      // puntos (los grandes primero, para que los pequeños no queden tapados)
      const rmax = movil ? 3.4 : 4.6, alfa = P.length > 15000 ? (movil ? .16 : .2) : P.length > 3000 ? .35 : .55;
      ctx.fillStyle = D.color; ctx.globalAlpha = alfa;
      const dentro = p => p[0] >= x0 && p[0] <= x1 && p[1] >= y0 && p[1] <= y1;
      const pts = P.map((p, i) => [sx(p[0]), sy(p[1]), Math.max(1, rmax * Math.sqrt(p[2] / wmax)), i, dentro(p)]);
      pts.filter(q => q[4]).sort((a, b) => b[2] - a[2]).forEach(([X, Y, r]) => { ctx.beginPath(); ctx.arc(X, Y, r, 0, 6.283); ctx.fill(); });
      ctx.globalAlpha = 1;
      // recta de tendencia (MCO ponderada por censo), con halo del color de fondo
      if (D.recta) {
        const [a, b] = D.recta; let xa = x0, xb = x1;
        if (b) { const xs = [(y0 - a) / b, (y1 - a) / b].sort((u, v) => u - v); xa = Math.max(x0, xs[0]); xb = Math.min(x1, xs[1]); }
        ctx.save(); ctx.beginPath(); ctx.rect(m.l, m.t, W - m.l - m.r, H - m.t - m.b); ctx.clip();
        ctx.lineCap = 'round';
        ctx.strokeStyle = varCss(fig, '--surface', '#fff'); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(sx(xa), sy(a + b * xa)); ctx.lineTo(sx(xb), sy(a + b * xb)); ctx.stroke();
        ctx.strokeStyle = ink; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(sx(xa), sy(a + b * xa)); ctx.lineTo(sx(xb), sy(a + b * xb)); ctx.stroke();
        ctx.restore();
      }
      // ejes y etiquetas (SVG, para texto nítido)
      let s = '';
      ty.forEach(v => s += `<text class="d-eje" x="${m.l - 6}" y="${sy(v) + 4}" text-anchor="end">${fmt(D.y.unidad, v, D.y.cambio, true)}</text>`);
      tx.forEach(v => s += `<text class="d-eje" x="${sx(v)}" y="${H - m.b + 16}" text-anchor="middle">${fmt(D.x.unidad, v, false, true)}</text>`);
      s += `<text class="d-eje" x="${W - m.r}" y="${H - 4}" text-anchor="end">${D.x.nombre} →</text>`;
      s += `<text class="d-eje" x="${m.l}" y="${m.t - 2}" text-anchor="start">↑ ${D.y.corto || D.y.nombre}</text>`;
      // secciones señaladas: anillo + texto, evitando que se pisen
      const usadas = [];
      (D.marcas || []).slice(0, movil ? 3 : 5).forEach(([i, t]) => {
        const q = pts[i]; if (!q || !q[4]) return; const [X, Y, r] = q;
        const ancho = t.length * 6.3, dx = X + ancho + r + 8 > W - m.r ? -1 : 1;
        const caja = y => dx > 0 ? [X + r + 3, X + r + 3 + ancho, y - 11, y + 3] : [X - r - 3 - ancho, X - r - 3, y - 11, y + 3];
        const choca = b => usadas.some(u => b[0] < u[1] && b[1] > u[0] && b[2] < u[3] && b[3] > u[2]);
        let ty2 = Y < m.t + 30 ? Y + r + 14 : Y - r - 5;
        for (let k = 1; k < 12 && choca(caja(ty2)); k++) ty2 = (Y - r - 5) + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * 15;
        ty2 = Math.min(Math.max(ty2, m.t + 12), H - m.b - 4); usadas.push(caja(ty2));
        s += `<circle cx="${X}" cy="${Y}" r="${Math.max(r, 3.5) + 2}" fill="none" stroke="${ink}" stroke-width="1.5"/>`;
        s += `<text class="d-et" x="${X + dx * (r + 3)}" y="${ty2}" text-anchor="${dx < 0 ? 'end' : 'start'}">${t}</text>`;
      });
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.innerHTML = s;
      // rejilla de búsqueda del punto más cercano
      const G = new Map(), c = 24; pts.forEach(p => { const k = (p[0] / c | 0) + ',' + (p[1] / c | 0); (G.get(k) || G.set(k, []).get(k)).push(p); });
      geo = { G, c, W, H };
    };
    const busca = (X, Y) => { if (!geo) return null; let best = null, bd = 26 * 26; const { G, c } = geo, gx = X / c | 0, gy = Y / c | 0;
      for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const p of G.get((gx + i) + ',' + (gy + j)) || []) { const d = (p[0] - X) ** 2 + (p[1] - Y) ** 2; if (d < bd) { bd = d; best = p; } }
      return best; };
    let anillo = null;
    const mueve = e => {
      const b = caja.getBoundingClientRect(), t = e.touches ? e.touches[0] : e, X = t.clientX - b.left, Y = t.clientY - b.top, p = busca(X, Y);
      if (anillo) { anillo.remove(); anillo = null; }
      if (!p) { ficha.style.opacity = 0; return; }
      const d = P[p[3]];
      if (!D.nombres && D.nombres_src && !D._pidiendo) { D._pidiendo = 1; json(new URL(D.nombres_src, D._base).href).then(n => { D.nombres = n; }); }
      ficha.innerHTML = `<b>${D.nombres ? D.nombres[d[3]] : 'Sección'}</b>${D.y.nombre}: ${fmt(D.y.unidad, d[1], D.y.cambio)}<br>${D.x.nombre}: ${fmt(D.x.unidad, d[0])}<br><span>${nf(0).format(d[2])} electores</span>`;
      const fw = ficha.offsetWidth || 200; ficha.style.left = Math.min(Math.max(p[0] + 12, 0), geo.W - fw - 4) + 'px'; ficha.style.top = Math.max(p[1] - 70, 0) + 'px'; ficha.style.opacity = 1;
      anillo = document.createElementNS('http://www.w3.org/2000/svg', 'circle'); anillo.setAttribute('cx', p[0]); anillo.setAttribute('cy', p[1]); anillo.setAttribute('r', p[2] + 3);
      anillo.setAttribute('fill', 'none'); anillo.setAttribute('stroke', varCss(fig, '--ink', '#1a1a1a')); anillo.setAttribute('stroke-width', 2); svg.appendChild(anillo);
    };
    caja.addEventListener('mousemove', mueve); caja.addEventListener('touchstart', mueve, { passive: true });
    caja.addEventListener('mouseleave', () => { ficha.style.opacity = 0; if (anillo) { anillo.remove(); anillo = null; } });
    // tabla accesible: quintiles
    if (D.quintiles) {
      const det = document.createElement('details'); det.className = 'd-tabla';
      det.innerHTML = `<summary>Ver en tabla</summary><table><tr><th>${D.x.nombre}</th><th>Secciones</th><th>${D.y.nombre}</th></tr>` +
        D.quintiles.map(q => `<tr><td>${q[0]}</td><td>${nf(0).format(q[1])}</td><td>${fmt(D.y.unidad, q[2], D.y.cambio)}</td></tr>`).join('') + '</table>';
      fig.appendChild(det);
    }
    dibuja(); let to; new ResizeObserver(() => { clearTimeout(to); to = setTimeout(dibuja, 80); }).observe(caja);
    matchMedia('(prefers-color-scheme: dark)').addEventListener('change', dibuja);
  }
  const carga = f => json(f.dataset.src).then(D => pinta(f, { ...D, _base: new URL(f.dataset.src, location.href).href }));
  const todas = () => {
    const figs = document.querySelectorAll('figure.disp[data-src]');
    if (!('IntersectionObserver' in window)) return figs.forEach(carga);
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { io.unobserve(e.target); carga(e.target); } }), { rootMargin: '600px 0px' });
    figs.forEach(f => { f.style.minHeight = '420px'; io.observe(f); });
  };
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', todas) : todas();
  window.dispersion = pinta;
})();
