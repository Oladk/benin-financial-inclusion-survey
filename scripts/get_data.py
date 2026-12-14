"""Télécharge les fichiers publics d'Afrobaromètre dans data/raw/ (sans inscription).

Les fichiers ne sont jamais modifiés : chaque empreinte SHA-256 est vérifiée.
Si Afrobaromètre publie une nouvelle version, l'empreinte change et le script s'arrête :
il faut alors relire les étiquettes avant de mettre à jour l'empreinte.
"""
import hashlib
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
BASE = "https://www.afrobarometer.org/wp-content/uploads/"

FILES = {
    # Enquête Bénin 2024 (série 10) : la base principale
    "ben_r10_2024.sav": (BASE + "2025/03/BEN_R10.Data_28Apr24.wtd_.final_.release_updated.13Feb25.sav",
                         "1cd5d78099f67a682c3b0e450105a02c4dac995241ca9a14dc05a7f41f59566c"),
    # Enquête Bénin 2022 (série 9) : pour l'évolution du compte bancaire et du téléphone
    "ben_r9_2022.sav": (BASE + "2023/06/afrobarometer_release-dataset_ben_r9_fr_2023-03-01.sav",
                        "eea329a8f092e062bfda72dcb5f255676f1e77ed34a1da3ea0c1f859ebdb5c73"),
    # Questionnaire 2024 en français : formulation exacte des questions
    "ben_r10_questionnaire.pdf": (BASE + "2025/12/BEN_R10_questionnaire_26Jan24FINAL.pdf",
                                  "1ade283432b375f506c7c63a3da2d7fc1236d46a93b0f16b20b38d09be33b00a"),
    # Résumé officiel des résultats 2024 : sert à vérifier nos pourcentages pondérés
    "ben_r10_resume_resultats.pdf": (BASE + "2024/08/Resume-des-resultats-Benin-Afrobarometer-R10-29Juin24-rev-1nov25.pdf",
                                     "b9b181cc3da6dc5357be69c13894b88505a26fa2fa3aeeb1f0bba0b7218878a2"),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, (url, expected) in FILES.items():
        target = RAW / name
        if not target.exists():
            print("Téléchargement :", name)
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (survey-analysis script)"})
            with urllib.request.urlopen(req, timeout=120) as r, open(target, "wb") as out:
                out.write(r.read())
        got = sha256(target)
        if got != expected:
            raise SystemExit(f"Empreinte inattendue pour {name} : {got}")
        print("OK", name)


if __name__ == "__main__":
    main()
