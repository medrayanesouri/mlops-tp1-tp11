# Fiche modele - Detection de fraude

## Usage prevu
Signaler une transaction suspecte pour verification humaine.
Fournir une explication de la prediction et des scenarios
contrefactuels pour aider a comprendre la decision.

## Usages exclus
Blocage definitif automatique sans revue humaine.
Utilisation pour une decision de credit.
Utilisation sur des donnees reelles sans validation supplementaire.

## Donnees
Jeu : data/transactions.csv, 5000 transactions synthetiques.
Variables : montant, anciennete, freq_24h, nuit.
Cible : fraude, avec 0 = legitime et 1 = fraude.
Decoupage : 75 % entrainement et 25 % test.
Taille du test : 1250 transactions.
Graine du decoupage : random_state=42.
Version des donnees suivie avec DVC.

## Modele
RandomForestClassifier.
Nombre d'arbres : 300.
Profondeur maximale : 12.
Artefact : models/model.pkl.
Seuil de classification utilise : 0.5.

## Performances sur le test
F1 : 0.8636.
Precision : 0.8769.
Rappel : 0.8507.

Ces performances concernent le jeu synthetique du TP.
Elles ne garantissent pas les memes resultats en production.

## Explicabilite globale
Importance par permutation, mesuree par la baisse du F1 :
- montant : 0.591 ;
- freq_24h : 0.265 ;
- anciennete : 0.263 ;
- nuit : 0.193.

Importance SHAP globale, moyenne des contributions absolues :
- montant : 0.1155 ;
- anciennete : 0.0578 ;
- nuit : 0.0572 ;
- freq_24h : 0.0555.

Les classements different car les methodes ne mesurent
pas la meme notion d'importance.

Des graphiques PDP et ICE completent cette analyse.

## Explication locale - Mme Benali
Transaction :
- montant : 1800 MAD ;
- anciennete : 30 mois ;
- frequence : 4 transactions en 24 h ;
- nuit : 1.

Probabilite de fraude predite par la foret : 0.6738.
La transaction est donc classee comme suspecte au seuil de 0.5.

Explication SHAP en probabilite :
- valeur de base : 0.1153 ;
- nuit : +0.2977 ;
- montant : +0.1666 ;
- anciennete : +0.0863 ;
- freq_24h : +0.0078.

La valeur de base et les contributions non arrondies
reconstruisent la prediction 0.6738.
Un petit ecart peut apparaitre en additionnant les valeurs arrondies.

Phrase destinee a la cliente :
"Votre paiement a ete signale principalement parce qu'il a ete
effectue de nuit et que son montant augmente le risque estime
par notre systeme. Une verification humaine est necessaire."

## Contrefactuels
En modifiant une seule variable a la fois :
- meme paiement de jour : probabilite 0.0346 ;
- premier montant trouve en descendant par pas de 10 MAD :
  690 MAD, probabilite 0.4331 ;
- premiere anciennete trouvee en augmentant par pas d'un mois :
  64 mois, probabilite 0.2251.

Effectuer le paiement de jour peut etre actionnable.
Reduire le montant modifie l'operation souhaitee.
Augmenter l'anciennete n'est pas immediatement actionnable.

Ces scenarios decrivent le modele, pas un effet causal
ni une garantie d'autorisation du paiement.

## Stabilite de LIME
Tests realises avec cinq graines et deux tailles de voisinage :
500 et 2000 observations generees.

Le montant et la nuit ont des contributions positives
pour toutes les configurations testees.

Avec 500 voisins, la contribution de l'anciennete
change de signe selon la graine.
Avec 2000 voisins, la contribution de la frequence
varie autour de zero et peut changer de signe.

Les facteurs instables ne doivent pas etre presentes
comme des raisons certaines a la cliente.

## Equite
Groupes A/B fictifs construits pour l'exercice.
Le modele ne recoit pas directement le groupe.

Groupe A :
- taux d'alerte : 7.83 % ;
- taux de fausses alertes : 1.08 % ;
- rappel : 84.62 %.

Groupe B :
- taux d'alerte : 15.06 % ;
- taux de fausses alertes : 2.13 % ;
- rappel : 85.51 %.

Ecart absolu des taux de fausses alertes :
0.0105, soit 1.05 point de pourcentage.

Le groupe B est davantage represente chez les clients recents.
L'anciennete peut donc agir comme variable proxy.
Ne pas utiliser directement le groupe ne garantit pas l'equite.

Ces groupes fictifs ne constituent pas un audit
de discrimination sur une population reelle.

## Alternatives interpretables mesurees
- Logistique avec montant brut : F1 0.7407.
- Logistique avec log(montant) : F1 0.8593.
- Arbre de profondeur 3 : F1 0.5737.
- EBM sans interactions : F1 0.8538.
- Boosting sans contrainte : F1 0.8390.
- Boosting avec contraintes de monotonie : F1 0.8527.

Pour Mme Benali :
- foret : probabilite 0.6738 ;
- arbre de profondeur 3 : probabilite 0.146 ;
- EBM : probabilite 0.9278.

Ces differences montrent que les modeles ne prennent pas
necessairement la meme decision individuelle.

## Fidelite du modele de substitution
Arbre substitut de profondeur 3 :
- accord global avec la foret : 92.1 % ;
- accord sur les fraudes predites par la foret : 56.9 %.

Arbre substitut de profondeur 5 :
- accord global : 95.4 % ;
- accord sur les fraudes predites par la foret : 74.6 %.

Un bon accord global ne suffit pas pour presenter
le substitut comme une explication fidele de toutes les fraudes.

## Fuite de donnees testee
L'ajout volontaire de statut_enquete porte le F1 a 0.9323.
Son importance par permutation atteint 0.754.

Cette information est connue apres l'enquete :
elle est interdite pour une decision prise au moment du paiement.

Le modele avec fuite est conserve separement pour les tests.
Il ne doit pas etre deploye.

## Limites connues
- Donnees synthetiques et seulement quatre variables explicatives.
- Absence de validation sur des transactions bancaires reelles.
- Faux positifs et fraudes manquees possibles.
- Probabilites non verifiees par une etude de calibration.
- Explications descriptives du modele, sans preuve de causalite.
- Instabilite de certaines contributions LIME.
- Fidelite insuffisante des petits arbres substituts sur les fraudes.
- Evaluation d'equite limitee a des groupes fictifs.
- Risque de degradation en cas de derive des donnees.
- Ecarts locaux avec les valeurs du PDF, notamment pour Mme Benali,
  dont la cause exacte reste a etablir.
- Une revue humaine et une validation metier restent necessaires.

## Tracabilite
Conserver les scripts, les versions des bibliotheques,
la version DVC des donnees, le modele exact et les parametres.
Journaliser les graphiques et cette fiche dans MLflow.
Le script de journalisation enregistre les empreintes SHA-256
du modele et des donnees.

## Revue
Auteurs : renseigner les noms du binome.
Date de redaction : 28 octobre 2026.
Prochaine revue prevue : 28 avril 2027.
Statut : a valider par le metier.