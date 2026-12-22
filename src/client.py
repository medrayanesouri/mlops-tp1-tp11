"""Measure successful HTTP inference calls; save failures without timing them."""
import argparse
import math
import statistics
import time
import requests
from tp6_common import save


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('port', type=int, nargs='?', default=8100)
    parser.add_argument('--label', default=None)
    args = parser.parse_args()
    url = f'http://127.0.0.1:{args.port}/invocations'
    body = {'dataframe_records': [{'montant': 8500.0, 'anciennete': 3, 'freq_24h': 9, 'nuit': 1}]}
    label = args.label or f'client_{args.port}'
    response = requests.post(url, json=body, timeout=30)
    print('reponse :', response.status_code, response.text)
    if not response.ok:
        save(label, {'status': response.status_code, 'error': response.text})
        response.raise_for_status()
    latencies = []
    for _ in range(50):
        start = time.perf_counter()
        r = requests.post(url, json=body, timeout=30)
        r.raise_for_status()
        latencies.append((time.perf_counter() - start) * 1000)
    latencies.sort()
    result = {'status': response.status_code, 'response': response.json(), 'calls': 50,
              'median_ms': statistics.median(latencies),
              'p95_ms': latencies[math.ceil(.95 * len(latencies)) - 1], 'latencies_ms': latencies}
    save(label, result)
    print('mediane', round(result['median_ms'], 2), 'ms; p95', round(result['p95_ms'], 2), 'ms')


if __name__ == '__main__':
    main()
