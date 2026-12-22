import pandas as pd
from lime.lime_tabular import LimeTabularExplainer
from xai_commun import m, X, Xtr, CAS

# LIME fournit des tableaux NumPy au modele.
# On remet les noms de colonnes avant la prediction.
def predire(valeurs):
    return m.predict_proba(
        pd.DataFrame(valeurs, columns=X.columns)
    )

ex0 = LimeTabularExplainer(
    Xtr.values,
    feature_names=list(X.columns),
    mode='classification',
    class_names=['legitime', 'fraude'],
    random_state=0
)

explication = ex0.explain_instance(
    CAS.values[0],
    predire,
    labels=(1,),
    num_features=4
)

print('Regles :')
for regle, poids in explication.as_list(label=1):
    print(f'{regle}: {poids:+.3f}')

resultats = []

for voisins in [500, 2000]:
    print(f'\n--- {voisins} voisins ---')

    for graine in range(5):
        explainer = LimeTabularExplainer(
            Xtr.values,
            feature_names=list(X.columns),
            mode='classification',
            class_names=['legitime', 'fraude'],
            random_state=graine
        )

        explication = explainer.explain_instance(
            CAS.values[0],
            predire,
            labels=(1,),
            num_features=4,
            num_samples=voisins
        )

        # Associer chaque poids a son indice de variable.
        poids = dict(explication.as_map()[1])

        ligne = {'voisins': voisins, 'graine': graine}
        ligne.update({
            nom: poids.get(i, 0.0)
            for i, nom in enumerate(X.columns)
        })
        resultats.append(ligne)

tableau = pd.DataFrame(resultats)

print(tableau.round(3).to_string(index=False))

tableau.to_csv(
    'reports/lime_stabilite.csv',
    index=False
)

print('\nTableau sauvegarde : reports/lime_stabilite.csv')