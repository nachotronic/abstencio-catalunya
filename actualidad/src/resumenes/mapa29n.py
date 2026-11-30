"""Mapa municipal interactivo de los reportajes del 29N: un solo juego de ficheros compartidos (la geometría y los resultados
de cada municipio), que el navegador descarga una vez y reutiliza en todas las piezas; cada pieza solo dice qué pintar.

- actualidad/datos-29n/geo.json: trazados SVG de los municipios (península y Baleares, y Canarias aparte), simplificados
  con mapa_ccaa.caminos() sobre la geometría del mapa (generales-2026/data/municipios.json).
- actualidad/datos-29n/municipios.json: por municipio, nombre, provincia, electores, participación 2026 y 2023 y cada
  candidatura (votos y % sobre válidos en 2026, % de 2023 de la misma familia), de resultados_29n.py.
- MAPA_JS: el componente. <div class="m29" data-m29="clave"></div> y D.M29[clave] = {modo, ...}:
    ganador        color del partido más votado en 2026
    cambio         solo los municipios que cambian de ganador desde 2023 (color del nuevo); el resto, gris claro
    voto:<FAM>     % de una candidatura (tramos)            dif:<FAM>  cambio en puntos desde 2023 (sube / baja)
    part           participación 2026 (tramos)               dpart      cambio de la participación desde 2023
    lista          solo los códigos de D.M29[clave].cods (con color c o el de su ganador)
  Opcional: geo (otra geometría de datos-29n, p. ej. geo-cataluna.json, más fina) y colores {cod: color} (manda sobre el modo).
  La ventana emergente enseña siempre el municipio: participación y candidaturas, con el cambio desde 2023.
Uso: python3 actualidad/src/resumenes/mapa29n.py (escribe los dos ficheros; CACHE_CAMINOS=<json> para no recalcular la geometría)
"""
import json
import os

import resultados_29n as R
from comun import RAIZ

SALIDA = RAIZ / 'actualidad/datos-29n'
# familia de 2026 -> columna comparable de 2023 (Sumar 2023 frente al Frente Amplio; Podemos fue dentro de Sumar en 2023)
COMP23 = {'PP': 'PP_NAV', 'PSOE': 'PSOE', 'VOX': 'VOX', 'FA': 'SUMAR', 'ERC': 'ERC', 'JUNTS': 'JUNTS', 'PNV': 'PNV', 'BILDU': 'BILDU',
          'BNG': 'BNG', 'CC': 'CC', 'TE': 'TE', 'SY': 'SY', 'UPL': 'UPL', 'XAV': 'XAV', 'CUP': 'CUP', 'NC': 'NC', 'FO': 'FO', 'AA': 'AA'}
FAMS = ['PP', 'PSOE', 'VOX', 'FA', 'PODEMOS', 'SALF', 'ERC', 'JUNTS', 'PNV', 'BILDU', 'BNG', 'AA', 'CC', 'TE', 'SY', 'UPL', 'XAV',
        'GBAI', 'PACMA', 'FO', 'CUP', 'NC']


