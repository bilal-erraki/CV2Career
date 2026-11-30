
from backend.app.services.offre_parser import (
    extraire_competences_phrases
)


texte_offre = """
Data Scientist Junior

Nous recherchons une personne maîtrisant Python et SQL.

La maîtrise de Scikit-learn est indispensable.

Une connaissance de Docker serait un plus.

FastAPI est un atout.

Les missions comprennent des prototypes avec TensorFlow.
"""


resultat = extraire_competences_phrases(texte_offre)

print("\n=== EXTRACTION DEPUIS LES PHRASES ===")
print(resultat)


# 1. Competences obligatoires
assert resultat["competences_obligatoires"] == [
    "python",
    "scikit-learn",
    "sql"
]


# 2. Competences souhaitees
assert resultat["competences_souhaitees"] == [
    "docker",
    "fastapi"
]


# 3. TensorFlow est mentionne sans statut explicite
assert "tensorflow" not in (
    resultat["competences_obligatoires"]
)

assert "tensorflow" not in (
    resultat["competences_souhaitees"]
)


# 4. Une phrase sans indice ne doit pas creer
# automatiquement une exigence
resultat_simple = extraire_competences_phrases(
    "Nous developpons des applications avec Python."
)

assert resultat_simple["competences_obligatoires"] == []
assert resultat_simple["competences_souhaitees"] == []


print("\nTous les tests des phrases sont reussis !")
