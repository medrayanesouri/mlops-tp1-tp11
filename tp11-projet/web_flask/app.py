import joblib
import pandas as pd
from pathlib import Path
from flask import Flask, render_template, request

app = Flask(__name__)
modele = joblib.load(Path(__file__).resolve().parents[1] / "api/models/model.pkl")
CHAMPS = ["montant", "anciennete", "freq_24h", "nuit"]
BORNES = {"montant": (0.01, 1_000_000), "anciennete": (0, 600),    # memes bornes que l'API
          "freq_24h": (0, 500), "nuit": (0, 1)}


@app.route("/", methods=["GET", "POST"])
def verifier():
    resultat = erreur = None
    if request.method == "POST":                      # le formulaire vient d'etre envoye


        try:
            donnees = {c: float(request.form[c]) for c in CHAMPS}
        except (ValueError, KeyError):
            erreur = "Tous les champs doivent etre des nombres."
        else:
            hors = [c for c, (mini, maxi) in BORNES.items() if not mini <= donnees[c] <= maxi]
            hors += [c for c in CHAMPS[1:] if c not in hors and not donnees[c].is_integer()]
            if hors:
                erreur = "Valeur hors bornes : " + ", ".join(hors)
            else:
                p = float(modele.predict_proba(pd.DataFrame([donnees]))[0, 1])
                resultat = {"fraude": p > 0.5, "probabilite": round(p, 4)}
    return render_template("verifier.html", resultat=resultat, erreur=erreur, valeurs=request.form)
