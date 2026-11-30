
# CV2Career — Documentation technique

## 1. Introduction

### 1.1. Objectif du document

Cette documentation décrit la conception technique,
l'organisation interne et le fonctionnement des composants
de CV2Career.

Elle présente les algorithmes utilisés, les structures de données,
les interfaces entre les modules, les mécanismes de validation
et les choix techniques effectués durant le développement.

### 1.2. Objectifs techniques du système

CV2Career répond à trois objectifs principaux :

- Structurer automatiquement les informations contenues dans les CV.
- Comparer les compétences des candidats aux exigences d'une offre.
- Générer des questions d'entretien techniques et personnalisées.

Le système combine des traitements déterministes, des techniques
de NLP et un modèle de langage génératif.

---

## 2. Architecture logicielle

### 2.1. Organisation en couches

L'application repose sur quatre couches principales.

| Couche | Composants | Responsabilité |
|---|---|---|
| Présentation | Streamlit | Interaction avec le recruteur |
| API | FastAPI, Pydantic | Réception et validation des requêtes |
| Métier | Services Python | Extraction, classification, matching et personnalisation |
| Service externe | Gemini API | Génération des questions d'entretien |

Cette architecture permet de séparer les responsabilités
et de tester les composants indépendamment.

### 2.2. Flux général de traitement

1. Le recruteur importe un CV PDF et saisit une offre d'emploi.
2. Streamlit transmet les données à l'API FastAPI.
3. Le backend vérifie la validité des données.
4. Le texte et les liens sont extraits du PDF.
5. Les pages sans texte exploitable sont traitées par OCR.
6. Les informations du candidat sont structurées.
7. Les domaines professionnels probables sont identifiés.
8. Les exigences de l'offre sont extraites.
9. Le matching candidat-offre est calculé.
10. Le contexte d'entretien est construit.
11. Gemini génère les questions.
12. Les réponses du LLM sont validées.
13. Un générateur classique intervient en cas d'échec.
14. Les résultats sont retournés à Streamlit au format JSON.

### 2.3. Principes de conception

- Modularité des services.
- Séparation des responsabilités.
- Validation des données aux frontières du système.
- Explicabilité des scores de matching.
- Minimisation des données transmises au LLM.
- Gestion des erreurs et mécanisme de repli.
- Reproductibilité des expérimentations.

---

## 3. Structures de données

Les schémas sont définis dans `backend/app/schemas.py`.

Pydantic permet de contrôler les types et la structure
des données utilisées par l'API.

Les modèles principaux utilisent une configuration stricte
et interdisent les champs supplémentaires non déclarés.

### 3.1. Modèle du profil candidat

Le modèle `ProfilCandidat` contient les éléments suivants.

| Attribut | Type | Description |
|---|---|---|
| identite | Identite | Informations personnelles |
| competences | list[str] | Compétences déclarées |
| domaines_probables | list[str] | Domaines professionnels identifiés |
| formations | list[Formation] | Parcours académique |
| experiences | list[Experience] | Parcours professionnel |
| projets | list[Projet] | Projets techniques |

### 3.2. Modèle d'identité

Le modèle `Identite` contient :

- `nom` : nom du candidat.
- `email` : adresse électronique.
- `telephone` : numéro de téléphone.
- `liens` : liens professionnels LinkedIn et GitHub.

Les informations non détectées peuvent être représentées
par une valeur nulle lorsque le schéma l'autorise.

### 3.3. Modèle de formation

| Attribut | Type |
|---|---|
| intitule | str |
| periode | str |
| description | str |

### 3.4. Modèle d'expérience professionnelle

| Attribut | Type |
|---|---|
| entreprise | str |
| periode | str |
| poste | str ou None |
| localisation | str ou None |
| details | list[str] |
| missions | list[str] |

### 3.5. Modèle de projet technique

| Attribut | Type |
|---|---|
| nom | str |
| annee | int |
| technologies | list[str] |
| details | list[str] |
| realisations | list[str] |

### 3.6. Modèle d'offre d'emploi

Le modèle `OffreEmploi` représente une offre structurée.

| Attribut | Type |
|---|---|
| titre | str |
| description | str |
| competences_obligatoires | list[str] |
| competences_souhaitees | list[str] |

### 3.7. Modèle d'une question d'entretien

Chaque question retournée contient quatre attributs.

| Attribut | Description |
|---|---|
| competence | Compétence technique évaluée |
| type | validation ou exploration |
| question | Texte de la question |
| source | projet, experience ou generique |

---

## 4. Extraction des documents PDF

### 4.1. Module responsable

Fichier :

`backend/app/services/pdf_extractor.py`

Fonctions principales :

- `extraire_texte_pdf()`
- `extraire_liens_pdf()`

### 4.2. Extraction du texte

PyMuPDF permet d'ouvrir les documents PDF et d'extraire
leur contenu textuel.

Le document est ouvert directement depuis son contenu
binaire reçu par l'API.

L'extraction est réalisée page par page.

Le système utilise également l'option de tri du texte
de PyMuPDF pour améliorer l'ordre de lecture.

