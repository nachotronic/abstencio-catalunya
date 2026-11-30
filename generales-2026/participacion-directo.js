// Participación en directo en las 19 piezas de participación del 29N (Nacho, 29-11 18:47: «páginas de participación por
// CCAA… que se actualicen solas»). Un recuadro arriba (#part-directo, data-cm = comunidades de Interior, vacío = España) que
// lee cada minuto el directo: hasta las 21:00, el último avance; con el escrutinio, la participación de las mesas ya
// escrutadas (votantes entre censo escrutado), con el porcentaje escrutado y la hora. Su comunidad y cada provincia.
// Prueba primero el Worker (3 s) y, si no responde, la copia más reciente (mapaelectoral.es o raw.githubusercontent.com).
(() => {
  const caja = document.getElementById('part-directo'); if (!caja) return;
  const W = 'https://generales-directo.nachotronic.workers.dev/resultados.json';
  const COPIAS = ['https://mapaelectoral.es/generales-2026/data/directo/resultados.json', 'https://raw.githubusercontent.com/nachotronic/abstencio-catalunya/directo-espejo/resultados.json'];
  const CMPR = { '01': ['04', '11', '14', '18', '21', '23', '29', '41'], '02': ['22', '44', '50'], '03': ['33'], '04': ['07'], '05': ['35', '38'],
    '06': ['39'], '07': ['02', '13', '16', '19', '45'], '08': ['05', '09', '24', '34', '37', '40', '42', '47', '49'], '09': ['08', '17', '25', '43'],
    '10': ['06', '10'], '11': ['15', '27', '32', '36'], '12': ['28'], '13': ['31'], '14': ['01', '20', '48'], '15': ['30'], '16': ['26'],
    '17': ['03', '12', '46'], '18': ['51'], '19': ['52'] };
  const NOMCM = { '01': 'Andalucía', '02': 'Aragón', '03': 'Asturias', '04': 'Illes Balears', '05': 'Canarias', '06': 'Cantabria', '07': 'Castilla-La Mancha',
    '08': 'Castilla y León', '09': 'Cataluña', '10': 'Extremadura', '11': 'Galicia', '12': 'C. de Madrid', '13': 'Navarra', '14': 'País Vasco', '15': 'R. de Murcia',
    '16': 'La Rioja', '17': 'C. Valenciana', '18': 'Ceuta', '19': 'Melilla' };
  const NOMPR = { '01': 'Araba', '02': 'Albacete', '03': 'Alicante', '04': 'Almería', '05': 'Ávila', '06': 'Badajoz', '07': 'Illes Balears', '08': 'Barcelona', '09': 'Burgos',
    '10': 'Cáceres', '11': 'Cádiz', '12': 'Castellón', '13': 'Ciudad Real', '14': 'Córdoba', '15': 'A Coruña', '16': 'Cuenca', '17': 'Girona', '18': 'Granada', '19': 'Guadalajara',
    '20': 'Gipuzkoa', '21': 'Huelva', '22': 'Huesca', '23': 'Jaén', '24': 'León', '25': 'Lleida', '26': 'La Rioja', '27': 'Lugo', '28': 'Madrid', '29': 'Málaga', '30': 'Murcia',
    '31': 'Navarra', '32': 'Ourense', '33': 'Asturias', '34': 'Palencia', '35': 'Las Palmas', '36': 'Pontevedra', '37': 'Salamanca', '38': 'Santa Cruz de Tenerife', '39': 'Cantabria',
    '40': 'Segovia', '41': 'Sevilla', '42': 'Soria', '43': 'Tarragona', '44': 'Teruel', '45': 'Toledo', '46': 'Valencia', '47': 'Valladolid', '48': 'Bizkaia', '49': 'Zamora',
    '50': 'Zaragoza', '51': 'Ceuta', '52': 'Melilla' };
  const CMS = (caja.dataset.cm || '').split(',').filter(Boolean);   // vacío: España
  const P2C = {}; Object.entries(CMPR).forEach(([c, L]) => L.forEach(p => { P2C[p] = c; }));
  const PRV = caja.dataset.pr || '';   // páginas de resultados de cada provincia: solo esa provincia
  const nombre = PRV ? NOMPR[PRV] : CMS.length ? CMS.map(c => NOMCM[c]).join(' y ') : 'España';
  const f1 = x => x.toLocaleString('es-ES', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  // escrutado (en %): de 99,95 a 100 (sin llegar) con dos decimales, para no poner «100,0 %» antes de tiempo
  const f1e = x => x >= 99.95 && x < 100 ? Math.min(Math.round(x * 100) / 100, 99.99).toLocaleString('es-ES', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : f1(x);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  let EN = 0, ULT = null;
  const q = u => u + '?t=' + Date.now();
  const sale = j => { if (ULT && (j.actualizado || '') < (ULT.actualizado || '')) j = ULT; else ULT = j; return j; };
  async function pide() {
    if (EN <= 0) {
      const c = new AbortController(), to = setTimeout(() => c.abort(), 3000);
      try { const r = await fetch(q(W), { cache: 'no-store', signal: c.signal }); clearTimeout(to); if (r.ok) return sale(await r.json()); } catch (e) { clearTimeout(to); }
      EN = 10;
    }
    EN--;
    const v = await Promise.allSettled(COPIAS.map(u => fetch(q(u), { cache: 'no-store' }).then(r => r.ok ? r.json() : Promise.reject(r.status))));
    const js = v.filter(x => x.status === 'fulfilled' && x.value).map(x => x.value).sort((a, b) => (b.actualizado || '').localeCompare(a.actualizado || ''));
    if (!js.length) throw new Error('sin datos');
    return sale(js[0]);
  }
  const dentro = p => PRV ? p === PRV : !CMS.length || CMS.includes(P2C[p]);
  function calcula(F) {
    // con escrutinio: votantes / censo escrutado; si no, el último avance (municipios ponderados por censo)
    let ce = 0, ct = 0; for (const [c, a] of Object.entries(F.mun || {})) if (dentro(c.padStart(5, '0').slice(0, 2))) { ct += a[0] || 0; ce += a[1] || 0; }
    const S = {}, C = {}; let sv = 0, sc = 0;
    if (ce > 0) {
      for (const [c, a] of Object.entries(F.mun)) {
        const p = c.padStart(5, '0').slice(0, 2); if (!dentro(p) || !a[1] || a[2] == null) continue;
        S[p] = (S[p] || 0) + a[2]; C[p] = (C[p] || 0) + a[1]; sv += a[2]; sc += a[1];
      }
      return { modo: 'esc', esc: ct ? ce / ct : 0, tot: sc ? sv / sc * 100 : null, pr: Object.keys(S).map(p => [p, S[p] / C[p] * 100]) };
    }
    const es = F.avances && F.avances.es, k = es ? (es[1] != null ? 1 : es[0] != null ? 0 : -1) : -1;
    if (k < 0) return null;
    for (const [c, v] of Object.entries(F.avmun || {})) {
      const x = Array.isArray(v) ? v[k] : (k ? null : v), r = (F.mun || {})[c], p = c.padStart(5, '0').slice(0, 2);
      if (x == null || !r || !r[0] || !dentro(p)) continue;
      sv += r[0] * x; sc += r[0];
    }
    const pr = Object.entries(F.avances.pr || {}).filter(([p, v]) => dentro(p) && v && v[k] != null).map(([p, v]) => [p, v[k]]);
    return { modo: 'av', k, tot: PRV ? (pr[0] ? pr[0][1] : null) : CMS.length ? (sc ? sv / sc : null) : es[k], pr };
  }
  function pinta(F) {
    const R = calcula(F); if (!R || R.tot == null) { caja.hidden = true; return; }
    const hora = F.actualizado ? new Date(F.actualizado).toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Madrid' }) : '';
    const tit = R.modo === 'esc' ? `${esc(nombre)}: participación del ${f1(R.tot)} %, con el ${f1e(R.esc * 100)} % escrutado`
      : `${esc(nombre)}: a las ${R.k ? '18:00' : '14:00'} ha votado el ${f1(R.tot)} %`;
    const nota = R.modo === 'esc' ? `Votantes de las mesas ya escrutadas, sobre su censo (residentes en España). Escrutinio provisional del Ministerio del Interior${hora ? ', a las ' + hora : ''}. Se actualiza cada minuto.`
      : `${R.k ? '2.º' : '1.er'} avance del Ministerio del Interior, sin voto por correo. Desde las 21:00, aquí la participación del escrutinio, en cuanto llegue. Se actualiza cada minuto.`;
    const L = R.pr.sort((a, b) => b[1] - a[1]), mx = Math.max(R.tot, ...L.map(x => x[1]));
    const fila = (n, v, e) => `<div style="display:grid;grid-template-columns:minmax(90px,150px) 1fr 68px;gap:8px;align-items:center;margin:4px 0;font-size:15px;line-height:1.3${e ? ';font-weight:700' : ''}"><span>${esc(n)}</span><span style="background:rgba(127,127,127,.15);height:12px;border-radius:2px;overflow:hidden"><span style="display:block;height:100%;width:${(v / mx * 100).toFixed(1)}%;background:${e ? '#08306b' : '#3a78b8'}"></span></span><span style="text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap">${f1(v)} %</span></div>`;
    caja.innerHTML = `<p style="margin:0 0 6px"><span style="background:#c0392b;color:#fff;font-weight:700;font-size:12px;letter-spacing:.06em;padding:2px 6px;border-radius:3px">EN DIRECTO</span></p>`
      + `<p style="font-weight:700;font-size:1.15rem;line-height:1.3;margin:0 0 8px">${tit}</p>`
      + (L.length > 1 ? fila(nombre, R.tot, true) + L.map(([p, v]) => fila(NOMPR[p] || p, v, false)).join('') : '')
      + `<p style="font-size:.85rem;color:var(--muted);margin:8px 0 0">${nota}</p>`;
    caja.hidden = false;
  }
  const tick = () => pide().then(pinta).catch(() => {});
  tick(); setInterval(tick, 60000);
})();

// Mapas y gráficos de las piezas: el dato de cada provincia o barra va en su <title>, que solo sale al pasar el ratón. Con un
// toque (móvil) se muestra en una etiqueta junto al dedo; otro toque fuera la quita (30-11, mapas de las 14.00 y las 18.00).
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
