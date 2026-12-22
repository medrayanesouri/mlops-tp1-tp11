# TP11 - Reponses aux questions

## 1. Validation des donnees

Un modele statistique calcule une probabilite pour les nombres fournis ; il ne connait pas les contraintes metier. Flask v1 convertit seulement en nombres : -5 obtient donc un verdict. Flask v2 controle les bornes et les champs entiers. Django les controle avec son formulaire avant d'appeler l'API. Pydantic les controle a l'entree de l'API, meme si un client contourne son interface. Le modele local donne 0.6738 pour Benali, au lieu de 0.8899 dans le sujet : cet ecart existait au TP10.

## 2. Nouvelle version du modele

Flask charge sa copie de model.pkl au demarrage : il faut remplacer la copie et redemarrer chaque instance du site. Django et les mobiles utilisent l'API : seul son modele doit etre remplace et son serveur redemarre. Les clients restent identiques si le contrat est conserve. La version_modele doit etre mise a jour pour identifier la livraison.

## 3. Fichiers Django et historique

models.py definit la table Verification, forms.py les champs et contraintes, views.py le traitement du formulaire et l'appel HTTP, urls.py les routes, admin.py l'administration. La base conserve les valeurs de la transaction, la date, le verdict, la probabilite et id_requete. L'API journalise seulement la reference, la version, la probabilite et la duree pour assurer une trace sans donnees personnelles. L'historique metier doit rester reserve aux utilisateurs autorises ; la base locale n'est pas commitee.

## 4. CORS

Deux ports constituent deux origines differentes. Le navigateur applique la politique de meme origine et verifie les autorisations CORS, notamment via OPTIONS avant le POST avec X-API-Key. L'appel de Django part du serveur Python ; un client mobile natif n'applique pas cette politique du navigateur. Pour autoriser une page sur 8090, ajouter http://localhost:8090 a ORIGINES_WEB puis redemarrer l'API ou recreer le conteneur avec le fichier .env actualise. CORS ne remplace pas l'authentification.

## 5. Adresse de l'API

localhost designe l'appareil qui execute le client. Dans un emulateur Android il designe l'emulateur ; 10.0.2.2 est l'alias special de son poste hote. Chrome sur le poste doit utiliser localhost, et kIsWeb permet ce choix. Un vrai telephone utilise l'IPv4 LAN du poste, sur le meme reseau, avec le port de l'API et une autorisation reseau adaptee. Ici le port hote est 8001 car 8000 est utilise par MLflow. La configuration actuelle est limitee aux tests locaux.

## 6. Tester la couche service

Les essais sans ecran isolent les erreurs d'adresse, de cle, de validation et de reseau avant d'ajouter le rendu. Le serveur muet accepte la connexion mais ne repond pas. Sans delai maximal, l'attente pourrait rester indefinie et le bouton serait bloque. Le service limite l'attente a huit secondes, trois dans les essais rapides.

## 7. Quatre etats

Formulaire initial, chargement, resultat et erreur. Le bouton est desactive pendant l'appel pour empecher les doubles soumissions et signaler le travail en cours. Une erreur termine le chargement et permet de recommencer. La version et la reference accompagnent le resultat.

## 8. Passage au conteneur

Les chemins HTTP, le schema JSON, l'en-tete X-API-Key et l'adresse publique sont conserves. Docker publie le port interne 8000 sur le port hote 8001. Les applications dependent du contrat, pas du mode de lancement du serveur.

## 9. Cle et application grand public

La cle lue par Django reste dans l'environnement du serveur et n'est pas envoyee au navigateur. Une cle incluse dans JavaScript, Dart ou un APK peut etre extraite : celle du TP identifie seulement l'application et n'est pas un secret utilisateur. Une application publique doit utiliser l'authentification des utilisateurs, des jetons courts, des autorisations cote serveur, HTTPS, la rotation et des limites de debit adaptees. Les vrais secrets ne doivent pas etre integres au client.

## 10. HTTP Android et production

L'autorisation de HTTP en clair convient seulement au developpement local. En production, exposer l'API en HTTPS avec un certificat valide et configurer les clients avec cette URL. Retirer l'exception usesCleartextTraffic si elle a ete ajoutee pour le TP, conserver la permission INTERNET et ne pas desactiver la verification des certificats. Le bonus APK et le telephone ne sont pas testes dans cette livraison.
