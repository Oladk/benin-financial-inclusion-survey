"""Chiffres de l'autre enquête : Banque mondiale, Global Findex, lus dans l'API publique. Écrit tables/08_findex.csv."""
import json
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MESURES = {"account": "Au moins un compte (banque, microfinance ou mobile money)",
           "fiaccount": "Compte dans une banque ou une institution semblable (microfinance comprise)",
           "mobileaccount": "Compte mobile money utilisé dans l'année"}
GROUPES = {"": "Ensemble", ".1": "Femmes", ".2": "Hommes"}

lignes = []
for code, mesure in MESURES.items():
    for suffixe, groupe in GROUPES.items():
        indicateur = f"{code}.t.d{suffixe}"
        url = f"https://api.worldbank.org/v2/country/BEN/indicator/{indicateur}?format=json&source=28&per_page=60"
        with urllib.request.urlopen(url, timeout=60) as r:
            valeurs = json.load(r)[1]
        lignes += [{"mesure": mesure, "groupe": groupe, "annee": int(v["date"]), "pct": round(v["value"], 1), "indicateur": indicateur}
                   for v in valeurs if v["value"] is not None]

t = pd.DataFrame(lignes).sort_values(["mesure", "groupe", "annee"])
t.to_csv(ROOT / "tables" / "08_findex.csv", index=False)
print(t[t.annee == 2024].to_string(index=False))
