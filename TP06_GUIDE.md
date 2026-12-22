# TP06 dans le dossier commun TP01-TP05

Tous les terminaux partent de ce dossier. Les anciennes donnees, modeles et scripts sont conserves. Le TP utilise transactions.csv et le meme split 75/25 (graine 42); il ajoute l'experience tp6-automl-deploiement au meme registre MLflow.

## Preparation

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
. .\activer.ps1
$env:PYTHONIOENCODING = 'utf-8'
python -m pip install -r requirements-tp6.txt
java -version
```

## Terminal MLflow

Si le serveur du projet est deja actif sur 5000, le reutiliser.

```powershell
mlflow server --host 127.0.0.1 --port 5000 --workers 1 --backend-store-uri sqlite:///mlflow.db
```

## Terminal H2O

```powershell
$jar = "$PWD\.venv\Lib\site-packages\h2o\backend\bin\h2o.jar"
java -Xmx2g -jar $jar -ip 127.0.0.1 -port 54321 -nthreads 2
```

Si les ports 54321/54322 sont indisponibles, verifier les ports reserves Windows et essayer une autre paire. Le port suivant est aussi necessaire. Pour changer le port, definir H2O_URL avant l'entrainement; cette adresse est conservee dans les parametres de rechargement MLflow.

## Terminal entrainement

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:MLFLOW_TRACKING_URI = 'http://127.0.0.1:5000'
# Seulement si le port change :
# $env:H2O_URL = 'http://127.0.0.1:54331'
python src/h2o_automl.py
python src/flaml_automl.py
```

Chaque script enregistre son modele et affecte l'alias production a sa propre version nouvellement creee. Les sorties structurees sont dans reports/tp6.

## Deux terminaux de service

Avec l'environnement actif et MLFLOW_TRACKING_URI defini dans chacun :

```powershell
mlflow models serve -m 'models:/fraude-h2o@production' -p 8100 --env-manager local
```

```powershell
mlflow models serve -m 'models:/fraude-flaml@production' -p 8101 --env-manager local
```

## Client et preuves

```powershell
python src/client.py 8100
python src/client.py 8101
python src/tp6_compare.py
```

Le client effectue un appel de chauffe et 50 appels reussis, calcule la mediane et le p95 par rang le plus proche. Les erreurs HTTP sont sauvegardees et ne deviennent pas de fausses mesures de latence.

Ouvrir H2O Flow a l'adresse du serveur. Utiliser le nom de projet affiche par le script pour explorer le leaderboard. Capturer le classement, les importances du meilleur modele simple disponible et ses matrices train/CV; relever les valeurs reelles. Le modele XGBoost montre dans le sujet peut ne pas etre disponible sous Windows. Dans MLflow sur http://127.0.0.1:5000, capturer les deux modeles et leur alias production. Ranger les captures dans preuves/TP06.

## Panne controlee

1. Garder les deux endpoints actifs. Arreter seulement le serveur H2O de ce TP avec Ctrl+C, puis le relancer avec la meme commande.
2. Executer `python src/client.py 8100 --label panne_h2o` : conserver la vraie erreur dans reports/tp6/panne_h2o.json.
3. Redemarrer seulement l'endpoint H2O, puis executer `python src/client.py 8100 --label reprise_h2o`.
4. Arreter H2O de nouveau et executer `python src/client.py 8101 --label flaml_sans_h2o`.
5. Regenerer le tableau avec `python src/tp6_compare.py`. Arreter les services du TP avec Ctrl+C en fin de seance.

## Livrables

Scripts demandes dans src; tableau dans reports/tp6_comparaison.md; reponses dans comptes_rendus/reponses_TP06.md; journaux et mesures dans reports/tp6; captures dans preuves/TP06.

## Etat reel au 28 octobre 2026

- Java 17.0.20.1, H2O 3.46.0.12 installe; MLflow 3.17.1, FLAML 2.7.0.
- FLAML execute : LightGBM, F1 0.8359375, precision 0.8770, rappel 0.7985; modele 44 116 octets. Version 2 du registre fraude-flaml avec alias production.
- Endpoint 8101 teste : HTTP 200, predictions [1], 50 appels reussis; mediane 30.25 ms, p95 35.22 ms. Voir reports/tp6/client_8101.json pour les valeurs precises.
- Modele manuel existant reevalue : F1 0.8593; il ne correspond pas necessairement au modele 300 arbres de l'exemple TP3.
- H2O a demarre correctement depuis le PowerShell de l'utilisateur sur 54321. Les essais depuis l'environnement d'execution de l'agent avaient echoue; ne pas conclure a une panne generale de Windows.
- H2O execute : 10 modeles de base et 2 ensembles, validation croisee 5 plis, graine 42. XGBoost indisponible; meilleur modele simple GBM_1. Gagnant StackedEnsemble_AllModels, F1 test 0.8623, precision 0.8380, rappel 0.8881, dossier MLflow 5 356 876 octets. Version 1 de fraude-h2o avec alias production.
- Endpoint H2O 8100 : HTTP 200, classe 1, probabilite fraude 0.9999879; mediane 489.34 ms, p95 553.67 ms sur 50 appels. Le rapport de medianes H2O/FLAML est environ 16.2 sur ces series.
- Captures du leaderboard, des importances et du registre realisees dans preuves/TP06. Importances GBM : montant, freq_24h, anciennete, nuit. Matrice train : TN 3266, FP 50, FN 24, TP 410; CV : TN 3238, FP 78, FN 77, TP 357. Les seuils sont ceux des matrices affichees par H2O.
- Panne controlee terminee : apres redemarrage H2O, HTTP 400 / H2OKeyNotFoundArgumentException / Object not found. Le redemarrage du seul endpoint recharge le modele : HTTP 200, classe 1, mediane 533.05 ms, p95 564.94 ms. Preuves dans panne_h2o.json et reprise_h2o.json.
- H2O ensuite arrete par son API (HTTP 200); connexion refusee sur 54321 confirmee. FLAML fonctionne sans H2O : HTTP 200, classe 1, mediane 8.16 ms dans cette serie. Preuves dans h2o_shutdown.json, h2o_stopped.json et flaml_sans_h2o.json.
- Modele TP3 retrouve : registre fraude version 1, foret 500 arbres/profondeur 16, F1 historique 0.8669. Son hash de donnees d'entrainement differe du CSV actuel; reevalue sur ce dernier, F1 0.7843. Le tableau distingue ce modele archive du fichier pipeline TP2/TP4. HTTP 8102 mesure : mediane 35.49 ms, p95 51.82 ms.
- Les scripts ajoutes passent la compilation. Les livrables experimentaux sont disponibles; aucune capture ou erreur attendue du sujet n'est utilisee comme preuve fictive.

Nettoyage termine : H2O et les endpoints temporaires 8100, 8101, 8102 sont arretes apres les experiences. Le serveur de registre MLflow reste disponible sur 5000; les modeles et leurs alias sont conserves. Les sorties attendues du sujet ne sont jamais utilisees comme resultats locaux.
