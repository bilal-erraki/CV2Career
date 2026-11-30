
from backend.app.services.formation_parser import (
    extraire_formations
)


# TEST 1 : Intitule et periode sur la meme ligne

texte = """
ENSIAS 2024 - Présent
CPGE 2021 - 2023
"""

formations = extraire_formations(texte)

assert len(formations) == 2

assert formations[0]["intitule"] == "ENSIAS"
assert formations[1]["intitule"] == "CPGE"

print("Test 1 : format sur une ligne - OK")


# TEST 2 : Intitule et periode sur deux lignes

texte = """
ENSIAS
2024 - Présent

CPGE
2021 - 2023
"""

formations = extraire_formations(texte)

assert len(formations) == 2

assert formations[0]["intitule"] == "ENSIAS"
assert formations[0]["periode"] == "2024 - Présent"

assert formations[1]["intitule"] == "CPGE"
assert formations[1]["periode"] == "2021 - 2023"

print("Test 2 : format multiligne - OK")


# TEST 3 : Combinaison des deux formats

texte = """
ENSIAS 2024 - Présent

CPGE
2021 - 2023
"""

formations = extraire_formations(texte)

assert len(formations) == 2

assert formations[0]["intitule"] == "ENSIAS"
assert formations[1]["intitule"] == "CPGE"

print("Test 3 : format mixte - OK")


print("\nTous les tests multilignes sont reussis !")
