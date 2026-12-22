// Adresse et cle de l'API : le seul fichier qui change selon l'endroit ou tourne l'application.
//   navigateur Chrome (flutter run -d chrome --web-port 8082) : http://localhost:8001
//   emulateur Android (flutter run)                          : http://10.0.2.2:8001
//   telephone reel sur le meme wifi (APK)                    : http://IP_DU_POSTE:8001
import 'package:flutter/foundation.dart' show kIsWeb;

// kIsWeb vaut true dans le navigateur : l'adresse est choisie toute seule.
// 10.0.2.2 n'existe QUE dans l'emulateur Android (c'est le poste vu depuis l'emulateur).
const urlApi = String.fromEnvironment(
  'API_URL',
  defaultValue: kIsWeb ? 'http://localhost:8001' : 'http://10.0.2.2:8001',
);
const cleApi = String.fromEnvironment(
  'API_KEY',
  defaultValue: 'cle-app-mobile-tp11',
);
