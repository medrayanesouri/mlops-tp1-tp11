# TP07 - Reponses aux questions

## 1. Orchestrateur, low-code et CI

Prefect organise les taches d'un traitement, leur ordre, leurs reessais et leur execution planifiee. Node-RED relie des evenements et des services par des noeuds et des messages; msg.payload porte le contenu utile. La CI execute des controles sur les modifications de code, puis peut construire et livrer des artefacts. Ici Prefect pilote DVC, Node-RED declenche Prefect et surveille l'API, et aucune CI distante n'est executee.

## 2. Echec le lundi a 6 h

L'equipe doit recevoir une alerte exploitable contenant l'identifiant et le lien du run, la tache en echec, l'heure et le fuseau, la cause, les parametres, la version des donnees et du code, et les tentatives deja effectuees. Elle doit trouver les journaux, un responsable et une procedure de reprise. Dans ce TP, l'echec apparait dans Prefect, mais notifier ne s'execute pas apres un refus et n'envoie de toute facon aucun message externe. Il faudrait donc une notification d'echec distincte ou une surveillance de l'API Prefect par Node-RED, avec memorisation de l'etat pour eviter les doublons. Un heartbeat peut aussi signaler l'absence d'execution attendue.

## 3. Pourquoi deux reessais seulement sur le pipeline ?

Un pipeline peut echouer pour une cause transitoire : fichier momentanement verrouille, stockage indisponible ou incident reseau. Deux reessais espaces de 10 s peuvent suffire. Une qualite F1 inferieure au seuil est un resultat metier reproductible; repeter la meme validation ne l'ameliore pas. Le refus demande une correction des donnees, des parametres ou du seuil, pas une boucle de reessais. Il faut egalement que les operations rejouees soient idempotentes.

## 4. Risques du bouton de reentrainement

Des clics repetes peuvent saturer le poste, multiplier les calculs et provoquer des acces concurrents aux memes fichiers. Un utilisateur peut aussi entrainer sur des donnees non validees ou confondre reentrainement et promotion. En production : authentification et droits minimaux, journal d'audit, limitation de debit, deduplication, limite de concurrence et validation avant promotion. Ici l'editeur ecoute sur 127.0.0.1 et le deploiement a une limite de concurrence de 1; les lancements directs doivent rester sequentiels.

## 5. Incident otherwise

Le noeud HTTP peut transmettre un message d'erreur qui ne contient pas predictions[0]. Avec otherwise, ce message finit dans la branche Transaction normale. Une panne technique devient ainsi un faux resultat metier rassurant. Deux regles numeriques explicites == 1 et == 0 evitent ce classement. Il faut separer reponse valide, panne technique et schema inattendu, puis tester les trois. La panne reseau reelle a ete provoquee dans ce TP et journalisee par catch.

## 6. Interface graphique et export JSON

Le visuel rend les connexions faciles a comprendre, permet un retour rapide avec Debug et facilite les modifications par des profils moins techniques. Mais une modification non exportee est peu visible dans Git; les diffs JSON peuvent etre bruyants, les liens casser et les chemins locaux limiter la portabilite. L'export aide a sauvegarder, relire et restaurer le flux, sans conserver automatiquement l'environnement complet, les secrets, les modules, les droits ou l'etat des services. Il faut verrouiller les dependances, documenter les chemins, proteger les secrets et tester la restauration.

## 7. Autre evenement declencheur

L'arrivee d'un lot de nouvelles transactions etiquetees peut declencher le reentrainement. Node-RED peut surveiller un dossier, recevoir un webhook ou consulter une source periodiquement, verifier le schema, le nombre minimal de lignes et un identifiant de lot, puis appeler le deploiement Prefect. Une derive de donnees ou une baisse du rappel sur des labels recents peut aussi declencher une alerte et une demande de reentrainement; il faut une fenetre suffisante et un seuil persistant pour eviter les relances sur du bruit.
