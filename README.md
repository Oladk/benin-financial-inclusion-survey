# Au Bénin, l'argent mobile a pris l'avance sur la banque, mais un adulte sur quatre reste sans compte

**Données réelles et publiques :** enquête Afrobaromètre, Bénin 2024 (1 200 adultes) et 2022, analysée en respectant son plan de sondage. Mission fictive pour un programme d'inclusion financière.

**Question.** Qui n'a pas de compte au Bénin en 2024, et pourquoi ? Par quel canal l'atteindre ? L'enquête ne demande pas les raisons : « pourquoi » veut dire ici ce qui va de pair avec l'absence de compte, à profil égal.

**Réponse.**
- 73 % des adultes ont un compte d'argent mobile à leur nom (de 70 % à 77 %), 21 % un compte bancaire (de 18 % à 24 %). 25 % n'ont ni l'un ni l'autre, et 42 % des femmes du milieu rural.
- Les femmes ont moins souvent l'argent mobile (65 % contre 81 %). Mais parmi les adultes qui ont un téléphone, l'écart tombe à 4 points, non significatif. Chez les femmes, l'écart d'argent mobile va de pair avec un écart de téléphone : 75 % en ont un à leur nom, contre 92 % des hommes.
- À profil égal, le plus grand écart oppose les adultes sans instruction à ceux du supérieur, et l'écart entre ville et campagne n'est plus significatif.

![Téléphone et argent mobile selon le sexe](figures/02_genre_telephone.png)

