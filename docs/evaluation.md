
# CV2Career — Évaluation expérimentale

## 1. Introduction

L'objectif de cette étude expérimentale est d'évaluer
les performances, la fiabilité et les limites des
différents composants de CV2Career.

L'évaluation repose sur deux approches complémentaires :

- Une évaluation individuelle des composants.
- Une évaluation de bout en bout du pipeline.

Les expériences portent sur l'extraction documentaire,
la reconnaissance optique de caractères, la classification
professionnelle, l'analyse des offres, le matching,
la génération des questions et les temps de traitement.

---

## 2. Questions expérimentales

Les expérimentations cherchent à répondre aux questions suivantes :

- Q1 : Le système extrait-il correctement les informations des CV ?
- Q2 : L'OCR permet-il de traiter efficacement les CV scannés ?
- Q3 : Les exigences des offres sont-elles correctement identifiées ?
- Q4 : La classification identifie-t-elle les domaines attendus ?
- Q5 : Le matching calcule-t-il correctement les correspondances ?
- Q6 : Les erreurs d'extraction affectent-elles les scores finaux ?
- Q7 : L'amélioration du prompt améliore-t-elle les questions ?
- Q8 : Quels sont les principaux coûts temporels du système ?
- Q9 : Le système reste-t-il fonctionnel en cas d'échec de Gemini ?

---

## 3. Constitution des corpus

### 3.1. Corpus de développement

Le corpus de développement comprend cinq CV numériques
synthétiques représentant différents profils.

| Document | Profil |
|---|---|
| cv_01_ia.pdf | Intelligence Artificielle |
| cv_02_data_analyst.pdf | Data Analyst |
| cv_03_backend.pdf | Développement Backend |
| cv_04_ml_engineer.pdf | Machine Learning Engineer |
| cv_05_sans_competences.pdf | CV sans section Compétences |

Les documents ont été annotés afin de disposer
de références pour l'évaluation.

Ce corpus a également servi à identifier les erreurs
et à améliorer les règles d'extraction.

### 3.2. Corpus de test indépendant

Quatre CV supplémentaires ont été créés afin
d'évaluer le comportement du système sur des
documents non utilisés pour ajuster les règles initiales.

| Document | Profil |
|---|---|
| cv_06_data_scientist.pdf | Data Scientist |
| cv_07_python.pdf | Développement Python |
| cv_08_ingenieur_ia.pdf | Ingénieur IA |
| cv_09_data_analyst.pdf | Data Analyst |

Les annotations couvrent :

- Les compétences.
- Les formations.
- Les expériences professionnelles.
- Les projets techniques.

Les erreurs observées sur ce corpus ont été conservées
dans les résultats afin de documenter les limites
de généralisation du système.

### 3.3. Corpus OCR

Les cinq CV numériques de développement ont été
convertis en documents PDF contenant uniquement
des images.

La rasterisation a été réalisée à 300 DPI.

Le corpus comprend donc :

- 5 documents numériques de référence.
- 5 versions scannées synthétiques.

Les versions scannées ne constituent pas de nouveaux
CV indépendants, mais des variantes des documents initiaux.

### 3.4. Corpus des offres

Le corpus comprend sept offres d'emploi synthétiques
représentant différents formats et cas particuliers.

| Offre | Caractéristique principale |
|---|---|
| Offre 01 | Data Scientist |
| Offre 02 | Développement Backend |
| Offre 03 | Data Analyst |
| Offre 04 | Machine Learning Engineer |
| Offre 05 | Compétences souhaitées uniquement |
| Offre 06 | Compétences inconnues du vocabulaire initial |
| Offre 07 | Absence d'exigences exploitables |

Six offres sont considérées comme valides et une
comme invalide.

### 3.5. Corpus de classification

L'évaluation utilise des listes synthétiques
de compétences associées à des domaines professionnels.

Elle comprend :

- 9 scénarios initiaux.
- 12 scénarios supplémentaires.

Les trois domaines étudiés sont :

- Intelligence Artificielle / Data Science.
- Data Analysis.
- Développement Python.

### 3.6. Scénarios Gemini

Cinq scénarios d'entretien ont été définis pour
évaluer la génération des questions.

Ils représentent notamment différents types
de compétences correspondantes et non déclarées,
ainsi que différents contextes professionnels.

---

## 4. Métriques d'évaluation

### 4.1. Précision