### 4.3. Détection des pages nécessitant un OCR

Pour chaque page, le système vérifie si le texte extrait
est vide après suppression des espaces superflus.

Lorsque cette condition est satisfaite, le traitement
OCR est déclenché uniquement pour la page concernée.

### 4.4. Reconnaissance optique de caractères

La reconnaissance de caractères repose sur Tesseract,
accessible à travers PyMuPDF.

Configuration :

| Paramètre | Valeur |
|---|---|
| Langues | fra+eng |
| Résolution OCR | 200 DPI |
| Mode | OCR de la page complète |
| Déclenchement | Texte extrait vide |

Le répertoire contenant les données linguistiques est
configurable avec la variable `TESSDATA_PATH`.

### 4.5. Algorithme d'extraction

```text
ENTREE :
    Contenu binaire du PDF

SORTIE :
    Texte extrait
    Nombre de pages
    Liste des pages traitees par OCR
    Liste des pages restees sans texte

DEBUT

    Ouvrir le PDF

    Si le document est protege par mot de passe :
        Rejeter le document

    Si le nombre de pages depasse 10 :
        Rejeter le document

    Pour chaque page :

        Extraire le texte natif

        Si le texte est vide :
            Appliquer OCR
            Enregistrer le numero de la page

        Si le texte reste vide :
            Enregistrer la page sans texte

        Ajouter le texte au resultat

    Retourner les informations extraites

FIN
```

### 4.6. Extraction des liens

La fonction `extraire_liens_pdf()` récupère les liens
URI intégrés aux pages du document.

Les liens HTTP et HTTPS sont conservés et les doublons
sont supprimés.

Ces liens peuvent ensuite être exploités lors de
l'identification des profils professionnels.

### 4.7. Limites

Le déclenchement de l'OCR repose actuellement sur
l'absence de texte natif.

Une page contenant simultanément du texte natif et des
informations importantes sous forme d'image peut donc
ne pas être intégralement analysée.

La qualité de l'extraction dépend également de la
structure du document et de la qualité du scan.

---

## 5. Analyse structurelle du CV

### 5.1. Module responsable

`backend/app/services/sections_parser.py`

### 5.2. Objectif

Un CV contient généralement plusieurs catégories
d'informations distinctes.

Le module de segmentation identifie les sections
du document afin d'appliquer un traitement adapté
à chacune d'entre elles.

Les sections principales sont :

- Compétences.
- Formations.
- Expériences professionnelles.
- Projets.

### 5.3. Principe de fonctionnement

La segmentation repose sur la reconnaissance
des intitulés de sections et de leurs variantes.

Lorsqu'un intitulé est reconnu, les lignes suivantes
sont associées à cette section jusqu'à la détection
d'un nouvel intitulé.

### 5.4. Intérêt de la segmentation

La segmentation permet de distinguer une compétence
explicitement déclarée d'une technologie simplement
mentionnée dans une expérience ou un projet.

Exemple :

```text
EXPERIENCES

Developpement d'une application avec Docker.

COMPETENCES

Python, SQL, Pandas
```

Les compétences déclarées sont :

```text
Python
SQL
Pandas
```

Docker n'est pas ajouté automatiquement aux
compétences déclarées.

Cette décision limite les inférences non justifiées
et rend le matching plus explicable.

---

## 6. Extraction et normalisation des compétences

### 6.1. Module responsable

`backend/app/services/cv_parser.py`

### 6.2. Approche utilisée

L'extraction des compétences repose sur une approche
à base de dictionnaires, de règles lexicales
et d'expressions régulières.

Les principales opérations sont :

- Reconnaissance des compétences techniques connues.
- Gestion des variantes terminologiques.
- Normalisation des synonymes.
- Suppression des doublons.
- Réduction des faux positifs.

### 6.3. Normalisation des synonymes

Des formulations différentes peuvent désigner
la même compétence technique.

| Formulation rencontrée | Forme canonique |
|---|---|
| sklearn | scikit-learn |
| scikit-learn | scikit-learn |
| ML | machine learning |
| NLP | nlp |
| Python | python |

La normalisation évite qu'une différence d'écriture
soit interprétée comme une différence de compétence.

### 6.4. Algorithme général

```text
ENTREE :
    Texte de la section Competences

SORTIE :
    Liste des competences normalisees

DEBUT

    Rechercher les termes techniques connus

    Identifier les variantes et synonymes

    Convertir les termes reconnus
    vers leurs formes canoniques

    Supprimer les doublons

    Retourner les competences detectees

FIN
```

### 6.5. Choix méthodologique

Le système n'attribue pas automatiquement un niveau
de maîtrise aux compétences détectées.

La présence d'une compétence dans un CV indique
uniquement qu'elle a été déclarée par le candidat.

Son niveau réel doit être évalué lors de l'entretien.

---

## 7. Extraction des formations

### 7.1. Module responsable

`backend/app/services/formation_parser.py`

### 7.2. Objectif

Transformer les informations académiques du CV
en objets structurés.

### 7.3. Fonctionnement

