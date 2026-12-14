"""Construit les livrables à partir des tableaux de tables/.

Les chiffres viennent tous des tableaux. Seuls trois faits externes sont écrits à la main, avec leur source :
la période de terrain du résumé officiel, la marge de ±3 points annoncée et la liste de la question 90.

    1. livrables/Benin_inclusion_financiere_2024.pptx et sa version PDF (support de restitution) ;
    2. livrables/Note_inclusion_financiere_Benin_2024.pdf (note d'une page) ;
    3. livrables/Rapport_methodologique_inclusion_financiere_Benin_2024.pdf (rapport détaillé) ;
    4. docs/journal_des_controles.md et docs/revue_critique_questionnaire.md (lisibles sur GitHub).

Prérequis : Node.js et `npm install` dans scripts/support/ ; PowerPoint (PDF du support) ;
Microsoft Edge (PDF de la note et du rapport). Sans eux (autre système), seuls les documents
de docs/ sont reconstruits et les livrables du dépôt restent ceux de la dernière exécution.
"""
import base64
import shutil
import subprocess
import sys
import time
from html import escape
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "support"))
from livrables import EDGE, build_deck, build_memo, chart_png, num, pct  # noqa: E402

CAN_BUILD = sys.platform == "win32" and EDGE.exists() and shutil.which("node") is not None

T, FIG, OUT, DOCS = ROOT / "tables", ROOT / "figures", ROOT / "livrables", ROOT / "docs"
DECK = OUT / "Benin_inclusion_financiere_2024.pptx"
NOTE = OUT / "Note_inclusion_financiere_Benin_2024.pdf"
REPORT = OUT / "Rapport_methodologique_inclusion_financiere_Benin_2024.pdf"
DATE = "14 décembre 2026"
AUTHOR = "Ronald Oladé Dossou-Kohi"
TO = "Responsable d'un programme d'inclusion financière au Bénin (mission fictive)"
M = "−"  # vrai signe moins
STAR = "* Écart brut mesuré parmi les adultes qui ont un téléphone."
PROFIL = "sexe, âge, instruction, activité, milieu, département, manque d'argent liquide"
NB = [(" :", "\u00a0:"), (" ;", "\u00a0;"), (" ?", "\u00a0?"), (" %", "\u00a0%"), ("« ", "«\u00a0"), (" »", "\u00a0»")]


def nb(x):
    """Espaces insécables de la typographie française, appliqués à tous les textes (listes et dictionnaires compris)."""
    if isinstance(x, str):
        for a, b in NB:
            x = x.replace(a, b)
        return x
    if isinstance(x, list):
        return [nb(v) for v in x]
    if isinstance(x, tuple):
        return tuple(nb(v) for v in x)
    if isinstance(x, dict):
        return {k: nb(v) for k, v in x.items()}
    return x


def value(v):
    if v in ("True", "False"):
        return v == "True"
    try:
        return float(v)
    except ValueError:
        return v


f = {k: value(v) for k, v in pd.read_csv(T / "00_chiffres_cles.csv", index_col=0).valeur.astype(str).items()}
lv = pd.read_csv(T / "01_niveaux_2024.csv").set_index("indicateur")
grp = pd.read_csv(T / "02_groupes_2024.csv")
eff = pd.read_csv(T / "05_effets_profil_egal.csv")
evo = pd.read_csv(T / "06_evolution_2022_2024.csv")
sens = pd.read_csv(T / "07_sensibilite.csv")
dep = pd.read_csv(T / "02b_departements_contre_reste.csv").set_index("departement")
ctl = pd.read_csv(T / "00_controles.csv")
var_chk = pd.read_csv(T / "00b_verification_variance.csv") if (T / "00b_verification_variance.csv").exists() else None
recodes = pd.read_csv(ROOT / "codebook/regles_de_recodage.csv")
codebook = pd.read_csv(ROOT / "codebook/dictionnaire_des_variables.csv")


def pt(x, d=0):
    """Écart en points : 0.164 -> '16 points'."""
    v = round(abs(x) * 100, d)
    s = f"{v:.{d}f}".replace(".", ",")
    return s + (" point" if v < 2 else " points")


def signed_pt(x, d=0):
    return (M if x < 0 else "+") + pt(x, d)


def sig(lo, hi):
    return "significatif" if lo > 0 or hi < 0 else "non significatif"


def ic(lo, hi, d=0):
    return f"{pct(lo, d)} à {pct(hi, d)}"


def date_fr(s):
    y, m, d = s.split("-")
    mois = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
    return f"{int(d)} {mois[int(m) - 1]} {y}"


def g(ind, groupe, modalite, col="p"):
    r = grp[(grp.indicateur == ind) & (grp.groupe == groupe) & (grp.modalite == modalite)]
    return float(r[col].iloc[0])


# départements nettement au-dessus ou en dessous du reste du pays (écart significatif à 95 %)
nat = f["aucun"]
reg = grp[(grp.indicateur == "aucun") & (grp.groupe == "region")].sort_values("p", ascending=False)
is_high = [bool(dep.loc[r, "significatif"]) and dep.loc[r, "diff"] > 0 for r in reg.modalite]
high_names = reg.modalite[pd.Series(is_high, index=reg.index)].tolist()
low = [r for r in reg.modalite if dep.loc[r, "significatif"] and dep.loc[r, "diff"] < 0]
p_high_min = reg[pd.Series(is_high, index=reg.index)].p.min()
unsure = reg[(~pd.Series(is_high, index=reg.index)) & (reg.p >= p_high_min)]


