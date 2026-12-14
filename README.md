# Au Bénin, mobile money touche bien plus d'adultes que la banque, mais un adulte sur quatre n'a aucun compte

**Données réelles et publiques :** enquête Afrobaromètre au Bénin, 2024 (1 200 adultes) et 2022. Mission fictive pour un programme d'inclusion financière.

**La question.** Qui n'a toujours aucun compte au Bénin en 2024 ? Quels profils sont les plus concernés, et par quel canal les atteindre ? L'enquête ne demande pas aux gens pourquoi ils n'ont pas de compte : on regarde donc quels profils vont avec l'absence de compte, en comparant des personnes semblables.

**Ce que montrent les chiffres.**
- 73 % des adultes ont un compte mobile money à leur nom (avec la marge d'erreur, entre 70 % et 77 %). Seulement 21 % ont un compte bancaire. 25 % n'ont ni l'un ni l'autre, et c'est 42 % chez les femmes qui vivent à la campagne.
- 81 % des hommes ont mobile money, contre 65 % des femmes. Mais les femmes ont aussi moins souvent un téléphone à leur nom (75 % contre 92 %). Parmi les personnes qui ont un téléphone, l'écart n'est plus que de 4 points (85 % contre 88 %), trop petit pour être sûr. Pour mobile money, l'écart entre femmes et hommes va donc surtout avec l'écart de téléphone. Pour la banque, un écart sûr demeure entre personnes comparables (8 points de moins pour les femmes).
- Le plus grand écart s'observe selon les études : 45 % des adultes qui ne sont pas allés à l'école n'ont aucun compte, contre 1 % de ceux qui ont fait des études supérieures. Entre personnes comparables, l'écart entre ville et campagne devient trop petit pour être sûr.

![Téléphone et mobile money selon le sexe](figures/02_genre_telephone.png)

**Recommandations** (chacune avec ce qu'on suit et un moyen de vérifier qu'elle marche) :
1. Tester l'épargne et le petit crédit par mobile money, le canal qui touche déjà 73 % des adultes, d'abord auprès des 54 % qui ont mobile money mais pas de banque. Commencer dans quelques communes et les comparer à d'autres : l'enquête ne dit pas si les gens en veulent, l'essai le dira.
2. Pour les femmes, commencer par le téléphone : aider à avoir un téléphone et un compte à leur nom, en tirant au sort les villages servis en premier pour mesurer l'effet.
3. Envoyer plus d'agents de terrain dans l'Atacora, le Borgou et l'Alibori, et vers les adultes qui ne sont pas allés à l'école.
4. À la prochaine enquête, mesurer l'usage : comptes de microfinance, utilisation sur 30 jours, raisons de ne pas avoir de compte.

**Livrables :** [note d'une page](livrables/Note_inclusion_financiere_Benin_2024.pdf) · [support de présentation](livrables/Benin_inclusion_financiere_2024.pdf) ([PowerPoint](livrables/Benin_inclusion_financiere_2024.pptx)) · [rapport détaillé et méthode](livrables/Rapport_methodologique_inclusion_financiere_Benin_2024.pdf) · [dictionnaire des variables](codebook/dictionnaire_des_variables.csv) · [journal des vérifications](docs/journal_des_controles.md) · [revue critique du questionnaire](docs/revue_critique_questionnaire.md)

> **In short (English).** Using the public Afrobarometer survey of Benin (2024, 1,200 adults), this project estimates who holds a bank or mobile money account, with design-based confidence intervals. The survey clusters are not in the public file: they are rebuilt (150 clusters of 8), and the weighted results match Afrobarometer's published figures to the decimal. 73% of adults hold a mobile money account, 21% a bank account, 25% neither. The gender gap in mobile money (16 points) shrinks to 4 points (not significant) among phone owners: for women, the mobile money gap goes hand in hand with a phone gap (75% own a phone, against 92% of men).

---

## Quatre mots utilisés ici

- **Marge d'erreur.** Avec 1 200 personnes interrogées, chaque pourcentage est une estimation. La fourchette donnée contient la vraie valeur 95 fois sur 100.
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
| Qui | 1 200 adultes de 18 ans et plus à chaque enquête, entretiens en face à face |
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
- les 10 pourcentages publiés dans le [résumé officiel des résultats](https://www.afrobarometer.org/publication/resume-des-resultats-lenquete-afrobarometer-round-10-au-benin/) sont retrouvés exactement, au dixième près (par exemple 20,9 % pour le compte bancaire et 73,4 % pour mobile money) : les poids et les recodages sont justes ;
- 150 groupes de 8 personnes, au moins 2 par département et milieu, somme des poids égale à 1 200.

Règles qui changent les chiffres : seul « possède personnellement » compte comme oui ; « je ne sais pas » et les refus comptent comme non, comme dans les tableaux officiels (23 adultes sur 1 200 pour la banque ; les retirer donne 21,4 % au lieu de 20,9 %). Toutes les règles sont dans [`codebook/regles_de_recodage.csv`](codebook/regles_de_recodage.csv).

## 6. Résultats clés

| Résultat | Chiffre | Table |
|---|---|---|
| Ont un compte mobile money à leur nom | 73,4 % (de 70,0 % à 76,8 %) | `tables/01_niveaux_2024.csv` |
| Ont un compte bancaire à leur nom | 20,9 % (de 18,0 % à 23,8 %) | `tables/01_niveaux_2024.csv` |
| N'ont aucun des deux | 24,8 % (de 21,4 % à 28,3 %) | `tables/01_niveaux_2024.csv` |
| Ont mobile money mais pas de compte bancaire | 54,3 % | `tables/01_niveaux_2024.csv` |
| Sans aucun compte : femmes à la campagne ; hommes en ville | 41,9 % ; 10,9 % | `tables/02_groupes_2024.csv` |
| Sans aucun compte : aucune école ; études supérieures | 45,1 % ; 1,1 % | `tables/02_groupes_2024.csv` |
| Écart femmes et hommes sur mobile money : tous les adultes ; seulement ceux qui ont un téléphone | 16,4 points ; 3,6 points (marge de −9,0 à +1,8) | `tables/04b_ecart_genre_avec_sans_telephone.csv` |
| Pas de compte mobile money à leur nom, mais quelqu'un du ménage en a un : femmes (hommes) | 20,5 % (7,4 %) | `tables/04_genre_telephone_mobile_money.csv` |
| Compte bancaire dans une zone sans banque ni microfinance : écart observé, puis entre personnes comparables | −19,4 points ; −12,0 points | `tables/05_effets_profil_egal.csv` |
| Compte bancaire en 2022, puis en 2024 | 17,8 %, puis 20,9 % : hausse trop petite pour être sûre (marge de −0,9 à +7,2 points) | `tables/06_evolution_2022_2024.csv` |

## 7. Graphiques

| | |
|---|---|
| ![](figures/01_niveaux_2024.png) | ![](figures/03_sans_compte_instruction.png) |
| ![](figures/04_sans_compte_departements.png) | ![](figures/05_ecarts_profil_egal.png) |

## 8. Ce qu'il faut en comprendre

- **Le téléphone d'abord.** Sans téléphone à leur nom, seulement 4 % des femmes ont mobile money. Avec un téléphone, 85 %, contre 88 % des hommes. Un calcul simple : si les femmes avaient autant de téléphones que les hommes, l'écart passerait de 16 à 3 points. Environ 13 des 16 points vont donc avec l'écart de téléphone. C'est un calcul de répartition, pas la preuve d'une cause.
- **Prudence quand on « tient compte du téléphone ».** Entre personnes comparables et à téléphone égal, l'écart entre femmes et hommes n'est plus que de 3,9 points (marge de −8,7 à +1,0), trop petit pour être sûr. Mais le téléphone est une étape pour avoir mobile money (le compte est lié à la puce), pas un simple détail : en tenir compte montre où se trouve l'écart, pas sa cause.
- **Pour la banque, l'écart entre femmes et hommes reste net.** Entre personnes comparables, les femmes ont 7,7 points de moins de chances d'avoir un compte bancaire (marge de −13,3 à −2,1).
- **Ville et campagne.** À la campagne, 12,6 points de moins ont mobile money qu'en ville. Entre personnes comparables, il reste 4,3 points (marge de −10,1 à +1,5) : trop petit pour être sûr, mais pas forcément zéro. L'écart se réduit quand on tient compte des études, du métier et du département.
- **Moins de comptes bancaires loin des agences.** Là où il n'y a ni banque ni microfinance dans la zone, 12 points de moins ont un compte bancaire, même entre personnes comparables. Mais les agences s'installent aussi là où sont déjà les clients : on ne sait pas dans quel sens va le lien.
- Ce sont des liens, pas des causes : les personnes comparées se ressemblent sur ce qui est mesuré, pas sur tout.

## 9. Recommandations

Voir le haut de la page et la [note](livrables/Note_inclusion_financiere_Benin_2024.pdf). Chaque action a un chiffre à suivre et un moyen de vérifier qu'elle marche (communes test, tirage au sort des villages servis en premier).

## 10. Limites

- L'enquête dit qui a un compte, pas qui s'en sert ; un compte de microfinance n'est pas clairement compté comme « compte bancaire ».
- Des liens, pas des causes.
- Départements : 64 à 176 personnes interrogées chacun, marges d'erreur larges. Chaque département est comparé au reste du pays : l'Atacora, le Borgou et l'Alibori sont au-dessus, avec un écart plus grand que la marge d'erreur. Le Mono (38 %, de 22 % à 53 %) est au niveau de l'Alibori, mais trop peu de personnes y ont été interrogées pour conclure.
- Le village de chaque personne est reconstitué, pas fourni : c'est cohérent avec le plan publié, mais cela reste une reconstitution.
- La question sur mobile money n'a pas été posée en 2022 : pas d'évolution possible.

## 11. Outils

Python 3.14 : pandas, pyreadstat (lecture des fichiers SPSS), statsmodels (régression), matplotlib ; samplics pour la deuxième vérification. Support PowerPoint par pptxgenjs, note et rapport en PDF par Microsoft Edge.

```
scripts/get_data.py            téléchargement et empreintes
scripts/prepare.py             recodage, groupes par village, vérifications, dictionnaire
scripts/survey.py              calculs (Taylor, jackknife)
scripts/analysis.py            tables et chiffres clés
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
