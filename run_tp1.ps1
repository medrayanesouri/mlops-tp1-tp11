import mlflow
from mlflow import MlflowClient
mlflow.set_tracking_uri(__import__('os').environ.get('MLFLOW_TRACKING_URI', 'sqlite:///mlflow.db'))
RUN_ID = 'collez-ici-votre-run-id'                       # visible dans l'interface
mv = mlflow.register_model(f'runs:/{RUN_ID}/model', 'fraude-tp1')
MlflowClient().set_registered_model_alias('fraude-tp1', 'production', mv.version)
print('version', mv.version, 'promue en production')
'@ | python -
RÉSULTAT ATTENDU
Successfully registered model 'fraude-tp1'.
version 1 promue en production
Onglet Models de l'interface : le modele apparait avec l'alias @production.
Étape 6 — Recharger le modèle par son alias
C'est le geste que fera le service d'inférence du TP 10 : il ne connait ni le chemin du fichier, ni le numéro de version.
terminal 2
@'
import mlflow, pandas as pd
mlflow.set_tracking_uri(__import__('os').environ.get('MLFLOW_TRACKING_URI', 'sqlite:///mlflow.db'))
m = mlflow.pyfunc.load_model('models:/fraude-tp1@production')   # chargement par ALIAS
X = pd.DataFrame([{'montant': 8500, 'anciennete': 3, 'freq_24h': 9, 'nuit': 1}])
print('prediction :', m.predict(X))
'@ | python -
RÉSULTAT ATTENDU
prediction : [1]        # 1 = transaction suspecte
Étape 7 — Premier contact avec le versioning de données
DVC sera étudié en detail au TP 4. Ces trois commandes suffisent ici a voir ce qu'il fait : il sort le fichier volumineux
de Git et le remplace par un pointeur.
terminal 2
git init                                   # depot Git du projet
dvc init                                   # initialise DVC par-dessus Git
dvc add data/transactions.csv              # sort le CSV de Git, cree le pointeur
Get-Content data/transactions.csv.dvc      # le pointeur : empreinte, taille, chemin
(Get-Item data/transactions.csv.dvc).Length   # moins de 100 octets
RÉSULTAT ATTENDU
outs:
- md5: 6203c87193e8cda3ca48b453c49dbca0
  size: 80901
  hash: md5
  path: transactions.csv
97 octets pour un fichier de 80 Ko.

Étape 8 — Automatiser l'enchaînement
Troisième fonction d'une boîte à outils MLOps : ne plus rien taper à la main. Ce script rejoue l'intégralité du TP en
une commande.
run_tp1.sh
@'
# rejoue l'integralite du TP en une commande
python donnees.py                          # 1. donnees
foreach ($p in '100 4', '200 8', '300 12', '500 16', '600 24') {
    $a = $p -split ' '
    python src/train.py $a[0] $a[1]        # 2. serie d'entrainements
}
Write-Host 'TP1 termine - consultez http://127.0.0.1:5000'
