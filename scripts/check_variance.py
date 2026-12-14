"""Contrôle indépendant des erreurs types : compare survey.py à la bibliothèque samplics.

samplics n'est plus maintenue ; elle sert ici seulement de second avis et n'est pas utilisée
par l'analyse. Sortie : tables/00b_verification_variance.csv.
"""
from pathlib import Path

import pandas as pd
from samplics.estimation import TaylorEstimator
from samplics.utils.types import PopParam

from survey import proportion

ROOT = Path(__file__).resolve().parents[1]


def main():
    d = pd.read_csv(ROOT / "data/clean/ben_2024.csv")
    rows = []
    for y in ["mm", "bank", "phone", "aucun"]:
        for dom in [None, "sexe", "milieu"]:
            est = TaylorEstimator(PopParam.mean)
            kwargs = dict(y=d[y], samp_weight=d.w, stratum=d.stratum, psu=d.psu, remove_nan=True)
            if dom:
                kwargs["domain"] = d[dom]
            est.estimate(**kwargs)
            groups = [None] if dom is None else sorted(d[dom].unique())
            for g in groups:
                ours = proportion(d, y, None if g is None else d[dom] == g)
                p_ref = float(est.point_est if g is None else est.point_est[g])
                se_ref = float(est.stderror if g is None else est.stderror[g])
                rows.append({"indicateur": y, "groupe": g or "Ensemble", "p": ours["p"], "se": ours["se"],
                             "p_samplics": p_ref, "se_samplics": se_ref,
                             "ecart_max": max(abs(ours["p"] - p_ref), abs(ours["se"] - se_ref))})
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "tables/00b_verification_variance.csv", index=False, encoding="utf-8")
    print(out.round(5).to_string(index=False))
    if out.ecart_max.max() > 1e-6:
        raise SystemExit("Les erreurs types diffèrent de samplics.")
    print("Erreurs types identiques à samplics (écart maximal", f"{out.ecart_max.max():.1e})")


if __name__ == "__main__":
    main()
