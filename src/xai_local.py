import shap
import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
from xai_commun import m, CAS

explainer = shap.TreeExplainer(m)
explication = explainer(CAS)[0, :, 1]

base = float(explication.base_values)
prediction = float(m.predict_proba(CAS)[0, 1])

print('Valeur de base :', round(base, 4))

for nom, contribution in sorted(
    zip(CAS.columns, explication.values),
    key=lambda element: -abs(element[1])
):
    print(f'{nom:11s} {contribution:+.4f}')

total = base + float(explication.values.sum())

print('Base + contributions :', round(total, 4))
print('Prediction           :', round(prediction, 4))

shap.plots.waterfall(explication, show=False)
plt.tight_layout()
plt.savefig('reports/shap_benali.png', dpi=120)

print('Graphique : reports/shap_benali.png')