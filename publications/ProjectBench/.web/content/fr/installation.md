# Installation depuis les sources

Aucune version publique ni aucun programme d'installation téléchargeable n'a été sélectionné. Ces instructions concernent une copie du code de ProjectBench sous Windows.

## Prérequis

Python 3.11 ou ultérieur, SQLite 3.37 ou ultérieur et PowerShell.

## Préparer l'environnement

Depuis le dossier du projet, exécutez :

```powershell
.\setup.ps1 -NoAutoStart
.\project_start.cmd
```

L'interface locale s'ouvre à http://127.0.0.1:8765/. Le lanceur réutilise le backend s'il est disponible. S'il est démarré dans une console, gardez celle-ci ouverte pendant l'utilisation.

Pour développer, utilisez setup.ps1 -Dev -NoAutoStart. Le README.md du dépôt décrit le démarrage automatique, les sauvegardes, la restauration et l'accès LAN. Aucune licence de distribution n'est déclarée ; elle doit être définie avant de présenter des conditions de réutilisation.
