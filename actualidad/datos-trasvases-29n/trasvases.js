// Gr\u00e1ficos de \u00abDe d\u00f3nde salen los votos de Vox\u00bb (mapaelectoral.es): flujos (Sankey), barras con intervalo, mapa de provincias,
// dispersi\u00f3n por secci\u00f3n y barras por edad. Todo con ficha al pasar el rat\u00f3n o tocar: votos y porcentaje.
// Uso: <figure class="tv" data-tipo="sankey|origen|mapa|disp|edad" data-src="trasvases.json"></figure>
(() => {
  const css = `
  .tv{margin:1.8rem 0;font-family:var(--ui,system-ui,sans-serif);color:var(--fg,#1a1a1a)}
  .tv .t{display:block;font-weight:600;font-size:1.08rem;line-height:1.3;margin:0 0 .2rem}
  .tv .s{display:block;color:var(--muted,#767676);font-size:.88rem;line-height:1.4;margin:0 0 .6rem}
  .tv .tvc{position:relative;width:100%;touch-action:pan-y}
  .tv svg{display:block;width:100%;height:auto;overflow:visible}
  .tv .et{font:600 12px var(--ui,system-ui,sans-serif);fill:var(--fg,#1a1a1a)}
  .tv .et2{font:12px var(--ui,system-ui,sans-serif);fill:var(--muted,#767676)}
  .tv .ej{font:11px var(--ui,system-ui,sans-serif);fill:var(--muted,#767676)}
  .tv .fl{mix-blend-mode:multiply;transition:opacity .15s}
  @media (prefers-color-scheme:dark){.tv .fl{mix-blend-mode:screen}}
  .tv .tvtip{position:absolute;z-index:5;pointer-events:none;background:var(--tipbg,#fff);color:var(--tipfg,#111);border:1px solid var(--rule,#ccc);
    border-radius:6px;padding:.5rem .65rem;font-size:.84rem;line-height:1.4;box-shadow:0 4px 14px rgba(0,0,0,.15);max-width:290px}
  .tv .tvtip b{font-weight:600}.tv .tvtip .m{color:var(--muted,#767676)}
  .tv .tvtip table{border-collapse:collapse;margin-top:.25rem;width:100%}.tv .tvtip td{padding:.05rem .3rem .05rem 0}.tv .tvtip td.n{text-align:right;font-variant-numeric:tabular-nums}
  .tv .tvtip i{display:inline-block;width:.6rem;height:.6rem;border-radius:2px;margin-right:.3rem}
  .tv .bot{display:flex;flex-wrap:wrap;gap:.35rem;margin:0 0 .7rem}
  .tv .bot button{font:500 .82rem var(--ui,system-ui,sans-serif);border:1px solid var(--rule,#ccc);background:transparent;color:var(--fg,#111);
    border-radius:999px;padding:.28rem .7rem;cursor:pointer}
  .tv .bot button[aria-pressed=true]{background:var(--fg,#111);color:var(--bg,#fff);border-color:var(--fg,#111)}
  .tv .ley{display:flex;flex-wrap:wrap;gap:.3rem .9rem;font-size:.84rem;margin:.5rem 0 0;color:var(--muted,#767676)}
  .tv .ley i{display:inline-block;width:.75rem;height:.75rem;border-radius:2px;margin-right:.3rem;vertical-align:-1px}
  .tv .src{color:var(--muted,#767676);font-size:.8rem;margin:.5rem 0 0;line-height:1.4}`;
  const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  const nf = (d = 1) => new Intl.NumberFormat('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d });
  const vt = v => String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  const pc = (v, d = 1) => nf(d).format(v * 100) + '\u00a0%';
  const pt = (v, d = 1) => (v > 0 ? '+' : v < 0 ? '\u2212' : '') + nf(d).format(Math.abs(v * 100)) + ' pt';
  const NS = 'http://www.w3.org/2000/svg';
  const CACHE = {};
  const carga = src => CACHE[src] || (CACHE[src] = fetch(src).then(r => r.json()));

  function ficha(fig) {
    const caja = fig.querySelector('.tvc'), t = document.createElement('div'); t.className = 'tvtip'; t.hidden = true; caja.appendChild(t);
    let toque = 0;
    const mostrar = (ev, html) => {
      if (!html) { t.hidden = true; return; }
      const q = ev.touches ? ev.touches[0] : ev, r = caja.getBoundingClientRect(); t.innerHTML = html; t.hidden = false;
      const w = t.offsetWidth, h = t.offsetHeight, x = q.clientX - r.left, y = q.clientY - r.top;
      t.style.left = Math.min(Math.max(x - w / 2, 0), caja.clientWidth - w) + 'px';
      t.style.top = (y > h + 16 ? y - h - 12 : y + 18) + 'px';
    };
    caja.addEventListener('mouseleave', () => { if (Date.now() - toque > 1000) t.hidden = true; });
    return { t, mostrar, marcaToque: () => { toque = Date.now(); }, ocultar: () => { t.hidden = true; } };
  }
  const escucha = (fig, f, html) => {
    const caja = fig.querySelector('.tvc');
    const h = ev => f.mostrar(ev, html(ev.target.closest && ev.target.closest('[data-i]')));
    caja.addEventListener('mousemove', h); caja.addEventListener('click', h);
    caja.addEventListener('touchstart', ev => { f.marcaToque(); h(ev); }, { passive: true });
  };
  const cab = (fig, d) => `<figcaption><span class="t">${d.titulo}</span>${d.subtitulo ? `<span class="s">${d.subtitulo}</span>` : ''}</figcaption>`;

  // ---------------- Sankey 2023 -> 2026 con selector de modelo
  function sankey(fig, D) {
    const S = D.sankey; let mod = S.modelos[0].id;
    fig.innerHTML = cab(fig, S) + `<div class="bot" role="group" aria-label="Modelo">${S.modelos.map(m => `<button type="button" data-m="${m.id}" aria-pressed="${m.id === mod}">${m.nombre}</button>`).join('')}</div>`
      + `<div class="bot" role="group" aria-label="Resaltar">${['Todos', 'Solo los que llegan a Vox'].map((x, i) => `<button type="button" data-v="${i}" aria-pressed="${i === 1}">${x}</button>`).join('')}</div>`
      + '<div class="tvc"></div><p class="src"></p>';
    let soloVox = true; const f = ficha(fig); const caja = fig.querySelector('.tvc');
    const dibuja = () => {
      const M = S.modelos.find(m => m.id === mod), O = S.origen, Dd = S.destino, F = M.flujos;   // F[j][k] votos
      const W = Math.max(320, Math.min(640, caja.clientWidth || 640)), H = W < 480 ? 520 : 470, nw = 10, mg = W < 480 ? 84 : 118, x0 = mg, x1 = W - mg - nw, gap = 7;
      const tot = F.flat().reduce((a, b) => a + b, 0), esc = (H - gap * (Math.max(O.length, Dd.length) - 1) - 20) / tot;
      const so = O.map((_, j) => F[j].reduce((a, b) => a + b, 0)), sd = Dd.map((_, k) => F.reduce((a, r) => a + r[k], 0));
      let y = 10; const yo = so.map(v => { const r = y; y += v * esc + gap; return r; });
      y = 10; const yd = sd.map(v => { const r = y; y += v * esc + gap; return r; });
      const off_o = yo.slice(), off_d = yd.slice();
      let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${S.titulo}">`;
      // flujos: de cada origen, en el orden de los destinos
      O.forEach((o, j) => Dd.forEach((d, k) => {
        const v = F[j][k]; if (v * esc < 0.15) { return; }
        const h = v * esc, a = off_o[j], b = off_d[k]; off_o[j] += h; off_d[k] += h;
        const cx = (x0 + nw + x1) / 2, op = soloVox ? (d.id === 'VOX' ? .62 : .07) : .42;
        s += `<path class="fl" data-i="${j},${k}" fill="${o.color}" fill-opacity="${op}" d="M${x0 + nw},${a}C${cx},${a} ${cx},${b} ${x1},${b}L${x1},${b + h}C${cx},${b + h} ${cx},${a + h} ${x0 + nw},${a + h}Z"/>`;
      }));
      O.forEach((o, j) => {
        const h = so[j] * esc; s += `<rect data-i="o${j}" x="${x0}" y="${yo[j]}" width="${nw}" height="${Math.max(h, 1)}" fill="${o.color}"/>`;
        s += `<text class="et" x="${x0 - 6}" y="${yo[j] + h / 2 + 4}" text-anchor="end">${W < 480 && o.corto ? o.corto : o.nombre}</text>`;
        if (h > 30) s += `<text class="et2" x="${x0 - 6}" y="${yo[j] + h / 2 + 18}" text-anchor="end">${nf(2).format(so[j] / 1e6)} M</text>`;
      });
      Dd.forEach((d, k) => {
        const h = sd[k] * esc; s += `<rect data-i="d${k}" x="${x1}" y="${yd[k]}" width="${nw}" height="${Math.max(h, 1)}" fill="${d.color}"/>`;
        s += `<text class="et" x="${x1 + nw + 6}" y="${yd[k] + h / 2 + 4}">${W < 480 && d.corto ? d.corto : d.nombre}</text>`;
        if (h > 30) s += `<text class="et2" x="${x1 + nw + 6}" y="${yd[k] + h / 2 + 18}">${nf(2).format(sd[k] / 1e6)} M</text>`;
      });
      s += `<text class="ej" x="${x0}" y="${H + 0}" text-anchor="start">${S.izq}</text><text class="ej" x="${x1 + nw}" y="${H}" text-anchor="end">${S.der}</text></svg>`;
      caja.innerHTML = s; caja.appendChild(f.t); fig.querySelector('.src').innerHTML = M.nota; f.ocultar();
      fig._html = el => {
        if (!el) return '';
        const i = el.dataset.i;
        if (i[0] === 'o') { const j = +i.slice(1); return `<b>${O[j].largo}</b><br>${vt(so[j])} electores<table>` + Dd.map((d, k) => F[j][k] > 500 ? `<tr><td><i style="background:${d.color}"></i>${d.nombre}</td><td class="n">${vt(F[j][k])}</td><td class="n">${pc(F[j][k] / so[j])}</td></tr>` : '').join('') + '</table>'; }
        if (i[0] === 'd') { const k = +i.slice(1); return `<b>${Dd[k].largo}</b><br>${vt(sd[k])} electores \u00b7 de d\u00f3nde vienen:<table>` + O.map((o, j) => F[j][k] > 500 ? `<tr><td><i style="background:${o.color}"></i>${o.nombre}</td><td class="n">${vt(F[j][k])}</td><td class="n">${pc(F[j][k] / sd[k])}</td></tr>` : '').join('') + '</table>'; }
        const [j, k] = i.split(',').map(Number), ic = M.ic && M.ic[j] && M.ic[j][k];
        return `<b>${O[j].nombre} \u2192 ${Dd[k].nombre}</b><br>${vt(F[j][k])} votos<br><span class="m">${pc(F[j][k] / so[j])} de ${O[j].largo.toLowerCase()} \u00b7 ${pc(F[j][k] / sd[k])} de ${Dd[k].largo.toLowerCase()}</span>`
          + (ic ? `<br><span class="m">Intervalo del 95 %: ${vt(ic[0])} a ${vt(ic[1])} votos</span>` : '');
      };
    };
    fig.querySelectorAll('[data-m]').forEach(b => b.addEventListener('click', () => { mod = b.dataset.m; fig.querySelectorAll('[data-m]').forEach(x => x.setAttribute('aria-pressed', x === b)); dibuja(); }));
    fig.querySelectorAll('[data-v]').forEach(b => b.addEventListener('click', () => { soloVox = b.dataset.v === '1'; fig.querySelectorAll('[data-v]').forEach(x => x.setAttribute('aria-pressed', x === b)); dibuja(); }));
    dibuja();
    escucha(fig, f, el => fig._html(el));
  }

  // ---------------- Origen de los votantes de Vox seg\u00fan cada modelo (barras apiladas) + intervalo de la abstenci\u00f3n y del PP
  function origen(fig, D) {
    const O = D.origen_modelos; fig.innerHTML = '<div class="tvc"></div>'; const W = Math.max(320, Math.min(640, fig.clientWidth || 640)), fila = 54, top = 8, l = W < 480 ? 108 : 150, r = 16, H = top + fila * O.filas.length + 34;
    fig.innerHTML = cab(fig, O) + '<div class="tvc"></div>' + `<div class="ley">${O.cats.map(c => `<span><i style="background:${c.color}"></i>${c.nombre}</span>`).join('')}</div><p class="src">${O.nota}</p>`;
    const sx = v => l + v * (W - l - r);
    let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${O.titulo}">`;
    O.filas.forEach((f, i) => {
      const y = top + i * fila; let acc = 0;
      s += `<text class="et" x="${l - 8}" y="${y + 18}" text-anchor="end">${f.nombre}</text><text class="et2" x="${l - 8}" y="${y + 33}" text-anchor="end">${f.sub}</text>`;
      O.cats.forEach((c, k) => {
        const v = f.p[k]; if (v <= 0) return;
        s += `<rect data-i="${i},${k}" x="${sx(acc)}" y="${y + 4}" width="${Math.max(sx(acc + v) - sx(acc), .5)}" height="30" fill="${c.color}"/>`;
        if (v > .06) s += `<text x="${sx(acc + v / 2)}" y="${y + 24}" text-anchor="middle" style="font:600 11px var(--ui);fill:#fff">${nf(0).format(v * 100)}</text>`;
        acc += v;
      });
    });
    [0, .25, .5, .75, 1].forEach(v => { s += `<text class="ej" x="${sx(v)}" y="${H - 8}" text-anchor="middle">${v * 100} %</text>`; });
    fig.querySelector('.tvc').innerHTML = s + '</svg>';
    const f = ficha(fig);
    escucha(fig, f, el => {
      if (!el) return ''; const [i, k] = el.dataset.i.split(',').map(Number), F = O.filas[i], c = O.cats[k];
      const ic = F.ic && F.ic[k];
      return `<b>${F.nombre}</b> <span class="m">${F.sub}</span><br><i style="background:${c.color}"></i>${c.nombre}: <b>${pc(F.p[k])}</b> de los votantes de Vox`
        + (F.v ? `<br>${vt(F.v[k])} votos` : '') + (ic ? `<br><span class="m">Intervalo del 95 %: ${pc(ic[0])} a ${pc(ic[1])}</span>` : '');
    });
  }

  // ---------------- Mapa de provincias
  function mapa(fig, D) {
    const M = D.mapa; let modo = M.modos[0].id;
    fig.innerHTML = cab(fig, M) + `<div class="bot">${M.modos.map(m => `<button type="button" data-m="${m.id}" aria-pressed="${m.id === modo}">${m.nombre}</button>`).join('')}</div><div class="tvc"></div><div class="ley"></div><p class="src">${M.nota}</p>`;
    const f = ficha(fig), caja = fig.querySelector('.tvc');
    const dibuja = () => {
      const md = M.modos.find(m => m.id === modo), t = md.tramos;
      const col = v => { if (v == null) return 'var(--grid)'; let j = 0; while (j < t.length && v >= t[j]) j++; return `color-mix(in srgb,${md.color} ${Math.round(12 + 88 * j / t.length)}%,var(--bg))`; };
      let s = `<svg viewBox="${M.vb}" role="img" aria-label="${M.titulo}">`;
      for (const c in M.paths) { const p = M.prov[c]; s += `<path data-i="${c}" d="${M.paths[c]}" fill="${col(p ? p[modo] : null)}" stroke="var(--bg)" stroke-width=".6"/>`; }
      s += '</svg>';
      caja.innerHTML = s; caja.appendChild(f.t); f.ocultar();
      const lab = [`<${nf(0).format(t[0] * 100)} %`].concat(t.map((v, i) => i < t.length - 1 ? `${nf(0).format(v * 100)}\u2013${nf(0).format(t[i + 1] * 100)} %` : `\u2265${nf(0).format(v * 100)} %`));
      fig.querySelector('.ley').innerHTML = `<span>${md.leyenda}:</span>` + lab.map((x, j) => `<span><i style="background:color-mix(in srgb,${md.color} ${Math.round(12 + 88 * j / t.length)}%,var(--bg))"></i>${x}</span>`).join('') + '<span><i style="background:var(--grid)"></i>sin dato</span>';
    };
    fig.querySelectorAll('[data-m]').forEach(b => b.addEventListener('click', () => { modo = b.dataset.m; fig.querySelectorAll('[data-m]').forEach(x => x.setAttribute('aria-pressed', x === b)); dibuja(); }));
    dibuja();
    escucha(fig, f, el => {
      if (!el) return ''; const p = M.prov[el.dataset.i]; if (!p) return `<b>${M.nombres[el.dataset.i]}</b><br><span class="m">${M.sin}</span>`;
      return `<b>${p.n}</b><br>Vox: <b>${vt(p.v26)}</b> votos, ${pc(p.p26)} <span class="m">(${pt(p.p26 - p.p23)} desde 2023)</span><br><span class="m">En 2023: ${vt(p.v23)} votos, ${pc(p.p23)}</span>`
        + `<br>De d\u00f3nde vienen sus votantes del 29N (estimaci\u00f3n lphom):<table>` + p.or.map(([nom, color, v, sh]) => `<tr><td><i style="background:${color}"></i>${nom}</td><td class="n">${vt(v)}</td><td class="n">${pc(sh)}</td></tr>`).join('') + '</table>';
    });
  }

  // ---------------- Dispersi\u00f3n por secci\u00f3n: cambio de Vox frente a cambio de otro (canvas + ficha del punto m\u00e1s cercano)
  function disp(fig, D) {
    const G = D.disp[fig.dataset.k]; fig.innerHTML = cab(fig, G) + '<div class="tvc"><canvas></canvas></div><p class="src">' + G.nota + '</p>';
    const caja = fig.querySelector('.tvc'), cv = caja.querySelector('canvas'), f = ficha(fig);
    const W = Math.max(caja.clientWidth, 300), H = Math.round(Math.min(W * .72, 460)), dpr = window.devicePixelRatio || 1;
    cv.width = W * dpr; cv.height = H * dpr; cv.style.height = H + 'px'; const ctx = cv.getContext('2d'); ctx.scale(dpr, dpr);
    const m = { l: 46, r: 10, t: 10, b: 34 }, [x0, x1, y0, y1] = G.rango;
    const sx = v => m.l + (v - x0) / (x1 - x0) * (W - m.l - m.r), sy = v => H - m.b - (v - y0) / (y1 - y0) * (H - m.t - m.b);
    const cs = getComputedStyle(fig), grid = cs.getPropertyValue('--grid').trim() || '#ddd', mut = cs.getPropertyValue('--muted').trim() || '#777';
    ctx.strokeStyle = grid; ctx.fillStyle = mut; ctx.font = '11px system-ui'; ctx.lineWidth = 1;
    G.ticks_x.forEach(v => { ctx.beginPath(); ctx.moveTo(sx(v) + .5, m.t); ctx.lineTo(sx(v) + .5, H - m.b); ctx.stroke(); ctx.textAlign = 'center'; ctx.fillText((v > 0 ? '+' : v < 0 ? '\u2212' : '') + nf(0).format(Math.abs(v * 100)), sx(v), H - m.b + 14); });
    G.ticks_y.forEach(v => { ctx.beginPath(); ctx.moveTo(m.l, sy(v) + .5); ctx.lineTo(W - m.r, sy(v) + .5); ctx.stroke(); ctx.textAlign = 'right'; ctx.fillText((v > 0 ? '+' : v < 0 ? '\u2212' : '') + nf(0).format(Math.abs(v * 100)), m.l - 5, sy(v) + 4); });
    ctx.textAlign = 'center'; ctx.fillText(G.ex, (m.l + W - m.r) / 2, H - 4); ctx.save(); ctx.translate(11, (m.t + H - m.b) / 2); ctx.rotate(-Math.PI / 2); ctx.fillText(G.ey, 0, 0); ctx.restore();
    const P = G.p, n = P.x.length, pts = [];
    ctx.fillStyle = G.color; ctx.globalAlpha = .28;
    for (let i = 0; i < n; i++) {
      const x = P.x[i] / 1e4, y = P.y[i] / 1e4; if (x < x0 || x > x1 || y < y0 || y > y1) continue;
      const X = sx(x), Y = sy(y), rr = Math.max(1, Math.sqrt(P.c[i]) / 18); ctx.beginPath(); ctx.arc(X, Y, rr, 0, 6.283); ctx.fill(); pts.push([X, Y, i]);
    }
    ctx.globalAlpha = 1; ctx.save(); ctx.beginPath(); ctx.rect(m.l, m.t, W - m.l - m.r, H - m.t - m.b); ctx.clip(); ctx.strokeStyle = cs.getPropertyValue('--fg').trim() || '#111'; ctx.lineWidth = 1.6; ctx.beginPath();
    ctx.moveTo(sx(x0), sy(G.recta[0] + G.recta[1] * x0)); ctx.lineTo(sx(x1), sy(G.recta[0] + G.recta[1] * x1)); ctx.stroke(); ctx.restore();
    const html = i => {
      const nom = G.nombres[P.n[i]] || '', a = (P.va[i]), b = P.vb[i];
      return `<b>${nom}</b><span class="m"> \u00b7 ${vt(P.c[i])} electores</span><table>`
        + `<tr><td></td><td class="n m">2023</td><td class="n m">29N</td></tr>`
        + G.series.map((sr, k) => `<tr><td><i style="background:${sr.color}"></i>${sr.nombre}</td><td class="n">${vt(P['v' + k + '0'][i])} \u00b7 ${pc(P['v' + k + '0'][i] / P.val0[i])}</td><td class="n">${vt(P['v' + k + '1'][i])} \u00b7 ${pc(P['v' + k + '1'][i] / P.val1[i])}</td></tr>`).join('') + '</table>'
        + `<span class="m">${G.ey}: ${pt(P.y[i] / 1e4)} \u00b7 ${G.ex}: ${pt(P.x[i] / 1e4)}</span>`;
    };
    const cerca = ev => {
      const q = ev.touches ? ev.touches[0] : ev, r = cv.getBoundingClientRect(), x = q.clientX - r.left, y = q.clientY - r.top; let best = null, bd = 196;
      for (const p of pts) { const d = (p[0] - x) ** 2 + (p[1] - y) ** 2; if (d < bd) { bd = d; best = p[2]; } } return best;
    };
    const h = ev => { const i = cerca(ev); f.mostrar(ev, i == null ? '' : html(i)); };
    caja.addEventListener('mousemove', h); caja.addEventListener('click', h); caja.addEventListener('touchstart', ev => { f.marcaToque(); h(ev); }, { passive: true });
  }

  // ---------------- Barras por edad (CIS)
  function edad(fig, D) {
    const E = D.edad; let modo = E.modos[0].id;
    fig.innerHTML = cab(fig, E) + `<div class="bot">${E.modos.map(m => `<button type="button" data-m="${m.id}" aria-pressed="${m.id === modo}">${m.nombre}</button>`).join('')}</div><div class="tvc"></div><div class="ley"></div><p class="src">${E.nota}</p>`;
    const f = ficha(fig), caja = fig.querySelector('.tvc');
    const dibuja = () => {
      const md = E.modos.find(m => m.id === modo), W = Math.max(320, Math.min(640, caja.clientWidth || 640)), H = 300, l = 40, r = 8, t = 10, b = 30, G = md.grupos, S = md.series;
      const mx = md.max, bw = (W - l - r) / G.length, w = Math.min(22, (bw - 14) / S.length);
      const sy = v => H - b - v / mx * (H - t - b);
      let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${E.titulo}">`;
      for (let v = 0; v <= mx + 1e-9; v += md.paso) s += `<line x1="${l}" x2="${W - r}" y1="${sy(v)}" y2="${sy(v)}" stroke="var(--grid)"/><text class="ej" x="${l - 5}" y="${sy(v) + 4}" text-anchor="end">${nf(0).format(v * 100)} %</text>`;
      G.forEach((g, i) => {
        const cx = l + bw * i + bw / 2; s += `<text class="et" x="${cx}" y="${H - 10}" text-anchor="middle">${g}</text>`;
        S.forEach((sr, k) => { const v = sr.v[i], x = cx - S.length * w / 2 + k * w; s += `<rect data-i="${i},${k}" x="${x}" y="${sy(v)}" width="${w - 2}" height="${sy(0) - sy(v)}" fill="${sr.color}"/>`; });
      });
      caja.innerHTML = s + '</svg>'; caja.appendChild(f.t); f.ocultar();
      fig.querySelector('.ley').innerHTML = S.map(sr => `<span><i style="background:${sr.color}"></i>${sr.nombre}</span>`).join('');
      fig._h = el => { if (!el) return ''; const [i, k] = el.dataset.i.split(',').map(Number), sr = S[k];
        return `<b>${md.prefijo} ${G[i]} a\u00f1os</b><br><i style="background:${sr.color}"></i>${sr.nombre}: <b>${pc(sr.v[i])}</b>` + (sr.n ? `<br><span class="m">${vt(sr.n[i])} entrevistas${md.base ? ' \u00b7 ' + md.base : ''}</span>` : ''); };
    };
    fig.querySelectorAll('[data-m]').forEach(b2 => b2.addEventListener('click', () => { modo = b2.dataset.m; fig.querySelectorAll('[data-m]').forEach(x => x.setAttribute('aria-pressed', x === b2)); dibuja(); }));
    dibuja(); escucha(fig, f, el => fig._h(el));
  }

  const TIPOS = { sankey, origen, mapa, disp, edad };
  const figs = [...document.querySelectorAll('figure.tv')]; if (!figs.length) return;
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return; io.unobserve(e.target); const fg = e.target;
    carga(fg.dataset.src).then(D => TIPOS[fg.dataset.tipo](fg, D)).catch(err => { fg.innerHTML = '<p class="src">No se ha podido cargar el gr\u00e1fico.</p>'; console.error(err); });
  }), { rootMargin: '400px' });
  figs.forEach(fg => { fg.innerHTML = '<p class="src">Cargando el gr\u00e1fico\u2026</p>'; io.observe(fg); });
})();