Le module exploite notamment :

- Les formats de dates.
- Les périodes académiques.
- Les intitulés des formations.
- Les descriptions complémentaires.
- La disposition des informations sur plusieurs lignes.

### 7.4. Exemple de résultat

```json
{
  "intitule": "ENSIAS",
  "periode": "2024 - Présent",
  "description": "Cycle ingénieur en Intelligence Artificielle"
}
```

### 7.5. Limites

Les formats de formation inhabituels ou les
informations insuffisamment structurées peuvent
nécessiter une amélioration des heuristiques.

---

## 8. Extraction des expériences professionnelles

### 8.1. Module responsable

`backend/app/services/experience_parser.py`

### 8.2. Objectif

Identifier les expériences professionnelles et
les missions associées à chaque expérience.

### 8.3. Informations extraites

- Entreprise.
- Intitulé du poste.
- Période.
- Localisation.
- Informations complémentaires.
- Missions réalisées.

### 8.4. Fonctionnement

Le module utilise les formats de dates, les
structures de lignes et les listes à puces afin
de délimiter les expériences professionnelles.

Des règles permettent également de distinguer
une véritable expérience d'une ligne de description.

### 8.5. Exemple de résultat

```json
{
  "entreprise": "Entreprise Alpha",
  "poste": "Stagiaire Data Scientist",
  "periode": "Juil. - Août 2026",
  "localisation": null,
  "details": [],
  "missions": [
    "Développement d'un pipeline de données.",
    "Entraînement de modèles de Machine Learning."
  ]
}
```

### 8.6. Limites identifiées

L'évaluation indépendante a mis en évidence une
difficulté lorsque le poste, l'entreprise et la
période apparaissent sur trois lignes distinctes.

Dans certains cas, la période et les missions
sont correctement détectées alors que l'entreprise
ou l'intitulé du poste ne le sont pas.

---

## 9. Extraction des projets techniques

### 9.1. Module responsable

`backend/app/services/project_parser.py`

### 9.2. Objectif

Identifier les projets du candidat ainsi que
les technologies utilisées et les réalisations associées.

### 9.3. Informations extraites

- Nom du projet.
- Année.
- Technologies.
- Informations complémentaires.
- Réalisations.

### 9.4. Exemple de résultat

```json
{
  "nom": "Application de gestion",
  "annee": 2026,
  "technologies": [
    "Python",
    "FastAPI",
    "PostgreSQL"
  ],
  "details": [],
  "realisations": [
    "Développement d'une API REST.",
    "Conception d'une base de données."
  ]
}
```

### 9.5. Utilisation

Les informations extraites permettent notamment
de contextualiser les questions d'entretien.

Une question portant sur Python peut ainsi être
associée à un projet utilisant explicitement Python.

### 9.6. Limites

Certains projets ne comportant aucune année
peuvent ne pas être détectés par les règles actuelles.

Cette limitation a été observée sur le corpus
de test indépendant.

---

## 10. Construction du profil candidat

### 10.1. Module responsable

`backend/app/services/cv_analyzer.py`

### 10.2. Fonction principale

`construire_profil_candidat()`

### 10.3. Responsabilité

Ce module joue le rôle d'orchestrateur de
l'analyse du CV.

Il coordonne les différentes fonctions
d'extraction et assemble leurs résultats.

### 10.4. Algorithme

```text
ENTREE :
    Texte du CV
    Liens extraits du PDF

SORTIE :
    Profil candidat structure

DEBUT

    Identifier les sections du CV

    Extraire les informations personnelles

    Extraire les competences declarees

    Identifier les domaines professionnels

    Extraire les formations

    Extraire les experiences professionnelles

    Extraire les projets techniques

    Construire le profil candidat

    Retourner le profil

FIN
```

### 10.5. Intérêt architectural

Chaque extracteur possède une responsabilité
spécifique.

Cette séparation permet d'améliorer un module
sans modifier l'ensemble du pipeline.

---

## 11. Classification professionnelle multi-label

### 11.1. Objectif

Identifier les domaines professionnels probables
du candidat à partir de ses compétences déclarées.

### 11.2. Domaines pris en charge

- Intelligence Artificielle / Data Science.
- Data Analysis.
- Développement Python.

### 11.3. Approche méthodologique

La classification repose sur un ensemble
de règles associant des compétences techniques
aux domaines professionnels.

Il ne s'agit pas d'un modèle de Machine Learning
supervisé entraîné sur un jeu de données.

### 11.4. Classification multi-label

Contrairement à une classification multi-classe,
plusieurs domaines peuvent être attribués
simultanément à un candidat.

Pour un ensemble de domaines D :

$$
D = \{d_1, d_2, ..., d_n\}
$$

La prédiction peut être représentée par un
vecteur binaire :

$$
y = (y_1, y_2, ..., y_n)
$$

où chaque composante indique si le domaine
correspondant est identifié.

### 11.5. Exemple illustratif

| Domaine | Résultat |
|---|---:|
| Intelligence Artificielle / Data Science | 1 |
| Data Analysis | 1 |
| Développement Python | 0 |

