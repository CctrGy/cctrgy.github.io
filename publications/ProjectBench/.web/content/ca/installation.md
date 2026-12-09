# Instal·lació des de les fonts

No s'ha seleccionat cap versió pública ni cap instal·lador descarregable. Aquestes instruccions s'apliquen a una còpia del codi de ProjectBench a Windows.

## Requisits

Python 3.11 o posterior, SQLite 3.37 o posterior i PowerShell.

## Preparar l'entorn

Des de la carpeta del projecte, executa:

```powershell
.\setup.ps1 -NoAutoStart
.\project_start.cmd
```

La interfície local s'obre a http://127.0.0.1:8765/. El llançador reutilitza el backend si està disponible. Si s'inicia en consola, mantén-la oberta mentre utilitzes l'aplicació.

Per desenvolupar, utilitza setup.ps1 -Dev -NoAutoStart. El README.md del repositori descriu l'inici automàtic, les còpies, la restauració i l'accés LAN. No hi ha una llicència de distribució declarada; cal definir-la abans de presentar condicions de reutilització.
