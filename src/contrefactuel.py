import numpy as np
from xai_commun import m, CAS

def probabilite(dossier):
    return float(m.predict_proba(dossier)[0, 1])

print('Situation actuelle :', round(probabilite(CAS), 4))

# 1. Meme paiement, mais de jour
cas_jour = CAS.copy()
cas_jour['nuit'] = 0

print(
    'Meme paiement de jour :',
    round(probabilite(cas_jour), 4)
)

# 2. Diminuer uniquement le montant
cas_montant = CAS.copy()

for montant in np.arange(1800, 0, -10):
    cas_montant['montant'] = montant
    proba = probabilite(cas_montant)

    if proba < 0.5:
        print(
            f'Premier montant trouve : {montant} MAD'
            f' | P(fraude) = {proba:.4f}'
        )
        break
else:
    print('Aucun montant teste ne passe sous 0.5.')

# 3. Augmenter uniquement l'anciennete
cas_anciennete = CAS.copy()

for anciennete in range(30, 121):
    cas_anciennete['anciennete'] = anciennete
    proba = probabilite(cas_anciennete)

    if proba < 0.5:
        print(
            f'Premiere anciennete trouvee : {anciennete} mois'
            f' | P(fraude) = {proba:.4f}'
        )
        break
else:
    print('Aucune anciennete testee ne passe sous 0.5.')