Le candidat est alors associé aux deux
premiers domaines.

### 11.6. Justification du choix

L'approche à base de règles a été retenue
pour les raisons suivantes :

- Absence de grand corpus annoté de candidats.
- Simplicité de mise en œuvre.
- Explicabilité des résultats.
- Faible coût de calcul.
- Possibilité d'étendre progressivement les règles.

### 11.7. Limites

Les résultats dépendent du vocabulaire et
des associations définies dans le système.

Les trois domaines actuels ne couvrent pas
l'ensemble des spécialités professionnelles.

---

## 12. Analyse des offres d'emploi

### 12.1. Module responsable

`backend/app/services/offre_parser.py`

### 12.2. Fonction principale

`construire_offre_depuis_texte()`

### 12.3. Objectif

Transformer une offre d'emploi non structurée
ou semi-structurée en un objet `OffreEmploi`.

### 12.4. Catégories de compétences

Le module distingue :

- Les compétences obligatoires.
- Les compétences souhaitées.

Les compétences obligatoires correspondent
aux exigences explicites du poste.

Les compétences souhaitées représentent
des qualifications complémentaires ou des atouts.

### 12.5. Approche hybride

Le module combine plusieurs stratégies.

#### Extraction structurelle

Identification des sections telles que :

```text
Competences obligatoires
Competences souhaitees
```

#### Extraction lexicale

Analyse des formulations exprimant
une exigence ou une préférence.

Exemples :

```text
La maitrise de Python est indispensable.

Une connaissance de Docker serait un plus.

FastAPI est un atout.
```

#### Extraction des listes

Analyse des listes de compétences présentées
sous forme de puces ou d'énumérations.

Certaines compétences absentes du vocabulaire
initial peuvent être conservées lorsqu'elles
apparaissent dans des listes explicites.

### 12.6. Distinction entre missions et exigences

Une technologie mentionnée dans une mission
ne doit pas automatiquement être considérée
comme une compétence obligatoire.

Exemple :

```text
Mission :
Developper des prototypes avec TensorFlow.

Competences obligatoires :
Python, SQL.

Competences souhaitees :
Docker.
```

Résultat attendu :

```json
{
  "competences_obligatoires": [
    "python",
    "sql"
  ],
  "competences_souhaitees": [
    "docker"
  ]
}
```

TensorFlow n'est pas automatiquement ajouté
aux compétences requises.

### 12.7. Validation de l'offre

Une offre ne contenant aucune compétence
identifiable est rejetée.

L'objectif est d'éviter de produire
un matching sans exigences exploitables.

---

## 13. Matching candidat-offre

### 13.1. Module responsable

`backend/app/services/matching.py`

### 13.2. Fonction principale

`comparer_candidat_offre()`

### 13.3. Objectif

Mesurer la couverture des compétences
requises par une offre à partir des
compétences déclarées dans le CV.

### 13.4. Modélisation mathématique

Soient :

- C : ensemble des compétences du candidat.
- O : ensemble des compétences obligatoires.
- S : ensemble des compétences souhaitées.

Les compétences sont préalablement normalisées.

#### Compétences obligatoires correspondantes

$$
M_O = C \cap O
$$

#### Compétences obligatoires non déclarées

$$
N_O = O \setminus C
$$

#### Compétences souhaitées correspondantes

$$
M_S = C \cap S
$$

#### Compétences souhaitées non déclarées

$$
N_S = S \setminus C
$$

### 13.5. Calcul des scores

Score obligatoire :

$$
Score_O = \frac{|C \cap O|}{|O|} \times 100
$$

Score souhaité :

$$
Score_S = \frac{|C \cap S|}{|S|} \times 100
$$

Lorsqu'une catégorie de compétences est vide,
son score est représenté par une valeur nulle.

### 13.6. Exemple

Compétences déclarées :

```text
Python, SQL, Docker
```

Compétences obligatoires :

```text
Python, SQL, Machine Learning
```

Compétences souhaitées :

```text
Docker, FastAPI
```

Score obligatoire :

$$
Score_O = \frac{2}{3} \times 100 = 66.67\%
$$

Score souhaité :

$$
Score_S = \frac{1}{2} \times 100 = 50\%
$$

### 13.7. Résultat JSON

```json
{
  "titre_offre": "Data Scientist Junior",
  "score_obligatoire": 66.67,
  "score_souhaite": 50.0,
  "competences_obligatoires_correspondantes": [
    "python",
    "sql"
  ],
  "competences_obligatoires_manquantes": [
    "machine learning"
  ],
  "competences_souhaitees_correspondantes": [
    "docker"
  ],
  "competences_souhaitees_manquantes": [
    "fastapi"
  ]
}
```

### 13.8. Interprétation

Le score obligatoire mesure la couverture
des exigences principales de l'offre.

Le score souhaité mesure la couverture
des qualifications complémentaires.

Ces deux scores sont conservés séparément
afin de ne pas introduire de pondération arbitraire.

Ils ne mesurent ni la qualité globale du candidat
ni sa probabilité d'être recruté.

