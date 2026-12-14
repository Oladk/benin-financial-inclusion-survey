"""Prépare les deux enquêtes : variables recodées, plan de sondage, contrôles de qualité.

Entrée : data/raw/*.sav (jamais modifiés).
Sorties : data/clean/ben_2024.csv et ben_2022.csv, codebook/dictionnaire_des_variables.csv,
tables/00_controles.csv (lu par le journal des contrôles et le rapport).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadstat

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, TABLES, CODEBOOK = ROOT / "data/raw", ROOT / "data/clean", ROOT / "tables", ROOT / "codebook"

from survey import rebuild_clusters  # noqa: E402

# Noms des questions selon l'année (le questionnaire 2024 a renuméroté certaines questions)
QUESTIONS = {
    2024: {"bank": "Q90E", "phone": "Q90F", "mm": "Q90G", "educ": "Q96", "occup": "Q94B",
           "cash": "Q7E", "internet": "Q90H"},
    2022: {"bank": "Q90E", "phone": "Q90F", "mm": None, "educ": "Q94", "occup": "Q93B",
           "cash": "Q6E", "internet": "Q90G"},
}
FILES = {2024: "ben_r10_2024.sav", 2022: "ben_r9_2022.sav"}

# Chiffres publiés par Afrobaromètre (Résumé des résultats, Bénin 2024, pages Q90E et Q90G),
# en % de tous les adultes : notre pondération doit les retrouver.
OFFICIEL_2024 = {
    ("bank", "Total"): 20.9, ("bank", "Urbain"): 26.5, ("bank", "Rural"): 13.8,
    ("bank", "Homme"): 27.9, ("bank", "Femme"): 13.7,
    ("mm", "Total"): 73.4, ("mm", "Urbain"): 78.9, ("mm", "Rural"): 66.4,
    ("mm", "Homme"): 81.5, ("mm", "Femme"): 65.1,
}

EDUC = {0: "Aucune", 1: "Aucune", 2: "Primaire", 3: "Primaire", 4: "Secondaire", 5: "Secondaire",
        6: "Supérieur", 7: "Supérieur", 8: "Supérieur", 9: "Supérieur"}
OCCUP = {0: "Sans emploi, élève ou au foyer", 1: "Sans emploi, élève ou au foyer", 2: "Sans emploi, élève ou au foyer",
         3: "Agriculture, pêche", 4: "Commerce", 5: "Commerce", 6: "Ouvrier, artisan", 7: "Ouvrier, artisan",
         8: "Salarié qualifié ou cadre", 9: "Salarié qualifié ou cadre", 10: "Salarié qualifié ou cadre",
         11: "Salarié qualifié ou cadre", 12: "Salarié qualifié ou cadre"}
REGION = {100: "Alibori", 101: "Atacora", 102: "Atlantique", 103: "Borgou", 104: "Collines", 105: "Couffo",
          106: "Donga", 107: "Littoral", 108: "Mono", 109: "Ouémé", 110: "Plateau", 111: "Zou"}


def own(x):
    """Possession personnelle (code 2). « Ne sait pas » (9) et « refus » (8) comptent comme
    « ne possède pas personnellement », comme dans les tableaux officiels ; voir la sensibilité."""
    return np.where(x.isna() | (x < 0), np.nan, (x == 2).astype(float))


def load(year):
    df, meta = pyreadstat.read_sav(RAW / FILES[year], apply_value_formats=False)
    q = QUESTIONS[year]
    ea_cols = [c for c in df.columns if c.startswith("EA_")] + ["URBRUR", "REGION", "withinwt_ea"]
    if "LOCATION.LEVEL.1" in df.columns:
        ea_cols.append("LOCATION.LEVEL.1")
    out = pd.DataFrame({
        "annee": year,
        "respno": df["RESPNO"],
        "date_entretien": pd.to_datetime(df["DATEINTR"]).dt.date.astype(str),
        "region": df["REGION"].astype(int).map(REGION),
        "milieu": df["URBRUR"].map({1: "Urbain", 2: "Rural"}),
        "sexe": df["Q101"].map({1: "Homme", 2: "Femme"}),
        "age": df["Q1"].where(df["Q1"].between(18, 120)),
        "w": df["withinwt_hh"],
        "w_zd": df["withinwt_ea"],
        "stratum": df["REGION"].astype(int) * 10 + df["URBRUR"].astype(int),
        "banque_dans_zd": df["EA_FAC_F"].map({0: "Non", 1: "Oui"}),
        "bank": own(df[q["bank"]]),
        "phone": own(df[q["phone"]]),
        "bank_raw": df[q["bank"]],
    })
    out["psu"] = rebuild_clusters(df, ea_cols).values
    out["age_groupe"] = pd.cut(out["age"], [17, 24, 34, 49, 120], labels=["18-24 ans", "25-34 ans", "35-49 ans", "50 ans et plus"]).astype(str)
    out["instruction"] = df[q["educ"]].map(EDUC)
    out["activite"] = df[q["occup"]].map(OCCUP)
    # manque de revenus en espèces « plusieurs fois » ou « toujours » sur l'année
    cash = df[q["cash"]]
    out["manque_argent"] = np.where(cash.isin([8, 9]) | cash.isna() | (cash < 0), np.nan, cash.isin([3, 4]).astype(float))
    if q["mm"]:
        out["mm"] = own(df[q["mm"]])
        out["mm_raw"] = df[q["mm"]]
        out["au_moins_un"] = np.fmax(out["bank"], out["mm"])
        out["aucun"] = 1 - out["au_moins_un"]
        out["les_deux"] = out["bank"] * out["mm"]
        out["mm_seul"] = out["mm"] * (1 - out["bank"])
        # 2024 : accès à Internet sur son propre téléphone (7 = ne possède pas de téléphone)
        net = df[q["internet"]]
        out["internet_tel"] = np.where(net.isin([0, 7]), 0.0, np.where(net == 1, 1.0, np.nan))
        out["mm_menage"] = np.where(df[q["mm"]].isin([1, 2]), 1.0, np.where(df[q["mm"]] == 0, 0.0, np.nan))
        out["bank_menage"] = np.where(df[q["bank"]].isin([1, 2]), 1.0, np.where(df[q["bank"]] == 0, 0.0, np.nan))
    return out, meta, df


def checks(year, d, raw):
    """Contrôles de qualité. Chaque ligne : contrôle, attendu, obtenu, résultat."""
    rows = []
    def add(name, expected, got, ok):
        rows.append({"annee": year, "controle": name, "attendu": expected, "obtenu": got, "resultat": "OK" if ok else "ÉCHEC"})
    add("Nombre de répondants", "1200", str(len(d)), len(d) == 1200)
    add("Numéros de répondant uniques", "1200", str(d.respno.nunique()), d.respno.nunique() == 1200)
    sizes = d.groupby("psu").size()
    add("Quartiers ou villages retrouvés", "150 groupes de 8", f"{sizes.size} groupes, tailles {sorted(sizes.unique().tolist())}",
        sizes.size == 150 and set(sizes.unique()) == {8})
    per_stratum = d.groupby("stratum").psu.nunique()
    add("Quartiers ou villages par département et milieu", "au moins 2", f"{per_stratum.min()} à {per_stratum.max()} ({per_stratum.size} groupes département et milieu)", per_stratum.min() >= 2)
    nested = d.groupby("psu").stratum.nunique().max() == 1
    add("Chaque village dans un seul département et milieu", "oui", "oui" if nested else "non", nested)
    alt = d.groupby("w_zd").size()
    add("Autre méthode : villages retrouvés par leur seul poids", "proche de 150",
        f"{alt.size} groupes, dont {(alt == 8).sum()} de 8", alt.size >= 145)
    add("Somme des poids", "1200", f"{d.w.sum():.1f}", abs(d.w.sum() - 1200) < 0.01)
    add("Poids positifs", "tous > 0", f"min {d.w.min():.3f}, max {d.w.max():.3f}", (d.w > 0).all())
    add("Âge renseigné", "18 ans ou plus", f"{d.age.notna().sum()} sur 1200, de {d.age.min():.0f} à {d.age.max():.0f} ans", d.age.notna().all() and d.age.min() >= 18)
    n_sexe = d.sexe.value_counts()
    add("Répartition par sexe (quota de l'enquête)", "moitié environ", f"{n_sexe.get('Homme', 0)} hommes, {n_sexe.get('Femme', 0)} femmes",
        abs(n_sexe.get("Homme", 0) - 600) <= 10)
    nsp = int(raw[QUESTIONS[year]["bank"]].isin([8, 9]).sum())
    add("Compte bancaire : « ne sait pas » ou refus", "faible", f"{nsp} ({nsp / 12:.1f} %)", nsp / 1200 < 0.05)
    for c, lab in [("instruction", "niveau d'instruction"), ("activite", "emploi principal")]:
        miss = int(d[c].isna().sum())
        add(f"Valeur manquante : {lab}", "faible", str(miss), miss / 1200 < 0.05)
    return rows


def official_check(d):
    rows = []
    for (var, grp), pub in OFFICIEL_2024.items():
        sub = d if grp == "Total" else d[(d.milieu == grp) | (d.sexe == grp)]
        ours = round(100 * np.average(sub[var], weights=sub.w), 1)
        lab = {"bank": "compte bancaire", "mm": "mobile money"}[var]
        who = {"Total": "ensemble", "Urbain": "urbain", "Rural": "rural", "Homme": "hommes", "Femme": "femmes"}[grp]
        rows.append({"annee": 2024, "controle": f"Chiffre officiel retrouvé : {lab}, {who}", "attendu": f"{pub:.1f} %",
                     "obtenu": f"{ours:.1f} %", "resultat": "OK" if abs(ours - pub) < 0.05 else "ÉCHEC"})
    return rows


def codebook(meta, year, q):
    rows = []
    used = {"RESPNO": "respno", "REGION": "region", "URBRUR": "milieu", "Q101": "sexe", "Q1": "age, age_groupe",
            "withinwt_hh": "w", "withinwt_ea": "w_zd", "EA_FAC_F": "banque_dans_zd",
            q["bank"]: "bank", q["phone"]: "phone", q["educ"]: "instruction", q["occup"]: "activite",
            q["cash"]: "manque_argent"}
    if q["mm"]:
        used[q["mm"]] = "mm, au_moins_un, aucun, les_deux, mm_seul"
        used[q["internet"]] = "internet_tel"
    for src, new in used.items():
        labels = meta.variable_value_labels.get(src, {})
        rows.append({"annee": year, "variable_source": src, "variable_analyse": new,
                     "libelle": meta.column_names_to_labels.get(src, ""),
                     "codes": "; ".join(f"{int(k)} = {v}" for k, v in labels.items() if k >= 0)[:600]})
    return rows


RECODES = [
    ("bank", "1 si code 2 (« Oui, en possède personnellement ») ; 0 sinon, y compris « ne sait pas » et « refus »"),
    ("mm", "Même règle pour le compte mobile money (question posée en 2024 seulement)"),
    ("phone", "Même règle pour le téléphone portable"),
    ("au_moins_un", "1 si compte bancaire ou compte mobile money personnel"),
    ("aucun", "1 si ni l'un ni l'autre"),
    ("instruction", "Aucune (0-1), Primaire (2-3), Secondaire (4-5), Supérieur (6-9) ; 98 et 99 manquants"),
    ("activite", "Regroupement de l'emploi principal en 5 groupes ; « autre », refus et « ne sait pas » manquants"),
    ("manque_argent", "1 si manque de revenus en espèces « plusieurs fois » ou « toujours » sur l'année"),
    ("age_groupe", "18-24, 25-34, 35-49, 50 ans et plus ; 998 et 999 manquants"),
    ("stratum", "Région x milieu (strates du tirage)"),
    ("psu", "Grappe (ZD) reconstituée à partir des variables EA_*, de la commune, du milieu et du poids de ZD"),
]


def main():
    CLEAN.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(exist_ok=True)
    CODEBOOK.mkdir(exist_ok=True)
    all_checks, all_codes = [], []
    for year in (2024, 2022):
        d, meta, raw = load(year)
        all_checks += checks(year, d, raw)
        if year == 2024:
            all_checks += official_check(d)
        all_codes += codebook(meta, year, QUESTIONS[year])
        d.to_csv(CLEAN / f"ben_{year}.csv", index=False, encoding="utf-8")
    ctl = pd.DataFrame(all_checks)
    for c in ("attendu", "obtenu"):
        ctl[c] = ctl[c].str.replace(".", ",", regex=False)  # virgule décimale française
    ctl.to_csv(TABLES / "00_controles.csv", index=False, encoding="utf-8")
    pd.DataFrame(all_codes).to_csv(CODEBOOK / "dictionnaire_des_variables.csv", index=False, encoding="utf-8")
    pd.DataFrame(RECODES, columns=["variable_analyse", "regle_de_recodage"]).to_csv(
        CODEBOOK / "regles_de_recodage.csv", index=False, encoding="utf-8")
    print(ctl.to_string(index=False))
    if (ctl.resultat != "OK").any():
        raise SystemExit("Au moins un contrôle a échoué.")


if __name__ == "__main__":
    main()
