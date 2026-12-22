import hashlib
import json
from pathlib import Path

import mlflow

mlflow.set_tracking_uri('http://127.0.0.1:5000')
mlflow.set_experiment('tp8-explicabilite')

images = [
    'shap_global.png',
    'shap_benali.png',
    'shap_montant.png',
    'pdp_ice.png',
    'monotonie.png'
]

fichiers = [
    Path('reports') / nom
    for nom in images
]

fichiers += [
    Path('MODEL_CARD.md'),
    Path('reports/metrics.json'),
    Path('reports/equite_metriques.json'),
    Path('reports/equite_groupes.csv'),
    Path('reports/lime_stabilite.csv')
]

for fichier in fichiers:
    if not fichier.is_file():
        raise FileNotFoundError(
            f'Fichier manquant : {fichier}'
        )

metriques = json.loads(
    Path('reports/metrics.json').read_text(
        encoding='utf-8'
    )
)

equite = json.loads(
    Path('reports/equite_metriques.json').read_text(
        encoding='utf-8'
    )
)

with mlflow.start_run(run_name='xai-foret-v1'):
    for nom in images:
        mlflow.log_artifact(
            f'reports/{nom}',
            artifact_path='explications'
        )

    mlflow.log_metrics(metriques)
    mlflow.log_metrics(equite)

    mlflow.log_artifact('MODEL_CARD.md')

    for nom in [
        'equite_groupes.csv',
        'lime_stabilite.csv'
    ]:
        mlflow.log_artifact(
            f'reports/{nom}',
            artifact_path='tableaux'
        )

    mlflow.log_params({
        'n_estimators': 300,
        'max_depth': 12,
        'random_state': 42
    })

    # Identifier exactement le modele et les donnees expliques.
    for nom, chemin in [
        ('modele_sha256', 'models/model.pkl'),
        ('donnees_sha256', 'data/transactions.csv')
    ]:
        empreinte = hashlib.sha256(
            Path(chemin).read_bytes()
        ).hexdigest()

        mlflow.set_tag(nom, empreinte)

    mlflow.set_tag(
        'revue',
        'a valider par le metier'
    )

print('Explications et fiche modele journalisees.')