"""Estimations qui respectent le plan de sondage d'Afrobaromètre.

Plan : strates = région x milieu (urbain, rural) ; grappes = zones de dénombrement (ZD),
8 adultes par ZD ; poids = withinwt_hh (poids national d'Afrobaromètre).

Deux méthodes, toutes deux classiques :
- linéarisation de Taylor pour les proportions et les écarts entre groupes ;
- jackknife par grappe (« JKn ») pour les effets tirés d'une régression.

Les sous-groupes sont traités comme des domaines : on garde toutes les grappes dans le calcul
de la variance, au lieu de couper le fichier (couper sous-estime la variance).
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm

Z = 1.96  # intervalle de confiance à 95 %


# ------------------------------------------------------------------ grappes
def rebuild_clusters(df, ea_cols):
    """Le fichier public ne donne pas le numéro de la ZD. Chaque ZD a 8 répondants qui partagent
    les mêmes observations de terrain (variables EA_*), la même commune, le même milieu et le même
    poids de ZD : leur combinaison identifie la grappe. On vérifie ensuite 150 grappes de 8."""
    key = df[ea_cols].round(6).astype(str).agg("|".join, axis=1)
    return pd.Series(pd.factorize(key)[0], index=df.index, name="psu")


# ------------------------------------------------------------------ linéarisation
def _var_from_scores(z, strata, psu):
    """Variance d'un total linéarisé : écart entre grappes à l'intérieur de chaque strate."""
    t = pd.DataFrame({"z": z, "h": strata, "j": psu}).groupby(["h", "j"], sort=False).z.sum().reset_index()
    v = 0.0
    for _, g in t.groupby("h"):
        n = len(g)
        if n > 1:
            v += n / (n - 1) * ((g.z - g.z.mean()) ** 2).sum()
    return v


def proportion(df, y, domain=None):
    """Proportion pondérée de y (0/1) dans un domaine, avec son erreur type.

    Renvoie un dict : p, se, ic_bas, ic_haut, n (effectif non pondéré), deff (effet de plan)."""
    d = pd.Series(True, index=df.index) if domain is None else domain.fillna(False).astype(bool)
    ok = d & df[y].notna()
    w = df["w"].where(ok, 0.0)
    yy = df[y].fillna(0.0)
    W = w.sum()
    p = (w * yy).sum() / W
    z = w * (yy - p) / W
    se = np.sqrt(_var_from_scores(z, df["stratum"], df["psu"]))
    n = int(ok.sum())
    srs = np.sqrt(p * (1 - p) / n) if 0 < p < 1 else np.nan
    return {"p": p, "se": se, "ic_bas": max(0.0, p - Z * se), "ic_haut": min(1.0, p + Z * se),
            "n": n, "deff": (se / srs) ** 2 if srs and srs > 0 else np.nan}


def difference(df, y, dom_a, dom_b):
    """Écart p(a) - p(b) entre deux sous-groupes de la même enquête, avec son erreur type.
    Les deux groupes partagent des grappes : on linéarise l'écart directement."""
    out = []
    zs = []
    for dom in (dom_a, dom_b):
        ok = dom.fillna(False).astype(bool) & df[y].notna()
        w = df["w"].where(ok, 0.0)
        yy = df[y].fillna(0.0)
        W = w.sum()
        p = (w * yy).sum() / W
        out.append(p)
        zs.append(w * (yy - p) / W)
    se = np.sqrt(_var_from_scores(zs[0] - zs[1], df["stratum"], df["psu"]))
    diff = out[0] - out[1]
    return {"diff": diff, "se": se, "ic_bas": diff - Z * se, "ic_haut": diff + Z * se,
            "significatif": abs(diff) > Z * se}


def difference_two_surveys(a, b):
    """Écart entre deux enquêtes indépendantes (2024 contre 2022) : les variances s'ajoutent."""
    diff = a["p"] - b["p"]
    se = np.sqrt(a["se"] ** 2 + b["se"] ** 2)
    return {"diff": diff, "se": se, "ic_bas": diff - Z * se, "ic_haut": diff + Z * se,
            "significatif": abs(diff) > Z * se}


# ------------------------------------------------------------------ régression et jackknife
def _fit(df, y, X, w):
    model = sm.GLM(df[y], X, family=sm.families.Binomial(), freq_weights=w)
    return model.fit()


def average_effect(df, y, formula_cols, target, ref_value, alt_value):
    """Effet moyen d'une variable sur la probabilité de y, à profil égal sur les autres variables.

    On estime une régression logistique pondérée, puis on calcule pour chaque adulte la probabilité
    prédite avec target = alt_value et avec target = ref_value ; l'effet est la moyenne pondérée
    de l'écart. L'erreur type vient d'un jackknife par grappe (on retire une ZD à la fois)."""
    data = df.dropna(subset=[y] + formula_cols).copy()

    def design(d):
        X = pd.get_dummies(d[formula_cols], drop_first=True, dtype=float)
        return sm.add_constant(X, has_constant="add")

    X = design(data)
    cols = X.columns

    def effect(w):
        res = _fit(data, y, X, w)
        d_alt = data.copy(); d_alt[target] = alt_value
        d_ref = data.copy(); d_ref[target] = ref_value
        Xa = design(pd.concat([d_alt, data]))[: len(data)].reindex(columns=cols, fill_value=0.0)
        Xr = design(pd.concat([d_ref, data]))[: len(data)].reindex(columns=cols, fill_value=0.0)
        diff = res.predict(Xa) - res.predict(Xr)
        return float(np.average(diff, weights=w)), res

    theta, res_full = effect(data["w"].values)

    # jackknife JKn : pour chaque grappe retirée, les autres grappes de la strate sont repondérées
    reps = []
    for h, gh in data.groupby("stratum"):
        psus = gh["psu"].unique()
        n_h = len(psus)
        if n_h < 2:
            continue
        for j in psus:
            w = data["w"].values.copy()
            in_h = (data["stratum"] == h).values
            drop = (data["psu"] == j).values
            w[drop] = 0.0
            w[in_h & ~drop] *= n_h / (n_h - 1)
            reps.append((n_h, effect(w)[0]))
    v = sum((n_h - 1) / n_h * (t - theta) ** 2 for n_h, t in reps)
    se = float(np.sqrt(v))
    return {"effet": theta, "se": se, "ic_bas": theta - Z * se, "ic_haut": theta + Z * se,
            "significatif": abs(theta) > Z * se, "n": len(data), "replications": len(reps),
            "params": res_full.params}
