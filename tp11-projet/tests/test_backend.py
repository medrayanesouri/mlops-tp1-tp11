import importlib.util
import os
from pathlib import Path
import sys
from fastapi.testclient import TestClient
import pytest

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('API_KEY', 'cle-app-mobile-tp11')
os.environ['ORIGINES_WEB'] = 'http://localhost:8081,http://localhost:8082'
sys.path.insert(0, str(ROOT / 'api'))
from api import main
BENALI = dict(montant=1800, anciennete=30, freq_24h=4, nuit=1)
HEADERS = {'X-API-Key': os.environ['API_KEY']}
client = TestClient(main.app)

@pytest.fixture(autouse=True)
def clear_rate():
    main.appels.clear()

def test_health_and_prediction():
    assert client.get('/health').json()['modele_charge']
    result = client.post('/v1/predict', json=BENALI, headers=HEADERS).json()
    assert result['fraude'] is True
    assert result['probabilite'] == 0.6738
    assert len(result['id_requete']) == 8

@pytest.mark.xfail(reason='Modele TP10 local different du modele du sujet', strict=True)
def test_reference_professeur():
    assert client.post('/v1/predict', json=BENALI, headers=HEADERS).json()['probabilite'] == 0.8899

@pytest.mark.parametrize('body', [{**BENALI, 'montant': -5}, {**BENALI, 'nuit': 2},
    {**BENALI, 'anciennete': 601}, {**BENALI, 'freq_24h': 1.5}, {**BENALI, 'inconnu': 1}])
def test_invalid(body):
    assert client.post('/v1/predict', json=body, headers=HEADERS).status_code == 422

def test_auth_and_rate_limit(monkeypatch):
    assert client.post('/v1/predict', json=BENALI).status_code == 401
    monkeypatch.setattr(main, 'LIMITE', 1)
    assert client.post('/v1/predict', json=BENALI, headers=HEADERS).status_code == 200
    assert client.post('/v1/predict', json=BENALI, headers=HEADERS).status_code == 429

@pytest.mark.parametrize('port,expected', [(8081,200),(8082,200),(9999,400)])
def test_cors(port,expected):
    origin = f'http://localhost:{port}'
    response = client.options('/v1/predict', headers={'Origin': origin,
        'Access-Control-Request-Method': 'POST', 'Access-Control-Request-Headers': 'content-type,x-api-key'})
    assert response.status_code == expected

@pytest.mark.parametrize('version', ['app', 'app_v1'])
def test_flask(version):
    spec = importlib.util.spec_from_file_location(version, ROOT / 'web_flask' / f'{version}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.app.template_folder = str(ROOT / 'web_flask/templates')
    with module.app.test_client() as web:
        assert b'0.6738' in web.post('/', data=BENALI).data
        result = web.post('/', data={**BENALI, 'montant': -5}).data
        assert (b'Valeur hors bornes' in result) == (version == 'app')
        assert b'Tous les champs' in web.post('/', data={**BENALI, 'montant':'abc'}).data