La précision mesure la proportion des éléments
correctement extraits parmi les éléments détectés.

$$
Precision = \frac{TP}{TP + FP}
$$

### 4.2. Rappel

Le rappel mesure la proportion des éléments
de référence correctement retrouvés.

$$
Rappel = \frac{TP}{TP + FN}
$$

### 4.3. F1-score

Le F1-score représente la moyenne harmonique
de la précision et du rappel.

$$
F1 = 2 \times
\frac{Precision \times Rappel}
{Precision + Rappel}
$$

Avec :

- TP : vrais positifs.
- FP : faux positifs.
- FN : faux négatifs.

### 4.4. Exact Match Ratio

Cette métrique mesure la proportion des exemples
pour lesquels le résultat complet correspond
exactement à l'annotation de référence.

$$
EMR = \frac{1}{N}
\sum_{i=1}^{N}
\mathbb{1}(\hat{Y_i} = Y_i)
$$

### 4.5. Hamming Loss

Pour la classification multi-label, la Hamming Loss
mesure la proportion des décisions de classification
incorrectes parmi toutes les décisions possibles.

$$
HL = \frac{1}{N \times L}
\sum_{i=1}^{N}
\sum_{j=1}^{L}
\mathbb{1}(\hat{y}_{ij} \neq y_{ij})
$$

### 4.6. Word Error Rate

Le Word Error Rate mesure les erreurs de
reconnaissance de mots lors de l'OCR.

$$
WER = \frac{S + D + I}{N}
$$

Avec :

- S : substitutions.
- D : suppressions.
- I : insertions.
- N : nombre de mots dans le texte de référence.

### 4.7. Mean Absolute Error

L'erreur absolue moyenne mesure l'écart moyen
entre les scores calculés et les scores attendus.

$$
MAE = \frac{1}{N}
\sum_{i=1}^{N}
|y_i - \hat{y_i}|
$$

---

## 5. Expérience 1 — Extraction des informations

### 5.1. Objectif

Évaluer la capacité des extracteurs à identifier
les informations structurées des CV.

### 5.2. Protocole

Pour chaque document :

1. Extraire le texte du PDF.
2. Identifier les sections.
3. Construire le profil candidat.
4. Comparer les informations aux annotations.
5. Calculer les métriques d'extraction.

### 5.3. Résultats sur le corpus de développement

| Information | TP | FP | FN | F1-score |
|---|---:|---:|---:|---:|
| Compétences | 26 | 1 | 0 | 98,11 % |
| Formations | 5 | 0 | 0 | 100 % |
| Expériences | 4 | 0 | 0 | 100 % |
| Projets | 2 | 0 | 0 | 100 % |

Ces résultats sont obtenus après amélioration
des règles d'extraction.

### 5.4. Résultats sur le corpus indépendant

| Information | TP | FP | FN | F1-score |
|---|---:|---:|---:|---:|
| Compétences | 14 | 0 | 0 | 100 % |
| Formations | 5 | 0 | 0 | 100 % |
| Expériences | 3 | 1 | 1 | 75 % |
| Projets | 3 | 0 | 1 | 85,71 % |

### 5.5. Correspondance exacte

| Information | CV indépendants exacts |
|---|---:|
| Compétences | 4/4 |
| Formations | 4/4 |
| Expériences | 3/4 |
| Projets | 3/4 |
| Ensemble des quatre catégories | 2/4 |

### 5.6. Analyse des erreurs

#### CV 04

Une catégorie intitulée Machine Learning a été
interprétée comme une compétence déclarée alors
que cette compétence ne figurait pas dans
l'annotation attendue.

Cette erreur illustre la difficulté de distinguer
un intitulé de catégorie d'une compétence effective.

#### CV 07

Un projet ne contenant pas d'année n'a pas
été correctement détecté.

Cette erreur provient de la dépendance des
heuristiques à certains formats de dates.

#### CV 09

Le poste, l'entreprise et la période étaient
présentés sur trois lignes distinctes.

Le système a retrouvé la période et les missions,
mais n'a pas correctement identifié certains
champs de l'expérience.

### 5.7. Conclusion

Les résultats montrent une bonne capacité
d'extraction sur les formats étudiés.

Les principales difficultés concernent les
expériences et les projets présentant des
structures inhabituelles.

La taille limitée des corpus ne permet pas
de généraliser ces performances à tous les CV.

---

## 6. Expérience 2 — Évaluation OCR

### 6.1. Objectif

