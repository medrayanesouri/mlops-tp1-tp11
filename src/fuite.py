import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split

df = pd.read_csv('data/transactions.csv')

# Simulation d'une information connue apres l'enquete.
# Elle correspond a la vraie etiquette dans 97 % des cas.
rng = np.random.default_rng(1)

df['statut_enquete'] = np.where(
    rng.random(len(df)) < 0.97,
    df['fraude'],
    1 - df['fraude']
)

X = df.drop(columns='fraude')
y = df['fraude']

Xtr, Xte, ytr, yte = train_test_split(
    X, y,
    test_size=0.25,
    random_state=42
)

modele = RandomForestClassifier(
    n_estimators=300,
    max_depth=12,
    random_state=42
).fit(Xtr, ytr)

f1 = f1_score(yte, modele.predict(Xte))
print('F1 avec la colonne :', round(f1, 4))

resultat = permutation_importance(
    modele,
    Xte,
    yte,
    scoring='f1',
    n_repeats=5,
    random_state=0
)

importances = pd.Series(
    resultat.importances_mean,
    index=X.columns
).sort_values(ascending=False)

print(importances.round(3).to_string())

# Fichiers distincts : le modele normal reste conserve.
joblib.dump(modele, 'models/model_fuite.pkl')

df.to_csv(
    'data/transactions_fuite.csv',
    index=False
)

importances.rename('importance').to_csv(
    'reports/importances_fuite.csv'
)

print('Modele et donnees avec fuite sauvegardes.')