**Recommandations** (pour un programme d'inclusion financière, chacune avec un indicateur et un test) :
1. Équipe produit : s'appuyer sur l'argent mobile, le canal qui atteint déjà 73 % des adultes. Tester épargne et petit crédit auprès des 54 % qui l'ont sans compte bancaire, dans des communes pilotes comparées à d'autres. L'enquête ne mesure pas cette demande : le pilote la vérifie.
2. Équipe terrain : aider les femmes à avoir un téléphone et un compte à leur nom, avec un tirage au sort des villages servis en premier pour mesurer l'effet.
3. Équipe terrain : concentrer les agents dans l'Atacora, le Borgou et l'Alibori, et auprès des adultes sans instruction.
4. Suivi et évaluation : ajouter à la prochaine enquête les comptes de microfinance, l'usage sur 30 jours et les raisons de ne pas avoir de compte.

**Livrables :** [note d'une page](livrables/Note_inclusion_financiere_Benin_2024.pdf) · [support de restitution](livrables/Benin_inclusion_financiere_2024.pdf) ([PowerPoint](livrables/Benin_inclusion_financiere_2024.pptx)) · [rapport méthodologique de 11 pages](livrables/Rapport_methodologique_inclusion_financiere_Benin_2024.pdf) · [dictionnaire des variables](codebook/dictionnaire_des_variables.csv) · [journal des contrôles](docs/journal_des_controles.md) · [revue critique du questionnaire](docs/revue_critique_questionnaire.md)

> **In short (English).** Using the public Afrobarometer survey of Benin (2024, 1,200 adults), this project estimates who holds a bank or mobile money account, with design-based confidence intervals. The survey clusters are not in the public file: they are rebuilt (150 clusters of 8) and the weighted results match Afrobarometer's published figures to the decimal. 73% of adults hold a mobile money account, 21% a bank account, 25% neither. The gender gap in mobile money (16 points) shrinks to 4 points (not significant) among phone owners: for women, the mobile money gap goes hand in hand with a phone gap (75% own a phone, against 92% of men).

---

## 1. Contexte et problème

Un programme d'inclusion financière (lecteur fictif) doit choisir par quel canal atteindre les adultes sans compte, et qui viser en premier. Il lui faut des chiffres nationaux fiables, avec leur marge d'erreur, et une idée de ce qui explique les écarts.

## 2. Question et décision éclairée

1. Combien d'adultes ont un compte, et lequel (banque, argent mobile) ?
2. Qui n'en a aucun ?
3. Les écarts observés (femmes, milieu rural, instruction) tiennent-ils encore à profil égal ?

Décision éclairée : le canal (agence ou téléphone), les publics prioritaires, et ce qu'il faut mesurer à la prochaine enquête.

## 3. Données

| | |
|---|---|
| Source | [Afrobaromètre](https://www.afrobarometer.org/countries/benin/), enquêtes Bénin série 10 (2024) et série 9 (2022), partenaire national IREG |
| Licence | Données libres d'usage avec citation de la source. Les fichiers ne sont pas copiés dans ce dépôt : `scripts/get_data.py` les télécharge (sans inscription) et vérifie leur empreinte SHA-256 |
| Terrain | du 29 janvier au 10 février 2024 d'après les dates d'entretien du fichier (le résumé officiel indique le 9 février) ; du 9 au 22 janvier 2022 |
| Taille | 1 200 adultes de 18 ans et plus par vague, entretiens en face à face |
| Une ligne | un adulte interrogé |
| Questions clés | Q90E compte bancaire, Q90F téléphone portable, Q90G compte d'argent mobile (2024 seulement) |
| Ce qui manque | l'usage des comptes, les comptes de microfinance nommés comme tels, le revenu, les raisons de ne pas avoir de compte |

## 4. Approche et méthode

- **Plan de sondage.** Afrobaromètre tire des zones de dénombrement dans chaque département et chaque milieu, puis 8 adultes par zone. Ignorer ce tirage donnerait des marges d'erreur trop étroites : l'effet de plan vaut 1,6 pour le compte bancaire et 1,8 pour l'argent mobile.
- **Grappes reconstituées.** Le numéro de zone n'est pas dans le fichier public. Les 8 adultes d'une zone partagent les mêmes observations de terrain, la même commune, le même milieu et le même poids de zone : leur combinaison donne exactement 150 grappes de 8, chacune dans une seule des 23 strates. Test de solidité : le seul poids de zone retrouve déjà 149 groupes, dont 148 de 8.
- **Proportions et écarts :** linéarisation de Taylor, sous-groupes traités comme des domaines (toutes les grappes restent dans le calcul de la variance).
- **Écarts à profil égal :** régression logistique pondérée (sexe, âge, instruction, activité, milieu, département, manque d'argent liquide), puis écart moyen des probabilités prédites ; intervalle par jackknife sur les grappes. C'est plus lisible qu'un rapport de cotes pour un lecteur non statisticien.
- **Évolution 2022 à 2024 :** deux échantillons indépendants, variances additionnées.

Pourquoi Python et pas R (`survey`) : tout le portfolio tourne dans le même environnement Python. Les erreurs types sont vérifiées contre la bibliothèque samplics : identiques sur les 20 estimations de contrôle. Ce second avis valide le calcul, pas la reconstitution des grappes, puisqu'il utilise les mêmes grappes.

## 5. Préparation et contrôles de qualité

36 contrôles automatiques, tous réussis ([journal](docs/journal_des_controles.md)). Les plus importants :
- les 10 pourcentages publiés dans le [résumé officiel des résultats](https://www.afrobarometer.org/publication/resume-des-resultats-lenquete-afrobarometer-round-10-au-benin/) sont retrouvés au dixième près (par exemple 20,9 % pour le compte bancaire, 73,4 % pour l'argent mobile), ce qui valide la pondération et les recodages ;
- 150 grappes de 8, au moins 2 grappes par strate, somme des poids égale à 1 200.

Règles qui changent les chiffres : « possède personnellement » (code 2) seulement ; « ne sait pas » et refus comptent comme « non », comme dans les tableaux officiels (23 adultes sur 1 200 pour la banque ; les retirer donne 21,4 % au lieu de 20,9 %). Toutes les règles sont dans [`codebook/regles_de_recodage.csv`](codebook/regles_de_recodage.csv).

## 6. Résultats clés

| Résultat | Chiffre | Table |
|---|---|---|
| Compte d'argent mobile à son nom | 73,4 % (70,0 % à 76,8 %) | `tables/01_niveaux_2024.csv` |
| Compte bancaire à son nom | 20,9 % (18,0 % à 23,8 %) | `tables/01_niveaux_2024.csv` |
| Aucun des deux | 24,8 % (21,4 % à 28,3 %) | `tables/01_niveaux_2024.csv` |
| Argent mobile sans compte bancaire | 54,3 % | `tables/01_niveaux_2024.csv` |
| Aucun compte : femmes du milieu rural, hommes du milieu urbain | 41,9 % ; 10,9 % | `tables/02_groupes_2024.csv` |
| Aucun compte : sans instruction, études supérieures | 45,1 % ; 1,1 % | `tables/02_groupes_2024.csv` |
| Écart femmes et hommes sur l'argent mobile : tous ; parmi les détenteurs de téléphone | −16,4 points ; −3,6 points (−9,0 à +1,8) | `tables/04b_ecart_genre_avec_sans_telephone.csv` |
| Sans compte d'argent mobile à leur nom, mais quelqu'un du ménage en a un : femmes (hommes) | 20,5 % (7,4 %) | `tables/04_genre_telephone_argent_mobile.csv` |
| Banque : ni banque ni microfinance dans la zone, écart brut puis à profil égal | −19,4 points ; −12,0 points | `tables/05_effets_profil_egal.csv` |
| Compte bancaire 2022 puis 2024 | 17,8 % puis 20,9 %, écart de −0,9 à +7,2 points (non significatif) | `tables/06_evolution_2022_2024.csv` |

## 7. Graphiques

| | |
|---|---|
| ![](figures/01_niveaux_2024.png) | ![](figures/03_sans_compte_instruction.png) |
| ![](figures/04_sans_compte_departements.png) | ![](figures/05_ecarts_profil_egal.png) |

## 8. Interprétation : le pourquoi

- **Le téléphone avant le compte.** Sans téléphone à leur nom, 4 % des femmes ont l'argent mobile. Avec un téléphone, 85 %, contre 88 % des hommes. En calcul comptable, si les femmes avaient le taux de téléphone des hommes, l'écart passerait de 16 à 3 points : environ 13 points sur 16 tiennent à l'écart de téléphone.
- **Prudence sur le « à téléphone égal ».** À profil égal et à téléphone égal, l'écart femmes et hommes n'est plus significatif (−3,9 points, de −8,7 à +1,0). Mais le téléphone est une étape vers l'argent mobile (le compte est lié à une puce), pas un simple facteur de contexte : le contrôler montre où se situe l'écart, pas sa cause.
- **La banque garde un écart lié au sexe.** À profil égal, les femmes ont 7,7 points de moins de chances d'avoir un compte bancaire (de −13,3 à −2,1).
- **L'écart rural se réduit à profil égal.** Brut, −12,6 points sur l'argent mobile ; à profil égal, −4,3 points (de −10,1 à +1,5), non significatif. Il se réduit quand on tient compte de l'instruction, de l'activité et du département ; non significatif ne veut pas dire nul.
- **Moins de comptes bancaires loin des agences.** Sans banque ni microfinance dans la zone, −12,0 points à profil égal. Le sens du lien n'est pas établi : les agences s'installent aussi là où sont les clients.
- Ce sont des associations : les adultes comparés se ressemblent sur les variables mesurées, pas sur tout.

## 9. Recommandations

Voir le haut de page et la [note](livrables/Note_inclusion_financiere_Benin_2024.pdf). Chaque action a un indicateur de suivi et une façon de vérifier qu'elle marche (communes pilotes, tirage au sort des villages servis en premier).

## 10. Limites

- Possession déclarée, pas usage ; un compte de microfinance n'est pas clairement compté comme « compte bancaire ».
- Associations, pas causes.
- Départements : 64 à 176 adultes chacun, intervalles larges. Chaque département est comparé au reste du pays : l'Atacora, le Borgou et l'Alibori sont nettement au-dessus. Le Mono (38 %, de 22 % à 53 %) est au niveau de l'Alibori, mais trop imprécis pour conclure.
- Grappes reconstituées, pas fournies : la reconstitution est cohérente avec le plan publié, mais reste une reconstitution.
- L'argent mobile n'était pas demandé en 2022 : pas de tendance possible.

## 11. Outils

Python 3.14 : pandas, pyreadstat (lecture SPSS), statsmodels (régression), matplotlib ; samplics pour le second avis. Support PowerPoint par pptxgenjs, note et rapport en PDF par Microsoft Edge.

```
scripts/get_data.py            téléchargement et empreintes
scripts/prepare.py             recodage, grappes, contrôles, dictionnaire
scripts/survey.py              estimateurs (Taylor, jackknife)
scripts/analysis.py            tables et chiffres clés
scripts/figures.py             graphiques
scripts/check_variance.py      second avis sur les erreurs types
scripts/build_deliverables.py  support, note, rapport, journal, revue critique
```

## 12. Relancer l'analyse

```
pip install -r requirements.txt
python scripts/run_all.py
```

Les livrables demandent aussi Windows, Node.js (`npm install` dans `scripts/support/`), PowerPoint (PDF du support) et Microsoft Edge (PDF de la note et du rapport). Sans eux, toutes les tables, figures et documents de `docs/` sont reconstruits ; seuls les trois livrables PDF et PowerPoint gardent la version du dépôt.

## 13. Ce que ce projet montre

Une enquête par sondage traitée de bout en bout : plan de sondage respecté, contrôle contre les chiffres officiels, marges d'erreur justes, question « pourquoi » creusée à profil égal, et critique du questionnaire.

Projets liés : [kiva-inclusion-analysis](https://github.com/Oladk/kiva-inclusion-analysis) (microcrédit en Afrique subsaharienne) · [microfinance-benin-diagnostic](https://github.com/Oladk/microfinance-benin-diagnostic).

Auteur : Ronald Oladé Dossou-Kohi, statisticien (ISE), analyste de données. [GitHub](https://github.com/Oladk)
