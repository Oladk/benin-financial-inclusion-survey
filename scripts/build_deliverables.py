"""Construit les livrables à partir des tableaux de tables/.

Les chiffres viennent tous des tableaux. Seuls quatre faits externes sont écrits à la main, avec leur source :
la période de terrain du résumé officiel, la marge de ±3 points annoncée, la liste de la question 90 et les chiffres Findex.
Règle d'écriture : langage simple, un titre qui se comprend seul, « mobile money » (le mot employé au Bénin).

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
DATE = "24 décembre 2026"
# Autre enquête : Banque mondiale, Global Findex 2024 (1 000 personnes de 15 ans et plus, 8 septembre au 1er octobre 2024).
# Indicateurs mobileaccount.t.d, fiaccount.t.d et account.t.d de l'API de la Banque mondiale, lus le 24/12/2026.
FX_MM, FX_BANK, FX_COMPTE = 0.449, 0.199, 0.518
AUTHOR = "Ronald Oladé Dossou-Kohi"
TO = "Responsable d'un programme d'inclusion financière au Bénin (mission fictive)"
M = "−"  # vrai signe moins
COMPARABLES = "même sexe, même âge, mêmes études, même métier, même département, même milieu, et qui manquent aussi souvent d'argent liquide"
STAR = "* Écart observé parmi les personnes qui ont un téléphone."
NB = [(" :", " :"), (" ;", " ;"), (" ?", " ?"), (" %", " %"), ("« ", "« "), (" »", " »")]
NOMS = {"Homme": "Hommes", "Femme": "Femmes", "Urbain": "Ville", "Rural": "Campagne", "Ensemble": "Tout le pays",
        "Homme, urbain": "Hommes en ville", "Homme, rural": "Hommes à la campagne",
        "Femme, urbain": "Femmes en ville", "Femme, rural": "Femmes à la campagne"}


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
    return s + (" point" if v < 2 else " points")


def signed_pt(x, d=0):
    return (M if x < 0 else "+") + pt(x, d)


def sure(lo, hi):
    """Un écart est « sûr » quand toute sa marge d'erreur est du même côté de zéro."""
    return lo > 0 or hi < 0


def sure_txt(lo, hi):
    return "un écart sûr" if sure(lo, hi) else "trop petit pour être sûr"


def ic(lo, hi, d=0):
    return f"de {pct(lo, d)} à {pct(hi, d)}"


def marge(lo, hi, d=0):
    return f"de {signed_pt(lo, d)} à {signed_pt(hi, d)}"


def date_fr(s):
    y, m, d = s.split("-")
    mois = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
    return f"{int(d)} {mois[int(m) - 1]} {y}"


def g(ind, groupe, modalite, col="p"):
    r = grp[(grp.indicateur == ind) & (grp.groupe == groupe) & (grp.modalite == modalite)]
    return float(r[col].iloc[0])


