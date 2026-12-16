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
    const todos = G.cod.map((c, i) => i).filter(i => !D.prov || String(G.cod[i]).slice(0, 2) === D.prov);   // data-prov: solo esa provincia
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

// Ficha sobre un mapa municipal que es una imagen (SVG estático con sus colores de siempre): al tocar, se pasa el punto a
// longitud y latitud con la proyección del dibujo y se busca el municipio. Uso:
//   <img class="mapa-img" src="mapa.svg" data-pop="datos.json" data-proy='{"W":800,"pen":[a,b,c,d],"can":[a,b,c,d],"caja":[x0,y0,x1,y1]}'>
// con x = a·lon + b, y = c·lat + d (y «can», dentro de «caja», para el recuadro de Canarias). JSON: {t:{"28079":"texto"}}
(function () {
  const imgs = document.querySelectorAll('img[data-pop][data-proy]'); if (!imgs.length) return;
  let G = null;
  const geo = () => G || (G = fetch('/generales-2026/data/municipios-ligero.json').then(r => r.json()).then(d => {
    const P = d.poly.map(parts => parts.map(f => { const r = [[f[0] / d.S, f[1] / d.S]]; let x = f[0], y = f[1];
      for (let k = 2; k < f.length; k += 2) { x += f[k]; y += f[k + 1]; r.push([x / d.S, y / d.S]); } return r; }));
    const B = P.map(rs => { let a = 1e9, b = -1e9, c = 1e9, e = -1e9; rs.forEach(r => r.forEach(([x, y]) => { if (x < a) a = x; if (x > b) b = x; if (y < c) c = y; if (y > e) e = y; })); return [a, b, c, e]; });
    return { cod: d.cod, nombre: d.nombre, prov: d.prov, provs: d.provs, P, B };
  }));
  const dentro = (x, y, r) => { let s = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [xi, yi] = r[i], [xj, yj] = r[j];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) s = !s; } return s; };
  imgs.forEach(img => {
    const pr = JSON.parse(img.dataset.proy); let D = null;
    const caja = document.createElement('div'); caja.style.cssText = 'position:relative'; img.parentNode.insertBefore(caja, img); caja.appendChild(img);
    img.style.cursor = 'pointer';
    const fi = document.createElement('div'); fi.hidden = true;
    fi.style.cssText = 'position:absolute;z-index:5;pointer-events:none;max-width:250px;padding:6px 9px;border-radius:6px;font:14px/1.35 var(--sans,system-ui);background:var(--ink,#1a1a1a);color:var(--bg,#fff);box-shadow:0 2px 8px rgba(0,0,0,.25);white-space:pre-line';
    caja.appendChild(fi);
    const av = document.createElement('p'); av.textContent = 'Toca o pasa el ratón por un municipio para ver su dato.';
    av.style.cssText = 'font:13px var(--sans,system-ui);color:var(--muted,#767676);margin:.3rem 0 0'; caja.after(av);
    let toque = 0;
    const ver = async ev => {
      const q = ev.touches ? ev.touches[0] : ev, b = img.getBoundingClientRect(), px = q.clientX - b.left, py = q.clientY - b.top;
      const [g, dat] = await Promise.all([geo(), D || (D = fetch(img.dataset.pop).then(r => r.json()))]);
      const k = pr.W / b.width, X = px * k, Y = py * k, cj = pr.caja && X >= pr.caja[0] && X <= pr.caja[2] && Y >= pr.caja[1] && Y <= pr.caja[3];
      const [a, bb, c, d] = cj && pr.can ? pr.can : pr.pen, lon = (X - bb) / a, lat = (Y - d) / c;
      let i = -1;
      for (let n = 0; n < g.P.length && i < 0; n++) { const B = g.B[n]; if (lon < B[0] || lon > B[1] || lat < B[2] || lat > B[3]) continue;
        if (g.P[n].some(r => dentro(lon, lat, r))) i = n; }
      if (i < 0) { fi.hidden = true; return; }
      const t = dat.t[g.cod[i]];
      fi.innerHTML = `<b>${g.nombre[i]}</b> (${g.provs[g.prov[i]] || ''})\n` + (t == null ? (dat.sin || 'Sin datos') : t.replace(/&/g, '&amp;').replace(/</g, '&lt;'));
      fi.hidden = false; const w = fi.offsetWidth, h = fi.offsetHeight;
      fi.style.left = Math.min(Math.max(0, px - w / 2), b.width - w) + 'px'; fi.style.top = (py - h - 12 < 0 ? py + 16 : py - h - 12) + 'px';
    };
    img.addEventListener('touchstart', ev => { toque = Date.now(); ver(ev); }, { passive: true });
    img.addEventListener('click', ev => { if (Date.now() - toque > 800) ver(ev); });
    let ult = 0; img.addEventListener('mousemove', ev => { const t = Date.now(); if (t - toque > 800 && t - ult > 60) { ult = t; ver(ev); } });
    img.addEventListener('mouseleave', () => { if (Date.now() - toque > 1500) fi.hidden = true; });
    document.addEventListener('touchstart', ev => { if (!caja.contains(ev.target)) fi.hidden = true; }, { passive: true });
  });
})();
