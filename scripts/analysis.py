"""Analyse : qui a un compte (banque, mobile money) au Bénin en 2024, qui n'en a pas, et pourquoi.

Entrée : data/clean/ben_2024.csv et ben_2022.csv (prepare.py).
Sorties : tables/*.csv (lues par le rapport, le support et la note) et figures/*.png.
Toutes les estimations sont pondérées et leurs intervalles respectent le plan de sondage.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from survey import average_effect, difference, difference_two_surveys, proportion

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "tables"

INDICATEURS = {
    "phone": "Téléphone portable personnel",
    "mm": "Compte mobile money personnel",
    "bank": "Compte bancaire personnel",
    "au_moins_un": "Au moins un des deux comptes",
    "les_deux": "Les deux comptes",
    "mm_seul": "Mobile money sans compte bancaire",
    "aucun": "Ni banque ni mobile money à son nom",
    "internet_tel": "Internet sur son propre téléphone",
    "mm_menage": "Mobile money à soi ou dans le ménage",
    "bank_menage": "Compte bancaire à soi ou dans le ménage",
}
GROUPES = ["sexe", "milieu", "age_groupe", "instruction", "activite", "region", "banque_dans_zd", "manque_argent"]
ORDRE = {
    "sexe": ["Homme", "Femme"], "milieu": ["Urbain", "Rural"],
    "age_groupe": ["18-24 ans", "25-34 ans", "35-49 ans", "50 ans et plus"],
    "instruction": ["Aucune", "Primaire", "Secondaire", "Supérieur"],
    "activite": ["Agriculture, pêche", "Commerce", "Ouvrier, artisan", "Salarié qualifié ou cadre", "Sans emploi, élève ou au foyer"],
    "banque_dans_zd": ["Oui", "Non"], "manque_argent": [0.0, 1.0],
}
NORD = ["Alibori", "Atacora", "Borgou", "Donga"]
COVARIABLES = ["sexe", "milieu", "age_groupe", "instruction", "activite", "manque_argent", "region"]


def row(ind, groupe, modalite, r):
    return {"indicateur": ind, "libelle": INDICATEURS.get(ind, ind), "groupe": groupe, "modalite": modalite,
            "p": r["p"], "ic_bas": r["ic_bas"], "ic_haut": r["ic_haut"], "se": r["se"], "n": r["n"], "deff": r["deff"]}


def main():
    d = pd.read_csv(ROOT / "data/clean/ben_2024.csv")
    d22 = pd.read_csv(ROOT / "data/clean/ben_2022.csv")
    for x in (d, d22):
        x["manque_argent_txt"] = x["manque_argent"].map({0.0: "Rarement ou jamais", 1.0: "Souvent ou toujours"})

    # 1. Niveaux nationaux 2024
    lv = [row(k, "Ensemble", "Ensemble", proportion(d, k)) for k in INDICATEURS]
    pd.DataFrame(lv).to_csv(TABLES / "01_niveaux_2024.csv", index=False, encoding="utf-8")

    # 2. Par groupe (domaines), 2024
    rows = []
    for k in ["mm", "bank", "phone", "aucun", "au_moins_un", "mm_menage"]:
        for g in GROUPES:
            mods = ORDRE.get(g, sorted(d[g].dropna().unique()))
            for m in mods:
                label = {0.0: "Rarement ou jamais", 1.0: "Souvent ou toujours"}.get(m, m) if g == "manque_argent" else m
                rows.append(row(k, g, label, proportion(d, k, d[g] == m)))
        for s in ["Homme", "Femme"]:
            for m in ["Urbain", "Rural"]:
                rows.append(row(k, "sexe_milieu", f"{s}, {m.lower()}", proportion(d, k, (d.sexe == s) & (d.milieu == m))))
    grp = pd.DataFrame(rows)
    grp.to_csv(TABLES / "02_groupes_2024.csv", index=False, encoding="utf-8")

    # 2b. Chaque département comparé au reste du pays (ni banque ni mobile money), écart linéarisé
    dep = []
    for r in sorted(d.region.dropna().unique()):
        x = difference(d, "aucun", d.region == r, d.region != r)
        # Peu de villages par département : loi de Student, avec (villages - strates) degrés de liberté
        ici = d[d.region == r]
        ddl = ici.psu.nunique() - ici.stratum.nunique()
        dep.append({"departement": r, "p": proportion(d, "aucun", d.region == r)["p"], **x, "villages": ici.psu.nunique(),
                    "p_valeur": 2 * stats.t.sf(abs(x["diff"]) / x["se"], ddl)})
    # Douze comparaisons : la correction de Holm évite de prendre un hasard pour un écart sûr
    dep = pd.DataFrame(dep)
    dep["p_holm"] = multipletests(dep.p_valeur, method="holm")[1]
    dep["significatif"] = dep.p_holm < 0.05
    dep.to_csv(TABLES / "02b_departements_contre_reste.csv", index=False, encoding="utf-8")

    # 2c. Les quatre départements du nord réunis (groupe formé après lecture des résultats, à dire partout)
    nord = d.region.isin(NORD)
    ens = [{"groupe": "Nord", **proportion(d, "aucun", nord)}, {"groupe": "Reste du pays", **proportion(d, "aucun", ~nord)}]
    pd.DataFrame(ens).to_csv(TABLES / "02c_nord_contre_reste.csv", index=False, encoding="utf-8")

    # 2d. Qui sont les adultes qui n'ont ni banque ni mobile money (répartition, en % de ce groupe)
    sans = d.aucun == 1
    profil = {"Femmes": d.sexe == "Femme", "Sans téléphone à leur nom": d.phone == 0,
              "Jamais allés à l'école": d.instruction == "Aucune", "Dans le nord": nord}
    qui = pd.DataFrame([{"profil": k, "part_des_sans_compte": d.w[v & sans].sum() / d.w[sans].sum(),
                         "part_des_adultes": d.w[v].sum() / d.w.sum()} for k, v in profil.items()])
    qui.to_csv(TABLES / "02d_profil_sans_compte.csv", index=False, encoding="utf-8")
    qui = qui.set_index("profil")

    # 3. Écarts entre groupes (linéarisés), 2024
    pairs = [("sexe", "Femme", "Homme"), ("milieu", "Rural", "Urbain"), ("instruction", "Aucune", "Supérieur"),
             ("instruction", "Aucune", "Secondaire"), ("age_groupe", "18-24 ans", "25-34 ans"),
             ("banque_dans_zd", "Non", "Oui"), ("manque_argent", 1.0, 0.0)]
    ec = []
    for k in ["mm", "bank", "phone", "aucun", "mm_menage"]:
        for g, a, b in pairs:
            r = difference(d, k, d[g] == a, d[g] == b)
            ec.append({"indicateur": k, "groupe": g, "a": a, "b": b, **r})
    pd.DataFrame(ec).to_csv(TABLES / "03_ecarts_2024.csv", index=False, encoding="utf-8")

    # 4. Pourquoi les femmes ont moins souvent mobile money : le téléphone d'abord ?
    dec = []
    owners = d.phone == 1
    for s in ["Homme", "Femme"]:
        sx = d.sexe == s
        dec.append({"sexe": s, "mesure": "Téléphone personnel", **proportion(d, "phone", sx)})
        dec.append({"sexe": s, "mesure": "Mobile money, parmi celles et ceux qui ont un téléphone", **proportion(d, "mm", sx & owners)})
        dec.append({"sexe": s, "mesure": "Mobile money, parmi celles et ceux sans téléphone", **proportion(d, "mm", sx & ~owners)})
        dec.append({"sexe": s, "mesure": "Mobile money d'un autre membre du ménage seulement",
                    **proportion(d.assign(autre=(d.mm_menage == 1) & (d.mm == 0)).assign(autre=lambda x: x.autre.astype(float)), "autre", sx)})
    dec = pd.DataFrame(dec)
    gap_owners = difference(d, "mm", (d.sexe == "Femme") & owners, (d.sexe == "Homme") & owners)
    gap_all = difference(d, "mm", d.sexe == "Femme", d.sexe == "Homme")
    dec.to_csv(TABLES / "04_genre_telephone_mobile_money.csv", index=False, encoding="utf-8")
    pd.DataFrame([{"mesure": "Écart femmes - hommes, tous les adultes", **gap_all},
                  {"mesure": "Écart femmes - hommes, parmi les détenteurs de téléphone", **gap_owners}]).to_csv(
        TABLES / "04b_ecart_genre_avec_sans_telephone.csv", index=False, encoding="utf-8")

    # 5. À profil égal : effets moyens tirés d'une régression logistique pondérée (jackknife par grappe)
    eff = []
    specs = [
        ("mm", "sexe", "Homme", "Femme", COVARIABLES),
        ("mm", "sexe", "Homme", "Femme", COVARIABLES + ["phone"]),
        ("bank", "sexe", "Homme", "Femme", COVARIABLES),
        ("mm", "milieu", "Urbain", "Rural", COVARIABLES),
        ("bank", "milieu", "Urbain", "Rural", COVARIABLES),
        ("mm", "instruction", "Supérieur", "Aucune", COVARIABLES),
        ("bank", "instruction", "Supérieur", "Aucune", COVARIABLES),
        ("bank", "banque_dans_zd", "Oui", "Non", COVARIABLES + ["banque_dans_zd"]),
        ("mm", "manque_argent", 0.0, 1.0, COVARIABLES),
        ("bank", "manque_argent", 0.0, 1.0, COVARIABLES),
    ]
    for y, target, ref, alt, cols in specs:
        dd = d.dropna(subset=[c for c in cols if c != "phone"]).copy()
        for c in cols:
            if c not in ("phone",):
                dd[c] = dd[c].astype(str)
        r = average_effect(dd, y, cols, target, str(ref), str(alt))
        brut = difference(d, y, d[target] == alt, d[target] == ref)
        eff.append({"indicateur": y, "variable": target, "reference": ref, "comparee": alt,
                    "controle_telephone": "phone" in cols, "ecart_brut": brut["diff"],
                    "ecart_brut_ic_bas": brut["ic_bas"], "ecart_brut_ic_haut": brut["ic_haut"],
                    "effet_profil_egal": r["effet"], "ic_bas": r["ic_bas"], "ic_haut": r["ic_haut"],
                    "significatif": r["significatif"], "n": r["n"], "replications": r["replications"]})
        print("effet", y, target, alt, round(brut["diff"], 3), "->", round(r["effet"], 3), "±", round(1.96 * r["se"], 3))
    pd.DataFrame(eff).to_csv(TABLES / "05_effets_profil_egal.csv", index=False, encoding="utf-8")

    # 6. Évolution 2022 -> 2024 (compte bancaire et téléphone ; mobile money n'était pas demandé en 2022)
    evo = []
    for k in ["bank", "phone"]:
        for g, m in [("Ensemble", None), ("sexe", "Homme"), ("sexe", "Femme"), ("milieu", "Urbain"), ("milieu", "Rural")]:
            a = proportion(d, k, None if m is None else d[g] == m)
            b = proportion(d22, k, None if m is None else d22[g] == m)
            r = difference_two_surveys(a, b)
            evo.append({"indicateur": k, "groupe": g, "modalite": m or "Ensemble", "p_2022": b["p"], "p_2024": a["p"],
                        "ic_2022": f"{b['ic_bas']:.3f}-{b['ic_haut']:.3f}", "ic_2024": f"{a['ic_bas']:.3f}-{a['ic_haut']:.3f}", **r})
    pd.DataFrame(evo).to_csv(TABLES / "06_evolution_2022_2024.csv", index=False, encoding="utf-8")

    # 7. Sensibilité : règle « ne sait pas », choix du poids, absence de poids
    sens = []
    base = proportion(d, "bank")
    sens.append({"variante": "Référence (poids withinwt_hh, « ne sait pas » = non)", "indicateur": "bank", "p": base["p"]})
    sub = d[~d.bank_raw.isin([8, 9])]
    sens.append({"variante": "Sans les « ne sait pas » et refus", "indicateur": "bank", "p": np.average(sub.bank, weights=sub.w)})
    for k in ["bank", "mm", "aucun"]:
        sens.append({"variante": "Poids de ZD (withinwt_ea)", "indicateur": k, "p": np.average(d[k], weights=d.w_zd)})
        sens.append({"variante": "Sans pondération", "indicateur": k, "p": d[k].mean()})
        if k != "bank":
            sens.append({"variante": "Référence (poids withinwt_hh, « ne sait pas » = non)", "indicateur": k, "p": proportion(d, k)["p"]})
    pd.DataFrame(sens).to_csv(TABLES / "07_sensibilite.csv", index=False, encoding="utf-8")

    # 8. Chiffres clés (une ligne par chiffre, lus par les livrables)
    lvl = pd.DataFrame(lv).set_index("indicateur")
    g = grp.set_index(["indicateur", "groupe", "modalite"])
    e = pd.DataFrame(eff)
    dec_i = dec.set_index(["sexe", "mesure"])
    ev = pd.DataFrame(evo).set_index(["indicateur", "modalite"])
    kf = {
        "n": len(d), "n_grappes": d.psu.nunique(), "n_strates": d.stratum.nunique(),
        "terrain_debut": d.date_entretien.min(), "terrain_fin": d.date_entretien.max(),
        "terrain_debut_2022": d22.date_entretien.min(), "terrain_fin_2022": d22.date_entretien.max(),
        "mm": lvl.loc["mm", "p"], "mm_bas": lvl.loc["mm", "ic_bas"], "mm_haut": lvl.loc["mm", "ic_haut"],
        "bank": lvl.loc["bank", "p"], "bank_bas": lvl.loc["bank", "ic_bas"], "bank_haut": lvl.loc["bank", "ic_haut"],
        "phone": lvl.loc["phone", "p"], "aucun": lvl.loc["aucun", "p"], "aucun_bas": lvl.loc["aucun", "ic_bas"],
        "aucun_haut": lvl.loc["aucun", "ic_haut"], "mm_seul": lvl.loc["mm_seul", "p"], "les_deux": lvl.loc["les_deux", "p"],
        "deff_mm": lvl.loc["mm", "deff"], "deff_bank": lvl.loc["bank", "deff"],
        "mm_h": g.loc[("mm", "sexe", "Homme"), "p"], "mm_f": g.loc[("mm", "sexe", "Femme"), "p"],
        "bank_h": g.loc[("bank", "sexe", "Homme"), "p"], "bank_f": g.loc[("bank", "sexe", "Femme"), "p"],
        "phone_h": g.loc[("phone", "sexe", "Homme"), "p"], "phone_f": g.loc[("phone", "sexe", "Femme"), "p"],
        "aucun_h": g.loc[("aucun", "sexe", "Homme"), "p"], "aucun_f": g.loc[("aucun", "sexe", "Femme"), "p"],
        "aucun_rural_f": g.loc[("aucun", "sexe_milieu", "Femme, rural"), "p"],
        "aucun_urbain_h": g.loc[("aucun", "sexe_milieu", "Homme, urbain"), "p"],
        "mm_urbain": g.loc[("mm", "milieu", "Urbain"), "p"], "mm_rural": g.loc[("mm", "milieu", "Rural"), "p"],
        "bank_urbain": g.loc[("bank", "milieu", "Urbain"), "p"], "bank_rural": g.loc[("bank", "milieu", "Rural"), "p"],
        "aucun_sans_instruction": g.loc[("aucun", "instruction", "Aucune"), "p"],
        "aucun_superieur": g.loc[("aucun", "instruction", "Supérieur"), "p"],
        "bank_sans_instruction": g.loc[("bank", "instruction", "Aucune"), "p"],
        "bank_superieur": g.loc[("bank", "instruction", "Supérieur"), "p"],
        "mm_sans_instruction": g.loc[("mm", "instruction", "Aucune"), "p"],
        "mm_superieur": g.loc[("mm", "instruction", "Supérieur"), "p"],
        "mm_tel_h": dec_i.loc[("Homme", "Mobile money, parmi celles et ceux qui ont un téléphone"), "p"],
        "mm_tel_f": dec_i.loc[("Femme", "Mobile money, parmi celles et ceux qui ont un téléphone"), "p"],
        "mm_sanstel_f": dec_i.loc[("Femme", "Mobile money, parmi celles et ceux sans téléphone"), "p"],
        "mm_autre_menage_f": dec_i.loc[("Femme", "Mobile money d'un autre membre du ménage seulement"), "p"],
        "mm_autre_menage_h": dec_i.loc[("Homme", "Mobile money d'un autre membre du ménage seulement"), "p"],
        "gap_mm": gap_all["diff"], "gap_mm_tel": gap_owners["diff"],
        # Décomposition comptable : mobile money des femmes si elles avaient le taux de téléphone des hommes
        "mm_f_si_tel_h": (g.loc[("phone", "sexe", "Homme"), "p"] * dec_i.loc[("Femme", "Mobile money, parmi celles et ceux qui ont un téléphone"), "p"]
                          + (1 - g.loc[("phone", "sexe", "Homme"), "p"]) * dec_i.loc[("Femme", "Mobile money, parmi celles et ceux sans téléphone"), "p"]),
        "gap_mm_tel_bas": gap_owners["ic_bas"], "gap_mm_tel_haut": gap_owners["ic_haut"],
        "bank_2022": ev.loc[("bank", "Ensemble"), "p_2022"], "bank_2024": ev.loc[("bank", "Ensemble"), "p_2024"],
        "bank_evo_bas": ev.loc[("bank", "Ensemble"), "ic_bas"], "bank_evo_haut": ev.loc[("bank", "Ensemble"), "ic_haut"],
        "bank_evo_signif": bool(ev.loc[("bank", "Ensemble"), "significatif"]),
        "phone_2022": ev.loc[("phone", "Ensemble"), "p_2022"], "phone_2024": ev.loc[("phone", "Ensemble"), "p_2024"],
        "phone_evo_signif": bool(ev.loc[("phone", "Ensemble"), "significatif"]),
        "aucun_nord": ens[0]["p"], "aucun_nord_bas": ens[0]["ic_bas"], "aucun_nord_haut": ens[0]["ic_haut"], "aucun_reste": ens[1]["p"],
        "sans_femmes": qui.loc["Femmes", "part_des_sans_compte"], "sans_sans_tel": qui.loc["Sans téléphone à leur nom", "part_des_sans_compte"],
        "sans_nord": qui.loc["Dans le nord", "part_des_sans_compte"], "adultes_nord": qui.loc["Dans le nord", "part_des_adultes"],
        "n_evo_tests": len(ev), "n_evo_signif": int(ev.significatif.sum()),
    }
    def ef(y, var, tel=False):
        r = e[(e.indicateur == y) & (e.variable == var) & (e.controle_telephone == tel)].iloc[0]
        return r
    for key, y, var, tel in [("eff_mm_femme", "mm", "sexe", False), ("eff_mm_femme_tel", "mm", "sexe", True),
                             ("eff_bank_femme", "bank", "sexe", False), ("eff_mm_rural", "mm", "milieu", False),
                             ("eff_bank_rural", "bank", "milieu", False), ("eff_bank_zd", "bank", "banque_dans_zd", False),
                             ("eff_mm_instr", "mm", "instruction", False), ("eff_bank_instr", "bank", "instruction", False),
                             ("eff_mm_pauvre", "mm", "manque_argent", False), ("eff_bank_pauvre", "bank", "manque_argent", False)]:
        r = ef(y, var, tel)
        kf[key] = r.effet_profil_egal; kf[key + "_bas"] = r.ic_bas; kf[key + "_haut"] = r.ic_haut
        kf[key + "_signif"] = bool(r.significatif); kf[key + "_brut"] = r.ecart_brut
    pd.Series(kf, name="valeur").rename_axis("cle").to_csv(TABLES / "00_chiffres_cles.csv", encoding="utf-8")
    for k, v in kf.items():
        print(f"{k:28s} {v}")

    import figures
    figures.main()


if __name__ == "__main__":
    main()
