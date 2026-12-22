"""TP06: H2O must already be running on port 54321."""
import h2o
import os
import mlflow
import mlflow.h2o
from h2o.automl import H2OAutoML
from sklearn.metrics import f1_score, precision_score, recall_score
from tp6_common import REPORT, tracking, split, save, promote


def main():
    url = os.environ.get('H2O_URL', 'http://127.0.0.1:54321')
    h2o.connect(url=url)
    tr, te = split()
    htr = h2o.H2OFrame(tr, destination_frame='fraude_train')
    hte = h2o.H2OFrame(te, destination_frame='fraude_test')
    for frame in (htr, hte):
        frame['fraude'] = frame['fraude'].asfactor()
    aml = H2OAutoML(max_models=10, seed=42, exclude_algos=['DeepLearning'], sort_metric='AUC')
    aml.train(y='fraude', training_frame=htr)
    lb = aml.leaderboard.as_data_frame()
    lb.to_csv(REPORT / 'h2o_leaderboard.csv', index=False)
    aml.event_log.as_data_frame().to_csv(REPORT / 'h2o_event_log.csv', index=False)
    simple = next(h2o.get_model(mid) for mid in lb.model_id if not mid.startswith('StackedEnsemble'))
    importance = simple.varimp(use_pandas=True)
    if importance is not None:
        importance.to_csv(REPORT / 'h2o_importances.csv', index=False)
    (REPORT / 'h2o_simple_model.txt').write_text(str(simple), encoding='utf-8')
    pred = aml.leader.predict(hte).as_data_frame()['predict'].astype(int)
    metrics = {'f1': f1_score(te.fraude, pred), 'precision': precision_score(te.fraude, pred),
               'recall': recall_score(te.fraude, pred)}
    tracking()
    with mlflow.start_run(run_name='h2o-automl-10-modeles'):
        mlflow.log_params({'outil': 'h2o', 'max_models': 10, 'seed': 42,
                           'modele': aml.leader.model_id, 'h2o_version': h2o.__version__})
        mlflow.log_metrics(metrics)
        info = mlflow.h2o.log_model(aml.leader, name='model', settings={'init': {'url': url}},
                    input_example=te.drop(columns='fraude').head(3), registered_model_name='fraude-h2o')
        version = promote(info, 'fraude-h2o')
        local = mlflow.artifacts.download_artifacts(artifact_uri=info.model_uri)
        from pathlib import Path
        size = sum(p.stat().st_size for p in Path(local).rglob('*') if p.is_file())
        save('h2o', dict(metrics, project=aml.project_name, model=aml.leader.model_id,
                        simple_model=simple.model_id, version=version, size_bytes=size, model_uri=info.model_uri))
    print('projet AutoML :', aml.project_name)
    print(lb.to_string(index=False))
    print(metrics)


if __name__ == '__main__':
    main()
