
from backend.app.services.experience_parser import (
    extraire_experiences
)


# TEST 1 : Ancien format
texte = """
Entreprise Alpha 2025 - 2026
Stagiaire IA
• Developpement de modeles.
"""

experiences = extraire_experiences(texte)

assert len(experiences) == 1

assert experiences[0]["entreprise"] == "Entreprise Alpha"

assert experiences[0]["poste"] == "Stagiaire IA"

assert experiences[0]["periode"] == "2025 - 2026"

assert experiences[0]["missions"] == [
    "Developpement de modeles."
]

print("Test 1 : ancien format - OK")


# TEST 2 : Nouveau format multiligne
texte = """
Entreprise Beta - Data Analyst
2024 - 2026
- Analyse des donnees.
"""

experiences = extraire_experiences(texte)

assert len(experiences) == 1

assert experiences[0]["entreprise"] == "Entreprise Beta"

assert experiences[0]["poste"] == "Data Analyst"

assert experiences[0]["periode"] == "2024 - 2026"

assert experiences[0]["missions"] == [
    "Analyse des donnees."
]

print("Test 2 : format multiligne - OK")


# TEST 3 : Differents types de puces
texte = """
Entreprise Gamma - Developpeur Backend
2025 - 2026
- Developpement des API.
• Gestion des bases de donnees.
* Tests unitaires.
"""

experiences = extraire_experiences(texte)

assert len(experiences) == 1

assert len(experiences[0]["missions"]) == 3

assert experiences[0]["missions"] == [
    "Developpement des API.",
    "Gestion des bases de donnees.",
    "Tests unitaires."
]

print("Test 3 : differents types de puces - OK")


# TEST 4 : Plusieurs experiences avec formats mixtes
texte = """
Entreprise Alpha 2023 - 2024
Stagiaire IA
• Developpement de modeles.

Entreprise Beta - Data Analyst
2025 - 2026
- Analyse des donnees.
"""

experiences = extraire_experiences(texte)

assert len(experiences) == 2

assert experiences[0]["entreprise"] == "Entreprise Alpha"

assert experiences[0]["poste"] == "Stagiaire IA"

assert experiences[1]["entreprise"] == "Entreprise Beta"

assert experiences[1]["poste"] == "Data Analyst"

print("Test 4 : formats mixtes - OK")


# TEST 5 : Une mission contient une periode
texte = """
Entreprise Alpha 2025 - 2026
Data Analyst
- Analyse des donnees de 2020 - 2024
"""

experiences = extraire_experiences(texte)

assert len(experiences) == 1

assert experiences[0]["missions"] == [
    "Analyse des donnees de 2020 - 2024"
]

print("Test 5 : prevention des faux positifs - OK")


# TEST 6 : Experience sans poste indique
texte = """
Entreprise Alpha 2025 - 2026
- Developpement des API.
"""

experiences = extraire_experiences(texte)

assert len(experiences) == 1

assert experiences[0]["poste"] is None

assert experiences[0]["missions"] == [
    "Developpement des API."
]

print("Test 6 : experience sans poste - OK")


# TEST 7 : Section vide
experiences = extraire_experiences("")

assert experiences == []

print("Test 7 : section vide - OK")


print("\nTous les tests sont reussis !")
