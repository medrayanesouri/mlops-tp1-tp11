// Adresse et cle de l'API : le seul fichier qui change selon l'endroit ou tourne l'application.
//   navigateur du poste (npm run web) : http://localhost:8001
//   emulateur Android                 : http://10.0.2.2:8001
//   telephone sur le meme wifi        : http://IP_DU_POSTE:8001
export const API = {
  url: process.env.EXPO_PUBLIC_API_URL || 'http://localhost:8001',
  cle: process.env.EXPO_PUBLIC_API_KEY || 'cle-app-mobile-tp11',
};
