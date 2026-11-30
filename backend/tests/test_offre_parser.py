
from backend.app.services.offre_parser import (
    extraire_competences_offre
)


texte_offre = """
Data Scientist Junior

Description
Nous recherchons un Data Scientist.

Missions
Développer des applications avec TensorFlow.

Compétences obligatoires
Python, SQL, Scikit-learn

Compétences souhaitées
Docker, REST API

Avantages
Formation sur Spark.
"""


# Extraire les compétences
resultat = extraire_competences_offre(texte_offre)

print("\n=== COMPETENCES DE L'OFFRE ===")
print(resultat)


# 1. Vérifier les compétences obligatoires
assert resultat["competences_obligatoires"] == [
    "python",
    "scikit-learn",
    "sql"
]


# 2. Vérifier les compétences souhaitées
assert resultat["competences_souhaitees"] == [
    "api rest",
    "docker"
]


# 3. Ne pas confondre les missions et les exigences
assert "tensorflow" not in (
    resultat["competences_obligatoires"]
)


# 4. Ne pas confondre les avantages et les compétences
assert "spark" not in (
    resultat["competences_souhaitees"]
)


# 5. Offre sans rubriques reconnues
offre_simple = """
Nous recherchons un développeur Python.
Expérience avec SQL et Docker.
"""

resultat_simple = extraire_competences_offre(offre_simple)

assert resultat_simple["competences_obligatoires"] == []
assert resultat_simple["competences_souhaitees"] == []


print("\nTous les tests du parser d'offres sont réussis !")
