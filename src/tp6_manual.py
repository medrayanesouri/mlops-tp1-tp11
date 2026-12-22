"""Re-evaluate the actual TP3 model version, without replacing models/model.pkl."""
import mlflow
import mlflow.sklearn
from pathlib import Path
from sklearn.metrics import f1_score, precision_score, recall_score
from tp6_common import split, save


def main():
    mlflow.set_tracking_uri('http://127.0.0.1:5000')
    client = mlflow.MlflowClient()
    version = client.get_model_version('fraude', '1')
    model = mlflow.sklearn.load_model('models:/fraude/1')
    _, te = split()
    pred = model.predict(te.drop(columns='fraude'))
    local = Path(mlflow.artifacts.download_artifacts(artifact_uri=version.source))
    files = [p for p in local.rglob('*') if p.suffix in ('.pkl', '.skops')]
    run = client.get_run(version.run_id)
    save('manual_tp3', {'f1': f1_score(te.fraude, pred),
                       'precision': precision_score(te.fraude, pred),
                       'recall': recall_score(te.fraude, pred),
                       'model': type(model).__name__, 'parameters': model.get_params(),
                       'size_bytes': sum(p.stat().st_size for p in files),
                       'version': '1', 'registered_model': 'fraude', 'run_id': version.run_id,
                       'historical_metrics': run.data.metrics,
                       'training_data_sha256': run.data.tags.get('jeu_de_donnees')})


if __name__ == '__main__':
    main()
