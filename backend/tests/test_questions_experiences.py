
from backend.app.services.questions_entretien import (
    generer_questions_entretien,
    personnaliser_questions_projets,
    personnaliser_questions_experiences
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


# 2. Profil fictif
profil = {
    "projets": [
        {
            "nom": "RetinaScan",
            "technologies": ["Python", "TensorFlow"]
        }
    ],
    "experiences": [
        {
            "entreprise": "Entreprise ABC",
            "poste": "Data Analyst",
            "missions": [
                "Analyse des donnees avec SQL.",
                "Creation de rapports automatises."
            ]
        }
    ]
}


# 3. Generer les questions
questions = generer_questions_entretien(matching)


# 4. Personnaliser avec les projets
questions = personnaliser_questions_projets(
    questions,
    profil
)


# 5. Personnaliser avec les experiences
questions = personnaliser_questions_experiences(
    questions,
    profil
)


print("\n=== QUESTIONS PERSONNALISEES ===")

for question in questions:
    print("\nCompetence :", question["competence"])
    print("Source :", question.get("source", "generique"))
    print("Question :", question["question"])


# 6. Verifier le nombre de questions
assert len(questions) == 3


# 7. Python reste associe au projet
question_python = next(
    q for q in questions
    if q["competence"] == "python"
)

assert question_python["source"] == "projet"
assert "RetinaScan" in question_python["question"]


# 8. SQL est associe a l'experience
question_sql = next(
    q for q in questions
    if q["competence"] == "sql"
)

assert question_sql["source"] == "experience"
assert question_sql["entreprise"] == "Entreprise ABC"
assert "SQL" in question_sql["question"]


# 9. Airflow reste une question d'exploration
question_airflow = next(
    q for q in questions
    if q["competence"] == "airflow"
)

assert question_airflow["type"] == "exploration"
assert "source" not in question_airflow


print("\nTous les tests des experiences sont reussis !")
