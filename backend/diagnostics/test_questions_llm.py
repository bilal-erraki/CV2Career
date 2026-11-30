
from backend.app.schemas import OffreEmploi

from backend.app.services.questions_llm import (
    generer_questions_llm
)


# 1. Profil fictif du candidat
profil = {
    "competences": [
        "python",
        "machine learning",
        "scikit-learn"
    ],

    "experiences": [
        {
            "entreprise": "Entreprise ABC",
            "poste": "Stagiaire Data Scientist",
            "missions": [
                "Entrainement et comparaison de "
                "modeles de Machine Learning "
                "avec scikit-learn."
            ]
        }
    ],

    "projets": [
        {
            "nom": "Projet Classification",
            "technologies": [
                "Python",
                "scikit-learn"
            ],
            "realisations": [
                "Developpement d'un modele "
                "de classification en Python."
            ]
        }
    ]
}


# 2. Offre d'emploi fictive
offre = OffreEmploi(
    titre="Data Scientist Junior",

    description=(
        "Recherche d'un Data Scientist "
        "pour developper des modeles predictifs."
    ),

    competences_obligatoires=[
        "python",
        "machine learning",
        "spark"
    ],

    competences_souhaitees=[
        "docker"
    ]
)


# 3. Matching fictif
matching = {
    "competences_obligatoires_correspondantes": [
        "python",
        "machine learning"
    ],

    "competences_obligatoires_manquantes": [
        "spark"
    ],

    "competences_souhaitees_correspondantes": [],

    "competences_souhaitees_manquantes": [
        "docker"
    ]
}


# 4. Générer les questions
print("\n=== QUESTIONS GENEREES PAR GEMINI ===")

questions = generer_questions_llm(
    profil,
    offre,
    matching,
    nombre_questions=4
)


# 5. Afficher les résultats
for numero, question in enumerate(questions, start=1):

    print(f"\nQuestion {numero}")

    print("Competence :", question["competence"])

    print("Type :", question["type"])

    print("Source :", question["source"])

    print("Question :", question["question"])


# 6. Vérifier le résultat
assert len(questions) == 4

for question in questions:
    assert question["competence"]
    assert question["question"]

    assert question["type"] in [
        "validation",
        "exploration"
    ]


print("\nTous les tests des questions LLM sont reussis !")
