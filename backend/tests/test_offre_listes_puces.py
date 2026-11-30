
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
- Python
- Kubernetes
- Apache Kafka

Compétences souhaitées
• Docker
• Airflow

Avantages
Formations et accompagnement.
"""


# 1. Construire l'offre
offre = construire_offre_depuis_texte(texte_offre)

print("\n=== OFFRE EXTRAITE ===")
print("Obligatoires :", offre.competences_obligatoires)
print("Souhaitees :", offre.competences_souhaitees)


# 2. Vérifier les compétences obligatoires
assert offre.competences_obligatoires == [
    "apache kafka",
    "kubernetes",
    "python"
]


# 3. Vérifier les compétences souhaitées
assert offre.competences_souhaitees == [
    "airflow",
    "docker"
]


# 4. Effectuer le matching
resultat = comparer_candidat_offre(
    ["python", "docker"],
    offre
)

print("\n=== MATCHING ===")
print(resultat)


# 5. Vérifier les scores
assert resultat["score_obligatoire"] == 33.33
assert resultat["score_souhaite"] == 50.0


print("\nTous les tests des listes à puces sont réussis !")
