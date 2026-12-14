"""Pone la hora real de publicación (la del merge, hora de Madrid) en las piezas de Girona reescritas con el 29N.

Uso, justo antes de fusionar, desde la raíz del repo:
    python3 src/girona/hora_29n.py "2026-12-14 18:40"

Cambia el marcador '2026-12-14 12:00' de las nueve piezas de Actualidad, reconstruye Actualidad,
y en girona.html / girona-ca.html cambia la hora de «Actualizado» y dateModified (sin reconstruir,
para no tocar el bloque SEO). Nunca pongas una hora futura: usa la del merge.
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
when = sys.argv[1]
assert re.fullmatch(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}', when), 'formato: "AAAA-MM-DD HH:MM"'
d, t = when.split()
y, mo, da = d.split('-')
MES_ES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
MES_CA = ['de gener', 'de febrer', 'de març', "d'abril", 'de maig', 'de juny', 'de juliol', "d'agost", 'de setembre', "d'octubre", 'de novembre', 'de desembre']
hh = t.replace(':', '.')

# 1) Actualidad
c = ROOT / 'actualidad/src/construir.py'
s = c.read_text()
n = s.count("actualizado='2026-12-14 12:00'")
s = s.replace("actualizado='2026-12-14 12:00'", f"actualizado='{when}'")
c.write_text(s)
print('piezas Actualidad:', n)
subprocess.run([sys.executable, 'construir.py'], cwd=ROOT / 'actualidad/src', check=True, stdout=subprocess.DEVNULL)
subprocess.run([sys.executable, 'src/iconos.py'], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
subprocess.run(['git', 'checkout', '--', 'encuestas/', 'index.html', 'actualidad/sitemap-noticias.xml'], cwd=ROOT, check=True)

# 2) Girona: fuentes y páginas publicadas
iso = f'{d}T{t}:00+01:00'
iso_short = f'{d}T{t}+01:00'
es_txt = f'{int(da)} de {MES_ES[int(mo) - 1]} de {y}, a las {hh}'
ca_txt = f'{int(da)} {MES_CA[int(mo) - 1]} de {y}, a les {hh}'
for f in ['src/girona/construir.py', 'src/girona/es_body.html', 'src/girona/ca_body.html', 'girona.html', 'girona-ca.html']:
    p = ROOT / f
    s = p.read_text()
    s = re.sub(r"MODIFIED = '2026-10-13', '[^']+'", f"MODIFIED = '2026-10-13', '{iso}'", s)
    s = re.sub(r'"dateModified": "2026-12-14T10:28:00\+01:00"', f'"dateModified": "{iso}"', s)
    s = re.sub(r'Actualizado el <time datetime="[^"]+">[^<]+</time>', f'Actualizado el <time datetime="{iso_short}">{es_txt}</time>', s)
    s = re.sub(r'Actualitzat el <time datetime="[^"]+">[^<]+</time>', f'Actualitzat el <time datetime="{iso_short}">{ca_txt}</time>', s)
    p.write_text(s)
print('Girona:', es_txt, '/', ca_txt)