def liste(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " et " + xs[-1]


ART = {"Atacora": "l'Atacora", "Alibori": "l'Alibori", "Atlantique": "l'Atlantique", "Ouémé": "l'Ouémé",
       "Borgou": "le Borgou", "Mono": "le Mono", "Zou": "le Zou", "Littoral": "le Littoral", "Couffo": "le Couffo",
       "Plateau": "le Plateau", "Donga": "la Donga", "Collines": "les Collines"}


def deps(xs, cap=False):
    """Liste de départements avec leur article : « l'Atacora, le Borgou et l'Alibori »."""
    s = liste([ART.get(x, x) for x in xs])
    return s[0].upper() + s[1:] if cap else s


# départements nettement au-dessus ou en dessous du reste du pays (écart sûr à 95 %)
nat = f["aucun"]
reg = grp[(grp.indicateur == "aucun") & (grp.groupe == "region")].sort_values("p", ascending=False)
is_high = pd.Series([bool(dep.loc[r, "significatif"]) and dep.loc[r, "diff"] > 0 for r in reg.modalite], index=reg.index)
high_names = reg.modalite[is_high].tolist()
low = [r for r in reg.modalite if dep.loc[r, "significatif"] and dep.loc[r, "diff"] < 0]
limite = reg[(~is_high) & (reg.p > nat + 0.10)]     # au-dessus du pays, mais écart pas sûr
FINDEX_TXT = (f"Selon Afrobaromètre (début 2024), {pct(f['mm'])} des adultes ont mobile money et {pct(f['aucun'])} n'ont ni banque ni mobile money. "
          f"Selon la Banque mondiale (enquête Findex, septembre 2024), {pct(FX_MM)} ont mobile money et {pct(1 - FX_COMPTE)} n'ont aucun compte. "
              "Les deux enquêtes sont proches pour la banque (21 % et 20 %). L'écart vient surtout de mobile money. "
              "Raisons possibles : Afrobaromètre demande si on possède un compte, Findex si on s'en est servi dans l'année ; "
              "les personnes interrogées par Afrobaromètre sont plus instruites. L'âge n'explique presque rien : chez les 25 ans et plus, "
              "l'écart reste de 27 points. Nous ne savons pas quel chiffre est le plus juste. "
              "Vrai dans les deux : mobile money dépasse la banque, et les femmes en ont moins que les hommes.")
NORD_TXT = (f"Dans l'Alibori, l'Atacora, le Borgou et la Donga réunis, {pct(f['aucun_nord'])} des adultes n'ont ni banque ni mobile money "
            f"(entre {pct(f['aucun_nord_bas'])} et {pct(f['aucun_nord_haut'])}), contre {pct(f['aucun_reste'])} ailleurs.")


def regline(name):
    return f"{name} {pct(reg[reg.modalite == name].p.iloc[0])}"


def unsure_txt():
    if limite.empty:
        return ""
    noms = liste([f"{ART[r.modalite]} ({pct(r.p)})" for r in limite.itertuples()])
    return f"{noms[0].upper() + noms[1:]} le sont peut-être aussi, mais trop peu de villages y ont été visités pour l'affirmer."


terrain = f"du {date_fr(f['terrain_debut'])} au {date_fr(f['terrain_fin'])}"
n_official = int(ctl.controle.str.startswith("Chiffre officiel").sum())
n_dk = int(ctl[ctl.controle.str.contains("ne sait pas") & (ctl.annee == 2024)].obtenu.iloc[0].split(" ")[0])
dk_txt = f"{n_dk} adultes sur {num(f['n'])} ({pct(n_dk / f['n'], 1)})"
n_reg_min, n_reg_max = int(grp[grp.groupe == "region"].n.min()), int(grp[grp.groupe == "region"].n.max())
reg_n = f"{n_reg_min} à {n_reg_max} personnes interrogées par département"
n_reps = int(eff.replications.iloc[0])
n_tot = num(f["n"])
bank_with_mm = f["les_deux"] / f["bank"]
gap_tel_txt = sure_txt(f["gap_mm_tel_bas"], f["gap_mm_tel_haut"])
gap_reste = f["mm_h"] - f["mm_f_si_tel_h"]          # écart qui resterait si les femmes avaient autant de téléphones
gap_part_tel = f["mm_f_si_tel_h"] - f["mm_f"]       # part de l'écart qui va avec l'écart de téléphone
compte_txt = (f"Un calcul simple aide à voir l'ordre de grandeur. Si les femmes avaient autant de téléphones que les hommes, "
              f"en gardant leur propre taux de mobile money avec et sans téléphone, l'écart passerait de {pt(f['gap_mm'])} à {pt(gap_reste)}. "
              f"Environ {pt(gap_part_tel)} sur {pt(f['gap_mm'])} vont donc avec l'écart de téléphone. C'est un calcul de répartition, "
              f"pas la preuve d'une cause.")
menage_txt = (f"{pct(f['mm_autre_menage_f'])} des femmes n'ont pas de compte mobile money à leur nom mais vivent avec quelqu'un "
              f"qui en a un, contre {pct(f['mm_autre_menage_h'])} des hommes")
n_sup = int(grp[(grp.indicateur == "aucun") & (grp.groupe == "instruction") & (grp.modalite == "Supérieur")].n.iloc[0])
solid = ctl[ctl.controle.str.startswith("Autre méthode") & (ctl.annee == 2024)].obtenu.iloc[0]
EVO_LAB = {"bank": "compte bancaire", "phone": "téléphone"}
evo_sig = evo[evo.significatif]
if evo_sig.empty:
    evo_txt = f"Aucune des {len(evo)} comparaisons ne montre une hausse sûre."
else:
    names = [f"{EVO_LAB[r.indicateur]} ({NOMS.get(r.modalite, r.modalite).lower()})" for r in evo_sig.itertuples()]
    evo_txt = (f"Sur {len(evo)} comparaisons, {len(evo_sig)} seule{'s' if len(evo_sig) > 1 else ''} montre{'nt' if len(evo_sig) > 1 else ''} "
               f"un écart sûr : {liste(names)}. Quand on fait {len(evo)} comparaisons, un seul écart « sûr » peut venir du hasard : il reste à confirmer.")
bank_evo_txt = ("une hausse trop petite pour être sûre, qui reste dans la marge d'erreur" if not f["bank_evo_signif"]
                else "une hausse sûre, plus grande que la marge d'erreur")
SRC = (f"Source : Afrobaromètre, Bénin 2024 ({n_tot} adultes interrogés {terrain}). Chiffres corrigés pour représenter tout le pays ; "
       f"fourchettes justes 95 fois sur 100.")
FOOT = "Inclusion financière au Bénin, 2024 | Données réelles et publiques (Afrobaromètre) | Mission fictive"

# ------------------------------------------------------------------ 1. support PowerPoint
effects_rows = []
for y, v, tel, lab in [("mm", "sexe", False, "Mobile money : femmes comparées aux hommes"),
                       ("mm", "sexe", True, "Mobile money : femmes comparées aux hommes, en tenant compte aussi du téléphone*"),
                       ("mm", "milieu", False, "Mobile money : campagne comparée à la ville"),
                       ("mm", "instruction", False, "Mobile money : aucune école comparée aux études supérieures"),
                       ("bank", "sexe", False, "Banque : femmes comparées aux hommes"),
                       ("bank", "milieu", False, "Banque : campagne comparée à la ville"),
                       ("bank", "banque_dans_zd", False, "Banque : zone sans banque ni microfinance, comparée à une zone qui en a une"),
                       ("bank", "instruction", False, "Banque : aucune école comparée aux études supérieures")]:
    r = eff[(eff.indicateur == y) & (eff.variable == v) & (eff.controle_telephone == tel)].iloc[0]
    brut = f["gap_mm_tel"] if tel else r.ecart_brut
    effects_rows.append([lab, signed_pt(brut), signed_pt(r.effet_profil_egal),
                         marge(r.ic_bas, r.ic_haut), "Oui" if r.significatif else "Non"])
EFF_HEAD = ["Qui est comparé", "Écart observé", "Écart entre personnes comparables", "Marge d'erreur", "Écart sûr ?"]
rural = eff[(eff.indicateur == "mm") & (eff.variable == "milieu")].iloc[0]
LECTURE = (f"Lecture : à la campagne, {pt(rural.ecart_brut)} de moins ont mobile money qu'en ville. Entre personnes comparables, "
           f"il reste {pt(rural.effet_profil_egal)}, {sure_txt(rural.ic_bas, rural.ic_haut)}.")


def para(text):
    return {"text": text, "p": True}


spec = {
    "meta": {"title": "Inclusion financière au Bénin en 2024 : qui n'a toujours ni banque ni mobile money",
             "author": AUTHOR, "footer": FOOT},
    "slides": [
        {"type": "title", "title": "Au Bénin, mobile money touche bien plus d'adultes que la banque",
         "subtitle": "Qui n'a toujours ni banque ni mobile money en 2024 ? Analyse de l'enquête Afrobaromètre auprès de 1 200 adultes",
         "note": f"Pour : {TO}. Données réelles et publiques. {DATE}."},
        {"type": "stats", "title": "Un adulte sur quatre n'a ni compte bancaire ni compte mobile money",
         "stats": [
             {"value": pct(f["mm"]), "label": "ont un compte mobile money à leur nom", "tone": "bleu"},
             {"value": pct(f["bank"]), "label": "ont un compte bancaire à leur nom", "tone": "nuit"},
             {"value": pct(f["aucun"]), "label": "n'ont ni l'un ni l'autre", "tone": "mauvais"},
             {"value": pct(f["aucun_rural_f"]), "label": "des femmes qui vivent à la campagne n'ont ni banque ni mobile money", "tone": "mauvais"}],
         "takeaway": (f"Plus de la moitié des adultes ({pct(f['mm_seul'])}) ont un compte mobile money mais pas de compte bancaire. "
                      f"Aujourd'hui, c'est surtout par le téléphone que les gens ont un compte."),
         "source": SRC},
        {"type": "process", "title": "Comment ces chiffres ont été obtenus",
         "hSize": 13, "tSize": 11,
         "steps": [
             {"h": "Les données", "t": f"Enquête Afrobaromètre au Bénin, en 2024 et en 2022 : {n_tot} adultes chaque fois. Fichiers publics, jamais modifiés."},
             {"h": "Le tirage", "t": f"L'enquête interroge 8 adultes dans chacun des {int(f['n_grappes'])} quartiers ou villages tirés au sort. Les marges d'erreur en tiennent compte."},
             {"h": "La vérification", "t": f"J'ai retrouvé exactement les {n_official} pourcentages publiés par Afrobaromètre : le fichier est bien lu.", "focus": True},
             {"h": "La marge d'erreur", "t": "Chaque chiffre est donné avec sa fourchette. Un écart n'est dit « sûr » que s'il dépasse cette marge."},
             {"h": "Comparer ce qui est comparable", "t": "Pour voir si un écart tient encore, on compare des personnes semblables : même âge, mêmes études, même métier, même lieu."}],
         "source": "Méthode détaillée dans le rapport joint."},
        {"type": "chart", "title": "Trois adultes sur quatre ont un compte mobile money, un sur cinq a un compte bancaire",
         "chart": {"kind": "barH", "pct": True,
                   "labels": ["N'ont aucun des deux comptes", "Ont un compte bancaire", "Ont un compte mobile money", "Ont un téléphone portable"],
                   "series": [{"name": "2024", "values": [round(lv.loc[k, "p"], 4) for k in ["aucun", "bank", "mm", "phone"]]}],
                   "highlight": ["N'ont aucun des deux comptes"], "highlightTone": "mauvais", "baseTone": "bleu", "valMax": 1},
         "heading": "En clair", "boxSize": 11.5,
         "bullets": [para(f"{pct(f['mm'])} des adultes ont un compte mobile money à leur nom. Avec la marge d'erreur, c'est entre {pct(f['mm_bas'])} et {pct(f['mm_haut'])}."),
                     para(f"{pct(f['bank'])} ont un compte bancaire (entre {pct(f['bank_bas'])} et {pct(f['bank_haut'])})."),
                     para(f"Presque tous ceux qui ont un compte bancaire ont aussi mobile money ({pct(bank_with_mm)})."),
                     para(f"{pct(f['aucun'])} n'ont aucun des deux : un adulte sur quatre.")],
         "source": SRC},
        {"type": "chart", "title": "Une autre enquête donne un chiffre plus bas pour mobile money",
         "chart": {"kind": "bar", "pct": True,
                   "labels": ["Ont mobile money", "Ont un compte en banque", "N'ont aucun de ces comptes"],
                   "series": [{"name": "Afrobaromètre, début 2024", "tone": "bleu", "values": [round(f["mm"], 4), round(f["bank"], 4), round(f["aucun"], 4)]},
                              {"name": "Findex (Banque mondiale), septembre 2024", "tone": "neutre", "values": [FX_MM, FX_BANK, 1 - FX_COMPTE]}],
                   "valMax": 1},
         "heading": "Comment le lire", "boxSize": 10.5,
         "bullets": [para("Les deux enquêtes sont proches pour la banque. L'écart vient surtout de mobile money."),
                     para("Raisons possibles : Afrobaromètre demande si on possède un compte, Findex si on s'en est servi dans l'année. Les personnes interrogées par Afrobaromètre sont aussi plus instruites."),
                     para("Nous ne savons pas quel chiffre est le plus juste."),
                     para("Vrai dans les deux : mobile money dépasse la banque, et les femmes en ont moins que les hommes.")],
         "source": "Sources : Afrobaromètre, Bénin 2024 (18 ans et plus) ; Banque mondiale, Global Findex 2024 (15 ans et plus). Chez Findex, le compte en banque inclut la microfinance."},
        {"type": "chart", "title": f"Moins de femmes ont mobile money ; parmi celles qui ont un téléphone, l'écart avec les hommes tombe à {pt(f['gap_mm_tel'])}",
         "chart": {"kind": "bar", "pct": True,
                   "labels": ["Ont un téléphone à leur nom", "Ont un compte mobile money", "Ont mobile money, parmi ceux qui ont un téléphone"],
                   "series": [{"name": "Hommes", "tone": "bleu", "values": [round(f["phone_h"], 4), round(f["mm_h"], 4), round(f["mm_tel_h"], 4)]},
                              {"name": "Femmes", "tone": "neutre", "values": [round(f["phone_f"], 4), round(f["mm_f"], 4), round(f["mm_tel_f"], 4)]}],
                   "valMax": 1},
         "heading": "Ce que ça veut dire", "boxSize": 11,
         "bullets": [para(f"{pct(f['mm_h'])} des hommes ont mobile money, contre {pct(f['mm_f'])} des femmes : {pt(f['gap_mm'])} d'écart."),
                     para(f"Mais les femmes ont aussi moins souvent un téléphone : {pct(f['phone_f'])} contre {pct(f['phone_h'])}."),
                     para(f"Parmi les personnes qui ont un téléphone, l'écart n'est plus que de {pt(f['gap_mm_tel'])} "
                          f"({pct(f['mm_tel_f'])} contre {pct(f['mm_tel_h'])}), {gap_tel_txt}."),
                     para(f"Pour mobile money, l'écart entre femmes et hommes va surtout avec l'écart de téléphone. Pour la banque, un écart sûr demeure entre "
                          f"personnes comparables ({pt(f['eff_bank_femme'])} de moins pour les femmes).")],
         "source": SRC},
        {"type": "chart", "title": "Près d'un adulte sur deux qui n'est pas allé à l'école n'a ni banque ni mobile money",
         "chart": {"kind": "barH", "pct": True, "labels": ["Études supérieures", "Collège ou lycée", "École primaire", "Aucune école"],
                   "series": [{"name": "Ni banque ni mobile money", "values": [round(g("aucun", "instruction", m), 4) for m in ["Supérieur", "Secondaire", "Primaire", "Aucune"]]}],
                   "highlight": ["Aucune école"], "highlightTone": "mauvais", "baseTone": "bleu", "valMax": 0.6},
         "heading": "Le plus grand écart", "boxSize": 11,
         "bullets": [para(f"Sans école, {pct(f['aucun_sans_instruction'])} n'ont ni banque ni mobile money. Avec des études supérieures, {pct(f['aucun_superieur'])}."),
                     para(f"Même entre personnes semblables (même âge, même métier, même lieu...), ceux qui ne sont pas allés à l'école ont "
                          f"{pt(f['eff_mm_instr'])} de moins de chances d'avoir mobile money que ceux qui ont fait des études supérieures."),
                     para("Les études vont souvent avec le revenu et l'aisance à lire, que l'enquête ne mesure pas : c'est un lien, pas forcément une cause.")],
         "source": "Aucune école : aucune scolarité ou seulement une école informelle. " + SRC},
        {"type": "chart", "title": f"Le nord est le plus en retard : {pct(f['aucun_nord'])} des adultes sans banque ni mobile money, contre {pct(f['aucun_reste'])} ailleurs",
         "chart": {"kind": "barH", "pct": True, "labels": reg.modalite.tolist()[::-1],
                   "series": [{"name": "Ni banque ni mobile money", "values": [round(x, 4) for x in reg.p.tolist()[::-1]]}],
                   "highlight": high_names, "highlightTone": "mauvais", "baseTone": "bleu", "valMax": 0.7},
         "heading": "Par département", "boxSize": 11,
         "bullets": [para(NORD_TXT + " Ce groupe a été formé après avoir vu les résultats."),
                     para(f"Pris seul, seul {deps(high_names)} ({', '.join(pct(reg[reg.modalite == h].p.iloc[0]) for h in high_names)}) est nettement au-dessus du reste du pays."),
                     para(unsure_txt())],
         "source": "En rouge : écart sûr avec le reste du pays, en tenant compte des douze comparaisons. " + SRC},
        {"type": "table", "title": "Entre personnes comparables, l'écart lié aux études reste très fort ; celui entre ville et campagne devient incertain",
         "header": EFF_HEAD, "rows": effects_rows, "colW": [3.7, 1.05, 1.5, 1.85, 0.9], "fontSize": 10.5,
         "source": f"{LECTURE} Personnes comparables : même sexe, âge, études, métier, lieu et manque d'argent liquide. {STAR}"},
        {"type": "chart", "title": "De 2022 à 2024, pas de hausse sûre pour la banque ni pour le téléphone",
         "chart": {"kind": "bar", "pct": True, "labels": ["Ont un téléphone portable", "Ont un compte bancaire"],
                   "series": [{"name": "2022", "tone": "neutre", "values": [round(f["phone_2022"], 4), round(f["bank_2022"], 4)]},
                              {"name": "2024", "tone": "bleu", "values": [round(f["phone_2024"], 4), round(f["bank_2024"], 4)]}],
                   "valMax": 1},
         "heading": "En clair", "boxSize": 10.5,
         "bullets": [para(f"Compte bancaire : {pct(f['bank_2022'])} en 2022, {pct(f['bank_2024'])} en 2024. Téléphone : {pct(f['phone_2022'])} puis {pct(f['phone_2024'])}."),
                     para(f"Pour tout le pays, ces hausses restent dans la marge d'erreur : avec {n_tot} personnes interrogées, on ne peut pas affirmer qu'il y a eu une vraie hausse."),
                     para(evo_txt),
                     para("La question sur mobile money n'a pas été posée en 2022 : impossible de voir son évolution.")],
         "source": f"Source : Afrobaromètre, Bénin 2022 et 2024, deux enquêtes de {n_tot} adultes chacune."},
        {"type": "twocol", "title": "Le questionnaire dit qui a un compte, pas qui s'en sert",
         "left": {"heading": "Ce qu'il mesure bien",
                  "bullets": ["Il distingue le compte à son nom du compte d'un autre membre de la famille.",
                              "Il pose la même question pour la banque, mobile money et le téléphone.",
                              f"Presque tout le monde répond : seulement {n_dk} personnes sur {n_tot} disent « je ne sais pas » pour la banque."]},
         "right": {"heading": "Ce qu'il faudrait ajouter",
                   "bullets": ["Les comptes de microfinance (caisses d'épargne et de crédit), qui ne sont pas cités.",
                               "Si la personne s'est servie de son compte ces 30 derniers jours.",
                               "Pourquoi la personne n'a pas de compte : coût, distance, papiers, confiance.",
                               "La question sur mobile money à chaque enquête, pour suivre son évolution."]},
         "source": "Revue complète du questionnaire dans le rapport joint."},
        {"type": "table", "title": "Quatre actions, chacune avec un moyen de vérifier qu'elle marche",
         "header": ["Action", "Pour qui", "Ce qu'on suit", "Comment savoir si ça marche"],
         "rows": [["Ouvrir un premier compte", f"Ceux qui n'ont ni banque ni mobile money. {pct(f['sans_sans_tel'])} n'ont pas de téléphone à eux : pour eux, commencer par le téléphone",
                   "Part des adultes avec un téléphone et un compte à leur nom", "Comparer avec des villages pas encore servis"],
                  ["Viser d'abord les femmes", f"{pct(f['sans_femmes'])} des adultes sans compte sont des femmes",
                   "Part des femmes avec un compte à leur nom", "Tirer au sort les villages servis en premier"],
                  ["Commencer par le nord", f"{pct(f['adultes_nord'])} des adultes du pays, mais {pct(f['sans_nord'])} de ceux qui n'ont pas de compte",
                   "Ouvertures de comptes dans les quatre départements", "Suivre les ouvertures dans les données du programme"],
                  ["Mesurer la possession et l'usage avant de fixer un objectif", "L'équipe de suivi et évaluation",
                   "Comptes possédés, comptes utilisés cette année, microfinance comprise", "Poser les deux questions aux mêmes personnes"]],
         "colW": [2.5, 2.1, 2.1, 2.3], "fontSize": 10,
         "source": "Ces actions découlent des liens observés dans l'enquête ; leur effet réel doit être mesuré par un essai."},
        {"type": "bullets", "title": "Ce que ces chiffres ne disent pas",
         "bullets": [{"text": "Avoir un compte, ce n'est pas s'en servir", "bold": True},
                     para("L'enquête demande si la personne a un compte, pas si elle l'utilise. Les comptes de microfinance ne sont pas clairement comptés."),
                     {"text": "Un lien n'est pas une cause", "bold": True},
                     para("Comparer des personnes semblables met de côté ce qui est mesuré (âge, études, métier, lieu), pas tout le reste (revenu exact, famille...)."),
                     {"text": "Peu de personnes par département", "bold": True},
                     para(f"{reg_n.capitalize()} : on voit les grands écarts, pas un classement fin."),
                     {"text": "Un détail reconstitué", "bold": True},
                     para(f"Le fichier public ne dit pas dans quel quartier ou village chaque personne a été interrogée. "
                          f"Je l'ai retrouvé ({int(f['n_grappes'])} groupes de 8 personnes) et vérifié.")],
         "source": "Détail des vérifications dans le rapport joint."},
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
    fig, ax = plt.subplots(figsize=(4.0, 3.4))
    labs = ["Ont un\ntéléphone", "Ont\nmobile money", "Ont mobile money,\nparmi ceux qui ont\nun téléphone"]
    h = [f["phone_h"], f["mm_h"], f["mm_tel_h"]]
    w = [f["phone_f"], f["mm_f"], f["mm_tel_f"]]
    for i, (vals, col, name) in enumerate([(h, "#1F4E79", "Hommes"), (w, "#A9C1DA", "Femmes")]):
        xs = [k + (i - 0.5) * 0.4 for k in range(3)]
        ax.bar(xs, vals, width=0.38, color=col, label=name)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.02, f"{v * 100:.0f} %", ha="center", fontsize=11, color="#14213D")
    ax.set_xticks(range(3), labs, fontsize=10.5)
    ax.set_ylim(0, 1.12); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.legend(frameon=False, ncol=2, fontsize=11, loc="upper center", bbox_to_anchor=(0.5, 1.13))
    fig.suptitle("Avec un téléphone, les femmes ont presque\nautant mobile money que les hommes", fontsize=12, fontweight="bold",
                 color="#14213D", x=0.02, ha="left")
    fig.tight_layout()
    return chart_png(fig)


memo = dict(
    title="Note : qui n'a toujours ni banque ni mobile money au Bénin en 2024 ?",
    topic="Inclusion financière au Bénin", date=DATE, to=TO, sender=f"{AUTHOR}, analyste",
    subject=f"Comptes bancaires et comptes mobile money des adultes, enquête Afrobaromètre 2024 ({n_tot} adultes)",
    bottom_line=(f"Au Bénin, <b>{pct(f['mm'])} des adultes ont un compte mobile money à leur nom, contre {pct(f['bank'])} pour un compte bancaire</b>. "
                 f"Mais <b class=\"o\">un adulte sur quatre ({pct(f['aucun'])}) n'a ni l'un ni l'autre</b>, et c'est {pct(f['aucun_rural_f'])} chez les femmes "
                 f"qui vivent à la campagne. Les femmes ont moins souvent mobile money, et aussi moins souvent un téléphone à leur nom "
                 f"({pct(f['phone_f'])} contre {pct(f['phone_h'])} des hommes)."),
    findings=[
        ("Une autre enquête donne un chiffre plus bas.", f"Selon la Banque mondiale (Findex, septembre 2024), {pct(FX_MM)} des adultes ont mobile money, "
         f"{pct(FX_BANK)} la banque, et {pct(1 - FX_COMPTE)} n'ont aucun compte. L'écart vient surtout de mobile money : Findex demande si on s'en est servi dans l'année. "
         f"Nous ne savons pas quel chiffre est le plus juste. Dans les deux, mobile money dépasse la banque."),
        ("Pour mobile money, l'écart entre femmes et hommes va avec le téléphone.", f"{pct(f['mm_f'])} des femmes ont mobile money, contre {pct(f['mm_h'])} des hommes. "
         f"Parmi les personnes qui ont un téléphone, l'écart n'est plus que de {pt(f['gap_mm_tel'])} ({pct(f['mm_tel_f'])} contre {pct(f['mm_tel_h'])}), "
         f"{gap_tel_txt}. Pour la banque, un écart sûr demeure ({pt(f['eff_bank_femme'])} de moins pour les femmes, entre personnes comparables)."),
        ("Les plus en retard : ceux qui ne sont pas allés à l'école, et le nord.", f"Sans école, {pct(f['aucun_sans_instruction'])} n'ont ni banque ni mobile money. "
         f"Dans les quatre départements du nord réunis, c'est {pct(f['aucun_nord'])}, contre {pct(f['aucun_reste'])} ailleurs. "
         f"Pris seul, seul {deps(high_names)} ({pct(reg.p.iloc[0])}) est nettement au-dessus du reste du pays."),
    ],
    chart=note_chart(),
    chart_caption="Part des adultes en 2024. Hommes en bleu foncé, femmes en bleu clair.",
    recommendations=[
        ("Ouvrir un premier compte à ceux qui n'en ont pas.", "Six sur dix n'ont pas de téléphone à eux : pour eux, commencer par le téléphone. Aux autres, proposer directement mobile money."),
        ("Viser d'abord les femmes :", "deux personnes sans compte sur trois. Tirer au sort les villages servis en premier, pour voir si l'aide marche."),
        ("Commencer par le nord :", f"{pct(f['adultes_nord'])} des adultes du pays, mais {pct(f['sans_nord'])} de ceux qui n'ont pas de compte."),
        ("Avant de fixer un objectif chiffré,", "demander aux mêmes personnes si elles ont un compte et si elles l'ont utilisé cette année. Citer aussi la microfinance."),
    ],
    base_and_limits=(f"Afrobaromètre, Bénin : {n_tot} adultes interrogés {terrain} (et en janvier 2022 pour l'évolution). "
                     f"Chiffres corrigés pour représenter tout le pays ; fourchettes justes 95 fois sur 100, qui tiennent compte du tirage par quartier et village. "
                     f"L'enquête dit qui a un compte, pas qui s'en sert. Les liens observés ne sont pas des causes. Le groupe « nord » a été formé après lecture des résultats."),
)
if CAN_BUILD:
    build_memo(NOTE, **nb(memo))


# ------------------------------------------------------------------ 3. rapport détaillé
def img(name, caption):
    b = base64.b64encode((FIG / name).read_bytes()).decode()
    return f'<figure><img src="data:image/png;base64,{b}"><figcaption>{caption}</figcaption></figure>'


def table(df, cols=None):
    cols = cols or list(df.columns)
    head = "".join(f"<th>{escape(str(c))}</th>" for c in cols)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(r[c]))}</td>" for c in cols) + "</tr>" for _, r in df.iterrows())
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def group_table(ind, groupes):
    t = grp[(grp.indicateur == ind) & (grp.groupe.isin(groupes))].copy()
    t["Groupe"] = t.modalite.map(lambda m: NOMS.get(m, m))
    t["Ni banque ni mobile money"] = t.p.map(lambda x: pct(x, 1))
    t["Marge d'erreur"] = [ic(a, b, 1) for a, b in zip(t.ic_bas, t.ic_haut)]
    t["Personnes interrogées"] = t.n.map(lambda x: num(x))
    return table(t, ["Groupe", "Ni banque ni mobile money", "Marge d'erreur", "Personnes interrogées"])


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
li { margin-bottom: 4px; }
.small { font-size: 8.5pt; color: #4A5568; }
"""

ok_rows = ctl.copy()
ok_rows["Année"] = ok_rows.annee.astype(int)
ok_rows = ok_rows.rename(columns={"controle": "Vérification", "attendu": "Attendu", "obtenu": "Obtenu", "resultat": "Résultat"})
n_ok, n_all = int((ctl.resultat == "OK").sum()), len(ctl)
var_line = ""
if var_chk is not None:
    var_line = (f"<p><b>Deuxième vérification des marges d'erreur.</b> Sur {len(var_chk)} chiffres (4 indicateurs, pour tout le pays, par sexe "
                f"et par milieu), mes calculs donnent exactement les mêmes marges que la bibliothèque spécialisée samplics. Cela vérifie le calcul, "
                f"pas le regroupement par village, qui est vérifié à part (section 3).</p>")

SENS_LAB = [("Référence", "Choix retenu (poids officiel, « je ne sais pas » compté comme non)"),
            ("Sans les", "En retirant les « je ne sais pas » et les refus"),
            ("Poids de ZD", "Avec un autre poids (poids de zone)"),
            ("Sans pondération", "Sans aucun poids")]
sens_t = sens.copy()
sens_t["Chiffre obtenu"] = sens_t.p.map(lambda x: pct(x, 1))
sens_t["Indicateur"] = sens_t.indicateur.map({"bank": "Compte bancaire", "mm": "Compte mobile money", "aucun": "Ni banque ni mobile money"})
sens_t["Choix"] = sens_t.variante.map(lambda v: next(b for a, b in SENS_LAB if v.startswith(a)))
sens_t = sens_t.sort_values(["Indicateur", "Choix"])

eff_t = pd.DataFrame(effects_rows, columns=EFF_HEAD)
evo_t = evo.copy()
evo_t["Indicateur"] = evo_t.indicateur.map({"bank": "Compte bancaire", "phone": "Téléphone"})
evo_t["Groupe"] = evo_t.modalite.map(lambda m: NOMS.get(m, m))
evo_t["2022"] = evo_t.p_2022.map(lambda x: pct(x, 1))
evo_t["2024"] = evo_t.p_2024.map(lambda x: pct(x, 1))
evo_t["Écart"] = evo_t["diff"].map(lambda x: signed_pt(x, 1))
evo_t["Marge d'erreur de l'écart"] = [marge(a, b, 1) for a, b in zip(evo_t.ic_bas, evo_t.ic_haut)]
evo_t["Écart sûr ?"] = evo_t.significatif.map({True: "Oui", False: "Non"})

cb = codebook[codebook.annee == 2024].rename(columns={"variable_source": "Question", "variable_analyse": "Variable d'analyse", "libelle": "Libellé du fichier source"})
rc = recodes.rename(columns={"variable_analyse": "Variable", "regle_de_recodage": "Règle"})
sens_dk = float(sens[sens.variante.str.startswith("Sans les")].p.iloc[0])
mm_half = (f["mm_haut"] - f["mm_bas"]) / 2

critique_items = [
    ("Le mot « compte bancaire » ne cite pas la microfinance.",
     "Au Bénin, beaucoup de gens épargnent ou empruntent dans une caisse ou une institution de microfinance. Une personne peut ne pas appeler "
     "ce compte « bancaire » : l'accès réel est peut-être sous-estimé. Proposition : dire « un compte dans une banque, une caisse ou une "
     "institution de microfinance »."),
    ("Le compte est rangé avec les objets possédés.",
     "La question 90 liste radio, télévision, voiture ou moto, ordinateur, compte bancaire, téléphone portable et compte mobile money. "
     "Elle dit qui possède, pas qui utilise : un compte jamais utilisé compte autant qu'un compte actif. "
     "Proposition : ajouter « l'avez-vous utilisé ces 30 derniers jours ? »."),
    ("La question distingue bien le compte d'un proche.",
     f"La réponse « quelqu'un d'autre dans le ménage en possède un » est précieuse : {menage_txt}. Elle ne dit pas si ces personnes "
     f"utilisent ce compte : une question sur l'usage d'un compte partagé compléterait l'information. À garder."),
    ("Aucune question sur les raisons.",
     "On sait qui n'a pas de compte, pas pourquoi selon la personne (coût, distance, papiers, confiance). Comparer des personnes semblables "
     "aide, mais ne remplace pas cette question. Proposition : une question à choix multiples sur les raisons."),
    ("Mobile money n'était pas demandé en 2022.",
     "Impossible de suivre son évolution. Il faudrait poser la même question, avec les mêmes mots, à chaque enquête."),
    ("Peu de « je ne sais pas », mais ambigus.",
     f"{dk_txt} répondent « je ne sais pas » ou refusent pour le compte bancaire. On ne sait pas s'ils hésitent pour eux-mêmes ou pour leur "
     f"famille. Les compter comme « non » (règle des tableaux officiels) ou les retirer change peu le résultat : {pct(f['bank'], 1)} contre {pct(sens_dk, 1)}."),
]

e_mm_f, e_mm_ft = f["eff_mm_femme"], f["eff_mm_femme_tel"]
html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Rapport : qui n'a toujours ni banque ni mobile money au Bénin en 2024 ?</title><style>{REPORT_CSS}</style></head><body>
<h1>Qui n'a toujours ni banque ni mobile money au Bénin en 2024 ?</h1>
<div class="sub">Rapport détaillé et méthode | Enquête Afrobaromètre, Bénin 2024 et 2022 | <span style="white-space:nowrap">{AUTHOR}</span> | {DATE}<br>
Pour : {TO}. Données réelles et publiques.</div>

<div class="box"><b>En bref.</b>
<ul>
<li>{pct(f['mm'])} des adultes ont un compte mobile money à leur nom (marge d'erreur : {ic(f['mm_bas'], f['mm_haut'])}). {pct(f['bank'])} ont un compte bancaire ({ic(f['bank_bas'], f['bank_haut'])}).</li>
<li>{pct(f['aucun'])} n'ont aucun des deux. C'est {pct(f['aucun_rural_f'])} chez les femmes qui vivent à la campagne, et {pct(f['aucun_urbain_h'])} chez les hommes qui vivent en ville.</li>
<li>Les femmes ont moins souvent mobile money que les hommes ({pct(f['mm_f'])} contre {pct(f['mm_h'])}), et aussi moins souvent un téléphone à leur nom ({pct(f['phone_f'])} contre {pct(f['phone_h'])}). Parmi les personnes qui ont un téléphone, l'écart n'est plus que de {pt(f['gap_mm_tel'])}, {gap_tel_txt}.</li>
<li>Entre personnes comparables, le plus grand écart sépare les adultes qui ne sont pas allés à l'école de ceux qui ont fait des études supérieures. L'écart entre ville et campagne devient trop petit pour être sûr.</li>
<li>De 2022 à 2024, le compte bancaire passe de {pct(f['bank_2022'])} à {pct(f['bank_2024'])} : {bank_evo_txt}.</li>
</ul></div>

<div class="box"><b>Quatre mots utilisés dans ce rapport.</b>
<ul>
<li><b>Marge d'erreur.</b> Avec {n_tot} personnes interrogées, chaque pourcentage est une estimation. La fourchette donnée contient la vraie valeur 95 fois sur 100 (les statisticiens disent « intervalle de confiance à 95 % »).</li>
<li><b>Écart sûr.</b> Un écart plus grand que sa marge d'erreur (on dit aussi « significatif »). Un écart « trop petit pour être sûr » peut exister, mais l'enquête ne permet pas de l'affirmer.</li>
<li><b>Personnes comparables.</b> On compare des personnes qui ont le {COMPARABLES}. Cela montre si un écart tient encore quand ces différences sont mises de côté (les statisticiens disent « à profil égal »).</li>
<li><b>Point.</b> 81 % contre 65 %, c'est 16 points d'écart.</li>
</ul></div>

<h2>1. La question</h2>
<p>Un programme d'inclusion financière veut savoir par où atteindre les adultes qui n'ont pas de compte, et qui viser en premier.
Trois questions : combien d'adultes ont un compte, et lequel ? Qui n'en a aucun ? Les écarts observés tiennent-ils encore entre personnes comparables ?</p>
<p>L'enquête ne demande pas aux gens pourquoi ils n'ont pas de compte. Ici, « pourquoi » veut donc dire : quels profils vont de pair avec l'absence de compte, entre personnes comparables.</p>

<h2>2. Les données</h2>
<table><tbody>
<tr><td><b>Source</b></td><td>Afrobaromètre, enquêtes au Bénin de 2024 (série 10) et de 2022 (série 9), réalisées avec le partenaire national IREG. Fichiers publics, téléchargés sans inscription ; usage libre en citant la source.</td></tr>
<tr><td><b>Dates</b></td><td>2024 : {terrain}, d'après les dates d'entretien du fichier (le résumé officiel indique du 29 janvier au 9 février). 2022 : du {date_fr(f['terrain_debut_2022'])} au {date_fr(f['terrain_fin_2022'])}.</td></tr>
<tr><td><b>Qui</b></td><td>Adultes de 18 ans et plus, {n_tot} entretiens en face à face à chaque enquête, en français et en langues nationales.</td></tr>
<tr><td><b>Questions utilisées</b></td><td>Q90E compte bancaire, Q90F téléphone portable, Q90G compte mobile money (posée en 2024 seulement), sexe, âge, études, métier, manque d'argent liquide, département, ville ou campagne, et présence d'une banque ou d'une microfinance dans la zone (notée par l'enquêteur).</td></tr>
<tr><td><b>Ce qui manque</b></td><td>L'usage des comptes, les comptes de microfinance nommés comme tels, le revenu, les raisons de ne pas avoir de compte.</td></tr>
</tbody></table>

<h2>3. Comment l'enquête choisit les personnes, et pourquoi ça compte</h2>
<p>Afrobaromètre ne tire pas {n_tot} personnes au hasard dans tout le pays. Il tire d'abord {int(f['n_grappes'])} quartiers ou villages, répartis par département et par milieu, puis interroge 8 adultes dans chacun.
Des voisins se ressemblent : 8 personnes d'un même village apportent moins d'information que 8 personnes prises un peu partout. Les marges d'erreur doivent donc être plus larges que pour un tirage entièrement au hasard.
Chaque personne a aussi un poids, pour que l'échantillon représente bien tout le pays.</p>
<p><b>Une difficulté : le fichier public ne dit pas dans quel village chaque personne a été interrogée.</b> Je l'ai retrouvé : les 8 personnes d'un même village partagent les mêmes observations notées par l'enquêteur (route, école, banque...), la même commune et le même poids.
On obtient exactement {int(f['n_grappes'])} groupes de 8, chacun dans un seul département et un seul milieu, comme le prévoit le plan de l'enquête. Vérification par une autre voie : le poids seul retrouve déjà {solid}.</p>
<p><b>Conséquence.</b> Sur mobile money, la marge d'erreur réelle est de ±{num(mm_half * 100, 1)} points, plus large que les ±3 points annoncés par Afrobaromètre, qui sont calculés comme pour un tirage entièrement au hasard et pour un pourcentage de 50 %.</p>
<p class="small"><b>Pour les lecteurs techniques.</b> Strates : département x milieu ({int(f['n_strates'])} strates). Poids national <i>withinwt_hh</i>. Effet de plan : {num(f['deff_bank'], 1)} pour le compte bancaire, {num(f['deff_mm'], 1)} pour mobile money.
Proportions et écarts entre groupes : linéarisation de Taylor, chaque sous-groupe traité comme un domaine (toutes les grappes restent dans le calcul de la variance).
Comparaisons entre personnes comparables : régression logistique pondérée, puis écart moyen des probabilités prédites ; marge d'erreur par jackknife (une grappe retirée à la fois, {n_reps} répétitions).
Évolution de 2022 à 2024 : deux échantillons indépendants, variances additionnées.</p>

<h2>4. Les vérifications</h2>
<p>{n_ok} vérifications sur {n_all} sont réussies. La plus importante : les {n_official} pourcentages publiés par Afrobaromètre dans son résumé officiel sont retrouvés exactement, au dixième près. Cela montre que le fichier est bien lu. Cela ne prouve pas que les réponses sont exactes : la marge d'erreur ne compte que le hasard du tirage, pas les refus (81 % de réponses) ni les erreurs de réponse.</p>
{table(ok_rows, ["Année", "Vérification", "Attendu", "Obtenu", "Résultat"])}
{var_line}
<h3>Les chiffres changent-ils si l'on fait d'autres choix ?</h3>
{table(sens_t, ["Indicateur", "Choix", "Chiffre obtenu"])}
<p class="small">Les autres choix donnent des chiffres proches. Le poids officiel est retenu, car c'est celui des chiffres publiés par Afrobaromètre.</p>

<h2 class="pb">5. Résultats</h2>
<h3>5.1 Mobile money a pris l'avance sur la banque</h3>
{img("01_niveaux_2024.png", "Part des adultes qui ont chaque produit à leur nom, 2024.")}
<p>{pct(f['mm_seul'])} des adultes ont mobile money mais pas de compte bancaire ; {pct(f['les_deux'])} ont les deux. Parmi ceux qui ont un compte bancaire, {pct(bank_with_mm)} ont aussi mobile money : la banque vient en plus du téléphone, elle ne le remplace pas.</p>
<div class="box"><b>Une autre enquête donne un chiffre plus bas.</b> {FINDEX_TXT}</div>

<h3>5.2 Femmes et hommes : pour mobile money, l'écart va avec le téléphone</h3>
{img("02_genre_telephone.png", "Téléphone et mobile money selon le sexe, 2024.")}
<p>Les femmes ont moins souvent un téléphone à leur nom : {pct(f['phone_f'])} contre {pct(f['phone_h'])} des hommes. Or sans téléphone, presque personne n'a mobile money : c'est le cas de {pct(f['mm_sanstel_f'])} des femmes sans téléphone.
Parmi les personnes qui ont un téléphone, {pct(f['mm_tel_f'])} des femmes et {pct(f['mm_tel_h'])} des hommes ont mobile money : {pt(f['gap_mm_tel'])} d'écart, {gap_tel_txt} (marge {marge(f['gap_mm_tel_bas'], f['gap_mm_tel_haut'])}).</p>
<p>{compte_txt}</p>
<p>Autre résultat : {menage_txt}. Pour la banque, l'écart entre femmes et hommes reste net même entre personnes comparables ({pt(f['eff_bank_femme'])} de moins pour les femmes).</p>

<h3>5.3 Qui n'a ni banque ni mobile money</h3>
{img("03_sans_compte_instruction.png", "Part des adultes sans banque ni mobile money selon les études, 2024.")}
<p>Le tableau donne la part d'adultes sans banque ni mobile money dans chaque groupe.</p>
{group_table("aucun", ["sexe", "milieu", "age_groupe", "activite", "sexe_milieu"])}

<h3>5.4 Par département</h3>
{img("04_sans_compte_departements.png", "Part des adultes sans banque ni mobile money par département, 2024.")}
<p><b>Le nord est le plus en retard.</b> {NORD_TXT} Ce groupe a été formé après avoir vu les résultats : il est à confirmer avec une autre enquête.</p>
<p>Pris un par un, chaque département est comparé au reste du pays. Douze comparaisons, c'est douze occasions de prendre un hasard pour un vrai écart : le calcul en tient compte (correction de Holm). Seul {deps(high_names)} reste nettement au-dessus ({", ".join(signed_pt(dep.loc[h, 'diff']) for h in high_names)} par rapport au reste du pays){(". " + deps(low, True) + " sont nettement en dessous") if low else ""}.
{unsure_txt()} Avec {reg_n}, seuls les grands écarts sont lisibles ; l'ordre exact des départements ne l'est pas.</p>

<h2>6. Ce qui tient encore entre personnes comparables</h2>
{img("05_ecarts_profil_egal.png", "Écart observé et écart entre personnes comparables, en points, 2024.")}
{table(eff_t)}
<p class="small">{LECTURE} {STAR}</p>
<ul>
<li><b>Les études.</b> C'est le plus grand écart. Entre personnes comparables, ceux qui ne sont pas allés à l'école ont {pt(f['eff_mm_instr'])} de moins de chances d'avoir mobile money, et {pt(f['eff_bank_instr'])} de moins pour la banque, que ceux qui ont fait des études supérieures ({n_sup} personnes interrogées). Les études vont souvent avec le revenu et l'aisance à lire, que l'enquête ne mesure pas : c'est un lien, pas forcément une cause.</li>
<li><b>Ville et campagne.</b> À la campagne, {pt(f['eff_mm_rural_brut'])} de moins ont mobile money qu'en ville. Entre personnes comparables, il reste {pt(f['eff_mm_rural'])} (marge {marge(f['eff_mm_rural_bas'], f['eff_mm_rural_haut'])}) : {sure_txt(f['eff_mm_rural_bas'], f['eff_mm_rural_haut'])}, mais pas forcément zéro. L'écart se réduit quand on tient compte des études, du métier et du département ; on ne sait pas quelle part revient à chacun.</li>
<li><b>Femmes et hommes.</b> Entre personnes comparables, les femmes ont {pt(e_mm_f)} de moins de chances d'avoir mobile money. Si l'on tient compte aussi du téléphone, il ne reste que {pt(e_mm_ft)}, {sure_txt(f['eff_mm_femme_tel_bas'], f['eff_mm_femme_tel_haut'])}. Prudence : le téléphone n'est pas un simple détail, c'est une étape pour avoir mobile money (le compte est lié à la puce). En tenir compte montre où se trouve l'écart, pas sa cause. Et cela peut fausser la comparaison, car avoir un téléphone dépend aussi du sexe et d'autres choses non mesurées.</li>
<li><b>Une banque près de chez soi.</b> Là où il n'y a ni banque ni microfinance dans la zone, {pt(f['eff_bank_zd'])} de moins ont un compte bancaire, même entre personnes comparables. Mais on ne sait pas dans quel sens va le lien : les agences s'installent aussi là où sont déjà les clients.</li>
<li><b>Le manque d'argent liquide.</b> Entre personnes comparables, on ne voit pas d'écart sûr lié au manque d'argent liquide ({signed_pt(f['eff_mm_pauvre'], 1)}, marge {marge(f['eff_mm_pauvre_bas'], f['eff_mm_pauvre_haut'])}).</li>
</ul>

<h2>7. De 2022 à 2024</h2>
{img("06_evolution_2022_2024.png", "Compte bancaire et téléphone, 2022 et 2024.")}
{table(evo_t, ["Indicateur", "Groupe", "2022", "2024", "Écart", "Marge d'erreur de l'écart", "Écart sûr ?"])}
<p>{evo_txt} Les autres écarts restent dans la marge d'erreur de deux enquêtes de {n_tot} adultes. La question sur mobile money n'a pas été posée en 2022.</p>

<h2>8. Revue critique du questionnaire</h2>
<ol>{"".join(f"<li><b>{t}</b> {x}</li>" for t, x in critique_items)}</ol>

<h2>9. Recommandations</h2>
<ol>
<li><b>Ouvrir un premier compte à ceux qui n'en ont pas.</b> {pct(f['sans_sans_tel'])} d'entre eux n'ont pas de téléphone à eux : pour eux, commencer par le téléphone. Aux autres, proposer directement mobile money. À suivre : la part des adultes avec un téléphone et un compte à leur nom.</li>
<li><b>Viser d'abord les femmes.</b> Elles sont {pct(f['sans_femmes'])} des adultes sans banque ni mobile money. Pour savoir si l'aide marche : tirer au sort les villages servis en premier, puis comparer.</li>
<li><b>Commencer par le nord.</b> Les quatre départements comptent {pct(f['adultes_nord'])} des adultes du pays, mais {pct(f['sans_nord'])} de ceux qui n'ont pas de compte. À suivre : les ouvertures de comptes dans les données du programme.</li>
<li><b>Avant de fixer un objectif chiffré, mesurer la possession et l'usage.</b> Poser les deux questions aux mêmes personnes : « avez-vous un compte ? » et « l'avez-vous utilisé cette année ? ». Citer aussi la microfinance. C'est ce qui permettra d'expliquer l'écart avec Findex.</li>
</ol>

<h2>10. Limites</h2>
<ul>
<li>Une autre enquête (Findex) trouve beaucoup moins de comptes mobile money : le niveau exact reste incertain (section 5.1).</li>
<li>Champ : citoyens béninois de 18 ans et plus.</li>
<li>Findex ne trouve que 2 points d'écart entre ville et campagne pour mobile money : ce résultat reste fragile.</li>
<li>L'enquête dit qui a un compte, pas qui s'en sert ; les comptes de microfinance ne sont pas clairement comptés.</li>
<li>Un lien n'est pas une cause : comparer des personnes semblables ne met de côté que ce qui est mesuré.</li>
<li>Départements : {reg_n}, marges d'erreur larges.</li>
<li>Le regroupement par village est reconstitué, pas fourni : il est cohérent avec le plan publié ({int(f['n_grappes'])} groupes de 8), mais reste une reconstitution.</li>
<li>Afrobaromètre est une enquête sur l'opinion et les conditions de vie, pas une enquête spécialisée sur la finance.</li>
</ul>

<h2 class="pb">Annexe A. Dictionnaire des variables (2024)</h2>
<p class="small">Les libellés sont ceux du fichier source, en français. Le questionnaire officiel écrit « compte d'argent mobile » ; ce rapport dit « mobile money », le mot employé au Bénin.</p>
{table(cb, ["Question", "Variable d'analyse", "Libellé du fichier source"])}
<h3>Règles de recodage</h3>
{table(rc, ["Variable", "Règle"])}
<h2>Annexe B. Refaire l'analyse</h2>
<p>Depuis une copie du dépôt : <code>pip install -r requirements.txt</code>, puis <code>python scripts/run_all.py</code>.
Le script télécharge les fichiers publics, vérifie leurs empreintes, prépare les données, fait les vérifications, calcule, dessine les graphiques et construit ces livrables.</p>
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
lines = ["# Journal des vérifications", "",
         f"Produit par `scripts/build_deliverables.py` à partir de `tables/00_controles.csv`. {n_ok} vérifications sur {n_all} réussies.", "",
         "| Année | Vérification | Attendu | Obtenu | Résultat |", "|---|---|---|---|---|"]
lines += [f"| {int(r.annee)} | {r.controle} | {r.attendu} | {r.obtenu} | {r.resultat} |" for r in ctl.itertuples()]
if var_chk is not None:
    lines += ["", "## Deuxième vérification des marges d'erreur", "",
              f"Sur {len(var_chk)} chiffres, les marges d'erreur sont identiques à celles de la bibliothèque samplics "
              f"(écart maximal {var_chk.ecart_max.max():.0e}). Cela vérifie le calcul, pas le regroupement par village, vérifié à part. "
              f"Détail : `tables/00b_verification_variance.csv`."]
lines += ["", "## Les chiffres changent-ils avec d'autres choix ?", "", "| Indicateur | Choix | Chiffre obtenu |", "|---|---|---|"]
lines += [f"| {r.Indicateur} | {r.Choix} | {r._5} |" for r in sens_t[["indicateur", "p", "Indicateur", "Choix", "Chiffre obtenu"]].itertuples()]
(DOCS / "journal_des_controles.md").write_text("\n".join(lines).replace(" ", " ") + "\n", encoding="utf-8")

crit = ["# Revue critique du questionnaire", "",
        "Questionnaire Afrobaromètre Bénin 2024, question 90 (biens possédés). Produit par `scripts/build_deliverables.py`.", ""]
crit += [f"{i}. **{t}** {x}" for i, (t, x) in enumerate(critique_items, 1)]
(DOCS / "revue_critique_questionnaire.md").write_text("\n".join(crit).replace(" ", " ") + "\n", encoding="utf-8")
print("Livrables écrits :" if CAN_BUILD else "Documents de docs/ écrits.", *([DECK.name, NOTE.name, REPORT.name] if CAN_BUILD else []))
