# TP11 - Bilan du 2 decembre 2026

Parcours : **Flutter et React Native / Expo**, testes dans Chrome sur Windows. Modele : copie inchangee du TP10. **Ecart a signaler au professeur : 0.6738 au lieu de 0.8899 pour Benali.** Le bilan TP10 contenait deja cet ecart. Toutes les interfaces et le conteneur donnent le meme resultat local ; cela verifie la coherence, pas la conformite au score de reference du sujet.

## Contrat - etape 3

POST http://localhost:8001/v1/predict, JSON, en-tete X-API-Key. Un champ inconnu est refuse.

| Champ envoye | Type | Bornes |
|---|---|---|
| montant | nombre reel | strictement positif, <= 1 000 000 MAD |
| anciennete | entier | 0 a 600 mois |
| freq_24h | entier | 0 a 500 |
| nuit | entier | 0 ou 1 |

| Champ renvoye | Type |
|---|---|
| fraude | booleen, probabilite > 0.5 |
| probabilite | reel arrondi a quatre decimales |
| version_modele | chaine, 1.0.0 |
| id_requete | chaine, huit caracteres hexadecimaux |

Codes : 200 succes ; 401 cle absente ou incorrecte ; 422 saisie invalide ; 429 limite de debit atteinte. /health est public ; /v1/model-info et /v1/predict exigent la cle. La limite est de 60 requetes par minute par cle, dans le processus courant.

Origines web autorisees : localhost:8081 et localhost:8082 (OPTIONS 200). localhost:9999 est refuse (OPTIONS 400). L'adresse du poste observee pour le Wi-Fi est 10.22.70.7 ; elle peut changer. La configuration testee expose l'API sur localhost uniquement. Le test de connexion depuis un telephone ou une autre machine n'a pas ete effectue.

## Flask et Django - etapes 4 a 9

| Test | Flask v1 | Flask v2 | Django |
|---|---|---|---|
| Benali | Fraude probable, 0.6738 | Fraude probable, 0.6738 | Fraude probable, 0,6738 ; reference et historique |
| montant -5 | Transaction normale, 0.0011 : incoherence metier | Valeur hors bornes : montant | Refuse par le formulaire ; aucun appel API |
| montant abc | Tous les champs doivent etre des nombres. | Meme refus | Validation numerique du formulaire |
| API arretee | Sans effet : modele local | Sans effet : modele local | Service de prediction indisponible, reessayez plus tard. |

Les trois dossiers Django sont enregistres et visibles dans l'administration. Le test negatif est execute avec la validation HTML desactivee pour verifier celle du serveur. Le nombre de POST /v1/predict du journal reste inchange : aucun appel API n'a ete emis.

Captures : [Flask v1 Benali](preuves/flask-v1-benali.png), [v1 negatif](preuves/flask-v1-negatif.png), [Flask v2 Benali](preuves/flask-v2-benali.png), [v2 negatif](preuves/flask-v2-negatif.png), [Django Benali](preuves/django-benali.png), [Django negatif](preuves/django-negatif.png), [Django indisponible](preuves/django-api-arretee.png), [administration](preuves/django-admin.png).

## Couche service - etape 12

Les cinq cas ont ete executes sans ecran pour **les deux parcours**, contre l'API Docker sur 8001 et le vrai serveur muet sur 8998 :

1. Benali : fraude=true, probabilite=0.6738, version=1.0.0 et reference.
2. Montant -5 : Donnees saisies invalides.
3. Mauvaise cle : Application non autorisee.
4. Port 8999 sans serveur : Pas de connexion au service.
5. Serveur muet, delai reduit a trois secondes : Le service ne repond pas, reessayez.

Les tests unitaires verifient aussi les codes 429 et 500. Le test Flutter verifie les quatre etats, la desactivation du bouton pendant l'appel et la possibilite de recommencer apres une erreur.

## Plan de tests navigateur - etape 17

