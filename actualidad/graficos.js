// Ventanas emergentes de los gráficos de las piezas de Actualidad (Nacho, 30-11: «Lo de los mapas con popup tiene que ser
// en todas las piezas de actualidad. También tienen que tener popup los gráficos de dispersión»). El dato de cada provincia,
// municipio, sección o punto va en el <title> de su elemento del SVG, que el navegador solo enseña al pasar el ratón: aquí,
// con un toque (móvil) o un clic, se muestra en una etiqueta junto al dedo y se resalta el elemento. Otro toque fuera, o hacer
// scroll, la quita. Se carga en todas las piezas (actualidad/src/construir.py, CF).
(function () {
  let tip = null, sel = null;
  const quita = () => { if (tip) tip.hidden = true; if (sel) { sel.style.stroke = sel.dataset.ts || ''; sel.style.strokeWidth = sel.dataset.tw || ''; sel = null; } };
  document.addEventListener('click', ev => {
    let el = ev.target, t = null;
    if (!(el.closest && el.closest('figure svg'))) { quita(); return; }
    for (; el && el.tagName.toLowerCase() !== 'svg'; el = el.parentNode) { t = [...el.children].find(c => c.tagName.toLowerCase() === 'title'); if (t) break; }
    if (!t) { quita(); return; }
    quita();
    if (!tip) {
      tip = document.createElement('div'); tip.setAttribute('role', 'status');
      tip.style.cssText = 'position:absolute;z-index:50;max-width:260px;padding:6px 9px;border-radius:6px;font:600 14px/1.3 var(--sans,system-ui);'
        + 'background:var(--ink,#1a1a1a);color:var(--bg,#fff);box-shadow:0 2px 8px rgba(0,0,0,.25);pointer-events:none';
      document.body.appendChild(tip);
    }
    tip.textContent = t.textContent; tip.hidden = false;
    sel = el; el.dataset.ts = el.style.stroke; el.dataset.tw = el.style.strokeWidth; el.style.stroke = 'var(--ink,#1a1a1a)'; el.style.strokeWidth = '1.6';
    const w = tip.offsetWidth, x = Math.min(Math.max(8, ev.pageX - w / 2), document.documentElement.clientWidth - w - 8);
    tip.style.left = x + 'px'; tip.style.top = (ev.pageY - tip.offsetHeight - 14) + 'px';
  });
  addEventListener('scroll', () => { if (tip && !tip.hidden) quita(); }, { passive: true });
})();


