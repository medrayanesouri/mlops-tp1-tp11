# TP06 - Reponses argumentees

## 1. Stacked Ensemble et explication au client

Un Stacked Ensemble combine les predictions de plusieurs modeles de base avec un meta-modele. Le meta-modele apprend normalement sur des predictions hors pli pour limiter la fuite de cible. Si ce modele gagne le classement H2O, sa decision depend de plusieurs modeles et non d'une seule regle. Les importances d'un modele simple ne suffisent pas a expliquer l'ensemble. Pour un client bloque, il faut une explication locale validee, indiquant les facteurs qui ont contribue a sa decision, et un moyen de revision humaine. L'importance globale ne prouve pas une relation causale.

## 2. Reproductibilite

max_models fixe le nombre de modeles de base explores; seed fixe les tirages pseudo-aleatoires. Deep Learning est exclu car son comportement par defaut n'offre pas les memes garanties de reproductibilite. Avec max_runtime_secs=60, la vitesse du poste et sa charge changent le nombre d'essais termines et le gagnant potentiel. Un budget fixe ameliore la reproductibilite, mais ne garantit pas des resultats identiques entre OS, versions et materiels. Les ensembles H2O peuvent s'ajouter au budget des modeles de base. Sous Windows, verifier les algorithmes effectivement disponibles, notamment XGBoost.

## 3. Latence et paiement en temps reel

L'endpoint H2O passe par HTTP, Python, une conversion en H2OFrame et le serveur Java; un ensemble peut executer plusieurs modeles. Un modele FLAML sous-jacent s'execute directement dans le processus Python de service. Ces conversions, echanges et calculs peuvent expliquer un ecart important. Le facteur 50 du sujet reste une observation de reference a verifier localement. Je privilegierais le modele le plus leger si son rappel et son taux de faux positifs respectent les exigences metier, apres mesure du p95 sous charge et verification de la disponibilite.

## 4. Panne Object not found

Le modele charge est un objet en memoire dans un serveur H2O distinct de l'endpoint MLflow. Apres redemarrage de H2O, l'endpoint peut rester vivant alors que la cle du modele a disparu. Relancer le service MLflow recharge le binaire dans H2O. Un controle de processus ou /ping seul ne suffit pas : une sonde de readiness doit executer regulierement une petite prediction connue, verifier son statut et son schema, suivre le taux d'erreur et declencher une alerte. Le service FLAML ne depend pas de ce serveur Java.

## 5. Choix de production

Pour le paiement en temps reel, je retiens provisoirement FLAML pour sa latence HTTP et sa faible taille, sous reserve d'un rappel 0.7985 acceptable pour le metier. H2O obtient F1 0.8623 et rappel 0.8881, mais sa latence p95 initiale atteint 553.67 ms et il depend du serveur Java. Je comparerais aussi le cout des fraudes manquees, les faux positifs, la disponibilite, l'explicabilite et le retour arriere. Le modele TP3 archive (fraude v1, foret 500/profondeur 16) avait F1 0.8669, mais ses donnees d'entrainement ont un hash different du CSV actuel. Son F1 reevalue est 0.7843 : il doit etre reentraine et revalide avant promotion. Le fichier pipeline TP2/TP4, distinct, obtient 0.8593. Le meilleur score historique n'est donc pas une garantie de performance sur la version actuelle des donnees.

## 6. Reconstruction dans deux ans

Conserver le commit Git des scripts, le verrou des dependances Python, la version exacte H2O et le JAR, Java, l'OS, les algorithmes disponibles et les ressources. Conserver les donnees avec leur hash et leur version DVC ainsi que le stockage distant DVC, le schema, le decoupage, la graine, les plis de validation, les parametres, le journal AutoML et le classement. Archiver le modele binaire et ses sous-modeles, les artefacts et signatures MLflow, l'identifiant du run, la version et l'historique des promotions. Un alias production est mutable : il ne remplace pas un numero de version. Un export autonome eventuellement disponible doit etre teste pour le modele et la version effectivement utilises.

## Etat des preuves

Les valeurs experimentales sont celles de reports/tp6/*.json et des journaux. H2O obtient F1 0.8623 contre 0.8359 pour FLAML et 0.8593 pour le modele manuel existant. Mediane HTTP H2O 489.34 ms (p95 553.67), FLAML 30.25 ms (p95 35.22), soit environ 16.2 fois sur ces series. L'ecart n'est donc pas le facteur 50 de l'exemple. Le choix de production depend du compromis rappel/latence/faux positifs.

Le journal confirme 5 plis, seed 42 et 10 modeles de base auxquels s'ajoutent deux ensembles. XGBoost est indisponible : le meilleur modele simple est GBM_1. Ordre d'importance : montant, freq_24h, anciennete, nuit. Sa matrice train donne TN=3266, FP=50, FN=24, TP=410; la matrice CV donne TN=3238, FP=78, FN=77, TP=357. La mesure train est plus optimiste car les lignes ont servi a l'apprentissage; les matrices H2O affichees utilisent leurs seuils de reference respectifs.

Les captures H2O Flow et du registre sont dans preuves/TP06. La panne controlee a ete observee : HTTP 400, H2OKeyNotFoundArgumentException, Object StackedEnsemble_AllModels_1_AutoML_1_20261028_113725 not found. Apres redemarrage de l'endpoint seul : HTTP 200, classe 1. H2O a ensuite ete arrete et sa connexion refusee confirmee; FLAML reste fonctionnel (HTTP 200, classe 1). Les preuves JSON sont conservees dans reports/tp6. Aucune erreur attendue du PDF n'est presentee comme une observation fictive.
