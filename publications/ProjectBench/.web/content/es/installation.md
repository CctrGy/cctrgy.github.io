# Instalación desde las fuentes

No se ha seleccionado una entrega pública ni un instalador descargable. Estas instrucciones se aplican a una copia del código de ProjectBench en Windows.

## Requisitos

Python 3.11 o posterior, SQLite 3.37 o posterior y PowerShell.

## Preparar el entorno

Desde la carpeta del proyecto, ejecutar:

```powershell
.\setup.ps1 -NoAutoStart
.\project_start.cmd
```

La interfaz local se abre en http://127.0.0.1:8765/. El lanzador reutiliza el backend si ya está disponible. Si se inicia en consola, mantenerla abierta mientras se utiliza la aplicación.

Para desarrollar, usar setup.ps1 -Dev -NoAutoStart. La documentación README.md del repositorio describe inicio automático, copias, restauración y acceso LAN. No hay una licencia de distribución declarada; debe definirse antes de presentar condiciones de reutilización.
