"""Verify and archive the real TP07 server state after the practical work."""
import datetime
import json
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'reports/tp7'
API = 'http://127.0.0.1:4200/api'
DEPLOYMENT = '9d178e21-293f-4d8a-9666-21e4bdfd841b'


def post(path, body):
    r = requests.post(API + path, json=body, timeout=20)
    r.raise_for_status()
    return r.json()


def save(name, data):
    (EVIDENCE / name).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')


def main():
    params = yaml.safe_load((ROOT / 'params.yaml').read_text(encoding='utf-8'))
    assert params['entrainement'] == {'n_estimators': 300, 'max_depth': 12}
    metrics = json.loads((ROOT / 'reports/metrics.json').read_text())
    assert metrics['f1'] >= params['validation']['seuil_f1']
    runs = post('/flow_runs/filter', {'sort': 'START_TIME_DESC', 'limit': 100})
    save('flow_runs.json', runs)
    named = {r['name']: r for r in runs}
    expected = {'garrulous-dachshund': 'COMPLETED', 'piquant-chipmunk': 'FAILED',
                'quirky-jaybird': 'COMPLETED', 'dashing-swift': 'COMPLETED',
                'gleaming-toucanet': 'COMPLETED'}
    for name, state in expected.items():
        assert named[name]['state_type'] == state, (name, named[name]['state_type'])
    task_runs = post('/task_runs/filter', {'flow_runs': {'id': {'any_': [named[n]['id'] for n in expected]}}, 'limit': 100})
    save('task_runs.json', task_runs)
    failed_tasks = [t for t in task_runs if t['flow_run_id'] == named['piquant-chipmunk']['id']]
    assert any(t['name'].startswith('valider-') and t['state_type'] == 'FAILED' for t in failed_tasks)
    assert not any(t['name'].startswith('notifier-') for t in failed_tasks)
    response = requests.get(API + '/deployments/' + DEPLOYMENT, timeout=10)
    response.raise_for_status()
    deployment = response.json()
    save('deployment.json', deployment)
    schedule = deployment['schedules'][0]
    assert schedule['active'] and schedule['schedule']['cron'] == '0 6 * * 1'
    assert schedule['schedule']['timezone'] == 'Africa/Casablanca'
    r = requests.get('http://127.0.0.1:1880/flows', timeout=10)
    r.raise_for_status()
    flows = r.json()
    flows = flows['flows'] if isinstance(flows, dict) else flows
    switch = next(n for n in flows if n['id'] == 'tp7-switch')
    assert switch['rules'] == [{'t': 'eq', 'v': '1', 'vt': 'num'}, {'t': 'eq', 'v': '0', 'vt': 'num'}]
    assert json.loads((ROOT / 'nodered/flows.json').read_text(encoding='utf-8')) == flows
    alert_path = ROOT / 'reports/alertes.log'
    alerts = alert_path.read_text(encoding='utf-8').splitlines()
    assert len(alerts) >= 3 and all('ECONNREFUSED' in x for x in alerts)
    recovered = json.loads((EVIDENCE / 'recovery_observation.json').read_text())
    assert alert_path.stat().st_size == recovered['alert_log_size'], 'New incidents after recovery'
    since = datetime.datetime.fromisoformat(recovered['observed_at_utc'])
    elapsed = (datetime.datetime.now(datetime.timezone.utc) - since).total_seconds()
    assert elapsed >= 30, 'Observe recovery for at least 30 seconds'
    response = requests.post('http://127.0.0.1:8101/invocations',
          json={'dataframe_records': [{'montant': 8500.0, 'anciennete': 3, 'freq_24h': 9, 'nuit': 1}]}, timeout=10)
    assert response.status_code == 200 and response.json()['predictions'] == [1]
    proof = {'verified_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'runs': {n: {'id': named[n]['id'], 'state': s} for n, s in expected.items()},
             'reference_f1': metrics['f1'], 'rejected_f1': json.loads((EVIDENCE / 'metrics_refus.json').read_text())['f1'],
             'deployment_id': DEPLOYMENT, 'schedule': schedule['schedule'],
             'incident_count': len(alerts), 'recovery_without_new_incidents_seconds': round(elapsed, 1),
             'endpoint_status': response.status_code, 'prediction': response.json(), 'node_count': len(flows)}
    save('verification.json', proof)
    print(json.dumps(proof, indent=2))


if __name__ == '__main__':
    main()
