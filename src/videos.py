"""Carrusel «Vídeos en X» de la portada (Nacho, 28-10-2026), entre las marcas <!--videos:portada-->, debajo del del Atlas.

Cada tarjeta es un fotograma del vídeo (img/videos/<nombre>.jpg, 360 × 480: el tercio de arriba,
donde van los textos y las cifras; abajo queda la zona segura vacía de los Shorts) que enlaza al tuit en X.
Sin embeds de X: su widgets.js pesa más que todo el carrusel y frenaría el mapa. Mientras no se apunte
el enlace del tuit ('tuit'), la tarjeta lleva a la pestaña de vídeos del perfil @_mapaelectoral.

Los vídeos (x-<nombre>.mp4) están en /mnt/project-files/videos/, nunca en el repositorio. Para añadir uno:
ponlo al principio de VIDEOS (los más nuevos delante) y lanza

    python3 src/videos.py            # fotogramas que falten + carrusel en index.html
    python3 src/movil.py             # (lo hace también src/seo.py)
"""
import html, pathlib, re, subprocess
from veda import en_veda   # veda de encuestas del 29N

ROOT = pathlib.Path(__file__).resolve().parent.parent
VIDEOS_DIR = pathlib.Path('/mnt/project-files/videos')
PERFIL = 'https://x.com/_mapaelectoral'

