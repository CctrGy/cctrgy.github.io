# Reglas de diseño para reestructurar los proyectos publicados en Victor.dev

## 1. Objetivo y estado

Definir una estructura común para los proyectos vinculados desde Victor.dev, utilizando una carpeta `.web/` en el repositorio de cada proyecto para conservar sus datos y contenidos públicos.

Estas reglas son una propuesta de diseño basada en las guías aportadas de ProjectBench y Victor.dev. No describen una integración ya implementada ni una revisión del código actual. La migración debe comprobar las particularidades de cada repositorio antes de modificarlo.

Fecha: 9 de diciembre de 2026.

## 2. Responsabilidades de cada repositorio

| Ubicación | Responsabilidad |
| --- | --- |
| Repositorio del proyecto | Código, documentación técnica, identidad portable y fuentes del contenido público en `.web/`. |
| Repositorio `CctrGy/cctrgy.github.io` | Diseño compartido, navegación, catálogo de proyectos, construcción y publicación de Victor.dev. |
| ProjectBench | Gestión local y preparación revisable de la información pública, cuando se implemente esta función. |
| GitHub Releases del proyecto | Entregas publicadas y archivos descargables. |

Mantener los repositorios separados. Incorporar un proyecto a ProjectBench o modificar `.web/` no debe publicar automáticamente cambios en Victor.dev.

## 3. Estructura común de cada proyecto

```text
MiProyecto/
├── README.md
├── LICENSE
├── CHANGELOG.md
├── .project/
│   └── projectbench.json
├── .web/
│   ├── README.md
│   ├── publication.json
│   ├── content/
│   │   ├── es/
│   │   │   ├── overview.md
│   │   │   ├── specs.md
│   │   │   └── installation.md
│   │   └── en/                 # Solo cuando exista traducción
│   └── assets/
│       ├── icon.png
│       └── screenshots/
├── docs/
├── .docs/                      # Solo si ProjectBench administra copias
├── programa/                   # Adaptar a cada proyecto
└── build/
    └── web/                    # Salida regenerable, si se utiliza
```

La estructura del código, firmware o PCB no debe cambiarse para satisfacer esta convención. `.project/` es opcional para proyectos todavía no incorporados a ProjectBench. Una migración web no obliga a convertirlos previamente en proyectos administrados por el programa.

## 4. Función y límites de `.web/`

Guardar en `.web/`:

- Datos públicos estructurados y referencias externas.
- Textos específicos para presentar el proyecto.
- Traducciones de esos textos.
- Iconos y capturas seleccionados para publicación.
- Instrucciones sobre el origen y mantenimiento del contenido.

Conservar las plantillas comunes, los estilos y la navegación en el repositorio de Victor.dev. Los instaladores y paquetes permanecerán en las publicaciones del proyecto.

La carpeta `.web/` debe versionarse con Git. El punto inicial es una convención de nombre; no constituye una medida de privacidad ni impide su publicación en un repositorio público.

## 5. Identidad y rutas públicas

Cada proyecto tendrá un identificador portable estable, independiente del nombre, de su carpeta local y de sus URLs.

Cuando exista `.project/projectbench.json`, su campo `id` será la referencia de identidad. `.web/publication.json` lo repetirá como `project_id` para vincular ambos contratos; no generará una identidad diferente. La validación deberá detectar discrepancias y detener la importación hasta resolverlas.

Para un proyecto sin manifiesto de ProjectBench se asignará una identidad una sola vez. Si se incorpora posteriormente a ProjectBench, deberá conservarse mediante el proceso de revisión correspondiente.

El campo `slug` identificará la carpeta pública. En proyectos existentes, conservar exactamente su ruta actual, incluidas las mayúsculas y minúsculas. No normalizar rutas como `PortWaver` durante esta migración sin planificar sus enlaces y redirecciones.

Los nuevos slugs deberán ser breves y estables; se recomienda minúsculas, números y guiones. Cambiar el nombre visible no debe cambiar automáticamente el slug.

