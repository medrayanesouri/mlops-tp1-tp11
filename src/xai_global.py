import numpy as np
import pandas as pd
import shap
import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
from xai_commun import m, Xte

Xs = Xte.sample(400, random_state=0)

explications = shap.TreeExplainer(m)(Xs)[:, :, 1]

importance = pd.Series(
    np.abs(explications.values).mean(axis=0),
    index=Xs.columns
)

print('Importance SHAP globale :')
print(importance.sort_values(ascending=False).round(4))

# Graphique global
shap.plots.beeswarm(explications, show=False)
plt.tight_layout()
plt.savefig('reports/shap_global.png', dpi=120)
plt.close('all')

# Contribution du montant, coloree selon jour/nuit
plt.scatter(
    Xs['montant'],
    explications[:, 'montant'].values,
    c=Xs['nuit'],
    cmap='coolwarm',
    s=12
)

plt.xscale('log')
plt.xlabel('Montant (MAD)')
plt.ylabel('Contribution SHAP du montant')
plt.colorbar(label='Nuit')
plt.tight_layout()
plt.savefig('reports/shap_montant.png', dpi=120)
plt.close('all')

print('Graphiques sauvegardes.')