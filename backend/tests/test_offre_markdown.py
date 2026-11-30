
from backend.app.services.offre_parser import (
    construire_offre_depuis_texte
)


# Test 1 : offre au format Markdown
texte_offre = """
# Data Scientist Junior

Nous recherchons un Data Scientist.

## Compétences obligatoires
Python, SQL, Machine Learning, Spark

## Compétences souhaitées
FastAPI, MLflow, Airflow
"""


offre = construire_offre_depuis_texte(texte_offre)

print("\n=== OFFRE MARKDOWN ===")

print("Titre :", offre.titre)

print(
    "Competences obligatoires :",
    offre.competences_obligatoires
)

print(
    "Competences souhaitees :",
    offre.competences_souhaitees
)


assert offre.titre == "Data Scientist Junior"

assert set(offre.competences_obligatoires) == {
    "python",
    "sql",
    "machine learning",
    "spark"
}

assert set(offre.competences_souhaitees) == {
    "fastapi",
    "mlflow",
    "airflow"
}

print("\nTest 1 : offre Markdown - OK")


# Test 2 : offre sans competences detectables
texte_invalide = """
Data Scientist Junior

Nous recrutons pour renforcer notre equipe.
"""

try:
    construire_offre_depuis_texte(texte_invalide)

except ValueError as erreur:
    print("\nTest 2 : absence de competences - OK")
    print("Detail :", erreur)

else:
    raise AssertionError(
        "L'offre aurait du etre refusee."
    )


print("\nTous les tests sont reussis !")
