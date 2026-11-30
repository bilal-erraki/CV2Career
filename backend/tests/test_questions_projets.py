
from backend.app.services.questions_entretien import (
    generer_questions_entretien,
    personnaliser_questions_projets
)


# 1. Resultat fictif du matching
matching = {
    "competences_obligatoires_correspondantes": [
        "python",
        "sql"
    ],
    "competences_obligatoires_manquantes": [
        "airflow"
    ]
}


# 2. Profil fictif contenant un projet
profil = {
    "projets": [
        {
            "nom": "RetinaScan",
            "technologies": [
                "Python",
                "TensorFlow",
                "FastAPI"
            ],
            "realisations": [
                "Classification d'images medicales."
            ]
        }
    ]
}


# 3. Generer les questions classiques
questions = generer_questions_entretien(matching)


# 4. Personnaliser avec les projets
questions_personnalisees = personnaliser_questions_projets(
    questions,
    profil
)


# 5. Afficher les questions
print("\n=== QUESTIONS PERSONNALISEES ===")

for question in questions_personnalisees:
    print("\nCompetence :", question["competence"])
    print("Type :", question["type"])
    print("Question :", question["question"])


# 6. Verifier le nombre de questions
assert len(questions_personnalisees) == 3


# 7. Python doit etre associe au projet RetinaScan
question_python = next(
    q for q in questions_personnalisees
    if q["competence"] == "python"
)

assert "RetinaScan" in question_python["question"]
assert question_python["source"] == "projet"


# 8. SQL reste une question generique
question_sql = next(
    q for q in questions_personnalisees
    if q["competence"] == "sql"
)

assert "RetinaScan" not in question_sql["question"]


# 9. Airflow reste une question d'exploration
question_airflow = next(
    q for q in questions_personnalisees
    if q["competence"] == "airflow"
)

assert question_airflow["type"] == "exploration"


# 10. Les questions originales ne sont pas modifiees
assert "RetinaScan" not in questions[0]["question"]


print("\nTous les tests de personnalisation sont reussis !")
