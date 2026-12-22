import json
import numpy as np
import pandas as pd

from fairlearn.metrics import (
    MetricFrame,
    false_positive_rate,
    selection_rate
)
from sklearn.metrics import recall_score

from xai_commun import m, Xte, yte


# Groupes fictifs : B est plus frequent chez les clients recents.
rng = np.random.default_rng(7)

probabilite_b = np.where(
    Xte['anciennete'] < 24,
    0.75,
    0.25
)

groupe = pd.Series(
    np.where(
        rng.random(len(Xte)) < probabilite_b,
        'B',
        'A'
    ),
    index=Xte.index,
    name='groupe'
)

# Le groupe n'est jamais transmis au modele.
predictions = m.predict(Xte)

mesures = MetricFrame(
    metrics={
        'taux_alerte': selection_rate,
        'fausses_alertes': false_positive_rate,
        'rappel': recall_score
    },
    y_true=yte,
    y_pred=predictions,
    sensitive_features=groupe
)

tableau = mesures.by_group

print('Resultats par groupe :')
print(tableau.round(4).to_string())

taux_reel = yte.groupby(groupe).mean()

print(
    '\nTaux reel de fraude :',
    taux_reel.round(4).to_dict()
)

ecarts = mesures.difference()

print(
    '\nEcarts absolus entre groupes :',
    ecarts.round(4).to_dict()
)

tableau.to_csv('reports/equite_groupes.csv')

# Conserver les mesures reelles pour MLflow a l'etape suivante.
with open(
    'reports/equite_metriques.json',
    'w',
    encoding='utf-8'
) as fichier:
    json.dump(
        {
            'ecart_fausses_alertes':
                float(ecarts['fausses_alertes']),
            'ecart_taux_alerte':
                float(ecarts['taux_alerte']),
            'ecart_rappel':
                float(ecarts['rappel'])
        },
        fichier,
        indent=2
    )

print('\nTableau et metriques sauvegardes dans reports/.')