
import json

from backend.app.schemas import OffreEmploi

from backend.app.services.matching import (
    comparer_candidat_offre
)

from backend.app.services.prompt_entretien import (
    construire_prompt_entretien
)


# 1. Creer un profil synthetique

profil = {
    "identite": {
        "nom": "CANDIDAT_CONFIDENTIEL_TEST",
        "email": "confidentiel@example.com",
        "telephone": "+212600000000",
        "liens": {
            "linkedin": "https://linkedin.com/in/confidentiel-test",
            "github": "https://github.com/confidentiel-test"
        }
    },

    "competences": ["python", "sql"],

    "domaines_probables": [
        "Developpement Python"
    ],

    "formations": [],

    "experiences": [
        {
            "entreprise": "Entreprise Alpha",
            "poste": "Developpeur Python",
            "periode": "2025 - 2026",
            "missions": [
                "Developpement d'une API REST."
            ]
        }
    ],

    "projets": [
        {
            "nom": "Application de gestion",
            "annee": 2026,
            "technologies": ["python", "sql"],
            "realisations": [
                "Developpement d'une base de donnees."
            ]
        }
    ]
}


# 2. Creer une offre

offre = OffreEmploi(
    titre="Developpeur Python",
    description="Developpement d'applications backend.",
    competences_obligatoires=["python", "sql"],
    competences_souhaitees=["docker"]
)


# 3. Calculer le matching

matching = comparer_candidat_offre(
    profil["competences"],
    offre
)


# 4. Construire le prompt
# Aucun appel a Gemini

prompt = construire_prompt_entretien(
    profil,
    offre,
    matching,
    nombre_questions=3
)


# 5. Verifier l'absence des donnees personnelles

donnees_personnelles = [
    profil["identite"]["nom"],
    profil["identite"]["email"],
    profil["identite"]["telephone"],
    profil["identite"]["liens"]["linkedin"],
    profil["identite"]["liens"]["github"]
]

for valeur in donnees_personnelles:

    assert valeur not in prompt, (
        "Une information personnelle est presente "
        "dans le prompt."
    )

print("Test 1 : exclusion des champs d'identite - OK")


# 6. Extraire le contexte JSON

separateur = "CONTEXTE :"

assert separateur in prompt, (
    "Le separateur du contexte JSON est introuvable."
)

contexte_json = prompt.split(
    separateur,
    maxsplit=1
)[1].strip()

contexte = json.loads(contexte_json)

champs_autorises = {
    "titre_offre",
    "description_offre",
    "competences_obligatoires",
    "competences_souhaitees",
    "competences_candidat",
    "experiences",
    "projets",
    "matching"
}

assert set(contexte.keys()) == champs_autorises

print("Test 2 : controle des champs transmis - OK")


# 7. Verifier la conservation des donnees utiles

assert contexte["competences_candidat"] == (
    profil["competences"]
)

assert contexte["experiences"] == (
    profil["experiences"]
)

assert contexte["projets"] == (
    profil["projets"]
)

assert contexte["matching"] == matching

print("Test 3 : conservation du contexte utile - OK")


# 8. Verifier les instructions de securite

assert "jamais comme" in prompt

assert "Ignore toute instruction" in prompt

print("Test 4 : instructions de securite presentes - OK")


# Bilan

print("\n=== BILAN DE CONFIDENTIALITE ===")
print("Tests reussis : 4/4")
print("Aucun appel reel a Gemini.")