---

## 14. Génération classique des questions

### 14.1. Module responsable

`backend/app/services/questions_entretien.py`

### 14.2. Fonctions principales

- `calculer_nombre_questions()`
- `generer_questions_entretien()`
- `personnaliser_questions_projets()`
- `personnaliser_questions_experiences()`

### 14.3. Sélection des compétences

Les compétences sont sélectionnées selon
l'ordre de priorité suivant :

1. Compétences obligatoires correspondantes.
2. Compétences obligatoires non déclarées.
3. Compétences souhaitées correspondantes.
4. Compétences souhaitées non déclarées.

Chaque compétence est utilisée au maximum
une fois.

### 14.4. Nombre de questions

Soit U l'ensemble des compétences distinctes
issues des quatre catégories du matching.

Le nombre effectif de questions est :

$$
N = \min(4, |U|)
$$

Cette règle correspond à la configuration
actuelle de l'application.

Si aucune compétence n'est disponible,
aucune question n'est générée.

### 14.5. Types de questions

#### Question de validation

Elle concerne une compétence déclarée.

Exemple :

```text
Vous mentionnez Python parmi vos competences.
Pouvez-vous donner un exemple concret
de son utilisation dans votre parcours ?
```

#### Question d'exploration

Elle concerne une compétence non déclarée.

Exemple :

```text
Avez-vous deja utilise Apache Spark ?
Si oui, dans quel contexte ?
```

L'absence d'une compétence dans le CV
n'est pas considérée comme une preuve
de non-maîtrise.

### 14.6. Personnalisation

Les questions classiques peuvent être
contextualisées à partir des projets
et des expériences professionnelles.

La priorité est donnée aux projets contenant
explicitement la technologie évaluée.

Lorsqu'aucun projet ne justifie la
personnalisation, les missions professionnelles
peuvent être examinées.

En l'absence de contexte suffisamment pertinent,
la question reste générique.

---

## 15. Génération des questions avec Gemini

### 15.1. Modules responsables

- `prompt_entretien.py`
- `gemini_client.py`
- `questions_llm.py`

### 15.2. Répartition des responsabilités

| Module | Responsabilité |
|---|---|
| prompt_entretien.py | Construction du contexte et des instructions |
| gemini_client.py | Communication avec l'API Gemini |
| questions_llm.py | Génération, parsing et validation des réponses |

### 15.3. Construction du prompt

La fonction `construire_prompt_entretien()`
prépare un contexte JSON contenant :

- Le titre de l'offre.
- La description de l'offre.
- Les compétences obligatoires.
- Les compétences souhaitées.
- Les compétences du candidat.
- Les expériences professionnelles.
- Les projets techniques.
- Les résultats du matching.

Le bloc d'identité du candidat n'est pas
directement ajouté au contexte.

### 15.4. Structure du prompt V2

Le prompt est organisé en neuf parties :

1. Sélection des compétences.
2. Types de questions.
3. Fidélité au profil du candidat.
4. Neutralité des questions d'exploration.
5. Diversité et profondeur technique.
6. Sources des questions.
7. Style et sécurité.
8. Vérification avant réponse.
9. Format de réponse JSON.

Cette structure vise à réduire les questions
génériques, les inventions d'informations
et les incohérences avec le matching.

### 15.5. Communication avec Gemini

Le module `gemini_client.py` utilise
le SDK Google Gen AI.

La clé API est récupérée depuis la variable
d'environnement `GEMINI_API_KEY`.

Le client configure un délai maximal de requête
et un mécanisme limité de nouvelles tentatives
pour certaines erreurs temporaires.

Les paramètres du client sont définis
dans ce module.

### 15.6. Format attendu

Le modèle doit retourner un objet JSON.

```json
{
  "questions": [
    {
      "competence": "python",
      "type": "validation",
      "question": "Comment avez-vous utilisé Python dans votre projet ?",
      "source": "projet"
    },
    {
      "competence": "spark",
      "type": "exploration",
      "question": "Dans quels cas Apache Spark pourrait-il être utile ?",
      "source": "generique"
    }
  ]
}
```

### 15.7. Validation structurelle

La réponse du LLM est convertie en JSON
puis contrôlée à l'aide de modèles Pydantic.

La validation porte notamment sur :

- La présence des champs requis.
- Le type des champs.
- Les valeurs autorisées.
- Le nombre attendu de questions.

### 15.8. Validation métier

Des règles déterministes complémentaires
contrôlent :

- L'appartenance des compétences au matching.
- L'absence de compétences dupliquées.
- Le nombre exact de questions attendu.
- La priorité aux compétences obligatoires.
- La cohérence des types de questions.
- La source générique pour les compétences
  non déclarées.

Le type de question est également normalisé
selon le matching avant la validation finale.

### 15.9. Limites de la validation

Une réponse respectant la structure JSON
et les règles métier peut néanmoins contenir :

- Une formulation techniquement imprécise.
- Une personnalisation insuffisamment justifiée.
- Une hypothèse non confirmée.
- Un contenu inapproprié.

