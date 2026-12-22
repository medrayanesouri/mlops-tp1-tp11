# MLOps - TP1 a TP11

**SOURI Mohammed Riane**

Code source des travaux pratiques de detection de fraude. Ajouter votre presentation PowerPoint existante dans `presentation/` avant la remise au professeur. Aucun nouveau PPT n'est inclus dans cette archive. Les comptes rendus sont dans `comptes_rendus/` et les rapports TP10/TP11 dans leurs dossiers respectifs.

## Organisation des travaux

| TP | Theme | Code principal |
|---|---|---|
| 1 | Experiences MLflow | `donnees.py`, `src/train.py` |
| 2 | Pipeline ML | `pipeline.py`, `params.yaml`, `src/preparer.py`, `src/entrainer.py`, `src/evaluer.py` |
| 3 | Registre et service du modele | `src/train_complet.py`, `src/client.py` |
| 4 | Donnees et pipeline DVC | `dvc.yaml`, `dvc.lock` |
| 5 | Workflow Orange | `workflow/fraude-tp5.ows` |
| 6 | AutoML H2O et FLAML | `src/automl.py`, `src/h2o_automl.py`, `src/flaml_automl.py`, `src/tp6_*.py` |
| 7 | Prefect et Node-RED | `flow_mlops.py`, `nodered/` |
| 8 | Explicabilite et equite | `src/xai_*.py`, `src/lisibles.py`, `src/equite.py`, `src/fuite.py`, `MODEL_CARD.md` |
| 9 | Docker et Kubernetes | `fraude-api/Dockerfile`, `fraude-api/k8s/` |
| 10 | API, validation et securite | `tp10-api/` |
| 11 | Flask, Django et applications mobiles | `tp11-projet/` |

Certains TPs partagent leurs fichiers : les scripts communs sont conserves dans `src/` pour garder leurs chemins de travail. Les fichiers TXT de synthese ne signifient pas que toutes les manipulations des onze TPs ont ete validees. Leurs limites sont indiquees dans les rapports.

## Installation sous Windows

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pip install -r tp11-projet\requirements.txt
.\scripts\preparer_modele.ps1
```

Les donnees synthetiques et le modele sont regeneres localement par le script. Cette generation utilise la configuration actuelle et les versions installees ; les scores peuvent varier par rapport aux anciens artefacts. Le fichier `dvc.lock` est conserve pour la tracabilite de l'execution historique. Une regeneration ne promet pas de reproduire son empreinte exacte.

Pour initialiser DVC dans cette copie sans l'ancien historique, executer `dvc init` puis configurer un stockage local ou distant adapte. Les anciens caches et le stockage DVC du poste d'origine ne sont pas fournis.

Pour les TPs AutoML et orchestration, installer aussi les dependances de `requirements-tp6.txt` et `requirements-tp7.txt`. H2O utilise Java. Les exports Orange necessitent Orange3. Node-RED a son propre `package.json` dans `nodered/`.

## Lancer le TP11

Creer le fichier de configuration local :

```powershell
Copy-Item tp11-projet\api\.env.example tp11-projet\api\.env
.venv\Scripts\python.exe tp11-projet\web_django\manage.py migrate
.venv\Scripts\python.exe tp11-projet\web_django\manage.py createsuperuser
```

Les outils Flutter doivent etre installes et disponibles dans le PATH. Pour Expo : `npm.cmd ci` dans `tp11-projet/app_mobile`. Pour Flutter : `flutter pub get` dans `tp11-projet/app_fraude`.

Les applications du TP11 utilisent les ports 8001 (API), 5002 (Flask), 8083 (Django), 8081 (Expo) et 8082 (Flutter). Les ports 8000, 5000 et 8080 etaient occupes par d'autres services sur la machine de travail. Voir `tp11-projet/README.md` pour le contrat et les commandes detaillees.

API dans Docker, apres generation du modele :

```powershell
docker build -t fraude-api:tp11 tp11-projet/api
docker run -d --name fraude-tp11 -p 127.0.0.1:8001:8000 --env-file tp11-projet/api/.env fraude-api:tp11
```

La variante `Dockerfile.local` depend d'une image TP10 preexistante et sert seulement de solution de repli sur la machine d'origine. Utiliser le `Dockerfile` principal pour une installation autonome avec un acces reseau fonctionnel.

## Resultats documentes et limites

Le TP11 compte 29 tests automatises reussis et une comparaison marquee xfail : le modele local donne **0.6738** pour Mme Benali, contre **0.8899** dans le sujet. Les deux interfaces mobiles et Django sont coherents avec ce modele local. Le fonctionnement d'Expo sur un telephone a ensuite ete confirme par l'etudiant. Les captures du telephone et le mode avion restent a documenter.

Les comptes rendus precisent ce qui a ete mesure, ce qui vient du sujet et les tests non verifies. Le bonus APK n'est pas realise.

## Fichiers exclus

Ce depot ne contient ni environnement Python, dependances Node, SDK, base MLflow, base Django, fichiers `.env`, identifiants locaux, certificats prives, modeles entraines, images Docker, archives de travail ou sorties de compilation. Les sources du projet personnel `synthese2/` ne sont pas incluses, conformement a son caractere facultatif.

Le dossier de travail d'origine et son historique restent separes de cette copie de publication. `SOURCES_MANIFEST.csv` inventorie les fichiers copies. Aucune licence de reutilisation du code n'est attribuee sans decision de son auteur.
