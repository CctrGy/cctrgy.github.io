# Specifications

## Application

- Python backend with FastAPI and SQLite storage.
- Responsive HTML, CSS and JavaScript interface for desktop and mobile.
- Projects with software, electronics and PCB parts.
- Portable identity in .project/projectbench.json.
- Project and part versions with review and confirmation.
- File browsing and Git activity; graph using git-big-picture.
- Tools and recipes configured per project.
- Inventory, requirements, locations, documents and material movements.
- Backups and restoration into a new directory.
- Optional public sources in .web/, validation and export for review.

## Environment

Python 3.11 or later and SQLite 3.37 or later. Installation and startup scripts target Windows. Data is stored outside the code in a configurable directory. LAN access requires explicit configuration.

## Current limits

Preparing .web/ does not add a project to the Victor.dev catalogue. Page generation and catalogue integration are reviewed in the website repository using shared templates. General migration of other projects remains pending. GitHub releases are not fetched automatically.