def exporta():
    SALIDA.mkdir(exist_ok=True)
    cache = os.environ.get('CACHE_CAMINOS')
    if cache and os.path.exists(cache):
        CAM, H, CAMC, HC = json.load(open(cache))
    else:
        from mapa_ccaa import caminos
        PEN = [f'{i:02d}' for i in range(1, 53) if i not in (35, 38, 51, 52)]
        CAM, H = caminos(PEN, W=640, lat=40, umbral=3.5)
        CAMC, HC = caminos(['35', '38'], W=640, lat=28.3, umbral=2)
    json.dump({'W': 640, 'H': H, 'HC': HC, 'pen': CAM, 'can': CAMC}, open(SALIDA / 'geo.json', 'w'), separators=(',', ':'))
    M, M23 = R.M26, R.M23
    fams = [k for k in FAMS if k in M.columns] + sorted(k for k in R.P26 if k not in FAMS)
    out = {'fams': fams, 'nombres': [R.nom(k) for k in fams], 'colores': [R.col(k) for k in fams], 'mun': {}}
    for c, f in M.iterrows():
        if c not in R.MUNI.index:
            continue
        v23 = M23.loc[c] if c in M23.index else None
        cand = []
        for i, k in enumerate(fams):
            if f.get(k, 0) <= 0:
                continue
            a = round(1000 * f[k] / f.validos) if f.validos else 0
            b = None
            if v23 is not None and k in COMP23 and COMP23[k] in M23.columns and v23.validos and R.PR23.at[c[:2], COMP23[k]] > 0:   # sin lista en la provincia en 2023 (Vox en Santa Cruz de Tenerife): sin comparación
                b = round(1000 * v23[COMP23[k]] / v23.validos)
            cand.append([i, int(f[k]), a, b])
        cand = sorted(cand, key=lambda x: -x[1])[:6]
        p26 = round(1000 * f.votantes / f.censo) if f.censo else None
        p23 = round(1000 * v23.votantes / v23.censo) if v23 is not None and v23.censo else None
        out['mun'][c] = [R.MUNI.at[c, 'municipio'], R.prov(c), int(f.censo), p26, p23, cand]
    json.dump(out, open(SALIDA / 'municipios.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('geo', os.path.getsize(SALIDA / 'geo.json'), 'municipios', os.path.getsize(SALIDA / 'municipios.json'))


ESTILO = '''<style>
.m29{position:relative;margin:.6rem 0}.m29 svg{display:block;width:100%;height:auto}.m29 .can{max-width:62%;margin-top:.3rem}
.m29 path{stroke:var(--bg);stroke-width:.25;stroke-linejoin:round}.m29 path:hover{stroke:var(--fg);stroke-width:.8}.m29 path.mk{stroke:var(--fg);stroke-width:1.5px;vector-effect:non-scaling-stroke}
.m29 .rot{font-family:var(--ui);font-size:.9rem;color:var(--muted);margin:.2rem 0}
.m29 .cargando{font-family:var(--ui);color:var(--muted);font-size:.95rem}
.m29tip{position:absolute;z-index:6;pointer-events:none;background:var(--bg);color:var(--fg);border:1px solid var(--rule);border-radius:6px;
 box-shadow:0 4px 14px rgba(0,0,0,.18);font-family:var(--ui);font-size:.88rem;line-height:1.3;padding:.45rem .6rem;width:max-content;min-width:15.5rem;max-width:calc(100vw - 1.5rem)}
.m29tip b{font-size:1rem}.m29tip table{width:100%;border-collapse:collapse;margin-top:.3rem;font-variant-numeric:tabular-nums}
.m29tip td{padding:.08rem .15rem;border:0;white-space:nowrap}.m29tip td.n{text-align:right}.m29tip i{display:inline-block;width:.65em;height:.65em;border-radius:2px;margin-right:.3em}
.m29tip .s{color:var(--muted)}
</style>
'''

# El componente va dentro del <script> de datos de la pieza, después de «const D=...;» (construir.py solo copia ese).
JS = r"""
(()=>{const BASE='/actualidad/datos-29n/';let G=null,U=null;
const fmt=(x,d=1)=>(x/10).toLocaleString('es-ES',{minimumFractionDigits:d,maximumFractionDigits:d});
const fmn=x=>String(x).replace(/\B(?=(\d{3})+(?!\d))/g,'.');
const sg=x=>(x>0?'+':x<0?'−':'')+fmt(Math.abs(x));
const GG={};const carga=f=>(GG[f]&&U)?Promise.resolve():Promise.all([GG[f]?Promise.resolve(GG[f]):fetch(BASE+f).then(r=>r.json()),U?Promise.resolve(U):fetch(BASE+'municipios.json').then(r=>r.json())]).then(([g,u])=>{GG[f]=g;U=u});
const iF=k=>U.fams.indexOf(k);
function pop(c,extra){const m=U.mun[c];if(!m)return'';let h=`<b>${m[0]}</b> <span class="s">· ${m[1]}</span><br>`;
 h+=`Participación: ${m[3]!=null?fmt(m[3])+' %':'–'}${m[3]!=null&&m[4]!=null?` <span class="s">(${sg(m[3]-m[4])} desde 2023)</span>`:''}`;
 h+='<table>'+m[5].slice(0,6).map(([i,v,a,b])=>`<tr><td><i style="background:${U.colores[i]}"></i>${/^(08|17|25|43)/.test(c)&&U.fams[i]==='PSOE'?'PSC':U.nombres[i]}</td><td class="n">${fmn(v)}</td><td class="n">${fmt(a)} %</td><td class="n s">${b==null?'':sg(a-b)}</td></tr>`).join('')+'</table>';
 if(extra)h+=`<div class="s" style="margin-top:.25rem">${extra}</div>`;return h}
function color(c,o){if(o.colores&&o.colores[c])return o.colores[c];const m=U.mun[c];if(!m||!m[5].length)return'var(--grid)';const md=o.modo;
 if(md==='ganador'||md==='cambio'||md==='lista'){if(md==='lista'&&!(o.cods||[]).includes(c))return'var(--grid)';
  if(md==='cambio'&&!(o.cods||[]).includes(c))return'var(--grid)';if(o.c)return o.c;const a=m[5];if(a.length>1&&a[0][1]===a[1][1])return'#8a8486';return U.colores[a[0][0]]}
 const k=md.split(':')[1],i=iF(k),x=m[5].find(z=>z[0]===i);
 if(md.startsWith('voto:')){const v=x?x[2]:0,t=o.tramos;let j=0;while(j<t.length&&v>=t[j]*10)j++;return j?`color-mix(in srgb,${U.colores[i]} ${Math.round(100*j/t.length)}%,var(--bg))`:'var(--grid)'}
 if(md.startsWith('dif:')){if(!x||x[3]==null)return'var(--grid)';const d=x[2]-x[3],t=o.tramos;let j=0;while(j<t.length&&Math.abs(d)>=t[j]*10)j++;
  return d>=0?`color-mix(in srgb,${U.colores[i]} ${Math.round(100*j/t.length)}%,var(--bg))`:`color-mix(in srgb,#6b6b6b ${Math.round(100*j/t.length)}%,var(--bg))`}
 if(md==='part'){const v=m[3]||0,t=o.tramos;let j=0;while(j<t.length&&v>=t[j]*10)j++;return`color-mix(in srgb,#3a5a9b ${Math.round(100*j/t.length)}%,var(--bg))`}
 if(md==='dpart'){if(m[3]==null||m[4]==null)return'var(--grid)';const d=m[3]-m[4],t=o.tramos;let j=0;while(j<t.length&&Math.abs(d)>=t[j]*10)j++;
  return`color-mix(in srgb,${d>=0?'#2f6db5':'#c0563a'} ${Math.round(100*j/t.length)}%,var(--bg))`}
 return'var(--grid)'}
function pinta(box){const o=D.M29[box.dataset.m29];const G=GG[o.geo||'geo.json'];const sol=o.solo?new Set(o.solo):null;const mk=o.marca?new Set(o.marca):null;const svg=(cam,H,cls,et)=>{let s=`<svg class="${cls}" viewBox="0 0 ${G.W} ${H}" role="img" aria-label="${et}">`;
  const ks=Object.keys(cam);if(mk)ks.sort((x,y)=>mk.has(x)-mk.has(y));for(const c of ks){if(sol&&!sol.has(c.slice(0,2)))continue;s+=`<path data-k="${c}" fill="${color(c,o)}" d="${cam[c]}"${mk&&mk.has(c)?' class="mk"':''}/>`}return s+'</svg>'};
 let h=svg(G.pen,G.H,'pen',o.etiqueta||'Mapa municipal');if(G.can&&(!sol||[...sol].some(p=>p==='35'||p==='38')))h+='<p class="rot">Canarias</p>'+svg(G.can,G.HC,'can','Canarias');
 box.innerHTML=h;if(sol){const v=box.querySelector('svg.pen');try{const b=v.getBBox();if(b.width)v.setAttribute('viewBox',`${b.x-2} ${b.y-2} ${b.width+4} ${b.height+4}`)}catch(e){}}const t=document.createElement('div');t.className='m29tip';t.hidden=true;box.appendChild(t);let toque=0;
 const ver=ev=>{const e=ev.target.closest&&ev.target.closest('[data-k]');if(!e){t.hidden=true;return}const q=ev.touches?ev.touches[0]:ev,r=box.getBoundingClientRect();
  t.innerHTML=pop(e.dataset.k,(o.extra||{})[e.dataset.k]);t.hidden=false;const w=t.offsetWidth,x=q.clientX-r.left,y=q.clientY-r.top;
  t.style.left=Math.min(Math.max(x-w/2,0),box.clientWidth-w)+'px';t.style.top=(y>t.offsetHeight+16?y-t.offsetHeight-12:y+18)+'px'};
 box.addEventListener('mousemove',ver);box.addEventListener('click',ver);box.addEventListener('touchstart',ev=>{toque=Date.now();ver(ev)},{passive:true});
 box.addEventListener('mouseleave',()=>{if(Date.now()-toque>1000)t.hidden=true})}
const cajas=[...document.querySelectorAll('[data-m29]')];if(!cajas.length)return;
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){io.unobserve(e.target);carga(D.M29[e.target.dataset.m29].geo||'geo.json').then(()=>pinta(e.target)).catch(()=>{e.target.innerHTML='<p class="cargando">No se ha podido cargar el mapa.</p>'})}}),{rootMargin:'400px'});
cajas.forEach(b=>{b.innerHTML='<p class="cargando">Cargando el mapa…</p>';io.observe(b)})})();
"""


def caja(clave):
    return f'<div class="m29" data-m29="{clave}"></div>'


if __name__ == '__main__':
    exporta()
