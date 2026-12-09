# Spécifications

## Application

- Backend Python avec FastAPI et stockage SQLite.
- Interface HTML, CSS et JavaScript adaptative pour ordinateur et mobile.
- Projets comprenant logiciel, électronique et PCB.
- Identité portable dans .project/projectbench.json.
- Versions des projets et composants avec révision et confirmation.
- Navigation dans les fichiers et activité Git ; graphe avec git-big-picture.
- Outils et recettes configurés par projet.
- Inventaire, besoins, emplacements, documents et mouvements de matériaux.
- Sauvegardes et restauration dans un nouveau répertoire.
- Sources publiques facultatives dans .web/, validation et exportation pour révision.

## Environnement

Python 3.11 ou ultérieur et SQLite 3.37 ou ultérieur. Les scripts d'installation et de démarrage ciblent Windows. Les données sont stockées hors du code dans un répertoire configurable. L'accès par réseau local nécessite une configuration explicite.

## Limites actuelles

Préparer .web/ n'ajoute pas un projet au catalogue de Victor.dev. La génération des pages et leur intégration au catalogue sont révisées dans le dépôt du site avec ses modèles partagés. La migration générale des autres projets reste à réaliser. Les versions GitHub ne sont pas consultées automatiquement.
