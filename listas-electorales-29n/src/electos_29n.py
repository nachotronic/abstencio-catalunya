"""Diputados que consiguen escaño el 29N, con enlace a su ficha (Nacho, 30-11-2026: «Podías enlazar a fichas de los que
salen elegidos. Con sus declaraciones de bienes, si las hubiera o breve bio»).

Interior da los escaños de cada lista, no los nombres: los elegidos son los primeros de cada lista del BOE (candidaturas
proclamadas) según esos escaños. Son provisionales hasta el escrutinio definitivo de las juntas electorales (y el voto
desde el extranjero, CERA, puede mover algún escaño).

Dos pasos:
- python3 listas-electorales-29n/src/electos_29n.py --datos <resultados.json del directo>
  escribe datos/electos-29n.json (provincia → listas con escaño → nombres, puesto y ficha) y
  generales-2026/data/fichas-electos-29n.json (para la portada).
- python3 listas-electorales-29n/src/electos_29n.py
  escribe, en las páginas ya publicadas y entre marcas <!--electos--> … <!--/electos-->:
  · en la ficha de cada elegido, un párrafo arriba;
  · en la página de listas de cada provincia, el bloque «Quién consigue escaño» antes de las listas;
  · en la página de cada provincia (elecciones/…), la lista de diputados dentro de «Resultados»;
  · en la página de resultados de España, los 350 por provincia.
  No toca title, description, H1, canonical ni fechas (lo comprueba). Idempotente.
"""
import html, importlib.util, json, pathlib, re, sys, unicodedata

sys.dont_write_bytecode = True
RAIZ = pathlib.Path(__file__).resolve().parents[2]
CARPETA = RAIZ / 'listas-electorales-29n'
DATOS = CARPETA / 'datos' / 'electos-29n.json'
PORTADA = RAIZ / 'generales-2026' / 'data' / 'fichas-electos-29n.json'
RESULTADOS = RAIZ / 'elecciones' / 'resultados-elecciones-generales-2026' / 'index.html'
sys.path.insert(0, str(RAIZ / 'src'))
from territorios_rutas import CCAA, PROV_CCAA, PROV_NOMBRE, PROV_SLUG, ruta_provincia  # noqa: E402

# Interior → siglas de la lista en el BOE, cuando no coinciden
ALIAS = {'PSEEEPSOE': 'PSOE', ('31', 'EHBILDU'): 'EHBILDUERC'}
# cómo se nombra cada lista en el texto (las demás, con sus siglas del BOE)
NOMBRE = {'VOX': 'Vox', 'JxCat': 'Junts', 'FA': 'Frente Amplio', 'ADELANTE ANDALUCÍA': 'Adelante Andalucía', 'EH BILDU': 'EH Bildu',
          'EH BILDU-ERC': 'EH Bildu-ERC', 'EAJ-PNV': 'PNV', 'COMPROMIS-EUPV-PODEM-ERPV': 'Compromís-EUPV-Podem-ERPV',
          'COMUNS-FRONT AMPLI': 'Comuns-Front Ampli', 'B.N.G.': 'BNG', '1.ºCAN-CCa': 'Coalición Canaria', 'CCa-1.ºCAN': 'Coalición Canaria',
          'CHA-IU-MS-FRENTE AMPLIO': 'CHA-IU-MS-Frente Amplio'}
COLOR = {'PP': '#1d84ce', 'UPN-PP': '#1d84ce', 'VOX': '#5ac035'}


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def nor(t):
    return re.sub(r'[^A-Z0-9]', '', unicodedata.normalize('NFKD', t or '').encode('ascii', 'ignore').decode().upper())


def nombre_lista(s):
    return NOMBRE.get(s, s)


def color(s):
    if s in COLOR:
        return COLOR[s]
    if 'PSOE' in s or s == 'PSC':
        return '#e30613'
    return 'var(--muted)'


def quita(t, ini, fin):
    return re.sub(re.escape(ini) + '.*?' + re.escape(fin), '', t, flags=re.S)


