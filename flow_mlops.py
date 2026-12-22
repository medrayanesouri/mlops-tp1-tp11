"""TP07: observe the existing DVC pipeline with Prefect."""
import json
import math
import subprocess
import sys
from pathlib import Path

import yaml
from prefect import flow, task, get_run_logger
from prefect.runtime import flow_run

ROOT = Path(__file__).resolve().parent


@task(retries=2, retry_delay_seconds=10)
def rejouer_pipeline():
    result = subprocess.run([sys.executable, '-m', 'dvc', 'repro'], cwd=ROOT,
                            capture_output=True, text=True, encoding='utf-8', errors='replace')
    folder = ROOT / 'reports' / 'tp7'
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f'dvc_{flow_run.id}.log').write_text(result.stdout + '\n' + result.stderr, encoding='utf-8')
    get_run_logger().info(result.stdout[-2000:])
    if result.returncode:
        raise RuntimeError(result.stderr[-1500:] or result.stdout[-1500:])
    return 'pipeline rejoue'


@task
def lire_metriques():
    return json.loads((ROOT / 'reports/metrics.json').read_text(encoding='utf-8'))


@task
def valider(mets):
    seuil = yaml.safe_load((ROOT / 'params.yaml').read_text(encoding='utf-8'))['validation']['seuil_f1']
    if not math.isfinite(mets['f1']) or mets['f1'] < seuil:
        raise ValueError(f"F1 {mets['f1']} < seuil {seuil} : modele refuse")
    get_run_logger().info('F1 %s >= %s : modele accepte', mets['f1'], seuil)
    return True


@task
def notifier(mets):
    # Educational notification in logs, as requested; no external message sent.
    get_run_logger().info('NOTIFICATION equipe : nouveau modele F1=%s', mets['f1'])


@flow(name='reentrainement-fraude', log_prints=True)
def reentrainement():
    rejouer_pipeline()
    mets = lire_metriques()
    valider(mets)
    notifier(mets)
    return mets


if __name__ == '__main__':
    reentrainement()
