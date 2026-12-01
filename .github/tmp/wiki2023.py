import json, re, urllib.request, urllib.parse, time
P = ["Elecciones a la Junta General del Principado de Asturias de 2023", "Elecciones al Parlamento de las Islas Baleares de 2023",
     "Elecciones al Parlamento de Canarias de 2023", "Elecciones al Parlamento de Cantabria de 2023", "Elecciones a las Cortes de Castilla-La Mancha de 2023",
     "Elecciones a las Cortes Valencianas de 2023", "Elecciones a la Asamblea de Madrid de 2023", "Elecciones a la Asamblea Regional de Murcia de 2023",
     "Elecciones al Parlamento de Navarra de 2023", "Elecciones al Parlamento de La Rioja de 2023", "Elecciones a la Asamblea de Ceuta de 2023",
     "Elecciones a la Asamblea de Melilla de 2023"]
for p in P:
    u = "https://es.wikipedia.org/w/api.php?" + urllib.parse.urlencode({"action": "parse", "page": p, "prop": "wikitext", "format": "json", "formatversion": 2, "redirects": 1})
    t = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "mapaelectoral.es verificacion (https://mapaelectoral.es)"}), timeout=60))
    if "parse" not in t: print("###", p, "ERROR", t); continue
    w = t["parse"]["wikitext"]
    print("###", p, len(w))
    for l in w.split("\n")[:400]:
        if re.match(r"\s*\|\s*(partido|porcentaje|escaños|votos|siglas|participación|electores)\d*\s*=", l): print("  ", l.strip()[:120])
    time.sleep(2)
