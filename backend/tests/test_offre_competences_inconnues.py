
from backend.app.services.offre_parser import (
    construire_offre_depuis_texte
)

from backend.app.services.matching import (
    comparer_candidat_offre
)


texte_offre = """
Data Engineer

Nous recherchons un Data Engineer.

Compétences obligatoires
Python, Kubernetes

Compétences souhaitées
Docker, Apache Kafka

Avantages
Formation en entreprise.
"""


# Construire l'offre
offre = construire_offre_depuis_texte(texte_offre)

print("\n=== COMPETENCES DE L'OFFRE ===")
print("Obligatoires :", offre.competences_obligatoires)
print("Souhaitees :", offre.competences_souhaitees)


# Verifier que les termes inconnus sont conserves
assert offre.competences_obligatoires == [
    "kubernetes",
    "python"
]

assert offre.competences_souhaitees == [
    "apache kafka",
    "docker"
]


# Comparer avec un candidat
resultat = comparer_candidat_offre(
    ["python", "docker"],
    offre
)

print("\n=== MATCHING ===")
print(resultat)


# Chaque liste contient deux exigences,
# mais une seule correspond au candidat
assert resultat["score_obligatoire"] == 50.0
assert resultat["score_souhaite"] == 50.0

assert resultat[
    "competences_obligatoires_manquantes"
] == ["kubernetes"]

assert resultat[
    "competences_souhaitees_manquantes"
] == ["apache kafka"]


print("\nTous les tests sont reussis !")
