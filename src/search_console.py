"""Informe de Google Search Console para mapaelectoral.es.

Lee la clave de la cuenta de servicio del entorno (GSC_CREDENTIALS, JSON) y
escribe un informe en Markdown por la salida estándar: propiedades accesibles,
totales, días, páginas y búsquedas principales del periodo.
Nunca imprime la clave.
"""
import json
import os
import sys
from datetime import date, timedelta

from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession

SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly"]
API = "https://searchconsole.googleapis.com/webmasters/v3"
DIAS = int(os.environ.get("GSC_DIAS", "28"))
FILAS = int(os.environ.get("GSC_FILAS", "25"))


def sesion():
    cred = service_account.Credentials.from_service_account_info(
        json.loads(os.environ["GSC_CREDENTIALS"]), scopes=SCOPES)
    return AuthorizedSession(cred)


def consulta(s, sitio, inicio, fin, dims, filas):
    url = f"{API}/sites/{requests_quote(sitio)}/searchAnalytics/query"
    r = s.post(url, json={"startDate": inicio, "endDate": fin,
                          "dimensions": dims, "rowLimit": filas,
                          "dataState": "all"})
    r.raise_for_status()
    return r.json().get("rows", [])


def requests_quote(x):
    from urllib.parse import quote
    return quote(x, safe="")


def pct(x):
    return f"{x * 100:.1f} %".replace(".", ",")


def num(x):
    return f"{x:,.0f}".replace(",", ".")


def pos(x):
    return f"{x:.1f}".replace(".", ",")


def tabla(filas, cabecera, corta=lambda k: k):
    print(f"| {cabecera} | Clics | Impr. | CTR | Pos. |")
    print("|---|---:|---:|---:|---:|")
    for f in filas:
        k = corta(f["keys"][0])
        print(f"| {k} | {num(f['clicks'])} | {num(f['impressions'])} | "
              f"{pct(f['ctr'])} | {pos(f['position'])} |")
    print()


def main():
    s = sesion()
    r = s.get(f"{API}/sites")
    r.raise_for_status()
    sitios = r.json().get("siteEntry", [])
    print("## Propiedades accesibles\n")
    for e in sitios:
        print(f"- {e['siteUrl']} ({e['permissionLevel']})")
    if not sitios:
        print("Ninguna: la cuenta de servicio no tiene acceso a ninguna propiedad.")
        sys.exit(1)
    print()
    pref = [e["siteUrl"] for e in sitios if "mapaelectoral" in e["siteUrl"]]
    sitio = next((u for u in pref if u.startswith("sc-domain:")), pref[0] if pref else sitios[0]["siteUrl"])
    fin = date.today()
    inicio = fin - timedelta(days=DIAS)
    ini, fn = inicio.isoformat(), fin.isoformat()
    print(f"## {sitio}, del {ini} al {fn}\n")

    tot = consulta(s, sitio, ini, fn, [], 1)
    if tot:
        t = tot[0]
        print(f"Total: {num(t['clicks'])} clics, {num(t['impressions'])} impresiones, "
              f"CTR {pct(t['ctr'])}, posición media {pos(t['position'])}\n")

    print("### Por día\n")
    dias = consulta(s, sitio, ini, fn, ["date"], 100)
    tabla(sorted(dias, key=lambda f: f["keys"][0]), "Día")

    host = "https://mapaelectoral.es"
    print("### Páginas principales (por clics)\n")
    tabla(consulta(s, sitio, ini, fn, ["page"], FILAS), "Página",
          lambda u: u.replace(host, "") or "/")

    print("### Búsquedas principales (por clics)\n")
    tabla(consulta(s, sitio, ini, fn, ["query"], FILAS), "Búsqueda")

    print("### Dispositivo\n")
    tabla(consulta(s, sitio, ini, fn, ["device"], 5), "Dispositivo")

    corte = os.environ.get("GSC_CORTE")
    if corte == "municipales":
        municipales(s, sitio, host)
    elif corte:
        comparar(s, sitio, date.fromisoformat(corte), fin, host)


def filtro(s, sitio, ini, fn, dims, regex, filas=1000, pagina=None):
    f = [{"dimension": "query", "operator": "includingRegex", "expression": regex}]
    if pagina:
        f.append({"dimension": "page", "operator": "includingRegex", "expression": pagina})
    url = f"{API}/sites/{requests_quote(sitio)}/searchAnalytics/query"
    r = s.post(url, json={"startDate": ini, "endDate": fn, "dimensions": dims,
                          "rowLimit": filas, "dataState": "all",
                          "dimensionFilterGroups": [{"filters": f}]})
    r.raise_for_status()
    return r.json().get("rows", [])


def tipo(u):
    u = u.replace("https://mapaelectoral.es", "")
    for pre, t in (("/municipio/", "ficha municipio"), ("/actualidad/", "actualidad"),
                   ("/encuestas/", "encuestas"), ("/elecciones/resultados-elecciones-generales-2026", "resultados generales"),
                   ("/elecciones/", "elecciones/"), ("/listas-electorales", "listas")):
        if u.startswith(pre):
            return t
    return "portada" if u in ("", "/") else "otras"


