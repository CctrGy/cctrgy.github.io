# Migración de fuentes públicas a `.web/`

## Estado de esta propuesta

Piloto revisable de PortWaver, basado en las reglas aportadas el 9 de diciembre de 2026. La integración se prepara en ramas de revisión. No se modifica la publicación actual ni se añade un disparador automático de despliegue.

El proyecto guarda los datos y textos públicos. Victor.dev conserva el catálogo editorial, el esquema, el lector y el diseño compartido. ProjectBench no se modifica en este piloto.

## Contrato 1

El esquema está en `schemas/publication.schema.json` (JSON Schema 2020-12). Todos los campos del ejemplo son obligatorios; los opcionales dentro de ellos se expresan explícitamente con `null`. Los campos desconocidos se rechazan. `project_id` usa UUID; `slug` conserva las mayúsculas de las rutas existentes. Los nuevos proyectos deberían usar minúsculas y guiones.

`assets.icon` admite `null`. Cada captura contiene `path`, `alt` y opcionalmente `decorative`; una captura informativa necesita descripción. Los recursos y Markdown deben permanecer dentro de `.web/`, también al resolver enlaces simbólicos.

Una entrega seleccionada contiene `tag`, `url`, `prerelease`, `assets` y `hashes_url`. Cada archivo tiene `name`, `url`, `platform` y `architecture` (estos dos últimos pueden ser `null`). No se infieren nombres ni se consulta GitHub durante la construcción.

## Catálogo editorial

`catalog/projects.json` incorpora el piloto por ID e indica repositorio, revisión `source_ref`, slug, orden, destacado y Feria. Estos valores editoriales tienen precedencia sobre `placement` del proyecto. El lector comprueba que ID, repositorio y slug coincidan. La compilación normal requiere el commit fijado; el modo explícito de borrador permite previsualizar cambios sin publicar.

Fuentes del piloto preparadas para revisión: https://github.com/CctrGy/PortWaver/pull/1, commit `d3b99dba7a94968364960ab331ff0ccf70a21e1b`. El checkout local debe usar esa revisión para la compilación normal.

Los otros dos proyectos siguen siendo manuales durante esta fase. El catálogo no pretende que ya estén migrados. La portada y las escenas de Feria se conservan; su edición automática desde el catálogo es una fase posterior y no se activa con esta incorporación.

## Uso

Desde la raíz del repositorio de Victor.dev, con Python 3.11 o posterior:

```powershell
python -m pip install -r tools/requirements-publication.txt
python tools/import_publication.py --source C:/ruta/PortWaver --validate-only
python tools/import_publication.py --source C:/ruta/PortWaver --output build/revision-1
python -m http.server 8128 --directory build/revision-1
```

Revisar `http://localhost:8128/PortWaver/`, `specs.html`, `info.html`, `projects.html` y `contact.html`. Para previsualizar cambios de `.web/` todavía no confirmados en Git, añadir `--allow-working-tree`; el registro los marca explícitamente como borrador.

La salida debe ser nueva o estar vacía. El importador no borra ni limpia salidas anteriores. Usa una carpeta distinta en cada revisión. No usar la raíz de la web como salida.

## Resultados y trazabilidad

- Conserva las rutas `PortWaver/index.html`, `PortWaver/specs.html` y `PortWaver/info.html`.
- Copia únicamente los recursos declarados o enlazados desde Markdown dentro de `.web/assets/`.
- Genera el catálogo público del piloto en `catalog/projects.json` de la salida.
- Actualiza la entrada existente de PortWaver en proyectos y canales, solo en la copia de revisión.
- Registra repositorio, ID, commit de origen, estado del árbol de trabajo, hashes de las fuentes, ubicación editorial e inventario de salidas en `import-record.json`.
- Conserva sin modificación los archivos manuales de portada, Feria y otros proyectos.
- No genera descarga si `selected_release` es `null`.

La construcción no verifica enlaces remotos; el registro lo indica. Los datos de release se consideran declarados hasta contrastarlos. Una importación no confunde una petición fallida con ausencia de entregas.

## Idiomas durante la transición

Las páginas manuales mantienen `theme/scripts.js` y `languajes/`. Las páginas del piloto generan su contenido por idioma y usan `theme/publication.js` para menú y cambio de página. Se evita traducir contenido de proyecto mediante sustitución de nodos de texto.

Solo se declara español en PortWaver. El selector indica cuándo usa español como respaldo y no crea páginas de otros idiomas. Las etiquetas generales de las nuevas plantillas están en español en esta fase; su integración completa con el mecanismo compartido de traducción queda pendiente antes de incorporar traducciones reales. No se duplican claves del proyecto en `languajes/`.

Los enlaces de Markdown se transforman a sus rutas públicas considerando `<base>`. El contenido HTML crudo en Markdown se presenta escapado. Las plantillas son compartidas por el generador, no viven dentro de `.web/`.

## Revisión y publicación

1. Revisar la incorporación de `.web/` en PortWaver y conservar el ID asignado.
2. Seleccionar una revisión Git que ya contenga las fuentes públicas.
3. Construir en una salida nueva, revisar inventario, enlaces, apariencia y comparación con las páginas actuales.
4. Proponer un commit de publicación que copie solo los archivos revisados del inventario y los cambios de catálogo/canales aprobados.
5. Publicar mediante el proceso normal de GitHub Pages y comprobar las URLs.

Este piloto no realiza el paso 4 automáticamente ni elimina duplicados antiguos. Integrar ProjectBench, migrar el resto de proyectos, unificar las traducciones generales y generar las escenas de Feria son etapas siguientes.
