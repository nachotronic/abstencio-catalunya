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
