# TP07 - Execution et demonstration au professeur

Le projet est le meme que les TP01-TP06. Les parametres de reference sont maintenant 300 arbres, profondeur 12 et seuil F1 0.82, comme demande par TP07. Les anciennes sorties ont ete sauvegardees dans reports/tp7 et models/model_avant_tp7.pkl.

## Ouvrir les interfaces

- Prefect : http://127.0.0.1:4200
- Node-RED : http://127.0.0.1:1880
- MLflow : http://127.0.0.1:5000

Si les services sont deja actifs, les reutiliser; ne pas demarrer un deuxieme serveur sur le meme port.

## Redemarrer apres fermeture ou redemarrage du PC

Depuis C:\Users\emsi-ayaya\Desktop\tp-mlops, dans chaque terminal Python :

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
. .\activer_tp7.ps1
```

Terminal 1 :

```powershell
prefect server start --host 127.0.0.1
```

Terminal 2 :

```powershell
prefect worker start --pool pool-tp
```

Terminal 3 :

```powershell
node .tools/node-red/node_modules/node-red/red.js --userDir nodered/runtime --settings nodered/settings.js
```

Terminal 4 (MLflow doit deja etre disponible sur 5000) :

```powershell
mlflow models serve -m 'models:/fraude-flaml@production' -p 8101 --env-manager local
```

## Demonstration

1. Dans Prefect, Runs : montrer garrulous-dachshund Completed (F1 0.8636), piquant-chipmunk Failed (F1 0.2013), puis quirky-jaybird Completed. Dans le run echoue, valider est la tache rouge et notifier n'a pas tourne.
2. Deployments : ouvrir reentrainement-fraude/hebdomadaire. Montrer lundi 06:00, fuseau Africa/Casablanca, pool-tp et worker actif. Run > Quick run lance un traitement sans terminal. dashing-swift est la preuve deja executee.
3. Node-RED, Reentrainer d'un clic : ouvrir Debug (icone insecte), cliquer sur le petit carre a gauche de Lancer le reentrainement. Le message donne le nom du run et Scheduled. Le worker le fait passer a Completed. gleaming-toucanet est la preuve deja executee.
4. Node-RED, Surveiller le modele : toutes les 10 s, la transaction suspecte donne une alerte fraude. Arreter seulement le terminal de l'endpoint 8101, attendre 30 s : les erreurs apparaissent dans Debug et reports/alertes.log. Relancer l'endpoint : les nouvelles erreurs cessent. Les incidents historiques restent dans le journal.
5. Ouvrir flow_mlops.py, nodered/flows.json, reports/tp7_synthese.md et comptes_rendus/reponses_TP07.md. Montrer les captures de preuves/TP07 et le commit Git du TP.

La notification du TP est un message de journal local, pas un email. Aucun modele n'est automatiquement promu par ce workflow. Les modeles TP06 du registre restent distincts du modele produit par DVC.

## Refaire le test de qualite

Executer un seul workflow a la fois. Modifier max_depth de 12 a 2 dans params.yaml, puis :

```powershell
python flow_mlops.py
```

L'echec est attendu. Remettre max_depth a 12 et relancer la meme commande. Ne pas laisser la profondeur a 2 pour la demonstration suivante.

## Recreer le deploiement sur une nouvelle installation

```powershell
python -m pip install -r requirements-tp7.txt
New-Item -ItemType Directory -Force .tools/node-red | Out-Null
Copy-Item nodered/package.json,nodered/package-lock.json .tools/node-red/
npm.cmd ci --prefix .tools/node-red
prefect work-pool create --type process pool-tp
prefect --no-prompt deploy flow_mlops.py:reentrainement --name hebdomadaire --pool pool-tp --cron '0 6 * * 1' --timezone Africa/Casablanca --concurrency-limit 1
prefect deployment inspect 'reentrainement-fraude/hebdomadaire'
python nodered/generer_flux.py VOTRE_NOUVEL_UUID
```

Le package.json et le lock npm portables sont conserves dans nodered; pour reinstaller ailleurs, copier ces deux fichiers dans .tools/node-red avant npm ci. Si le dossier change, regenerer flows.json pour adapter le chemin absolu de reports/alertes.log. Le serveur Prefect stocke sa base et son profil dans .prefect-tp7 (ignore par Git).

La planification est configuree et les declenchements manuels sont testes; on n'a pas attendu le lundi suivant pour pretendre avoir observe un declenchement hebdomadaire reel.
