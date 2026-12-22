"""TP06: deterministic trial budget, registration and production alias."""
import time
import joblib
import mlflow
import mlflow.sklearn
from flaml import AutoML
from sklearn.metrics import f1_score, precision_score, recall_score
from tp6_common import ROOT, tracking, split, save, promote


def main():
    tr, te = split()
    Xtr, ytr = tr.drop(columns='fraude'), tr['fraude']
    Xte, yte = te.drop(columns='fraude'), te['fraude']
    a = AutoML()
    start = time.perf_counter()
    a.fit(Xtr, ytr, task='classification', metric='f1', time_budget=-1,
          max_iter=25, seed=42, verbose=0, n_jobs=1)
    seconds = time.perf_counter() - start
    model = a.model.estimator
    # Check that serving the underlying estimator preserves AutoML predictions.
    pred = model.predict(Xte)
    assert (pred == a.predict(Xte)).all(), 'Preprocessing differs; log the AutoML wrapper instead.'
    path = ROOT / 'models/model_flaml.pkl'
    path.parent.mkdir(exist_ok=True)
    joblib.dump(model, path)
    metrics = {'f1': f1_score(yte, pred), 'precision': precision_score(yte, pred),
               'recall': recall_score(yte, pred), 'training_seconds': seconds}
    tracking()
    with mlflow.start_run(run_name='flaml-25-essais'):
        mlflow.log_params({'outil': 'flaml', 'max_iter': 25, 'seed': 42,
                           'modele': a.best_estimator, 'n_jobs': 1})
        mlflow.log_metrics(metrics)
        info = mlflow.sklearn.log_model(model, name='model', input_example=Xte.head(3),
                   serialization_format='cloudpickle', registered_model_name='fraude-flaml')
        version = promote(info, 'fraude-flaml')
        result = dict(metrics, model=a.best_estimator, config=a.best_config,
                      size_bytes=path.stat().st_size, version=version, model_uri=info.model_uri)
        save('flaml', result)
        print(result)


if __name__ == '__main__':
    main()
