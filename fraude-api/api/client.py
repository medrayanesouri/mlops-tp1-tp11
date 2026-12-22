import json
import sys
import time
from collections import Counter
from urllib.error import URLError
from urllib.request import Request, urlopen

nombre = int(sys.argv[1]) if len(sys.argv) > 1 else 10
transaction = {
    "montant": 1800.0,
    "anciennete": 30,
    "freq_24h": 4,
    "nuit": 1,
}
reponses = Counter()
erreurs = 0

for numero in range(1, nombre + 1):
    requete = Request(
        "http://fraude-api/predict",
        data=json.dumps(transaction).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(requete, timeout=5) as reponse:
            resultat = json.load(reponse)
        hote = resultat["hote"]
        reponses[hote] += 1
        print(f"{numero}: hote={hote} version={resultat['version']}", flush=True)
    except (URLError, TimeoutError) as erreur:
        erreurs += 1
        print(f"{numero}: erreur={erreur}", flush=True)

    if numero < nombre:
        time.sleep(1)

print("Reponses par pod:", dict(reponses))
print("Erreurs:", erreurs)