# nombre del mp4 (x-<nombre>.mp4), segundo del fotograma, antetítulo, titular, enlace del tuit
VIDEOS = [
    dict(nombre='eeuu-congreso-scroll', t=8, k='Estados Unidos', titulo='Los demócratas, con 229 escaños en la Cámara de EE. UU.: el mapa, distrito a distrito', tuit=''),
    dict(nombre='eeuu-resultados-scroll', t=5, k='Estados Unidos', titulo='Los demócratas ganan escaños de Carolina del Norte a Texas', tuit=''),
    dict(nombre='como-votar-29n', t=7, k='Cómo votar', titulo='Cómo votar el 29N: horario, qué llevar y dónde te toca', tuit=''),
    dict(nombre='voto-correo-guia', t=8, k='Voto por correo', titulo='Voto por correo: pídelo hasta el 19 de noviembre', tuit=''),
    dict(nombre='mesa-electoral-guia', t=8, k='Mesa electoral', titulo='Si te toca mesa el 29N: plazos, excusas y qué pasa si no vas', tuit=''),
    dict(nombre='tarjeta-censal-guia', t=8, k='Tarjeta censal', titulo='La tarjeta censal no hace falta para votar', tuit=''),
    dict(nombre='bulgaria-scroll', t=5, k='Bulgaria', titulo='Yotova ganó en 256 de los 265 municipios de Bulgaria', tuit=''),
    dict(nombre='banez-scroll', t=8.5, k='Huelva', titulo='Báñez y el PP en Huelva: de 9 municipios a 17', tuit=''),
    dict(nombre='eeuu-noche-scroll', t=15, k='Estados Unidos', titulo='La noche electoral de EE. UU., hora a hora desde España', tuit=''),
    dict(nombre='empates', t=8, k='Empates y unanimidades', titulo='1.243 a 1.243: los 94 pueblos donde empataron los dos primeros', tuit=''),
    dict(nombre='menos-electores', t=8, k='Historia electoral', titulo='4.157 municipios tienen menos electores que en 1977', tuit=''),
    dict(nombre='eeuu-camara', t=9.5, k='Estados Unidos', titulo='Los 435 distritos que deciden la Cámara de EE. UU.', tuit=''),
    dict(nombre='eeuu-mapas', t=9, k='Estados Unidos', titulo='Nueve estados redibujaron sus distritos: lo que gana cada partido', tuit=''),
    dict(nombre='precio-escano', t=8, k='Ley electoral', titulo='Un diputado cuesta 97.532 votos en Madrid y 25.304 en Teruel', tuit=''),
    dict(nombre='plasencia', t=8, k='Historia electoral', titulo='16 de 16: los 27 municipios que siempre votan al ganador', tuit='',
         fuera=True),   # Nacho, 26-11-2026 13:24: fuera de la portada hasta regenerarlo con 24 (la pieza se corrigió de 27 a 24)
    dict(nombre='ucd-cs', t=8, k='Historia electoral', titulo='De 5.990 municipios a 762: los hundimientos de UCD y Ciudadanos', tuit=''),
    dict(nombre='nunca-gano', t=8, k='Historia electoral', titulo='1.932 municipios donde el PSOE nunca ha ganado, y 864 sin la derecha', tuit=''),
    dict(nombre='dana', t=8, k='DANA', titulo='Los 74 pueblos de la DANA llegan al 29N partidos: 38 del PSOE, 35 del PP y un empate', tuit=''),
    dict(nombre='valladolid', t=8, k='Valladolid', titulo='El quinto escaño de Valladolid, a tres bandas: Redondo sale en el 54 %', tuit=''),
    dict(nombre='israel', t=9.5, k='Israel', titulo='Netanyahu solo llega a 61 con Ra\'am: quién ganó en cada localidad', tuit=''),
    dict(nombre='albiol', t=4, k='Badalona', titulo='Los 50.163 votos de Albiol en Badalona, y lo que valen el 29N', tuit=''),
    dict(nombre='listas-29n', t=8, k='Listas del 29N', titulo='4.031 candidatos al Congreso: 207 con el escaño en el aire', tuit=''),
    dict(nombre='inseguridad', t=8, k='Cataluña', titulo='La inseguridad ya preocupaba en Cataluña antes de los disturbios', tuit=''),
    dict(nombre='quien-vota', t=8, k='Participación', titulo='En los barrios ricos se vota 15 puntos más que en los pobres', tuit=''),
    dict(nombre='encuestas-hoy', t=8, k='Encuestas', titulo='El 5 de noviembre, el PP ganaba en las 15 encuestas del último mes', tuit=''),
    dict(nombre='pactos', t=4, k='Investidura', titulo='176 síes para gobernar a la primera', tuit=''),
    dict(nombre='atlas-cizur', t=8, k='Atlas de las anomalías', titulo='Cizur y Zizur Mayor: a 1,4 km y 31 puntos de distancia', tuit=''),
    dict(nombre='comunidades', t=8, k='Comunidades', titulo='Aragón ha votado lo mismo que España en las 16 generales', tuit=''),
    dict(nombre='filo', t=4, k='Escaños en el filo', titulo='32 escaños que se movían con menos de 5.000 votos', tuit=''),
    dict(nombre='corrupcion', t=8, k='Corrupción y voto', titulo='¿Castiga la corrupción en las urnas?', tuit=''),
    dict(nombre='bastiones', t=4, k='Bastiones y desiertos', titulo='Del 93 % al 0 %: dónde arrasa y dónde no existe cada partido', tuit=''),
    dict(nombre='barrios-mitad', t=8, k='Abstención', titulo='534 barrios donde no votó ni la mitad del censo', tuit=''),
    dict(nombre='vox', t=8, k='Vox', titulo='Dónde vota Vox, del 43,7 % de El Ejido a cero votos', tuit=''),
    dict(nombre='mujeres-jovenes', t=1.5, k='Jóvenes', titulo='Los chicos jóvenes votaron a Vox más del triple que las chicas', tuit=''),
    dict(nombre='republica-1933-1936', t=8, k='Segunda República', titulo='1933, 1936 y hoy: el mapa de España pueblo a pueblo', tuit=''),
    dict(nombre='espana-1977-2023', t=8, k='Historia electoral', titulo='Todas las generales, de 1977 a 2023, pueblo a pueblo', tuit=''),
    dict(nombre='dhondt-cantabria', t=4, k="Ley D'Hondt", titulo="Así se reparten los escaños: la ley D'Hondt paso a paso", tuit=''),
]


