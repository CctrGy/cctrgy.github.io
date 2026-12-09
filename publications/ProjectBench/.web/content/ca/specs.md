# Especificacions

## Aplicació

- Backend Python amb FastAPI i emmagatzematge SQLite.
- Interfície web en HTML, CSS i JavaScript, adaptable a ordinador i mòbil.
- Projectes amb parts de programari, electrònica i PCB.
- Identitat portable a .project/projectbench.json.
- Versions de projectes i parts amb revisió i confirmació.
- Exploració de fitxers i activitat Git; mapa amb git-big-picture.
- Eines i receptes configurades per projecte.
- Inventari, necessitats, ubicacions, documents i moviments de materials.
- Còpies i restauració en un directori nou.
- Fonts públiques opcionals a .web/, validació i exportació per revisar-les.

## Entorn

Python 3.11 o posterior i SQLite 3.37 o posterior. Els scripts d'instal·lació i inici estan orientats a Windows. Les dades es guarden fora del codi, en un directori configurable. L'accés per xarxa local requereix configuració explícita.

## Límits actuals

Preparar .web/ no incorpora un projecte al catàleg de Victor.dev. La generació de pàgines i la incorporació al catàleg es revisen al repositori del lloc amb les seves plantilles compartides. La migració general dels altres projectes continua pendent. No es consulten automàticament les versions de GitHub.