| # | Test | Resultat observe | Captures |
|---|---|---|---|
| 1 | Benali | Fraude probable, **0.6738**, version 1.0.0 et reference dans les deux apps. Ecart 0.8899 du sujet non resolu. | [Expo](preuves/expo-benali.png), [Flutter](preuves/flutter-benali.png) |
| 2 | montant -5 | Donnees saisies invalides. | [Expo](preuves/expo-negatif.png), [Flutter](preuves/flutter-negatif.png) |
| 3 | mauvaise cle | Application non autorisee. Cle de la requete remplacee par cle-perdue dans le navigateur de test. | [Expo](preuves/expo-cle-invalide.png), [Flutter](preuves/flutter-cle-invalide.png) |
| 4 | conteneur arrete | Pas de connexion au service. Django : Service de prediction indisponible, reessayez plus tard. Conteneur reellement arrete puis restaure. | [Expo](preuves/expo-api-arretee.png), [Flutter](preuves/flutter-api-arretee.png), [Django](preuves/django-api-arretee.png) |
| 5 | delai | Le service ne repond pas, reessayez. Apres environ 8.4 s (Expo), 8.6 s (Flutter), bouton utilisable ensuite. Requete suspendue par Playwright ; vrai serveur muet teste separement sans ecran. | [Expo](preuves/expo-delai.png), [Flutter](preuves/flutter-delai.png) |
| 6 | sans CORS | Pas de connexion au service. Console : blocked by CORS policy ; journal du conteneur temporaire : OPTIONS 400. Configuration normale restauree. | [Expo](preuves/expo-sans-cors.png), [Flutter](preuves/flutter-sans-cors.png), [console](preuves/cors-console.txt), [journal](preuves/sans-cors.txt) |
| 7 | Django -5 | Refuse, aucun appel supplementaire dans le journal. | [Capture](preuves/django-negatif.png) |
| 8 | mode avion telephone | **Non applicable au parcours navigateur ; non execute sur telephone.** | Aucune capture revendiquee |

Quatre etats : [Expo formulaire](preuves/expo-formulaire.png), [chargement](preuves/expo-chargement.png), [resultat](preuves/expo-benali.png), [erreur](preuves/expo-negatif.png) ; [Flutter formulaire](preuves/flutter-formulaire.png), [chargement](preuves/flutter-chargement.png), [resultat](preuves/flutter-benali.png), [erreur](preuves/flutter-negatif.png).

## Conteneur et trace - etapes 15 et 16

L'image fraude-api:tp11 a ete construite depuis `Dockerfile.local`, qui reprend les dependances de l'image TP10 existante apres des echecs reseau lors du build standard. Les versions verifiees sont scikit-learn 1.9.1, pandas 3.0.6 et FastAPI 0.143.0. Le Dockerfile autonome est aussi fourni, mais sa construction complete n'a pas ete validee sur cette connexion. Le conteneur s'execute avec l'utilisateur app.

| Client | Reference affichee et retrouvee dans docker logs | Probabilite |
|---|---|---:|
| Django | af819faa | 0.6738 |
| Expo | 872d1139 | 0.6738 |
| Flutter | 5642f0d1 | 0.6738 |

Lignes reelles du [journal Docker](preuves/docker-trace.txt) :

```text
prediction id=af819faa version=1.0.0 proba=0.6738 duree_ms=28.4
prediction id=872d1139 version=1.0.0 proba=0.6738 duree_ms=19.0
prediction id=5642f0d1 version=1.0.0 proba=0.6738 duree_ms=12.3
```

Le journal ne contient ni le corps de la transaction ni la cle. L'historique Django contient les donnees metier et la reference. Les captures mobiles et Django affichent les memes references que ce journal. Le changement API Python vers Docker n'a pas necessite de changement de contrat.

[Capture de la trace de bout en bout](preuves/trace-reference.png) ; [galerie des 25 captures](preuves/index.html).

## Verification et livraison - etape 18

| Verification | Resultat |
|---|---|
| pytest API / Flask | 12 reussis, 1 xfail explicite pour le score de reference du professeur |
| Django | 3 tests reussis, migrations appliquees, check sans probleme |
| Flutter | analyse sans probleme, 7 tests reussis, build web reussi |
| Expo | lint et types sans erreur, 7 tests service reussis, export web reussi |
| Navigateurs | Flask, Django, admin et deux apps ; plan de panne et captures executes |
| Secrets / base | .env, .admin-local.txt et db.sqlite3 ignores par Git |
| Bonus APK / emulateur | Non realises ; facultatifs |

Les resultats navigateur detailles sont dans [browser-results.json](preuves/browser-results.json). Les reponses aux dix questions sont dans [compte-rendu.md](compte-rendu.md). Les instructions de relance sont dans [README.md](README.md).

Limites restantes : obtenir le modele de reference du professeur pour atteindre 0.8899, verifier le reseau sur telephone si ce support est demande, et reessayer le Dockerfile autonome avec une connexion fonctionnelle. Ces points ne sont pas presentes comme reussis.
