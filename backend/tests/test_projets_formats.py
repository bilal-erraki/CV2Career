
from backend.app.services.project_parser import (
    extraire_projets
)


# TEST 1 : Ancien format
texte = """
Classification d'images    2026
Python, TensorFlow, FastAPI
• Developpement d'un modele de classification.
"""

projets = extraire_projets(texte)

assert len(projets) == 1
assert projets[0]["nom"] == "Classification d'images"
assert projets[0]["annee"] == 2026

assert projets[0]["technologies"] == [
    "Python", "TensorFlow", "FastAPI"
]

assert projets[0]["realisations"] == [
    "Developpement d'un modele de classification."
]

print("Test 1 : ancien format - OK")


# TEST 2 : Format avec tiret
texte = """
Classification d'images - 2026
- Developpement d'un modele de Deep Learning.
"""

projets = extraire_projets(texte)

assert len(projets) == 1
assert projets[0]["nom"] == "Classification d'images"
assert projets[0]["annee"] == 2026

assert projets[0]["realisations"] == [
    "Developpement d'un modele de Deep Learning."
]

print("Test 2 : format avec tiret - OK")


# TEST 3 : Format avec parentheses
texte = """
Prediction des ventes (2025)
- Developpement d'un modele predictif.
"""

projets = extraire_projets(texte)

assert len(projets) == 1
assert projets[0]["nom"] == "Prediction des ventes"
assert projets[0]["annee"] == 2025

print("Test 3 : format avec parentheses - OK")


# TEST 4 : Differents types de puces
texte = """
Application intelligente – 2026
Python, FastAPI
- Developpement de l'API.
• Integration des modeles.
* Evaluation des performances.
"""

projets = extraire_projets(texte)

assert len(projets) == 1

assert projets[0]["realisations"] == [
    "Developpement de l'API.",
    "Integration des modeles.",
    "Evaluation des performances."
]

print("Test 4 : differents types de puces - OK")


# TEST 5 : Plusieurs projets avec des formats differents
texte = """
Classification d'images    2026
Python, TensorFlow
• Entrainement d'un modele.

Prediction des ventes - 2025
Python, Pandas
- Developpement d'un modele predictif.

Application web (2024)
FastAPI, Streamlit
* Creation d'une interface.
"""

projets = extraire_projets(texte)

assert len(projets) == 3

assert projets[0]["nom"] == "Classification d'images"
assert projets[1]["nom"] == "Prediction des ventes"
assert projets[2]["nom"] == "Application web"

assert projets[0]["annee"] == 2026
assert projets[1]["annee"] == 2025
assert projets[2]["annee"] == 2024

print("Test 5 : formats mixtes - OK")


# TEST 6 : Prevention des faux positifs
texte = """
Analyse de donnees - 2026
Python, Pandas
- Analyse des donnees collectees - 2025
"""

projets = extraire_projets(texte)

assert len(projets) == 1

assert projets[0]["realisations"] == [
    "Analyse des donnees collectees - 2025"
]

print("Test 6 : prevention des faux positifs - OK")


# TEST 7 : Realisation sur plusieurs lignes
texte = """
Classification d'images - 2026
- Developpement d'un modele
de classification avec TensorFlow.
"""

projets = extraire_projets(texte)

assert len(projets) == 1

assert projets[0]["realisations"] == [
    "Developpement d'un modele de classification avec TensorFlow."
]

print("Test 7 : realisation multiligne - OK")


# TEST 8 : Section vide
assert extraire_projets("") == []

print("Test 8 : section vide - OK")


print("\nTous les tests sont reussis !")
