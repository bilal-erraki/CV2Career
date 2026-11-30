
from backend.app.services.offre_parser import (
    construire_offre_depuis_texte
)

from backend.app.services.matching import (
    comparer_candidat_offre
)


# TEST 1 : Offre sans rubriques explicites
texte_libre = """
Data Scientist Junior

Nous recherchons une personne maîtrisant Python et SQL.

La maîtrise de Scikit-learn est indispensable.

Une connaissance de Docker serait un plus.

FastAPI est un atout.

Les missions comprennent des prototypes avec TensorFlow.
"""

offre = construire_offre_depuis_texte(texte_libre)

print("\n=== OFFRE NON STRUCTUREE ===")
print(offre.model_dump())

assert offre.competences_obligatoires == [
    "python",
    "scikit-learn",
    "sql"
]

assert offre.competences_souhaitees == [
    "docker",
    "fastapi"
]

# TensorFlow ne doit pas être ajouté automatiquement
assert "tensorflow" not in offre.competences_obligatoires


# TEST 2 : Effectuer le matching
competences_candidat = [
    "python",
    "sql",
    "sklearn",
    "docker"
]

resultat = comparer_candidat_offre(
    competences_candidat,
    offre
)

print("\n=== RESULTAT MATCHING ===")
print(resultat)

assert resultat["score_obligatoire"] == 100.0
assert resultat["score_souhaite"] == 50.0

assert resultat[
    "competences_souhaitees_manquantes"
] == ["fastapi"]


# TEST 3 : Offre avec rubriques explicites
texte_structure = """
Data Engineer

Compétences obligatoires
- Python
- Kubernetes

Compétences souhaitées
- Docker
- Apache Kafka
"""

offre_structuree = construire_offre_depuis_texte(
    texte_structure
)

assert offre_structuree.competences_obligatoires == [
    "kubernetes",
    "python"
]

assert offre_structuree.competences_souhaitees == [
    "apache kafka",
    "docker"
]



# TEST 4 : Offre sans exigences explicites
texte_ambigu = """
Développeur logiciel

Nous développons des applications avec Python.
Notre équipe utilise Docker.
"""

try:
    construire_offre_depuis_texte(texte_ambigu)

except ValueError as erreur:
    assert "Aucune competence" in str(erreur)

    print("\n=== OFFRE AMBIGUE ===")
    print("Offre ambigue correctement refusee.")
    print("Detail :", erreur)

else:
    raise AssertionError(
        "L'offre ambigue aurait du etre refusee."
    )


print("\nTous les tests de l'extracteur hybride sont réussis !")