def _bio():
    spec = importlib.util.spec_from_file_location('biografias', CARPETA / 'src' / 'biografias.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def miles(n):
    return f'{n:,}'.replace(',', '.')


# ---------- datos ----------

def datos(fuente):
    import urllib.request
    if fuente.startswith('http'):
        F = json.load(urllib.request.urlopen(urllib.request.Request(fuente, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60))
    else:
        F = json.loads(pathlib.Path(fuente).read_text(encoding='utf-8'))
    P = json.loads((CARPETA / 'datos' / '2026-proclamadas.json').read_text(encoding='utf-8'))
    cong = {}
    for c in P['candidaturas']:
        if c['camara'] == 'congreso':
            cong.setdefault(c['prov'], []).append(c)
    TO = F['ambitos']['TO']
    out = {'actualizado': F['actualizado'], 'escrutado': TO['esc'], 'fuente_boe': P['boe'], 'provincias': {}}
    total = 0
    for pr, a in sorted(F['ambitos']['PR'].items()):
        listas = []
        for s, v, e in sorted(a['c'], key=lambda x: (-x[2], -x[1])):
            if not e:
                continue
            k = ALIAS.get((pr, nor(s)), ALIAS.get(nor(s), nor(s)))
            cs = [c for c in cong[pr] if nor(c['siglas']) == k]
            assert len(cs) == 1, f'{pr} {s}: {len(cs)} listas en el BOE'
            c = cs[0]
            assert len(c['titulares']) >= e, f'{pr} {s}: {e} escaños y {len(c["titulares"])} titulares'
            gente = []
            for t in c['titulares'][:e]:
                d = CARPETA / PROV_SLUG[pr]
                f = [x for x in [d / slug(t['nombre'])] + sorted(d.glob(slug(t['nombre']) + '-*')) if (x / 'index.html').exists()]
                ficha = ''
                for x in f:   # la ficha tiene que ser de esta persona y de esta lista
                    h = (x / 'index.html').read_text(encoding='utf-8')
                    if re.search(r'<h1[^>]*>' + re.escape(html.escape(t['nombre'], quote=False)), h) and f'puesto {t["n"]} de la lista de {html.escape(c["denominacion"], quote=False)}' in h:
                        ficha = f'{PROV_SLUG[pr]}/{x.name}'
                        break
                gente.append({'n': t['n'], 'nombre': t['nombre'], 'ficha': ficha})
            listas.append({'siglas': c['siglas'], 'interior': s, 'escanos': e, 'votos': v, 'electos': gente})
            total += e
        out['provincias'][pr] = {'nombre': a['n'], 'escrutado': a['esc'], 'listas': listas}
    assert total == 350, total
    DATOS.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    por = {pr: {g['nombre']: g['ficha'] for l in x['listas'] for g in l['electos'] if g['ficha']} for pr, x in out['provincias'].items()}
    PORTADA.write_text(json.dumps(por, ensure_ascii=False, separators=(',', ':'), sort_keys=True), encoding='utf-8')
    sin = [(pr, g['nombre']) for pr, x in out['provincias'].items() for l in x['listas'] for g in l['electos'] if not g['ficha']]
    print(f'electos: {total} diputados, {total - len(sin)} con ficha', *(['sin ficha:', sin] if sin else []))


# ---------- bloques ----------

def cuando(D):
    a, m, d = D['actualizado'][:10].split('-')
    meses = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
    return f'{int(d)} de {meses[int(m) - 1]} de {a}'


def esc_txt(x):
    return f'{x:g}'.replace('.', ',') + ' %'


def aviso(D, x=None):
    e = x['escrutado'] if x else D['escrutado']
    return (f'Escrutinio provisional del Ministerio del Interior ({esc_txt(e)} escrutado, datos del {cuando(D)}). Interior da los escaños de cada lista; '
            f'los nombres son los primeros de cada lista proclamada en el BOE. Pueden cambiar con el voto desde el extranjero y el escrutinio definitivo de las juntas electorales.')


def nombre_html(g, raiz):
    e = html.escape
    return f'<a href="{raiz}listas-electorales-29n/{g["ficha"]}/">{e(g["nombre"])}</a>' if g['ficha'] else e(g['nombre'])


def lista_html(x, raiz):
    e = html.escape
    filas = ''.join(f'<li><i class="el-pt" style="background:{color(l["siglas"])}"></i><b>{e(nombre_lista(l["siglas"]))}</b> '
                    f'<span class="el-n">({l["escanos"]})</span>: {", ".join(nombre_html(g, raiz) for g in l["electos"])}</li>' for l in x['listas'])
    return f'<ul class="electos">{filas}</ul>'


ESTILO = ('<!--electos:css--><style>.electos{list-style:none;padding:0;margin:.4rem 0 1rem;font-family:var(--ui,inherit)}'
          '.electos li{padding:.35rem 0;border-top:1px solid var(--rule,var(--line,#ddd));line-height:1.45}'
          '.electos .el-pt{display:inline-block;width:.6rem;height:.6rem;border-radius:2px;margin-right:.4rem}'
          '.electos .el-n{color:var(--muted)}.electos-aviso{font-size:.8rem;color:var(--muted)}'
          '.electos-prov h3{font-size:1rem;margin:1rem 0 .2rem}</style><!--/electos:css-->')


def con_estilo(t):
    t = quita(t, '<!--electos:css-->', '<!--/electos:css-->')
    i = t.index('</head>')
    # Delante de lo que biografias.py añade al final del <head>, para que el orden no cambie entre ejecuciones.
    i = min([i] + [j for j in (t.find('<!--bio:css-->', 0, i), t.find('<!--bio:ld-->', 0, i)) if j != -1])
    return t[:i] + ESTILO + t[i:]


def en_ficha(t, D, pr, l, g):
    e = html.escape
    x = D['provincias'][pr]
    t = quita(t, '<!--electos-->', '<!--/electos-->')
    corto = PROV_NOMBRE[pr].split('/')[0]
    otros = [h for h in l['electos'] if h is not g]
    frase = (f'Consigue escaño en el Congreso por {e(corto)} en las elecciones del 29 de noviembre de 2026, según el escrutinio provisional del Ministerio del Interior '
             f'({esc_txt(x["escrutado"])} escrutado). La lista {"del" if l["siglas"].startswith(("PP", "PS")) else "de"} {e(nombre_lista(l["siglas"]))} obtiene '
             f'{l["escanos"]} {"escaño" if l["escanos"] == 1 else "escaños"} en {e(corto)}')
    if otros:
        frase += f', que son también para {", ".join(nombre_html(h, "../../../") for h in otros[:-1])}{" y " if len(otros) > 1 else ""}{nombre_html(otros[-1], "../../../")}'
    frase += ('. El escaño es provisional hasta el escrutinio definitivo de las juntas electorales. '
              f'<a href="../#diputados-29n">Todos los diputados por {e(corto)}</a> · <a href="../../../elecciones/resultados-elecciones-generales-2026/#diputados-29n">los 350 de toda España</a>.')
    bloque = f'<!--electos--><p data-tipo="dato" class="electo-29n"><b>Escaño el 29N.</b> {frase}</p><!--/electos-->'
    # Antes de la biografía (si la hay) y del primer dato: biografias.py vuelve a poner la suya justo antes del dato,
    # así que el orden queda estable con cualquiera de los dos scripts que se ejecute después.
    i = t.index('<p data-tipo="dato">')
    j = t.rfind('<!--bio-->', 0, i)
    if j != -1 and '<!--/bio-->' in t[j:i]:
        i = j
    return t[:i] + bloque + t[i:]


def en_listas_provincia(t, D, pr):
    e = html.escape
    x = D['provincias'][pr]
    corto = PROV_NOMBRE[pr].split('/')[0]
    t = quita(t, '<!--electos-->', '<!--/electos-->')
    n = sum(l['escanos'] for l in x['listas'])
    bloque = (f'<!--electos--><section class="electos-prov"><h2 id="diputados-29n">Quién consigue escaño por {e(corto)} el 29N</h2>'
              f'<p data-tipo="dato">{e(corto)} elige {n} {"diputado" if n == 1 else "diputados"}. Estos son, lista a lista, con el enlace a su ficha:</p>'
              f'{lista_html(x, "../../")}<p class="electos-aviso">{e(aviso(D, x))} '
              f'<a href="../../elecciones/resultados-elecciones-generales-2026/#diputados-29n">Los 350 diputados de toda España</a>.</p></section><!--/electos-->')
    i = t.index('<h2>Candidatos al Congreso por')
    return con_estilo(t[:i] + bloque + t[i:])


def en_territorio(t, D, pr, raiz):
    e = html.escape
    x = D['provincias'][pr]
    corto = PROV_NOMBRE[pr].split('/')[0]
    t = quita(t, '<!--electos-->', '<!--/electos-->')
    bloque = (f'<!--electos--><div class="electos-prov"><h3 id="diputados-29n">Diputados por {e(corto)} tras el 29N</h3>'
              f'{lista_html(x, raiz)}<p class="electos-aviso">{e(aviso(D, x))} '
              f'<a href="{raiz}listas-electorales-29n/{PROV_SLUG[pr]}/">Todas las listas de {e(corto)}</a>.</p></div><!--/electos-->')
    i = t.index('<h2 id="resultados-29n">')
    j = t.index('<h2', i + 5)
    return con_estilo(t[:j] + bloque + t[j:])


def en_resultados(t, D):
    e = html.escape
    t = quita(t, '<!--electos-->', '<!--/electos-->')
    partes = []
    for c, (nom, _, provs) in CCAA.items():
        for pr in provs:
            x = D['provincias'][pr]
            corto = PROV_NOMBRE[pr].split('/')[0]
            partes.append(f'<h3>{e(corto)} <span class="el-n">({sum(l["escanos"] for l in x["listas"])})</span></h3>{lista_html(x, "../../")}')
    con = sum(1 for x in D['provincias'].values() for l in x['listas'] for g in l['electos'] if g['ficha'])
    bloque = (f'<!--electos--><section class="electos-prov"><h2 id="diputados-29n">Los 350 diputados del 29N, provincia a provincia</h2>'
              f'<p data-tipo="dato">Quién consigue escaño en el Congreso en cada provincia, lista a lista. Cada nombre lleva a su ficha ({con} de 350): '
              f'quién es, con la fuente, y para quienes ya eran diputados, sus declaraciones de bienes al Congreso.</p>'
              f'<p class="electos-aviso">{e(aviso(D))}</p>{"".join(partes)}</section><!--/electos-->')
    i = t.rindex('<', 0, t.index(' id="escanos"'))   # antes del bloque de escaños (un <h2> hasta el 14-12-2026; ahora un <p>)
    return con_estilo(t[:i] + bloque + t[i:])


def escribe(f, nuevo, bio, cambios):
    viejo = f.read_text(encoding='utf-8')
    assert bio.cabeceras(nuevo) == bio.cabeceras(viejo), f'{f}: cambiaría title, description, H1 o canonical'
    if nuevo != viejo:
        if '--comprobar' not in sys.argv:
            f.write_text(nuevo, encoding='utf-8')
        cambios.append(f)


def main():
    if '--datos' in sys.argv:
        return datos(sys.argv[sys.argv.index('--datos') + 1])
    D = json.loads(DATOS.read_text(encoding='utf-8'))
    bio = _bio()
    cambios = []
    for pr, x in D['provincias'].items():
        for l in x['listas']:
            for g in l['electos']:
                if g['ficha']:
                    f = CARPETA / g['ficha'] / 'index.html'
                    escribe(f, en_ficha(f.read_text(encoding='utf-8'), D, pr, l, g), bio, cambios)
        f = CARPETA / PROV_SLUG[pr] / 'index.html'
        escribe(f, en_listas_provincia(f.read_text(encoding='utf-8'), D, pr), bio, cambios)
        ruta = ruta_provincia(pr)
        f = RAIZ / ruta / 'index.html'
        escribe(f, en_territorio(f.read_text(encoding='utf-8'), D, pr, '../' * ruta.count('/')), bio, cambios)
    escribe(RESULTADOS, en_resultados(RESULTADOS.read_text(encoding='utf-8'), D), bio, cambios)
    print(f'electos: {len(cambios)} páginas {"cambiarían" if "--comprobar" in sys.argv else "reescritas"}')


if __name__ == '__main__':
    main()
