# TP11 - Detection de fraude : API, Flask, Django, Flutter et React Native

Les deux parcours mobiles sont realises. Toutes les applications utilisent le modele du TP10 : **Benali (1800, 30, 4, nuit) donne 0.6738**, contre 0.8899 dans le sujet. Le modele n'a pas ete modifie pour imposer le resultat de l'exemple. Voir `bilan-tp11.md` et `compte-rendu.md`.

## Installation (depuis tp-mlops)

```powershell
.venv\Scripts\python.exe -m pip install -r tp11-projet\requirements.txt
. .\tp11-projet\activer.ps1
Copy-Item tp11-projet\api\.env.example tp11-projet\api\.env
cd tp11-projet\web_django
..\..\.venv\Scripts\python.exe manage.py migrate
..\..\.venv\Scripts\python.exe manage.py createsuperuser
```

Cette copie publique ne contient ni compte administrateur precree, ni identifiants, ni base SQLite. Utiliser createsuperuser apres migrate pour choisir vos propres acces.

Dans `app_mobile`, lancer `npm.cmd ci`. Dans `app_fraude`, lancer `flutter pub get`. Flutter est installe localement dans `../.tools/flutter` et le SDK Android dans `../.tools/android-sdk` ; sur une autre machine installer ces outils puis utiliser son PATH habituel. Le script `activer.ps1` active les outils de cette machine dans le terminal courant.

## Ports adaptes a cette machine

| Service | Port |
|---|---:|
| API TP11 | 8001 |
| Flask v2 | 5002 |
| Flask v1 pedagogique | 5001 |
| Django | 8083 |
| Expo web | 8081 |
| Flutter web | 8082 |
| Serveur muet | 8998 |

Les ports du sujet 8000 et 5000 sont occupes par MLflow ; 8080 par Apache. Ces services existants sont conserves. Docker expose le port interne 8000 sur **127.0.0.1:8001**. Le projet est configure pour une utilisation locale.

## API : choisir un mode de lancement

Mode Python, depuis tp-mlops, dans un terminal dedie :

```powershell
.\tp11-projet\lancer.ps1 API
```

Mode Docker, depuis tp-mlops (Docker Desktop demarre) :

```powershell
docker build -t fraude-api:tp11 tp11-projet/api
docker run -d --name fraude-tp11 -p 127.0.0.1:8001:8000 --env-file tp11-projet/api/.env fraude-api:tp11
```

La construction testee ici reutilise l'image TP10 deja installee, dont les versions de fastapi, pandas et scikit-learn sont identiques, car le telechargement PyPI dans Docker a echoue :

```powershell
docker build -f tp11-projet/api/Dockerfile.local -t fraude-api:tp11 tp11-projet/api
```

`Dockerfile` reste disponible pour construire sans cette image locale, avec un acces reseau fonctionnel. Si le conteneur existe deja : `docker start fraude-tp11`. Ne pas lancer l'API Python et Docker simultanement sur 8001.

```powershell
.venv\Scripts\python.exe tp11-projet\api\appel.py GET http://localhost:8001/health
.venv\Scripts\python.exe tp11-projet\api\appel.py POST http://localhost:8001/v1/predict --cle cle-app-mobile-tp11
.venv\Scripts\python.exe tp11-projet\api\verifier_cors.py
```

Documentation interactive : http://localhost:8001/docs. `.env` contient API_KEY, ORIGINES_WEB et API_URL. Les origines autorisees sont http://localhost:8081 et http://localhost:8082 ; 9999 est refuse. Redemarrer l'API apres modification. Pour Docker, recreer le conteneur si les variables changent ; un simple docker restart ne recharge pas le fichier .env.

## Sites et mobiles

Depuis tp-mlops, ouvrir un terminal par application :

```powershell
.\tp11-projet\lancer.ps1 Flask
.\tp11-projet\lancer.ps1 Django
.\tp11-projet\lancer.ps1 Expo
.\tp11-projet\lancer.ps1 Flutter
```

Flask : http://localhost:5002 ; Django : http://localhost:8083 ; historique : http://localhost:8083/admin/. Le mode `FlaskV1` lance volontairement la version sans validation metier sur 5001 pour la comparaison pedagogique. Le mode `Muet` lance le serveur de delai d'attente.

Configuration mobile : `app_fraude/lib/config.dart` et `app_mobile/src/config.js`. L'adresse locale est http://localhost:8001. La cle de demonstration incluse dans les clients n'est pas un secret. Les services traduisent 401, 422, 429, les erreurs reseau et les delais en messages utilisateur. Les ecrans gerent formulaire, chargement, resultat et erreur.

Pour Flutter, une autre adresse peut etre fournie avec `--dart-define=API_URL=http://...` et une cle avec `--dart-define=API_KEY=...`. Pour Expo, utiliser EXPO_PUBLIC_API_URL et EXPO_PUBLIC_API_KEY avant de demarrer ou compiler. L'emulateur utilise 10.0.2.2 a la place de localhost ; un telephone utilise l'IP LAN du poste. Le serveur doit alors etre explicitement expose au reseau et le pare-feu configure. La variante telephone, l'emulateur et le bonus APK ne sont pas testes ici.

## Tests reproductibles

```powershell
# Depuis tp-mlops
.venv\Scripts\python.exe -m pytest tp11-projet\tests -q
.venv\Scripts\python.exe tp11-projet\web_django\manage.py test fraude
# Depuis app_fraude, apres activation des outils
flutter analyze
flutter test
dart run bin/essai.dart
flutter build web --no-web-resources-cdn
# Depuis app_mobile
npx.cmd expo lint
npx.cmd tsc --noEmit
node --test service.test.mjs
node --no-warnings essai.mjs
npx.cmd expo export --platform web
```

Les essais service necessitent l'API et `muet.py` en cours d'execution. L'assertion 0.8899 est explicitement marquee xfail dans pytest afin de rendre visible l'ecart du modele, sans le compter comme une reussite.

Pour les captures automatiques : installer Playwright dans un environnement de test (`npm install --no-save playwright`) et rendre le module accessible au script `tests/browser.cjs`. Chrome doit etre installe. Construire les deux versions web, puis lancer `.venv\Scripts\python.exe tp11-projet\tests\services.py start` depuis tp-mlops. Le script sert les builds sur 8081 et 8082 ainsi que Flask, Django et le serveur muet. Puis `node tp11-projet/tests/browser.cjs`. L'API doit etre le conteneur `fraude-tp11` sur 8001. Le test arrete temporairement uniquement ce conteneur, cree un conteneur temporaire sans CORS, puis restaure l'etat normal. Les tests utilisent les adresses de ce README.

Les captures et traces sont dans `preuves/`, les resultats dans `bilan-tp11.md`. Le test du delai navigateur suspend la requete avec Playwright ; les essais sans ecran utilisent le vrai serveur muet. Le mode avion est reserve a un telephone reel.

## Arret

Ctrl+C dans les terminaux de developpement. Pour les serveurs de verification : `python tests/services.py stop` depuis tp11-projet avec l'environnement actif. Pour le conteneur : `docker stop fraude-tp11`. Conserver l'image pour le TP12. Le fichier `.gitignore` exclut les secrets, les acces admin, la base, les dependances et les builds.