## 6. Contrato propuesto de `publication.json`

Este archivo será un contrato nuevo. ProjectBench y Victor.dev necesitarán desarrollar su lectura, validación e integración. Añadirlo por sí solo no genera páginas.

Ejemplo propuesto, con datos ficticios:

```json
{
  "format": "victordev.publication",
  "schema": 1,
  "project_id": "b4508dc9-8acf-4b54-a520-560b896d39f0",
  "name": "Mi Proyecto",
  "slug": "mi-proyecto",
  "repository_url": "https://github.com/CctrGy/MiProyecto",
  "website_url": "https://cctrgy.github.io/mi-proyecto/",
  "maturity": "development",
  "license": "MIT",
  "technologies": ["Python"],
  "platforms": ["Windows"],
  "default_locale": "es",
  "locales": {
    "es": {
      "summary": "Descripción pública breve.",
      "overview": "content/es/overview.md",
      "specs": "content/es/specs.md",
      "installation": "content/es/installation.md"
    }
  },
  "assets": {
    "icon": "assets/icon.png",
    "screenshots": []
  },
  "channels": {
    "issues": "https://github.com/CctrGy/MiProyecto/issues",
    "discussions": null
  },
  "distribution": {
    "releases_url": "https://github.com/CctrGy/MiProyecto/releases",
    "selected_release": null
  },
  "placement": {
    "featured": false,
    "fair": false
  }
}
```

Reglas del contrato:

- `format` y `schema` identifican el formato y su versión, independientes de la versión del programa.
- Las rutas de contenido y recursos se resuelven desde `.web/` y deben permanecer dentro de ella, también tras resolver enlaces simbólicos.
- `maturity` admitirá `unspecified`, `development`, `beta` o `stable`. No sustituye al estado de trabajo local.
- La licencia debe corresponder al proyecto real. Si no está definida, utilizar `null` y mostrarlo claramente, sin asumir una licencia.
- Los idiomas declarados deben disponer de sus archivos. No crear traducciones vacías para aparentar cobertura.
- Los canales opcionales se representarán mediante `null` o ausencia según defina el esquema definitivo; nunca mediante enlaces inventados.
- `placement` expresa una solicitud del proyecto. La configuración editorial de Victor.dev decide su ubicación final.
- Las versiones de esquema desconocidas deben producir un diagnóstico explícito y no una importación parcial silenciosa.

Antes de implementar el lector deberá añadirse un esquema de validación que concrete campos obligatorios, longitudes, tipos, valores permitidos y política de campos desconocidos.

## 7. Fuentes de contenido y prevención de duplicados

Asignar una fuente de edición a cada dato:

| Información | Fuente de edición |
| --- | --- |
| Identidad portable | Manifiesto de ProjectBench, cuando exista; identidad ya asignada durante la incorporación. |
| Descripción pública, madurez y enlaces | `.web/publication.json`. |
| Presentación y especificaciones públicas | `.web/content/`. |
| Documentación técnica ampliada | `docs/`. |
| Diseño y textos generales del sitio | Repositorio de Victor.dev. |
| Archivos de una entrega | GitHub Releases del proyecto. |

Un resumen público puede enlazar documentación técnica ampliada. Evitar copiar manualmente documentos extensos entre `docs/` y `.web/`; si se decide generar un extracto, documentar su origen y hacerlo regenerable.

Una vez generadas las páginas, los cambios editoriales deben hacerse en sus fuentes y regenerarse. No mantener dos versiones editables del mismo contenido sin una regla explícita de precedencia.

## 8. Correspondencia con las páginas existentes

| Fuente del proyecto | Destino de Victor.dev |
| --- | --- |
| Resumen y `overview.md` | `<slug>/index.html`. |
| `specs.md` | `<slug>/specs.html`. |
| Datos de ficha e instalación | `<slug>/info.html`. |
| Entrega seleccionada e instalación | `<slug>/download.html`, cuando proceda. |
| Nombre, resumen, icono y tecnologías | Entrada en `projects.html`. |
| Canales públicos | Entrada en `contact.html`. |
| Selección editorial | Portada y Feria, cuando se apruebe su inclusión. |

