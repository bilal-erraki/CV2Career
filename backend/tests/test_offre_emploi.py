
from pydantic import ValidationError

from backend.app.schemas import OffreEmploi


# Test 1 : Offre complète
offre = OffreEmploi(
    titre="Data Scientist Junior",
    description="Analyse de données et Machine Learning.",
    competences_obligatoires=[
        "python",
        "sql",
        "machine learning"
    ],
    competences_souhaitees=[
        "docker",
        "fastapi"
    ]
)

print("\n=== OFFRE D'EMPLOI ===")
print(offre.model_dump())


assert offre.titre == "Data Scientist Junior"

assert len(offre.competences_obligatoires) == 3

assert len(offre.competences_souhaitees) == 2


# Test 2 : Offre sans compétences souhaitées
offre_simple = OffreEmploi(
    titre="Développeur Python",
    description="Développement d'applications.",
    competences_obligatoires=["python", "fastapi"]
)

assert offre_simple.competences_souhaitees == []


# Test 3 : Refuser un type incorrect
try:
    OffreEmploi(
        titre="Data Analyst",
        description="Analyse des données.",
        competences_obligatoires="python"
    )

    raise AssertionError(
        "Une liste était attendue"
    )

except ValidationError:
    print("\nType incorrect correctement détecté !")


print("\nTous les tests des offres sont réussis !")
