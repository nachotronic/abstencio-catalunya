// Mapa insertado en catalán (?lang=ca; Nacho, 1-12: el de la provincia de Girona). Traduce solo los textos de la interfaz
// (controles, leyenda, ficha y firma) a medida que app.js los escribe; los nombres de partidos y de lugares no cambian.
(function () {
  const ES_CA = {
    'Ver por:': 'Veure per:', 'Ver por': 'Veure per', 'Municipios y secciones': 'Municipis i seccions', 'Municipios': 'Municipis', 'Provincias': 'Províncies',
    'Comunidades': 'Comunitats', 'Qué ver': 'Què veure', 'Partido más votado': 'Partit més votat', 'Voto a un partido': 'Vot a un partit',
    'Voto a ': 'Vot a ', 'Participación': 'Participació', 'Partido': 'Partit', 'Elección': 'Elecció', 'Municipales': 'Municipals',
    'Europeas': 'Europees', 'Buscar municipio o calle': 'Cerca un municipi o un carrer', 'Municipio, o calle y número': 'Municipi, o carrer i número',
    'Ver toda la provincia': 'Veure tota la província', 'Ver toda la comunidad': 'Veure tota la comunitat', 'Ver toda la ciudad': 'Veure tota la ciutat',
    'Ver todo el municipio': 'Veure tot el municipi', 'Ver toda España': 'Veure tot Espanya', 'Quitar calles': 'Treure carrers', 'Ver calles': 'Veure carrers',
    'Direcciones:': 'Adreces:', 'Empate a votos': 'Empat a vots', 'Aún sin escrutar': 'Encara sense escrutar',
    'Más intenso cuanto mayor es su porcentaje de voto': 'Més intens com més alt és el seu percentatge de vot',
    'No se ha podido cargar el mapa. Las cifras y tablas de esta página recogen los mismos datos.': "No s'ha pogut carregar el mapa.",
    'Datos: Ministerio del Interior e INE': "Dades: Ministeri de l'Interior i INE",
    'Mapa por municipios y secciones censales con el resultado de las elecciones generales': 'Mapa per municipis i seccions censals amb el resultat de les eleccions generals',
    'Muestra las calles y los nombres de los barrios al acercarte': "Mostra els carrers i els noms dels barris quan t'hi apropes",
    'Distrito ': 'Districte ', 'sección ': 'secció ', 'Escrutado': 'Escrutat', 'En directo': 'En directe', 'actualizado a las': 'actualitzat a les',
    'Votos': 'Vots', '% voto': '% vot', 'Resto de listas': 'Resta de llistes', 'Otros': 'Altres',
    'cambio frente al 23J': 'canvi respecte al 23J', ', en puntos y en votos': ', en punts i en vots', 'no se presentó igual en 2023': 'no es va presentar igual el 2023', 'frente a Sumar en 2023, que entonces incluía a Podemos': 'respecte a Sumar el 2023, que llavors incloïa Podem',
    'Diferencia con el 23J, en puntos porcentuales': 'Diferència amb el 23J, en punts percentuals',
    'Renta por u. de consumo': 'Renda per u. de consum', 'En riesgo de pobreza': 'En risc de pobresa', 'Edad media': 'Edat mitjana', ' años': ' anys',
    'Población extranjera': 'Població estrangera', 'Habitantes': 'Habitants', 'Cerrar': 'Tanca', 'o menos': 'o menys', 'o más': 'o més', 'sin dato': 'sense dada',
    'Empate: los dos primeros tuvieron los mismos votos.': 'Empat: els dos primers van tenir els mateixos vots.',
    'Sin resultados para esta elección con estos límites': 'Sense resultats per a aquesta elecció amb aquests límits', ' de sección': ' de secció',
    'Sección sin datos del 23J con estos límites': 'Secció sense dades del 23J amb aquests límits',
    'El censo de esta sección cambió más de un 15 % desde el 23J': "El cens d'aquesta secció ha canviat més d'un 15 % des del 23J",
    'no se compara con 2023': 'no es compara amb el 2023',
    'Sin resultado de esta elección en el municipio.': "Sense resultat d'aquesta elecció al municipi.", 'Ver el barrio: ': 'Veure el barri: ',
    'Resultado de todo su distrito censal: la sección de entonces no se corresponde con la de ahora.': "Resultat de tot el seu districte censal: la secció d'aleshores no es correspon amb la d'ara.",
    'Resultado de todo el municipio: no se puede saber con seguridad qué sección o distrito de entonces corresponde a la sección de ahora.': "Resultat de tot el municipi: no es pot saber amb seguretat quina secció o districte d'aleshores correspon a la secció d'ara.",
    'En esta elección el espacio de Sumar / Podemos / IU fue en dos listas: van por separado, y el más votado se calcula lista a lista.': "En aquesta elecció l'espai de Sumar / Podemos / IU va anar en dues llistes: van per separat, i el més votat es calcula llista a llista.",
    'Listas abiertas: peso de cada bloque en los votos a candidatos.': 'Llistes obertes: pes de cada bloc en els vots a candidats.',
    '(solo por municipio)': '(només per municipi)', 'Mapa electoral': 'Mapa electoral',
  };
  const re = new RegExp(Object.keys(ES_CA).sort((a, b) => b.length - a.length).map(k => k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|'), 'g');
  const tr = s => s ? s.replace(re, m => ES_CA[m]) : s;
  const ATR = ['placeholder', 'title', 'aria-label'];
  function nodo(n) {
    if (n.nodeType === 3) { if (!n.parentElement || !n.parentElement.closest('script,style')) { const t = tr(n.nodeValue); if (t !== n.nodeValue) n.nodeValue = t; } return; }
    if (n.nodeType !== 1) return;
    ATR.forEach(a => { const v = n.getAttribute(a); if (v) { const t = tr(v); if (t !== v) n.setAttribute(a, t); } });
    for (const c of n.childNodes) nodo(c);
  }
  document.documentElement.lang = 'ca';
  document.title = "Mapa electoral d'Espanya per municipi i secció censal";
  new MutationObserver(ms => ms.forEach(m => {
    if (m.type === 'characterData') nodo(m.target);
    else if (m.type === 'attributes') nodo(m.target);
    else m.addedNodes.forEach(nodo);
  })).observe(document.documentElement, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATR });
  document.addEventListener('DOMContentLoaded', () => nodo(document.body));
})();
