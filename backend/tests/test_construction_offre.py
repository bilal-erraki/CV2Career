
from backend.app.schemas import OffreEmploi

from backend.app.services.offre_parser import (
    construire_offre_depuis_texte
)

from backend.app.services.matching import (
    comparer_candidat_offre
)


# 1. Offre sous forme de texte
texte_offre = """
Data Scientist Junior

Nous recherchons un Data Scientist pour
developper des modeles predictifs.

Missions
Developper des applications avec TensorFlow.

Compétences obligatoires
Python, SQL, Scikit-learn

Compétences souhaitées
Docker, FastAPI
"""


# 2. Construire automatiquement l'offre
offre = construire_offre_depuis_texte(texte_offre)


# 3. Afficher l'offre structuree
print("\n=== OFFRE STRUCTUREE ===")
print(offre.model_dump())


# 4. Verifier le modele Pydantic
assert isinstance(offre, OffreEmploi)

assert offre.titre == "Data Scientist Junior"

assert offre.competences_obligatoires == [
    "python",
    "scikit-learn",
    "sql"
]

assert offre.competences_souhaitees == [
    "docker",
    "fastapi"
]


# 5. Verifier que les missions ne sont pas
# considerees comme des competences obligatoires
assert "tensorflow" not in offre.competences_obligatoires


# 6. Comparer directement avec un candidat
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


# 7. Verifier les scores
assert resultat["score_obligatoire"] == 100.0

assert resultat["score_souhaite"] == 50.0

assert resultat[
    "competences_souhaitees_manquantes"
] == ["fastapi"]


print("\nTous les tests de construction d'offre sont reussis !")
