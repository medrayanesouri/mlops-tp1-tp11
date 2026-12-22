# TP 10 - Bilan

## Mesures

| Configuration | Requetes/s | Mediane (ms) | p95 (ms) |
|---|---:|---:|---:|
| Chargement au demarrage, 1 client | 31,7 | 30,6 | 51,1 |
| Rechargement a chaque requete, 1 client | 13,3 | 72,9 | 114,2 |
| 1 processus, 20 clients | 50,2 | 396,7 | 497,5 |
| 2 processus, 20 clients | 93,9 | 210,0 | 326,5 |

Chaque essai comprend 200 requetes. Le rechargement multiplie la mediane par 2,38.

## Tests

4 reussis, 1 echec en 3,10 s. Le modele local renvoie 0,6738 pour Mme Benali, contre 0,8899 dans l'enonce.

## Securite

| Pratique | Observation |
|---|---|
| HTTPS | Certificat local valide par le client Python. GET /health : 200. |
| Cle d'API | POST /v1/predict : 401 sans cle, 200 avec la bonne cle. |
| Secrets | API_KEY absente de la configuration de l'image. La cle est fournie par .env au lancement. |
| Validation | Sur l'API versionnee, montant negatif et champ inconnu refuses avec 422. Verification sur l'API securisee a faire. |
| Limite de debit | Code 429 a verifier. |
| Erreurs discretes | Reponse generique a une erreur interne a verifier. |
| Sans privileges | Utilisateur app. Dossier /app/models non accessible en ecriture. |
| Journal | id=5d7e8c15 version=1.0.0 proba=0.6738 duree_ms=32.3. La ligne ne contient ni cle ni corps de requete. |

Les observations portent sur les controles effectues. Les comparaisons avec le brouillon ne sont pas renseignees.
