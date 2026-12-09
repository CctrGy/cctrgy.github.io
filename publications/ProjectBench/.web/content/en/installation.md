# Installation from source

No public release or downloadable installer has been selected. These instructions apply to a copy of the ProjectBench source on Windows.

## Requirements

Python 3.11 or later, SQLite 3.37 or later and PowerShell.

## Prepare the environment

Run from the project directory:

```powershell
.\setup.ps1 -NoAutoStart
.\project_start.cmd
```

The local interface opens at http://127.0.0.1:8765/. The launcher reuses the backend when available. If started in a console, keep it open while using the application.

For development, use setup.ps1 -Dev -NoAutoStart. The repository README.md describes automatic startup, backups, restoration and LAN access. No distribution licence is declared; define one before presenting reuse terms.
