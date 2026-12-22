# TP07 - Automatiser les workflows MLOps

## Comparaison

| Critere | Prefect | Node-RED | CI (GitHub Actions / GitLab CI) |
|---|---|---|---|
| Declenchement | Horaire, interface, API; ici lundi 06:00 Africa/Casablanca | Clic, minuterie, message, erreur; ici bouton et intervalle de 10 s | Push, pull/merge request, tag, lancement manuel |
| Qui modifie | Developpeur Python; operateur pour les parametres et horaires autorises | Personne autorisee dans l'editeur visuel | Mainteneur du depot et configuration YAML revue |
| Echec | Etats des runs/taches, journaux, reessais configures; validation bloquante | Catch cible, message Debug, incident horodate dans alertes.log | Job en echec, journaux, rapport de tests; livraison bloquee selon les regles |
| Versionnement | flow_mlops.py, configuration et dependances dans Git | Export JSON des noeuds, reglages et wires dans Git | Fichier YAML et scripts dans Git |
| Usage adapte | Orchestrer des traitements Python recurrents et leurs dependances | Relier des evenements, services HTTP et alertes avec peu de code | Verifier le code et construire/livrer les artefacts a chaque modification |

Prefect execute et surveille les traitements. Node-RED les raccorde a des evenements et surveille le service. Une CI valide les changements de code. Ces outils sont complementaires.

## Resultats observes

- Quatre taches : rejouer_pipeline, lire_metriques, valider, notifier. La premiere a deux reessais, avec 10 s entre les essais.
- Reference : 300 arbres, profondeur 12, seuil F1 0.82; F1 mesure 0.8636. Run garrulous-dachshund termine Completed.
- Profondeur 2 : F1 0.2013; run piquant-chipmunk termine Failed dans valider. notifier n'est pas execute.
- Retour a profondeur 12 : run quirky-jaybird Completed, modele recupere depuis le cache DVC. Les parametres finaux sont 300/12.
- Deploiement reentrainement-fraude/hebdomadaire, pool process pool-tp, cron lundi 06:00, fuseau Africa/Casablanca. UUID : 9d178e21-293f-4d8a-9666-21e4bdfd841b. Une limite de concurrence de 1 evite deux executions planifiees simultanees sur les memes fichiers.
- Quick run dans l'interface Prefect : dashing-swift, Completed, execute par le worker.
- Clic sur inject dans Node-RED : creation de gleaming-toucanet (Scheduled), puis execution par le worker et etat Completed.
- Surveillance normale : appel POST au modele fraude-flaml@production sur 8101 toutes les 10 s; prediction 1 et message Transaction suspecte : 8500 MAD la nuit.
- Panne du service : 26 incidents reels ECONNREFUSED horodates dans reports/alertes.log. Apres redemarrage, HTTP 200, prediction 1, le fichier ne grossit plus pendant plus de 30 s. La panne/reprise est documentee dans reports/tp7/verification.json; les captures sont dans preuves/TP07.

## Limites a expliquer

La notification equipe du workflow est un message dans les journaux, comme dans le sujet; aucun email ou message externe n'est envoye. La planification demande que le serveur Prefect et le worker soient actifs et que le PC soit allume. Ce n'est pas un service Windows configure pour demarrer automatiquement.

Le workflow appelle dvc repro : si les dependances n'ont pas change, DVC saute les etapes ou reutilise son cache. Un clic ne force donc pas systematiquement un nouvel entrainement. Le workflow ne promeut aucun modele dans MLflow; il valide les sorties du pipeline. Lors d'un refus, le fichier models/model.pkl a deja ete produit par DVC, mais aucune nouvelle version de production n'est publiee.

Le catch de Node-RED detecte ici la panne reseau testee. Les erreurs HTTP 4xx/5xx et les schemas de reponse inattendus meriteraient une branche d'incident explicite supplementaire en production. Les deux regles du switch sont strictement == 1 et == 0 : une erreur n'est jamais classee comme transaction normale par une regle otherwise.

## Adaptations locales

Node-RED est installe dans .tools/node-red au lieu d'une installation npm globale. Prefect stocke sa base et son profil dans .prefect-tp7. Les flux ont ete prepares en JSON puis charges dans le vrai runtime Node-RED et testes avec son bouton; l'export actif est aussi conserve. Les reglages sont equivalentes aux noeuds demandes, mais leur construction n'a pas ete faite par glisser-deposer noeud par noeud. Aucun compte cloud n'a ete utilise.