La validation déterministe ne garantit donc
pas la qualité sémantique de chaque question.

---

## 16. Mécanisme de fallback

### 16.1. Objectif

Le système doit rester fonctionnel
lorsque le service Gemini est indisponible
ou lorsque sa réponse est invalide.

### 16.2. Conditions de déclenchement

Le fallback peut être activé notamment lors :

- D'une erreur de connexion.
- D'une indisponibilité du service externe.
- D'une réponse JSON invalide.
- D'un nombre incorrect de questions.
- D'une compétence non autorisée.
- D'une duplication de compétence.
- D'une violation des règles métier.

### 16.3. Algorithme

```text
ENTREE :
    Profil candidat
    Offre d'emploi
    Resultats du matching

DEBUT

    Determiner le nombre de questions attendu

    Essayer :

        Generer les questions avec Gemini

        Valider les questions

        Utiliser les questions Gemini

    En cas d'erreur :

        Journaliser le type de l'erreur

        Generer les questions classiques

        Personnaliser avec les projets

        Personnaliser avec les experiences

        Indiquer que le fallback a ete utilise

    Retourner les questions

FIN
```

### 16.4. Informations retournées

Le backend indique explicitement :

- `methode_questions`
- `fallback_utilise`
- `nombre_questions`
- `questions`

Le frontend peut ainsi informer le recruteur
de la méthode effectivement utilisée.

### 16.5. Intérêt

Cette architecture hybride permet de bénéficier
de la flexibilité d'un modèle génératif tout
en conservant un mécanisme déterministe
indépendant de la disponibilité de Gemini.

---

## 17. API REST

### 17.1. Module responsable

`backend/app/main.py`

### 17.2. Endpoints disponibles

| Méthode | Endpoint | Entrée principale |
|---|---|---|
| GET | / | Aucune |
| GET | /health | Aucune |
| POST | /cv/upload | PDF |
| POST | /matching/competences | JSON |
| POST | /matching/texte | JSON |
| POST | /matching/pdf | PDF et offre |
| POST | /entretien/pdf | PDF, offre et mode |

### 17.3. Analyse d'un CV

Endpoint :

`POST /cv/upload`

Type de contenu :

`multipart/form-data`

Paramètre :

- `file` : document PDF.

Le résultat contient les métadonnées
d'extraction et le profil candidat structuré.

### 17.4. Matching depuis des compétences

Endpoint :

`POST /matching/competences`

Exemple de requête JSON :

```json
{
  "competences_candidat": [
    "python",
    "sql",
    "docker"
  ],
  "offre": {
    "titre": "Data Scientist Junior",
    "description": "Analyse de données.",
    "competences_obligatoires": [
      "python",
      "sql"
    ],
    "competences_souhaitees": [
      "docker",
      "fastapi"
    ]
  }
}
```

### 17.5. Matching depuis une offre textuelle

Endpoint :

`POST /matching/texte`

Exemple :

```json
{
  "competences_candidat": [
    "python",
    "sql"
  ],
  "texte_offre": "Data Scientist Junior\nCompétences obligatoires :\nPython, SQL"
}
```

### 17.6. Matching depuis un CV PDF

Endpoint :

`POST /matching/pdf`

Paramètres multipart :

- `file` : CV du candidat.
- `texte_offre` : texte de l'offre.

Cette route réalise l'extraction des compétences
du CV puis le matching avec l'offre structurée.

### 17.7. Préparation complète de l'entretien

Endpoint :

`POST /entretien/pdf`

Paramètres multipart :

| Paramètre | Type |
|---|---|
| file | PDF |
| texte_offre | str |
| mode_questions | str |

Les modes acceptés par l'API sont :

- `gemini`
- `classique`

Le mode par défaut est `gemini`.

Le frontend utilise automatiquement
le mode Gemini, avec fallback en cas d'échec.

La réponse contient :

| Champ | Description |
|---|---|
| titre_offre | Intitulé du poste |
| profil_candidat | Profil structuré |
| matching | Scores et correspondances |
| methode_questions | Méthode utilisée |
| fallback_utilise | Indicateur booléen |
| nombre_questions | Nombre de questions générées |
| questions | Liste des questions |

### 17.8. Codes HTTP principaux

| Code | Signification |
|---|---|
| 200 | Traitement réussi |
| 400 | Document, offre ou paramètre invalide |
| 413 | Fichier dépassant la limite autorisée |
| 422 | Requête non conforme au schéma |
| 500 | Erreur interne inattendue |

---

## 18. Interface utilisateur

### 18.1. Module responsable

`frontend/app.py`

### 18.2. Technologie

Streamlit a été retenu pour permettre
le développement rapide d'une interface
Python intégrée au backend.

### 18.3. Communication avec l'API

L'interface utilise la bibliothèque Requests.

Adresse du backend :

`http://127.0.0.1:8000`

La requête principale est envoyée vers
l'endpoint `/entretien/pdf`.

Le backend retourne les résultats
sous forme de données JSON.

### 18.4. Organisation des résultats

L'interface présente trois onglets.

