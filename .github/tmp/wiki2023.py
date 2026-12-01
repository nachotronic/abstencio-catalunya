import json, re, urllib.request, urllib.parse, time
P = ["Elecciones a la Asamblea Regional de Murcia de 2023", "Elecciones a la Asamblea de Ceuta de 2023", "Elecciones a la Asamblea de Melilla de 2023",
     "Elecciones a las Cortes de Castilla-La Mancha de 2023"]
for p in P:
    u = "https://es.wikipedia.org/w/api.php?" + urllib.parse.urlencode({"action": "parse", "page": p, "prop": "wikitext", "format": "json", "formatversion": 2, "redirects": 1})
    w = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "mapaelectoral.es verificacion (https://mapaelectoral.es)"}), timeout=60))["parse"]["wikitext"]
    print("###", p)
    for m in re.finditer(r"(partido|porcentaje|escaños|votos)(\d+)\s*=\s*([^|\n]{0,60})", w[:20000]):
        print("  ", m.group(1) + m.group(2), "=", m.group(3).strip())
    if "Castilla" in p:
        for m in re.finditer(r".{80}(33[.,]6\d|35[.,]6\d).{80}", w): print("  CTX", m.group(0).replace("\n", " "))
    time.sleep(2)
