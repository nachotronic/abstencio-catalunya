// El último escaño de cada provincia, en directo (Nacho, 29-11-2026 20:57: «una pieza de el último escaño de cada provincia.
// De cuántos votos les queda a cada uno»). Recuadro #ultimo-escano: lee el escrutinio del Worker (fichero de totales de Interior,
// «ambitos.PR»: votos y escaños de cada candidatura por provincia, y los blancos) y, por provincia, reparte con la ley d'Hondt
// (barrera del 3 % del voto válido, candidaturas más blancos; empate, la de más votos): quién se lleva el último escaño y cuántos
// votos más necesitaría la candidatura que está más cerca de quitárselo. Ordenado de menos a más votos. Cada minuto.
// Prueba primero el Worker (3 s) y, si no responde, la copia más reciente (mapaelectoral.es o raw.githubusercontent.com).
(() => {
  const caja = document.getElementById('ultimo-escano'); if (!caja) return;
  // Desde el 18-12-2026 el escrutinio final está congelado en la web (data/directo/): ya no hay Worker
  const W = 'https://mapaelectoral.es/generales-2026/data/directo/resultados.json';
  const COPIAS = ['https://mapaelectoral.es/generales-2026/data/directo/resultados.json', 'https://raw.githubusercontent.com/nachotronic/abstencio-catalunya/directo-espejo/resultados.json'];
  const COL = [[/^PP\b|^PP-|^P\.P\.|^UPN-PP|^U\.P\.N\.|^UPN/, '#1d84ce', 'PP'], [/PSOE(?! ?\(?H)|^PSC\b|^PSC-|^PSE-EE|^PSDEG|^PSIB|^PSN/, '#e30613', 'PSOE'], [/^VOX$/, '#5ac035', 'Vox'],
    [/FRENTE AMPLIO|FRONT AMPLI|FRONTE AMPLA|FRONTE ZABALA|^FA$|^COMUNS|^ARAM[EÉ]S|PODEMOS, IU, SUMAR|^COMPROM/, '#a2275f', 'Frente Amplio'], [/^SUMAR$/, '#a2275f', 'Sumar'], [/^PODEMOS$/, '#6a3d9a', 'Podemos'],
    [/^ERC|^ESQUERRA$/, '#f5b324', 'ERC'], [/^JXCAT|^JUNTS|[- ]JUNTS$/, '#20c0b2', 'Junts'], [/EAJ-PNV|^PNV/, '#2b8a3e', 'PNV'], [/^EH ?BILDU|^BILDU/, '#a5c400', 'EH Bildu'],
    [/^B\.?N\.?G\.?$|^BNG/, '#7ab8e6', 'BNG'], [/^CCA\b|^CCA-|^1\.?ºCAN|^NC-CCA/, '#f7d417', 'Coalición Canaria'], [/^SALF$|SE ACAB[OÓ] LA FIESTA/, '#c0392b', 'Se Acabó la Fiesta'],
    [/^¡?TERUEL EXI|^EXISTE/, '#0d7f8a', 'Teruel Existe'], [/^SY$|SORIA ¡?YA/, '#2f9e62', 'Soria ¡Ya!'], [/^UPL$/, '#b0124a', 'UPL'], [/^CUP\b/, '#e8c400', 'CUP'], [/^GBAI$|^GEROA/, '#e05b2b', 'Geroa Bai']];
  const NOM = { 'U.P.N.': 'UPN', 'UPN': 'UPN', 'UPN-PP': 'UPN-PP', 'FO': 'Frente Obrero', 'PACMA': 'PACMA' };
  const parte = s => { const a = (s || '').toUpperCase().trim(); for (const [r, c, n] of COL) if (r.test(a)) return { c, n: NOM[a] || n || s }; return { c: '#9a9a9a', n: NOM[a] || s }; };
  const nf = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  const f1 = x => x.toLocaleString('es-ES', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  // escrutado (en %): de 99,95 a 100 (sin llegar) con dos decimales, para no poner «100,0 %» antes de tiempo
  const f1e = x => x >= 99.95 && x < 100 ? Math.min(Math.round(x * 100) / 100, 99.99).toLocaleString('es-ES', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : f1(x);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const chip = p => `<span class="ue-p"><i style="background:${p.c}"></i>${esc(p.n)}</span>`;

  // D'Hondt de una provincia: c = [[siglas, votos]], bl = blancos, n = escaños
  function reparto(c, bl, n) {
    const V = c.reduce((t, x) => t + x[1], 0) + bl, ok = c.filter(x => x[1] > 0 && x[1] >= 0.03 * V), s = new Map(ok.map(x => [x[0], 0]));
    let ult = null;
    for (let k = 0; k < n && ok.length; k++) {
      let b = null;
      for (const x of ok) { const q = x[1] / (s.get(x[0]) + 1); if (!b || q > b.q || (q === b.q && x[1] > b.v)) b = { p: x[0], q, v: x[1] }; }
      s.set(b.p, s.get(b.p) + 1); ult = b;
    }
    if (!ult) return null;
    let riv = null;
    for (const x of c) {
      if (x[0] === ult.p || !x[1]) continue;
      const sp = s.get(x[0]) || 0;
      // votos para que su siguiente cociente supere al del último escaño (y, si no llega, para pasar la barrera del 3 %)
      const need = Math.max(Math.floor(ult.q * (sp + 1) - x[1]) + 1, Math.ceil((0.03 * V - x[1]) / 0.97));
      if (!riv || need < riv.need) riv = { p: x[0], need, s: sp };
    }
    return riv && { V, ult, riv, s };
  }

  let EN = 0, ULT = null;
  const q = u => u + '?t=' + Date.now();
  async function pide() {
    if (EN <= 0) {
      const c = new AbortController(), to = setTimeout(() => c.abort(), 3000);
      try { const r = await fetch(q(W), { cache: 'no-store', signal: c.signal }); clearTimeout(to); if (r.ok) return r.json(); } catch (e) { clearTimeout(to); }
      EN = 10;
    }
    EN--;
    const v = await Promise.allSettled(COPIAS.map(u => fetch(q(u), { cache: 'no-store' }).then(r => r.ok ? r.json() : Promise.reject(r.status))));
    const js = v.filter(x => x.status === 'fulfilled' && x.value).map(x => x.value).sort((a, b) => (b.actualizado || '').localeCompare(a.actualizado || ''));
    if (!js.length) throw new Error('sin datos');
    return js[0];
  }
  const est = caja.querySelector('.ue-estado'), cuerpo = caja.querySelector('.ue-cuerpo');
  // Mapita de cuadrados (la rejilla del cartograma del voto útil, src/voto_util_paginas.py): cada provincia, en el color de quien
  // se lleva el último escaño; más claro si hacen falta 10.000 votos o más para quitárselo. Cada cuadrado lleva a su fila (Nacho, 29-11 21:43)
  const REJ = { '15': [0, 0], '27': [1, 0], '33': [2, 0], '39': [3, 0], '48': [4, 0], '20': [5, 0], '36': [0, 1], '32': [1, 1], '24': [2, 1], '34': [3, 1], '09': [4, 1], '01': [5, 1],
    '31': [6, 1], '22': [7, 1], '25': [8, 1], '08': [9, 1], '17': [10, 1], '49': [1, 2], '47': [2, 2], '40': [3, 2], '42': [4, 2], '26': [5, 2], '50': [6, 2], '43': [8, 2],
    '37': [1, 3], '05': [2, 3], '28': [3, 3], '19': [4, 3], '16': [5, 3], '44': [6, 3], '12': [7, 3], '07': [9, 3], '10': [1, 4], '45': [2, 4], '13': [3, 4], '02': [4, 4], '46': [6, 4],
    '06': [1, 5], '14': [2, 5], '23': [3, 5], '30': [5, 5], '03': [6, 5], '21': [1, 6], '41': [2, 6], '18': [4, 6], '04': [5, 6], '11': [2, 7], '29': [3, 7],
    '38': [0, 8], '35': [1, 8], '51': [3, 8], '52': [5, 8] };
  const ABR = { '01': 'VI', '02': 'AB', '03': 'A', '04': 'AL', '05': 'AV', '06': 'BA', '07': 'IB', '08': 'B', '09': 'BU', '10': 'CC', '11': 'CA', '12': 'CS', '13': 'CR', '14': 'CO',
    '15': 'C', '16': 'CU', '17': 'GI', '18': 'GR', '19': 'GU', '20': 'SS', '21': 'H', '22': 'HU', '23': 'J', '24': 'LE', '25': 'L', '26': 'LO', '27': 'LU', '28': 'M', '29': 'MA',
    '30': 'MU', '31': 'NA', '32': 'OU', '33': 'O', '34': 'P', '35': 'GC', '36': 'PO', '37': 'SA', '38': 'TF', '39': 'S', '40': 'SG', '41': 'SE', '42': 'SO', '43': 'T', '44': 'TE',
    '45': 'TO', '46': 'V', '47': 'VA', '48': 'BI', '49': 'ZA', '50': 'Z', '51': 'CE', '52': 'ML' };
  const kfmt = v => v < 1000 ? String(v) : v < 10000 ? f1(v / 1000).replace(',0', '') + ' mil' : Math.round(v / 1000) + ' mil';
  function mapita(filas) {
    let m = caja.querySelector('.ue-mapa');
    if (!m) { m = document.createElement('div'); m.className = 'ue-mapa'; m.style.cssText = 'margin:.4rem 0 .6rem'; cuerpo.before(m); }
    const cel = 36, pad = 1.5, w = cel - 2 * pad, by = {}; filas.forEach(x => { by[x.pp] = x; });
    let s = '';
    for (const [p, [cx, cy]] of Object.entries(REJ)) {
      const x = by[p], x0 = cx * cel + pad, y0 = cy * cel + pad;
      if (!x) { s += `<rect x="${x0}" y="${y0}" width="${w}" height="${w}" rx="3" fill="none" stroke="var(--rule)"/><text x="${x0 + w / 2}" y="${y0 + 14}" text-anchor="middle" style="font-size:9px;fill:var(--muted)">${ABR[p]}</text>`; continue; }
      const u = parte(x.ult.p), cerca = x.riv.need < 10000;
      s += `<a href="#ue-${p}"><title>${esc(x.n)}: el último escaño, ${esc(u.n)}; ${esc(parte(x.riv.p).n)} se lo quitaría con ${nf(x.riv.need)} votos más</title>`
        + `<rect x="${x0}" y="${y0}" width="${w}" height="${w}" rx="3" fill="${u.c}" fill-opacity="${cerca ? 1 : .35}"/>`
        + `<text x="${x0 + w / 2}" y="${y0 + 14}" text-anchor="middle" style="font-size:10px;font-weight:700;fill:${cerca ? '#fff' : 'var(--fg)'}">${ABR[p]}</text>`
        + `<text x="${x0 + w / 2}" y="${y0 + 26}" text-anchor="middle" style="font-size:7.5px;fill:${cerca ? '#fff' : 'var(--fg)'}">${kfmt(x.riv.need)}</text></a>`;
    }
    m.innerHTML = `<svg viewBox="0 0 ${11 * cel} ${9 * cel}" role="img" aria-label="Mapa de cuadrados de las 52 provincias: el color de quien se lleva el último escaño y los votos que faltan para quitárselo" style="width:100%;max-width:560px;height:auto;display:block;font-family:var(--ui)">${s}</svg>`
      + '<p class="ue-m" style="margin:.3rem 0 0">Cada cuadrado, una provincia, en el color de quien se lleva el último escaño, con los votos que le faltan al siguiente para quitárselo. Más claro, si hacen falta 10.000 votos o más. Toca uno para ir a su provincia.</p>';
  }

  function pinta(F) {
    const A = F && F.ambitos && F.ambitos.PR;
    if (!A || !Object.values(A).some(o => o.c && o.c.some(x => x[1] > 0))) {
      if (!ULT) est.textContent = 'Interior empieza a dar el escrutinio a las 21.00. En cuanto lleguen los primeros votos, aquí estará el último escaño de cada provincia.';
      return;
    }
    if (ULT && (F.actualizado || '') < (ULT.actualizado || '')) return;   // nunca un dato más viejo
    ULT = F;
    const filas = [];
    for (const [pp, o] of Object.entries(A)) {
      const r = reparto(o.c.map(x => [x[0], x[1]]), o.bl || 0, o.el);
      if (r) filas.push({ pp, n: o.n, el: o.el, esc: o.esc, ...r });
    }
    filas.sort((a, b) => a.riv.need - b.riv.need);
    const TO = F.ambitos.TO, hora = new Date(F.actualizado || Date.now()).toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Madrid' });
    const mil = filas.filter(x => x.riv.need < 1000).length, diezmil = filas.filter(x => x.riv.need < 10000).length;
    est.innerHTML = `<b>Escrutado el ${f1e(TO && TO.esc != null ? TO.esc : 0)} % en España</b> · actualizado a las ${esc(hora)}. `
      + `Con estos votos, ${mil === 0 ? 'ningún último escaño se decide' : mil === 1 ? 'un último escaño se decide' : mil + ' últimos escaños se deciden'} por menos de 1.000 votos y ${diezmil === 0 ? 'ninguno' : diezmil} por menos de 10.000.`;
    mapita(filas);
    cuerpo.innerHTML = '<ol class="ue-lista">' + filas.map(x => {
      const u = parte(x.ult.p), v = parte(x.riv.p);
      return `<li id="ue-${x.pp}" style="scroll-margin-top:12px"><div class="ue-c"><b>${esc(x.n)}</b> <span class="ue-m">${x.el} ${x.el === 1 ? 'escaño' : 'escaños'} · ${f1e(x.esc)} % escrutado</span></div>`
        + `<div class="ue-d">${x.el === 1 ? 'El escaño' : 'El último'}: ${chip(u)} <span class="ue-m">(su ${x.s.get(x.ult.p)}.º escaño)</span></div>`
        + `<div class="ue-d">Se lo quitaría ${chip(v)} con <b>${nf(x.riv.need)}</b> votos más <span class="ue-m">(${f1(x.riv.need / x.V * 100)} % del voto válido)</span></div></li>`;
    }).join('') + '</ol>';
  }
  const tick = () => pide().then(pinta).catch(() => { if (!ULT) est.textContent = 'Sin conexión con el escrutinio, reintentando…'; });
  tick(); if (/\.workers\.dev\//.test(W)) setInterval(tick, 60000);   // datos congelados en la web: se leen una vez
})();
