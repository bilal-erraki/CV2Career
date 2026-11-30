
from backend.app.schemas import OffreEmploi

from backend.app.services.matching import (
    comparer_candidat_offre
)

from backend.app.services.questions_entretien import (
    generer_questions_entretien
)


# 1. Definir une offre
offre = OffreEmploi(
    titre="Developpeur Python",
    description="Developpement d'applications backend.",
    competences_obligatoires=[
        "python",
        "sql",
        "fastapi"
    ],
    competences_souhaitees=[
        "docker"
    ]
)


# 2. Competences du candidat
competences_candidat = [
    "python",
    "sql",
    "pandas"
]


# 3. Calculer le matching
matching = comparer_candidat_offre(
    competences_candidat,
    offre
)


# 4. Generer les questions
questions = generer_questions_entretien(matching)


print("\n=== QUESTIONS D'ENTRETIEN ===")

for numero, question in enumerate(questions, start=1):
    print(f"\nQuestion {numero}")
    print("Competence :", question["competence"])
    print("Type :", question["type"])
    print("Question :", question["question"])


# 5. Verifier le nombre de questions
assert len(questions) == 4


# 6. Verifier les competences generees
competences_generees = {
    question["competence"]
    for question in questions
}

assert competences_generees == {
    "python",
    "sql",
    "fastapi",
    "docker"
}


# 7. Verifier le type de chaque question
types_attendus = {
    "python": "validation",
    "sql": "validation",
    "fastapi": "exploration",
    "docker": "exploration"
}

for question in questions:

    assert question["type"] == types_attendus[
        question["competence"]
    ]


# 8. Verifier la priorite des competences obligatoires
assert {
    question["competence"]
    for question in questions[:3]
} == {
    "python",
    "sql",
    "fastapi"
}

assert questions[3]["competence"] == "docker"


# 9. Pas de question si aucune competence
questions_vides = generer_questions_entretien({
    "competences_obligatoires_correspondantes": [],
    "competences_obligatoires_manquantes": [],
    "competences_souhaitees_correspondantes": [],
    "competences_souhaitees_manquantes": []
})

assert questions_vides == []


print("\nTous les tests des questions sont reussis !")
