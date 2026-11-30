
import json
from pathlib import Path


# 1. Definir les chemins

RACINE = Path(__file__).resolve().parents[2]

DOSSIER_OFFRES = (
    RACINE / "data" / "evaluation" / "offres"
)

DOSSIER_OFFRES.mkdir(parents=True, exist_ok=True)


# 2. Definir les offres et leurs annotations

offres = [

    # Offre 01 : Format Markdown
    {
        "fichier": "offre_01.txt",

        "texte": """
# Data Scientist Junior

## Description du poste

Nous recherchons un Data Scientist Junior
pour rejoindre notre equipe Data.

## Competences obligatoires

Python, SQL, Machine Learning, Spark

## Competences souhaitees

FastAPI, MLflow, Airflow
""",

        "competences_obligatoires": [
            "python",
            "sql",
            "machine learning",
            "spark"
        ],

        "competences_souhaitees": [
            "fastapi",
            "mlflow",
            "airflow"
        ],

        "offre_valide": True
    },


    # Offre 02 : Listes a puces
    {
        "fichier": "offre_02.txt",

        "texte": """
Developpeur Backend

Nous recherchons un developpeur Backend.

Compétences obligatoires
- Python
- FastAPI
- PostgreSQL
- Git

Compétences souhaitées
- Docker
- pytest
""",

        "competences_obligatoires": [
            "python",
            "fastapi",
            "postgresql",
            "git"
        ],

        "competences_souhaitees": [
            "docker",
            "pytest"
        ],

        "offre_valide": True
    },


    # Offre 03 : Exigences dans des phrases
    {
        "fichier": "offre_03.txt",

        "texte": """
Data Analyst

Nous recherchons un Data Analyst pour
analyser les donnees de notre entreprise.

La maîtrise de Python et SQL est indispensable.

Une connaissance de Pandas serait un plus.

Une expérience avec PostgreSQL serait un atout.
""",

        "competences_obligatoires": [
            "python",
            "sql"
        ],

        "competences_souhaitees": [
            "pandas",
            "postgresql"
        ],

        "offre_valide": True
    },


    # Offre 04 : Missions et exigences distinctes
    {
        "fichier": "offre_04.txt",

        "texte": """
Machine Learning Engineer

Missions principales

- Participer au deploiement des modeles avec Docker.
- Developper des interfaces avec Streamlit.

Compétences obligatoires

Python, Machine Learning, Scikit-learn

Compétences souhaitées

MLflow, DVC
""",

        "competences_obligatoires": [
            "python",
            "machine learning",
            "scikit-learn"
        ],

        "competences_souhaitees": [
            "mlflow",
            "dvc"
        ],

        "offre_valide": True
    },


    # Offre 05 : Seulement des competences souhaitees
    {
        "fichier": "offre_05.txt",

        "texte": """
Developpeur Python Junior

Nous recherchons un profil motive.
Une formation interne sera proposee.

Compétences souhaitées

Python, Git, Docker
""",

        "competences_obligatoires": [],

        "competences_souhaitees": [
            "python",
            "git",
            "docker"
        ],

        "offre_valide": True
    },


    # Offre 06 : Competences potentiellement inconnues
    {
        "fichier": "offre_06.txt",

        "texte": """
Data Engineer

Nous recherchons un Data Engineer
pour developper des pipelines de donnees.

Compétences obligatoires

- Python
- SQL
- Apache Flink

Compétences souhaitées

- Apache Iceberg
- Docker
""",

        "competences_obligatoires": [
            "python",
            "sql",
            "apache flink"
        ],

        "competences_souhaitees": [
            "apache iceberg",
            "docker"
        ],

        "offre_valide": True
    },


    # Offre 07 : Aucune exigence explicite
    {
        "fichier": "offre_07.txt",

        "texte": """
Ingenieur Intelligence Artificielle

Missions principales

- Participer a des projets utilisant Python.
- Decouvrir les outils Docker et FastAPI.
- Collaborer avec notre equipe technique.
""",

        "competences_obligatoires": [],

        "competences_souhaitees": [],

        "offre_valide": False
    }
]


# 3. Enregistrer les offres

annotations = []

for offre in offres:

    chemin_offre = (
        DOSSIER_OFFRES / offre["fichier"]
    )

    chemin_offre.write_text(
        offre["texte"].strip(),
        encoding="utf-8"
    )

    annotations.append({
        "fichier": offre["fichier"],

        "competences_obligatoires":
            offre["competences_obligatoires"],

        "competences_souhaitees":
            offre["competences_souhaitees"],

        "offre_valide":
            offre["offre_valide"]
    })

    print("Offre creee :", offre["fichier"])


# 4. Enregistrer les annotations

with (DOSSIER_OFFRES / "annotations.json").open(
    "w",
    encoding="utf-8"
) as fichier:

    json.dump(
        annotations,
        fichier,
        ensure_ascii=False,
        indent=4
    )


# 5. Afficher le bilan

print("\n=== DATASET DES OFFRES ===")

print("Nombre d'offres :", len(offres))

print(
    "Offres valides :",
    sum(offre["offre_valide"] for offre in offres)
)

print(
    "Offres invalides :",
    sum(not offre["offre_valide"] for offre in offres)
)

print(
    "Competences obligatoires annotees :",
    sum(
        len(offre["competences_obligatoires"])
        for offre in offres
    )
)

print(
    "Competences souhaitees annotees :",
    sum(
        len(offre["competences_souhaitees"])
        for offre in offres
    )
)

print("Dossier :", DOSSIER_OFFRES)

print("\nDataset cree avec succes !")