def fotograma(v):
    """img/videos/<nombre>.jpg desde el mp4, si falta."""
    dest = ROOT / 'img' / 'videos' / f'{v["nombre"]}.jpg'
    mp4 = VIDEOS_DIR / f'x-{v["nombre"]}.mp4'
    if not dest.exists() and mp4.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(v['t']), '-i', str(mp4), '-frames:v', '1',
                        '-vf', 'scale=360:-2,crop=360:480:0:0', '-q:v', '4', str(dest)], check=True)
    return dest.exists()


def franja(pre=''):
    tarjetas = ''.join(
        f'<li><a href="{html.escape(v["tuit"] or PERFIL + "/media")}" target="_blank" rel="noopener">'
        f'<span class="dv-img"><img src="{pre}img/videos/{v["nombre"]}.jpg" alt="Fotograma del vídeo «{html.escape(v["titulo"])}»" loading="lazy" width="360" height="480"><i aria-hidden="true"></i></span>'
        f'<span class="atlas-k">{html.escape(v["k"])}</span><b>{html.escape(v["titulo"])}</b></a></li>'
        for v in VIDEOS if not v.get('fuera') and fotograma(v) and not (en_veda() and v['k'] == 'Encuestas'))   # veda de encuestas (src/veda.py)
    return ('<section class="wide del-atlas del-videos" aria-labelledby="h-del-videos"><div class="da-cab"><h2 id="h-del-videos">'
            f'<a href="{PERFIL}" target="_blank" rel="noopener">Vídeos en X</a></h2>'
            '<span class="da-nav"><button type="button" class="da-prev" aria-label="Vídeos anteriores">←</button><button type="button" class="da-next" aria-label="Más vídeos">→</button></span></div>'
            f'<ul class="carrusel">{tarjetas}'
            f'<li class="todas"><a href="{PERFIL}" target="_blank" rel="noopener"><b>Todos los vídeos en X →</b><span>@_mapaelectoral</span></a></li></ul>'
            '<style>.del-videos .carrusel{grid-auto-columns:minmax(170px,calc((100% - 80px)/6.3))}'
            '.del-videos .dv-img{position:relative;display:block;margin-bottom:6px}'
            '.del-videos .carrusel img{aspect-ratio:3/4;height:auto;margin:0;background:#0d1220}'
            '.del-videos .dv-img i{position:absolute;right:8px;bottom:8px;width:34px;height:34px;border-radius:50%;background:rgba(0,0,0,.6)}'
            '.del-videos .dv-img i::after{content:"";position:absolute;left:13px;top:10px;border-style:solid;border-width:7px 0 7px 12px;border-color:transparent transparent transparent #fff}'
            '.del-videos a:hover .dv-img i{background:rgba(0,0,0,.8)}.del-videos .carrusel b{font-size:15px}'
            '@media (max-width:760px){.del-videos .carrusel{grid-auto-columns:46%}}</style>'
            '<script>(s=>{const u=s.querySelector(".carrusel"),m=d=>()=>u.scrollBy({left:d*u.querySelector("li").offsetWidth*1.05,behavior:"smooth"});'
            's.querySelector(".da-prev").onclick=m(-1);s.querySelector(".da-next").onclick=m(1)})(document.currentScript.parentNode)</script></section>')


def portada():
    f = ROOT / 'index.html'
    t = f.read_text(encoding='utf-8')
    # justo debajo del carrusel del Atlas (Nacho, 28-10-2026)
    t = re.sub(r'\n?<!--videos:portada-->.*?<!--/videos:portada-->', '', t, flags=re.S)
    t = t.replace('<!--/atlas:ultimas-->', '<!--/atlas:ultimas-->\n<!--videos:portada--><!--/videos:portada-->', 1)
    t = re.sub(r'<!--videos:portada-->.*?<!--/videos:portada-->',
               lambda m: '<!--videos:portada-->' + franja() + '<!--/videos:portada-->', t, flags=re.S)
    f.write_text(t, encoding='utf-8')


if __name__ == '__main__':
    portada()
