# TP06 - Comparaison avec le projet commun

| Critere | Manuel TP3 (registre fraude v1) | H2O AutoML | FLAML |
|---|---|---|---|
| F1 test | 0.7843 | 0.8623 | 0.8359 |
| Modele | RandomForestClassifier (500 arbres, profondeur 16) | StackedEnsemble_AllModels_1_AutoML_1_20261028_113725 | lgbm |
| Mediane HTTP (ms) | 35.49 | 489.34 | 30.25 |
| p95 HTTP (ms) | 51.82 | 553.67 | 35.22 |
| Taille | 21687.2 Kio | 5231.3 Kio | 43.1 Kio |
| Dependances | Python + scikit-learn | Python + Java + serveur H2O | Python + bibliotheque retenue |
| Explicabilite | Importance des variables, explication locale a ajouter | Ensemble de plusieurs modeles si stacking retenu | Depend du modele retenu |

## Interpretation

Les valeurs sont calculees sur transactions.csv, split 75/25, random_state=42. Le modele manuel TP3 est la version 1 du registre fraude, reevaluee localement : ses parametres sont dans tp6/manual_tp3.json. Son F1 historique 0.8669 concernait un autre hash de donnees; son F1 reevalue sur les donnees actuelles est 0.7843. Cette baisse ne mesure pas seulement la qualite de son algorithme. Le modele models/model.pkl du pipeline TP2/TP4 obtient pour sa part F1=0.8593; ce sont deux artefacts distincts.

Les trois latences du tableau mesurent le meme client HTTP (un appel de chauffe puis 50 appels, sans session HTTP persistante). Elles sont sensibles a la charge du poste et ne constituent pas un test sous charge.

La taille H2O inclut le dossier MLflow; les tailles Python sont celles des fichiers de modele (skops pour TP3, joblib pour FLAML). Les environnements et la RAM serveur sont exclus : ces tailles ne representent pas le cout total de production.

Le choix final depend aussi du rappel des fraudes, des faux positifs, du p95 HTTP, des couts, de la disponibilite et de la facilite de rechargement. Un F1 seul ne suffit pas.

## Choix propose

Pour un paiement en temps reel, je retiens provisoirement FLAML pour sa latence et sa taille reduites, a condition que son rappel 0.7985 soit acceptable. H2O obtient un meilleur F1 et un rappel 0.8881 mais impose environ une demi-seconde par requete et un serveur Java. Le modele TP3 archive doit etre reentraine sur la version actuelle des donnees avant une nouvelle promotion; on ne peut pas retenir son score historique comme preuve de performance actuelle. La validation metier doit encore fixer le cout relatif des fraudes manquees et des paiements bloques.

## Panne controlee - observations

Apres redemarrage H2O sans redemarrage de son endpoint, HTTP 400 : H2OKeyNotFoundArgumentException, Object StackedEnsemble_AllModels_1_AutoML_1_20261028_113725 not found. Le redemarrage du seul endpoint recharge le modele : HTTP 200, classe 1, mediane de reprise 533.05 ms et p95 564.94 ms. H2O est ensuite arrete (connexion refusee sur 54321), tandis que FLAML repond HTTP 200, classe 1 (mediane 8.16 ms sur cette nouvelle serie). Preuves : tp6/panne_h2o.json, reprise_h2o.json, h2o_stopped.json et flaml_sans_h2o.json.

Les valeurs du tableau conservent les premieres series de chaque endpoint; les series de reprise restent separees. Aucun resultat attendu du polycopie n'est copie comme preuve.
