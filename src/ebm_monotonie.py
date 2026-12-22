import numpy as np
import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
from interpret.glassbox import ExplainableBoostingClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import partial_dependence
from sklearn.metrics import f1_score
from sklearn.tree import DecisionTreeClassifier

from xai_commun import m, Xtr, Xte, ytr, yte, CAS


# 1. EBM : modele additif interpretable
ebm = ExplainableBoostingClassifier(
    interactions=0,
    random_state=42
).fit(Xtr, ytr)

print(
    'EBM : F1 =',
    round(f1_score(yte, ebm.predict(Xte)), 4)
)

explication = ebm.explain_local(CAS).data(0)

print('\nContributions EBM pour Mme Benali :')

for nom, valeur in zip(
    explication['names'],
    explication['scores']
):
    print(f'{nom}: {float(valeur):+.4f}')

constante = float(np.asarray(ebm.intercept_).reshape(-1)[0])
total = constante + sum(explication['scores'])

print('Constante :', round(constante, 4))
print('Somme en log-cote :', round(float(total), 4))
print(
    'Probabilite reconstruite :',
    round(float(1 / (1 + np.exp(-total))), 4)
)
print(
    'Prediction EBM :',
    round(ebm.predict_proba(CAS)[0, 1], 4)
)


# 2. Boosting avec et sans contraintes
# Sens imposes selon les noms des colonnes :
# montant +, anciennete -, frequence +, nuit +
sens = {
    'montant': 1,
    'anciennete': -1,
    'freq_24h': 1,
    'nuit': 1
}

contraintes = [sens[colonne] for colonne in Xtr.columns]

fig, ax = plt.subplots(figsize=(7, 4))

for contrainte, nom in [
    (None, 'sans contrainte'),
    (contraintes, 'avec contrainte')
]:
    modele = HistGradientBoostingClassifier(
        random_state=0,
        monotonic_cst=contrainte
    ).fit(Xtr, ytr)

    print(
        f'\nBoosting {nom}: '
        f'F1 = {f1_score(yte, modele.predict(Xte)):.4f}'
    )

    pdp = partial_dependence(
        modele,
        Xte.astype(float),
        ['anciennete'],
        method='brute',
        response_method='predict_proba',
        grid_resolution=60
    )

    ax.plot(
        pdp['grid_values'][0],
        pdp['average'][0],
        label=nom
    )

ax.set_xlabel('Anciennete (mois)')
ax.set_ylabel('P(fraude) moyenne')
ax.legend()

plt.tight_layout()
plt.savefig('reports/monotonie.png', dpi=120)
plt.close()


# 3. Substitut : arbre qui apprend a imiter la foret
predictions_train = m.predict(Xtr)
predictions_test = m.predict(Xte)

for profondeur in [3, 5]:
    substitut = DecisionTreeClassifier(
        max_depth=profondeur,
        random_state=0
    ).fit(Xtr, predictions_train)

    predictions_substitut = substitut.predict(Xte)

    accord_global = (
        predictions_substitut == predictions_test
    ).mean()

    fraudes_foret = predictions_test == 1

    accord_fraudes = (
        (predictions_substitut[fraudes_foret] == 1).mean()
        if fraudes_foret.any()
        else float('nan')
    )

    print(
        f'\nSubstitut profondeur {profondeur}: '
        f'accord global {accord_global:.1%}, '
        f'accord sur les fraudes {accord_fraudes:.1%}'
    )

print('\nGraphique sauvegarde : reports/monotonie.png')