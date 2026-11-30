
from backend.app.services.questions_llm import (
    verifier_questions_llm
)


# 1. Matching fictif
matching = {
    "competences_obligatoires_correspondantes": [
        "python"
    ],
    "competences_obligatoires_manquantes": [
        "spark"
    ],
    "competences_souhaitees_correspondantes": [],
    "competences_souhaitees_manquantes": [
        "docker",
        "fastapi"
    ]
}


# 2. Questions correctes
questions_valides = [
    {
        "competence": "python",
        "type": "validation",
        "source": "projet",
        "question": "Comment avez-vous utilisé Python ?"
    },
    {
        "competence": "spark",
        "type": "exploration",
        "source": "generique",
        "question": "Avez-vous déjà utilisé Spark ?"
    },
    {
        "competence": "docker",
        "type": "exploration",
        "source": "generique",
        "question": "Avez-vous déjà utilisé Docker ?"
    }
]


verifier_questions_llm(
    questions_valides,
    matching,
    nombre_questions=3
)

print("Test 1 : questions valides - OK")


# 3. Questions avec une compétence obligatoire oubliée
questions_invalides = [
    questions_valides[0],
    questions_valides[2],
    {
        "competence": "fastapi",
        "type": "exploration",
        "source": "generique",
        "question": "Avez-vous déjà utilisé FastAPI ?"
    }
]


try:
    verifier_questions_llm(
        questions_invalides,
        matching,
        nombre_questions=3
    )

except ValueError as erreur:
    print("Test 2 : erreur détectée - OK")
    print("Détail :", erreur)

else:
    raise AssertionError(
        "La validation aurait dû refuser les questions."
    )


print("\nTous les tests de validation sont réussis !")
