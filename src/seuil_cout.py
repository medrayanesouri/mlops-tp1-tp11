import joblib, numpy as np, pandas as pd
from sklearn.metrics import confusion_matrix
COUT_FN, COUT_FP = 1000, 50          # fraude manquee / fausse alerte, en MAD
te = pd.read_csv('data/prepare/test.csv')
m = joblib.load('models/model.pkl')
proba = m.predict_proba(te.drop(columns='fraude'))[:, 1]    # probabilite de fraude
def cout(seuil):
    tn, fp, fn, tp = confusion_matrix(te['fraude'], (proba >= seuil).astype(int)).ravel()
    return COUT_FN * fn + COUT_FP * fp, fn, fp
print('seuil 0.50 :', cout(0.50))
# A COMPLETER : parcourir les seuils de 0.05 a 0.95 par pas de 0.01,
# trouver celui qui minimise le cout, et afficher cout, fraudes manquees, fausses alertes

resultats=[(cout(float(s))[0],float(s),*cout(float(s))[1:]) for s in np.round(np.arange(.05,.951,.01),2)]
best=min(resultats)
print('Meilleur (cout MAD, seuil, FN, FP) :',best)
print('Economie MAD :',cout(.5)[0]-best[0])
