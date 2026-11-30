
from backend.app.schemas import OffreEmploi

from backend.app.services.prompt_entretien import (
    construire_prompt_entretien
)


# 1. Profil fictif
profil = {
    "competences": [
        "python",
        "machine learning"
    ],

    "experiences": [
        {
            "entreprise": "Entreprise ABC",
            "poste": "Data Scientist",
            "missions": [
                "Entrainement de modeles avec Python."
            ]
        }
    ],

    "projets": [
        {
            "nom": "Projet IA",
            "technologies": [
                "Python",
                "Scikit-learn"
            ]
        }
    ]
}


# 2. Offre d'emploi
offre = OffreEmploi(
    titre="Machine Learning Engineer",
    description="Developpement de modeles predictifs.",
    competences_obligatoires=[
        "python",
        "machine learning",
        "spark"
    ],
    competences_souhaitees=[
        "docker"
    ]
)


# 3. Résultat fictif du matching
matching = {
    "competences_obligatoires_correspondantes": [
        "python",
        "machine learning"
    ],
    "competences_obligatoires_manquantes": [
        "spark"
    ]
}


# 4. Construire le prompt
prompt = construire_prompt_entretien(
    profil,
    offre,
    matching,
    nombre_questions=4
)


# 5. Afficher le prompt
print("\n=== PROMPT GENERE ===")
print(prompt)


# 6. Vérifier les informations principales
assert "Machine Learning Engineer" in prompt

assert "Entreprise ABC" in prompt

assert "Projet IA" in prompt

assert "spark" in prompt

assert "exactement" in prompt

assert "4 questions" in prompt


print("\nTous les tests du prompt sont reussis !")