Mesurer la capacité du système à traiter
les CV scannés sans couche textuelle native.

### 6.2. Configuration

| Paramètre | Valeur |
|---|---|
| Documents numériques | 5 |
| Documents scannés synthétiques | 5 |
| Résolution de rasterisation | 300 DPI |
| Résolution OCR | 200 DPI |
| Langues OCR | Français et anglais |

### 6.3. Protocole

Le texte des PDF numériques est utilisé
comme référence.

Les documents scannés sont analysés par OCR,
puis les textes obtenus sont normalisés
et comparés aux références.

La distance d'édition entre les séquences
de mots permet de calculer le WER.

### 6.4. Résultats

| Indicateur | Résultat |
|---|---:|
| Déclenchement OCR sur les scans | 5/5 |
| Déclenchement OCR inutile sur les PDF numériques | 0/5 |
| Pages restées sans texte après OCR | 0 |
| Nombre de mots de référence | 222 |
| Nombre total d'erreurs d'édition | 2 |
| WER global | 0,90 % |
| F1-score des compétences après OCR | 98,11 % |

### 6.5. Conservation des informations

Comparaison des profils obtenus depuis
les versions numériques et scannées.

| Information | Profils identiques |
|---|---:|
| Compétences | 5/5 |
| Formations | 4/5 |
| Expériences | 5/5 |
| Projets | 5/5 |

La différence observée dans une formation
concerne notamment le formatage du texte.

### 6.6. Limites

Les documents scannés sont des images
synthétiques de bonne qualité.

L'évaluation ne couvre pas suffisamment
les documents inclinés, flous, bruités,
manuscrits ou fortement dégradés.

---

## 7. Expérience 3 — Extraction des offres

### 7.1. Objectif

Évaluer l'identification des compétences
obligatoires et souhaitées dans les offres.

### 7.2. Protocole

Les sept offres sont analysées par
l'extracteur hybride.

Les compétences extraites sont comparées
aux annotations de référence.

Les décisions d'acceptation ou de rejet
des offres sont également évaluées.

### 7.3. Résultats

| Catégorie | Compétences annotées |
|---|---:|
| Obligatoires | 16 |
| Souhaitées | 14 |
| Total | 30 |

| Métrique | Résultat |
|---|---:|
| Vrais positifs | 30 |
| Faux positifs | 0 |
| Faux négatifs | 0 |
| Précision | 100 % |
| Rappel | 100 % |
| F1-score | 100 % |
| Décisions de validité correctes | 7/7 |
| Correspondance exacte | 7/7 |

### 7.4. Analyse

L'approche hybride permet de traiter
les sections explicites, les listes
et certaines formulations implicites.

Les résultats montrent également la capacité
du système à conserver des compétences
inconnues dans certains formats explicites.

Toutefois, sept offres synthétiques ne
constituent pas un corpus suffisamment
représentatif des offres réelles.

---

## 8. Expérience 4 — Classification multi-label

### 8.1. Objectif

Évaluer la capacité du classificateur
à identifier plusieurs domaines professionnels
à partir d'une liste de compétences.

### 8.2. Protocole

Le classificateur reçoit directement
des listes de compétences annotées.

Cette expérience isole le fonctionnement
de la classification des éventuelles
erreurs d'extraction PDF.

### 8.3. Résultats des scénarios supplémentaires

| Domaine | TP | TN | FP | FN |
|---|---:|---:|---:|---:|
| Intelligence Artificielle / Data Science | 5 | 7 | 0 | 0 |
| Data Analysis | 5 | 7 | 0 | 0 |
| Développement Python | 5 | 7 | 0 | 0 |
| Total | 15 | 21 | 0 | 0 |

Les 12 scénarios correspondent à 36 décisions
binaires de classification.

| Métrique | Résultat |
|---|---:|
| Micro Precision | 100 % |
| Micro Recall | 100 % |
| Micro F1-score | 100 % |
| Macro F1-score | 100 % |
| Exact Match Ratio | 100 % |
| Hamming Loss | 0 |

En incluant les neuf scénarios initiaux,
les 21 scénarios sont correctement classifiés.

### 8.4. Limites

Le classificateur repose sur des règles
et non sur un modèle supervisé entraîné.

Les scénarios sont synthétiques et les
annotations des domaines peuvent comporter
une part de subjectivité.

Les résultats ne démontrent donc pas une
capacité de généralisation parfaite.

---

