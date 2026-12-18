// Escrutado del 29N en la ficha de un municipio (/municipio/<provincia>/<municipio>/).
//
// Lee el mismo JSON normalizado que el mapa de la portada (formato en src/actualizar_29n.py):
//   - la URL sale de generales-2026/data/meta.json (directo.url), la misma que enciende el mapa la noche electoral;
//   - si esa URL es la del Worker (…/resultados.json), pide solo su provincia: …/provincia/<pp>.json;
//   - para ensayar sin datos reales: ?directo=data/simulacro.json (ruta relativa a generales-2026/) o una URL completa.
// Sin URL no hace nada: la ficha solo muestra el aviso estático de que el escrutinio aparecerá ahí.
// Refresca cada minuto. Muestra cada candidatura por separado (no por familias) y compara con 2023 solo la participación.
(function () {
  const caja = document.getElementById('directo-mun');
  if (!caja) return;
  const COD = caja.dataset.mun, RAIZ = new URL(caja.dataset.raiz || './', location.href);
  const BASE = new URL('generales-2026/', RAIZ);
  const A23 = JSON.parse(caja.dataset.r23 || '{}');   // {"part": participación de 2023 sobre el censo residente}
  const pct = x => (x * 100).toLocaleString('es-ES', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + ' %';
  const nf = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');   // 27.237 (también 4 cifras: 1.234)
  const pts = x => (Math.round(x * 1000) === 0 ? '' : x > 0 ? '+' : '−') + Math.abs(x * 100).toLocaleString('es-ES', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  fetch(new URL('data/meta.json', BASE)).then(r => r.json()).then(META => {
    const q = new URLSearchParams(location.search).get('directo') || (META.directo && META.directo.url);
    if (!q) return;
    let url = /^(https?:)?\/\//.test(q) ? q : new URL(q.replace(/^\.?\//, ''), BASE).href;
    // Del Worker basta la provincia del municipio (unos 30 KB por minuto en vez del país entero, 1,4 MB)
    if (/\/resultados\.json$/.test(url) && /^https?:/.test(url)) url = url.replace(/\/resultados\.json$/, `/provincia/${String(COD).padStart(5, '0').slice(0, 2)}.json`);
    const REG = (META.reglas || []).map(([c, p]) => [c, new RegExp(p)]);
    const FAM = {}; (META.familias || []).forEach(f => FAM[f.cod] = f);
    // Como familia() de partidos.py y famDe() de app.js: siglas tal cual y sin puntos.
    const famDe = s => { const a = (s || '').toUpperCase().trim(); for (const x of [a, a.replace(/\./g, '')]) for (const [c, r] of REG) if (r.test(x)) return c; return 'OTROS'; };
    const nombre = META.directo.nombre || '29N';
    // Plan B del 29N: hay redes que bloquean el Worker (workers.dev, de Cloudflare) durante el fútbol. Si no responde en 3 s,
    // se leen las dos copias, la de mapaelectoral.es (cada avance de participación, hasta las 20:00) y la de
    // raw.githubusercontent.com (cada 2 minutos, workflow «Directo 29N: copia del Worker»), y se usa la más reciente.
    // Se sigue con las copias 10 vueltas antes de volver a probar el Worker. Nunca se pinta un dato más viejo que el último.
    const COPIAS = ['https://mapaelectoral.es/generales-2026/data/directo/', 'https://raw.githubusercontent.com/nachotronic/abstencio-catalunya/directo-espejo/'];
    let ESPN = 0, ULTJ = null;
    async function pideDirecto(url) {
      const q = u => u + (u.includes('?') ? '&' : '?') + 't=' + Date.now(), pu = /\/pieurna\.json/.test(url);
      if (!/\.workers\.dev\//.test(url)) return fetch(q(url), { cache: 'no-store' });
      const sale = j => { if (!pu) { if (ULTJ && j && (j.actualizado || '') < (ULTJ.actualizado || '')) j = ULTJ; else ULTJ = j; } return { ok: true, status: 200, json: async () => j }; };
      if (ESPN <= 0) {
        const c = new AbortController(), to = setTimeout(() => c.abort(), 3000);
        try { const r = await fetch(q(url), { cache: 'no-store', signal: c.signal }); clearTimeout(to); if (r.status === 404) return r; if (r.ok) return sale(await r.json()); } catch (e) { clearTimeout(to); }
        ESPN = 10;
      }
      ESPN--;
      const f = pu ? 'pieurna.json' : 'resultados.json';
      const v = await Promise.allSettled(COPIAS.map(u => fetch(q(u + f), { cache: 'no-store' }).then(r => r.ok ? r.json() : Promise.reject(r.status))));
      const js = v.filter(x => x.status === 'fulfilled' && x.value).map(x => x.value).sort((a, b) => (b.actualizado || '').localeCompare(a.actualizado || ''));
      return js.length ? sale(js[0]) : { ok: false, status: 503, json: async () => null };
    }
    const tick = () => pideDirecto(url)
      .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(F => pinta(F, famDe, FAM, nombre))
      .catch(() => { const e = caja.querySelector('.d-estado'); if (e) e.textContent = 'Sin conexión con los resultados, reintentando…'; });
    tick(); if (/\.workers\.dev\//.test(url)) setInterval(tick, 60000);   // datos congelados en la web: se leen una vez
  }).catch(() => {});

  function pinta(F, famDe, FAM, nombre) {
    const a = F.mun && (F.mun[COD] || F.mun[String(+COD)]);
    if (!a) return;
    const [ct, ce, vot, bl, , ...v] = a;
    // Por candidatura, no por familia: el 29N listas que en 2023 iban juntas (Sumar y Podemos) se presentan por separado.
    const L = F.siglas.map((s, k) => ({ s, n: v[k] || 0, col: (FAM[famDe(s)] || {}).color || '#999' }));
    const val = L.reduce((t, x) => t + x.n, 0) + bl;
    caja.querySelector('.d-aviso').hidden = true;
    const t = F.actualizado ? new Date(F.actualizado) : new Date();
    const hora = t.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Madrid' });
    const escr = ct ? ce / ct : 0;
    let h = `<p class="d-estado">${F.simulacro ? '<b>Simulacro con datos del 23J.</b> ' : ''}${esc(nombre)} · escrutado el ${pct(escr)} del censo · actualizado a las ${hora}</p>`;
    if (!ce || !val) {
      caja.querySelector('.d-cuerpo').innerHTML = h + '<p>Todavía no hay mesas escrutadas en el municipio.</p>';
      return;
    }
    const ord = L.filter(x => x.n / val >= 0.005).sort((x, y) => y.n - x.n);
    const resto = L.filter(x => x.n / val < 0.005).reduce((t, x) => t + x.n, 0);
    if (resto) ord.push({ s: 'Otras', n: resto, col: '#999' });
    const mx = Math.max(...ord.map(x => x.n));
    const part = vot / ce;
    h += `<p data-tipo="dato">Con el ${pct(escr)} del censo escrutado, la candidatura más votada es ${esc(ord[0].s)}, con el ${pct(ord[0].n / val)} del voto válido (${nf(ord[0].n)} votos). `
      + `Participación: ${pct(part)}` + (A23.part ? ` (${pts(part - A23.part)} puntos frente a 2023, sobre las mesas escrutadas).` : '.') + '</p>';
    // Votos junto al porcentaje (Nacho, 30-11: «poner los votos junto al porcentaje en el gráfico principal»): el % arriba y los votos
    // debajo, en pequeño; la última columna se ensancha (auto) para que quepan los votos de Madrid o Barcelona.
    h += '<div class="d-barras">' + ord.map(x => `<div class="d-fila" style="grid-template-columns:minmax(6em,9.5em) 1fr auto"><span class="d-et">${esc(x.s)}</span>`
      + `<span class="d-bar"><i style="width:${(x.n / mx * 100).toFixed(1)}%;background:${x.col}"></i></span>`
      + `<span class="d-va" style="text-align:right">${pct(x.n / val)}<span style="display:block;font-size:12px;line-height:1.2;white-space:nowrap">${nf(x.n)} votos</span></span></div>`).join('') + '</div>';
    h += '<p class="leyenda">Escrutinio provisional del Ministerio del Interior, sobre voto válido (candidaturas más blancos) y sin el voto desde el extranjero (CERA). '
      + 'Cambia hasta el escrutinio definitivo de las juntas electorales. El resultado de 2023, más abajo.</p>';
    caja.querySelector('.d-cuerpo').innerHTML = h;
  }
})();
