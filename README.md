
# CV2Career — Assistant intelligent de recrutement

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4)
![Tests](https://img.shields.io/badge/Tests-39%2F39-success)

## 1. Présentation

CV2Career est une plateforme intelligente d'aide au recrutement
permettant d'analyser automatiquement les CV, d'identifier les domaines
professionnels des candidats, de comparer leurs compétences aux exigences
d'une offre d'emploi et de générer des questions d'entretien personnalisées.

La solution combine des techniques de traitement automatique du langage
naturel (NLP), d'extraction d'informations, de reconnaissance optique
de caractères (OCR), de classification à base de règles et
d'intelligence artificielle générative.

CV2Career constitue un outil d'aide à la décision destiné aux recruteurs,
sans remplacer leur jugement professionnel.

## 2. Problématique

L'analyse manuelle des CV représente une tâche chronophage pour les
recruteurs, notamment lorsque le nombre de candidatures est important.

Les principales difficultés concernent :

- L'hétérogénéité des formats et structures des CV.
- L'identification des compétences techniques.
- La classification des profils professionnels.
- La comparaison des compétences avec les exigences d'un poste.
- La préparation d'entretiens adaptés à chaque candidat.

CV2Career propose une approche automatisée et explicable pour répondre
à ces problématiques.

## 3. Fonctionnalités

### Analyse automatique des CV

- Importation de CV au format PDF.
- Extraction du texte et des liens professionnels.
- Reconnaissance automatique des PDF scannés.
- Extraction du texte par OCR avec Tesseract.
- Identification des différentes sections du CV.
- Extraction structurée des informations du candidat :
  - Identité et coordonnées.
  - Compétences.
  - Formations académiques.
  - Expériences professionnelles.
  - Projets techniques.

### Classification professionnelle

Identification automatique des domaines professionnels probables
à partir des compétences déclarées dans le CV.

La classification multi-label permet d'associer un candidat
à plusieurs domaines :

- Intelligence Artificielle / Data Science.
- Data Analysis.
- Développement Python.

### Analyse des offres d'emploi

- Extraction du titre du poste.
- Identification des compétences obligatoires.
- Identification des compétences souhaitées.
- Prise en charge des offres structurées et non structurées.
- Reconnaissance des synonymes et variantes terminologiques.
- Prise en charge des compétences inconnues du vocabulaire initial
  dans certains formats explicites.

### Matching candidat-offre

- Normalisation des compétences.
- Identification des compétences correspondantes.
- Identification des compétences non déclarées.
- Calcul de deux scores distincts :
  - Couverture des compétences obligatoires.
  - Couverture des compétences souhaitées.

Les scores mesurent la couverture des compétences déclarées
dans le CV et ne représentent pas une probabilité de recrutement.

### Génération des questions d'entretien

- Génération personnalisée avec Google Gemini.
- Exploitation des expériences et projets du candidat.
- Priorité aux compétences obligatoires.
- Questions de validation des compétences déclarées.
- Questions d'exploration des compétences non déclarées.
- Validation structurelle et métier des réponses du LLM.
- Génération de quatre questions au maximum.

En cas d'indisponibilité de Gemini ou de réponse invalide,
un générateur déterministe prend automatiquement le relais.

### Interface utilisateur

L'interface Streamlit permet de consulter les résultats
dans trois onglets :

1. Profil candidat.
2. Matching candidat-offre.
3. Questions d'entretien.

## 4. Architecture du système

```mermaid
flowchart TD
    A[Recruteur] --> B[Interface Streamlit]
    B --> C[API REST FastAPI]

    C --> D[Extraction PDF]
    D --> E{Texte disponible sur la page ?}

    E -->|Oui| G[Analyse du CV]
    E -->|Non| F[OCR Tesseract]
    F --> G

    G --> H[Profil structuré]
    H --> I[Classification multi-label]

    C --> J[Analyse de l'offre]
    J --> K[Compétences requises]

    H --> L[Matching candidat-offre]
    K --> L

    L --> M[Construction du prompt]
    H --> M
    K --> M

    M --> N[Gemini API]
    N --> O[Validation des questions]

    O -->|Réponse valide| Q[Questions d'entretien]
    O -->|Réponse invalide| P[Générateur classique]
    N -->|Erreur API| P
    H --> P
    L --> P
    P --> Q

    H --> R[Résultats structurés]
    I --> R
    L --> R
    Q --> R

    R --> B
```

L'architecture repose sur une séparation entre l'interface utilisateur,
l'API REST, les services métier et le service externe de génération
de questions.

## 5. Approche méthodologique

### Extraction des informations

L'extraction repose sur une approche hybride combinant :

- Extraction du texte PDF avec PyMuPDF.
- OCR pour les pages sans texte exploitable.
- Identification des sections.
- Expressions régulières.
- Règles heuristiques.
- Vocabulaire de compétences techniques.
- Normalisation des synonymes.

Les compétences du candidat sont extraites exclusivement
depuis la section dédiée aux compétences, afin de limiter
les inférences non justifiées.

### Classification multi-label

La classification professionnelle repose sur des règles
associant les compétences détectées à différents domaines.

Un même candidat peut appartenir à plusieurs domaines
professionnels simultanément.

Cette approche privilégie l'explicabilité et ne nécessite
pas l'entraînement d'un modèle supervisé.

### Calcul du matching

Le score de couverture est calculé selon la formule suivante :

$$
Score = \frac{|C \cap O|}{|O|} \times 100
$$

Avec :

- C : ensemble des compétences déclarées par le candidat.
- O : ensemble des compétences de la catégorie de l'offre.
- C ∩ O : compétences communes aux deux ensembles.

Ce calcul est effectué séparément pour les compétences
obligatoires et souhaitées.

Lorsqu'une catégorie ne contient aucune compétence,
son score est considéré comme non applicable.

### Intelligence artificielle générative

La génération des questions repose sur Google Gemini
et un prompt structuré intégrant :

- Le contexte professionnel du candidat.
- Les exigences de l'offre.
- Les résultats du matching.
- Les règles de sélection des compétences.
- Les contraintes de neutralité et de personnalisation.
- Un format de réponse JSON.

Les réponses générées sont contrôlées avant leur utilisation.

## 6. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python 3.11.18 | Langage principal |
| FastAPI | Développement de l'API REST |
| Uvicorn | Serveur ASGI |
| Pydantic | Validation et structuration des données |
| PyMuPDF | Extraction du texte et des liens PDF |
| Tesseract OCR | Reconnaissance optique de caractères |
| Google Gemini | Génération des questions d'entretien |
| Google Gen AI SDK | Communication avec Gemini |
| Streamlit | Interface utilisateur |
| Requests | Communication frontend-backend |
| Python-dotenv | Gestion des variables d'environnement |
| HTTPX | Tests de l'API |
| Unittest.mock | Simulation des réponses externes |

## 7. Structure du projet

```text
CV2Career/
|
+-- .streamlit/
|   +-- config.toml
|
+-- backend/
|   +-- app/
|   |   +-- main.py
|   |   +-- schemas.py
|   |   +-- services/
|   |       +-- cv_analyzer.py
|   |       +-- cv_parser.py
|   |       +-- experience_parser.py
|   |       +-- formation_parser.py
|   |       +-- gemini_client.py
|   |       +-- matching.py
|   |       +-- offre_parser.py
|   |       +-- pdf_extractor.py
|   |       +-- project_parser.py
|   |       +-- prompt_entretien.py
|   |       +-- questions_entretien.py
|   |       +-- questions_llm.py
|   |       +-- sections_parser.py
|   |
|   +-- diagnostics/
|   +-- evaluation/
|   +-- tests/
|
+-- frontend/
|   +-- app.py
|
+-- data/
|   +-- evaluation/
|   |   +-- cv/
|   |   +-- cv_scannes/
|   |   +-- offres/
|   |   +-- questions_gemini/
|   |   +-- temps_traitement/
|   |   +-- test_independant/
|   |   +-- annotations.json
|   |
|   +-- samples/
|
+-- docs/
+-- .env.example
+-- .gitignore
+-- requirements.txt
+-- README.md
```

### Organisation des modules

| Répertoire | Responsabilité |
|---|---|
| `backend/app/` | API REST et schémas de données |
| `backend/app/services/` | Services métier |
| `backend/tests/` | Tests automatiques |
| `backend/diagnostics/` | Scripts de diagnostic et tests manuels |
| `backend/evaluation/` | Protocoles d'évaluation expérimentale |
| `frontend/` | Interface Streamlit |
| `data/evaluation/` | Corpus annotés et résultats expérimentaux |
| `data/samples/` | Exemples de documents |
| `docs/` | Documentation complémentaire |

## 8. Installation

### Prérequis

- Python 3.11.18.
- Conda ou Miniconda.
- Tesseract OCR.
- Données linguistiques françaises et anglaises pour Tesseract.
- Une clé API Gemini pour la génération par LLM.

Les instructions suivantes correspondent à l'environnement Windows
utilisé pour développer et valider le projet.

### Création de l'environnement

Depuis la racine du projet :

```bash
conda create -n cv2career python=3.11.18 pip -y
conda activate cv2career
```

### Installation des dépendances

```bash
python -m pip install -r requirements.txt
```

Vérification des dépendances :

```bash
python -m pip check
```

### Installation de Tesseract OCR

Installer Tesseract OCR avec les modèles linguistiques :

- `fra` : français.
- `eng` : anglais.

Tesseract constitue une dépendance système externe et n'est
pas installé automatiquement par `requirements.txt`.

### Configuration des variables d'environnement

Sous PowerShell, copier le fichier de configuration :

```powershell
Copy-Item .env.example .env
```

Compléter ensuite le fichier `.env` :

```env
GEMINI_API_KEY=YOUR_API_KEY
TESSDATA_PATH="C:/Program Files/Tesseract-OCR/tessdata"
```

Adapter le chemin `TESSDATA_PATH` à l'installation locale
de Tesseract.

Ne jamais publier le fichier `.env` ni une clé API réelle.

## 9. Exécution de l'application

### Démarrage du backend

Dans un premier terminal :

```bash
conda activate cv2career
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Documentation interactive Swagger :

http://127.0.0.1:8000/docs

### Démarrage du frontend

Dans un deuxième terminal, depuis la racine du projet :

```bash
conda activate cv2career
python -m streamlit run frontend/app.py --server.address 127.0.0.1
```

Interface utilisateur :

http://127.0.0.1:8501

### Utilisation

1. Importer un CV au format PDF.
2. Saisir le texte de l'offre d'emploi.
3. Confirmer les conditions de traitement des données.
4. Lancer l'analyse.
5. Consulter le profil structuré du candidat.
6. Examiner les résultats du matching.
7. Consulter les questions d'entretien générées.

## 10. API REST

| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/` | Présentation de l'API |
| GET | `/health` | Vérification de l'état du serveur |
| POST | `/cv/upload` | Importation et analyse d'un CV PDF |
| POST | `/matching/competences` | Matching depuis des compétences structurées |
| POST | `/matching/texte` | Matching depuis le texte d'une offre |
| POST | `/matching/pdf` | Matching depuis un CV PDF et une offre |
| POST | `/entretien/pdf` | Analyse complète et génération des questions |

Les requêtes et leurs paramètres sont documentés dans Swagger.

## 11. Évaluation expérimentale

L'évaluation du système repose sur des corpus synthétiques annotés :

- 5 CV numériques de développement.
- 5 versions scannées de ces mêmes CV.
- 4 CV constituant un corpus de test indépendant.
- 7 offres d'emploi annotées.
- 12 scénarios supplémentaires de classification multi-label.
- 5 scénarios de génération de questions avec Gemini V2.

### Extraction des informations

| Information | F1 développement | F1 test indépendant |
|---|---:|---:|
| Compétences | 98,11 % | 100 % |
| Formations | 100 % | 100 % |
| Expériences | 100 % | 75 % |
| Projets | 100 % | 85,71 % |

Sur le corpus indépendant, deux CV sur quatre ont été
intégralement analysés conformément aux annotations de référence
pour les quatre catégories évaluées.

Les résultats du corpus de développement ont notamment servi
à améliorer les règles d'extraction.

### OCR

| Indicateur | Résultat |
|---|---:|
| CV scannés traités | 5/5 |
| Déclenchement correct de l'OCR | 5/5 |
| OCR inutile sur les CV numériques | 0/5 |
| Word Error Rate (WER) | 0,90 % |
| F1-score des compétences après OCR | 98,11 % |

### Classification professionnelle

| Indicateur | Résultat |
|---|---:|
| Scénarios de classification supplémentaires | 12 |
| Exact Match Ratio | 100 % |
| Micro F1-score | 100 % |
| Macro F1-score | 100 % |
| Hamming Loss | 0 |

Cette évaluation porte sur des listes de compétences annotées
et mesure la classification indépendamment de l'extraction PDF.

### Extraction des offres d'emploi

| Indicateur | Résultat |
|---|---:|
| Offres évaluées | 7 |
| Compétences annotées | 30 |
| Précision | 100 % |
| Rappel | 100 % |
| F1-score | 100 % |
| Décisions de validité correctes | 7/7 |

### Matching candidat-offre

| Protocole | Comparaisons exactes |
|---|---:|
| Matching isolé sur données annotées | 24/24 |
| CV numériques de développement | 28/30 |
| CV indépendants | 24/24 |
| CV scannés | 28/30 |
| Total de bout en bout | 80/84 (95,24 %) |

Les quatre erreurs observées lors de l'évaluation de bout
en bout proviennent d'une même différence d'interprétation
d'une compétence dans un CV de développement et sa version scannée.

### Évaluation de Gemini

Deux versions du prompt ont été comparées sur quatre scénarios communs.

| Critère | Prompt V1 | Prompt V2 |
|---|---:|---:|
| Pertinence | 5,00/5 | 5,00/5 |
| Adaptation au profil | 4,56/5 | 4,81/5 |
| Fidélité au contexte | 4,44/5 | 4,56/5 |
| Clarté | 4,69/5 | 4,88/5 |
| Profondeur technique | 3,56/5 | 4,50/5 |
| Score qualitatif moyen | 4,45/5 | 4,75/5 |

Le prompt V2 a également permis de traiter l'ensemble
des cinq scénarios prévus, avec un total de 19 questions générées.

Cette évaluation qualitative repose sur une grille de notation
et ne constitue pas une validation indépendante par des recruteurs.

### Performances temporelles

| Traitement | Temps moyen |
|---|---:|
| Pipeline local — CV de développement | 31,43 ms |
| Pipeline local — CV indépendants | 23,48 ms |
| Pipeline local — CV scannés | 382,14 ms |
| Génération Gemini V2 | 3,30 s |

Les mesures du pipeline local incluent la génération classique
des questions, mais excluent les communications HTTP,
l'affichage Streamlit et les appels à Gemini.

Les performances dépendent du matériel, des documents,
du réseau et de la disponibilité du service externe.

## 12. Tests et robustesse

Le projet dispose de 39 scripts de tests automatiques couvrant :

- L'extraction des informations.
- La normalisation des compétences.
- La classification professionnelle.
- L'analyse des offres.
- Le matching.
- La génération des questions.
- La validation des réponses du LLM.
- Le fallback automatique.
- Les endpoints de l'API.
- La sécurité et la confidentialité.

### Résultats de la campagne finale

| Indicateur | Résultat |
|---|---:|
| Scripts exécutés | 39 |
| Scripts réussis | 39 |
| Scripts échoués | 0 |
| Taux de réussite des scripts | 100 % |

Les scénarios dédiés à la sécurité et à la robustesse
présentent également les résultats suivants :

| Catégorie | Scénarios réussis |
|---|---:|
| Limitation des ressources | 6/6 |
| Sécurité des fichiers PDF | 8/8 |
| Robustesse Gemini et fallback | 10/10 |
| Confidentialité du prompt | 4/4 |

Ces scénarios sont inclus dans les scripts de test précédents.

### Exécution des tests

Exemples :

```bash
python -m backend.tests.test_cv_analyzer
python -m backend.tests.test_matching
python -m backend.tests.test_robustesse_entretien
python -m backend.tests.test_securite_pdf
python -m backend.tests.test_confidentialite_prompt
```

Pour exécuter tous les scripts sous PowerShell :

```powershell
$tests = Get-ChildItem backend/tests -Filter "test_*.py" |
    Sort-Object Name

$echoues = @()

foreach ($test in $tests) {
    python -m "backend.tests.$($test.BaseName)"

    if ($LASTEXITCODE -ne 0) {
        $echoues += $test.Name
    }
}

Write-Host "Total : $($tests.Count)"
Write-Host "Reussis : $($tests.Count - $echoues.Count)"
Write-Host "Echoues : $($echoues.Count)"

$echoues
```

Les appels à Gemini sont simulés dans les tests automatiques
de robustesse.

### Reproduction des évaluations

```bash
python -m backend.evaluation.evaluer_extraction_competences
python -m backend.evaluation.evaluer_ocr
python -m backend.evaluation.evaluer_cv_test_independant
python -m backend.evaluation.evaluer_classification_multilabel
python -m backend.evaluation.evaluer_extraction_offres
python -m backend.evaluation.evaluer_matching
python -m backend.evaluation.evaluer_matching_e2e
python -m backend.evaluation.evaluer_temps_traitement
```

L'évaluation `evaluer_gemini.py` nécessite des appels réels
à Gemini et peut consommer le quota de l'API.

Les résultats expérimentaux enregistrés doivent être sauvegardés
avant de relancer les scripts susceptibles de les remplacer.

## 13. Sécurité et confidentialité

Les protections mises en place comprennent :

- Limitation des fichiers PDF à 5 Mio.
- Limitation des documents à 10 pages.
- Limitation des offres à 20 000 caractères.
- Vérification de l'extension et de la signature PDF.
- Rejet des PDF illisibles et protégés par mot de passe.
- Validation des données avec Pydantic.
- Protection de la clé API par variables d'environnement.
- Exclusion du bloc d'identité du contexte Gemini.
- Journalisation des erreurs Gemini sans traceback brut.
- Validation des réponses générées.
- Fallback automatique.
- Information de l'utilisateur sur le traitement des données.

Certaines informations professionnelles issues du CV et de
l'offre sont transmises à Gemini pour générer les questions.

Le PDF original et le bloc d'identité ne sont pas directement
transmis au modèle. Des informations personnelles peuvent
néanmoins subsister dans les champs textuels libres.

L'application ne garantit donc pas une anonymisation complète.

CV2Career est conçu comme un prototype local et ne constitue
pas une solution sécurisée pour un déploiement public sans
mesures complémentaires.

## 14. Limites

Malgré les résultats obtenus, certaines limites subsistent :

- Sensibilité aux structures de CV atypiques.
- Difficulté à identifier certains projets sans année.
- Limites de l'extraction des expériences sur plusieurs lignes.
- Dépendance au vocabulaire et aux règles de classification.
- Absence d'évaluation du niveau réel de maîtrise des compétences.
- Corpus expérimentaux synthétiques et de taille limitée.
- Sensibilité de l'OCR à la qualité des documents scannés.
- Dépendance à la disponibilité de Gemini.
- Risque résiduel d'hallucination et de prompt injection.
- Absence d'authentification pour le prototype local.

Les performances observées ne peuvent pas être généralisées
à l'ensemble des CV et des offres d'emploi réels.

## 15. Perspectives d'amélioration

- Extension du vocabulaire et des domaines professionnels.
- Constitution d'un corpus réel plus représentatif et anonymisé.
- Intégration d'approches sémantiques fondées sur les embeddings.
- Amélioration de l'analyse des documents complexes.
- Renforcement de la minimisation des données transmises au LLM.
- Évaluation des questions par des recruteurs.
- Traitement de plusieurs candidatures.
- Ajout de mécanismes d'authentification et de contrôle d'accès.
- Conteneurisation et automatisation du déploiement.

## 16. Auteur

**Bilal ERRAKI**

Élève ingénieur en Intelligence Artificielle à l'ENSIAS  
École Nationale Supérieure d'Informatique et d'Analyse des Systèmes.

Projet réalisé dans le cadre d'un stage d'ingénierie en intelligence
artificielle.

## 17. Statut du projet

Prototype fonctionnel développé, testé et évalué.

L'installation a été vérifiée dans un nouvel environnement
Conda sous Windows à partir des dépendances déclarées
dans `requirements.txt`.