Conservar inicialmente los nombres de páginas actuales. La migración de las fuentes no debe romper enlaces públicos.

La generación deberá respetar las convenciones actuales de rutas. Si se mantiene `<base href="../">`, los enlaces generados deben tener en cuenta esa base. Los enlaces Markdown a otros contenidos deberán transformarse a sus destinos públicos y los recursos de `.web/assets/` deberán copiarse y referenciarse en su destino web.

## 9. Diseño visual y navegación

Reutilizar el sistema visual compartido de Victor.dev: cabecera, pie, menú móvil, botones, tarjetas y navegación de proyecto. Añadir estilos particulares solo cuando el contenido lo requiera y limitar su alcance al proyecto correspondiente.

Mantener una jerarquía clara de títulos, texto legible en móvil, navegación por teclado y etiquetas comprensibles. Las capturas informativas deberán tener texto alternativo; las decorativas se identificarán como tales.

Mostrar la sección actual en la navegación del proyecto. Ofrecer «Descargar» únicamente cuando exista su destino y haya entregas disponibles. Si solo existe código fuente, presentar el acceso al repositorio y las instrucciones reales.

No incluir HTML completo por proyecto en `.web/` como opción predeterminada. Una web independiente con diseño propio requerirá una excepción documentada, con sus fuentes, proceso de construcción y límites de integración.

## 10. Idiomas

Conservar los textos generales del sitio en el mecanismo compartido de traducción. Mantener los contenidos particulares del proyecto en `.web/content/<idioma>/` y sus resúmenes en el manifiesto.

Definir un idioma de respaldo por proyecto mediante `default_locale`. Si falta una traducción solicitada, mostrar el contenido de respaldo e identificar el idioma efectivo. Los controles de idioma no deben llevar a páginas vacías o inexistentes.

La migración debe adaptar el mecanismo actual de `languajes/` y la resolución de títulos de `theme/scripts.js`. Durante la transición debe quedar documentado qué textos siguen allí y cuáles se generan desde `.web/`, evitando claves duplicadas con distintos valores.

## 11. Versiones, estados y descargas

Mostrar por separado la madurez pública y la entrega seleccionada. El estado local activo, pausado o inactivo no se publicará automáticamente.

Una versión de trabajo puede ser posterior a la última entrega. La web debe conservar la etiqueta original de cada publicación, incluidos prefijos y sufijos como `v0.4.0-beta.2`.

Cuando se configure `selected_release`, el contrato definitivo deberá incluir como mínimo:

- Etiqueta original y URL de la release.
- Indicación de versión preliminar.
- Lista de archivos elegidos con nombre, URL, plataforma y arquitectura cuando corresponda.
- Referencia a hashes si realmente están publicados.

No construir enlaces de descarga suponiendo nombres de archivos ni reutilizar sin adaptación el selector específico de LANCTL. La ausencia de una entrega se expresará con `null`; no se crearán botones ficticios.

Una consulta fallida a GitHub no demuestra que no existan entregas. Si se implementa actualización automática de datos, registrar la fecha y conservar una distinción entre datos verificados, declarados y no disponibles.

## 12. Importación y construcción de Victor.dev

Se propone un importador en el repositorio web que:

1. Lea una copia o revisión seleccionada de `.web/` de cada proyecto.
2. Valide identidad, esquema, rutas, contenidos y enlaces configurados.
3. Genere páginas y entradas del catálogo utilizando plantillas compartidas.
4. Presente los cambios para revisión antes de publicar.

Cada importación debe registrar repositorio de origen, commit utilizado e identidad del proyecto. Ese registro pertenece al proceso de importación de la web; no debe exigir que un commit escriba dentro de sí mismo su propio hash.

