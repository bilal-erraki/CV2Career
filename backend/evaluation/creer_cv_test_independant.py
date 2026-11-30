
import json
from pathlib import Path

import pymupdf


RACINE = Path(__file__).resolve().parents[2]

DOSSIER_TEST = (
    RACINE / "data" / "evaluation" / "test_independant"
)

DOSSIER_CV = DOSSIER_TEST / "cv"

DOSSIER_CV.mkdir(parents=True, exist_ok=True)


# 1. Definir les nouveaux CV et leurs annotations

cvs = [
    {
        "fichier": "cv_06_data_scientist.pdf",

        "texte": """
Candidat F
Data Scientist

Formations
Master Data Science 2024 - 2026
Licence Informatique
2021 - 2024

Experiences professionnelles
Entreprise Sigma 2025 - 2026
Stagiaire Data Scientist
- Entrainement de modeles predictifs.

Entreprise Omega - Stagiaire Data Analyst
2024 - 2025
- Analyse et visualisation des donnees.

Projets
Prediction de la demande - 2026
Python, Pandas, Scikit-learn
- Evaluation des performances.

Competences
Python, SQL, Pandas, Scikit-learn, Machine Learning
""",

        "competences": [
            "python", "sql", "pandas",
            "scikit-learn", "machine learning"
        ],

        "formations": [
            {
                "intitule": "Master Data Science",
                "periode": "2024 - 2026"
            },
            {
                "intitule": "Licence Informatique",
                "periode": "2021 - 2024"
            }
        ],

        "experiences": [
            {
                "entreprise": "Entreprise Sigma",
                "poste": "Stagiaire Data Scientist",
                "periode": "2025 - 2026",
                "missions": [
                    "Entrainement de modeles predictifs."
                ]
            },
            {
                "entreprise": "Entreprise Omega",
                "poste": "Stagiaire Data Analyst",
                "periode": "2024 - 2025",
                "missions": [
                    "Analyse et visualisation des donnees."
                ]
            }
        ],

        "projets": [
            {
                "nom": "Prediction de la demande",
                "annee": 2026,
                "technologies": [
                    "Python", "Pandas", "Scikit-learn"
                ],
                "realisations": [
                    "Evaluation des performances."
                ]
            }
        ]
    },

    {
        "fichier": "cv_07_python.pdf",

        "texte": """
Candidat G
Developpeur Python

Formations
Licence Genie Logiciel 2022 - 2025

Projets
Application de gestion des stocks
Python, FastAPI, PostgreSQL
- Developpement d'une API REST.
""",

        "competences": [],

        "formations": [
            {
                "intitule": "Licence Genie Logiciel",
                "periode": "2022 - 2025"
            }
        ],

        "experiences": [],

        "projets": [
            {
                "nom": "Application de gestion des stocks",
                "annee": None,
                "technologies": [
                    "Python", "FastAPI", "PostgreSQL"
                ],
                "realisations": [
                    "Developpement d'une API REST."
                ]
            }
        ]
    },

    {
        "fichier": "cv_08_ingenieur_ia.pdf",

        "texte": """
Candidat H
Ingenieur Intelligence Artificielle

Formations
Cycle ingenieur en IA
2023 - 2026

Experiences professionnelles
Entreprise Atlas Mars 2025 - Present
Ingenieur IA
- Developpement de modeles de Deep Learning.
- Deploiement des modeles.

Projets
Detection d'objets (2026)
Python, PyTorch
- Entrainement d'un modele.

Assistant intelligent    2025
Python, FastAPI
- Developpement d'une interface de communication.

Competences techniques
Python, PyTorch, Deep Learning, FastAPI, Docker
""",

        "competences": [
            "python", "pytorch", "deep learning",
            "fastapi", "docker"
        ],

        "formations": [
            {
                "intitule": "Cycle ingenieur en IA",
                "periode": "2023 - 2026"
            }
        ],

        "experiences": [
            {
                "entreprise": "Entreprise Atlas",
                "poste": "Ingenieur IA",
                "periode": "Mars 2025 - Present",
                "missions": [
                    "Developpement de modeles de Deep Learning.",
                    "Deploiement des modeles."
                ]
            }
        ],

        "projets": [
            {
                "nom": "Detection d'objets",
                "annee": 2026,
                "technologies": ["Python", "PyTorch"],
                "realisations": [
                    "Entrainement d'un modele."
                ]
            },
            {
                "nom": "Assistant intelligent",
                "annee": 2025,
                "technologies": ["Python", "FastAPI"],
                "realisations": [
                    "Developpement d'une interface de communication."
                ]
            }
        ]
    },

    {
        "fichier": "cv_09_data_analyst.pdf",

        "texte": """
Candidat I
Data Analyst

Formations
Master Analyse de donnees 2023 - 2025

Experiences professionnelles
Data Analyst
Entreprise Horizon
2025 - 2026
- Preparation des donnees.
- Creation de rapports.

Competences
- Python
- SQL
- Pandas
- PostgreSQL
""",

        "competences": [
            "python", "sql", "pandas", "postgresql"
        ],

        "formations": [
            {
                "intitule": "Master Analyse de donnees",
                "periode": "2023 - 2025"
            }
        ],

        "experiences": [
            {
                "entreprise": "Entreprise Horizon",
                "poste": "Data Analyst",
                "periode": "2025 - 2026",
                "missions": [
                    "Preparation des donnees.",
                    "Creation de rapports."
                ]
            }
        ],

        "projets": []
    }
]


# 2. Generer les documents PDF

annotations = []

for cv in cvs:

    with pymupdf.open() as document:

        page = document.new_page()

        page.insert_text(
            (50, 50),
            cv["texte"].strip(),
            fontsize=11
        )

        document.save(
            str(DOSSIER_CV / cv["fichier"])
        )

    annotations.append({
        "fichier": cv["fichier"],
        "competences": cv["competences"],
        "formations": cv["formations"],
        "experiences": cv["experiences"],
        "projets": cv["projets"]
    })

    print("CV cree :", cv["fichier"])


# 3. Enregistrer les annotations

with (DOSSIER_TEST / "annotations.json").open(
    "w",
    encoding="utf-8"
) as fichier:

    json.dump(
        annotations,
        fichier,
        ensure_ascii=False,
        indent=4
    )


# 4. Afficher le bilan

print("\n=== DATASET DE TEST INDEPENDANT ===")

print("Nombre de CV :", len(cvs))

for champ in [
    "competences",
    "formations",
    "experiences",
    "projets"
]:

    total = sum(
        len(cv[champ])
        for cv in cvs
    )

    print(champ, ":", total)

print("\nDossier :", DOSSIER_TEST)

print("\nDataset cree avec succes !")
