"""Client du TP : python appel.py POST http://localhost:8000/v1/predict --cle ..."""
import argparse
import json
import requests

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('methode', choices=['GET', 'POST'])
parser.add_argument('url')
parser.add_argument('--cle')
args = parser.parse_args()
kwargs = {'timeout': 10, 'headers': {'X-API-Key': args.cle} if args.cle else {}}
if args.methode == 'POST':
    kwargs['json'] = {'montant': 1800, 'anciennete': 30, 'freq_24h': 4, 'nuit': 1}
response = requests.request(args.methode, args.url, **kwargs)
print(response.status_code, response.reason)
print(json.dumps(response.json(), ensure_ascii=False))
