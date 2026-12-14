# Journal des contrôles

Produit par `scripts/build_deliverables.py` à partir de `tables/00_controles.csv`. 36 contrôles sur 36 réussis.

| Année | Contrôle | Attendu | Obtenu | Résultat |
|---|---|---|---|---|
| 2024 | Nombre de répondants | 1200 | 1200 | OK |
| 2024 | Numéros de répondant uniques | 1200 | 1200 | OK |
| 2024 | Grappes (ZD) reconstituées | 150 grappes de 8 | 150 grappes, tailles [8] | OK |
| 2024 | Grappes par strate | au moins 2 | 4 à 12 (23 strates) | OK |
| 2024 | Chaque grappe dans une seule strate | oui | oui | OK |
| 2024 | Solidité : grappes retrouvées par le seul poids de ZD | proche de 150 | 149 groupes, dont 148 de 8 | OK |
| 2024 | Somme des poids | 1200 | 1200,0 | OK |
| 2024 | Poids positifs | tous > 0 | min 0,113, max 6,672 | OK |
| 2024 | Âge renseigné | 18 ans ou plus | 1200 sur 1200, de 18 à 93 ans | OK |
| 2024 | Répartition par sexe (quota de l'enquête) | moitié environ | 602 hommes, 598 femmes | OK |
| 2024 | Compte bancaire : « ne sait pas » ou refus | faible | 23 (1,9 %) | OK |
| 2024 | Valeur manquante : niveau d'instruction | faible | 0 | OK |
| 2024 | Valeur manquante : emploi principal | faible | 0 | OK |
| 2024 | Chiffre officiel retrouvé : compte bancaire, ensemble | 20,9 % | 20,9 % | OK |
| 2024 | Chiffre officiel retrouvé : compte bancaire, urbain | 26,5 % | 26,5 % | OK |
| 2024 | Chiffre officiel retrouvé : compte bancaire, rural | 13,8 % | 13,8 % | OK |
| 2024 | Chiffre officiel retrouvé : compte bancaire, hommes | 27,9 % | 27,9 % | OK |
| 2024 | Chiffre officiel retrouvé : compte bancaire, femmes | 13,7 % | 13,7 % | OK |
| 2024 | Chiffre officiel retrouvé : argent mobile, ensemble | 73,4 % | 73,4 % | OK |
| 2024 | Chiffre officiel retrouvé : argent mobile, urbain | 78,9 % | 78,9 % | OK |
| 2024 | Chiffre officiel retrouvé : argent mobile, rural | 66,4 % | 66,4 % | OK |
| 2024 | Chiffre officiel retrouvé : argent mobile, hommes | 81,5 % | 81,5 % | OK |
| 2024 | Chiffre officiel retrouvé : argent mobile, femmes | 65,1 % | 65,1 % | OK |
| 2022 | Nombre de répondants | 1200 | 1200 | OK |
| 2022 | Numéros de répondant uniques | 1200 | 1200 | OK |
| 2022 | Grappes (ZD) reconstituées | 150 grappes de 8 | 150 grappes, tailles [8] | OK |
| 2022 | Grappes par strate | au moins 2 | 3 à 12 (23 strates) | OK |
| 2022 | Chaque grappe dans une seule strate | oui | oui | OK |
| 2022 | Solidité : grappes retrouvées par le seul poids de ZD | proche de 150 | 149 groupes, dont 148 de 8 | OK |
| 2022 | Somme des poids | 1200 | 1200,0 | OK |
| 2022 | Poids positifs | tous > 0 | min 0,111, max 4,106 | OK |
| 2022 | Âge renseigné | 18 ans ou plus | 1200 sur 1200, de 18 à 90 ans | OK |
| 2022 | Répartition par sexe (quota de l'enquête) | moitié environ | 597 hommes, 603 femmes | OK |
| 2022 | Compte bancaire : « ne sait pas » ou refus | faible | 0 (0,0 %) | OK |
| 2022 | Valeur manquante : niveau d'instruction | faible | 0 | OK |
| 2022 | Valeur manquante : emploi principal | faible | 12 | OK |

## Second avis sur les erreurs types

Les 20 estimations de contrôle sont identiques à celles de la bibliothèque samplics (écart maximal 2e-16). Détail : `tables/00b_verification_variance.csv`.

## Sensibilité

| Indicateur | Variante | Estimation |
|---|---|---|
| Compte bancaire | Référence (poids withinwt_hh, « ne sait pas » = non) | 20,9 % |
| Compte bancaire | Sans les « ne sait pas » et refus | 21,4 % |
| Compte bancaire | Poids de ZD (withinwt_ea) | 19,2 % |
| Compte bancaire | Sans pondération | 19,2 % |
| Argent mobile | Poids de ZD (withinwt_ea) | 74,4 % |
| Argent mobile | Sans pondération | 73,9 % |
| Argent mobile | Référence (poids withinwt_hh, « ne sait pas » = non) | 73,4 % |
| Aucun compte | Poids de ZD (withinwt_ea) | 23,9 % |
| Aucun compte | Sans pondération | 24,3 % |
| Aucun compte | Référence (poids withinwt_hh, « ne sait pas » = non) | 24,8 % |
