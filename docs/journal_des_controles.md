# Journal des vérifications

Produit par `scripts/build_deliverables.py` à partir de `tables/00_controles.csv`. 36 vérifications sur 36 réussies.

| Année | Vérification | Attendu | Obtenu | Résultat |
|---|---|---|---|---|
| 2024 | Nombre de répondants | 1200 | 1200 | OK |
| 2024 | Numéros de répondant uniques | 1200 | 1200 | OK |
| 2024 | Quartiers ou villages retrouvés | 150 groupes de 8 | 150 groupes, tailles [8] | OK |
| 2024 | Quartiers ou villages par département et milieu | au moins 2 | 4 à 12 (23 groupes département et milieu) | OK |
| 2024 | Chaque village dans un seul département et milieu | oui | oui | OK |
| 2024 | Autre méthode : villages retrouvés par leur seul poids | proche de 150 | 149 groupes, dont 148 de 8 | OK |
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
| 2024 | Chiffre officiel retrouvé : mobile money, ensemble | 73,4 % | 73,4 % | OK |
| 2024 | Chiffre officiel retrouvé : mobile money, urbain | 78,9 % | 78,9 % | OK |
| 2024 | Chiffre officiel retrouvé : mobile money, rural | 66,4 % | 66,4 % | OK |
| 2024 | Chiffre officiel retrouvé : mobile money, hommes | 81,5 % | 81,5 % | OK |
| 2024 | Chiffre officiel retrouvé : mobile money, femmes | 65,1 % | 65,1 % | OK |
| 2022 | Nombre de répondants | 1200 | 1200 | OK |
| 2022 | Numéros de répondant uniques | 1200 | 1200 | OK |
| 2022 | Quartiers ou villages retrouvés | 150 groupes de 8 | 150 groupes, tailles [8] | OK |
| 2022 | Quartiers ou villages par département et milieu | au moins 2 | 3 à 12 (23 groupes département et milieu) | OK |
| 2022 | Chaque village dans un seul département et milieu | oui | oui | OK |
| 2022 | Autre méthode : villages retrouvés par leur seul poids | proche de 150 | 149 groupes, dont 148 de 8 | OK |
| 2022 | Somme des poids | 1200 | 1200,0 | OK |
| 2022 | Poids positifs | tous > 0 | min 0,111, max 4,106 | OK |
| 2022 | Âge renseigné | 18 ans ou plus | 1200 sur 1200, de 18 à 90 ans | OK |
| 2022 | Répartition par sexe (quota de l'enquête) | moitié environ | 597 hommes, 603 femmes | OK |
| 2022 | Compte bancaire : « ne sait pas » ou refus | faible | 0 (0,0 %) | OK |
| 2022 | Valeur manquante : niveau d'instruction | faible | 0 | OK |
| 2022 | Valeur manquante : emploi principal | faible | 12 | OK |

## Deuxième vérification des marges d'erreur

Sur 20 chiffres, les marges d'erreur sont identiques à celles de la bibliothèque samplics (écart maximal 2e-16). Cela vérifie le calcul, pas le regroupement par village, vérifié à part. Détail : `tables/00b_verification_variance.csv`.

## Les chiffres changent-ils avec d'autres choix ?

| Indicateur | Choix | Chiffre obtenu |
|---|---|---|
| Compte bancaire | Avec un autre poids (poids de zone) | 19,2 % |
| Compte bancaire | Choix retenu (poids officiel, « je ne sais pas » compté comme non) | 20,9 % |
| Compte bancaire | En retirant les « je ne sais pas » et les refus | 21,4 % |
| Compte bancaire | Sans aucun poids | 19,2 % |
| Compte mobile money | Avec un autre poids (poids de zone) | 74,4 % |
| Compte mobile money | Choix retenu (poids officiel, « je ne sais pas » compté comme non) | 73,4 % |
| Compte mobile money | Sans aucun poids | 73,9 % |
| Ni banque ni mobile money | Avec un autre poids (poids de zone) | 23,9 % |
| Ni banque ni mobile money | Choix retenu (poids officiel, « je ne sais pas » compté comme non) | 24,8 % |
| Ni banque ni mobile money | Sans aucun poids | 24,3 % |
