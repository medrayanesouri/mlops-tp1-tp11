import concurrent.futures
import statistics
import sys
import time

import requests

url = sys.argv[1]
nombre, clients = map(int, sys.argv[2:4])
transaction = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}


def mesurer(_):
    debut = time.perf_counter()
    response = requests.post(url, json=transaction, timeout=30)
    response.raise_for_status()
    return (time.perf_counter() - debut) * 1000


debut = time.perf_counter()
with concurrent.futures.ThreadPoolExecutor(max_workers=clients) as pool:
    latences = sorted(pool.map(mesurer, range(nombre)))
duree = time.perf_counter() - debut
p95 = latences[min(int(0.95 * nombre), nombre - 1)]
print(f"{nombre} requetes, {clients} clients : {nombre / duree:.1f} req/s, "
      f"mediane {statistics.median(latences):.1f} ms, p95 {p95:.1f} ms")
