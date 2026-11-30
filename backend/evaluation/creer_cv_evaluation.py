
import json
from pathlib import Path

import pymupdf


# 1. Definir les dossiers
RACINE = Path(__file__).resolve().parents[2]

DOSSIER_EVALUATION = RACINE / "data" / "evaluation"

DOSSIER_CV = DOSSIER_EVALUATION / "cv"

DOSSIER_CV.mkdir(parents=True, exist_ok=True)


# 2. Definir les CV fictifs et leurs annotations
cvs = [
    {
        "fichier": "cv_01_ia.pdf",

        "texte": """
Candidat A
Ingenieur Intelligence Artificielle

Formations
Ecole Alpha - Cycle ingenieur IA
2023 - 2026

Experiences professionnelles
Entreprise Alpha - Stagiaire IA
2025 - 2026
- Developpement de modeles de classification.

Projets
Classification d'images - 2026
- Developpement d'un modele de Deep Learning.

Compétences
Python, PyTorch, TensorFlow, Machine Learning,
Deep Learning, Computer Vision
""",

        "competences_attendues": [
            "python",
            "pytorch",
            "tensorflow",
            "machine learning",
            "deep learning",
            "computer vision"
        ]
    },

    {
        "fichier": "cv_02_data_analyst.pdf",

        "texte": """
Candidat B
Data Analyst

Formations
Universite Beta - Master Data Science
2022 - 2024

Experiences professionnelles
Entreprise Beta - Data Analyst
2024 - 2026
- Analyse des donnees et creation de rapports.

COMPETENCES
- Python
- SQL
- Pandas
- PostgreSQL
- Series temporelles
""",

        "competences_attendues": [
            "python",
            "sql",
            "pandas",
            "postgresql",
            "séries temporelles"
        ]
    },

    {
        "fichier": "cv_03_backend.pdf",

        "texte": """
Candidat C
Developpeur Backend

Compétences techniques
Programmation : Python, SQL
Backend : FastAPI, API REST
Bases de donnees : PostgreSQL
Outils : Git, Docker, pytest

Formations
Ecole Gamma - Informatique
2022 - 2025

Experiences professionnelles
Entreprise Gamma - Developpeur Backend
2025 - 2026
- Developpement et maintenance des API.
""",

        "competences_attendues": [
            "python",
            "sql",
            "fastapi",
            "api rest",
            "postgresql",
            "git",
            "docker",
            "pytest"
        ]
    },

    {
        "fichier": "cv_04_ml_engineer.pdf",

        "texte": """
Candidat D
Machine Learning Engineer

Formations
Universite Delta - Master Intelligence Artificielle
2023 - 2025

Projets
Prediction des ventes - 2025
- Developpement d'un modele predictif.

Compétences
Machine Learning : Python, sklearn
MLOps : DVC, MLflow, Docker
Deploiement : FastAPI, Streamlit
""",

        "competences_attendues": [
            "python",
            "scikit-learn",
            "dvc",
            "mlflow",
            "docker",
            "fastapi",
            "streamlit"
        ]
    },

    {
        "fichier": "cv_05_sans_competences.pdf",

        "texte": """
Candidat E
Assistant informatique

Formations
Universite Epsilon - Informatique
2022 - 2025

Experiences professionnelles
Entreprise Epsilon - Stagiaire
2025 - 2026
- Participation a un projet utilisant Python.
- Decouverte des outils Git et Docker.
""",

        "competences_attendues": []
    }
]


# 3. Generer les fichiers PDF
annotations = []

for cv in cvs:

    document = pymupdf.open()

    page = document.new_page()

    page.insert_text(
        (50, 50),
        cv["texte"].strip(),
        fontsize=11
    )

    chemin_pdf = DOSSIER_CV / cv["fichier"]

    document.save(str(chemin_pdf))

    document.close()

    # Enregistrer les annotations de reference
    annotations.append({
        "fichier": cv["fichier"],
        "competences_attendues":
            cv["competences_attendues"]
    })

    print("CV cree :", cv["fichier"])


# 4. Enregistrer la verite terrain
chemin_annotations = (
    DOSSIER_EVALUATION / "annotations.json"
)

with chemin_annotations.open(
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
print("\n=== DATASET D'EVALUATION ===")

print("Nombre de CV :", len(cvs))

print(
    "Nombre de competences annotees :",
    sum(
        len(cv["competences_attendues"])
        for cv in cvs
    )
)

print("Dossier :", DOSSIER_EVALUATION)

print("\nDataset cree avec succes !")