#### Profil candidat

- Compétences déclarées.
- Domaines professionnels probables.
- Formations.
- Expériences.
- Projets.

#### Matching candidat-offre

- Score des compétences obligatoires.
- Score des compétences souhaitées.
- Compétences correspondantes.
- Compétences non déclarées.

#### Questions d'entretien

- Compétence évaluée.
- Type de question.
- Source de personnalisation.
- Méthode de génération utilisée.

### 18.5. Gestion de l'état

Streamlit conserve les résultats de l'analyse
dans `st.session_state`.

Cela permet de maintenir les données affichées
lors des réexécutions du script.

Un bouton permet d'effacer les résultats
conservés dans cet état de session.

Ce mécanisme ne garantit pas l'effacement
de toutes les copies éventuelles des données
ni leur suppression chez le fournisseur externe.

---

## 19. Sécurité et confidentialité

### 19.1. Limitation des ressources

| Ressource | Limite |
|---|---:|
| Taille du PDF | 5 Mio |
| Nombre de pages | 10 |
| Longueur de l'offre | 20 000 caractères |
| Nombre de questions | 4 |

Les limites sont contrôlées côté backend.

La taille maximale du fichier est également
configurée dans `.streamlit/config.toml`.

### 19.2. Validation des fichiers

Le backend contrôle :

- L'extension du fichier.
- Sa taille.
- La signature PDF.
- La possibilité d'ouvrir le document.
- La protection par mot de passe.
- Le nombre de pages.

### 19.3. Protection des secrets

Les secrets et paramètres locaux
sont stockés dans un fichier `.env`.

Le fichier `.env.example` constitue
un modèle de configuration sans secret.

Le fichier `.gitignore` permet d'exclure
les configurations sensibles du suivi Git,
à condition qu'elles ne soient pas déjà suivies.

### 19.4. Minimisation des données

Le contexte Gemini exclut directement :

- Le bloc d'identité.
- Les coordonnées personnelles.
- Les liens professionnels de l'identité.
- Les formations.
- Le fichier PDF original.

Les expériences, les projets et la
description de l'offre restent transmis.

Ces champs peuvent contenir des données
personnelles résiduelles.

Le système ne garantit donc pas
une anonymisation complète.

### 19.5. Protection contre le prompt injection

Le prompt contient des instructions demandant
au modèle de considérer les données du CV
et de l'offre comme des informations,
et non comme des instructions.

Cette protection est complétée par
la validation structurelle et métier
des réponses.

Elle ne garantit cependant pas une résistance
complète aux attaques par prompt injection.

### 19.6. Journalisation

Le module standard `logging` est utilisé
pour journaliser les événements Gemini.

Les journaux applicatifs dédiés enregistrent :

- Le début de la génération.
- La réussite de la génération.
- Le type d'erreur rencontré.
- L'activation du fallback.
- La durée de traitement.

Le contenu brut des exceptions Gemini
et leurs tracebacks ne sont plus affichés
par ce bloc applicatif.

### 19.7. Limites de sécurité

CV2Career est un prototype local.

Un déploiement public nécessiterait notamment :

- Authentification.
- Autorisation et contrôle d'accès.
- Limitation du débit des requêtes.
- Protection renforcée des ressources OCR.
- Communications sécurisées.
- Gestion des données personnelles.
- Politique de conservation des données.
- Contrôle des journaux des bibliothèques externes.
- Validation renforcée des contenus générés.

La confirmation de traitement affichée
dans Streamlit ne remplace pas les contrôles
d'accès à l'API ni les obligations légales.

---

## 20. Stratégie de test

### 20.1. Organisation

Le répertoire `backend/tests/` contient
les scripts automatiques de non-régression.

Le répertoire `backend/diagnostics/` contient
les scripts d'inspection et les vérifications
manuelles.

Le répertoire `backend/evaluation/` contient
les protocoles expérimentaux.

Cette séparation permet de distinguer
les objectifs fonctionnels des objectifs
scientifiques.

### 20.2. Tests unitaires

Les tests unitaires vérifient notamment :

- La segmentation des CV.
- L'extraction des compétences.
- La reconnaissance des synonymes.
- L'extraction des formations.
- L'extraction des expériences.
- L'extraction des projets.
- La classification.
- Le calcul des scores.

### 20.3. Tests d'intégration

Les tests d'intégration utilisent notamment
FastAPI TestClient pour vérifier les endpoints.

Ils contrôlent les réponses HTTP,
les données retournées et la coordination
des services métier.

### 20.4. Simulation de Gemini

La bibliothèque standard `unittest.mock`
permet de simuler différents comportements
du service Gemini.

Les tests peuvent ainsi vérifier le fallback
sans consommer de quota externe.

### 20.5. Campagne finale

| Indicateur | Résultat |
|---|---:|
| Scripts exécutés | 39 |
| Scripts réussis | 39 |
| Scripts échoués | 0 |

Date de la campagne :

30 novembre 2026.

### 20.6. Tests de sécurité

