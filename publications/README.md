# Piloto de publicación: ProjectBench

Las fuentes seleccionadas se conservan en ProjectBench/.web/. La identidad coincide con el manifiesto local del proyecto. No se ha encontrado un repositorio remoto ProjectBench accesible ni un commit de origen: catalog.json registra ambos como null y el estado local-unversioned-draft. Completar esa trazabilidad antes de publicar; no se inventa una revisión Git. El slug nuevo propuesto es ProjectBench, sin cambiar rutas existentes.

## Construcción revisable

Python 3.11+: `python -m pip install -r tools/requirements-publications.txt` y `python tools/build_publications.py`. La salida predeterminada es build/preview, nunca el sitio publicado. Para regenerar los archivos versionados tras revisar las fuentes: `python tools/build_publications.py --output .`.

El generador es un piloto deliberadamente limitado a ProjectBench. Valida el contrato con JSON Schema, comprueba los recursos seleccionados y renderiza Markdown sin HTML activo. Genera tres páginas, el catálogo por identidad, el listado y el inventario de salida. No elimina archivos ni migra los otros proyectos. La plantilla del listado conserva las entradas manuales existentes. Para editar esas entradas durante la transición, editar tools/templates/projects.html y regenerar. Los cambios propios de ProjectBench se hacen en su repositorio de origen y se vuelven a importar como una instantánea revisada.

## Idiomas y navegación

Los textos generales siguen en languajes/. Los textos particulares están en .web/content/. theme/scripts.js excluye el contenido marcado data-project-content de las sustituciones del diccionario y conserva el título específico. Cada idioma declarado genera páginas propias; el idioma predeterminado conserva la ruta corta. Solo se ofrece ES para este piloto. El contenido tiene lang explícito y un aviso de respaldo, aunque se traduzca la navegación general. Los recursos y enlaces Markdown se transforman teniendo en cuenta base href. La pestaña actual usa aria-current.

## Entregas y catálogo

Sin licencia o release declaradas se muestra su ausencia y no se ofrecen descargas inventadas. Los datos de release, si se declaran, no se verifican automáticamente con GitHub. No hay canales particulares configurados, por lo que contact.html permanece sin enlaces ficticios. La portada y Feria mantienen su selección editorial. El catálogo inicial solo registra el piloto; los proyectos manuales aún no se han migrado. El importador general con revisión Git verificable y conciliación de identidades queda como siguiente fase.

No se publica automáticamente. Revisar esta rama y la vista previa antes de fusionar o desplegar. Los archivos HTML de ProjectBench y projects.html son salidas generadas inventariadas; el resto del sitio se conserva.