Mantener un catálogo central por ID para evitar repetir manualmente datos entre portada, proyectos y contacto. Las opciones editoriales del sitio, como orden, destacados y escenas de Feria, tendrán precedencia sobre las solicitudes de `placement`.

El importador debe producir resultados reproducibles con las mismas fuentes y configuración. Los archivos generados deberán tener un inventario claro para que su actualización no elimine archivos mantenidos manualmente.

## 13. Migración de proyectos existentes

Migrar un proyecto cada vez, comenzando por uno representativo.

1. Inventariar sus URLs actuales, páginas, traducciones, imágenes, canales y descargas.
2. Conservar una revisión Git identificable antes de modificar su estructura.
3. Asignar o recuperar su identidad portable y conservar su slug actual.
4. Crear `.web/` y trasladar allí las fuentes de contenido público que correspondan.
5. Completar `publication.json` con información contrastada del proyecto.
6. Documentar la relación entre contenido nuevo y páginas existentes.
7. Implementar o adaptar la importación y generar una previsualización.
8. Revisar rutas, traducciones, apariencia, descargas y catálogo.
9. Publicar los cambios revisados y comprobar los destinos públicos.
10. Retirar duplicados solo cuando sus referencias se hayan actualizado y exista una vía de recuperación.

Hasta que el importador funcione, mantener la publicación manual actual y describir `.web/` como fuente preparatoria. No eliminar las páginas HTML existentes por haber creado el manifiesto.

Si una URL debe cambiar, definir una redirección compatible con el alojamiento y probarla. Una página de error no sustituye una migración de enlaces.

## 14. Separación de datos internos y públicos

El conjunto publicable será exclusivamente el contenido seleccionado por el contrato de `.web/`. No copiar automáticamente SQLite, `.docs/`, inventario, logs, salidas de herramientas, rutas absolutas ni credenciales.

Los documentos o imágenes procedentes de otras carpetas deben seleccionarse y copiarse como recursos públicos de forma revisable. Mantener los recursos de publicación autocontenidos facilita su transporte y validación.

La salida generada, por ejemplo `build/web/`, se excluirá del Git del proyecto por defecto. El repositorio web podrá conservar salidas compiladas si su mecanismo de despliegue lo requiere; deberá documentar qué archivos son generados.

## 15. Criterios de aceptación

- Cada entrada pública se vincula a una identidad estable y no duplica otro proyecto por haber cambiado su nombre.
- Las URLs existentes siguen funcionando o cuentan con una redirección comprobada.
- La portada, el catálogo y los canales utilizan datos coherentes del mismo proyecto.
- Los textos indican con precisión qué está disponible y qué está previsto.
- Las traducciones disponibles y el idioma de respaldo funcionan sin páginas vacías.
- Los recursos cargan desde sus rutas publicadas y la navegación funciona en móvil y escritorio.
- Las descargas corresponden a archivos reales de la entrega anunciada.
- Se distingue una entrega preliminar de una estable.
- La importación identifica las fuentes y permite revisar el resultado antes de publicarlo.
- Generar de nuevo con las mismas entradas no introduce diferencias arbitrarias.
- Los archivos manuales del sitio y los datos internos del proyecto quedan fuera de las sustituciones automáticas.
- Las convenciones nuevas están documentadas en `.web/README.md` de cada proyecto.

## 16. Orden de desarrollo recomendado

1. Aprobar el contrato de `.web/publication.json` y crear su esquema de validación.
2. Preparar un proyecto piloto manteniendo sus URLs actuales.
3. Crear el catálogo y el importador en Victor.dev.
4. Validar las plantillas, traducciones y páginas del piloto.
5. Migrar el resto de proyectos de forma gradual.
6. Incorporar en ProjectBench la edición y exportación compatibles con el contrato.

La consulta automática de releases, la generación de webs independientes y la publicación automática son ampliaciones posteriores. Requieren decisiones propias sobre actualización, revisión y despliegue.
