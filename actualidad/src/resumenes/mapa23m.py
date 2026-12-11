"""Mapa municipal interactivo de las piezas del 23-M: la misma geometría que el de los reportajes del 29N
(actualidad/datos-29n/geo.json, y municipios.json solo para el nombre y la provincia), pero la ventana enseña los datos de
cada pieza, no el 29N.

<div class="m29" data-m23="clave"></div> y D.M23[clave] = {colores: {cod: color}, pop: {cod: [nota, filas]}, etiqueta}
- colores: color de cada municipio (el resto, gris claro).
- pop: nota (texto) y filas [[nombre, color, votos, porcentaje × 10, concejales o -1]]; la ventana enseña votos y porcentaje.
Para aligerar: un color puede ser un índice de D.M23[clave].paleta, y una fila puede ser [i, votos, porcentaje × 10, concejales],
con i índice de D.M23[clave].ley = [[nombre, color], ...]. compacta() hace las dos cosas.
"""


def compacta(o):
    paleta, ley = [], []
    def ip(c):
        if c not in paleta:
            paleta.append(c)
        return paleta.index(c)
    def il(nc):
        if nc not in ley:
            ley.append(nc)
        return ley.index(nc)
    o['colores'] = {k: ip(v) for k, v in o.get('colores', {}).items()}
    o['pop'] = {k: [nota, [[il([f[0], f[1]]), f[2], f[3], f[4]] for f in filas]] for k, (nota, filas) in o.get('pop', {}).items()}
    o['paleta'], o['ley'] = paleta, ley
    return o
ESTILO = '''<style>
.m29{position:relative;margin:.6rem 0}.m29 svg{display:block;width:100%;height:auto}.m29 .can{max-width:62%;margin-top:.3rem}
.m29 path{stroke:var(--bg);stroke-width:.25;stroke-linejoin:round}.m29 path:hover{stroke:var(--fg);stroke-width:.8}
.m29 .rot{font-family:var(--ui);font-size:.9rem;color:var(--muted);margin:.2rem 0}
.m29 .cargando{font-family:var(--ui);color:var(--muted);font-size:.95rem}
.m29tip{position:absolute;z-index:6;pointer-events:none;background:var(--bg);color:var(--fg);border:1px solid var(--rule);border-radius:6px;
 box-shadow:0 4px 14px rgba(0,0,0,.18);font-family:var(--ui);font-size:.88rem;line-height:1.3;padding:.45rem .6rem;width:max-content;min-width:14rem;max-width:calc(100vw - 1.5rem)}
.m29tip b{font-size:1rem}.m29tip table{width:100%;border-collapse:collapse;margin-top:.3rem;font-variant-numeric:tabular-nums}
.m29tip td{padding:.08rem .15rem;border:0;white-space:nowrap}.m29tip td.n{text-align:right}.m29tip i{display:inline-block;width:.65em;height:.65em;border-radius:2px;margin-right:.3em}
.m29tip .s{color:var(--muted)}
</style>
'''

JS = r"""
(()=>{const BASE='/actualidad/datos-29n/';let G=null,U=null;
const fmt=x=>(x/10).toLocaleString('es-ES',{minimumFractionDigits:1,maximumFractionDigits:1});
const fmn=x=>String(x).replace(/\B(?=(\d{3})+(?!\d))/g,'.');
const carga=()=>G&&U?Promise.resolve():Promise.all([fetch(BASE+'geo.json').then(r=>r.json()),fetch(BASE+'municipios.json').then(r=>r.json())]).then(([g,u])=>{G=g;U=u});
function pop(c,o){const m=U.mun[c],p=(o.pop||{})[c];if(!m&&!p)return'';let h=`<b>${m?m[0]:c}</b>${m?` <span class="s">· ${m[1]}</span>`:''}`;
 if(p&&p[0])h+=`<div style="margin-top:.2rem">${p[0]}</div>`;
 if(p&&p[1]&&p[1].length){const e=p[1].some(f=>f[f.length-1]>=0);h+='<table>'+p[1].map(f=>f.length===4?[...o.ley[f[0]],f[1],f[2],f[3]]:f).map(([n,col,v,a,s])=>`<tr><td><i style="background:${col}"></i>${n}</td><td class="n">${fmn(v)}</td><td class="n">${fmt(a)} %</td>${e?`<td class="n s">${s>=0?s+' conc.':''}</td>`:''}</tr>`).join('')+'</table>'}
 return h}
function pinta(box){const o=D.M23[box.dataset.m23];const col=c=>{const v=(o.colores||{})[c];return v==null?'var(--grid)':typeof v==='number'?o.paleta[v]:v};
 const svg=(cam,H,cls,et)=>{let s=`<svg class="${cls}" viewBox="0 0 ${G.W} ${H}" role="img" aria-label="${et}">`;for(const c of Object.keys(cam))s+=`<path data-k="${c}" fill="${col(c)}" d="${cam[c]}"/>`;return s+'</svg>'};
 box.innerHTML=svg(G.pen,G.H,'pen',o.etiqueta||'Mapa municipal')+'<p class="rot">Canarias</p>'+svg(G.can,G.HC,'can','Canarias');
 const t=document.createElement('div');t.className='m29tip';t.hidden=true;box.appendChild(t);let toque=0;
 const ver=ev=>{const e=ev.target.closest&&ev.target.closest('[data-k]');if(!e){t.hidden=true;return}const q=ev.touches?ev.touches[0]:ev,r=box.getBoundingClientRect();
  const h=pop(e.dataset.k,o);if(!h){t.hidden=true;return}t.innerHTML=h;t.hidden=false;const w=t.offsetWidth,x=q.clientX-r.left,y=q.clientY-r.top;
  t.style.left=Math.min(Math.max(x-w/2,0),box.clientWidth-w)+'px';t.style.top=(y>t.offsetHeight+16?y-t.offsetHeight-12:y+18)+'px'};
 box.addEventListener('mousemove',ver);box.addEventListener('click',ver);box.addEventListener('touchstart',ev=>{toque=Date.now();ver(ev)},{passive:true});
 box.addEventListener('mouseleave',()=>{if(Date.now()-toque>1000)t.hidden=true})}
const cajas=[...document.querySelectorAll('[data-m23]')];if(!cajas.length)return;
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){io.unobserve(e.target);carga().then(()=>pinta(e.target)).catch(()=>{e.target.innerHTML='<p class="cargando">No se ha podido cargar el mapa.</p>'})}}),{rootMargin:'400px'});
cajas.forEach(b=>{b.innerHTML='<p class="cargando">Cargando el mapa…</p>';io.observe(b)})})();
"""


def caja(clave):
    return f'<div class="m29" data-m23="{clave}"></div>'
