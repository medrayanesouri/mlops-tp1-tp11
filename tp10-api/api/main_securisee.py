import os
import secrets
from collections import deque
from threading import Lock
from time import monotonic

from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.security import APIKeyHeader

from api.main import Prediction, Transaction, health, model_info, predict

app = FastAPI(title="API de detection de fraude securisee", version="1.0.0")
cle_api = os.environ["API_KEY"]
entete = APIKeyHeader(name="X-API-Key", auto_error=False)
appels = deque()
verrou = Lock()
LIMITE_PAR_MINUTE = 60


def autoriser(cle: str | None = Security(entete)):
    if cle is None or not secrets.compare_digest(cle.encode(), cle_api.encode()):
        raise HTTPException(401, "Cle API invalide")
    with verrou:
        maintenant = monotonic()
        while appels and maintenant - appels[0] >= 60:
            appels.popleft()
        if len(appels) >= LIMITE_PAR_MINUTE:
            raise HTTPException(429, "Trop de requetes")
        appels.append(maintenant)


app.get("/health")(health)
app.get("/v1/model-info")(model_info)
app.post("/v1/predict", response_model=Prediction, dependencies=[Depends(autoriser)])(predict)
