
from backend.app.services.cv_analyzer import construire_profil_candidat
from copy import deepcopy
from pydantic import ValidationError
from backend.app.schemas import ProfilCandidat


# CV fictif pour tester notre pipeline
texte = """
Amine Test
amine.test@example.com

FORMATION
ENSIAS 2024 – Présent
Cycle ingenieur en Intelligence Artificielle

EXPERIENCES PROFESSIONNELLES
Entreprise ABC                   Juil. – Août 2026
Stagiaire Data Scientist         À distance
• Analyse de donnees avec Python et Pandas.

PROJETS
Projet de classification IA      2026
Python, FastAPI, Streamlit
• Developpement d'un modele de classification.

COMPETENCES
Python, Pandas, Machine Learning
"""

liens_pdf = [
    "https://github.com/exemple"
]

profil = construire_profil_candidat(
    texte,
    liens_pdf
)

# Vérification des différentes parties
assert profil["identite"]["nom"] == "Amine Test"

assert len(profil["formations"]) == 1

assert len(profil["experiences"]) == 1

assert len(profil["projets"]) == 1

assert "python" in profil["competences"]

assert profil["identite"]["liens"]["github"] == "https://github.com/exemple"

print("Tous les tests du profil candidat sont reussis !")



# 1. Valider notre profil existant
profil_valide = ProfilCandidat.model_validate(profil)

print("Validation Pydantic réussie !")

# 2. Vérifier que la structure est correcte
assert len(profil_valide.formations) == 1
assert len(profil_valide.experiences) == 1
assert len(profil_valide.projets) == 1

# 3. Introduire volontairement une erreur
profil_invalide = deepcopy(profil)
profil_invalide["projets"][0]["annee"] = "2026"

# 4. Vérifier que Pydantic refuse cette erreur
try:
    ProfilCandidat.model_validate(profil_invalide)

except ValidationError:
    print("Erreur de type correctement détectée !")

else:
    raise AssertionError(
        "Pydantic aurait dû refuser une année sous forme de texte."
    )

print("Tous les tests Pydantic sont réussis !")
