# Especificaciones

## Aplicación

- Backend Python con FastAPI y almacenamiento SQLite.
- Interfaz web en HTML, CSS y JavaScript, adaptable a ordenador y móvil.
- Proyectos con partes de software, electrónica y PCB.
- Identidad portable en .project/projectbench.json.
- Versiones de proyectos y partes con revisión y confirmación.
- Exploración de archivos y actividad Git; mapa con git-big-picture.
- Herramientas y recetas configuradas por proyecto.
- Inventario, necesidades, ubicaciones, documentos y movimientos de materiales.
- Copias y restauración en un directorio nuevo.
- Fuentes públicas optativas en .web/, validación y exportación para revisión.

## Entorno

Python 3.11 o posterior y SQLite 3.37 o posterior. Los scripts de instalación e inicio están orientados a Windows. Los datos se guardan fuera del código, con directorio configurable. El acceso por red local requiere configuración explícita.

## Límites actuales

La preparación de .web/ no incorpora un proyecto al catálogo de Victor.dev. La generación piloto de las páginas y su incorporación al catálogo se preparan en el repositorio del sitio, con sus plantillas compartidas y revisión antes de publicar. La migración general del resto de proyectos sigue pendiente. No se consultan automáticamente releases de GitHub.
