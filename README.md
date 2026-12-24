# Au Bénin, mobile money touche bien plus d'adultes que la banque, mais beaucoup d'adultes n'ont ni l'un ni l'autre

**Données réelles et publiques :** enquête Afrobaromètre au Bénin, 2024 (1 200 adultes) et 2022. Mission fictive pour un programme d'inclusion financière.

**La question.** Qui n'a toujours ni banque ni mobile money au Bénin en 2024 ? Quels profils sont les plus concernés, et par quel canal les atteindre ? L'enquête ne demande pas aux gens pourquoi ils n'ont pas de compte : on regarde donc quels profils vont avec l'absence de compte, en comparant des personnes semblables.

**Ce que montrent les chiffres.**
- 73 % des adultes ont un compte mobile money à leur nom (avec la marge d'erreur, entre 70 % et 77 %). Seulement 21 % ont un compte bancaire. 25 % n'ont ni l'un ni l'autre, et c'est 42 % chez les femmes qui vivent à la campagne.
- 81 % des hommes ont mobile money, contre 65 % des femmes. Mais les femmes ont aussi moins souvent un téléphone à leur nom (75 % contre 92 %). Parmi les personnes qui ont un téléphone, l'écart n'est plus que de 4 points (85 % contre 88 %), trop petit pour être sûr. Pour mobile money, l'écart entre femmes et hommes va donc surtout avec l'écart de téléphone. Pour la banque, l'écart reste à confirmer : 8 points de moins pour les femmes ici, entre personnes comparables, mais aucun écart dans l'enquête Findex 2024.
- Le nord est le plus en retard : 42 % des adultes n'y ont ni banque ni mobile money, contre 17 % ailleurs.
- Le plus grand écart s'observe selon les études : 45 % des adultes qui ne sont pas allés à l'école n'ont ni banque ni mobile money, contre 1 % de ceux qui ont fait des études supérieures. Entre personnes comparables, l'écart entre ville et campagne devient trop petit pour être sûr.

> **Une autre enquête donne un chiffre plus bas.** Selon Afrobaromètre (début 2024), 73 % des adultes ont mobile money et 25 % n'ont ni banque ni mobile money. Selon la Banque mondiale ([enquête Findex](https://www.worldbank.org/en/publication/globalfindex), septembre 2024), 45 % ont mobile money et 48 % n'ont aucun compte. Les deux enquêtes sont proches pour la banque (21 % et 20 %). L'écart vient surtout de mobile money. Raisons possibles : Afrobaromètre demande si on possède un compte, Findex si on s'en est servi dans l'année ; les personnes interrogées par Afrobaromètre sont plus instruites. L'âge n'explique presque rien : chez les 25 ans et plus, l'écart reste de 27 points. Nous ne savons pas quel chiffre est le plus juste. Vrai dans les deux : mobile money dépasse la banque, et les femmes en ont moins que les hommes.

![Téléphone et mobile money selon le sexe](figures/02_genre_telephone.png)

**Recommandations :**
1. Ouvrir un premier compte à ceux qui n'en ont pas. Six sur dix n'ont pas de téléphone à eux : pour eux, commencer par le téléphone. Aux quatre autres, proposer directement mobile money.
2. Viser d'abord les femmes : deux personnes sur trois sans banque ni mobile money. Tirer au sort les villages servis en premier, pour voir si l'aide marche.
3. Commencer par le nord (Alibori, Atacora, Borgou, Donga) : 32 % des adultes du pays, mais 53 % de ceux qui n'ont ni banque ni mobile money.
4. Avant de fixer un objectif chiffré, poser les deux questions aux mêmes personnes : « avez-vous un compte ? » et « l'avez-vous utilisé cette année ? ». Citer aussi la microfinance.

**Livrables :** [note d'une page](livrables/Note_inclusion_financiere_Benin_2024.pdf) · [support de présentation](livrables/Benin_inclusion_financiere_2024.pdf) ([PowerPoint](livrables/Benin_inclusion_financiere_2024.pptx)) · [rapport détaillé et méthode](livrables/Rapport_methodologique_inclusion_financiere_Benin_2024.pdf) · [dictionnaire des variables](codebook/dictionnaire_des_variables.csv) · [journal des vérifications](docs/journal_des_controles.md) · [revue critique du questionnaire](docs/revue_critique_questionnaire.md)

> **In short (English).** This project uses the public Afrobarometer survey of Benin (early 2024, 1,200 citizens aged 18+), with design-based confidence intervals. 73% report owning a mobile money account, 21% a bank account, and 25% neither. The World Bank's Global Findex (September 2024, ages 15+) finds much lower mobile money use: 45%, with 48% having no account. Bank figures are close; the mobile money gap is not fully explained. Both surveys agree that mobile money reaches more adults than banks, and fewer women than men. In Afrobarometer, the 16-point gender gap falls to 4 points (not significant) among phone owners.

---

## Quatre mots utilisés ici

- **Marge d'erreur.** Avec 1 200 personnes interrogées, chaque pourcentage est une estimation. La fourchette donnée contient la vraie valeur 95 fois sur 100. Elle ne compte que le hasard du tirage, pas les refus (81 % de réponses) ni les erreurs de réponse.
- **Écart sûr.** Un écart plus grand que sa marge d'erreur (les statisticiens disent « significatif »). Un écart « trop petit pour être sûr » peut exister, mais l'enquête ne permet pas de l'affirmer.
- **Personnes comparables.** Des personnes de même sexe, même âge, mêmes études, même métier, même département, même milieu, et qui manquent aussi souvent d'argent liquide (les statisticiens disent « à profil égal »).
- **Point.** 81 % contre 65 %, c'est 16 points d'écart.

## 1. Le contexte

Un programme d'inclusion financière (lecteur fictif) doit choisir par quel canal atteindre les adultes sans compte, et qui viser en premier. Il lui faut des chiffres nationaux fiables, avec leur marge d'erreur, et une idée des profils les plus concernés.

## 2. Les trois questions

1. Combien d'adultes ont un compte, et lequel : banque ou mobile money ?
2. Qui n'en a aucun ?
3. Les écarts observés (femmes, campagne, études) tiennent-ils encore entre personnes comparables ?

Ce que cela aide à décider : le canal (agence ou téléphone), les publics à viser en premier, et ce qu'il faut mesurer à la prochaine enquête.

## 3. Les données

| | |
|---|---|
| Source | [Afrobaromètre](https://www.afrobarometer.org/countries/benin/), enquêtes au Bénin de 2024 (série 10) et de 2022 (série 9), partenaire national IREG |
| Licence | Données libres d'usage en citant la source. Les fichiers ne sont pas copiés dans ce dépôt : `scripts/get_data.py` les télécharge (sans inscription) et vérifie leur empreinte |
| Dates | du 29 janvier au 10 février 2024 d'après les dates d'entretien du fichier (le résumé officiel indique le 9 février) ; du 9 au 22 janvier 2022 |
| Qui | 1 200 citoyens béninois de 18 ans et plus à chaque enquête, entretiens en face à face |
| Questions clés | Q90E compte bancaire, Q90F téléphone portable, Q90G compte mobile money (posée en 2024 seulement). Le questionnaire officiel écrit « compte d'argent mobile » ; on dit ici « mobile money », le mot employé au Bénin |
| Ce qui manque | l'usage des comptes, les comptes de microfinance nommés comme tels, le revenu, les raisons de ne pas avoir de compte |

## 4. La méthode

- **Comment l'enquête choisit les personnes.** Afrobaromètre tire d'abord 150 quartiers ou villages, répartis par département et par milieu, puis interroge 8 adultes dans chacun. Des voisins se ressemblent : les marges d'erreur doivent donc être plus larges que pour un tirage entièrement au hasard (1,6 fois la variance d'un tirage au hasard pour la banque, 1,8 pour mobile money).
- **Le village de chaque personne, retrouvé.** Le fichier public ne dit pas dans quel village chaque personne a été interrogée. Les 8 personnes d'un même village partagent les mêmes observations notées par l'enquêteur, la même commune, le même milieu et le même poids : on obtient exactement 150 groupes de 8, chacun dans un seul des 23 groupes « département et milieu ». Vérification par une autre voie : le poids seul retrouve déjà 149 groupes, dont 148 de 8.
- **Pourcentages et écarts.** Chaque marge d'erreur tient compte du tirage par village, y compris pour les sous-groupes (femmes, campagne...).
  *Pour les lecteurs techniques :* linéarisation de Taylor, sous-groupes traités comme des domaines.
- **Comparer des personnes semblables.** Un modèle calcule, pour chaque écart, ce qu'il devient quand les autres caractéristiques sont les mêmes. Le résultat est donné en points, facile à lire. La marge d'erreur est obtenue en refaisant le calcul 150 fois, en retirant un village à chaque fois.
  *Pour les lecteurs techniques :* régression logistique pondérée, effets marginaux moyens, erreurs types par jackknife (JKn).
- **De 2022 à 2024.** Deux enquêtes indépendantes : leurs incertitudes s'additionnent.

Pourquoi Python et pas R (`survey`) : tout le portfolio tourne dans le même environnement Python. Les marges d'erreur sont vérifiées avec la bibliothèque spécialisée samplics : identiques sur les 20 chiffres testés. Cela vérifie le calcul, pas le regroupement par village, vérifié à part.

## 5. Les vérifications

36 vérifications automatiques, toutes réussies ([journal](docs/journal_des_controles.md)). Les plus importantes :
- les 10 pourcentages publiés dans le [résumé officiel des résultats](https://www.afrobarometer.org/publication/resume-des-resultats-lenquete-afrobarometer-round-10-au-benin/) sont retrouvés exactement, au dixième près (par exemple 20,9 % pour le compte bancaire et 73,4 % pour mobile money) : le fichier est bien lu, ce qui ne prouve pas que les réponses sont exactes ;
- 150 groupes de 8 personnes, au moins 2 par département et milieu, somme des poids égale à 1 200.

Règles qui changent les chiffres : seul « possède personnellement » compte comme oui ; « je ne sais pas » et les refus comptent comme non, comme dans les tableaux officiels (23 adultes sur 1 200 pour la banque ; les retirer donne 21,4 % au lieu de 20,9 %). Toutes les règles sont dans [`codebook/regles_de_recodage.csv`](codebook/regles_de_recodage.csv).

## 6. Résultats clés

| Résultat | Chiffre | Table |
|---|---|---|
| Ont un compte mobile money à leur nom | 73,4 % (de 70,0 % à 76,8 %) | `tables/01_niveaux_2024.csv` |
| Ont un compte bancaire à leur nom | 20,9 % (de 18,0 % à 23,8 %) | `tables/01_niveaux_2024.csv` |
| N'ont aucun des deux | 24,8 % (de 21,4 % à 28,3 %) | `tables/01_niveaux_2024.csv` |
| Ont mobile money mais pas de compte bancaire | 54,3 % | `tables/01_niveaux_2024.csv` |
| Ni banque ni mobile money : femmes à la campagne ; hommes en ville | 41,9 % ; 10,9 % | `tables/02_groupes_2024.csv` |
| Ni banque ni mobile money : aucune école ; études supérieures | 45,1 % ; 1,1 % | `tables/02_groupes_2024.csv` |
| Écart femmes et hommes sur mobile money : tous les adultes ; seulement ceux qui ont un téléphone | 16,4 points ; 3,6 points (marge de −9,0 à +1,8) | `tables/04b_ecart_genre_avec_sans_telephone.csv` |
| Pas de compte mobile money à leur nom, mais quelqu'un du ménage en a un : femmes (hommes) | 20,5 % (7,4 %) | `tables/04_genre_telephone_mobile_money.csv` |
| Compte bancaire dans une zone sans banque ni microfinance : écart observé, puis entre personnes comparables | −19,4 points ; −12,0 points | `tables/05_effets_profil_egal.csv` |
| L'autre enquête (Findex) : mobile money en 2017, 2021 et 2024 | 18 %, 37 % et 45 % | `tables/08_findex.csv` |
| Compte bancaire en 2022, puis en 2024 | 17,8 %, puis 20,9 % : hausse trop petite pour être sûre (marge de −0,9 à +7,2 points) | `tables/06_evolution_2022_2024.csv` |

## 7. Graphiques

| | |
|---|---|
| ![](figures/01_niveaux_2024.png) | ![](figures/03_sans_compte_instruction.png) |
| ![](figures/04_sans_compte_departements.png) | ![](figures/05_ecarts_profil_egal.png) |

## 8. Ce qu'il faut en comprendre

- **Le téléphone d'abord.** Sans téléphone à leur nom, seulement 4 % des femmes ont mobile money. Avec un téléphone, 85 %, contre 88 % des hommes. Un calcul simple : si les femmes avaient autant de téléphones que les hommes, l'écart passerait de 16 à 3 points. Environ 13 des 16 points vont donc avec l'écart de téléphone. C'est un calcul de répartition, pas la preuve d'une cause.
- **Prudence quand on « tient compte du téléphone ».** Entre personnes comparables et à téléphone égal, l'écart entre femmes et hommes n'est plus que de 3,9 points (marge de −8,7 à +1,0), trop petit pour être sûr. Mais le téléphone est une étape pour avoir mobile money (le compte est lié à la puce), pas un simple détail : en tenir compte montre où se trouve l'écart, pas sa cause.
- **Pour la banque, l'écart entre femmes et hommes reste à confirmer.** Ici, entre personnes comparables, les femmes ont 7,7 points de moins de chances d'avoir un compte bancaire (marge de −13,3 à −2,1). Mais Findex trouve la même part chez les femmes et les hommes en 2024 (20 % et 20 %), alors qu'il trouvait un écart en 2021 (18 % et 31 %) : `tables/08_findex.csv`.
- **Ville et campagne.** À la campagne, 12,6 points de moins ont mobile money qu'en ville. Entre personnes comparables, il reste 4,3 points (marge de −10,1 à +1,5) : trop petit pour être sûr, mais pas forcément zéro. L'écart se réduit quand on tient compte des études, du métier et du département. Findex ne trouve que 2 points d'écart : ce résultat reste fragile.
- **Moins de comptes bancaires loin des agences.** Là où il n'y a ni banque ni microfinance dans la zone, 12 points de moins ont un compte bancaire, même entre personnes comparables. Mais les agences s'installent aussi là où sont déjà les clients : on ne sait pas dans quel sens va le lien.
- Ce sont des liens, pas des causes : les personnes comparées se ressemblent sur ce qui est mesuré, pas sur tout.

## 9. Recommandations

Voir le haut de la page et la [note](livrables/Note_inclusion_financiere_Benin_2024.pdf). Elles découlent des liens observés ; leur effet réel doit être mesuré, par exemple en tirant au sort les villages servis en premier.

## 10. Limites

- Une autre enquête (Findex) trouve beaucoup moins de comptes mobile money : le niveau exact reste incertain.
- L'enquête dit qui a un compte, pas qui s'en sert ; un compte de microfinance n'est pas clairement compté comme « compte bancaire ».
- Des liens, pas des causes.
- Départements : 64 à 176 personnes interrogées chacun, marges d'erreur larges. Avec douze comparaisons (correction de Holm), seul l'Atacora (54 %) est nettement au-dessus du reste du pays. Le Borgou (44 %), le Mono (38 %) et l'Alibori (37 %) le sont peut-être aussi, mais les résultats varient trop d'un village à l'autre pour l'affirmer. Les quatre départements du nord réunis comptent 42 % d'adultes sans banque ni mobile money (de 34 % à 50 %), contre 17 % ailleurs ; ce groupe a été formé après lecture des résultats.
- Le village de chaque personne est reconstitué, pas fourni : c'est cohérent avec le plan publié, mais cela reste une reconstitution.
- La question sur mobile money n'a pas été posée en 2022 : pas d'évolution possible.

## 11. Outils

Python 3.14 : pandas, pyreadstat (lecture des fichiers SPSS), statsmodels (régression), matplotlib ; samplics pour la deuxième vérification. Support PowerPoint par pptxgenjs, note et rapport en PDF par Microsoft Edge.

```
scripts/get_data.py            téléchargement et empreintes
scripts/prepare.py             recodage, groupes par village, vérifications, dictionnaire
scripts/survey.py              calculs (Taylor, jackknife)
scripts/analysis.py            tables et chiffres clés
scripts/findex.py              chiffres de l'autre enquête (API de la Banque mondiale)
scripts/figures.py             graphiques
scripts/check_variance.py      deuxième vérification des marges d'erreur
scripts/build_deliverables.py  support, note, rapport, journal, revue du questionnaire
```

## 12. Refaire l'analyse

```
pip install -r requirements.txt
python scripts/run_all.py
```

Les livrables demandent aussi Windows, Node.js (`npm install` dans `scripts/support/`), PowerPoint (PDF du support) et Microsoft Edge (PDF de la note et du rapport). Sans eux, toutes les tables, figures et documents de `docs/` sont refaits ; seuls les trois livrables PDF et PowerPoint gardent la version du dépôt.

## 13. Ce que ce projet montre

Une enquête par sondage traitée de bout en bout : tirage respecté, vérification contre les chiffres officiels, marges d'erreur justes, comparaison entre personnes semblables, critique du questionnaire, et des livrables écrits pour être compris par un lecteur non statisticien.

Projets liés : [kiva-inclusion-analysis](https://github.com/Oladk/kiva-inclusion-analysis) (microcrédit en Afrique subsaharienne) · [microfinance-benin-diagnostic](https://github.com/Oladk/microfinance-benin-diagnostic).

Auteur : Ronald Oladé Dossou-Kohi, statisticien (ISE), analyste de données. [GitHub](https://github.com/Oladk)
