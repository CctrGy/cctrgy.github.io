# Piloto de publicación: ProjectBench

Las fuentes seleccionadas se conservan en ProjectBench/.web/. Proceden de https://github.com/CctrGy/ProjectBench y su identidad coincide con .project/projectbench.json. ProjectBench/source.json registra el commit importado y los hashes de los archivos seleccionados; catalog.json conserva repositorio, commit y estado git-verified. Se mantiene la ruta pública /ProjectBench/.

## Construcción revisable

Para actualizar la copia pública desde un checkout limpio del repositorio oficial, ejecutar python tools/import_projectbench.py --source C:/ruta/ProjectBench. El importador copia solo el manifiesto, README, contenidos y recursos declarados en .web/; verifica identidad y URLs y no publica. El generador rechaza modificaciones locales de la copia que no coincidan con los hashes registrados.

Python 3.11+: `python -m pip install -r tools/requirements-publications.txt` y `python tools/build_publications.py`. La salida predeterminada es build/preview, nunca el sitio publicado. Para regenerar los archivos versionados tras revisar las fuentes: `python tools/build_publications.py --output .`.

El generador es un piloto deliberadamente limitado a ProjectBench. Valida el contrato con JSON Schema, comprueba los recursos seleccionados y renderiza Markdown sin HTML activo. Genera tres páginas por idioma, el catálogo por identidad, el listado y el inventario de salida. No elimina archivos ni migra los otros proyectos. La plantilla del listado conserva las entradas manuales existentes. Para editar esas entradas durante la transición, editar tools/templates/projects.html y regenerar. Los cambios propios de ProjectBench se hacen en su repositorio de origen y se vuelven a importar como una instantánea revisada.

## Idiomas y navegación

Los textos generales siguen en languajes/. Los textos particulares están en .web/content/. theme/scripts.js excluye el contenido marcado data-project-content de las sustituciones del diccionario y conserva el título específico. Cada idioma declarado genera páginas propias; el idioma predeterminado conserva la ruta corta. ProjectBench ofrece ES, EN, CA y FR, con contenido completo y lang explícito. El selector mantiene la sección actual al cambiar de idioma. Los proyectos antiguos muestran un aviso cuando su diccionario solo traduce parte de la página. Los recursos y enlaces Markdown se transforman teniendo en cuenta base href. La pestaña actual usa aria-current.

La presentación usa tools/templates/projectbench.html y theme/projectbench.css. El icono procede de .web/assets/icon.svg del proyecto. Los textos de interfaz específicos se mantienen en tools/publication_ui.json.

## Entregas y catálogo

Sin licencia o release declaradas se muestra su ausencia y no se ofrecen descargas inventadas. Los datos de release, si se declaran, no se verifican automáticamente con GitHub. contact.html incluye los canales verificados de ProjectBench: repositorio e incidencias. No se inventan conversaciones. La plantilla tools/templates/contact.html conserva las tarjetas manuales de los otros proyectos. La portada y Feria mantienen su selección editorial. El catálogo inicial solo registra el piloto; los proyectos manuales aún no se han migrado. El importador general con revisión Git verificable y conciliación de identidades queda como siguiente fase.

No se publica automáticamente. Revisar esta rama y la vista previa antes de fusionar o desplegar. Los archivos HTML de ProjectBench, projects.html y contact.html son salidas generadas inventariadas; el resto del sitio se conserva.
