// Mapa interactivo de las 36.000 secciones censales (mapaelectoral.es). Canvas; ficha al pasar el ratón o tocar;
// botones para saltar a España y a las grandes ciudades; arrastrar para mover, rueda o botones +/− para acercar.
// Uso: <figure class="mapa-sec" data-src="../datos-secciones-29n/mapa__PP.json"></figure> + <script src="mapa-secciones.js" defer>
// JSON del mapa: {titulo, leyenda:[[etq,color]], paleta:[...], v:[índice de color por sección, -1 sin dato], vistas:[[nombre, mun|null]], nota,
//                 geo:'geo_secciones.json', pop:'pop_secciones.json'[, dato:{pre, etq:[…], v:[[…]|null]}]} (geo y pop, relativos al JSON y compartidos por todos los mapas)
(() => {
  const css = `
  .mapa-sec{margin:1.8rem 0;font-family:var(--ui,var(--sans,system-ui,sans-serif));color:var(--fg,var(--ink,#1a1a1a))}
  .mapa-sec .m-tit{font-weight:600;font-size:1.1rem;line-height:1.3;margin:0 0 .35rem}
  .mapa-sec .m-ley{display:flex;flex-wrap:wrap;gap:.25rem .8rem;font-size:.85rem;margin:0 0 .5rem;color:var(--fg,#1a1a1a)}
  .mapa-sec .m-ley span{display:inline-flex;align-items:center;gap:.3rem}.mapa-sec .m-ley i{width:12px;height:12px;border-radius:2px;display:inline-block}
  .mapa-sec .m-ley.continua{gap:0}.mapa-sec .m-ley.continua span{flex-direction:column;align-items:flex-start;gap:.15rem;font-size:.78rem}
  .mapa-sec .m-ley.continua i{width:34px;height:10px;border-radius:0}.mapa-sec .m-ley.continua span{white-space:nowrap}.mapa-sec .m-ley.continua span.m-nd{margin-left:2.4rem}
  .mapa-sec .m-ley i.nd{background:repeating-linear-gradient(135deg,var(--muted,#999) 0 1px,transparent 1px 4px);opacity:.6}
  .mapa-sec .m-bot{display:flex;flex-wrap:wrap;gap:.3rem;margin:0 0 .5rem}
  .mapa-sec .m-bot button{font:inherit;font-size:.82rem;padding:.2rem .55rem;border:1px solid var(--rule,var(--line,#ddd));background:var(--bg,#fff);color:var(--fg,#1a1a1a);border-radius:999px;cursor:pointer}
  .mapa-sec .m-bot button[aria-pressed=true]{background:var(--fg,#1a1a1a);color:var(--bg,#fff);border-color:var(--fg,#1a1a1a)}
  .mapa-sec .m-caja{position:relative;width:100%;touch-action:none;border-radius:6px;overflow:hidden;cursor:grab;background:var(--bg,#fff)}
  .mapa-sec canvas{display:block;width:100%}
  .mapa-sec .m-zoom{position:absolute;right:8px;top:8px;display:flex;flex-direction:column;gap:4px}
  .mapa-sec .m-zoom button{width:30px;height:30px;font-size:18px;line-height:1;border:1px solid var(--rule,#ddd);background:var(--bg,#fff);color:var(--fg,#1a1a1a);border-radius:6px;cursor:pointer}
  .mapa-sec .m-ficha{position:absolute;pointer-events:none;background:var(--bg,#fff);border:1px solid var(--rule,#ddd);border-radius:6px;padding:.45rem .6rem;
    font-size:.78rem;line-height:1.35;box-shadow:0 4px 14px rgba(0,0,0,.14);min-width:190px;max-width:min(310px,calc(100% - 8px));opacity:0;transition:opacity .1s;z-index:3}
  .mapa-sec .m-ficha b{display:block;font-size:.86rem;margin-bottom:.15rem}.mapa-sec .m-ficha .g{color:var(--muted,#767676)}
  .mapa-sec .m-ficha table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;margin-top:.2rem}
  .mapa-sec .m-ficha td{padding:.05rem .15rem;border:0;text-align:right;white-space:nowrap}.mapa-sec .m-ficha td:first-child{text-align:left}
  .mapa-sec .m-ficha .m-pie{display:block;white-space:normal;margin-top:.15rem}
  .mapa-sec .m-ficha i{width:9px;height:9px;border-radius:50%;display:inline-block;margin-right:.3rem}
  .mapa-sec figcaption{color:var(--muted,#767676);font-size:.78rem;margin-top:.5rem;line-height:1.4}
  .mapa-sec .m-carga{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:var(--muted,#767676);font-size:.85rem}`;
  const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  const cache = {}; const json = u => cache[u] ||= fetch(u).then(r => r.json());
  const K = Math.cos(40 * Math.PI / 180);
  const nf = d => new Intl.NumberFormat('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d, useGrouping: 'always' });
  let GEO = null;
  function prepara(g) {   // anillos decodificados (lon*K, lat) + caja de cada sección + rejilla para buscar
    const S = g.S, secs = g.p.map(partes => partes.map(f => { const a = new Float32Array(f.length); let x = 0, y = 0;
      for (let k = 0; k < f.length; k += 2) { x += f[k]; y += f[k + 1]; a[k] = x / S * K; a[k + 1] = y / S; } return a; }));
    const caja = secs.map(an => { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; an.forEach(a => { for (let k = 0; k < a.length; k += 2) { const x = a[k], y = a[k + 1];
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } }); return [x0, y0, x1, y1]; });
    const R = 0.05, rej = new Map();
    caja.forEach((c, i) => { for (let gx = Math.floor(c[0] / R); gx <= Math.floor(c[2] / R); gx++) for (let gy = Math.floor(c[1] / R); gy <= Math.floor(c[3] / R); gy++) {
      const k = gx + ',' + gy; (rej.get(k) || rej.set(k, []).get(k)).push(i); } });
    const mun = {}; g.cod.forEach((c, i) => { const m = c.slice(0, 5), b = caja[i]; const o = mun[m] ||= [1e9, 1e9, -1e9, -1e9];
      o[0] = Math.min(o[0], b[0]); o[1] = Math.min(o[1], b[1]); o[2] = Math.max(o[2], b[2]); o[3] = Math.max(o[3], b[3]); });
    let t = [1e9, 1e9, -1e9, -1e9]; caja.forEach(b => { t = [Math.min(t[0], b[0]), Math.min(t[1], b[1]), Math.max(t[2], b[2]), Math.max(t[3], b[3])]; });
    return { cod: g.cod, secs, caja, rej, R, mun, total: t };
  }
  const dentro = (a, x, y) => { let c = false; for (let i = 0, j = a.length - 2; i < a.length; j = i, i += 2) {
    const xi = a[i], yi = a[i + 1], xj = a[j], yj = a[j + 1]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; };

  function pinta(fig, M, base) {
    fig.style.minHeight = '';
    fig.innerHTML = `<p class="m-tit"></p><div class="m-ley"></div><div class="m-bot"></div><div class="m-caja"><canvas></canvas><div class="m-zoom"><button aria-label="Acercar">+</button><button aria-label="Alejar">−</button></div><div class="m-ficha"></div></div><figcaption></figcaption>`;
    fig.querySelector('.m-tit').textContent = M.titulo; fig.querySelector('figcaption').innerHTML = M.nota || '';
    const ley = fig.querySelector('.m-ley'); if (M.leyenda.length > 6 && M.leyenda.some(l => !l[0])) ley.classList.add('continua');
    const caja = fig.querySelector('.m-caja'), cv = fig.querySelector('canvas'), ficha = fig.querySelector('.m-ficha'), bot = fig.querySelector('.m-bot');
    const G = GEO; let vista = G.total.slice(), W = 0, H = 0, sel = -1, POP = null;
    const fondo = getComputedStyle(fig).getPropertyValue('--bg').trim() || '#fff', oscuro = (() => { const t = document.createElement('canvas').getContext('2d'); t.fillStyle = fondo; const h = t.fillStyle; if (h[0] !== '#') return false; const n = parseInt(h.slice(1), 16); return ((n >> 16) * .3 + (n >> 8 & 255) * .59 + (n & 255) * .11) < 110; })(), PAL = (oscuro && M.paleta_oscuro) || M.paleta, rayas = getComputedStyle(fig).getPropertyValue('--muted').trim() || '#999';
    ley.innerHTML = M.leyenda.map(([e, c], j) => `<span><i style="background:${PAL[j] || c}"></i>${e}</span>`).join('') + `<span class="m-nd"><i class="nd"></i>Sin dato</span>`;
    const nd = (() => { const t = document.createElement('canvas'); t.width = t.height = 6; const x = t.getContext('2d'); x.fillStyle = fondo; x.fillRect(0, 0, 6, 6);
      x.strokeStyle = rayas; x.globalAlpha = .55; x.lineWidth = .8; x.beginPath(); x.moveTo(0, 6); x.lineTo(6, 0); x.moveTo(-1, 1); x.lineTo(1, -1); x.moveTo(5, 7); x.lineTo(7, 5); x.stroke(); return x.createPattern ? cv.getContext('2d').createPattern(t, 'repeat') : '#ddd'; })();
    const ajusta = b => { const pad = .04 * Math.max(b[2] - b[0], b[3] - b[1]); return [b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad]; };
    const escala = () => Math.min(W / (vista[2] - vista[0]), H / (vista[3] - vista[1]));
    const tr = () => { const s = escala(), ox = (W - (vista[2] - vista[0]) * s) / 2, oy = (H - (vista[3] - vista[1]) * s) / 2;
      return [x => ox + (x - vista[0]) * s, y => H - oy - (y - vista[1]) * s, s, ox, oy]; };
    // El mapa base se pinta una vez por vista y tamaño en un lienzo aparte; tocar una sección solo repinta su contorno.
    // En vista amplia los vértices se ajustan a una rejilla de una fracción de píxel y se quitan los repetidos (igual en las dos secciones de
    // cada frontera, así que no se abren grietas), y las secciones de menos de un píxel van como un punto
    // (la geometría completa son 600.000 vértices: pintarlos todos tardaba segundos en un móvil).
    let lienzo = null, clave = '';
    const dibuja = () => {
      W = caja.clientWidth; const t0 = ajusta(G.total), asp = (t0[3] - t0[1]) / (t0[2] - t0[0]); H = Math.round(Math.min(W * Math.max(.7, Math.min(1.05, asp)), 620)); caja.style.height = H + 'px';
      const dpr = window.devicePixelRatio || 1, k0 = [W, H, dpr, ...vista].join();
      if (cv.width !== W * dpr || cv.height !== H * dpr) { cv.width = W * dpr; cv.height = H * dpr; } cv.style.height = H + 'px';
      const [fx, fy, s] = tr();
      if (k0 !== clave || !lienzo) {
        lienzo = lienzo || document.createElement('canvas'); lienzo.width = W * dpr; lienzo.height = H * dpr;
        const c = lienzo.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.fillStyle = fondo; c.fillRect(0, 0, W, H);
        const v0 = [vista[0], vista[1], vista[2], vista[3]], grupos = new Map(), fina = s < 900, Q = 2;
        G.secs.forEach((an, i) => { const b = G.caja[i]; if (b[2] < v0[0] || b[0] > v0[2] || b[3] < v0[1] || b[1] > v0[3]) return;
          const k = M.v[i]; (grupos.get(k) || grupos.set(k, []).get(k)).push(i); });
        const borde = s > 900; c.lineJoin = 'round'; c.strokeStyle = fondo; c.lineWidth = s > 4000 ? 1 : .5;
        for (const [k, lista] of grupos) {
          c.fillStyle = k >= 0 ? PAL[k] : nd; c.beginPath();
          for (const i of lista) { const b = G.caja[i];
            if (fina && (b[2] - b[0]) * s < 1 && (b[3] - b[1]) * s < 1) { c.rect(Math.round(fx(b[0])), Math.round(fy(b[3])), 1, 1); continue; }
            for (const a of G.secs[i]) { if (!fina) { c.moveTo(fx(a[0]), fy(a[1])); for (let p = 2; p < a.length; p += 2) c.lineTo(fx(a[p]), fy(a[p + 1])); c.closePath(); continue; }
              let lx = Math.round(fx(a[0]) * Q) / Q, ly = Math.round(fy(a[1]) * Q) / Q; c.moveTo(lx, ly);
              for (let p = 2; p < a.length; p += 2) { const x = Math.round(fx(a[p]) * Q) / Q, y = Math.round(fy(a[p + 1]) * Q) / Q; if (x === lx && y === ly) continue; c.lineTo(x, y); lx = x; ly = y; }
              c.closePath(); } }
          c.fill(); if (borde) c.stroke();
        }
        clave = k0;
      }
      const c = cv.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(lienzo, 0, 0); c.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (sel >= 0) { c.strokeStyle = getComputedStyle(fig).getPropertyValue('--fg').trim() || '#1a1a1a'; c.lineWidth = 2; c.beginPath();
        for (const a of G.secs[sel]) { c.moveTo(fx(a[0]), fy(a[1])); for (let p = 2; p < a.length; p += 2) c.lineTo(fx(a[p]), fy(a[p + 1])); c.closePath(); } c.stroke(); }
    };
    const ir = b => { vista = ajusta(b); dibuja(); };
    (M.vistas || []).forEach(([n, m], k) => { const b = document.createElement('button'); b.textContent = n; b.setAttribute('aria-pressed', k ? 'false' : 'true');
      b.onclick = () => { bot.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', 'false')); b.setAttribute('aria-pressed', 'true'); sel = -1; ficha.style.opacity = 0;
        ir(m ? G.mun[m] : G.total); }; if (!m || G.mun[m]) bot.appendChild(b); });
    const zoom = (f, px, py) => { const [, , s, ox, oy] = tr(); const mx = vista[0] + (px - ox) / s, my = vista[1] + (H - oy - py) / s;
      vista = [mx - (mx - vista[0]) / f, my - (my - vista[1]) / f, mx + (vista[2] - mx) / f, my + (vista[3] - my) / f]; dibuja(); };
    const [bm, bn] = fig.querySelectorAll('.m-zoom button'); bm.onclick = () => zoom(1.8, W / 2, H / 2); bn.onclick = () => zoom(1 / 1.8, W / 2, H / 2);
    caja.addEventListener('wheel', e => { if (!e.ctrlKey && !e.metaKey && !fig.dataset.rueda) return; e.preventDefault(); const r = caja.getBoundingClientRect(); zoom(e.deltaY < 0 ? 1.3 : 1 / 1.3, e.clientX - r.left, e.clientY - r.top); }, { passive: false });
    caja.addEventListener('dblclick', e => { const r = caja.getBoundingClientRect(); zoom(2, e.clientX - r.left, e.clientY - r.top); });
    // arrastrar (ratón y un dedo); pellizcar con dos dedos
    let arr = null, pel = null, movido = false;
    caja.addEventListener('pointerdown', e => { arr = [e.clientX, e.clientY, vista.slice()]; movido = false; caja.setPointerCapture(e.pointerId); });
    caja.addEventListener('pointermove', e => { if (arr && !pel) { const dx = e.clientX - arr[0], dy = e.clientY - arr[1]; if (Math.abs(dx) + Math.abs(dy) > 4) movido = true;
      if (movido) { const s = escala(); vista = [arr[2][0] - dx / s, arr[2][1] + dy / s, arr[2][2] - dx / s, arr[2][3] + dy / s]; dibuja(); ficha.style.opacity = 0; return; } }
      if (e.pointerType === 'mouse') muestra(e); });
    caja.addEventListener('pointerup', e => { if (!movido) muestra(e); arr = null; });
    caja.addEventListener('touchmove', e => { if (e.touches.length === 2) { const d = Math.hypot(e.touches[0].clientX - e.touches[1].clientX, e.touches[0].clientY - e.touches[1].clientY);
      const r = caja.getBoundingClientRect(), px = (e.touches[0].clientX + e.touches[1].clientX) / 2 - r.left, py = (e.touches[0].clientY + e.touches[1].clientY) / 2 - r.top;
      if (pel) zoom(d / pel, px, py); pel = d; arr = null; e.preventDefault(); } }, { passive: false });
    caja.addEventListener('touchend', () => { pel = null; });
    caja.addEventListener('mouseleave', () => { ficha.style.opacity = 0; if (sel >= 0) { sel = -1; dibuja(); } });
    function busca(px, py) { const [, , s, ox, oy] = tr(); const x = vista[0] + (px - ox) / s, y = vista[1] + (H - oy - py) / s;
      for (const i of G.rej.get(Math.floor(x / G.R) + ',' + Math.floor(y / G.R)) || []) { const b = G.caja[i]; if (x < b[0] || x > b[2] || y < b[1] || y > b[3]) continue;
        if (G.secs[i].some(a => dentro(a, x, y))) return i; } return -1; }
    function muestra(e) {
      const r = caja.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top, i = busca(px, py);
      if (i !== sel) { sel = i; dibuja(); }
      if (i < 0) { ficha.style.opacity = 0; return; }
      if (!POP) { ficha.innerHTML = '<span class="g">Cargando…</span>'; json(new URL(M.pop, base).href).then(p => { POP = p; if (sel === i) muestra(e); }); }
      else {
        const f = POP.f[i]; if (!f) { ficha.innerHTML = '<b>Sin resultados</b>'; }
        else {
          const [n, ce, vo, va] = f, cab = POP.cab || 4, paso = POP.paso || 3, nc = cab > 4 ? f[4] : 0, filas = [], an = POP.anterior;
          const sg = (d, k) => d == null ? '' : (d > 0 ? '+' : d < 0 ? '−' : '') + nf(k).format(Math.abs(k ? d / 10 : d));
          for (let k = cab; k < f.length; k += paso) { const fam = POP.fam[f[k]], v = f[k + 1], d = f[k + 2], dv = paso > 3 ? f[k + 3] : null;
            filas.push(`<tr><td><i style="background:${POP.colores[fam]}"></i>${POP.nombres[fam]}</td><td>${nf(0).format(v)}</td><td>${nf(1).format(v / va * 100)} %</td>` +
              (nc ? '' : `<td class="g">${sg(d, 1)}</td>` + (paso > 3 ? `<td class="g">${sg(dv, 0)}</td>` : '')) + '</tr>'); }
          const cabDif = nc ? '' : (paso > 3 ? '<td>± pts</td><td>± votos</td>' : `<td>${an ? 'Dif. ' + an : ''}</td>`);
          const pieF = nc === 1 ? `Sin comparación con el ${an}: la sección cambió de límites o su censo varió más de un 15 %.`
            : nc === 2 ? `Sin comparación con el ${an}: el acta de esta sección en una de las dos elecciones parece tener un error de anotación.`
            : paso > 3 ? `Diferencia con el ${an}, en puntos de % y en votos. En blanco, las candidaturas que no se presentaron así en el ${an}.` : `Dif.: puntos de diferencia con el ${an}`;
          // "dato": {etq:['industria',…], v:[[n,…] por sección (enteros, %) o null], pre:'Ocupados en'[, suf:' €', dec:0]} añade una línea a la ficha (opcional; suf, por defecto ' %')
          const dt = M.dato && M.dato.v[i], lin = dt ? `<span class="g" style="display:block">${M.dato.pre || ''} ${M.dato.etq.map((e, k) => `${e ? e + ': ' : ''}${nf(M.dato.dec || 0).format(dt[k])}${M.dato.suf ?? ' %'}`).join(' · ')}</span>` : '';
          ficha.innerHTML = `<b>${n}</b><span class="g">${nf(0).format(ce)} electores · participación ${nf(1).format(vo / ce * 100)} %</span>` + lin +
            `<table><tr class="g"><td></td><td>Votos</td><td>%</td>${cabDif}</tr>${filas.join('')}</table><span class="g m-pie">${pieF}</span>`;
        }
      }
      const fw = ficha.offsetWidth || 220, fh = ficha.offsetHeight || 150;
      ficha.style.left = Math.min(Math.max(px + 12, 4), W - fw - 4) + 'px'; ficha.style.top = (py + fh + 16 > H ? Math.max(4, py - fh - 12) : py + 12) + 'px'; ficha.style.opacity = 1;
    }
    const vb = M.vista && [...bot.querySelectorAll('button')].find(x => x.textContent === M.vista);   // "vista": "Madrid" abre el mapa en esa ciudad
    if (vb) vb.click(); else ir(G.total); let to; new ResizeObserver(() => { clearTimeout(to); to = setTimeout(dibuja, 100); }).observe(caja);
  }
  const carga = f => { f.innerHTML = '<div class="m-carga" style="position:relative;height:300px">Cargando el mapa…</div>';
    const base = new URL(f.dataset.src, location.href).href;
    json(base).then(M => json(new URL(M.geo, base).href).then(g => { GEO ||= prepara(g); pinta(f, M, base);
      setTimeout(() => json(new URL(M.pop, base).href), 300); })); };   // los resultados de cada sección, ya pedidos antes del primer toque
  const todas = () => { const figs = document.querySelectorAll('figure.mapa-sec[data-src]');
    if (!('IntersectionObserver' in window)) return figs.forEach(carga);
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { io.unobserve(e.target); carga(e.target); } }), { rootMargin: '1200px 0px' });
    figs.forEach(f => { f.style.minHeight = '440px'; io.observe(f); }); };
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', todas) : todas();
})();