def liste(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " et " + xs[-1]


def regline(name):
    r = reg[reg.modalite == name].iloc[0]
    return f"{name} {pct(r.p)}"


def unsure_txt():
    if unsure.empty:
        return ""
    r = unsure.iloc[0]
    return (f"{r.modalite} : {pct(r.p)} (de {ic(r.ic_bas, r.ic_haut)}), même niveau que les départements en rouge, "
            f"mais trop imprécis pour conclure.")


terrain = f"du {date_fr(f['terrain_debut'])} au {date_fr(f['terrain_fin'])}"
n_official = int(ctl.controle.str.startswith("Chiffre officiel").sum())
n_dk = int(ctl[ctl.controle.str.contains("ne sait pas") & (ctl.annee == 2024)].obtenu.iloc[0].split(" ")[0])
dk_txt = f"{n_dk} adultes sur {num(f['n'])} ({pct(n_dk / f['n'], 1)})"
n_reg_min, n_reg_max = int(grp[grp.groupe == "region"].n.min()), int(grp[grp.groupe == "region"].n.max())
reg_n = f"{n_reg_min} à {n_reg_max} adultes par département"
n_reps = int(eff.replications.iloc[0])
bank_with_mm = f["les_deux"] / f["bank"]
gap_tel_sig = sig(f["gap_mm_tel_bas"], f["gap_mm_tel_haut"])
gap_reste = f["mm_h"] - f["mm_f_si_tel_h"]          # écart qui resterait à taux de téléphone égal
gap_part_tel = f["mm_f_si_tel_h"] - f["mm_f"]       # part comptable liée à l'écart de téléphone
compte_txt = (f"Si les femmes avaient le taux de téléphone des hommes, en gardant leurs propres taux d'argent mobile, "
              f"l'écart passerait de {pt(f['gap_mm'])} à {pt(gap_reste)} : environ {pt(gap_part_tel)} sur {pt(f['gap_mm'])} "
              f"tiennent à l'écart de téléphone. C'est un calcul comptable, pas une cause.")
menage_txt = (f"{pct(f['mm_autre_menage_f'])} des femmes n'ont pas de compte d'argent mobile à leur nom mais vivent avec quelqu'un "
              f"qui en a un, contre {pct(f['mm_autre_menage_h'])} des hommes")
n_sup = int(grp[(grp.indicateur == "aucun") & (grp.groupe == "instruction") & (grp.modalite == "Supérieur")].n.iloc[0])
solid = ctl[ctl.controle.str.startswith("Solidité") & (ctl.annee == 2024)].obtenu.iloc[0]
EVO_LAB = {"bank": "compte bancaire", "phone": "téléphone"}
evo_sig = evo[evo.significatif]
if evo_sig.empty:
    evo_txt = f"Aucun des {len(evo)} écarts n'est significatif."
else:
    names = [f"{EVO_LAB[r.indicateur]} ({'ensemble' if r.modalite == 'Ensemble' else r.modalite.lower() + 's'})" for r in evo_sig.itertuples()]
    many = len(evo_sig) > 1
    evo_txt = (f"Sur {len(evo)} comparaisons, {len(evo_sig)} écart{'s' if many else ''} significatif{'s' if many else ''} : "
               f"{liste(names)}. Sur autant de comparaisons, un écart isolé au seuil de 5 % peut relever du hasard.")
bank_evo_txt = (f"une hausse trop faible pour être distinguée du hasard de l'échantillon (de {signed_pt(f['bank_evo_bas'])} à {signed_pt(f['bank_evo_haut'])})"
                if not f["bank_evo_signif"] else f"une hausse significative (de {signed_pt(f['bank_evo_bas'])} à {signed_pt(f['bank_evo_haut'])})")
SRC = (f"Source : Afrobaromètre, Bénin 2024 ({num(f['n'])} adultes interrogés {terrain}), estimations pondérées, "
       f"intervalles à 95 % qui respectent le plan de sondage.")
FOOT = "Inclusion financière au Bénin, 2024 | Données réelles et publiques (Afrobaromètre) | Mission fictive"

# ------------------------------------------------------------------ 1. support PowerPoint
effects_rows = []
for y, v, tel, lab in [("mm", "sexe", False, "Argent mobile : femmes"),
                       ("mm", "sexe", True, "Argent mobile : femmes, à téléphone égal*"),
                       ("mm", "milieu", False, "Argent mobile : milieu rural"),
                       ("mm", "instruction", False, "Argent mobile : sans instruction (contre supérieur)"),
                       ("bank", "sexe", False, "Banque : femmes"),
                       ("bank", "milieu", False, "Banque : milieu rural"),
                       ("bank", "banque_dans_zd", False, "Banque : ni banque ni microfinance dans la zone"),
                       ("bank", "instruction", False, "Banque : sans instruction (contre supérieur)")]:
    r = eff[(eff.indicateur == y) & (eff.variable == v) & (eff.controle_telephone == tel)].iloc[0]
    brut = f["gap_mm_tel"] if tel else r.ecart_brut
    effects_rows.append([lab, signed_pt(brut), signed_pt(r.effet_profil_egal),
                         f"{signed_pt(r.ic_bas)} à {signed_pt(r.ic_haut)}", "Oui" if r.significatif else "Non"])

ev = evo.set_index(["indicateur", "modalite"])
spec = {
    "meta": {"title": "Inclusion financière au Bénin en 2024 : qui reste sans compte, et pourquoi",
             "author": AUTHOR, "footer": FOOT},
    "slides": [
        {"type": "title", "title": "Au Bénin, l'argent mobile a pris l'avance sur la banque",
         "subtitle": "Qui reste sans compte en 2024, et pourquoi ? Analyse pondérée de l'enquête Afrobaromètre",
         "note": f"Pour : {TO}. Données réelles et publiques. {DATE}."},
        {"type": "stats", "title": "Un adulte sur quatre n'a aucun compte à son nom",
         "stats": [
             {"value": pct(f["mm"]), "label": "ont un compte d'argent mobile à leur nom", "tone": "bleu"},
             {"value": pct(f["bank"]), "label": "ont un compte bancaire à leur nom", "tone": "nuit"},
             {"value": pct(f["aucun"]), "label": "n'ont ni l'un ni l'autre", "tone": "mauvais"},
             {"value": pct(f["aucun_rural_f"]), "label": "des femmes du milieu rural n'ont aucun compte", "tone": "mauvais"}],
         "takeaway": (f"{pct(f['mm_seul'])} des adultes ont l'argent mobile sans compte bancaire : aujourd'hui, "
                      f"l'accès à un compte passe surtout par le téléphone."),
         "source": SRC},
        {"type": "process", "title": "Une enquête nationale, analysée en respectant son tirage",
         "hSize": 13, "tSize": 11,
         "steps": [
             {"h": "Données publiques", "t": f"Afrobaromètre Bénin 2024 et 2022, {num(f['n'])} adultes chaque fois. Téléchargées sans inscription, empreinte vérifiée, jamais modifiées."},
             {"h": "Plan de sondage", "t": f"{int(f['n_strates'])} strates (département x milieu), {int(f['n_grappes'])} grappes de 8 adultes, poids national. Les grappes, absentes du fichier, sont reconstituées."},
             {"h": "Contrôles", "t": f"Les {n_official} pourcentages publiés par Afrobaromètre sont retrouvés au dixième près. Erreurs types identiques à une bibliothèque de référence.", "focus": True},
             {"h": "Estimations", "t": "Chaque chiffre a son intervalle à 95 % et son effectif. Les écarts entre groupes sont testés."},
             {"h": "Ce qui va de pair", "t": f"Régression logistique pondérée : écart « à profil égal » ({PROFIL}), intervalle par jackknife."}],
         "source": "Méthode détaillée dans le rapport méthodologique joint."},
        {"type": "chart", "title": "L'argent mobile touche trois adultes sur quatre, la banque un sur cinq",
         "chart": {"kind": "barH", "pct": True, "labels": ["Aucun des deux comptes", "Compte bancaire", "Compte d'argent mobile", "Téléphone portable"],
                   "series": [{"name": "2024", "values": [round(lv.loc[k, "p"], 4) for k in ["aucun", "bank", "mm", "phone"]]}],
                   "highlight": ["Aucun des deux comptes"], "highlightTone": "mauvais", "baseTone": "bleu", "valMax": 1},
         "heading": "À retenir",
         "bullets": [f"Argent mobile : {pct(f['mm'])} (de {ic(f['mm_bas'], f['mm_haut'])}).",
                     f"Compte bancaire : {pct(f['bank'])} (de {ic(f['bank_bas'], f['bank_haut'])}).",
                     f"Les deux : {pct(f['les_deux'])}. {pct(bank_with_mm)} des titulaires d'un compte bancaire ont aussi l'argent mobile.",
                     f"Aucun compte : {pct(f['aucun'])}, soit environ un adulte sur quatre."],
         "source": SRC},
        {"type": "chart", "title": "Avec un téléphone, les femmes ont l'argent mobile presque autant que les hommes",
         "chart": {"kind": "bar", "pct": True, "labels": ["Téléphone à leur nom", "Argent mobile (tous)", "Argent mobile (avec téléphone)"],
                   "series": [{"name": "Hommes", "tone": "bleu", "values": [round(f["phone_h"], 4), round(f["mm_h"], 4), round(f["mm_tel_h"], 4)]},
                              {"name": "Femmes", "tone": "neutre", "values": [round(f["phone_f"], 4), round(f["mm_f"], 4), round(f["mm_tel_f"], 4)]}],
                   "valMax": 1},
         "heading": "Le téléphone d'abord",
         "bullets": [f"Écart femmes et hommes sur l'argent mobile : {pt(f['gap_mm'])}.",
                     f"Parmi ceux qui ont un téléphone : {pt(f['gap_mm_tel'])}, écart {gap_tel_sig}.",
                     f"Environ {pt(gap_part_tel)} sur {pt(f['gap_mm'])} tiennent à l'écart de téléphone (calcul comptable, pas une cause).",
                     menage_txt + "."],
         "source": SRC},
        {"type": "chart", "title": "Sans instruction, près d'un adulte sur deux n'a aucun compte à son nom",
         "chart": {"kind": "barH", "pct": True, "labels": ["Supérieur", "Secondaire", "Primaire", "Aucune instruction"],
                   "series": [{"name": "Sans aucun compte", "values": [round(g("aucun", "instruction", m), 4) for m in ["Supérieur", "Secondaire", "Primaire", "Aucune"]]}],
                   "highlight": ["Aucune instruction"], "highlightTone": "mauvais", "baseTone": "bleu", "valMax": 0.6},
         "heading": "Le plus grand écart",
         "bullets": [f"Aucun compte : {pct(f['aucun_sans_instruction'])} sans instruction, {pct(f['aucun_superieur'], 0)} avec le supérieur.",
                     f"À profil égal, ne pas avoir été à l'école va de pair avec {pt(f['eff_mm_instr'])} d'argent mobile en moins que le supérieur ({n_sup} adultes).",
                     "Association, pas preuve de cause : l'instruction résume aussi le revenu et le métier."],
         "source": SRC},
        {"type": "chart", "title": f"{liste(high_names)} comptent nettement plus d'adultes sans compte",
         "chart": {"kind": "barH", "pct": True, "labels": reg.modalite.tolist()[::-1],
                   "series": [{"name": "Sans aucun compte", "values": [round(x, 4) for x in reg.p.tolist()[::-1]]}],
                   "highlight": high_names, "highlightTone": "mauvais", "baseTone": "bleu", "valMax": 0.7},
         "heading": "Par département",
         "bullets": [f"Bénin : {pct(nat)}. " + ", ".join(regline(h) for h in high_names) + ".",
                     f"Nettement moins d'exclus : {liste(low)}." if low else "Aucun département nettement en dessous.",
                     f"{reg_n} : intervalles larges. " + unsure_txt()],
         "source": "Rouge : écart significatif à 95 % avec le reste du pays. " + SRC},
        {"type": "table", "title": "À profil égal, l'écart rural n'est plus significatif ; celui des femmes suit le téléphone",
         "header": ["Écart observé", "Brut", "À profil égal", "Intervalle à 95 %", "Significatif"],
         "rows": effects_rows, "colW": [3.6, 1.1, 1.3, 2.0, 1.0], "fontSize": 11,
         "source": f"{STAR} Profil égal : {PROFIL}. Régression logistique pondérée, jackknife sur {int(f['n_grappes'])} grappes."},
        {"type": "chart", "title": (f"De 2022 à 2024, les hausses de la banque ({pct(f['bank_2022'])} à {pct(f['bank_2024'])}) et du téléphone "
                                   f"({pct(f['phone_2022'])} à {pct(f['phone_2024'])}) restent dans la marge d'erreur"),
         "chart": {"kind": "bar", "pct": True, "labels": ["Téléphone portable", "Compte bancaire"],
                   "series": [{"name": "2022", "tone": "neutre", "values": [round(f["phone_2022"], 4), round(f["bank_2022"], 4)]},
                              {"name": "2024", "tone": "bleu", "values": [round(f["phone_2024"], 4), round(f["bank_2024"], 4)]}],
                   "valMax": 1},
         "heading": "Une base qui bouge peu",
         "bullets": [f"Compte bancaire : {pct(f['bank_2022'])} puis {pct(f['bank_2024'])}, écart compris entre {signed_pt(f['bank_evo_bas'])} et {signed_pt(f['bank_evo_haut'])}.",
                     "Une hausse trop faible pour être distinguée du hasard de l'échantillon.",
                     "L'argent mobile n'était pas demandé en 2022 : pas de tendance possible."],
         "source": f"Source : Afrobaromètre, Bénin 2022 et 2024, deux échantillons indépendants de {num(f['n'])} adultes."},
        {"type": "twocol", "title": "Le questionnaire mesure la possession, pas l'usage",
         "left": {"heading": "Ce qu'il mesure bien",
                  "bullets": ["La possession à son nom, distinguée de celle d'un proche du ménage.",
                              "Une formulation identique pour la banque, l'argent mobile et le téléphone.",
                              f"Très peu de « ne sait pas » sur la banque : {dk_txt}."]},
         "right": {"heading": "Ce qu'il faudrait ajouter",
                   "bullets": ["Les comptes de microfinance (SFD), absents du libellé « compte bancaire ».",
                               "L'usage sur les 30 derniers jours : épargne, paiement, crédit.",
                               "La raison de ne pas avoir de compte, pour mesurer les freins.",
                               "La même question sur l'argent mobile à chaque vague."]},
         "source": "Revue critique complète dans le rapport méthodologique."},
        {"type": "table", "title": "Quatre actions, chacune mesurable et testable",
         "header": ["Action", "Pour qui", "Indicateur de suivi", "Comment savoir si ça marche"],
         "rows": [["S'appuyer sur l'argent mobile pour tester épargne et crédit", f"Les {pct(f['mm_seul'])} qui ont l'argent mobile sans banque", "Part des titulaires qui épargnent par ce canal", "Pilote dans quelques communes, comparées à des communes semblables"],
                  ["Aider les femmes à avoir un téléphone et un compte à leur nom", f"Les femmes sans téléphone ({pct(1 - f['phone_f'])})", "Part des femmes avec téléphone et compte à leur nom", "Tirage au sort des villages servis en premier"],
                  ["Concentrer les agents de terrain", f"{liste(high_names)} ; adultes sans instruction", "Part des adultes sans aucun compte", "Suivi avant et après, avec les autres départements comme repère"],
                  ["Mesurer l'usage à la prochaine enquête", "L'équipe de suivi et évaluation", "Comptes actifs, épargne, freins déclarés", "Questions ajoutées et posées à chaque vague"]],
         "colW": [2.5, 2.1, 2.1, 2.3], "fontSize": 10,
         "source": "Pistes d'action déduites des associations observées ; leur effet reste à mesurer par un pilote."},
        {"type": "bullets", "title": "Limites : ce que ces chiffres ne disent pas",
         "bullets": [{"text": "Possession, pas usage", "bold": True},
                     "Un compte déclaré peut être inactif. Les comptes de microfinance ne sont pas clairement comptés.",
                     {"text": "Association, pas cause", "bold": True},
                     "« À profil égal » compare des adultes semblables sur les variables mesurées, pas sur tout.",
                     {"text": "Petits effectifs par département", "bold": True},
                     f"{reg_n} : les classements fins ne sont pas fiables.",
                     {"text": "Grappes reconstituées", "bold": True},
                     f"Le numéro de grappe n'est pas publié ; il est reconstitué et contrôlé ({int(f['n_grappes'])} grappes de 8)."],
         "source": "Détail des contrôles et des sensibilités dans le rapport méthodologique."},
    ],
}
spec = nb(spec)
if CAN_BUILD:
    build_deck(spec, DECK, "contenu_support.json")

# ------------------------------------------------------------------ 2. note d'une page
def note_chart():
    """Graphique simplifié pour la note : gros caractères, lisible à la taille d'une demi-page."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "Calibri", "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(4.0, 3.3))
    labs = ["Téléphone", "Argent\nmobile", "Argent mobile\n(avec téléphone)"]
    h = [f["phone_h"], f["mm_h"], f["mm_tel_h"]]
    w = [f["phone_f"], f["mm_f"], f["mm_tel_f"]]
    for i, (vals, col, name) in enumerate([(h, "#1F4E79", "Hommes"), (w, "#A9C1DA", "Femmes")]):
        xs = [k + (i - 0.5) * 0.4 for k in range(3)]
        ax.bar(xs, vals, width=0.38, color=col, label=name)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.02, f"{v * 100:.0f}", ha="center", fontsize=12, color="#14213D")
    ax.set_xticks(range(3), labs, fontsize=11.5)
    ax.set_ylim(0, 1.12); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.legend(frameon=False, ncol=2, fontsize=11, loc="upper center", bbox_to_anchor=(0.5, 1.13))
    fig.tight_layout()
    return chart_png(fig)


memo = dict(
    title="Note : qui reste sans compte au Bénin en 2024, et pourquoi ?",
    topic="Inclusion financière au Bénin", date=DATE, to=TO, sender=f"{AUTHOR}, analyste",
    subject=f"Comptes bancaires et d'argent mobile des adultes, enquête Afrobaromètre 2024 ({num(f['n'])} adultes)",
    bottom_line=(f"L'accès à un compte passe d'abord par le téléphone : <b>{pct(f['mm'])} des adultes ont un compte d'argent mobile à leur nom, "
                 f"{pct(f['bank'])} un compte bancaire</b>. Mais <b class=\"o\">{pct(f['aucun'])} n'ont aucun compte</b>, et "
                 f"{pct(f['aucun_rural_f'])} des femmes du milieu rural. Chez les femmes, l'écart d'argent mobile va de pair avec un écart de téléphone : "
                 f"{pct(f['phone_f'])} en ont un à leur nom, contre {pct(f['phone_h'])} des hommes."),
    findings=[
        ("La banque reste minoritaire.", f"{pct(f['mm_seul'])} des adultes ont l'argent mobile sans compte bancaire. Le compte bancaire "
         f"passe de {pct(f['bank_2022'])} en 2022 à {pct(f['bank_2024'])} en 2024, {bank_evo_txt}."),
        ("L'écart femmes et hommes suit le téléphone.", f"Les femmes ont moins souvent l'argent mobile ({pct(f['mm_f'])} contre {pct(f['mm_h'])}), "
         f"mais parmi celles et ceux qui ont un téléphone, l'écart tombe à {pt(f['gap_mm_tel'])}, {gap_tel_sig}. "
         f"{menage_txt}."),
        ("L'instruction et le lieu comptent.", f"Sans instruction, {pct(f['aucun_sans_instruction'])} n'ont aucun compte. "
         f"À profil égal, l'écart entre ville et campagne n'est plus significatif. Plus d'exclus dans {liste(high_names)} : {regline(high_names[0])}."),
    ],
    chart=note_chart(),
    chart_caption="Part des adultes, en %, 2024. Hommes en bleu foncé, femmes en bleu clair.",
    recommendations=[
        ("S'appuyer sur l'argent mobile,", f"le canal qui atteint déjà {pct(f['mm'])} des adultes : tester épargne et petit crédit dans quelques communes pilotes, comparées à d'autres. L'enquête ne mesure pas cette demande : le pilote la vérifie."),
        ("Pour les femmes, commencer par le téléphone :", "un téléphone et un compte à leur nom, avec un tirage au sort des villages servis en premier pour mesurer l'effet."),
        (f"Concentrer les agents de terrain dans {liste(high_names)}", "et auprès des adultes sans instruction ; suivre la part d'adultes sans aucun compte."),
        ("Mesurer l'usage à la prochaine enquête :", "comptes de microfinance, usage sur 30 jours, raisons de ne pas avoir de compte."),
    ],
    base_and_limits=(f"Afrobaromètre, Bénin, {num(f['n'])} adultes interrogés {terrain} (et janvier 2022 pour l'évolution). "
                     f"Estimations pondérées, intervalles à 95 % tenant compte des {int(f['n_strates'])} strates et des {int(f['n_grappes'])} grappes. "
                     f"Possession déclarée, pas usage ; associations, pas causes ; {reg_n}."),
)
if CAN_BUILD:
    build_memo(NOTE, **nb(memo))


# ------------------------------------------------------------------ 3. rapport méthodologique
def img(name, caption):
    b = base64.b64encode((FIG / name).read_bytes()).decode()
    return f'<figure><img src="data:image/png;base64,{b}"><figcaption>{caption}</figcaption></figure>'


def table(df, cols=None, fmt=None):
    cols = cols or list(df.columns)
    fmt = fmt or {}
    head = "".join(f"<th>{escape(str(c))}</th>" for c in cols)
    body = ""
    for _, r in df.iterrows():
        body += "<tr>" + "".join(f"<td>{fmt[c](r[c]) if c in fmt else escape(str(r[c]))}</td>" for c in cols) + "</tr>"
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def group_table(ind, groupes):
    t = grp[(grp.indicateur == ind) & (grp.groupe.isin(groupes))].copy()
    t["Estimation"] = t.p.map(lambda x: pct(x, 1))
    t["Intervalle à 95 %"] = [ic(a, b, 1) for a, b in zip(t.ic_bas, t.ic_haut)]
    t["Effectif"] = t.n.map(lambda x: num(x))
    t = t.rename(columns={"modalite": "Groupe"})
    return table(t, ["Groupe", "Estimation", "Intervalle à 95 %", "Effectif"])


REPORT_CSS = """
@page { size: A4; margin: 16mm 17mm 15mm 17mm; }
body { font-family: Calibri, 'Segoe UI', sans-serif; font-size: 10.5pt; color: #1F2733; line-height: 1.4; margin: 0; }
h1 { font-family: Cambria, Georgia, serif; font-size: 21pt; color: #14213D; margin: 0 0 4px 0; }
.sub { color: #4A5568; font-size: 10pt; margin-bottom: 12px; border-bottom: 3px solid #14213D; padding-bottom: 8px; }
h2 { font-family: Cambria, Georgia, serif; font-size: 13.5pt; color: #14213D; margin: 18px 0 6px 0; page-break-after: avoid; }
h3 { font-size: 11pt; color: #1F4E79; margin: 12px 0 4px 0; page-break-after: avoid; }
.box { background: #F2F4F7; border-left: 4px solid #1F4E79; padding: 8px 12px; margin: 8px 0; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; margin: 6px 0 10px 0; page-break-inside: avoid; }
th { background: #14213D; color: white; text-align: left; padding: 3px 6px; }
td { border-bottom: 1px solid #D5DAE1; padding: 3px 6px; vertical-align: top; }
figure { margin: 8px 0 12px 0; page-break-inside: avoid; }
figure img { width: 100%; }
figcaption { font-size: 8.5pt; color: #4A5568; }
.pb { page-break-before: always; }
ul, ol { margin: 2px 0 6px 0; padding-left: 20px; }
li { margin-bottom: 3px; }
.small { font-size: 8.5pt; color: #4A5568; }
"""

ok_rows = ctl.copy()
ok_rows["Année"] = ok_rows.annee.astype(int)
ok_rows = ok_rows.rename(columns={"controle": "Contrôle", "attendu": "Attendu", "obtenu": "Obtenu", "resultat": "Résultat"})
n_ok, n_all = int((ctl.resultat == "OK").sum()), len(ctl)
var_line = ""
if var_chk is not None:
    var_line = (f"<p>Second avis sur les erreurs types : les {len(var_chk)} estimations de contrôle (4 indicateurs, ensemble, par sexe et par milieu) "
                f"sont identiques à celles de la bibliothèque samplics (écart maximal {var_chk.ecart_max.max():.0e}). Ce second avis valide le calcul, "
                f"pas la reconstitution des grappes, puisqu'il utilise les mêmes grappes. Celle-ci est contrôlée à part : le seul poids de zone "
                f"retrouve déjà {solid}.</p>")

sens_t = sens.copy()
sens_t["Estimation"] = sens_t.p.map(lambda x: pct(x, 1))
sens_t["Indicateur"] = sens_t.indicateur.map({"bank": "Compte bancaire", "mm": "Argent mobile", "aucun": "Aucun compte"})
sens_t = sens_t.rename(columns={"variante": "Variante"})

eff_t = pd.DataFrame(effects_rows, columns=["Écart observé", "Brut", "À profil égal", "Intervalle à 95 %", "Significatif"])
evo_t = evo.copy()
evo_t["Indicateur"] = evo_t.indicateur.map({"bank": "Compte bancaire", "phone": "Téléphone"})
evo_t["2022"] = evo_t.p_2022.map(lambda x: pct(x, 1))
evo_t["2024"] = evo_t.p_2024.map(lambda x: pct(x, 1))
evo_t["Écart"] = evo_t["diff"].map(lambda x: signed_pt(x, 1))
evo_t["Intervalle de l'écart"] = [f"{signed_pt(a, 1)} à {signed_pt(b, 1)}" for a, b in zip(evo_t.ic_bas, evo_t.ic_haut)]
evo_t["Significatif"] = evo_t.significatif.map({True: "Oui", False: "Non"})
evo_t = evo_t.rename(columns={"modalite": "Groupe"})

cb = codebook[codebook.annee == 2024].rename(columns={"variable_source": "Question", "variable_analyse": "Variable d'analyse", "libelle": "Libellé"})
rc = recodes.rename(columns={"variable_analyse": "Variable", "regle_de_recodage": "Règle"})
sens_dk = float(sens[sens.variante.str.startswith("Sans les")].p.iloc[0])
deff_txt = f"{num(f['deff_bank'], 1)} pour le compte bancaire et {num(f['deff_mm'], 1)} pour l'argent mobile"
mm_half = (f["mm_haut"] - f["mm_bas"]) / 2

critique_items = [
    ("Le libellé « compte bancaire » ne cite pas la microfinance.",
     "Au Bénin, beaucoup d'adultes épargnent ou empruntent dans une caisse ou une institution de microfinance (SFD). "
     "Un enquêté peut ne pas compter ce compte comme « bancaire » : l'accès formel est peut-être sous-estimé. "
     "Proposition : « un compte dans une banque, une caisse ou une institution de microfinance »."),
    ("Un compte est rangé parmi les biens possédés.",
     "La question 90 liste radio, télévision, voiture ou moto, ordinateur, compte bancaire, téléphone portable et compte d'argent mobile. "
     "Elle mesure la possession, pas l'usage : "
     "un compte ouvert et jamais utilisé compte autant qu'un compte actif. Proposition : ajouter « l'avez-vous utilisé ces 30 derniers jours ? »."),
    ("La possession par un proche est bien distinguée.",
     f"La modalité « quelqu'un d'autre dans le ménage en possède » est précieuse : {menage_txt}. Elle ne dit pas si elles utilisent ce compte : "
     f"une question sur l'usage d'un compte partagé compléterait l'information. À garder."),
    ("Aucune question sur les freins.",
     "On sait qui n'a pas de compte, pas pourquoi selon l'enquêté (coût, distance, papiers, confiance). L'analyse « à profil égal » "
     "remplace en partie cette question, sans la valoir. Proposition : une question à choix multiples sur les raisons."),
    ("L'argent mobile n'était pas demandé en 2022.",
     "Impossible de suivre son évolution. Une question posée à chaque vague, avec la même formulation, permettrait une tendance."),
    ("Les « ne sait pas » sont rares mais ambigus.",
     f"{dk_txt} répondent « ne sait pas » ou refusent pour le compte bancaire. On ne sait pas s'ils hésitent sur eux-mêmes ou sur le ménage. "
     f"Les compter comme « non » (règle des tableaux officiels) ou les retirer change peu le résultat : {pct(f['bank'], 1)} contre {pct(sens_dk, 1)}."),
]

html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Rapport méthodologique : qui reste sans compte au Bénin en 2024, et pourquoi ?</title><style>{REPORT_CSS}</style></head><body>
<h1>Qui reste sans compte au Bénin en 2024, et pourquoi ?</h1>
<div class="sub">Rapport méthodologique | Analyse pondérée de l'enquête Afrobaromètre (Bénin, 2024 et 2022) | <span style="white-space:nowrap">{AUTHOR}</span> | {DATE}<br>
Pour : {TO}. Données réelles et publiques.</div>

<div class="box"><b>En bref.</b>
<ul>
<li>{pct(f['mm'])} des adultes ont un compte d'argent mobile à leur nom (de {ic(f['mm_bas'], f['mm_haut'])}), {pct(f['bank'])} un compte bancaire (de {ic(f['bank_bas'], f['bank_haut'])}).</li>
<li>{pct(f['aucun'])} n'ont aucun compte à leur nom ; {pct(f['aucun_rural_f'])} des femmes du milieu rural, {pct(f['aucun_urbain_h'])} des hommes du milieu urbain.</li>
<li>L'écart femmes et hommes sur l'argent mobile ({pt(f['gap_mm'])}) tombe à {pt(f['gap_mm_tel'])}, {gap_tel_sig}, parmi celles et ceux qui ont un téléphone. Chez les femmes, l'écart d'argent mobile va de pair avec un écart de téléphone : {pct(f['phone_f'])} en ont un à leur nom, contre {pct(f['phone_h'])} des hommes.</li>
<li>À profil égal, le plus grand écart oppose les adultes sans instruction à ceux du supérieur ; l'écart entre ville et campagne n'est plus significatif ; les zones sans banque ni microfinance comptent moins de comptes bancaires, sans que le sens du lien soit établi.</li>
<li>De 2022 à 2024, le compte bancaire passe de {pct(f['bank_2022'])} à {pct(f['bank_2024'])} : {bank_evo_txt}.</li>
</ul></div>

<h2>1. La question et la décision</h2>
<p>Un programme d'inclusion financière veut savoir par quel canal atteindre les adultes qui n'ont pas de compte, et qui viser en premier.
Trois questions : combien d'adultes ont un compte, et lequel ? Qui n'en a aucun ? Les écarts observés tiennent-ils encore à profil égal ?
L'enquête ne demande pas aux adultes pourquoi ils n'ont pas de compte : ici, « pourquoi » veut dire ce qui va de pair avec l'absence de compte, à profil égal.</p>

<h2>2. Les données</h2>
<table><tbody>
<tr><td><b>Source</b></td><td>Afrobaromètre, enquêtes Bénin série 10 (2024) et série 9 (2022), partenaire national IREG. Fichiers publics, téléchargés sans inscription ; usage libre avec citation de la source.</td></tr>
<tr><td><b>Terrain</b></td><td>2024 : {terrain}, d'après les dates d'entretien du fichier (le résumé officiel indique du 29 janvier au 9 février). 2022 : du {date_fr(f['terrain_debut_2022'])} au {date_fr(f['terrain_fin_2022'])}.</td></tr>
<tr><td><b>Population</b></td><td>Adultes de 18 ans et plus, {num(f['n'])} entretiens en face à face par vague, en français et en langues nationales.</td></tr>
<tr><td><b>Une ligne</b></td><td>Un adulte interrogé.</td></tr>
<tr><td><b>Questions utilisées</b></td><td>Q90E compte bancaire, Q90F téléphone portable, Q90G compte d'argent mobile (2024 seulement), sexe, âge, instruction, emploi principal, manque de revenus en espèces, département, milieu, présence d'une banque ou d'une microfinance dans la zone (observée par l'enquêteur).</td></tr>
<tr><td><b>Ce qui manque</b></td><td>L'usage des comptes, les comptes de microfinance nommés comme tels, le revenu, les raisons de ne pas avoir de compte.</td></tr>
</tbody></table>

<h2>3. Le plan de sondage, et pourquoi il change les marges d'erreur</h2>
<p>Afrobaromètre tire d'abord des zones de dénombrement (ZD) dans chaque département et chaque milieu, puis 8 adultes par zone. Deux adultes d'une même zone se ressemblent plus que deux adultes pris au hasard :
l'échantillon contient donc moins d'information qu'un tirage simple de {num(f['n'])} personnes. Le poids national <i>withinwt_hh</i> corrige les différences de probabilité de tirage.</p>
<p><b>Les grappes ne sont pas dans le fichier public.</b> Je les ai reconstituées : les 8 adultes d'une zone partagent les mêmes observations de terrain (variables EA_*), la même commune, le même milieu et le même poids de zone.
La combinaison donne exactement {int(f['n_grappes'])} grappes de 8, chacune dans une seule strate, avec au moins 2 grappes par strate ({int(f['n_strates'])} strates).</p>
<p>Conséquence : l'effet de plan vaut {deff_txt}. Sur l'argent mobile, la marge réelle est de ±{num(mm_half * 100, 1)} points, plus large que les ±3 points annoncés par Afrobaromètre, qui correspondent au calcul d'un tirage simple pour une proportion de 50 %.</p>
<p><b>Méthodes.</b> Proportions et écarts entre groupes : linéarisation de Taylor, en traitant chaque sous-groupe comme un domaine (toutes les grappes restent dans le calcul).
Écarts « à profil égal » : régression logistique pondérée, puis écart moyen des probabilités prédites ; intervalle par jackknife (une grappe retirée à la fois, {n_reps} répétitions).
Évolution 2022 à 2024 : deux échantillons indépendants, variances additionnées.</p>

<h2>4. Contrôles de qualité</h2>
<p>{n_ok} contrôles sur {n_all} réussis. Les plus importants : les {n_official} pourcentages publiés par Afrobaromètre dans son résumé officiel des résultats sont retrouvés au dixième près, ce qui valide la pondération et les recodages.</p>
{table(ok_rows, ["Année", "Contrôle", "Attendu", "Obtenu", "Résultat"])}
{var_line}
<h3>Sensibilité aux choix de traitement</h3>
{table(sens_t, ["Indicateur", "Variante", "Estimation"])}
<p class="small">Le poids de zone (ancien poids) et l'absence de pondération donnent des niveaux proches ; le poids withinwt_hh est retenu car c'est celui des chiffres officiels.</p>

<h2 class="pb">5. Résultats</h2>
<h3>5.1 L'argent mobile a pris l'avance sur la banque</h3>
{img("01_niveaux_2024.png", "Part des adultes qui possèdent à leur nom chaque produit, 2024.")}
<p>{pct(f['mm_seul'])} des adultes ont l'argent mobile sans compte bancaire, {pct(f['les_deux'])} ont les deux. {pct(bank_with_mm)} des titulaires d'un compte bancaire ont aussi l'argent mobile : la banque s'ajoute au téléphone, elle ne le remplace pas.</p>
<h3>5.2 Les femmes : le téléphone d'abord</h3>
{img("02_genre_telephone.png", "Téléphone et argent mobile selon le sexe, 2024.")}
<p>Les femmes ont moins souvent un téléphone à leur nom ({pct(f['phone_f'])} contre {pct(f['phone_h'])}). Parmi les adultes qui en ont un, l'écart sur l'argent mobile n'est plus que de {pt(f['gap_mm_tel'])}
(intervalle de {signed_pt(f['gap_mm_tel_bas'])} à {signed_pt(f['gap_mm_tel_haut'])}). Sans téléphone, seules {pct(f['mm_sanstel_f'])} des femmes ont l'argent mobile. {menage_txt}.</p>
<p>{compte_txt} Pour la banque, l'écart femmes et hommes reste présent à profil égal ({signed_pt(f['eff_bank_femme'])}).</p>

<h3>5.3 Qui n'a aucun compte</h3>
{img("03_sans_compte_instruction.png", "Part des adultes sans aucun compte selon l'instruction, 2024.")}
{group_table("aucun", ["sexe", "milieu", "age_groupe", "activite", "sexe_milieu"])}

<h3>5.4 Par département</h3>
{img("04_sans_compte_departements.png", "Part des adultes sans aucun compte par département, 2024.")}
<p>Chaque département est comparé au reste du pays par un écart linéarisé. {liste(high_names)} comptent nettement plus d'adultes sans compte ({", ".join(f"{h} {signed_pt(dep.loc[h, 'diff'])}" for h in high_names)} par rapport au reste du pays){(" ; " + liste(low) + " nettement moins") if low else ""}.
{unsure_txt()} Avec {reg_n}, seuls les grands écarts sont lisibles ; l'ordre exact des départements ne l'est pas.</p>

<h2>6. Pourquoi : les écarts à profil égal</h2>
{img("05_ecarts_profil_egal.png", "Écart brut et écart à profil égal, en points de pourcentage, 2024.")}
{table(eff_t)}
<p class="small">{STAR} Profil égal : {PROFIL}.</p>
<ul>
<li><b>Instruction.</b> Le plus grand écart à profil égal oppose les adultes sans instruction à ceux du supérieur ({n_sup} adultes), pour la banque comme pour l'argent mobile. L'instruction résume sans doute aussi le revenu, le métier et l'aisance avec l'écrit : association, pas cause démontrée.</li>
<li><b>Milieu.</b> L'écart entre ville et campagne ({signed_pt(f['eff_mm_rural_brut'])} brut sur l'argent mobile) se réduit à {signed_pt(f['eff_mm_rural'])} à profil égal (de {signed_pt(f['eff_mm_rural_bas'])} à {signed_pt(f['eff_mm_rural_haut'])}), écart {sig(f['eff_mm_rural_bas'], f['eff_mm_rural_haut'])}. Il se réduit quand on tient compte de l'instruction, de l'activité et du département ; aucune décomposition ne dit quelle part revient à chacun. Non significatif ne veut pas dire nul.</li>
<li><b>Sexe.</b> Pour l'argent mobile, l'écart à profil égal ({signed_pt(f['eff_mm_femme'])}) tombe à {signed_pt(f['eff_mm_femme_tel'])}, {sig(f['eff_mm_femme_tel_bas'], f['eff_mm_femme_tel_haut'])}, quand on ajoute le téléphone au modèle. Prudence : le téléphone est une étape vers l'argent mobile (le compte est lié à une puce), pas un simple facteur de contexte. Le contrôler montre où se situe l'écart, pas sa cause ; il peut même fausser la comparaison, car avoir un téléphone dépend aussi du sexe et de facteurs non mesurés.</li>
<li><b>Proximité.</b> Les adultes d'une zone sans banque ni microfinance ont moins souvent un compte bancaire, même à profil égal ({signed_pt(f['eff_bank_zd'])}). Le sens du lien n'est pas établi : les agences s'installent aussi là où sont les clients.</li>
<li><b>Manque d'argent liquide.</b> Il ne va pas de pair avec moins d'argent mobile à profil égal ({signed_pt(f['eff_mm_pauvre'], 1)}, {sig(f['eff_mm_pauvre_bas'], f['eff_mm_pauvre_haut'])}).</li>
</ul>

<h2>7. Évolution de 2022 à 2024</h2>
{img("06_evolution_2022_2024.png", "Compte bancaire et téléphone, 2022 et 2024.")}
{table(evo_t, ["Indicateur", "Groupe", "2022", "2024", "Écart", "Intervalle de l'écart", "Significatif"])}
<p>{evo_txt} Les autres écarts restent dans la marge d'erreur de deux enquêtes de {num(f['n'])} adultes.</p>

<h2>8. Revue critique du questionnaire</h2>
<ol>{"".join(f"<li><b>{t}</b> {x}</li>" for t, x in critique_items)}</ol>

<h2>9. Recommandations</h2>
<ol>
<li><b>S'appuyer sur l'argent mobile, le canal qui atteint déjà {pct(f['mm'])} des adultes.</b> Tester épargne et petit crédit auprès des {pct(f['mm_seul'])} d'adultes qui ont l'argent mobile sans banque. L'enquête ne mesure pas cette demande : le pilote doit la vérifier. Indicateur : part des titulaires qui épargnent par ce canal. Test : quelques communes pilotes comparées à des communes semblables.</li>
<li><b>Pour les femmes, commencer par le téléphone.</b> Un téléphone et un compte à leur nom pour les {pct(1 - f['phone_f'])} de femmes qui n'en ont pas. Indicateur : part des femmes avec téléphone et compte à leur nom. Test : tirage au sort des villages servis en premier.</li>
<li><b>Concentrer les agents de terrain</b> dans {liste(high_names)} et auprès des adultes sans instruction. Indicateur : part des adultes sans aucun compte, suivie à chaque vague.</li>
<li><b>Mesurer l'usage.</b> Ajouter à la prochaine enquête les comptes de microfinance, l'usage sur 30 jours et les raisons de ne pas avoir de compte.</li>
</ol>

<h2>10. Limites</h2>
<ul>
<li>Possession déclarée, pas usage ; les comptes de microfinance ne sont pas clairement comptés.</li>
<li>Associations, pas causes : « à profil égal » ne tient compte que des variables mesurées.</li>
<li>Départements : {reg_n}, intervalles larges.</li>
<li>Grappes reconstituées, pas fournies : la reconstitution est cohérente avec le plan publié ({int(f['n_grappes'])} grappes de 8), mais reste une reconstitution.</li>
<li>Afrobaromètre est une enquête d'opinion et de conditions de vie, pas une enquête financière spécialisée.</li>
</ul>

<h2 class="pb">Annexe A. Dictionnaire des variables (2024)</h2>
{table(cb, ["Question", "Variable d'analyse", "Libellé"])}
<h3>Règles de recodage</h3>
{table(rc, ["Variable", "Règle"])}
<h2>Annexe B. Relancer l'analyse</h2>
<p>Depuis un clone du dépôt : <code>pip install -r requirements.txt</code>, puis <code>python scripts/run_all.py</code>.
Le script télécharge les fichiers publics, vérifie leurs empreintes, prépare les données, contrôle la qualité, estime, dessine les graphiques et construit ces livrables.</p>
</body></html>"""


def build_report(pdf_path, page_html):
    work = pdf_path.parent / "_rapport_tmp"
    work.mkdir(exist_ok=True)
    page = work / "rapport.html"
    page.write_text(page_html, encoding="utf-8")
    if pdf_path.exists():
        pdf_path.unlink()
    subprocess.run([str(EDGE), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={work / 'profil'}", f"--print-to-pdf={pdf_path}", page.as_uri()],
                   check=True, capture_output=True, timeout=180)
    for _ in range(60):
        if pdf_path.exists() and pdf_path.stat().st_size > 0:
            break
        time.sleep(1)
    time.sleep(2)
    shutil.rmtree(work, ignore_errors=True)
    if not pdf_path.exists():
        raise SystemExit("Le rapport PDF n'a pas été produit par Edge.")


head, body = html.split("</style></head>", 1)
html = head + "</style></head>" + nb(body)
if CAN_BUILD:
    build_report(REPORT, html)
else:
    print("Edge, Node ou PowerPoint absents : support, note et rapport non reconstruits (les versions du dépôt restent valables).")

# ------------------------------------------------------------------ 4. documents lisibles sur GitHub
DOCS.mkdir(exist_ok=True)
lines = ["# Journal des contrôles", "",
         f"Produit par `scripts/build_deliverables.py` à partir de `tables/00_controles.csv`. {n_ok} contrôles sur {n_all} réussis.", "",
         "| Année | Contrôle | Attendu | Obtenu | Résultat |", "|---|---|---|---|---|"]
lines += [f"| {int(r.annee)} | {r.controle} | {r.attendu} | {r.obtenu} | {r.resultat} |" for r in ctl.itertuples()]
if var_chk is not None:
    lines += ["", "## Second avis sur les erreurs types", "",
              f"Les {len(var_chk)} estimations de contrôle sont identiques à celles de la bibliothèque samplics "
              f"(écart maximal {var_chk.ecart_max.max():.0e}). Détail : `tables/00b_verification_variance.csv`."]
lines += ["", "## Sensibilité", "", "| Indicateur | Variante | Estimation |", "|---|---|---|"]
lines += [f"| {r.Indicateur} | {r.Variante} | {r.Estimation} |" for r in sens_t.itertuples()]
(DOCS / "journal_des_controles.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

crit = ["# Revue critique du questionnaire", "",
        "Questionnaire Afrobaromètre Bénin 2024, question 90 (biens possédés). Produit par `scripts/build_deliverables.py`.", ""]
crit += [f"{i}. **{t}** {x}" for i, (t, x) in enumerate(critique_items, 1)]
(DOCS / "revue_critique_questionnaire.md").write_text("\n".join(crit).replace(" ", " ") + "\n", encoding="utf-8")
print("Livrables écrits :" if CAN_BUILD else "Documents de docs/ écrits.", *([DECK.name, NOTE.name, REPORT.name] if CAN_BUILD else []))
