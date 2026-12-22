"""Shared paths, split and evidence for TP06; earlier TP outputs stay intact."""
import hashlib
import json
import os
from pathlib import Path

import mlflow
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'reports' / 'tp6'
REPORT.mkdir(parents=True, exist_ok=True)


def split():
    return train_test_split(pd.read_csv(ROOT / 'data/transactions.csv'),
                            test_size=0.25, random_state=42)


def tracking():
    mlflow.set_tracking_uri(os.environ.get('MLFLOW_TRACKING_URI', 'http://127.0.0.1:5000'))
    mlflow.set_experiment('tp6-automl-deploiement')


def save(name, value):
    (REPORT / (name + '.json')).write_text(json.dumps(value, indent=2, default=str), encoding='utf-8')


def promote(info, name):
    mlflow.set_tag('data_sha256', hashlib.sha256(
        (ROOT / 'data/transactions.csv').read_bytes()).hexdigest())
    client = mlflow.MlflowClient()
    # Promote this run's version, not a potentially unrelated concurrent run.
    version = info.registered_model_version
    client.set_registered_model_alias(name, 'production', str(version))
    return version