## 9. Expérience 5 — Matching isolé

### 9.1. Objectif

Vérifier l'exactitude de l'algorithme de
matching indépendamment des extracteurs.

### 9.2. Protocole

Les compétences annotées de quatre CV
indépendants sont comparées aux exigences
annotées des six offres valides.

Nombre de comparaisons :

$$
4 \times 6 = 24
$$

Pour chaque comparaison, six champs
du résultat sont évalués :

- Score obligatoire.
- Score souhaité.
- Compétences obligatoires correspondantes.
- Compétences obligatoires non déclarées.
- Compétences souhaitées correspondantes.
- Compétences souhaitées non déclarées.

### 9.3. Résultats

| Indicateur | Résultat |
|---|---:|
| Comparaisons exactes | 24/24 |
| Champs conformes au protocole | 144/144 |
| MAE score obligatoire | 0,000833 |
| MAE score souhaité | 0,000556 |
| Erreur maximale | 0,003333 |

Les erreurs sont exprimées en points
de pourcentage.

Elles proviennent de l'arrondi des scores
à deux décimales.

Les catégories sans compétences obligatoires
sont exclues du calcul de la MAE obligatoire.

### 9.4. Conclusion

L'algorithme de matching calcule correctement
les correspondances et les scores sur
les entrées annotées étudiées.

---

## 10. Expérience 6 — Matching de bout en bout

### 10.1. Objectif

Mesurer les performances du pipeline réel
en intégrant les éventuelles erreurs
d'extraction des CV et des offres.

### 10.2. Protocole

Trois groupes de documents sont utilisés.

| Groupe | Documents | Offres | Comparaisons |
|---|---:|---:|---:|
| Développement numérique | 5 | 6 | 30 |
| Test indépendant | 4 | 6 | 24 |
| Documents scannés | 5 | 6 | 30 |
| Total | 14 | - | 84 |

Chaque document est analysé avant
le calcul du matching.

Les résultats sont comparés aux scores
et correspondances obtenus depuis les
annotations de référence.

### 10.3. Résultats

| Groupe | Exactes | Erreurs | Taux exact |
|---|---:|---:|---:|
| Développement numérique | 28 | 2 | 93,33 % |
| Test indépendant | 24 | 0 | 100 % |
| Documents scannés | 28 | 2 | 93,33 % |
| Total | 80 | 4 | 95,24 % |

### 10.4. Analyse des erreurs

Les quatre différences proviennent
d'une même compétence interprétée
différemment dans le CV 04 et sa
version scannée.

| Comparaison | Score attendu | Score obtenu |
|---|---:|---:|
| CV 04 / Offre 01 | 25 % | 50 % |
| CV 04 / Offre 04 | 66,67 % | 100 % |

Ces erreurs apparaissent également
sur la version scannée du CV 04.

### 10.5. Interprétation

Le matching isolé atteint 100 % sur
les comparaisons étudiées.

Le pipeline complet atteint 95,24 %.

La différence résulte des erreurs
d'extraction en amont et non d'une
erreur identifiée dans la formule
de calcul du matching.

Aucune erreur supplémentaire de matching
n'est observée sur les versions scannées
par rapport aux versions numériques.

### 10.6. Limites

Les 84 comparaisons ne constituent pas
84 observations indépendantes.

Elles reposent sur neuf CV distincts,
dont cinq possèdent une variante scannée,
et sur six offres valides.

---

## 11. Expérience 7 — Évaluation de Gemini

### 11.1. Objectif

Comparer deux versions successives
du prompt de génération des questions.

- V1 : première version fonctionnelle.
- V2 : version enrichie et mieux structurée.

Le modèle de langage reste identique.

### 11.2. Améliorations du prompt V2

- Contraintes renforcées de sélection des compétences.
- Priorité aux compétences obligatoires.
- Meilleure fidélité au contexte.
- Formulations conditionnelles.
- Neutralité des questions d'exploration.
- Diversification des questions.
- Amélioration de la profondeur technique.
- Contrôle des sources de personnalisation.
- Instructions contre le prompt injection.

La gestion du nombre effectif de questions
a également été améliorée dans le pipeline.

### 11.3. Grille d'évaluation

Chaque question est évaluée selon cinq
critères, sur une échelle de 1 à 5.

| Critère | Description |
|---|---|
| Pertinence | Adéquation avec la compétence évaluée |
| Adaptation | Prise en compte du profil |
| Fidélité | Respect des informations disponibles |
| Clarté | Qualité de la formulation |
| Profondeur technique | Niveau de précision technique |