// Mapa municipal interactivo, en lugar de los mapas estáticos en SVG o PNG (Nacho, 30-11). Uso, dentro de la figura de la pieza,
// que ya lleva su leyenda: <div class="mapa-mun" data-src="../datos-x/mapa.json" data-alt="descripción"></div>
// JSON: {col:{clase:color}, col_oscuro:{clase:color}, v:{"28079":clase}, t:{"28079":"texto de la ficha, líneas con \n"}}
// La geometría es la del mapa de la portada (generales-2026/data/municipios-ligero.json; Canarias ya desplazada).
(function () {
  const figs = document.querySelectorAll('.mapa-mun'); if (!figs.length) return;
  const css = document.createElement('style');
  css.textContent = '.mapa-mun .mm-caja{position:relative;touch-action:pan-y}.mapa-mun canvas{display:block;width:100%;cursor:pointer}'
    + '.mapa-mun .mm-ley{display:flex;flex-wrap:wrap;gap:.2rem .8rem;font:13px/1.3 var(--sans,system-ui);margin:.5rem 0}.mapa-mun .mm-ley i{display:inline-block;width:12px;height:12px;border-radius:2px;margin-right:.3rem;vertical-align:-1px}'
    + '.mapa-mun .mm-ficha{position:absolute;z-index:5;pointer-events:none;max-width:240px;padding:6px 9px;border-radius:6px;font:14px/1.35 var(--sans,system-ui);background:var(--ink,#1a1a1a);color:var(--bg,#fff);box-shadow:0 2px 8px rgba(0,0,0,.25);white-space:pre-line}'
    + '.mapa-mun .mm-ficha b{font-weight:700}.mapa-mun .mm-aviso{font:13px var(--sans,system-ui);color:var(--muted,#767676);margin:.3rem 0 0}';
  document.head.appendChild(css);
  let GEO = null;
  const geo = () => GEO || (GEO = fetch('/generales-2026/data/municipios-ligero.json').then(r => r.json()).then(d => {
    const P = d.poly.map(parts => parts.map(f => { const r = [[f[0] / d.S, f[1] / d.S]]; let x = f[0], y = f[1];
      for (let k = 2; k < f.length; k += 2) { x += f[k]; y += f[k + 1]; r.push([x / d.S, y / d.S]); } return r; }));
    return { cod: d.cod, nombre: d.nombre, prov: d.prov, provs: d.provs, P };
  }));
  const K = Math.cos(40 * Math.PI / 180);
  async function pinta(fig) {
    const [G, D] = await Promise.all([geo(), fetch(fig.dataset.src).then(r => r.json())]);
    fig.insertAdjacentHTML('beforeend', '<div class="mm-caja"><canvas role="img" aria-label="' + (fig.dataset.alt || '').replace(/"/g, '&quot;') + '"></canvas><div class="mm-ficha" hidden></div></div>'
      + '<p class="mm-aviso">Toca o pasa el ratón por un municipio para ver su dato.</p>');
    const cv = fig.querySelector('canvas'), fi = fig.querySelector('.mm-ficha'), caja = fig.querySelector('.mm-caja');
    const todos = G.cod.map((c, i) => i);
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    todos.forEach(i => G.P[i].forEach(r => r.forEach(([x, y]) => { x *= K; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; })));
    const osc = document.documentElement.dataset.theme === 'dark' || (document.documentElement.dataset.theme !== 'light' && matchMedia('(prefers-color-scheme: dark)').matches);
    const COL = (osc && D.col_oscuro) || D.col || {};
    let paths = [], esc = 1, W = 0, H = 0;
    const dib = () => {
      W = caja.clientWidth; H = Math.round(W * (y1 - y0) / (x1 - x0)); const dpr = window.devicePixelRatio || 1;
      cv.width = W * dpr; cv.height = H * dpr; cv.style.height = H + 'px'; esc = W / (x1 - x0);
      const c = cv.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, W, H);
      const bg = getComputedStyle(document.body).getPropertyValue('--bg').trim() || '#fff', nd = getComputedStyle(document.body).getPropertyValue('--nodata').trim() || '#d9d6cf';
      paths = [];
      todos.forEach(i => { const p = new Path2D(); G.P[i].forEach(r => r.forEach(([x, y], k) => { const X = (x * K - x0) * esc, Y = (y1 - y) * esc; k ? p.lineTo(X, Y) : p.moveTo(X, Y); }));
        const v = D.v[G.cod[i]]; c.fillStyle = (v != null && COL[v]) || nd; c.fill(p); paths.push([i, p]); });
      c.strokeStyle = bg; c.lineWidth = .25; paths.forEach(([, p]) => c.stroke(p));
    };
    dib(); let rw = W; addEventListener('resize', () => { if (caja.clientWidth !== rw) { rw = caja.clientWidth; dib(); } });
    let sel = -1;
    const ver = ev => {
      const b = cv.getBoundingClientRect(), q = ev.touches ? ev.touches[0] : ev, x = q.clientX - b.left, y = q.clientY - b.top;
      const c = cv.getContext('2d'), dpr = window.devicePixelRatio || 1; c.save(); c.setTransform(dpr, 0, 0, dpr, 0, 0);
      const hit = paths.find(([, p]) => c.isPointInPath(p, x * dpr, y * dpr)); c.restore();
      if (!hit) { fi.hidden = true; return; }
      const i = hit[0], cod = G.cod[i], t = D.t[cod];
      fi.innerHTML = `<b>${G.nombre[i]}</b> (${G.provs[G.prov[i]] || ''})\n` + (t == null ? 'Sin datos' : t.replace(/&/g, '&amp;').replace(/</g, '&lt;')); fi.hidden = false;
      const w = fi.offsetWidth, h = fi.offsetHeight; fi.style.left = Math.min(Math.max(0, x - w / 2), W - w) + 'px'; fi.style.top = (y - h - 12 < 0 ? y + 16 : y - h - 12) + 'px';
    };
    let toque = 0;
    cv.addEventListener('touchstart', ev => { toque = Date.now(); ver(ev); }, { passive: true });
    cv.addEventListener('mousemove', ev => { if (Date.now() - toque > 800) ver(ev); }); cv.addEventListener('click', ev => { if (Date.now() - toque > 800) ver(ev); });
    cv.addEventListener('mouseleave', () => { if (Date.now() - toque > 1500) fi.hidden = true; });
    document.addEventListener('touchstart', ev => { if (!caja.contains(ev.target)) fi.hidden = true; }, { passive: true });
  }
  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { io.unobserve(e.target); pinta(e.target).catch(() => {}); } }), { rootMargin: '400px' }) : null;
  figs.forEach(f => io ? io.observe(f) : pinta(f).catch(() => {}));
})();
