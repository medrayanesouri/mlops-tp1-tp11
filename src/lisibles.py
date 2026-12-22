import numpy as np
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

from xai_commun import m, X, Xtr, Xte, ytr, yte, CAS


def log_montant(donnees):
    donnees = donnees.copy()
    donnees['log_montant'] = np.log10(
        donnees.pop('montant')
    )
    return donnees


# 1. Logistique : montant brut puis logarithme du montant
for nom, transformer in [
    ('montant brut', lambda d: d),
    ('log(montant)', log_montant)
]:
    logistique = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000)
    ).fit(transformer(Xtr), ytr)

    prediction = logistique.predict(transformer(Xte))

    print(
        f'Logistique, {nom}: '
        f'F1 = {f1_score(yte, prediction):.4f}'
    )

# Ici, logistique correspond au dernier modele :
# celui utilisant log(montant).
coefficients = pd.Series(
    logistique[-1].coef_[0],
    index=log_montant(Xtr).columns
)

print(
    '\nCoefficients standardises :',
    coefficients.round(2).to_dict()
)

multiplicateurs = np.exp(
    coefficients / logistique[0].scale_
)

print(
    "Cote multipliee par",
    round(multiplicateurs['anciennete'], 3),
    "par mois d'anciennete"
)

print(
    "Cote multipliee par",
    round(multiplicateurs['freq_24h'], 2),
    "par transaction supplementaire en 24 h"
)

# 2. Arbres de differentes profondeurs
print('\nComparaison des arbres :')

for profondeur in [2, 3, 4, 6, None]:
    arbre = DecisionTreeClassifier(
        max_depth=profondeur,
        random_state=0
    ).fit(Xtr, ytr)

    print(
        f'Profondeur {str(profondeur):4s} : '
        f'{arbre.get_n_leaves():3d} feuilles, '
        f'F1 = {f1_score(yte, arbre.predict(Xte)):.4f}'
    )

# 3. Regles de l'arbre de profondeur 3
arbre3 = DecisionTreeClassifier(
    max_depth=3,
    random_state=0
).fit(Xtr, ytr)

regles = export_text(
    arbre3,
    feature_names=list(X.columns),
    decimals=1
)

print('\nRegles de l arbre :')
print(regles)

print(
    'Mme Benali : feuille',
    arbre3.apply(CAS)[0],
    '| P(fraude) =',
    round(arbre3.predict_proba(CAS)[0, 1], 3)
)

print(
    'Foret : F1 =',
    round(f1_score(yte, m.predict(Xte)), 4)
)

with open(
    'reports/arbre_regles.txt',
    'w',
    encoding='utf-8'
) as fichier:
    fichier.write(regles)