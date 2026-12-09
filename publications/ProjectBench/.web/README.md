# Fuentes públicas para Victor.dev

Esta carpeta es optativa y se versiona con Git. No publica automáticamente.
Edita datos públicos en publication.json y textos en content/<idioma>/*.md.
La identidad procede de .project/projectbench.json cuando existe. Conserva el slug y su capitalización.
Las imágenes seleccionadas se copian expresamente a assets/; las capturas requieren texto alternativo.
La licencia null indica que no se ha definido. Una release null no habilita descargas.
El estado local, SQLite, .docs, logs y rutas privadas quedan fuera de la exportación.
El ZIP contiene únicamente el contrato y sus recursos declarados, listo para revisión e importación.
Victor.dev conserva sus plantillas, navegación y decisión editorial. Su importador debe registrar
repositorio y commit de origen, resolver enlaces Markdown, aplicar idioma de respaldo y generar
index.html, specs.html e info.html; download.html solo cuando haya una entrega real seleccionada.
Hasta disponer de ese importador se mantiene la publicación manual. No elimines HTML existente.

## ProjectBench

Slug público conservado: `ProjectBench`; ruta en Victor.dev: `https://cctrgy.github.io/ProjectBench/`.
Repositorio verificado: `https://github.com/CctrGy/ProjectBench`; incidencias públicas en `/issues`.
La licencia y la entrega seleccionada permanecen sin definir. El enlace a Releases no implica que exista una entrega publicada.
Textos redactados a partir de README.md, pyproject.toml y la implementación local; se mantienen como presentación breve, sin copiar documentación extensa.

## Identidad visual e idiomas

`assets/icon.svg` es el símbolo propio de banco de trabajo preparado para ProjectBench. Los contenidos públicos están disponibles en español, inglés, catalán y francés; español sigue siendo el idioma de respaldo. Estas traducciones corresponden a la presentación pública, no declaran los idiomas disponibles dentro de la aplicación.
