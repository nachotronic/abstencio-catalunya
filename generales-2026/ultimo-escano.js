// El último escaño de cada provincia, en directo (Nacho, 29-11-2026 20:57: «una pieza de el último escaño de cada provincia.
// De cuántos votos les queda a cada uno»). Recuadro #ultimo-escano: lee el escrutinio del Worker (fichero de totales de Interior,
// «ambitos.PR»: votos y escaños de cada candidatura por provincia, y los blancos) y, por provincia, reparte con la ley d'Hondt
// (barrera del 3 % del voto válido, candidaturas más blancos; empate, la de más votos): quién se lleva el último escaño y cuántos
// votos más necesitaría la candidatura que está más cerca de quitárselo. Ordenado de menos a más votos. Cada minuto.
// Prueba primero el Worker (3 s) y, si no responde, la copia más reciente (mapaelectoral.es o raw.githubusercontent.com).
(() => {
  const caja = document.getElementById('ultimo-escano'); if (!caja) return;
  const W = 'https://generales-directo.nachotronic.workers.dev/resultados.json';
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
    est.innerHTML = `<b>Escrutado el ${f1(TO && TO.esc != null ? TO.esc : 0)} % en España</b> · actualizado a las ${esc(hora)}. `
      + `Con estos votos, ${mil === 0 ? 'ningún último escaño se decide' : mil === 1 ? 'un último escaño se decide' : mil + ' últimos escaños se deciden'} por menos de 1.000 votos y ${diezmil === 0 ? 'ninguno' : diezmil} por menos de 10.000.`;
    cuerpo.innerHTML = '<ol class="ue-lista">' + filas.map(x => {
      const u = parte(x.ult.p), v = parte(x.riv.p);
      return `<li><div class="ue-c"><b>${esc(x.n)}</b> <span class="ue-m">${x.el} ${x.el === 1 ? 'escaño' : 'escaños'} · ${f1(x.esc)} % escrutado</span></div>`
        + `<div class="ue-d">${x.el === 1 ? 'El escaño' : 'El último'}: ${chip(u)} <span class="ue-m">(su ${x.s.get(x.ult.p)}.º escaño)</span></div>`
        + `<div class="ue-d">Se lo quitaría ${chip(v)} con <b>${nf(x.riv.need)}</b> votos más <span class="ue-m">(${f1(x.riv.need / x.V * 100)} % del voto válido)</span></div></li>`;
    }).join('') + '</ol>';
  }
  const tick = () => pide().then(pinta).catch(() => { if (!ULT) est.textContent = 'Sin conexión con el escrutinio, reintentando…'; });
  tick(); setInterval(tick, 60000);
})();