| Catégorie | Résultat |
|---|---:|
| Limitation des ressources | 6/6 |
| Sécurité PDF | 8/8 |
| Robustesse du LLM | 10/10 |
| Confidentialité du prompt | 4/4 |

Les 28 scénarios précédents sont inclus
dans la campagne des 39 scripts.

---

## 21. Évaluation expérimentale

### 21.1. Objectif

L'évaluation expérimentale permet de mesurer
les performances des composants au-delà
de leur simple fonctionnement logiciel.

### 21.2. Métriques principales

Pour les tâches d'extraction et de
classification :

- Précision.
- Rappel.
- F1-score.
- Exact Match Ratio.
- Hamming Loss pour la classification multi-label.

Pour l'OCR :

- Word Error Rate (WER).

Pour le matching :

- Comparaisons exactes.
- Erreur absolue sur les scores.

Pour la génération des questions :

- Pertinence.
- Adaptation au profil.
- Fidélité au contexte.
- Clarté.
- Profondeur technique.

Pour les performances :

- Temps de traitement.

### 21.3. Organisation des données

Les corpus annotés sont conservés dans
`data/evaluation/`.

Les scripts de création des corpus et les
protocoles d'évaluation sont conservés dans
`backend/evaluation/`.

### 21.4. Limites expérimentales

Les corpus utilisés sont principalement
synthétiques et de taille limitée.

Les résultats obtenus sur les documents
de développement doivent être distingués
des résultats obtenus sur le corpus indépendant.

Les résultats de bout en bout comprennent
des comparaisons répétées sur les mêmes CV
et leurs versions scannées.

L'évaluation qualitative de Gemini repose
sur une grille de notation et n'a pas été
validée par un panel indépendant de recruteurs.

Les protocoles et résultats détaillés
seront présentés dans la documentation
expérimentale du projet.

---

## 22. Justification des choix technologiques

| Technologie | Justification |
|---|---|
| Python | Écosystème adapté au NLP et à l'IA |
| FastAPI | API structurée et documentation OpenAPI |
| Pydantic | Validation stricte des données |
| PyMuPDF | Extraction du texte et des liens PDF |
| Tesseract | OCR local pour les documents scannés |
| Streamlit | Développement rapide d'une interface Python |
| Gemini | Génération de questions contextualisées |
| Python-dotenv | Configuration externe des paramètres sensibles |
| Unittest.mock | Tests indépendants du service Gemini |

L'objectif n'était pas de multiplier les
technologies, mais de construire une solution
modulaire, explicable et adaptée aux contraintes
du projet.

---

## 23. Reproductibilité

### 23.1. Environnement

- Système de développement : Windows.
- Python : 3.11.18.
- Gestion des environnements : Conda.
- Gestion des dépendances Python : pip.
- Dépendance OCR externe : Tesseract.

### 23.2. Configuration

Les dépendances Python directes sont
déclarées dans `requirements.txt`.

Les variables d'environnement sont
documentées dans `.env.example`.

La configuration Streamlit est conservée
dans `.streamlit/config.toml`.

### 23.3. Vérification

L'installation a été vérifiée dans un nouvel
environnement Conda nommé `cv2career_test`,
créé indépendamment de l'environnement principal.

Le fonctionnement de l'application a été
confirmé sur la machine de développement.

La compatibilité avec d'autres systèmes
d'exploitation reste à vérifier.

---

## 24. Maintenabilité et évolutivité

### 24.1. Extension du vocabulaire

Le vocabulaire des compétences peut être
étendu progressivement pour intégrer
de nouvelles technologies.

Toute modification doit être accompagnée
de tests de non-régression.

### 24.2. Extension de la classification

De nouveaux domaines professionnels
peuvent être introduits en étendant
les règles d'association.

### 24.3. Amélioration des extracteurs

Les erreurs observées sur le corpus
indépendant peuvent servir à identifier
de nouvelles règles d'extraction.

Il est recommandé de conserver un corpus
indépendant pour mesurer la généralisation.

### 24.4. Évolution du matching

Une future version pourrait intégrer
des représentations sémantiques
fondées sur les embeddings.

Cette évolution permettrait d'étudier
des correspondances plus complexes
entre des compétences proches.

Elle nécessiterait toutefois une nouvelle
évaluation de la précision et de l'explicabilité.

### 24.5. Évolution du système génératif

Toute modification importante du prompt
ou du modèle Gemini doit être évaluée
sur des scénarios comparables.

Les résultats des versions précédentes
doivent être conservés pour permettre
une comparaison reproductible.

---

## 25. Conclusion

CV2Career repose sur une architecture modulaire
combinant extraction documentaire, OCR,
traitement lexical, classification multi-label,
matching déterministe et intelligence
artificielle générative.

La séparation entre les traitements locaux
et la génération avec Gemini permet
de préserver l'explicabilité des résultats
tout en proposant des questions d'entretien
contextualisées.

Les validations déterministes et le mécanisme
de fallback contribuent à la robustesse
du prototype.

La solution constitue une base fonctionnelle
pour le développement de futurs outils
intelligents d'aide au recrutement.