def municipales(s, sitio, host):
    """Demanda de búsquedas de resultados y de municipales/autonómicas."""
    fn = date.today().isoformat()
    ini = (date.today() - timedelta(days=480)).isoformat()
    grupos = {
        "municipales/alcalde/concejales": r"municipal|alcald|concejal|ayuntamiento|23m|23-m|23 de mayo",
        "autonomicas/2027": r"auton[oó]mic|2027|asamblea|parlamento|cortes|les corts",
        "resultados (todas)": r"resultado",
        "resultados + elecciones generales": r"resultado.*(generales|29n|2026)|(generales|2026).*resultado",
        "quien gano / quien ha ganado": r"qui[eé]n (gan|ha gan)",
        "escrutinio": r"escrutinio",
    }
    for nombre, rx in grupos.items():
        print(f"## Grupo «{nombre}» ({ini} a {fn})\n")
        tot = filtro(s, sitio, ini, fn, [], rx, 1)
        if tot:
            t = tot[0]
            print(f"Total: {num(t['clicks'])} clics, {num(t['impressions'])} impr., CTR {pct(t['ctr'])}, pos {pos(t['position'])}\n")
        filas = filtro(s, sitio, ini, fn, ["query", "page"], rx, 5000)
        agg = {}
        for f in filas:
            k = tipo(f["keys"][1])
            a = agg.setdefault(k, [0, 0, 0.0])
            a[0] += f["clicks"]; a[1] += f["impressions"]; a[2] += f["position"] * f["impressions"]
        print("| Tipo de página | Clics | Impr. | Pos. media |")
        print("|---|---:|---:|---:|")
        for k, a in sorted(agg.items(), key=lambda x: -x[1][1]):
            print(f"| {k} | {num(a[0])} | {num(a[1])} | {pos(a[2] / max(a[1], 1))} |")
        print()
        q = filtro(s, sitio, ini, fn, ["query"], rx, 60)
        q.sort(key=lambda f: -f["impressions"])
        tabla(q[:60], "Búsqueda")
        p = filtro(s, sitio, ini, fn, ["page"], rx, 25)
        p.sort(key=lambda f: -f["impressions"])
        tabla(p[:25], "Página", lambda u: u.replace(host, "") or "/")
    print("## Búsquedas que llevaron a fichas de municipio, 28-11 a 2-12\n")
    q = filtro(s, sitio, "2026-11-28", "2026-12-02", ["query"], r".", 25000, pagina="/municipio/")
    tot = [0, 0]
    pat = {"mesa": r"mesa", "resultado": r"resultado", "elecciones/votos + lugar": r"elecci|vot",
           "quien gano/gana": r"qui[eé]n", "participacion": r"participaci", "censo/colegio/donde votar": r"censo|colegio|d[oó]nde vot"}
    import re
    agg = {k: [0, 0] for k in pat}
    for f in q:
        tot[0] += f["clicks"]; tot[1] += f["impressions"]
        for k, rx in pat.items():
            if re.search(rx, f["keys"][0]):
                agg[k][0] += f["clicks"]; agg[k][1] += f["impressions"]
                break
    print(f"Con búsqueda visible: {num(tot[0])} clics, {num(tot[1])} impr. ({len(q)} búsquedas)\n")
    print("| Patrón (primero que casa) | Clics | Impr. |")
    print("|---|---:|---:|")
    for k, a in agg.items():
        print(f"| {k} | {num(a[0])} | {num(a[1])} |")
    print()
    q.sort(key=lambda f: -f["clicks"])
    tabla(q[:80], "Búsqueda")
    t = filtro(s, sitio, "2026-11-28", "2026-12-02", [], r".*", 1, pagina="/municipio/")
    if t:
        print(f"Total fichas (con y sin búsqueda visible) en esos días: {num(t[0]['clicks'])} clics\n")
    print("## «resultados ... <lugar>» por semana (fichas)\n")
    d = filtro(s, sitio, ini, fn, ["date"], r"resultado", 500, pagina="/municipio/")
    sem = {}
    for f in d:
        k = date.fromisoformat(f["keys"][0])
        k = (k - timedelta(days=k.weekday())).isoformat()
        a = sem.setdefault(k, [0, 0])
        a[0] += f["clicks"]; a[1] += f["impressions"]
    print("| Semana (lunes) | Clics | Impr. |")
    print("|---|---:|---:|")
    for k in sorted(sem):
        print(f"| {k} | {num(sem[k][0])} | {num(sem[k][1])} |")
    print()


def comparar(s, sitio, corte, fin, host):
    """Mismo número de días antes y después de un cambio (p. ej. títulos nuevos)."""
    n = max((fin - corte).days, 1)
    a0, a1 = (corte - timedelta(days=n)).isoformat(), (corte - timedelta(days=1)).isoformat()
    d0, d1 = corte.isoformat(), (corte + timedelta(days=n - 1)).isoformat()
    print(f"## Antes ({a0} a {a1}) y después ({d0} a {d1}) del cambio\n")
    for dim, nombre in (("page", "Página"), ("query", "Búsqueda")):
        antes = {f["keys"][0]: f for f in consulta(s, sitio, a0, a1, [dim], 1000)}
        despues = consulta(s, sitio, d0, d1, [dim], 1000)
        despues.sort(key=lambda f: -f["impressions"])
        print(f"| {nombre} | Impr. antes | Impr. después | CTR antes | CTR después | Pos. antes | Pos. después |")
        print("|---|---:|---:|---:|---:|---:|---:|")
        for f in despues[:FILAS]:
            k = f["keys"][0]
            b = antes.get(k)
            print(f"| {k.replace(host, '') or '/'} | {num(b['impressions']) if b else '–'} | "
                  f"{num(f['impressions'])} | {pct(b['ctr']) if b else '–'} | {pct(f['ctr'])} | "
                  f"{pos(b['position']) if b else '–'} | {pos(f['position'])} |")
        print()


if __name__ == "__main__":
    main()
