
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


# 1. Recuperer le CV
chemin = Path(
    input("Chemin du CV PDF : ").strip().strip('"')
)

assert chemin.is_file(), "Fichier PDF introuvable"


# 2. Preparer une offre fictive
texte_offre = """
Data Scientist Junior

Nous recherchons un Data Scientist.

Compétences obligatoires
Python, SQL, Machine Learning, Spark

Compétences souhaitées
FastAPI, MLflow, Airflow
"""


# 3. Envoyer le CV et l'offre
with chemin.open("rb") as fichier:

    
    reponse = client.post(
        "/entretien/pdf",
        files={
            "file": (
                chemin.name,
                fichier,
                "application/pdf"
            )
        },
        data={
            "texte_offre": texte_offre,
            "mode_questions": "gemini"
        }
    )



# 4. Verifier la reponse HTTP
assert reponse.status_code == 200, reponse.text

resultat = reponse.json()
print("Méthode :", resultat["methode_questions"])
print("Fallback :", resultat["fallback_utilise"])

matching = resultat["matching"]
questions = resultat["questions"]


# 5. Afficher le matching
print("\n=== MATCHING ===")
print(matching)


# 6. Afficher les questions
print("\n=== QUESTIONS D'ENTRETIEN ===")

for numero, question in enumerate(questions, start=1):

    print(f"\nQuestion {numero}")
    print("Competence :", question["competence"])
    print("Source :", question.get("source", "generique"))
    print("Question :", question["question"])


# 7. Verifier les scores
assert matching["score_obligatoire"] == 75.0
assert matching["score_souhaite"] == 66.67


# 8. Verifier le nombre de questions
assert resultat["nombre_questions"] == 4
assert len(questions) == 4


# 9. Verifier les questions selon le generateur

assert resultat["methode_questions"] in (
    "classique",
    "gemini"
)

if resultat["methode_questions"] == "classique":

    # Le generateur classique suit des regles fixes
    competences = {q["competence"] for q in questions}

    assert "python" in competences
    assert "machine learning" in competences
    assert "spark" in competences

else:

    # Gemini peut choisir des competences differentes
    competences_offre = set(
        matching["competences_obligatoires_correspondantes"]
        + matching["competences_obligatoires_manquantes"]
        + matching["competences_souhaitees_correspondantes"]
        + matching["competences_souhaitees_manquantes"]
    )

    for question in questions:

        assert question["competence"] in competences_offre

        assert question["type"] in (
            "validation",
            "exploration"
        )

        assert question["source"] in (
            "projet",
            "experience",
            "generique"
        )

print("\nTous les tests API entretien sont reussis !")



# 10. Verifier la personnalisation Machine Learning
question_ml = next(
    q for q in questions
    if q["competence"] == "machine learning"
)

assert question_ml["source"] == "experience"
assert "Pulsaride Solutions" in question_ml["question"]


# 11. Verifier la question sur Spark
question_spark = next(
    q for q in questions
    if q["competence"] == "spark"
)

assert question_spark["type"] == "exploration"


print("\nTous les tests API entretien sont reussis !")
