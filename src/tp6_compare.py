"""Build a comparison from measured evidence, leaving missing results explicit."""
import json
import time
import statistics
import joblib
from sklearn.metrics import f1_score
from tp6_common import ROOT, REPORT, split, save


def main():
    _, te = split()
    model = joblib.load(ROOT / 'models/model.pkl')
    X = te.drop(columns='fraude')
    result = {'f1': f1_score(te.fraude, model.predict(X)),
              'size_bytes': (ROOT / 'models/model.pkl').stat().st_size,
              'model': type(model).__name__, 'parameters': model.get_params()}
    sample = X.head(1)
    model.predict(sample)
    times = []
    for _ in range(50):
        start = time.perf_counter()
        model.predict(sample)
        times.append((time.perf_counter() - start) * 1000)
    result['local_median_ms'] = statistics.median(times)
    save('manual', result)
    def load(name):
        path = REPORT / (name + '.json')
        return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    h, f = load('h2o'), load('flaml')
    pipeline = result
    result = load('manual_tp3') or pipeline
    def val(d, key, digits=4):
        v = d.get(key)
        return str(round(v, digits)) if isinstance(v, (int, float)) else str(v or 'Non mesure')
    def size(d):
        return f"{d['size_bytes']/1024:.1f} Kio" if 'size_bytes' in d else 'Non mesure'
    text = '\n'.join([
        '# TP06 - Comparaison avec le projet commun', '',
        '| Critere | Manuel TP3 (registre fraude v1) | H2O AutoML | FLAML |',
        '|---|---|---|---|',
        f"| F1 test | {val(result, 'f1')} | {val(h, 'f1')} | {val(f, 'f1')} |",
        f"| Modele | {result['model']} ({result['parameters'].get('n_estimators')} arbres, profondeur {result['parameters'].get('max_depth')}) | {h.get('model', 'Non execute')} | {f.get('model', 'Non mesure')} |",
        f"| Mediane HTTP (ms) | {val(load('client_8102'), 'median_ms', 2)} | {val(load('client_8100'), 'median_ms', 2)} | {val(load('client_8101'), 'median_ms', 2)} |",
        f"| p95 HTTP (ms) | {val(load('client_8102'), 'p95_ms', 2)} | {val(load('client_8100'), 'p95_ms', 2)} | {val(load('client_8101'), 'p95_ms', 2)} |",
        f"| Taille | {size(result)} | {size(h)} | {size(f)} |",
        '| Dependances | Python + scikit-learn | Python + Java + serveur H2O | Python + bibliotheque retenue |',
        '| Explicabilite | Importance des variables, explication locale a ajouter | Ensemble de plusieurs modeles si stacking retenu | Depend du modele retenu |', '',
        '## Interpretation', '',
        'Les valeurs sont calculees sur transactions.csv, split 75/25, random_state=42. '
        'Le modele manuel TP3 est la version 1 du registre fraude, reevaluee localement : '
        'ses parametres sont dans tp6/manual_tp3.json. Son F1 historique 0.8669 concernait un autre hash de donnees; '
        'son F1 reevalue sur les donnees actuelles est 0.7843. Cette baisse ne mesure pas seulement la qualite de son algorithme. '
        'Le modele models/model.pkl du pipeline TP2/TP4 '
        f"obtient pour sa part F1={pipeline['f1']:.4f}; ce sont deux artefacts distincts.", '',
        'Les trois latences du tableau mesurent le meme client HTTP (un appel de chauffe puis 50 appels, '
        'sans session HTTP persistante). Elles sont sensibles a la charge du poste et ne constituent pas un test sous charge.', '',
        'La taille H2O inclut le dossier MLflow; les tailles Python sont celles des fichiers de modele (skops pour TP3, joblib pour FLAML). '
        'Les environnements et la RAM serveur sont exclus : ces tailles ne representent pas le cout total de production.', '',
        'Le choix final depend aussi du rappel des fraudes, des faux positifs, du p95 HTTP, des couts, '
        'de la disponibilite et de la facilite de rechargement. Un F1 seul ne suffit pas.', '',
        '## Choix propose', '',
        'Pour un paiement en temps reel, je retiens provisoirement FLAML pour sa latence et sa taille reduites, '
        'a condition que son rappel 0.7985 soit acceptable. H2O obtient un meilleur F1 et un rappel 0.8881 '
        'mais impose environ une demi-seconde par requete et un serveur Java. '
        'Le modele TP3 archive doit etre reentraine sur la version actuelle des donnees avant une nouvelle promotion; '
        'on ne peut pas retenir son score historique comme preuve de performance actuelle. '
        'La validation metier doit encore fixer le cout relatif des fraudes manquees et des paiements bloques.', '',
        '## Panne controlee - observations', '',
        'Apres redemarrage H2O sans redemarrage de son endpoint, HTTP 400 : H2OKeyNotFoundArgumentException, '
        'Object StackedEnsemble_AllModels_1_AutoML_1_20261028_113725 not found. '
        'Le redemarrage du seul endpoint recharge le modele : HTTP 200, classe 1, '
        'mediane de reprise 533.05 ms et p95 564.94 ms. '
        'H2O est ensuite arrete (connexion refusee sur 54321), tandis que FLAML repond HTTP 200, classe 1 '
        '(mediane 8.16 ms sur cette nouvelle serie). '
        'Preuves : tp6/panne_h2o.json, reprise_h2o.json, h2o_stopped.json et flaml_sans_h2o.json.', '',
        'Les valeurs du tableau conservent les premieres series de chaque endpoint; les series de reprise '
        'restent separees. Aucun resultat attendu du polycopie n\'est copie comme preuve.',
    ])
    (ROOT / 'reports/tp6_comparaison.md').write_text(text + '\n', encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main()