Le score global correspond à la moyenne
des cinq critères.

### 11.4. Couverture des scénarios

| Indicateur | V1 | V2 |
|---|---:|---:|
| Scénarios prévus | 5 | 5 |
| Scénarios effectivement traités | 4 | 5 |
| Générations réussies | 4 | 5 |
| Questions générées | 16 | 19 |

Le cinquième scénario était exclu
du protocole V1, car il comportait
moins de quatre compétences disponibles.

La nouvelle gestion du nombre effectif
de questions permet de traiter ce cas.

### 11.5. Comparaison qualitative

La comparaison est réalisée sur les
quatre scénarios communs aux deux versions.

| Critère | V1 | V2 |
|---|---:|---:|
| Pertinence | 5,00 | 5,00 |
| Adaptation | 4,56 | 4,81 |
| Fidélité | 4,44 | 4,56 |
| Clarté | 4,69 | 4,88 |
| Profondeur technique | 3,56 | 4,50 |
| Score global | 4,45 | 4,75 |

Gain du score global : 0,30 point sur 5.

L'amélioration principale concerne
la profondeur technique.

### 11.6. Distribution des questions V2

| Type | Nombre |
|---|---:|
| Validation | 11 |
| Exploration | 8 |
| Total | 19 |

| Source déclarée | Nombre |
|---|---:|
| Projet | 3 |
| Expérience | 4 |
| Générique | 12 |
| Total | 19 |

Les sources correspondent aux labels
retournés par le modèle.

Leur présence ne garantit pas que
chaque personnalisation est justifiée.

### 11.7. Analyse qualitative

Le prompt V2 produit globalement
des questions plus précises et
plus orientées vers les connaissances
techniques du candidat.

Certaines limites persistent :

- Hypothèses insuffisamment justifiées.
- Questions parfois trop génériques.
- Personnalisation reposant sur des
  informations indirectes.
- Reprise de formulations proches
  des exemples présents dans le prompt.

### 11.8. Limites de l'expérience

L'évaluation qualitative repose sur
une grille de notation appliquée avec
l'assistance d'un modèle de langage.

Elle n'a pas été validée par un panel
indépendant de recruteurs.

Le nombre de scénarios reste faible
et les résultats peuvent varier
entre plusieurs générations.

L'étude ne constitue pas une comparaison
entre différents modèles de langage.

---

## 12. Expérience 8 — Temps de traitement

### 12.1. Objectif

Identifier les composants les plus coûteux
en temps de calcul et mesurer la latence
des principaux traitements.

### 12.2. Protocole

Les traitements locaux sont mesurés
avec time.perf_counter().

Chaque CV est traité trois fois
avec une offre fixe.

| Groupe | CV | Répétitions | Exécutions |
|---|---:|---:|---:|
| Développement | 5 | 3 | 15 |
| Indépendant | 4 | 3 | 12 |
| Scanné | 5 | 3 | 15 |
| Total | 14 | - | 42 |

Les mesures excluent :

- Les communications HTTP.
- L'affichage Streamlit.
- La lecture initiale des fichiers depuis le disque.
- Les appels à Gemini.

La génération classique des questions
est incluse dans les mesures locales.

### 12.3. Résultats par composant

Temps moyens exprimés en millisecondes.

| Composant | Développement | Indépendant | Scanné |
|---|---:|---:|---:|
| Extraction PDF et liens | 12,973 | 14,521 | 377,573 |
| Analyse du CV | 1,708 | 1,394 | 0,535 |
| Analyse de l'offre | 8,683 | 3,441 | 1,722 |
| Matching | 6,377 | 2,919 | 1,746 |
| Questions classiques | 1,677 | 1,197 | 0,564 |
| Total mesuré | 31,425 | 23,476 | 382,143 |

Les petits écarts entre la somme
des composants et le total mesuré
proviennent notamment des opérations
intermédiaires et des arrondis.

### 12.4. Statistiques descriptives

Temps exprimés en millisecondes.

| Groupe | Moyenne | Médiane | Minimum | Maximum |
|---|---:|---:|---:|---:|
| Développement | 31,425 | 27,033 | 12,952 | 59,154 |
| Indépendant | 23,476 | 11,902 | 6,282 | 122,244 |
| Scanné | 382,143 | 370,003 | 301,174 | 582,284 |

