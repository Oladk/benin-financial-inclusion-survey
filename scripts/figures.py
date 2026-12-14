"""Graphiques du rapport et du README (lus depuis tables/, écrits dans figures/).

Style : bleu marine de base, rouge seulement pour un vrai problème, vert pour un vrai point fort,
pas de quadrillage, titre qui dit le message. Les barres d'erreur sont les intervalles à 95 %.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TABLES, FIG = ROOT / "tables", ROOT / "figures"
NAVY, LIGHT, RED, GREEN, GREY = "#1F4E79", "#A9C1DA", "#C0392B", "#2E7D32", "#6B7280"
PROFIL = "sexe, âge, instruction, activité, milieu, département, manque d'argent liquide"

plt.rcParams.update({"font.family": "Calibri", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": False})


def fr(x, d=0):
    return f"{x * 100:.{d}f}".replace(".", ",") + " %"


def finish(fig, ax, title, name, source=None):
    source = source or SOURCE
    fig.text(0.01, 0.975, title, ha="left", va="top", fontsize=13.5, fontweight="bold", color="#14213D")
    fig.text(0.01, 0.01, source, fontsize=8.5, color=GREY)
    top = 1 - 0.55 / fig.get_size_inches()[1]
    bottom = (0.08 + 0.17 * (source.count("\n") + 1)) / fig.get_size_inches()[1]
    fig.tight_layout(rect=(0, bottom, 1, top))
    fig.savefig(FIG / name, dpi=200)
    plt.close(fig)


def hbars(ax, labels, p, lo, hi, colors):
    y = range(len(labels))[::-1]
    ax.barh(list(y), p, color=colors, height=0.6)
    ax.errorbar(p, list(y), xerr=[[a - b for a, b in zip(p, lo)], [b - a for a, b in zip(p, hi)]],
                fmt="none", ecolor="#14213D", elinewidth=1, capsize=3)
    for yy, v, h in zip(y, p, hi):
        ax.text(h + 0.015, yy, fr(v), va="center", fontsize=11, color="#14213D")
    ax.set_yticks(list(y), labels)
    ax.set_xlim(0, 1.08)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)


def liste(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " et " + xs[-1]


def main():
    global SOURCE
    FIG.mkdir(exist_ok=True)
    kf = pd.read_csv(TABLES / "00_chiffres_cles.csv", index_col=0).valeur
    n, n_grappes = int(float(kf["n"])), int(float(kf["n_grappes"]))
    n_txt = f"{n:,}".replace(",", "\u00a0")
    SOURCE = f"Source : Afrobaromètre, Bénin 2024 ({n_txt} adultes), estimations pondérées ; traits : intervalle de confiance à 95 %."
    lv = pd.read_csv(TABLES / "01_niveaux_2024.csv").set_index("indicateur")
    g = pd.read_csv(TABLES / "02_groupes_2024.csv")

    # 1. Niveaux
    keys = ["phone", "mm", "bank", "aucun"]
    labels = ["Téléphone portable", "Compte d'argent mobile", "Compte bancaire", "Aucun des deux comptes"]
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    hbars(ax, labels, lv.loc[keys, "p"], lv.loc[keys, "ic_bas"], lv.loc[keys, "ic_haut"], [NAVY, NAVY, NAVY, RED])
    finish(fig, ax, "L'argent mobile touche trois adultes sur quatre, la banque un sur cinq", "01_niveaux_2024.png")

    # 2. Genre : le téléphone d'abord
    dec = pd.read_csv(TABLES / "04_genre_telephone_argent_mobile.csv")
    m = ["Téléphone personnel", "Argent mobile, tous les adultes", "Argent mobile, parmi ceux qui ont un téléphone"]
    mm_all = g[(g.indicateur == "mm") & (g.groupe == "sexe")].set_index("modalite")
    vals = {}
    for s in ["Homme", "Femme"]:
        t = dec[dec.sexe == s].set_index("mesure")
        vals[s] = [t.loc["Téléphone personnel"], mm_all.loc[s],
                   t.loc["Argent mobile, parmi celles et ceux qui ont un téléphone"]]
    fig, ax = plt.subplots(figsize=(8.2, 3.9))
    x = range(len(m))
    for i, (s, col) in enumerate([("Homme", NAVY), ("Femme", LIGHT)]):
        xs = [k + (i - 0.5) * 0.36 for k in x]
        p = [r["p"] for r in vals[s]]
        ax.bar(xs, p, width=0.34, color=col, label="Hommes" if s == "Homme" else "Femmes")
        ax.errorbar(xs, p, yerr=[[r["p"] - r["ic_bas"] for r in vals[s]], [r["ic_haut"] - r["p"] for r in vals[s]]],
                    fmt="none", ecolor="#14213D", elinewidth=1, capsize=3)
        for xx, r in zip(xs, vals[s]):
            ax.text(xx, r["ic_haut"] + 0.02, fr(r["p"]), ha="center", fontsize=10.5, color="#14213D")
    ax.set_xticks(list(x), ["Ont un téléphone\nà leur nom", "Ont l'argent mobile\n(tous les adultes)",
                            "Ont l'argent mobile\n(parmi ceux qui ont un téléphone)"])
    ax.set_ylim(0, 1.12); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.legend(frameon=False, loc="upper right", ncol=2)
    finish(fig, ax, "Avec un téléphone, les femmes ont l'argent mobile presque autant que les hommes",
           "02_genre_telephone.png")

    # 3. Instruction
    t = g[(g.indicateur == "aucun") & (g.groupe == "instruction")]
    labels = ["Aucune instruction", "Primaire", "Secondaire", "Supérieur"]
    fig, ax = plt.subplots(figsize=(8.2, 3.4))
    hbars(ax, labels, t.p, t.ic_bas, t.ic_haut, [RED, NAVY, NAVY, NAVY])
    finish(fig, ax, "Sans instruction, près d'un adulte sur deux n'a aucun compte à son nom",
           "03_sans_compte_instruction.png")

    # 4. Départements : en rouge ceux nettement au-dessus du reste du pays (écart significatif)
    nat = lv.loc["aucun", "p"]
    t = g[(g.indicateur == "aucun") & (g.groupe == "region")].sort_values("p", ascending=False)
    dep = pd.read_csv(TABLES / "02b_departements_contre_reste.csv").set_index("departement")
    high = [r for r in t.modalite if dep.loc[r, "significatif"] and dep.loc[r, "diff"] > 0]
    cols = [RED if r in high else NAVY for r in t.modalite]
    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    hbars(ax, [f"{r} ({n})" for r, n in zip(t.modalite, t.n)], t.p, t.ic_bas, t.ic_haut, cols)
    ax.axvline(nat, color=GREY, lw=1, ls="--")
    ax.text(nat + 0.005, -0.9, f"Bénin : {fr(nat)}", fontsize=9.5, color=GREY)
    finish(fig, ax, f"{liste(high)} comptent nettement plus d'adultes sans aucun compte",
           "04_sans_compte_departements.png",
           "Source : Afrobaromètre, Bénin 2024. Entre parenthèses : adultes interrogés. Rouge : écart significatif à 95 % avec le reste du pays.")

    # 5. Écart brut et écart à profil égal
    e = pd.read_csv(TABLES / "05_effets_profil_egal.csv")
    gap_owners = pd.read_csv(TABLES / "04b_ecart_genre_avec_sans_telephone.csv")["diff"].iloc[1]
    rows = [("mm", "sexe", False, "Argent mobile : femmes"),
            ("mm", "sexe", True, "Argent mobile : femmes, à téléphone égal*"),
            ("mm", "milieu", False, "Argent mobile : rural"),
            ("mm", "instruction", False, "Argent mobile : sans instruction (contre supérieur)"),
            ("bank", "sexe", False, "Banque : femmes"),
            ("bank", "milieu", False, "Banque : rural"),
            ("bank", "banque_dans_zd", False, "Banque : ni banque ni microfinance dans la zone"),
            ("bank", "instruction", False, "Banque : sans instruction (contre supérieur)")]
    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    for i, (y, v, tel, lab) in enumerate(rows):
        r = e[(e.indicateur == y) & (e.variable == v) & (e.controle_telephone == tel)].iloc[0]
        yy = len(rows) - 1 - i
        brut = gap_owners if tel else r.ecart_brut
        ax.plot([brut], [yy], "o", color=LIGHT, ms=8, label="Écart brut" if i == 0 else None)
        col = NAVY if r.significatif else GREY
        ax.errorbar([r.effet_profil_egal], [yy], xerr=[[r.effet_profil_egal - r.ic_bas], [r.ic_haut - r.effet_profil_egal]],
                    fmt="o", color=col, ecolor=col, ms=7, capsize=3,
                    label="À profil égal" if i == 0 else None)
    ax.axvline(0, color=GREY, lw=1)
    ax.set_yticks(range(len(rows))[::-1], [r[3] for r in rows])
    ax.set_xlabel("Écart en points de pourcentage")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v * 100:+.0f}".replace("+0", "0")))
    ax.legend(frameon=False, loc="upper left", fontsize=9.5)
    finish(fig, ax, "À profil égal, l'écart le plus fort reste celui de l'instruction",
           "05_ecarts_profil_egal.png",
           f"Profil égal : {PROFIL}.\nRégression logistique pondérée, jackknife sur {n_grappes} grappes. Gris : non significatif.\n"
           "* Écart brut mesuré parmi les adultes qui ont un téléphone. Source : Afrobaromètre, Bénin 2024.")

    # 6. Évolution 2022 -> 2024
    ev = pd.read_csv(TABLES / "06_evolution_2022_2024.csv")
    ev = ev[ev.modalite == "Ensemble"].set_index("indicateur")
    fig, ax = plt.subplots(figsize=(8.2, 3.3))
    for i, k in enumerate(["phone", "bank"]):
        r = ev.loc[k]
        for j, (yr, col) in enumerate([("2022", LIGHT), ("2024", NAVY)]):
            p = r[f"p_{yr}"]
            lo, hi = map(float, r[f"ic_{yr}"].split("-"))
            yy = (1 - i) * 1.0 + (0.18 if j == 0 else -0.18)
            ax.barh(yy, p, height=0.34, color=col, label=yr if i == 0 else None)
            ax.errorbar(p, yy, xerr=[[p - lo], [hi - p]], fmt="none", ecolor="#14213D", capsize=3, elinewidth=1)
            ax.text(hi + 0.015, yy, fr(p), va="center", fontsize=10.5)
    ax.set_yticks([1, 0], ["Téléphone portable", "Compte bancaire"])
    ax.set_xlim(0, 1.08); ax.set_xticks([]); ax.spines["bottom"].set_visible(False)
    ax.legend(frameon=False, loc="lower right")
    still = not (bool(ev.loc["bank", "significatif"]) or bool(ev.loc["phone", "significatif"]))
    finish(fig, ax, "De 2022 à 2024, des hausses qui restent dans la marge d'erreur" if still
           else "De 2022 à 2024, banque et téléphone progressent",
           "06_evolution_2022_2024.png",
           f"Source : Afrobaromètre, Bénin 2022 et 2024 ({n_txt} adultes chaque fois). L'argent mobile n'était pas demandé en 2022.")
    print("Graphiques écrits dans", FIG)


if __name__ == "__main__":
    main()