### 12.5. Impact de l'OCR

Le temps moyen d'extraction PDF
est multiplié par environ 29,10
sur les documents scannés par rapport
aux documents numériques de développement.

L'extraction représente environ 98,8 %
du temps total du pipeline scanné.

L'OCR constitue donc le principal
coût du traitement local des scans.

### 12.6. Temps de génération Gemini

Pour les cinq scénarios V2 :

| Indicateur | Temps |
|---|---:|
| Moyenne | 3,3005 s |
| Minimum | 2,7194 s |
| Maximum | 4,9158 s |

Sur les quatre scénarios communs :

| Version | Temps moyen |
|---|---:|
| V1 | 3,20325 s |
| V2 | 3,373025 s |

L'augmentation observée est d'environ 5,30 %.

Cette différence doit être interprétée
avec prudence, car la latence dépend
également du réseau et du fournisseur.

### 12.7. Estimation du temps global

En combinant les mesures du pipeline local,
hors génération classique, et celles
de Gemini V2, on obtient approximativement :

- CV numérique : 3,33 secondes.
- CV scanné : 3,68 secondes.

Il s'agit d'estimations et non de mesures
directes de la latence complète
de l'application.

### 12.8. Limites

Les mesures sont réalisées sur une
seule machine de développement.

Le nombre de répétitions est limité.

Le protocole ne comporte pas de phase
de préchauffage ni de randomisation
de l'ordre des documents.

Aucun test de charge ou de concurrence
n'a été réalisé.

---

## 13. Expérience 9 — Robustesse et sécurité

### 13.1. Objectif

Vérifier le comportement du système
face aux entrées invalides et aux
défaillances du service génératif.

### 13.2. Robustesse Gemini

Dix scénarios sont évalués :

1. Gemini indisponible.
2. Réponse JSON invalide.
3. Compétence non autorisée.
4. Compétence dupliquée.
5. Nombre incorrect de questions.
6. Offre contenant uniquement des compétences souhaitées.
7. Réponse Gemini valide.
8. Mode classique.
9. Priorité aux compétences obligatoires.
10. Limitation à quatre questions.

Résultat : 10/10 scénarios réussis.

Les appels externes sont simulés
afin d'obtenir des tests reproductibles.

### 13.3. Sécurité des documents

Huit scénarios couvrent notamment
les extensions invalides, les faux PDF,
les documents corrompus, protégés
ou dépassant les limites autorisées.

Résultat : 8/8 scénarios réussis.

### 13.4. Limitation des ressources

Les tests vérifient les limites
de nombre de pages, de longueur
des offres et le rejet des entrées
invalides avant l'appel à Gemini.

Résultat : 6/6 scénarios réussis.

### 13.5. Confidentialité du prompt

Les tests contrôlent :

- L'exclusion des champs d'identité.
- La liste des champs transmis.
- La conservation du contexte utile.
- La présence des instructions de sécurité.

Résultat : 4/4 scénarios réussis.

Ces tests ne garantissent pas
l'anonymisation des champs textuels
ni la résistance effective à toutes
les attaques par prompt injection.

### 13.6. Bilan

| Catégorie | Résultat |
|---|---:|
| Robustesse Gemini | 10/10 |
| Sécurité PDF | 8/8 |
| Limitation des ressources | 6/6 |
| Confidentialité | 4/4 |
| Total | 28/28 |

---

## 14. Tests finaux de non-régression

Une campagne globale a été réalisée
le 30 novembre 2026.

| Indicateur | Résultat |
|---|---:|
| Scripts exécutés | 39 |
| Scripts réussis | 39 |
| Scripts échoués | 0 |
| Taux de réussite | 100 % |

Ces résultats attestent du bon
fonctionnement des scénarios couverts
par les scripts.

Ils ne constituent pas une mesure
de la précision globale du système.

Les 28 scénarios de sécurité et
de robustesse sont déjà inclus
dans cette campagne.

---

## 15. Reproductibilité expérimentale

### 15.1. Environnement

- Windows.
- Python 3.11.18.
- Conda.
- Tesseract OCR.
- Dépendances déclarées dans requirements.txt.

Le fonctionnement de l'application a été
confirmé dans un nouvel environnement
Conda indépendant de l'environnement
principal de développement.

### 15.2. Organisation des scripts

Les scripts expérimentaux sont disponibles
dans backend/evaluation/.

| Script | Expérimentation |
|---|---|
| evaluer_extraction_competences.py | Compétences |
| evaluer_extraction_formations.py | Formations |
| evaluer_extraction_experiences.py | Expériences |
| evaluer_extraction_projets.py | Projets |
| evaluer_cv_test_independant.py | Corpus indépendant |
| evaluer_ocr.py | OCR |
| evaluer_extraction_offres.py | Offres |
| evaluer_classification.py | Classification initiale |
| evaluer_classification_multilabel.py | Classification multi-label |
| evaluer_matching.py | Matching isolé |
| evaluer_matching_e2e.py | Matching de bout en bout |
| evaluer_gemini.py | Génération des questions |
| evaluer_temps_traitement.py | Performances temporelles |

### 15.3. Conservation des résultats

Les principaux résultats enregistrés sont :

- data/evaluation/questions_gemini/resultats_gemini_v1.json
- data/evaluation/questions_gemini/resultats_gemini_v2.json
- data/evaluation/temps_traitement/resultats_temps.json

Les annotations sont conservées avec les
corpus correspondants dans data/evaluation/.

Les résultats existants doivent être
sauvegardés avant toute nouvelle exécution
susceptible de les écraser.

L'évaluation Gemini nécessite une clé API
et entraîne des appels externes réels.

---

## 16. Discussion générale

### 16.1. Points forts

Les expérimentations montrent :

- Une extraction efficace sur les formats étudiés.
- Une prise en charge des CV scannés.
- Une classification professionnelle explicable.
- Un matching déterministe correctement calculé.
- Une amélioration qualitative du prompt V2.
- Un mécanisme de fallback fonctionnel.
- Des temps de traitement locaux faibles
  sur les documents évalués.

### 16.2. Propagation des erreurs

L'étude de bout en bout montre que
les erreurs d'extraction peuvent modifier
les résultats du matching.

La qualité du résultat final dépend donc
non seulement de l'algorithme de comparaison,
mais également de la fiabilité des données
extraites en amont.

### 16.3. Compromis entre qualité et latence

Le traitement OCR augmente sensiblement
le coût du pipeline local.

Gemini constitue le principal coût
temporel lorsque la génération externe
est utilisée.

Le prompt V2 améliore les résultats
qualitatifs observés, avec une augmentation
limitée de la latence moyenne mesurée
sur les scénarios communs.

### 16.4. Menaces à la validité

Les principales menaces concernent :

- La taille limitée des corpus.
- Le caractère synthétique des documents.
- L'utilisation de certains exemples
  pour ajuster les règles d'extraction.
- La subjectivité des annotations.
- L'absence d'évaluateurs humains indépendants
  pour les questions Gemini.
- La variabilité des réponses du LLM.
- La dépendance des temps au matériel et au réseau.
- L'absence de validation sur un environnement
  de production réel.

Les résultats doivent être considérés
comme une validation expérimentale
préliminaire du prototype.

---

## 17. Synthèse des résultats

| Indicateur | Résultat |
|---|---:|
| F1 compétences — développement | 98,11 % |
| F1 compétences — indépendant | 100 % |
| F1 formations — indépendant | 100 % |
| F1 expériences — indépendant | 75 % |
| F1 projets — indépendant | 85,71 % |
| WER OCR | 0,90 % |
| F1 extraction des offres | 100 % |
| Macro F1 classification | 100 % |
| Matching isolé | 24/24 |
| Matching de bout en bout | 80/84 |
| Score qualitatif Gemini V1 | 4,45/5 |
| Score qualitatif Gemini V2 | 4,75/5 |
| Temps local CV numérique de développement | 31,425 ms |
| Temps local CV scanné | 382,143 ms |
| Temps moyen Gemini V2 | 3,3005 s |
| Scénarios sécurité et robustesse | 28/28 |
| Scripts automatiques | 39/39 |

---

## 18. Conclusion

Les expérimentations réalisées permettent
de valider le fonctionnement des principaux
composants de CV2Career sur les corpus étudiés.

Les résultats montrent l'intérêt d'une
approche hybride combinant traitements
déterministes et intelligence artificielle
générative.

L'évaluation indépendante a également
permis d'identifier des limites qui
n'apparaissaient pas sur le corpus
de développement.

Une validation future sur des corpus
réels plus importants et avec des
professionnels du recrutement serait
nécessaire avant une utilisation
opérationnelle à grande échelle.
